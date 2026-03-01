"""
Run the SIE Dashboard API server (standalone, no stress test).
Use this when you want to monitor the system without running main_test.py.
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("api.server:app", host="127.0.0.1", port=8000, reload=True)
