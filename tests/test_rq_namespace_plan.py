"""Synthetic full-scope plan checks; no production files or live HA."""
from pathlib import Path
import hashlib
import json
import sqlite3
import tempfile
import unittest

from tools.rq_namespace_plan import prepare, identity_plan, PlanError, recorder_preflight


def fixture(config):
    (config/"custom_components"/"red_queen").mkdir(parents=True)
    (config/"wnhf").mkdir()
    (config/"packages"/"wnhf").mkdir(parents=True)
    storage=config/".storage"; storage.mkdir()
    entries=[{"domain":"red_queen","entry_id":"rq","data":{"description":"WNHF Home"}}]
    entities=[
        {"entity_id":"light.wnhf_lamp","unique_id":"wnhf_lamp","platform":"red_queen","config_entry_id":"rq","id":"opaque-e1","device_id":"dev"},
        {"entity_id":"sensor.red_queen_status","unique_id":"wnhf_status","platform":"red_queen","config_entry_id":"rq","id":"opaque-e2"},
        {"entity_id":"automation.wnhf_local","unique_id":"wnhf_local","platform":"automation","id":"opaque-e3","config_entry_id":None,"name":"WNHF Local"},
        {"entity_id":"input_datetime.wnhf_helper","unique_id":"wnhf_helper","platform":"input_datetime","id":"opaque-e4","config_entry_id":None},
    ]
    devices=[{"id":"dev","identifiers":[["red_queen","framework"]],"config_entries":["rq"],"name":"WNHF Device"}]
    for filename,key,rows in [("core.config_entries","entries",entries),("core.entity_registry","entities",entities),("core.device_registry","devices",devices)]:
        (storage/filename).write_text(json.dumps({"data":{key:rows}}))
    (storage/"wnhf.dashboard").write_text(json.dumps({"key":"wnhf.dashboard","data":{"entity_id":"light.wnhf_lamp"}}))
    (storage/"input_datetime").write_text(json.dumps({"data":{"items":[{"id":"wnhf_helper","name":"WNHF Helper"}]}}))
    (storage/"lovelace.red-queen").write_text(json.dumps({"data":{"entity":"light.wnhf_lamp"}}))
    (storage/"core.restore_state").write_text(json.dumps({"data":[{"state":{"entity_id":"automation.wnhf_local","attributes":{"id":"wnhf_local"}}}]}))
    (storage/"trace.saved_traces").write_text(json.dumps({"data":{"legacy":"wnhf_local"}}))
    (config/"packages"/"wnhf"/"wnhf_local.yaml").write_text("automation:\n  - id: wnhf_local\n    alias: WNHF Local\n")
    (config/"configuration.yaml").write_text("homeassistant:\n  packages: !include_dir_named packages\n")
    (config/"wnhf"/"smart_living.yaml").write_text("quiet_entity_id: light.wnhf_lamp\n")
    return entries,entities,devices


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.config=self.root/"config"
        self.data=fixture(self.config)

    def test_complete_zero_write_plan(self):
        before={str(p.relative_to(self.config)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.config.rglob("*") if p.is_file()}
        result=prepare(self.config,expected_rq=2,expected_local=2)
        self.assertEqual(result["status"],"PLAN_ONLY",result)
        self.assertEqual(result["identity"]["unique_ids_total"],4)
        self.assertEqual(result["identity"]["entity_ids_total"],3)
        self.assertEqual(result["definition_evidence"]["rows_with_local_definition_candidate"],2)
        self.assertEqual(result["definition_evidence"]["unresolved"],[])
        self.assertEqual(len(result["directory_plan"]),2)
        self.assertEqual(result["historical_excluded"][0]["path"],".storage/trace.saved_traces")
        self.assertEqual(before,{str(p.relative_to(self.config)):hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in self.config.rglob("*") if p.is_file()})
        self.assertNotIn("opaque-e1",json.dumps(result))

    def test_scope_and_collision_blockers(self):
        entries,entities,devices=self.data
        entities.append({"entity_id":"light.red_queen_lamp","unique_id":"red_queen_lamp","platform":"other"})
        with self.assertRaises(PlanError): identity_plan(entries,entities,devices)
        entities.pop()
        entities.append({"entity_id":"light.wnhf_other","unique_id":"wnhf_other","platform":"mqtt"})
        with self.assertRaises(PlanError): identity_plan(entries,entities,devices)

    def test_unresolved_foreign_definition(self):
        (self.config/".storage"/"input_datetime").unlink()
        result=prepare(self.config)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertEqual(len(result["definition_evidence"]["unresolved"]),1)

    def test_sensitive_key_blocks(self):
        (self.config/"packages"/"wnhf"/"secret_ref.yaml").write_text("password: !secret wnhf_password\n")
        result=prepare(self.config)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertNotIn("wnhf_password",json.dumps(result))

    def test_directory_conflict_blocks(self):
        (self.config/"packages"/"red_queen").mkdir()
        result=prepare(self.config)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertTrue(any(isinstance(x,dict) and x["reason"]=="Directory target already exists" for x in result["blockers"]))

    def make_db(self):
        path=self.root/"history.db"
        with sqlite3.connect(path) as db:
            db.executescript("""
                CREATE TABLE states_meta(metadata_id INTEGER PRIMARY KEY, entity_id TEXT UNIQUE);
                CREATE TABLE statistics_meta(id INTEGER PRIMARY KEY, statistic_id TEXT UNIQUE, source TEXT);
                INSERT INTO states_meta VALUES(10,'light.wnhf_lamp');
                INSERT INTO statistics_meta VALUES(20,'light.wnhf_lamp','recorder');
            """)
        return path

    def test_recorder_readonly_preserves_bytes(self):
        db=self.make_db()
        before=db.read_bytes()
        result=recorder_preflight(db,{"light.wnhf_lamp":"light.red_queen_lamp"})
        self.assertEqual(result["status"],"METADATA_PREFLIGHT_ONLY")
        self.assertEqual(result["states_metadata_to_rename"],1)
        self.assertEqual(result["statistics_metadata_to_rename"],1)
        self.assertEqual(db.read_bytes(),before)

    def test_recorder_collision_blocks(self):
        db=self.make_db()
        with sqlite3.connect(db) as con:
            con.execute("INSERT INTO states_meta VALUES(11,'light.red_queen_lamp')")
        result=prepare(self.config,recorder=db)
        self.assertEqual(result["status"],"BLOCKED")
        self.assertEqual(result["recorder"]["state_both_present"],1)


if __name__=="__main__":
    unittest.main()
