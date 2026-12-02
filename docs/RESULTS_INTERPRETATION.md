# COMET-Wasm-CPU results interpretation

This note supplements the unchanged original [final report](../results/wp6-final-evaluation/final_report/FINAL_RESEARCH_REPORT.md).

## Supported findings

- The final scheduler implements admission-time feasibility filtering and memory-first backend selection on frozen profiles. In the 108 homogeneous held-out constraint scenarios it records 90 correct admission/rejection decisions, 40 admissions (32 Wasmtime, 8 Docker) and 68 rejections.
- The comparison uses 24 measured backend operating conditions, reused across different memory and SLA constraints. The five policies are deterministic replays, not five independent live service deployments. Fixed-backend baselines admit unconditionally; best-static and Wasmtime-only coincide in this evaluation.
- The 1.838% mean latency regret is conditional on feasible admitted scenarios. The memory-first oracle's backend choice and the latency-minimizing regret reference can differ. The portable replay reports the denominator for each regret metric.
- The memory-density ablation replaces density-dependent PSS with the single-tenant footprint. It changes 16 decisions, lowers correctness to 75/108 and increases memory violations to 15. This is the strongest demonstrated component-level effect in the three tested variants.
- The live mixed-model evaluation comprises 20 repetitions and three phases. It admits 155 of 180 new tenant attempts, rejects 25, selects Wasmtime for all new admissions, and records no SLA violations. Request completion was 100% for requests sent to active tenants, not for rejected tenant requests. The mean per-tenant P95 is not a pooled request-level P95; goodput uses nominal measurement windows.

## Claims that must be narrowed

- All 20 tightly constrained Phase 3 repetitions exceeded the measured application-memory budget. The stateful marginal-memory estimate is not a proven hard resource guarantee.
- The mixed-model campaign demonstrates heterogeneous models, not observed mixed Wasmtime/Docker deployment. It does not independently establish a mixed-policy oracle comparison.
- The nine scaled workloads produced no observed P95 crossover in favor of Docker in the final measured comparison. The compute decomposition is explanatory; its removal leaves the scheduler decisions unchanged. Do not claim a compute-driven scheduler improvement or empirical crossover.
- The interpolation ablation removes only the P95 correction factor, not all load-conditioned prediction. The ablation definitions were implemented after held-out results were available; they are not prospectively registered.
- Held-out serving precision was incomplete in six of 24 conditions. The memory recovery data are separate matched-condition observations of resident application PSS snapshots, not peak memory or complete system overhead. Docker helper PSS may be unavailable, not zero.
- Profile interpolation and LR memory scope have measurement qualifications. The original campaign records, profile schema and final report remain the authority for those details.
- The final integrated WP1–WP3 gate is a candidate for research review. Formal review acceptance, full manuscript revision and artifact licensing/publication decisions remain pending.

## Publication practice

Use corrected V2 evidence and its stated limitations; do not copy headline percentages from the legacy V1 dashboard or superseded weighted-score results. Distinguish application memory from host-system memory and deterministic replay from independent live experiments. Archive the full raw HPC evidence separately and retain the original commit reference.
