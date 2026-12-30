#!/usr/bin/env python3
"""Build the exact committed 2.0 RC package without deploying or publishing."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "custom_components/red_queen/"
VERSION = "2.0.0-rc1"
FILE_COUNT = 196


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    out = args.out_dir.resolve()
    if out == ROOT or (ROOT / "custom_components").resolve() in out.parents:
        parser.error("Output must be outside the integration package")
    if git("status", "--porcelain", "--untracked-files=all"):
        raise SystemExit("Refusing to build from a dirty checkout")
    head = git("rev-parse", "HEAD").decode().strip()
    paths = git("ls-tree", "-r", "--name-only", "-z", head, "--", PREFIX).decode().split("\0")
    paths = [p for p in paths if p]
    if len(paths) != FILE_COUNT or any("__pycache__" in p or p.endswith(".pyc") for p in paths):
        raise SystemExit("Unexpected committed package contents")
    manifest = json.loads(git("show", f"{head}:{PREFIX}manifest.json"))
    release = json.loads(git("show", f"{head}:{PREFIX}RELEASE.json"))
    if (manifest["domain"], manifest["version"], release["version"],
        release["channel"], release["phase"], release["candidate"],
        release["candidate_status"]) != (
        "red_queen", VERSION, VERSION, "release_candidate", "rc", "rc1", "not_qualified"
    ):
        raise SystemExit("Release candidate metadata mismatch")
    out.mkdir(parents=True, exist_ok=True)
    name = f"red_queen_{VERSION}.zip"
    target = out / name
    # Exclusive output creation prevents silently replacing another candidate.
    raw = git("archive", "--format=zip", head, PREFIX.rstrip("/"))
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        files = [entry for entry in archive.infolist() if not entry.is_dir()]
        if archive.testzip() is not None or len(files) != FILE_COUNT or {e.filename for e in files} != set(paths):
            raise SystemExit("Archive inventory/CRC mismatch")
        for entry in files:
            if (entry.external_attr >> 16) & 0o170000 == 0o120000:
                raise SystemExit("Archive contains symbolic links")
            if archive.read(entry) != git("show", f"{head}:{entry.filename}"):
                raise SystemExit("Archive differs from Git tree")
    sha = hashlib.sha256(raw).hexdigest()
    with target.open("xb") as file:
        file.write(raw)
    with (out / (name + ".sha256")).open("x", encoding="utf-8") as file:
        file.write(f"{sha}  {name}\n")
    receipt = {"status": "UNPUBLISHED_CANDIDATE", "source_commit": head,
               "version": VERSION, "package_files": FILE_COUNT,
               "bytes": len(raw), "sha256": sha}
    with (out / f"red_queen_{VERSION}.json").open("x", encoding="utf-8") as file:
        json.dump(receipt, file, indent=2)
        file.write("\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
