# Experimental workflows

Original research scripts from the final source commit, arranged by their work package. Files are retained unchanged, including any historical absolute paths, imports, and resume logic. This is a source inventory, not a set of independently runnable workflows.

| Work package | Source directory | Primary purpose |
|---|---|---|
| WP1 | [Foundation](wp1-foundation/) | Matched serving, workload correctness and controlled pilots |
| WP2 | [Memory density](wp2-memory-density/) | Application PSS, density, JIT/AOT and memory attribution |
| WP3 | [Execution cost](wp3-execution-cost/) | Batched kernel, cold and warm admission, request-path timing |
| WP1–WP3 | [Integrated evidence](wp1-wp3-integrated/) | Cross-package correction, extraction and reconciliation |
| WP4 | [Compute boundary](wp4-compute-boundary/) | Scaled workload characterization and boundary reports |
| WP5 | [Scheduler](wp5-scheduler/) | Profile estimation, interpolation and integration |
| WP6 | [Final evaluation](wp6-final-evaluation/) | Onboarding, held-out and mixed evaluation, ablation and reporting |
| Support | [Orchestration](supporting-orchestration/) | Historical orchestration and dependencies |

### Primary WP6 scripts

- [`COMET_WP6_Heldout.py`](wp6-final-evaluation/COMET_WP6_Heldout.py): frozen prospective homogeneous scenarios and live backend runs.
- [`COMET_WP6_Memory_Recovery.py`](wp6-final-evaluation/COMET_WP6_Memory_Recovery.py): separate memory recovery campaign.
- [`COMET_WP6_Final_Comparison.py`](wp6-final-evaluation/COMET_WP6_Final_Comparison.py): final policy and retrospective oracle comparison.
- [`COMET_WP6_Mixed_Evaluation.py`](wp6-final-evaluation/COMET_WP6_Mixed_Evaluation.py): mixed-model stateful admission phases.
- [`COMET_WP6_Ablation.py`](wp6-final-evaluation/COMET_WP6_Ablation.py): three deterministic ablations.
- [`COMET_Final_Research_Report.py`](wp6-final-evaluation/COMET_Final_Research_Report.py): consolidated final report.

Run the new portable [`../scripts/replay_admission.py`](../scripts/replay_admission.py) for offline review. For historical execution, [`../scripts/restore_original_layout.py`](../scripts/restore_original_layout.py) reconstructs the selected files at their original relative paths in a new directory. It does not reconstruct missing binaries, Docker images or raw records. Preserve the full original HPC workspace and use it for any exact rerun.
