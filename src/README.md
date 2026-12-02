# Implementation

The source folders preserve their original relative structure so that Rust crate dependencies, model paths and Python imports can be inspected without renaming individual source files. One exception is the stale committed `routes.rs`: the exact later frozen source was reconstructed and its checksum matches the checkpoint. The original remains in [provenance](../provenance/FROZEN_SOURCE_RECOVERY.json).

| Component | Path |
|---|---|
| Frozen scheduler V2 | [`research_enhancement/scheduler_v2.py`](research_enhancement/scheduler_v2.py) |
| Admission interface | [`research_enhancement/admission_v2.py`](research_enhancement/admission_v2.py) |
| Profile builder and schema | [`research_enhancement/build_profiles_v2.py`](research_enhancement/build_profiles_v2.py), [`PROFILE_SCHEMA_V2.md`](research_enhancement/PROFILE_SCHEMA_V2.md) |
| Common Rust ingress | [`serving/common_ingress/`](serving/common_ingress/) |
| Stable Wasmtime worker pool | [`serving/worker_pool/`](serving/worker_pool/) |
| Compiled open-loop load generator | [`research_enhancement/v2_loadgen/`](research_enhancement/v2_loadgen/) |
| Golden-reference trace generator | [`research_enhancement/v2_workloads/`](research_enhancement/v2_workloads/) |
| Original ML workloads | [`wasm/`](wasm/), [`docker/`](docker/) |
| Scaled RF, SVM and MLP workloads | [`research_enhancement/wp4_compute_crossover/`](research_enhancement/wp4_compute_crossover/) |
| Model parameters and training scripts | [`models/`](models/), [`training/`](training/) |
| Dataset samples and golden outputs | [`datasets/`](datasets/), [`research_enhancement/v2_references/`](research_enhancement/v2_references/) |
| Original Python tests | [`research_enhancement/tests/`](research_enhancement/tests/) |

`comet/model_registry`, `comet/adapters`, selected serving utilities and helper scripts are supporting/earlier implementation components. They are not the final V2 selection policy. The obsolete weighted scheduler and legacy Streamlit demonstration were omitted from the curated copy. The final scheduler is the Python source linked above; its measured profiles and results are in [`../results/wp6-final-evaluation/`](../results/wp6-final-evaluation/).

`requirements.txt` is the original research environment dependency list, not a fully locked environment. The review scripts use only Python's standard library. See [reproduction instructions](../docs/REPRODUCIBILITY.md) before attempting live serving or deployment.
