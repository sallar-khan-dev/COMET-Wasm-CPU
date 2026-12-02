# COMET-Wasm-CPU · CPU Research Artifact

**CPU-based, density-aware backend selection and constraint-driven admission for multi-tenant machine learning inference using WebAssembly**

COMET-Wasm-CPU is the CPU-focused research edition of COMET-Wasm (Characterisation-Oriented Multi-Tenant Execution and Scheduling Technique for WebAssembly). It evaluates embedded Wasmtime and Docker serving through a common Rust ingress. The final V2 policy selects a feasible backend at admission time using measured application-memory density, latency, sustainable offered load, inference correctness and error constraints. It retains existing tenant routes without live migration. Native execution is used for compute attribution only.

> **CPU research artifact · 1 December 2026 · Proposed release `v2.0-cpu`**  
> Experimental campaigns and reports are recorded. Formal research review and publication are pending. This is a curated artifact, not a complete raw-data archive.

[Final experimental report](results/wp6-final-evaluation/final_report/FINAL_RESEARCH_REPORT.md) · [Results by work package](results/README.md) · [Reproduction guide](docs/REPRODUCIBILITY.md) · [Architecture](docs/ARCHITECTURE.md) · [Provenance](provenance/README.md)

## At a glance

| Evaluation | Recorded result |
|---|---:|
| Held-out operating conditions | 24 |
| Homogeneous serving repetitions | 833 |
| Separate memory recovery repetitions | 480 |
| Held-out policy scenarios | 108 |
| COMET admission/rejection correctness | 90/108 (83.33%) |
| COMET backend selections | 32 Wasmtime; 8 Docker; 68 rejections |
| Conditional mean latency regret | 1.838% |
| Memory precision acceptance | 24/24 conditions |
| Mixed-model campaign | 20 repetitions; 60 phases |
| Mixed-model request completion | 100% of offered requests to active tenants |
| Mixed Phase 3 mean nominal goodput | 2,150 RPS |

## Architecture

```mermaid
flowchart LR
    T[Deterministic golden-reference traces] --> G[Compiled open-loop load generator]
    P[Measured workload profiles] --> S[COMET V2 admission policy]
    S -->|Feasible route| I[Common Rust ingress]
    S -->|Infeasible| R[Reject]
    G --> I
    I --> W[Embedded Wasmtime workers]
    I --> D[Docker tenant services]
    N[Native kernel attribution] -. explanatory measurements .-> P
    W --> E[Latency, correctness and application PSS evidence]
    D --> E
    E --> P
```

The diagram separates admission decisions from the serving path. Profiles are frozen before held-out evaluation; the evidence-to-profile arrow depicts offline characterization only, not online learning or migration.

## Key evidence

| Policy | Correct / 108 | SLA violations | Memory violations |
|---|---:|---:|---:|
| Wasmtime-only | 22 | 66 | 57 |
| Docker-only | 7 | 87 | 66 |
| Best-static | 22 | 66 | 57 |
| **Full COMET** | **90** | **17** | **2** |
| Retrospective oracle | 108 | 0 | 0 |

![Decision accuracy across the three ablations and full COMET](results/wp6-final-evaluation/ablation/decision_accuracy_pct.png)

The density ablation reduces decision accuracy from 83.33% to 69.44% and increases memory violations from 2 to 15. Compute attribution removal and interpolation-factor removal change no admission decisions in the evaluated scenarios. Fixed-backend baselines admit unconditionally; the replay is not a comparison of independent policy deployments.

**Important limitations:** No observed compute-driven crossover was established in the nine scaled workloads; compute/service-cost decomposition is explanatory, not an independent selection criterion. The mixed campaign selected Wasmtime only and violated its extremely constrained Phase 3 application-memory budget in all 20 repetitions, despite zero SLA violations. Six of 24 homogeneous serving conditions did not meet all precision criteria. The held-out memory campaign uses separate matched-condition PSS snapshots, not peak or full-system memory. Regret is conditional on feasible admissions. See the [complete scientific limitations](results/wp6-final-evaluation/final_report/FINAL_RESEARCH_REPORT.md#scientific-limitations) and [interpretation guide](docs/RESULTS_INTERPRETATION.md).

## Repository map

| Directory | Purpose |
|---|---|
| [`src/`](src/README.md) | Frozen V2 scheduler, Rust ingress and load generator, workload source, model artifacts, golden references and tests |
| [`experiments/`](experiments/README.md) | Original HPC experiment and analysis scripts grouped by WP1–WP6 |
| [`results/`](results/README.md) | Selected final reports, aggregate evidence, tables, plots and supporting provenance by work package |
| [`docs/`](docs/README.md) | Architecture, methodology, environment, interpretation and reproduction guidance |
| [`scripts/`](scripts/README.md) | Portable, read-only integrity check, admission replay and original-layout reconstruction |
| [`provenance/`](provenance/README.md) | Pinned source commit, per-file SHA-256, branch inventory and excluded-file record |

## Quick review (no Docker or HPC needed)

Python 3.9+ with its standard library is sufficient for the following checks:

```bash
python3 scripts/verify_artifact.py
python3 scripts/replay_admission.py
bash scripts/review.sh
```

The replay runs the original frozen scheduler on the archived sparse profiles and 108 scenarios, evaluates the full policy and three recorded ablations using archived held-out outcomes, and checks the published summary metrics. It does **not** rerun inference or create new measurements. Selected original evidence is retained; editorial terminology and path changes are reversible using the provenance record. The frozen scheduler and scientific measurements are unchanged. The archived routing source was stale; its exact later frozen version was reconstructed and verified against the recorded SHA-256, with the original separately retained. See [provenance](provenance/README.md).

## CPU scope

This edition evaluates CPU-only inference using embedded Wasmtime and Docker. Native CPU execution is an attribution control, not a third production backend. GPU acceleration, GPU scheduling and GPU performance are outside the evaluated scope.

## Provenance and citation

Proposed publication repository: [`sallar-khan-dev/COMET-Wasm-CPU`](https://github.com/sallar-khan-dev/COMET-Wasm-CPU). Release tag: `v2.0-cpu` (to be created when uploaded). [Repository setup](docs/REPOSITORY_SETUP.md).

Historical source: [`sallar-khan-dev/COMET-Wasm` at `e204ccc`](https://github.com/sallar-khan-dev/COMET-Wasm/tree/e204cccf3d049bc99821a410baca258bc1aef2b0). Historical branches, raw request traces and the original HPC workspace remain outside this curated snapshot. Use the [citation guidance](docs/CITING.md) for a manuscript artifact reference. No new software license, DOI, authorship list or publication acceptance is asserted.
