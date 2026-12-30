from pathlib import Path
import json
import tempfile
import unittest

from tools.rq_namespace_foreign import classify


class ForeignClassificationTests(unittest.TestCase):
    def test_group_by_provider_and_check_yaml_without_leaking_identity(self):
        with tempfile.TemporaryDirectory() as d:
            config = Path(d)
            storage = config / ".storage"
            storage.mkdir()
            (config / "custom_components" / "red_queen").mkdir(parents=True)
            data = {
                "core.config_entries": ("entries", [
                    {"domain": "red_queen", "entry_id": "rq"},
                    {"domain": "template", "entry_id": "ext"}]),
                "core.entity_registry": ("entities", [
                    {"platform": "red_queen", "config_entry_id": "rq",
                     "entity_id": "light.wnhf_owned", "unique_id": "wnhf_owned"},
                    {"platform": "template", "config_entry_id": "ext",
                     "entity_id": "sensor.wnhf_foreign", "unique_id": "wnhf_private_a"},
                    {"platform": "template", "config_entry_id": "ext",
                     "entity_id": "sensor.red_queen_foreign", "unique_id": "red_queen_private_b"},
                    {"platform": "mqtt", "entity_id": "switch.other", "unique_id": "id_wnhf_private_c"}]),
                "core.device_registry": ("devices", []),
            }
            for file, (key, value) in data.items():
                (storage / file).write_text(json.dumps({"data": {key: value}}))
            (config / "configuration.yaml").write_text("unique_id: wnhf_private_a\n")
            result = classify(config)
            self.assertEqual(result["status"], "CLASSIFICATION_ONLY")
            self.assertEqual(result["foreign_distinct_rows"], 2)
            group = next(x for x in result["foreign_groups"] if x["platform"] == "template")
            self.assertEqual(group["config_entry_domain"], "template")
            self.assertEqual(group["entity_id_target_collision"], 1)
            self.assertEqual(group["unique_id_lexically_present_in_local_yaml"], 1)
            self.assertEqual(group["candidate_yaml_paths"], ["configuration.yaml"])
            self.assertNotIn("wnhf_private_a", json.dumps(result))
            self.assertNotIn("id_wnhf_private_c", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
