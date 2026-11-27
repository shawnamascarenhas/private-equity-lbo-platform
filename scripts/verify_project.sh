#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"
export PYTHONPATH="$project_dir/src${PYTHONPATH:+:$PYTHONPATH}"

if [[ -x "$project_dir/.venv/bin/python" ]]; then
  verification_python="$project_dir/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  verification_python="$(command -v python3)"
elif command -v python >/dev/null 2>&1; then
  verification_python="$(command -v python)"
else
  echo "FAIL: Python was not found. Create .venv or install Python 3.11+."
  exit 1
fi

echo "Using Python: $verification_python"
if ! "$verification_python" -c "import lbo_model.debt_schedule, pytest, streamlit" >/dev/null 2>&1; then
  echo "FAIL: Project dependencies are unavailable to $verification_python."
  echo "Run: $verification_python -m pip install -e '.[dev]'"
  exit 1
fi

"$verification_python" -m compileall -q app.py src tests scripts/validate_model.py
"$verification_python" -m pytest
"$verification_python" scripts/validate_model.py \
  outputs/step_02/lbo_input_template.xlsx \
  --output outputs/step_09/validation_report.json

"$verification_python" -m streamlit run app.py \
  --server.headless true \
  --server.address 127.0.0.1 \
  --server.port 8501 \
  > /tmp/lbo-streamlit-smoke.log 2>&1 &
app_pid=$!
trap 'kill "$app_pid" 2>/dev/null || true' EXIT

for attempt in {1..30}; do
  if "$verification_python" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=1).read()" >/dev/null 2>&1; then
    echo "PASS: Streamlit health check"
    exit 0
  fi
  sleep 1
done

echo "FAIL: Streamlit did not become healthy"
cat /tmp/lbo-streamlit-smoke.log
exit 1
