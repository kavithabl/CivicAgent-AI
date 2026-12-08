import subprocess, sys
print("Start the backend and frontend in separate terminals:")
print("Terminal 1: python -m uvicorn backend.main:app --reload")
print("Terminal 2: python -m streamlit run frontend/app.py")
