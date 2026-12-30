#!/usr/bin/env python3
"""Classify legacy-looking non-Red-Queen entities without revealing identifiers.

Read-only follow-up to rq_namespace_audit.py. Counts are lexical evidence, not
authorization to change a third-party integration's generated unique IDs.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

try:
    from .rq_namespace_audit import audit, has_old, proposed, read_text, registry, NEW
except ImportError:  # standalone host invocation
    from rq_namespace_audit import audit, has_old, proposed, read_text, registry, NEW


def classify(config: Path) -> dict:
    result = audit(config)
    storage = config / ".storage"
    if result["blockers"]:
        return {"status": "BLOCKED", "blockers": result["blockers"], "production_writes": 0}
    entries = registry(storage, "core.config_entries")
    entities = registry(storage, "core.entity_registry")
    by_entry = {e["entry_id"]: e["domain"] for e in entries
                if isinstance(e.get("entry_id"), str) and isinstance(e.get("domain"), str)}
    owner = next(e["entry_id"] for e in entries if e.get("domain") == NEW)
    foreign = [e for e in entities if not (
        e.get("platform") == NEW and e.get("config_entry_id") == owner
    ) and (has_old(e.get("entity_id")) or has_old(e.get("unique_id")))]
    by_platform = defaultdict(Counter)
    matches = defaultdict(set)
    # Restrict source evidence to local YAML (including semantic config).
    # Never read excluded secrets, storage payloads or integration code here.
    yaml_sources = [x["path"] for x in result["scans"]["ha"]["files"]
                    if x["group"] in {"ha_configuration", "semantic_configuration"}
                    and Path(x["path"]).suffix.lower() in {".yaml", ".yml"}]
    texts = []
    read_errors = 0
    for relative in yaml_sources:
        try:
            texts.append((relative, read_text(config / relative)))
        except (OSError, ValueError, UnicodeError):
            read_errors += 1
    all_ids = {e["entity_id"] for e in entities if isinstance(e.get("entity_id"), str)}
    all_uid_keys = {(e["entity_id"].split(".",1)[0], e.get("platform"), e.get("unique_id"))
                    for e in entities if isinstance(e.get("entity_id"), str) and isinstance(e.get("unique_id"), str)}
    entity_targets = Counter(proposed(e["entity_id"]) for e in entities if has_old(e.get("entity_id")))
    uid_targets = Counter((e["entity_id"].split(".",1)[0], e.get("platform"), proposed(e["unique_id"]))
                          for e in entities if isinstance(e.get("entity_id"), str) and has_old(e.get("unique_id")))
    for e in foreign:
        platform = e.get("platform") or "(unassigned)"
        entry_domain = by_entry.get(e.get("config_entry_id")) or "(no matching config entry)"
        key = (platform, entry_domain)
        counts = by_platform[key]
        eid, uid = e.get("entity_id"), e.get("unique_id")
        counts["rows"] += 1
        counts["entity_ids_with_legacy_token"] += has_old(eid)
        counts["unique_ids_with_legacy_token"] += has_old(uid)
        counts["both"] += has_old(eid) and has_old(uid)
        counts["disabled"] += bool(e.get("disabled_by"))
        if has_old(eid):
            new = proposed(eid)
            counts["entity_id_target_collision"] += new in all_ids or entity_targets[new] > 1
        if has_old(uid):
            target = (eid.split(".",1)[0], platform, proposed(uid))
            counts["unique_id_target_collision"] += target in all_uid_keys or uid_targets[target] > 1
            uid_pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(uid) + r"(?![A-Za-z0-9_])")
            paths = [path for path, text in texts if uid_pattern.search(text)]
            counts["unique_id_lexically_present_in_local_yaml"] += bool(paths)
            matches[key].update(paths)
        if has_old(e.get("name")) or has_old(e.get("original_name")):
            counts["legacy_display_name"] += 1
    report = []
    for (platform, domain), counts in sorted(by_platform.items()):
        report.append({"platform": platform, "config_entry_domain": domain,
                       **dict(counts), "candidate_yaml_paths": sorted(matches[(platform, domain)])})
    reference_files = [x for x in result["scans"]["ha"]["files"]
                       if x["group"] != "red_queen_component"]
    return {"status": "CLASSIFICATION_ONLY",
            "production_writes": 0, "foreign_distinct_rows": len(foreign),
            "foreign_groups": report, "local_yaml_read_errors": read_errors,
            "non_component_reference_files": reference_files,
            "limitations": ["Unique-ID matches in YAML are lexical; they are not proof of the generating configuration.",
                            "No foreign ID or raw configuration printed; no data modified.",
                            "Recorder, custom naming, and remote device/provider changes require separate review."]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--summary", action="store_true", help="Suppress non-component file list")
    args = parser.parse_args()
    try:
        result = classify(args.config)
    except (OSError, ValueError, KeyError, TypeError):
        result = {"status": "BLOCKED", "reason": "Registry changed or could not be read consistently",
                  "production_writes": 0}
    if args.summary and "non_component_reference_files" in result:
        result["non_component_reference_files_count"] = len(result.pop("non_component_reference_files"))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
