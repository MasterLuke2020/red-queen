"""Namespace candidate contract: no hardware, HA, or network access."""
from __future__ import annotations
import ast
import importlib
from pathlib import Path
import sys
import types
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "custom_components" / "red_queen"
stub = types.ModuleType("_rq_namespace_candidate_test")
stub.__path__ = [str(PACKAGE)]
sys.modules[stub.__name__] = stub
guard = importlib.import_module(stub.__name__ + ".namespace_guard")


def row(platform="red_queen", config_entry_id="entry", unique_id="red_queen_synthetic"):
    return SimpleNamespace(platform=platform, config_entry_id=config_entry_id, unique_id=unique_id)


class NamespaceCandidateTests(unittest.TestCase):
    def test_existing_rows_must_have_new_unique_identity(self):
        self.assertTrue(guard.namespace_ready([], "entry"))
        self.assertTrue(guard.namespace_ready([row()], "entry"))
        self.assertFalse(guard.namespace_ready([row(unique_id="wnhf_synthetic")], "entry"))
        self.assertFalse(guard.namespace_ready([row(unique_id=None)], "entry"))
        self.assertFalse(guard.namespace_ready([row(config_entry_id="different")], "entry"))
        self.assertFalse(guard.namespace_ready([row(platform="different")], "entry"))
        self.assertTrue(guard.namespace_ready([row(platform="template",config_entry_id="other",
                                                    unique_id="wnhf_foreign")], "entry"))

    def test_guard_runs_before_runtime_and_services(self):
        tree = ast.parse((PACKAGE / "__init__.py").read_text())
        node = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef)
                    and n.name == "async_setup_entry")
        guard_lineno = next(n.lineno for n in ast.walk(node) if isinstance(n, ast.Call)
                            and isinstance(n.func, ast.Name) and n.func.id == "namespace_ready")
        for constructor in ("RedQueenEngine", "SmartLivingRuntime", "async_register_services"):
            target = next(n.lineno for n in ast.walk(node) if isinstance(n, ast.Call)
                          and isinstance(n.func, ast.Name) and n.func.id == constructor)
            self.assertLess(guard_lineno, target)

    def test_no_old_namespace_in_active_package(self):
        for path in PACKAGE.rglob("*"):
            if path.suffix in {".py", ".json", ".yaml"} and path.is_file():
                with self.subTest(path=path.relative_to(PACKAGE)):
                    self.assertNotIn("wnhf", path.read_text().lower())
        for path in (ROOT / "configuration").glob("*.yaml"):
            self.assertNotIn("wnhf", path.read_text().lower())

    def test_new_store_and_path_contract(self):
        constants = (PACKAGE / "const.py").read_text()
        self.assertIn('REGISTRY_ROOT = ("red_queen", "house", "registry")', constants)
        self.assertIn('STORAGE_KEY = "red_queen.smart_living"',
                      (PACKAGE / "smart_living_runtime.py").read_text())
        self.assertIn('EDITOR_STORAGE_KEY = "red_queen.smart_lighting_editor"',
                      (PACKAGE / "smart_living_editor.py").read_text())
        self.assertIn('DASHBOARD_MANIFEST_STORAGE_KEY = "red_queen.dashboard"',
                      (PACKAGE / "dashboard_adapter.py").read_text())


if __name__ == "__main__":
    unittest.main()
