"""Copy-only transaction fixture, never a production HA install."""
from __future__ import annotations
from pathlib import Path
import tempfile
import json
import sqlite3
import shutil
import unittest
from unittest.mock import patch

from tools.rq_namespace_plan import prepare, PlanError
from tools.rq_namespace_stage import stage_copy, tree_manifest, validate_yaml_change, VERSION, PACKAGE_FILES
from test_rq_namespace_plan import fixture


class StageCopyTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.backup=self.root/"backup"
        self.stage=self.root/"staged"
        fixture(self.backup)
        self.storage=self.backup/".storage"
        # Historic backup files must never be treated as active configuration.
        self.histories={
            "core.device_registry.20260914_123000.migration_backup":b'{"data":"wnhf_original"}',
            "core.entity_registry.backup_security_cleanup":b'{"data":"wnhf_original"}',
            "core.restore_state.backup_security_cleanup":b'{"data":"wnhf_original"}',
        }
        for path,raw in self.histories.items():
            (self.storage/path).write_bytes(raw)
        (self.backup/"nexus").mkdir()
        (self.backup/"nexus"/"nexus-control.yaml").write_text("entity_id: light.wnhf_lamp\n")
        (self.backup/"wnhf"/"untouched.bin").write_bytes(b"untouched content")
        (self.backup/"custom_components"/"red_queen"/"manifest.json").write_text(json.dumps({"domain":"red_queen","version":"1.2.0"}))
        (self.backup/"custom_components"/"red_queen"/"old.py").write_text("OLD='wnhf'\n")
        self.package=self.root/"package"
        self.package.mkdir()
        (self.package/"manifest.json").write_text(json.dumps({"domain":"red_queen","version":VERSION}))
        (self.package/"const.py").write_text("DOMAIN='red_queen'\n")
        self.receipt=self.root/"private.json"
        with sqlite3.connect(self.backup/"home-assistant_v2.db") as db:
            db.executescript("""
            CREATE TABLE states_meta(metadata_id INTEGER PRIMARY KEY, entity_id TEXT UNIQUE);
            CREATE TABLE statistics_meta(id INTEGER PRIMARY KEY,statistic_id TEXT UNIQUE,source TEXT);
            CREATE TABLE states(state_id INTEGER PRIMARY KEY,metadata_id INTEGER REFERENCES states_meta(metadata_id),entity_id TEXT);
            CREATE TABLE statistics(id INTEGER PRIMARY KEY,metadata_id INTEGER REFERENCES statistics_meta(id),mean REAL);
            INSERT INTO states_meta VALUES(10,'light.wnhf_lamp');
            INSERT INTO states_meta VALUES(11,'automation.wnhf_local');
            INSERT INTO states_meta VALUES(12,'input_datetime.wnhf_helper');
            INSERT INTO statistics_meta VALUES(20,'light.wnhf_lamp','recorder');
            INSERT INTO states VALUES(100,10,NULL);
            INSERT INTO statistics VALUES(200,20,1.25);
            """)
        self.plan=prepare(self.backup,expected_rq=2,expected_local=2,
                          recorder=self.backup/"home-assistant_v2.db")
        self.assertEqual(self.plan["status"],"PLAN_ONLY",self.plan)

    def invoke(self,**kwargs):
        options=dict(expected_rq=2,expected_local=2,expected_entity_ids=3,
                     expected_unique_ids=4,expected_files=self.plan["file_count"],
                     approved_stale=frozenset())
        options.update(kwargs)
        with patch("tools.rq_namespace_stage.PACKAGE_FILES",2):
            return stage_copy(self.backup,self.stage,self.package,self.receipt,**options)

    def test_complete_stage_keeps_backup_and_history(self):
        digest=tree_manifest(self.backup)
        result=self.invoke()
        self.assertEqual(result["status"],"STAGE_READY_NOT_INSTALLED")
        self.assertEqual(tree_manifest(self.backup),digest)
        self.assertEqual(result["active_legacy_references"],0)
        self.assertEqual(result["historical_files_preserved"],4)
        for path,raw in self.histories.items():
            self.assertEqual((self.stage/".storage"/path).read_bytes(),raw)
        self.assertFalse((self.stage/"wnhf").exists())
        self.assertTrue((self.stage/"red_queen"/"untouched.bin").is_file())
        self.assertTrue((self.stage/"packages"/"red_queen"/"red_queen_local.yaml").is_file())
        self.assertIn("light.red_queen_lamp",(self.stage/"nexus"/"nexus-control.yaml").read_text())
        self.assertEqual(self.receipt.stat().st_mode & 0o777,0o600)
        receipt=json.loads(self.receipt.read_text())
        self.assertEqual(receipt["entity_id_map"]["light.wnhf_lamp"],"light.red_queen_lamp")
        self.assertNotEqual(receipt["nexus_dashboard"]["old_sha256"],receipt["nexus_dashboard"]["new_sha256"])
        with sqlite3.connect(self.stage/"home-assistant_v2.db") as db:
            self.assertEqual(db.execute("SELECT metadata_id,entity_id FROM states_meta WHERE metadata_id=10").fetchone(),(10,"light.red_queen_lamp"))
            self.assertEqual(db.execute("SELECT * FROM states").fetchall(),[(100,10,None)])

    def test_complete_real_candidate_package_on_synthetic_backup(self):
        # Exercise the actual tracked integration, not the two-file fixture.
        # No HA runtime, Docker, external hardware or site data.
        package = Path(__file__).resolve().parents[1] / "custom_components" / "red_queen"
        shutil.rmtree(self.package)
        shutil.copytree(package, self.package, ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", "*.pyo"))
        actual = sum(p.is_file() for p in self.package.rglob("*"))
        self.assertEqual(actual, PACKAGE_FILES)
        original = tree_manifest(self.backup)
        result = stage_copy(
            self.backup, self.stage, self.package, self.receipt,
            expected_rq=2, expected_local=2, expected_entity_ids=3,
            expected_unique_ids=4, expected_files=self.plan["file_count"],
            approved_stale=frozenset())
        self.assertEqual(result["status"], "STAGE_READY_NOT_INSTALLED")
        self.assertEqual(tree_manifest(self.backup), original)
        staged = self.stage / "custom_components" / "red_queen"
        self.assertEqual(
            {p.relative_to(staged): p.read_bytes() for p in staged.rglob("*") if p.is_file()},
            {p.relative_to(self.package): p.read_bytes() for p in self.package.rglob("*") if p.is_file()})
        self.assertEqual(json.loads((staged / "manifest.json").read_text())["version"], VERSION)

    def test_closed_wal_database_backup_is_never_opened(self):
        # HA Recorder uses WAL. A cleanly closed WAL-mode database can have
        # no sidecars. SQLite mode=ro would create -wal/-shm on this backup.
        path=self.backup/"home-assistant_v2.db"
        db=sqlite3.connect(path)
        try:
            self.assertEqual(db.execute("PRAGMA journal_mode=WAL").fetchone()[0],"wal")
        finally:
            db.close()
        self.assertFalse(Path(str(path)+"-wal").exists())
        self.assertFalse(Path(str(path)+"-shm").exists())
        initial=tree_manifest(self.backup)
        result=self.invoke()
        self.assertEqual(result["status"],"STAGE_READY_NOT_INSTALLED")
        self.assertEqual(result["recorder"]["states_metadata_renamed"],3)
        self.assertEqual(result["recorder"]["statistics_metadata_renamed"],1)
        self.assertEqual(tree_manifest(self.backup),initial)
        self.assertFalse(Path(str(path)+"-wal").exists())
        self.assertFalse(Path(str(path)+"-shm").exists())

    def test_recorder_collision_still_blocks_without_opening_backup(self):
        path=self.backup/"home-assistant_v2.db"
        db=sqlite3.connect(path)
        try:
            db.execute("INSERT INTO states_meta VALUES(99,'light.red_queen_lamp')")
            db.commit()
        finally:
            db.close()
        initial=tree_manifest(self.backup)
        with self.assertRaisesRegex(PlanError,"Recorder target metadata already exists"):
            self.invoke()
        self.assertEqual(tree_manifest(self.backup),initial)
        self.assertFalse(self.stage.exists())
        self.assertFalse(self.receipt.exists())

    def test_file_count_disagreement_blocks_before_stage(self):
        with self.assertRaises(PlanError): self.invoke(expected_files=999)
        self.assertFalse(self.stage.exists())
        self.assertFalse(self.receipt.exists())

    def test_yaml_collision(self):
        with self.assertRaises(PlanError):
            validate_yaml_change("wnhf_key: 1\nred_queen_key: 2\n",
                                 "red_queen_key: 1\nred_queen_key: 2\n")

    def test_orphan_confirmation_exact(self):
        (self.storage/"input_datetime").unlink()
        blocked=prepare(self.backup)
        self.assertEqual(blocked["status"],"BLOCKED")
        accepted=prepare(self.backup,approved_stale=frozenset({"input_datetime.wnhf_helper"}))
        self.assertEqual(accepted["status"],"PLAN_ONLY")
        wrong=prepare(self.backup,approved_stale=frozenset({"input_datetime.wnhf_other"}))
        self.assertEqual(wrong["status"],"BLOCKED")


if __name__=="__main__":
    unittest.main()
