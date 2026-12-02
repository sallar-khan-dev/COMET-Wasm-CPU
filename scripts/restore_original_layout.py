#!/usr/bin/env python3
"""Reconstruct selected source-relative paths without overwriting an existing directory."""
import argparse
import json
import shutil
from pathlib import Path
from verify_artifact import ROOT, manifest, verify, original_path, original_bytes

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", required=True, type=Path)
    parser.add_argument("--frozen-source", action="store_true", help="Use recovered checkpoint-matching route source instead of the older original committed route")
    args = parser.parse_args()
    destination = args.dest.expanduser().resolve()
    if destination.exists():
        raise SystemExit(f"Destination already exists; refusing to overwrite: {destination}")
    if ROOT == destination or ROOT in destination.parents:
        raise SystemExit("Choose a destination outside the curated repository")
    verify()
    destination.mkdir(parents=True)
    rows = manifest()
    for row in rows:
        relative = Path(original_path(row))
        if relative.is_absolute() or ".." in relative.parts:
            raise SystemExit(f"Invalid original path: {relative}")
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(original_bytes(row))
        shutil.copymode(ROOT / row["publication_path"], target)
    if args.frozen_source:
        recovery = json.loads((ROOT / "provenance/FROZEN_SOURCE_RECOVERY.json").read_text())
        shutil.copy2(ROOT / recovery["canonical_frozen_path"], destination / recovery["original_path"])
        print("Applied the documented, checksum-matching frozen route source.")
    print(f"Restored {len(rows)} selected files to {destination}")
    print("This is not a full HPC workspace. Original raw records, executables and Docker images are not restored.")

if __name__ == "__main__":
    main()
