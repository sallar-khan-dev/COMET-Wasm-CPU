# COMET-Wasm-CPU architecture

## Scope

CPU-only backend selection and tenant admission for machine-learning inference. The two production backends are embedded Wasmtime and Docker. Native inference is an attribution/control path, not a third scheduler target. No GPU placement, multi-node orchestration, live migration or online reinforcement learning is claimed.

```mermaid
flowchart TB
    subgraph Offline[Characterization and frozen profile construction]
        M[Model artifacts and golden references] --> B[Matched serving and memory measurements]
        K[Batched kernel and request-path timing] --> P[Profile construction]
        B --> P
        P --> F[Frozen density and load-conditioned profiles]
    end
    subgraph Admission[Admission-time policy]
        Q[Model, tenants, offered RPS, SLA and memory budget] --> A[Feasibility checks]
        F --> A
        A -->|Feasible| C[Minimum predicted application PSS; P95 tie-break]
        A -->|No feasible backend| X[Reject]
        C --> T[Register immutable tenant route]
    end
    subgraph Serving[Common ingress and workload service]
        L[Compiled open-loop client] --> G[Rust common ingress]
        T --> G
        G --> W[Embedded Wasmtime worker pool]
        G --> D[Docker services]
    end
```

## Source of truth

- [`scheduler_v2.py`](../src/research_enhancement/scheduler_v2.py) checks correctness, memory budget, P95 SLA, sustainable offered rate, error and completion constraints, then chooses by memory and latency. It does not extrapolate beyond characterized anchors.
- [`admission_v2.py`](../src/research_enhancement/admission_v2.py) registers a feasible route at the common ingress; actual live registration is distinct from the policy replay.
- [`serving/common_ingress`](../src/serving/common_ingress/) and [`serving/worker_pool`](../src/serving/worker_pool/) implement routing and stable embedded workers.
- [`v2_loadgen`](../src/research_enhancement/v2_loadgen/) validates deterministic traces against golden references, schedules open-loop arrivals and records request outcomes.
- [Frozen development checkpoint](../results/wp5-scheduler/wp5_scheduler_v2/finalisation/SCHEDULER_CHECKPOINT.json) and [sparse held-out profiles](../results/wp6-final-evaluation/WP6_SPARSE_PROFILES.json) identify the actual evaluated logic and inputs.

Compute/service decomposition helps explain backend cost, but it does not enter the independent memory-first selection objective. The mixed experiment adds a state-aware wrapper around the frozen policy; it estimates marginal memory from homogeneous profiles, preloads one Wasmtime tenant per model and tracks active assignments. This is not a demonstrated general-purpose placement algorithm or complete production admission control system.
