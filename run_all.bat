@echo off
REM Starts the API in a new window, then the Streamlit screen (Windows).
start "KEMET API" cmd /k uvicorn app.main:app --port 8000
timeout /t 3 >nul
streamlit run streamlit_app.py
