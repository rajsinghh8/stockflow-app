#!/usr/bin/env bash
PORT=57137
export PORT=57137
export PYTHONUNBUFFERED=1
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -q
exec uvicorn app.main:app --host 0.0.0.0 --port 57137 --reload
