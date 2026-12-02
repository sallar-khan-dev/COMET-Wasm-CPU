# COMET-Wasm-CPU research observatory

This application is a read-only presentation layer for the curated CPU research artifact. It loads the repository's retained `results/` and `docs/` directly, rather than duplicating experimental evidence in the Git repository. The original source and measurements remain unchanged.

## Run locally

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dashboard.txt
python -m streamlit run streamlit_app.py
```

For Streamlit Community Cloud, use branch `main`, entry point `streamlit_app.py` and the Python dependencies in `requirements.txt`. No external inference service or application secrets are required.

## Evidence and scope

Dedicated work-package pages and the evidence library expose all 925 retained files (not the raw request logs excluded during artifact curation). The inventory records original curated paths and SHA-256 digests. The live admission laboratory executes the exact frozen decision function against sparse profiles; the empirical values are archived CPU experiments. The reproducibility page can rerun all 432 archived full-policy and ablation decisions and compare aggregate policy metrics. This is deterministic policy replay, not live inference or statistical replication.

Native computation is an attribution control. The CPU-only research artifact does not establish GPU or heterogeneous-hardware scheduling. No compute-driven P95 crossover was observed, and the constrained mixed-model phase exceeded its application-memory budget. The mixed campaign selected Wasmtime only. Precision failures and other scientific limitations remain visible in the dashboard and the final experimental report.

See the original tagged artifact: https://github.com/sallar-khan-dev/COMET-Wasm-CPU/tree/v2.0-cpu
