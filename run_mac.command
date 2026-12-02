#!/bin/bash
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
    printf 'First run: bash setup_mac.command\n'
    exit 1
fi
printf 'Open http://127.0.0.1:8000 in your browser. Keep this terminal open.\n'
exec .venv/bin/python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000
