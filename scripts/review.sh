#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/verify_artifact.py
python3 scripts/replay_admission.py
(
  cd src
  python3 -m unittest research_enhancement.tests.test_scheduler_v2 \
    research_enhancement.tests.test_trace \
    research_enhancement.v2_workloads.test_generate_trace -v
)
