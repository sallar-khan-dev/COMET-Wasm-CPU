# COMET-Wasm-CPU reproduction guide

## Level 1 — Inspect and reproduce reported policy comparisons (tested)

Python 3.9+ is sufficient. From the repository root:

```bash
python3 scripts/verify_artifact.py
python3 scripts/replay_admission.py
bash scripts/review.sh
```

The checks verify the SHA-256 of every retained original file after reversing documented editorial changes where applicable, replay the frozen full scheduler and the three ablations on the 108 archived scenarios, compare their policy metrics with the final recorded results, and run the original scheduler/trace unit tests. No network, live inference, Docker or HPC access is required. The review uses archived measurements rather than independent experimental repetitions.

The Python unit tests can also run directly:

```bash
cd src
python3 -m unittest research_enhancement.tests.test_scheduler_v2 \
  research_enhancement.tests.test_trace \
  research_enhancement.v2_workloads.test_generate_trace -v
```

## Level 2 — Inspect or rebuild the serving source (not recompiled during curation)

The Rust source and original Cargo lockfiles are included. The committed `routes.rs` was stale relative to the frozen checkpoint; the exact checkpoint-matching source was recovered and verified. See [source recovery](../provenance/FROZEN_SOURCE_RECOVERY.json). In an appropriate Rust/Linux environment, try:

```bash
cd src
rustup target add wasm32-unknown-unknown
cargo build --locked --release --manifest-path serving/common_ingress/Cargo.toml
cargo build --locked --release --manifest-path research_enhancement/v2_loadgen/Cargo.toml
```

These are source-build commands, not a certified deployment recipe. The original hardware snapshots are in [`environment/`](environment/), and the exact serving configuration, binary hashes and image identities are in the campaign manifests. Rust and Cargo versions are recorded in the source snapshot; use the relevant campaign's recorded environment rather than assuming a contemporary compiler is identical. Python's original dependency list is in [`../src/requirements.txt`](../src/requirements.txt) and is not fully pinned. Docker image digests are identifiers, not included images.

## Level 3 — Original HPC campaign reproduction (requires the original environment)

The original experiment scripts contain fixed paths, CPU affinity, container image IDs, expected binary hashes and raw-evidence dependencies. For example, the held-out campaign uses the original `/home/sallar/wasiMultitenant` workspace, the Rust common ingress on loopback, and a compiled load generator. Do not edit the frozen source or bypass historical hash checks merely to make a run appear valid.

To reconstruct the original relative layout of the **selected files only**, in a separate empty directory:

```bash
python3 scripts/restore_original_layout.py --dest ../COMET-Wasm-selected-original-layout --frozen-source
```

The `--frozen-source` flag installs the recovered checksum-matching route file; omit the flag to reconstruct the older committed archive version exactly. The full original source commit can be recovered independently:

```bash
git clone https://github.com/sallar-khan-dev/COMET-Wasm.git COMET-Wasm-original
cd COMET-Wasm-original
git checkout --detach e204cccf3d049bc99821a410baca258bc1aef2b0
```

The Git commit does not necessarily contain every raw record or compiled artifact from the HPC workspace. Exact live reruns require the preserved original raw data, environment, model artifacts, image builds and original binary hashes. Some scaled MLP model artifacts and onboarding raw files referenced by scripts were not present in the supplied Git snapshot. Rebuilding source may produce different hashes; a new run must be separately recorded rather than relabelled as the original campaign.

## Statistical precision

Original experiments used a 2.5% relative 95% confidence-interval half-width target with adaptive repetitions, commonly 20–60 for the final campaigns. The final held-out serving campaign reached the combined criterion in 18/24 conditions and P95 precision in 21/24; memory recovery met its memory criterion in 24/24. The mixed campaign passed all 12 reported phase-level metrics. Retain the failed precision flags and report uncertainty; no samples were removed by the curation. Offline policy/ablation replay inherits the recorded measurement precision and is not a new independent experiment.
