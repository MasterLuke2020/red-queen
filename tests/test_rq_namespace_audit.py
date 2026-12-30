"""Synthetic, privacy-safe fixtures for the post-1.2 namespace inventory."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools.rq_namespace_audit import audit, identity_report


def fixture():
    entries = [{"domain": "red_queen", "entry_id": "rq"}]
    entities = [
        {"entity_id": "light.wnhf_synthetic", "platform": "red_queen",
         "unique_id": "wnhf_synthetic", "config_entry_id": "rq", "id": "immutable1"},
        {"entity_id": "sensor.room_red_queen_status", "platform": "red_queen",
         "unique_id": "wnhf_status", "config_entry_id": "rq", "id": "immutable2"},
        {"entity_id": "sensor.other_wnhf_metric", "platform": "external",
         "unique_id": "wnhf_external", "config_entry_id": "other", "id": "immutable3"},
    ]
    devices = [{"id": "immutable-dev", "identifiers": [["red_queen", "room:synthetic"]],
                "config_entries": ["rq"]}]
    return entries, entities, devices


def write_json(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value), encoding="utf-8")


class IdentityAuditTests(unittest.TestCase):
    def test_owner_only_and_unique_id_counts(self):
        counts, mapping, blockers, review = identity_report(*fixture())
        self.assertEqual(blockers, [])
        self.assertEqual(counts["red_queen_entities"], 2)
        self.assertEqual(counts["red_queen_devices"], 1)
        self.assertEqual(counts["owned_unique_ids_to_rename"], 2)
        self.assertEqual(counts["owned_entity_ids_to_rename"], 1)
        self.assertEqual(counts["foreign_entity_ids_with_legacy_token"], 1)
        self.assertEqual(counts["foreign_unique_ids_with_legacy_token"], 1)
        self.assertEqual(mapping, {"light.wnhf_synthetic": "light.red_queen_synthetic"})
        self.assertTrue(review)

    def test_collisions_abort(self):
        entries, entities, devices = fixture()
        entities.append({"entity_id": "light.red_queen_synthetic", "platform": "red_queen",
                         "unique_id": "red_queen_synthetic", "config_entry_id": "rq"})
        counts, _, blockers, _ = identity_report(entries, entities, devices)
        self.assertEqual(counts["entity_id_target_collisions"], 1)
        self.assertEqual(counts["unique_id_target_collisions"], 1)
        self.assertTrue(blockers)

    def test_mixed_ownership_aborts(self):
        entries, entities, devices = fixture()
        entities[0]["config_entry_id"] = "other"
        counts, _, blockers, _ = identity_report(entries, entities, devices)
        self.assertEqual(counts["red_queen_wrong_entry"], 1)
        self.assertTrue(blockers)

    def test_legacy_integration_domain_blocks(self):
        entries, entities, devices = fixture()
        entries.append({"domain": "wnhf", "entry_id": "old"})
        _, _, blockers, _ = identity_report(entries, entities, devices)
        self.assertTrue(blockers)

    def test_device_identifier_collision(self):
        entries, entities, devices = fixture()
        devices[0]["identifiers"] = [["red_queen", "room:wnhf_test"]]
        devices.append({"identifiers": [["red_queen", "room:red_queen_test"]], "config_entries":["rq"]})
        counts, _, blockers, _ = identity_report(entries, entities, devices)
        self.assertEqual(counts["device_identifier_target_collisions"], 1)
        self.assertTrue(blockers)


class FilesystemAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / "config"
        self.nexus = self.root / "nexus"
        entries, entities, devices = fixture()
        for filename, key, value in (
            ("core.config_entries", "entries", entries),
            ("core.entity_registry", "entities", entities),
            ("core.device_registry", "devices", devices),
        ):
            write_json(self.config/".storage"/filename, {"data": {key: value}})
        (self.config / "custom_components" / "red_queen").mkdir(parents=True)
        (self.config / "wnhf").mkdir()
        (self.config / "wnhf" / "smart_living.yaml").write_text("light.wnhf_synthetic", encoding="utf-8")
        (self.config / "automations.yaml").write_text("entity_id: light.wnhf_synthetic\n", encoding="utf-8")
        (self.config / "home-assistant_v2.db").write_bytes(b"synthetic-not-an-sqlite-database")
        (self.config / "secrets.yaml").write_text("secret: wnhf_SUPER_SECRET", encoding="utf-8")
        write_json(self.config / ".storage" / "wnhf.smart_lighting_editor", {"data":{"scenes":[]}})
        self.nexus.mkdir()
        (self.nexus / "bindings.json").write_text('{"entity": "light.wnhf_synthetic"}', encoding="utf-8")

    def snapshot(self):
        return {str(p.relative_to(self.root)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.root.rglob("*") if p.is_file()}

    def test_audit_has_no_writes_and_does_not_disclose_values(self):
        before = self.snapshot()
        result = audit(self.config, self.nexus)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(result["status"], "INVENTORY_ONLY")
        self.assertEqual(result["production_writes"], 0)
        self.assertEqual(result["registry"]["owned_unique_ids_to_rename"], 2)
        self.assertEqual(result["scans"]["ha"]["skipped"]["database_not_opened"], 1)
        self.assertEqual(result["scans"]["ha"]["skipped"]["sensitive_file"], 1)
        self.assertEqual(result["scans"]["nexus"]["files"][0]["owned_entity_references"], 1)
        serialized = json.dumps(result)
        self.assertNotIn("SUPER_SECRET", serialized)
        self.assertNotIn("light.wnhf_synthetic", serialized)
        self.assertNotIn("immutable1", serialized)

    def test_dual_paths_block(self):
        (self.config / "red_queen").mkdir()
        result = audit(self.config)
        self.assertEqual(result["status"], "BLOCKED")

    def test_dual_store_keys_block(self):
        write_json(self.config / ".storage" / "red_queen.smart_lighting_editor", {"data":{}})
        self.assertEqual(audit(self.config)["status"], "BLOCKED")

    def test_missing_registry_blocks(self):
        (self.config / ".storage" / "core.entity_registry").unlink()
        self.assertEqual(audit(self.config)["status"], "BLOCKED")

    def test_symlink_candidate_not_read(self):
        secret = self.root / "outside.yaml"
        secret.write_text("wnhf_PRIVATE", encoding="utf-8")
        (self.config / "linked.yaml").symlink_to(secret)
        result = audit(self.config)
        self.assertTrue(result["review"])
        self.assertEqual(result["scans"]["ha"]["read_errors"], 1)
        self.assertNotIn("PRIVATE", json.dumps(result))

    def test_invalid_unicode_candidate_reports_limit(self):
        (self.config / "broken.yaml").write_bytes(b"\xff")
        self.assertEqual(audit(self.config)["scans"]["ha"]["read_errors"], 1)


if __name__ == "__main__":
    unittest.main()
