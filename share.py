"""
share.py
--------
Quick demo sharing script using ngrok.
Run this to get a public URL you can share with your interviewer instantly.

Usage:
    python share.py

It will print a public HTTPS URL like:
    https://abc123.ngrok-free.app
"""

import subprocess           # subprocess: start uvicorn in background
import time                 # time: wait for server to start
from pyngrok import ngrok   # pyngrok: creates a public tunnel to localhost


def main():
    print("=" * 60)
    print("  Document Extraction Platform — Live Share")
    print("=" * 60)

    # ── Step 1: Make sure FastAPI is running ──────────────────────────
    print("\n[1/2] Starting FastAPI backend on port 8000...")
    # Start uvicorn as a background subprocess
    api_process = subprocess.Popen(
        ["python", "-m", "uvicorn", "app.main:app", "--port", "8000"],
        stdout=subprocess.DEVNULL,   # suppress output (already running in other terminal)
        stderr=subprocess.DEVNULL,
    )
    time.sleep(3)   # wait 3 seconds for the server to be ready

    # ── Step 2: Open ngrok tunnel ─────────────────────────────────────
    print("[2/2] Opening public ngrok tunnel...")

    # Create a public HTTPS tunnel pointing to local port 8000
    # ngrok gives you a URL like: https://abc123.ngrok-free.app
    tunnel = ngrok.connect(8000, "http")

    public_url = tunnel.public_url

    print("\n" + "=" * 60)
    print("  ✅ Your public demo URLs:")
    print(f"\n  🔗 API:      {public_url}")
    print(f"  📋 API Docs: {public_url}/docs")
    print(f"  🌐 Swagger:  {public_url}/redoc")
    print("\n  Share the API Docs URL with your interviewer!")
    print("  They can test all endpoints directly in the browser.")
    print("\n  Press CTRL+C to stop sharing.")
    print("=" * 60)

    # Keep running until user presses Ctrl+C
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping ngrok tunnel...")
        ngrok.kill()           # close the tunnel
        api_process.terminate()  # stop the FastAPI process
        print("Done.")


if __name__ == "__main__":
    main()
