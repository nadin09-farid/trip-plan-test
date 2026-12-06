#!/usr/bin/env bash
# Starts the API and the Streamlit screen together (Mac / Linux / Git Bash).
# Stop everything with Ctrl+C.
uvicorn app.main:app --port 8000 &
API_PID=$!
trap "kill $API_PID" EXIT
sleep 2
streamlit run streamlit_app.py
