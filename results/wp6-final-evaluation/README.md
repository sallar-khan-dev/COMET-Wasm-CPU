# WP6 · Final evaluation

## Read first

- [Final report](final_report/FINAL_RESEARCH_REPORT.md) and [final JSON summary](final_report/FINAL_RESEARCH_SUMMARY.json)
- [Sparse frozen profiles](WP6_SPARSE_PROFILES.json) and [prospective held-out decisions](heldout/PROSPECTIVE_DECISIONS.json)

## Homogeneous evaluation and oracle

| Evidence | File |
|---|---|
| All 24 measured operating conditions | [HELDOUT_RESULTS.csv](heldout/policy_comparison_final/HELDOUT_RESULTS.csv) |
| Serving campaign detail and precision | [FINAL_SUMMARY.json](heldout/FINAL_SUMMARY.json) |
| Recovered PSS measurement detail | [Memory recovery summary](memory_recovery/FINAL_SUMMARY.json) |
| 108 scenarios × five policies | [POLICY_COMPARISONS.csv](heldout/policy_comparison_final/POLICY_COMPARISONS.csv) |
| Aggregate policy results | [POLICY_SUMMARY.csv](heldout/policy_comparison_final/POLICY_SUMMARY.csv) |
| Predictions against observations | [PREDICTION_RESULTS.csv](heldout/policy_comparison_final/PREDICTION_RESULTS.csv) |
| Figures (PDF and PNG) | [Final comparison directory](heldout/policy_comparison_final/) |

## Mixed-model admission

| Evidence | File |
|---|---|
| Phase metrics and violations | [MIXED_RESULTS.csv](mixed_tenant/report/MIXED_RESULTS.csv) |
| Admission counts | [MIXED_ADMISSION_SUMMARY.csv](mixed_tenant/report/MIXED_ADMISSION_SUMMARY.csv) |
| Individual admission decisions | [ADMISSION_DECISIONS.json](mixed_tenant/report/ADMISSION_DECISIONS.json) |
| Precision and 20 repetition records | [FINAL_SUMMARY.json](mixed_tenant/FINAL_SUMMARY.json) |
| Phase configuration and figures | [Mixed-model results](mixed_tenant/) |

## Ablation study

[Summary table](ablation/ABLATION_SUMMARY.csv) · [Method](ablation/ABLATION_METHOD.json) · [Figures](ablation/) · [Per-variant policy comparison files](heldout/ablation/)

## Supporting evidence

[Onboarding summary](ONBOARDING_SUMMARY.json), [RF/SVM onboarding results](onboarding_results/), [LR onboarding](lr_onboarding/), [request-path decomposition](onboarding/) and [campaign logs](logs/).

**Interpretation:** Final homogeneous policies are retrospective replays against measured backend observations; the final memory evidence was acquired in a separate matched-condition campaign. The mixed-model campaign is a live workload experiment but selected Wasmtime only. All 20 Phase 3 trials exceeded the application-memory budget. The interpolation ablation retains load-conditioned profiles. No compute-driven crossover or independent compute-cost decision benefit was established.
