"""Transactional Recorder metadata migration on a separately verified cold copy.

No standalone production CLI. The future guarded staging transaction calls
this helper on a copy of the cold backup, never the active database.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import sqlite3

try:
    from .rq_namespace_plan import PlanError
except ImportError:
    from rq_namespace_plan import PlanError


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def migrate_recorder_copy(backup: Path, staged: Path, entity_map: dict[str, str]) -> dict:
    """Rename only verified metadata keys while preserving every metadata PK.

    The staged database must initially be an independent byte-exact copy of
    the cold backup (main DB plus any WAL). A collision or unmapped historical
    row aborts the transaction. No state/statistics measurement rows are updated.
    """
    backup, staged = backup.absolute(), staged.absolute()
    for path in (backup, staged):
        if not path.is_file() or path.is_symlink():
            raise PlanError("Recorder backup/stage must be regular files")
    if backup.samefile(staged):
        raise PlanError("Recorder target is not an independent copy")
    if sha256_file(backup) != sha256_file(staged):
        raise PlanError("Recorder stage is not byte-identical to cold backup")
    backup_wal, stage_wal = Path(str(backup)+"-wal"), Path(str(staged)+"-wal")
    if backup_wal.exists() != stage_wal.exists():
        raise PlanError("Recorder WAL presence differs between backup and copy")
    if backup_wal.exists():
        if backup_wal.is_symlink() or stage_wal.is_symlink() or backup_wal.samefile(stage_wal):
            raise PlanError("Recorder WAL is not an independent copy")
        if sha256_file(backup_wal) != sha256_file(stage_wal):
            raise PlanError("Recorder WAL does not match cold backup")
    if len(set(entity_map.values())) != len(entity_map) or set(entity_map) & set(entity_map.values()):
        raise PlanError("Ambiguous Recorder mapping")

    db = sqlite3.connect(staged, timeout=5.0)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        check = list(db.execute("PRAGMA quick_check"))
        if check != [("ok",)]:
            raise PlanError("Recorder copy quick_check failed before migration")
        db.execute("BEGIN IMMEDIATE")
        expected = {"states_meta":{"metadata_id","entity_id"},
                    "statistics_meta":{"id","statistic_id","source"}}
        for table, required in expected.items():
            columns = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
            if not required <= columns:
                raise PlanError("Unexpected Recorder metadata schema")
        before_states = dict((name, pk) for pk,name in db.execute(
            "SELECT metadata_id,entity_id FROM states_meta") if name is not None)
        before_stats = {name:(pk,source) for pk,name,source in db.execute(
            "SELECT id,statistic_id,source FROM statistics_meta") if name is not None}
        state_count = db.execute("SELECT COUNT(*) FROM states_meta").fetchone()[0]
        stat_count = db.execute("SELECT COUNT(*) FROM statistics_meta").fetchone()[0]
        # Never silently merge two distinct historical metadata records.
        if any(target in before_states or target in before_stats for target in entity_map.values()):
            raise PlanError("Recorder target metadata already exists")
        if any(name in before_stats and before_stats[name][1] != "recorder" for name in entity_map):
            raise PlanError("Statistic ID owned by a non-Recorder source")
        # Modern HA keeps the old states.entity_id column unused. If a truly
        # unmapped historical state remains in that column, a metadata rename
        # alone is insufficient; stop instead of losing it.
        state_columns = {row[1] for row in db.execute("PRAGMA table_info(states)")}
        if {"entity_id","metadata_id"} <= state_columns and entity_map:
            placeholders = ",".join("?" for _ in entity_map)
            if db.execute(f"SELECT 1 FROM states WHERE metadata_id IS NULL AND entity_id IN ({placeholders}) LIMIT 1",tuple(entity_map)).fetchone():
                raise PlanError("Historical state without metadata association requires separate review")
        expected_states = dict(before_states)
        expected_stats = dict(before_stats)
        state_renamed = stat_renamed = 0
        for old,new in entity_map.items():
            if old in before_states:
                pk = expected_states.pop(old)
                cursor=db.execute("UPDATE states_meta SET entity_id=? WHERE metadata_id=? AND entity_id=?",(new,pk,old))
                if cursor.rowcount != 1:
                    raise PlanError("Unexpected states metadata update cardinality")
                expected_states[new]=pk
                state_renamed += 1
            if old in before_stats:
                pk,source=expected_stats.pop(old)
                cursor=db.execute("UPDATE statistics_meta SET statistic_id=? WHERE id=? AND statistic_id=? AND source=?",(new,pk,old,source))
                if cursor.rowcount != 1:
                    raise PlanError("Unexpected statistics metadata update cardinality")
                expected_stats[new]=(pk,source)
                stat_renamed += 1
        after_states = dict((name,pk) for pk,name in db.execute("SELECT metadata_id,entity_id FROM states_meta") if name is not None)
        after_stats = {name:(pk,src) for pk,name,src in db.execute("SELECT id,statistic_id,source FROM statistics_meta") if name is not None}
        if after_states != expected_states or after_stats != expected_stats:
            raise PlanError("Recorder metadata PK verification failed")
        if state_count != db.execute("SELECT COUNT(*) FROM states_meta").fetchone()[0] or stat_count != db.execute("SELECT COUNT(*) FROM statistics_meta").fetchone()[0]:
            raise PlanError("Recorder metadata row count changed")
        db.commit()
        if list(db.execute("PRAGMA quick_check")) != [("ok",)]:
            raise PlanError("Recorder copy quick_check failed after migration; discard copy")
        return {"status":"STAGED_METADATA_MIGRATED", "states_metadata_renamed":state_renamed,
                "statistics_metadata_renamed":stat_renamed,"metadata_primary_keys_preserved":True,
                "historical_measurement_rows_updated":0,"quick_check":"PASS"}
    except Exception:
        if db.in_transaction:
            db.rollback()
        raise
    finally:
        db.close()
