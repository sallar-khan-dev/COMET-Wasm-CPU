#!/usr/bin/env python3
"""Verify retained evidence, reversible editorial changes and frozen V2 provenance."""
import csv
import base64
from functools import lru_cache
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def manifest():
    with (ROOT / "provenance/FILES.tsv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

@lru_cache(maxsize=1)
def editorial_changes():
    return json.loads((ROOT / "provenance/EDITORIAL_RENAMES.json").read_text())

def reverse_edits(data, edits):
    """Restore original bytes using non-overlapping offsets in the revised value."""
    chunks = []
    last = 0
    for offset, length, original in edits:
        if offset < last or length <= 0 or offset + length > len(data):
            raise SystemExit("Invalid editorial edit offset")
        chunks.extend((data[last:offset], base64.b64decode(original, validate=True)))
        last = offset + length
    chunks.append(data[last:])
    return b"".join(chunks)

def original_path(row):
    edit = editorial_changes()["retained_files"].get(row["publication_path"], {})
    return reverse_edits(row["original_path"].encode("utf-8"), edit.get("source_path_edits", [])).decode("utf-8")

def original_bytes(row):
    p = ROOT / row["publication_path"]
    data = p.read_bytes()
    edit = editorial_changes()["retained_files"].get(row["publication_path"])
    if edit is not None:
        if len(data) != edit["publication_bytes"] or hashlib.sha256(data).hexdigest() != edit["publication_sha256"]:
            raise SystemExit(f"REVISED FILE INTEGRITY FAILURE: {row['publication_path']}")
        data = reverse_edits(data, edit["content_edits"])
    if len(data) != int(row["bytes"]) or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise SystemExit(f"ORIGINAL EVIDENCE INTEGRITY FAILURE: {row['publication_path']}")
    return data

def verify():
    rows = manifest()
    original = {original_path(r): r for r in rows}
    if len(original) != len(rows):
        raise SystemExit("Duplicate original paths in manifest")
    for r in rows:
        original_bytes(r)
    checkpoint = json.loads((ROOT / "results/wp5-scheduler/wp5_scheduler_v2/finalisation/SCHEDULER_CHECKPOINT.json").read_text())
    if checkpoint.get("scheduler_logic_frozen") is not True:
        raise SystemExit("Scheduler freeze not recorded")
    recovery = json.loads((ROOT / "provenance/FROZEN_SOURCE_RECOVERY.json").read_text())
    route = ROOT / recovery["canonical_frozen_path"]
    historical = (ROOT / recovery["original_snapshot_path"]).read_bytes()
    patch = recovery["replace_once"]
    old_text = patch["original_text"].encode("utf-8")
    new_text = patch["recovered_text"].encode("utf-8")
    if historical.count(old_text) != 1 or historical.replace(old_text, new_text, 1) != route.read_bytes():
        raise SystemExit("Frozen route source reconstruction differs from its documented transformation")
    if digest(route) != recovery["expected_frozen_sha256"]:
        raise SystemExit("Recovered frozen route source differs from its checkpoint SHA-256")
    omitted = []
    for path, expected in checkpoint["sha256"].items():
        if path == recovery["original_path"]:
            if digest(route) != expected:
                raise SystemExit(f"FROZEN CHECKSUM MISMATCH: {path}")
            continue
        if path not in original:
            omitted.append(path)
            continue
        if original[path]["sha256"] != expected:
            raise SystemExit(f"FROZEN CHECKSUM MISMATCH: {path}")
    profile = ROOT / "results/wp6-final-evaluation/WP6_SPARSE_PROFILES.json"
    prospective = json.loads((ROOT / "results/wp6-final-evaluation/heldout/PROSPECTIVE_DECISIONS.json").read_text())
    if digest(profile) != prospective["profile_sha256"]:
        raise SystemExit("Sparse profile SHA-256 mismatch")
    print(f"PASS: {len(rows)} retained original file checksums (after reversal of documented editorial edits where applicable)")
    print(f"PASS: {len(editorial_changes()['retained_files'])} editorial provenance entries")
    print(f"PASS: {len(checkpoint['sha256']) - len(omitted)} available frozen checkpoint entries (including recovered route source)")
    print("PASS: reconstructed routes.rs matches the frozen source SHA-256; original committed file preserved separately")
    print("PASS: sparse held-out profile matches prospective decision hash")
    for path in omitted:
        print(f"NOT INCLUDED (original binary/artifact): {path}")
    return {"retained_original_files_verified": len(rows), "editorial_provenance_entries_verified": len(editorial_changes()["retained_files"]), "frozen_entries_verified": len(checkpoint["sha256"]) - len(omitted), "frozen_entries_not_included": omitted, "sparse_profile_sha256_verified": True, "frozen_route_reconstruction_sha256_verified": True}

if __name__ == "__main__":
    verify()
