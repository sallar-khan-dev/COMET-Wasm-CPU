# COMET-Wasm-CPU portable review tools

These tools were added during curation. All use Python's standard library and read the archived source/evidence without changing it.

| Tool | Purpose |
|---|---|
| `verify_artifact.py` | Verify revised-file hashes, recovered original file hashes, frozen source checksums and held-out profile hash |
| `replay_admission.py` | Reproduce full COMET choices, policy summaries and three ablations against archived held-out observations |
| `review.sh` | Run both checks and original Python unit tests |
| `restore_original_layout.py` | Recover selected original files and original names into a separate directory; optional `--frozen-source` installs the recovered frozen route |

From the repository root, run `bash scripts/review.sh`. The replay is deterministic; it does not launch containers or live inference, alter the frozen scheduler or constitute additional experimental repetitions.
