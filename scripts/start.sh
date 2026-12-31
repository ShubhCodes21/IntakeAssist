#!/bin/sh
# Container entry point (Task 13). Fails closed: a misconfigured demo never starts.
set -eu

python -m intakeassist.preflight            # DEMO_MODE without a code etc. -> exit 1

# Synthetic data, idempotent and free (no LLM call): patients + past visits, and the
# example cases every visitor sees. The API also creates the tables at startup.
python -m intakeassist.db_init
python scripts/seed.py
python -m intakeassist.demo_examples

# FastAPI only on localhost inside the container: never reachable from outside.
uvicorn intakeassist.api:app --host 127.0.0.1 --port 8001 &
API_PID=$!
i=0
until python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=2)" 2>/dev/null; do
  if ! kill -0 "$API_PID" 2>/dev/null; then echo "API exited during startup" >&2; exit 1; fi
  i=$((i + 1)); if [ "$i" -gt 90 ]; then echo "API did not start" >&2; exit 1; fi
  sleep 1
done

# Streamlit is the public face. The flags override the local .streamlit/config.toml
# (which listens on 127.0.0.1:8502); no tracebacks or usage stats for visitors.
exec streamlit run src/intakeassist/ui/app.py \
  --server.address 0.0.0.0 \
  --server.port "${PORT:-8501}" \
  --server.headless true \
  --client.showErrorDetails false \
  --client.toolbarMode minimal \
  --browser.gatherUsageStats false
