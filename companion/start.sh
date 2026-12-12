#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo "SlantSolver companion starting at http://127.0.0.1:8765"
echo "Keep this terminal open while using the website."
python -m uvicorn server:app --host 127.0.0.1 --port 8765