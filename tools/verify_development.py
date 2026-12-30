#!/usr/bin/env python3
"""Checks the unpublished 2.0 release candidate.

This verifies candidate metadata and source, not a live HA qualification.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


for path in sorted((ROOT / "custom_components" / "red_queen").rglob("*.py")):
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as err:
        fail(f"Python syntax: {path.relative_to(ROOT)}: {err}")

for path in sorted((ROOT / "tools").glob("*.py")):
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as err:
        fail(f"Tools syntax: {path.relative_to(ROOT)}: {err}")

for path in sorted((ROOT / "custom_components" / "red_queen").rglob("*.json")):
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as err:
        fail(f"JSON validation: {path.relative_to(ROOT)}: {err}")

for path in (ROOT / "custom_components" / "red_queen").rglob("*.yaml"):
    try:
        yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as err:
        fail(f"YAML validation: {path.relative_to(ROOT)}: {err}")

manifest = json.loads(
    (ROOT / "custom_components" / "red_queen" / "manifest.json").read_text()
)
if manifest.get("domain") != "red_queen":
    fail("Technical domain must be red_queen")
if manifest.get("version") != "2.0.0-rc1":
    fail("Namespace candidate manifest version must be 2.0.0-rc1")
release = json.loads(
    (ROOT / "custom_components" / "red_queen" / "RELEASE.json").read_text(encoding="utf-8")
)
if release.get("version") != manifest.get("version"):
    fail("Manifest and release metadata versions must match")
if release.get("candidate") != "rc1":
    fail("Candidate metadata must identify rc1")
if release.get("technical_domain") != manifest.get("domain"):
    fail("Release technical domain must match manifest")
if release.get("canonical_execution_service") != "red_queen.execution_execute":
    fail("Canonical execution service must use the new domain")
if (release.get("channel"), release.get("phase"), release.get("candidate_status")) != (
    "release_candidate", "rc", "not_qualified",
):
    fail("Namespace candidate requires consistent pre-release metadata")
declared_services = yaml.safe_load(
    (ROOT / "custom_components" / "red_queen" / "services.yaml").read_text()
)
if release.get("home_assistant_service_count") != len(declared_services) or len(declared_services) != 74:
    fail("Red Queen 1.2 requires 74 declared Home Assistant services")
runtime_constants = (ROOT / "custom_components" / "red_queen" / "const.py").read_text(encoding="utf-8")
if 'VERSION = "2.0.0-rc1"' not in runtime_constants:
    fail("Runtime and manifest versions must match")
for name, expected_value in (
    ("RELEASE_CHANNEL", "release_candidate"),
    ("RELEASE_PHASE", "rc"),
):
    if f'{name} = "{expected_value}"' not in runtime_constants:
        fail(f"Runtime release contract mismatch: {name}")
if 'RELEASE_CANDIDATE = "rc1"' not in runtime_constants:
    fail("Runtime candidate does not match rc1")

profile_source = (
    ROOT / "custom_components" / "red_queen" / "release_candidate.py"
).read_text(encoding="utf-8")
for old_service in (
    '"service": "wnhf.',
    '"canonical_execution_entry": "wnhf.',
    '"productive_execution_entry": "wnhf.',
    '"legacy_execution_entry": "wnhf.',
    'f"wnhf.{service}"',
):
    if old_service in profile_source:
        fail(f"Release profile advertises legacy service namespace: {old_service}")
platform_constants = (ROOT / "custom_components" / "red_queen" / "const.py").read_text(encoding="utf-8")
for marker in ('"light"', '"select"', '"text"', '"button"'):
    if marker not in platform_constants:
        fail("Smart Living platform marker missing: " + marker)

required = (
    "smart_living_logic.py",
    "smart_living_runtime.py",
    "smart_living_messages.py",
    "select.py",
    "text.py",
    "light.py",
)
for filename in required:
    if not (ROOT / "custom_components" / "red_queen" / filename).is_file():
        fail("Missing Smart Living module: " + filename)

# Smart Living must reuse the already-tested native asyncua DALI sources.
# Prevent reintroduction of duplicate wnhf_* RGBW proxy entities in HA.
light_source = (ROOT / "custom_components" / "red_queen" / "light.py").read_text(encoding="utf-8")
light_tree = ast.parse(light_source)
if any(
    isinstance(node, ast.ClassDef) and node.name in {"WNHFSmartRGBWLight", "RedQueenSmartRGBWLight"}
    for node in light_tree.body
):
    fail("Do not register duplicate Smart Living light proxy entities")
dashboard_bindings = (ROOT / "custom_components" / "red_queen" / "dashboard_binding.py").read_text(encoding="utf-8")
for marker in ("allowed_sources", "entry.entity_id in allowed_sources", 'entry.platform != DOMAIN'):
    if marker not in dashboard_bindings:
        fail("Dashboard DALI source allowlist check missing: " + marker)

for source_path in (ROOT / "custom_components" / "red_queen").rglob("*"):
    if source_path.is_file() and source_path.suffix in {".py", ".json", ".yaml"}:
        if "wnhf" in source_path.read_text(encoding="utf-8").lower():
            fail("Legacy namespace in active package: " + str(source_path.relative_to(ROOT)))

result = subprocess.run(
    ["git", "diff", "--check", "HEAD^", "HEAD"],
    cwd=ROOT, capture_output=True, text=True, check=False,
)
if result.returncode != 0:
    fail("Git whitespace: " + result.stdout + result.stderr)

if ERRORS:
    print("Red Queen 2.0 RC1 source verification FAILED")
    for error in ERRORS:
        print("- " + error)
    sys.exit(1)

print("Red Queen 2.0 RC1 source verification PASS")
print("NOTE: This is NOT a stable-release qualification")
