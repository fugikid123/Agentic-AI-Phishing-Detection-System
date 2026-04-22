#!/bin/bash
echo "Starting Agentic AI Phishing Detection System..."
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
