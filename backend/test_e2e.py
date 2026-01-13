import requests
import json
import time
import os

API_BASE = "http://localhost:8000"

def test_full_flow():
    print("🚀 Starting End-to-End Verification...")
    
    # 1. Ingest Raw Text (Fastest for testing)
    print("\n[Step 1/3] Ingesting Content...")
    res = requests.post(f"{API_BASE}/upload", data={
        "raw_text": "SourceTrace is a premium AI platform designed for ESG analysts. It was founded in 2026. The platform uses Triple-Gate verification to ensure 100% accuracy."
    })
    print(f"Response: {res.json()}")
    if res.status_code != 200: return

    # 2. Draft Answers
    print("\n[Step 2/3] Drafting Answers (Triple-Gate)...")
    res = requests.post(f"{API_BASE}/draft-answers", data={
        "questions": ["When was SourceTrace founded?", "What is the core verification strategy?"]
    })
    drafts = res.json().get("results", [])
    print(f"Drafts Received: {len(drafts)}")
    print(json.dumps(drafts, indent=2))

    # 3. Finalize Output (PDF)
    print("\n[Step 3/3] Finalizing Output (PDF)...")
    res = requests.post(f"{API_BASE}/finalize-output", data={
        "answers": json.dumps(drafts),
        "output_format": "pdf"
    })
    
    if res.status_code == 200:
        with open("test_output.pdf", "wb") as f:
            f.write(res.content)
        print("✅ SUCCESS: test_output.pdf generated.")
    else:
        print(f"❌ FAILED: {res.text}")

if __name__ == "__main__":
    # Note: Requires the server to be running in another terminal
    try:
        test_full_flow()
    except Exception as e:
        print(f"Error: {e}. Is the server running at {API_BASE}?")
