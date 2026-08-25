#!/bin/bash
# AI Security Lab - Web UI launcher

set -e
cd "$(dirname "$0")"

if [ ! -f lab_core/.env ]; then
    echo "No lab_core/.env found."
    cp lab_core/.env.example lab_core/.env
    echo "Created lab_core/.env from the template — edit it and add your GROQ_API_KEY before running attacks."
fi

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting AI Security Lab web UI at http://localhost:8000"
echo "(Ctrl+C to stop)"
echo ""
cd backend
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
