from pathlib import Path
import sqlite3
import tempfile
import shutil
import unittest

from tools.rq_namespace_recorder import migrate_recorder_copy
from tools.rq_namespace_plan import PlanError


class RecorderCopyTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root=Path(self.temp.name)
        self.backup=root/"backup.db"
        self.copy=root/"copy.db"
        with sqlite3.connect(self.backup) as db:
            db.executescript("""
            CREATE TABLE states_meta(metadata_id INTEGER PRIMARY KEY, entity_id TEXT UNIQUE);
            CREATE TABLE statistics_meta(id INTEGER PRIMARY KEY,statistic_id TEXT UNIQUE,source TEXT);
            CREATE TABLE states(state_id INTEGER PRIMARY KEY,metadata_id INTEGER REFERENCES states_meta(metadata_id),entity_id TEXT);
            CREATE TABLE statistics(id INTEGER PRIMARY KEY,metadata_id INTEGER REFERENCES statistics_meta(id),mean REAL);
            INSERT INTO states_meta VALUES(10,'sensor.wnhf_x');
            INSERT INTO statistics_meta VALUES(20,'sensor.wnhf_x','recorder');
            INSERT INTO states VALUES(100,10,NULL);
            INSERT INTO statistics VALUES(200,20,1.25);
            """)
        shutil.copy2(self.backup,self.copy)
        self.mapping={"sensor.wnhf_x":"sensor.red_queen_x"}

    def test_only_metadata_names_change(self):
        before=self.backup.read_bytes()
        result=migrate_recorder_copy(self.backup,self.copy,self.mapping)
        self.assertEqual(self.backup.read_bytes(),before)
        self.assertEqual(result["states_metadata_renamed"],1)
        self.assertEqual(result["statistics_metadata_renamed"],1)
        with sqlite3.connect(self.copy) as db:
            self.assertEqual(db.execute("SELECT * FROM states_meta").fetchall(),[(10,"sensor.red_queen_x")])
            self.assertEqual(db.execute("SELECT * FROM statistics_meta").fetchall(),[(20,"sensor.red_queen_x","recorder")])
            self.assertEqual(db.execute("SELECT * FROM states").fetchall(),[(100,10,None)])
            self.assertEqual(db.execute("SELECT * FROM statistics").fetchall(),[(200,20,1.25)])

    def test_no_live_or_same_file(self):
        with self.assertRaises(PlanError): migrate_recorder_copy(self.backup,self.backup,self.mapping)

    def test_changed_copy_fails(self):
        with sqlite3.connect(self.copy) as db:
            db.execute("INSERT INTO states_meta VALUES(12,'sensor.unrelated')")
        with self.assertRaises(PlanError): migrate_recorder_copy(self.backup,self.copy,self.mapping)

    def test_target_collision_rolls_back(self):
        with sqlite3.connect(self.backup) as db:
            db.execute("INSERT INTO states_meta VALUES(11,'sensor.red_queen_x')")
        shutil.copy2(self.backup,self.copy)
        with self.assertRaises(PlanError): migrate_recorder_copy(self.backup,self.copy,self.mapping)
        with sqlite3.connect(self.copy) as db:
            self.assertEqual(db.execute("SELECT entity_id FROM states_meta WHERE metadata_id=10").fetchone()[0],"sensor.wnhf_x")

    def test_unlinked_legacy_history_blocks(self):
        with sqlite3.connect(self.backup) as db:
            db.execute("INSERT INTO states VALUES(101,NULL,'sensor.wnhf_x')")
        shutil.copy2(self.backup,self.copy)
        with self.assertRaises(PlanError): migrate_recorder_copy(self.backup,self.copy,self.mapping)

if __name__=="__main__":
    unittest.main()
