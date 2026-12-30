#!/usr/bin/env python3
"""Read-only, fail-closed plan for the complete Red Queen namespace migration.

Reports counts, conflicts, and relative file paths; never writes configuration
or opens a database for writing. The optional Recorder preflight is query-only.
This plan is not a cutover authorization.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Any

try:
    from .rq_namespace_audit import audit, has_old, proposed, read_text, registry, NEW
except ImportError:
    from rq_namespace_audit import audit, has_old, proposed, read_text, registry, NEW

LOCAL_PLATFORMS = frozenset({"automation", "input_boolean", "input_datetime",
                             "input_select", "script", "template"})
OLD = "wnhf"
TOKEN = re.compile(OLD, re.I)
VALID_ENTITY_ID = re.compile(r"^[a-z][a-z0-9_]*\.[a-z0-9_]+$")
CORE_REGISTRIES = frozenset({"core.entity_registry", "core.device_registry", "core.config_entries"})
# Recorder/trace/log data are historical evidence, not active configuration.
HISTORICAL_STORES = frozenset({"trace.saved_traces"})
HISTORICAL_STORE_BACKUP = re.compile(
    r"^core\.(?:device_registry|entity_registry|restore_state)"
    r"(?:\.backup_security_cleanup|\.\d{8}_\d{6}\.migration_backup)$"
)


def historical_store(name: str) -> bool:
    return name in HISTORICAL_STORES or HISTORICAL_STORE_BACKUP.fullmatch(name) is not None

# Never rename credentials even if the historical acronym occurs in them.
SENSITIVE_KEY = re.compile(r"(?i)(?:^|[_-])(?:password|passwd|secret|token|credential|api_key|private_key|client_secret|access_key|authorization|username|host|hostname)(?:$|[_-])")
SENSITIVE_YAML_LINE = re.compile(r"(?i)^\s*(?:-\s*)?[^:#\n]*(?:password|passwd|secret|token|credential|api[_-]?key|private[_-]?key|authorization|username|host|hostname)[^:#\n]*:\s*.*wnhf")
SECRET_REFERENCE = re.compile(r"(?i)!secret\s+[^\s#]*wnhf")
# UUID-like identity fields must remain byte-identical.
OPAQUE_FIELDS = frozenset({"entry_id", "config_entry_id", "device_id", "area_id",
                           "floor_id", "via_device_id", "user_id", "registry_entry_id"})


class PlanError(ValueError):
    pass


@dataclass
class IdentityPlan:
    owner: str
    entity_map: dict[str, str]
    unique_map: dict[tuple[str, str, str], str]
    foreign_rows: list[dict]
    counts: dict[str, int]


def fq_unique(row: dict) -> tuple[str, str, str]:
    return row["entity_id"].split(".", 1)[0], row["platform"], row["unique_id"]


def identity_plan(entries: list[dict], entities: list[dict], devices: list[dict]) -> IdentityPlan:
    rq = [x for x in entries if x.get("domain") == NEW]
    if len(rq) != 1 or any(x.get("domain") == OLD for x in entries):
        raise PlanError("Expected one current Red Queen config entry, no legacy integration entry")
    owner = rq[0].get("entry_id")
    if not isinstance(owner, str) or not owner:
        raise PlanError("Missing current config entry identity")
    config_entries = {e.get("entry_id") for e in entries}
    entity_map = {}
    unique_map = {}
    foreign_rows = []
    counts = Counter()
    entity_existing = set()
    unique_existing = set()

    for row in entities:
        eid, uid, platform = row.get("entity_id"), row.get("unique_id"), row.get("platform")
        if not isinstance(eid, str) or not VALID_ENTITY_ID.fullmatch(eid):
            raise PlanError("Malformed entity registry ID")
        if eid in entity_existing:
            raise PlanError("Duplicate entity registry ID")
        entity_existing.add(eid)
        if isinstance(uid, str) and isinstance(platform, str):
            key = fq_unique(row)
            if key in unique_existing:
                raise PlanError("Duplicate scoped registry unique key")
            unique_existing.add(key)

    for row in entities:
        eid, uid, platform = row.get("entity_id"), row.get("unique_id"), row.get("platform")
        owned = platform == NEW and row.get("config_entry_id") == owner
        if (platform == NEW or row.get("config_entry_id") == owner) and not owned:
            raise PlanError("Red Queen entity ownership mismatch")
        if platform == OLD:
            raise PlanError("Legacy entity integration platform remains registered")
        if owned:
            counts["red_queen_rows"] += 1
        if not owned and not (has_old(eid) or has_old(uid)):
            continue
        if not owned:
            if platform not in LOCAL_PLATFORMS or row.get("config_entry_id") in config_entries:
                raise PlanError("Non-local legacy identity: explicit ownership review required")
            foreign_rows.append(row)
            counts["local_foreign_rows"] += 1
        if not isinstance(uid, str) or not isinstance(platform, str):
            raise PlanError("Affected registry entry lacks stable unique key")
        if has_old(eid):
            target = proposed(eid)
            if not VALID_ENTITY_ID.fullmatch(target):
                raise PlanError("Invalid proposed entity ID")
            entity_map[eid] = target
            counts["owned_entity_ids" if owned else "local_entity_ids"] += 1
        if has_old(uid):
            target = proposed(uid)
            if owned and not target.startswith(NEW + "_"):
                raise PlanError("Owned target unique ID violates runtime prefix contract")
            unique_map[fq_unique(row)] = target
            counts["owned_unique_ids" if owned else "local_unique_ids"] += 1
        elif owned and not uid.startswith(NEW + "_"):
            raise PlanError("Owned unique ID does not meet new runtime contract")

    targets = list(entity_map.values())
    if len(targets) != len(set(targets)) or any(t in entity_existing for t in targets):
        raise PlanError("Entity target collision")
    targets_unique = [(d, p, new) for (d, p, _), new in unique_map.items()]
    if len(targets_unique) != len(set(targets_unique)) or any(t in unique_existing for t in targets_unique):
        raise PlanError("Scoped unique ID target collision")

    device_targets = []
    device_existing = set()
    for dev in devices:
        pairs = dev.get("identifiers") or []
        rq_pairs = []
        for pair in pairs:
            if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(x, str) for x in pair):
                raise PlanError("Malformed device identifier")
            key = tuple(pair)
            if key in device_existing:
                raise PlanError("Duplicate device identifier")
            device_existing.add(key)
            if pair[0] == OLD:
                raise PlanError("Legacy device namespace")
            if pair[0] == NEW:
                rq_pairs.append(pair)
                if has_old(pair[1]):
                    device_targets.append((NEW, proposed(pair[1])))
            elif any(has_old(v) for v in pair):
                raise PlanError("Legacy token in unowned device identifier")
        if rq_pairs:
            counts["red_queen_devices"] += 1
            if dev.get("config_entries") is not None and owner not in dev["config_entries"]:
                raise PlanError("Device ownership conflict")
    if len(device_targets) != len(set(device_targets)) or any(t in device_existing for t in device_targets):
        raise PlanError("Device identifier collision")
    counts["device_identifier_values"] = len(device_targets)
    counts["entity_ids_total"] = len(entity_map)
    counts["unique_ids_total"] = len(unique_map)
    return IdentityPlan(owner, entity_map, unique_map, foreign_rows, dict(counts))


def rename_text(value: str) -> str:
    """Rename technical tokens and standalone display-name tokens.

    Exact ID mapping is checked independently. This helper is used only on
    explicitly scoped active source files, never secret or foreign provider
    data. Bare WNHF names remain human-readable; technical tokens normalize
    to lower-case red_queen, preserving surrounding characters.
    """
    def replacement(match: re.Match) -> str:
        a, b = match.span()
        prev = value[a-1] if a else ""
        nxt = value[b] if b < len(value) else ""
        if match.group() != OLD and not (prev and (prev.isalnum() or prev in "_./")) and not (
                nxt and (nxt.isalnum() or nxt in "_./:")):
            return "Red Queen"
        return NEW
    return TOKEN.sub(replacement, value)


def rename_json(obj: Any, *, parent_key: str = "", preserve_opaque: bool = True) -> Any:
    """Pure JSON transform with collision/credential guards, not a generic DB rewrite."""
    if isinstance(obj, dict):
        out = {}
        for key, value in obj.items():
            if not isinstance(key, str):
                raise PlanError("Non-string JSON key")
            if SENSITIVE_KEY.search(key) and (has_old(key) or TOKEN.search(json.dumps(value, ensure_ascii=False))):
                raise PlanError("Legacy token in sensitive JSON key/value; manual handling required")
            new_key = rename_text(key)
            if new_key in out:
                raise PlanError("JSON key target collision")
            if preserve_opaque and key in OPAQUE_FIELDS and isinstance(value, str):
                if has_old(value):
                    raise PlanError("Legacy token in protected opaque ID field; classify before change")
                out[new_key] = value
            else:
                out[new_key] = rename_json(value, parent_key=key, preserve_opaque=preserve_opaque)
        return out
    if isinstance(obj, list):
        return [rename_json(x, parent_key=parent_key, preserve_opaque=preserve_opaque) for x in obj]
    if isinstance(obj, str):
        return rename_text(obj)
    return obj


def transform_entity_registry(doc: dict, plan: IdentityPlan) -> dict:
    if not isinstance(doc.get("data", {}).get("entities"), list):
        raise PlanError("Malformed entity registry")
    out = rename_json(doc)
    before, after = doc["data"]["entities"], out["data"]["entities"]
    if len(before) != len(after):
        raise PlanError("Entity count changed")
    for old, new in zip(before, after):
        # Registry ownership and opaque row IDs stay identical.
        for k in ("id", "config_entry_id", "device_id", "platform", "area_id"):
            if old.get(k) != new.get(k):
                raise PlanError("Entity registry invariant changed")
        expected_e = plan.entity_map.get(old["entity_id"], old["entity_id"])
        expected_u = (plan.unique_map.get(fq_unique(old), old.get("unique_id"))
                      if isinstance(old.get("unique_id"), str) and isinstance(old.get("platform"), str)
                      else old.get("unique_id"))
        if new["entity_id"] != expected_e or new.get("unique_id") != expected_u:
            raise PlanError("Registry transformation exceeds the approved identity map")
    return out


def transform_device_registry(doc: dict) -> dict:
    out = rename_json(doc)
    before, after = doc["data"]["devices"], out["data"]["devices"]
    for old, new in zip(before, after):
        for k in ("id", "config_entries", "via_device_id", "area_id"):
            if old.get(k) != new.get(k):
                raise PlanError("Device registry invariant changed")
        expected = [[d, proposed(v) if d == NEW else v] for d, v in old.get("identifiers", [])]
        if new.get("identifiers", []) != expected:
            raise PlanError("Device identifiers exceeded scoped mapping")
    return out


def transform_config_entries(doc: dict, plan: IdentityPlan) -> dict:
    out = rename_json(doc)
    for old, new in zip(doc["data"]["entries"], out["data"]["entries"]):
        if old.get("entry_id") != new.get("entry_id") or old.get("domain") != new.get("domain"):
            raise PlanError("Config entry identity changed")
        if old.get("entry_id") != plan.owner and old != new:
            raise PlanError("Legacy token in another integration's config entry; review explicitly")
    return out


def json_transform(doc: Any, relative: str, plan: IdentityPlan) -> Any:
    name = Path(relative).name
    if name == "core.entity_registry":
        return transform_entity_registry(doc, plan)
    if name == "core.device_registry":
        return transform_device_registry(doc)
    if name == "core.config_entries":
        return transform_config_entries(doc, plan)
    # Plain Store/view/automation item IDs may be semantic. Registry row IDs
    # are separately verified by the three dedicated registry transforms.
    # Other opaque references stay unchanged everywhere.
    return rename_json(doc)


def yaml_guard(text: str) -> None:
    if SECRET_REFERENCE.search(text) or any(SENSITIVE_YAML_LINE.search(line) for line in text.splitlines()):
        raise PlanError("Legacy token in credential/secret YAML reference; review manually")


def transformed_text(text: str, relative: str, plan: IdentityPlan) -> str:
    p = Path(relative)
    # Path-only rename: do not reserialize otherwise unchanged historical or
    # semantic payloads. The directory/leaf move itself is planned separately.
    if not TOKEN.search(text):
        return text
    if p.parts[0] == ".storage" or p.suffix.lower() == ".json":
        try:
            old_doc = json.loads(text)
        except ValueError as exc:
            raise PlanError("Active JSON/Store source failed parsing") from exc
        new_doc = json_transform(old_doc, relative, plan)
        if TOKEN.search(json.dumps(new_doc, ensure_ascii=False)):
            raise PlanError("Unresolved legacy token after structured transformation")
        return json.dumps(new_doc, ensure_ascii=False, indent=2) + "\n"
    if p.suffix.lower() in {".yaml", ".yml"}:
        yaml_guard(text)
    return rename_text(text)


@dataclass
class Change:
    source: str
    target: str
    before: str
    after: str
    group: str


def text_sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def file_plan(config: Path, scope: list[dict], plan: IdentityPlan) -> tuple[list[Change], list[dict], list[dict]]:
    changes = []
    blockers = []
    historical = []
    targets = set()
    for entry in scope:
        path, group = entry["path"], entry["group"]
        p = Path(path)
        if group == "red_queen_component":
            continue   # Whole integration package is replaced, not patched in place.
        if group == "other_component":
            blockers.append({"path": path, "reason": "Legacy token in another integration component"})
            continue
        if p.parts[0] == ".storage" and historical_store(p.name):
            historical.append({"path": path, "legacy_tokens": entry["legacy_tokens"]})
            continue
        try:
            if p.is_absolute() or ".." in p.parts:
                raise PlanError("Unsafe path")
            before = read_text(config / p)
            # Do not patch arbitrary archives or external assets. Explicit
            # active-source types only, subject to complete file-list review.
            allowed = (p.parts[0] == ".storage" or p.suffix.lower() in
                       {".yaml", ".yml", ".json", ".jinja", ".jinja2", ".j2", ".js", ".mjs", ".ts", ".html", ".css"})
            if not allowed:
                raise PlanError("Legacy token in non-configuration file; review ownership")
            after = transformed_text(before, path, plan)
            new_path = proposed(path)
            if new_path != path and (config / new_path).exists():
                raise PlanError("File target already exists")
            if new_path in targets:
                raise PlanError("Duplicate planned target file")
            targets.add(new_path)
            if before != after or new_path != path:
                changes.append(Change(path, new_path, before, after, group))
        except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
            # Only known, deliberately authored errors may be printed. No source
            # content or raw JSON/YAML values appear in the report.
            blockers.append({"path": path, "reason": str(exc) if isinstance(exc, PlanError) else "Read/structure failure"})
    return changes, blockers, historical



def directory_plan(config: Path) -> tuple[list[dict], list[dict]]:
    changes = []
    blockers = []
    # Only the integration semantic root and packages tree belong to this
    # specific local namespace migration. No arbitrary foreign folder moves.
    roots = [config / OLD, config / "packages"]
    for root in roots:
        if not root.is_dir():
            continue
        paths = [root] + [path for path in root.rglob("*") if path.is_dir() and not path.is_symlink()]
        for path in paths:
            if not has_old(path.name):
                continue
            relative = path.relative_to(config).as_posix()
            target = proposed(relative)
            if (config / target).exists():
                blockers.append({"path": relative, "reason": "Directory target already exists"})
            else:
                changes.append({"from": relative, "to": target})
    return sorted(changes, key=lambda x:x["from"]), blockers

def definition_evidence(config: Path, plan: IdentityPlan, scope: list[dict]) -> dict:
    candidates = []
    for item in scope:
        path = item["path"]
        p = Path(path)
        # Registry records, restored states, trace history and dashboards
        # are references, not source definitions.
        if item["group"] in {"ha_configuration", "semantic_configuration"} and p.suffix.lower() in {".yml", ".yaml"}:
            candidates.append((path, read_text(config / p)))
        elif p.parts[0] == ".storage" and p.name in LOCAL_PLATFORMS:
            candidates.append((path, read_text(config / p)))
    matched = 0
    unresolved = []
    for row in plan.foreign_rows:
        uid = row["unique_id"]
        # A unique ID can be an explicit YAML value, a YAML helper key, or a
        # local Store item's id. These remain lexical candidates for review.
        pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(uid) + r"(?![A-Za-z0-9_])")
        hits = [path for path, text in candidates if pattern.search(text)]
        if hits:
            matched += 1
        else:
            unresolved.append({"platform": row["platform"], "entity_domain": row["entity_id"].split(".",1)[0],
                               "entity_id": row["entity_id"],
                               "disabled": bool(row.get("disabled_by"))})
    return {"rows_with_local_definition_candidate": matched, "unresolved": unresolved}


def recorder_preflight(path: Path, entity_map: dict[str, str]) -> dict:
    """Short query-only snapshot of metadata tables, not state/history rows."""
    path = path.absolute()
    if not path.is_file() or path.is_symlink():
        raise PlanError("Recorder database is missing or not a regular file")
    if Path(str(path) + "-wal").exists() and not Path(str(path) + "-shm").exists():
        raise PlanError("SQLite WAL exists without shared-memory file; defer metadata check to cold copy")
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5.0)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        expected = {"states_meta": {"metadata_id", "entity_id"},
                    "statistics_meta": {"id", "statistic_id", "source"}}
        for table, columns in expected.items():
            actual = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
            if not columns <= actual:
                raise PlanError("Recorder schema does not match verified metadata contract")
        state = {eid: meta_id for meta_id,eid in db.execute("SELECT metadata_id, entity_id FROM states_meta") if eid}
        stats = {sid: (meta_id,source) for meta_id,sid,source in db.execute("SELECT id, statistic_id, source FROM statistics_meta") if sid}
        counts = Counter()
        for old, target in entity_map.items():
            counts["states_metadata_to_rename"] += old in state
            counts["statistics_metadata_to_rename"] += old in stats
            counts["states_target_present"] += target in state
            counts["statistics_target_present"] += target in stats
            counts["state_both_present"] += old in state and target in state
            counts["statistics_both_present"] += old in stats and target in stats
            if old in stats and stats[old][1] != "recorder":
                counts["statistics_non_recorder_source"] += 1
        return {"status": "BLOCKED" if any(counts[x] for x in ("states_target_present", "statistics_target_present", "statistics_non_recorder_source")) else "METADATA_PREFLIGHT_ONLY",
                **dict(counts), "query_only": True, "historical_records_changed": 0}
    finally:
        db.close()


def prepare(config: Path, *, expected_rq: int | None = None, expected_local: int | None = None,
            recorder: Path | None = None, approved_stale: frozenset[str] = frozenset()) -> dict:
    inventory = audit(config)
    result = {"status": "BLOCKED", "production_writes": 0, "service_calls": 0,
              "container_starts": 0, "blockers": []}
    if inventory["blockers"]:
        result["blockers"] = inventory["blockers"]
        return result
    try:
        storage = config / ".storage"
        entries, entities, devices = [registry(storage,n) for n in ("core.config_entries","core.entity_registry","core.device_registry")]
        plan = identity_plan(entries, entities, devices)
        result["identity"] = plan.counts
        if expected_rq is not None and plan.counts.get("red_queen_rows") != expected_rq:
            raise PlanError("Red Queen entity count differs from accepted inventory")
        if expected_local is not None and plan.counts.get("local_foreign_rows",0) != expected_local:
            raise PlanError("Local foreign entity count differs from accepted inventory")
        scope = inventory["scans"]["ha"]["files"]
        changes, problems, historical = file_plan(config, scope, plan)
        result["file_plan"] = [{"from": x.source, "to": x.target, "group": x.group,
                                "legacy_tokens": len(TOKEN.findall(x.before)),
                                "before_sha256": text_sha(x.before), "after_sha256": text_sha(x.after)}
                               for x in changes]
        result["file_count"] = len(changes)
        result["directory_plan"], directory_problems = directory_plan(config)
        problems.extend(directory_problems)
        result["historical_excluded"] = historical
        result["definition_evidence"] = definition_evidence(config, plan, scope)
        result["storage_pairs"] = inventory["namespaces"]["store_pairs"]
        if inventory["scans"]["ha"]["read_errors"] or inventory["scans"]["ha"]["truncated"]:
            result["blockers"].append("Incomplete file inventory")
        result["blockers"].extend(problems)
        unresolved = {x["entity_id"] for x in result["definition_evidence"]["unresolved"]}
        if approved_stale - unresolved:
            result["blockers"].append("Requested stale-entity acknowledgement does not match the unresolved set")
        if unresolved - approved_stale:
            result["blockers"].append("Local unique IDs without definition evidence require classification")
        result["definition_evidence"]["acknowledged_stale"] = sorted(approved_stale & unresolved)
        if recorder is not None:
            result["recorder"] = recorder_preflight(recorder, plan.entity_map)
            if result["recorder"]["status"] == "BLOCKED":
                result["blockers"].append("Recorder metadata conflict; preserve history by explicit review")
        else:
            result["recorder"] = {"status": "NOT_CHECKED"}
        result["status"] = "BLOCKED" if result["blockers"] else "PLAN_ONLY"
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        result["blockers"].append(str(exc) if isinstance(exc, PlanError) else "Could not complete read-only migration plan")
    return result


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--expect-rq", type=int)
    p.add_argument("--expect-local", type=int)
    p.add_argument("--recorder-read-only", type=Path, help="Query metadata from SQLite using mode=ro; no database changes")
    p.add_argument("--summary", action="store_true", help="Suppress SHA256 values; keep proposed paths, counts and unresolved IDs")
    p.add_argument("--acknowledge-stale", action="append", default=[], metavar="ENTITY_ID",
                   help="Explicitly retain and rename an operator-confirmed obsolete registry row; does not delete it")
    a = p.parse_args()
    result = prepare(a.config, expected_rq=a.expect_rq, expected_local=a.expect_local,recorder=a.recorder_read_only,approved_stale=frozenset(a.acknowledge_stale))
    if a.summary:
        for record in result.get("file_plan", []):
            record.pop("before_sha256",None)
            record.pop("after_sha256",None)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
