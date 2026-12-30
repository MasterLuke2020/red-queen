#!/usr/bin/env python3
"""Read-only inventory of legacy naming after the 1.2 integration-domain cutover.

This is not a migration runner. No HA imports, API calls, database opens,
service calls, or config writes. Only counts and relative source paths leave
the process; original registry values and proposed names stay in memory.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
from typing import Any

OLD = "wnhf"
NEW = "red_queen"
LEGACY = re.compile(OLD, re.IGNORECASE)
ENTITY_REF = re.compile(r"(?<![a-z0-9_])([a-z][a-z0-9_]*\.[a-z0-9_]*wnhf[a-z0-9_]*)(?![a-z0-9_])", re.I)
MAX_BYTES = 16 * 1024 * 1024
MAX_FILES = 20000
REGISTRIES = {
    "core.config_entries": "entries",
    "core.entity_registry": "entities",
    "core.device_registry": "devices",
}
STORES = ("wnhf.dashboard", "wnhf.smart_living", "wnhf.smart_lighting_editor")
TEXT_SUFFIXES = {".yaml", ".yml", ".json", ".py", ".js", ".mjs", ".ts",
                 ".jinja", ".jinja2", ".j2", ".html", ".css", ".sh", ".txt",
                 ".toml", ".ini", ".md"}
IGNORED_DIRS = {".git", "__pycache__", "node_modules", ".venv", "deps",
                "tts", "media", "backups", "backup", "logs", "reports"}
SECRET_NAMES = {"secrets.yaml", "secrets.yml", ".env", "auth", "auth_provider.homeassistant",
                "onboarding", "cloud", "http.auth", "core.uuid"}


def has_old(value: Any) -> bool:
    return isinstance(value, str) and LEGACY.search(value) is not None


def proposed(value: str) -> str:
    return LEGACY.sub(NEW, value)


def read_text(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError("not a regular non-symlink file")
    before = path.stat()
    if before.st_size > MAX_BYTES:
        raise ValueError("size limit")
    data = path.read_bytes()
    after = path.stat()
    if (before.st_mtime_ns, before.st_size, before.st_ino) != (
            after.st_mtime_ns, after.st_size, after.st_ino):
        raise ValueError("changed during reading")
    return data.decode("utf-8-sig")


def registry(storage: Path, filename: str) -> list[dict]:
    obj = json.loads(read_text(storage / filename))
    data = obj["data"][REGISTRIES[filename]]
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise ValueError("unexpected registry schema")
    return data


def identity_report(entries: list[dict], entities: list[dict], devices: list[dict]) -> tuple[dict, dict, list, list]:
    counts: Counter = Counter()
    blockers: list[str] = []
    review: list[str] = []
    entries_rq = [x for x in entries if x.get("domain") == NEW]
    counts["red_queen_config_entries"] = len(entries_rq)
    counts["legacy_config_entries"] = sum(x.get("domain") == OLD for x in entries)
    if len(entries_rq) != 1 or counts["legacy_config_entries"]:
        blockers.append("Expected one red_queen config entry and no wnhf entry")
    owner = entries_rq[0].get("entry_id") if len(entries_rq) == 1 else None
    if not isinstance(owner, str) or not owner:
        blockers.append("Missing unambiguous Red Queen config entry ID")
        owner = None

    existing: Counter = Counter()
    unique_existing: Counter = Counter()
    targets: Counter = Counter()
    unique_targets: Counter = Counter()
    entity_map: dict[str, str] = {}
    # Registry uniqueness is scoped to entity domain, integration platform and unique_id.
    def unique_key(row: dict, uid: str) -> tuple:
        return (row["entity_id"].split(".", 1)[0], row.get("platform"), uid)

    for row in entities:
        eid, uid = row.get("entity_id"), row.get("unique_id")
        if not isinstance(eid, str) or "." not in eid:
            blockers.append("Missing or invalid entity_id in registry")
            continue
        existing[eid] += 1
        if isinstance(uid, str):
            unique_existing[unique_key(row, uid)] += 1
        owned = owner is not None and row.get("platform") == NEW and row.get("config_entry_id") == owner
        if row.get("platform") == NEW and not owned:
            counts["red_queen_wrong_entry"] += 1
        if owner is not None and row.get("config_entry_id") == owner and row.get("platform") != NEW:
            counts["red_queen_entry_wrong_platform"] += 1
        if row.get("platform") == OLD:
            counts["legacy_platform_entities"] += 1
        if not owned:
            counts["foreign_entity_ids_with_legacy_token"] += has_old(eid)
            counts["foreign_unique_ids_with_legacy_token"] += has_old(uid)
            continue
        counts["red_queen_entities"] += 1
        if not isinstance(uid, str) or not uid:
            blockers.append("Missing owned unique_id")
        elif has_old(uid):
            target = unique_key(row, proposed(uid))
            unique_targets[target] += 1
            counts["owned_unique_ids_to_rename"] += 1
        else:
            counts["owned_unique_ids_without_legacy_token"] += 1
        if has_old(eid):
            new_id = proposed(eid)
            entity_map[eid] = new_id
            targets[new_id] += 1
            counts["owned_entity_ids_to_rename"] += 1
        else:
            counts["owned_entity_ids_without_legacy_token"] += 1
        if any(has_old(row.get(k)) for k in ("name", "original_name", "aliases", "icon")):
            counts["owned_entity_display_metadata_with_legacy_token"] += 1
        if isinstance(row.get("aliases"), list) and any(has_old(v) for v in row["aliases"]):
            counts["owned_entity_aliases_with_legacy_token"] += 1

    counts["duplicate_entity_ids"] = sum(v - 1 for v in existing.values() if v > 1)
    counts["entity_id_target_collisions"] = sum(1 for k,v in targets.items() if v > 1 or existing[k])
    counts["duplicate_registry_unique_keys"] = sum(v - 1 for v in unique_existing.values() if v > 1)
    counts["unique_id_target_collisions"] = sum(1 for k,v in unique_targets.items() if v > 1 or unique_existing[k])
    if any(counts[k] for k in ("duplicate_entity_ids", "entity_id_target_collisions",
                               "duplicate_registry_unique_keys", "unique_id_target_collisions",
                               "legacy_platform_entities", "red_queen_wrong_entry", "red_queen_entry_wrong_platform")):
        blockers.append("Registry ownership/identity ambiguity or target collision")
    if counts["foreign_entity_ids_with_legacy_token"] or counts["foreign_unique_ids_with_legacy_token"]:
        review.append("Legacy-looking foreign entities: never rename automatically")

    device_targets: Counter = Counter()
    device_existing: Counter = Counter()
    for row in devices:
        pairs = row.get("identifiers") or []
        if not isinstance(pairs, list):
            blockers.append("Invalid device identifiers")
            continue
        rq_pairs = []
        for pair in pairs:
            if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(v, str) for v in pair):
                blockers.append("Invalid device identifier pair")
                continue
            pair = tuple(pair)
            device_existing[pair] += 1
            if pair[0] == NEW:
                rq_pairs.append(pair)
                if has_old(pair[1]):
                    counts["owned_device_identifier_values_to_rename"] += 1
                    device_targets[(NEW, proposed(pair[1]))] += 1
            elif pair[0] == OLD:
                counts["legacy_device_identifier_namespaces"] += 1
            elif has_old(pair[0]) or has_old(pair[1]):
                counts["foreign_device_identifier_tokens"] += 1
        if rq_pairs:
            counts["red_queen_devices"] += 1
            associations = row.get("config_entries")
            # 2026.9/12 registry formats may omit config_entries entirely.
            if associations is not None and (not isinstance(associations, list) or owner not in associations):
                counts["device_ownership_conflicts"] += 1
            if any(has_old(row.get(k)) for k in ("name", "name_by_user", "model", "manufacturer", "sw_version")):
                counts["owned_device_display_metadata_with_legacy_token"] += 1
    counts["device_identifier_target_collisions"] = sum(1 for k,v in device_targets.items() if v > 1 or device_existing[k])
    if any(counts[k] for k in ("legacy_device_identifier_namespaces", "device_ownership_conflicts", "device_identifier_target_collisions")):
        blockers.append("Device identifier ownership or collision problem")
    return dict(counts), entity_map, sorted(set(blockers)), review


def scan_tree(root: Path, entity_map: dict[str, str], *, nexus: bool = False) -> dict:
    results: list[dict] = []
    skipped: Counter = Counter()
    group_counts: Counter = Counter()
    visited = 0
    truncated = False
    errors = 0
    if not root.is_dir() or root.is_symlink():
        return {"available": False, "files_scanned": 0, "files_with_legacy_tokens": 0,
                "groups": {}, "files": [], "skipped": {}, "read_errors": 1, "truncated": False}
    def walk_error(_error: OSError) -> None:
        nonlocal errors
        errors += 1
        skipped["unreadable_directory"] += 1

    for dirname, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        base = Path(dirname)
        for directory in list(dirs):
            if directory in IGNORED_DIRS or directory.startswith(".") and directory != ".storage":
                dirs.remove(directory)
            elif (base / directory).is_symlink():
                dirs.remove(directory)
                skipped["symlink_directory"] += 1
        for name in sorted(names):
            p = base / name
            rel = p.relative_to(root)
            if name in SECRET_NAMES or name.startswith(".env") or name.startswith("auth_provider.") or name.startswith("auth."):
                skipped["sensitive_file"] += 1
                continue
            if name.endswith((".db", ".db-wal", ".db-shm", ".sqlite", ".sqlite3")):
                skipped["database_not_opened"] += 1
                continue
            in_store = rel.parts[0] == ".storage"
            if not in_store and p.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if visited >= MAX_FILES:
                truncated = True
                break
            visited += 1
            try:
                content = read_text(p)
            except (OSError, ValueError, UnicodeError):
                errors += 1
                skipped["unreadable_or_changing_candidate"] += 1
                continue
            occurrences = len(LEGACY.findall(content))
            path_hit = has_old(str(rel))
            if not occurrences and not path_hit:
                continue
            refs = ENTITY_REF.findall(content)
            mapped = sum(ref in entity_map for ref in refs)
            if nexus:
                group = "nexus_repository"
            elif rel.parts[0] == "custom_components":
                group = "red_queen_component" if len(rel.parts)>1 and rel.parts[1] == NEW else "other_component"
            elif in_store:
                group = "ha_storage"
            elif rel.parts[0] in (OLD, NEW):
                group = "semantic_configuration"
            elif rel.parts[0] == "www":
                group = "frontend"
            else:
                group = "ha_configuration"
            group_counts[group] += occurrences
            results.append({"path": rel.as_posix(), "group": group,
                            "legacy_tokens": occurrences, "legacy_path": path_hit,
                            "owned_entity_references": mapped,
                            "other_legacy_entity_like_references": len(refs)-mapped})
        if truncated:
            break
    return {"available": True, "files_scanned": visited,
            "files_with_legacy_tokens": len(results), "groups": dict(group_counts),
            "files": sorted(results, key=lambda x:x["path"]),
            "skipped": dict(skipped), "read_errors": errors, "truncated": truncated}


def audit(config: Path, nexus: Path | None = None) -> dict:
    config = config.expanduser().absolute()
    storage = config / ".storage"
    blockers: list[str] = []
    counts: dict = {}
    entity_map: dict = {}
    review: list[str] = []
    try:
        if config.is_symlink() or storage.is_symlink():
            raise ValueError("symlinked config or storage")
        entries, entities, devices = [registry(storage, n) for n in REGISTRIES]
        counts, entity_map, blockers, review = identity_report(entries, entities, devices)
    except (OSError, ValueError, KeyError, TypeError):
        blockers.append("Cannot read all three registry files consistently")
    namespaces = {"old_config_dir": (config / OLD).is_dir(),
                  "new_config_dir": (config / NEW).is_dir(),
                  "old_integration": (config / "custom_components" / OLD).exists(),
                  "new_integration": (config / "custom_components" / NEW).is_dir(),
                  "store_pairs": [
                      {"old": name, "old_exists": (storage/name).exists(),
                       "new": proposed(name), "new_exists": (storage/proposed(name)).exists()}
                      for name in STORES]}
    if namespaces["old_config_dir"] and namespaces["new_config_dir"]:
        blockers.append("Both semantic config directories exist")
    if namespaces["old_integration"] or not namespaces["new_integration"]:
        blockers.append("Unexpected integration directory layout")
    if any(x["old_exists"] and x["new_exists"] for x in namespaces["store_pairs"]):
        blockers.append("Old and new Store key coexist")
    config_scan = scan_tree(config, entity_map)
    scans = {"ha": config_scan}
    if nexus is not None:
        scans["nexus"] = scan_tree(nexus.expanduser().absolute(), entity_map, nexus=True)
    if any(x["read_errors"] or x["truncated"] or not x["available"] for x in scans.values()):
        review.append("Some candidate files could not be fully read; cold-copy inventory required")
    if any((x["groups"].get("other_component") or 0) > 0 for x in scans.values()):
        review.append("Legacy tokens in other integrations require explicit ownership review")
    return {"schema": 1, "status": "BLOCKED" if blockers else "INVENTORY_ONLY",
            "production_writes": 0, "service_calls": 0, "containers_started": 0,
            "registry": counts, "namespaces": namespaces,
            "scans": scans, "blockers": sorted(set(blockers)), "review": review,
            "limitations": ["Live disk reads are not a transactional snapshot.",
                            "Lexical references are not proof of dependency ownership.",
                            "No database opened; Recorder history must be checked on a cold backup.",
                            "External consumers and dynamically constructed references need separate review."]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--nexus", type=Path)
    parser.add_argument("--summary", action="store_true", help="Suppress relative file-level details")
    args = parser.parse_args()
    result = audit(args.config, args.nexus)
    if args.summary:
        for report in result["scans"].values():
            # Keep files-with-hits counts but no filenames.
            report.pop("files", None)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
