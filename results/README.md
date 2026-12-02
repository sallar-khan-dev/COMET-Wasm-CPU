# Research results

Start with the **[final experimental report](wp6-final-evaluation/final_report/FINAL_RESEARCH_REPORT.md)** and the **[machine-readable final summary](wp6-final-evaluation/final_report/FINAL_RESEARCH_SUMMARY.json)**.

The dated final or reconciled report takes precedence over earlier supporting checkpoints. Earlier reports may contain outdated status fields such as `PENDING` or `BLOCKED`; these are original evidence, not the current project status. Raw per-request traces and repetitive resource/log files are intentionally outside the publication snapshot. Negative results and precision failures are retained.

| Work package | Key evidence |
|---|---|
| WP1 — Foundation | [Foundation results](wp1-foundation/) · [Latest integrated gate](wp1-wp3-integrated/wp1_wp3_final_reconciled/20261125_223313/EVIDENCE_AND_GATE.json) |
| WP2 — Memory density | [Density results](wp2-memory-density/) · [Measured application PSS](wp1-wp3-integrated/review_wp2_wp3_execution/20261124_033232_1568742/wp2_application_pss_measured.csv) |
| WP3 — Execution cost | [Execution and admission results](wp3-execution-cost/) · [Final integrated evidence](wp1-wp3-integrated/) |
| WP4 — Compute boundary | [Final boundary](wp4-compute-boundary/wp4_final_boundary/FINAL_SUMMARY.json) · [Boundary table](wp4-compute-boundary/wp4_final_boundary/compute_memory_boundary.csv) · [Memory boundary](wp4-compute-boundary/wp4_final_boundary/measured_memory_boundary.csv) |
| WP5 — Scheduler | [Frozen checkpoint](wp5-scheduler/wp5_scheduler_v2/finalisation/SCHEDULER_CHECKPOINT.json) · [Development profiles](wp5-scheduler/wp5_scheduler_v2/profiles_v2_partial.json) |
| WP6 — Final evaluation | [Held-out policies, mixed admission and ablations](wp6-final-evaluation/README.md) |

The WP1–WP3 gate is a **candidate for research review**, not formal acceptance. The WP4 final boundary states that no observed Docker P95 advantage was measured in the scaled comparisons. The frozen scheduler and final report retain these qualifications.
