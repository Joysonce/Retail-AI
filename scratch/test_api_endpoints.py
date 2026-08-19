import sys
import os
import time
import urllib.request
import json
import subprocess

# Set standard output encoding to utf-8
sys.stdout.reconfigure(encoding='utf-8')

def test_endpoints():
    base_url = "http://127.0.0.1:8000"
    
    # Start server as subprocess
    proc = subprocess.Popen(
        ["py", "-3.13", "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=os.path.abspath(os.path.dirname(__file__) + "/..")
    )
    
    time.sleep(3) # Wait for FastAPI server to start
    
    try:
        endpoints = [
            "/api/dashboard",
            "/api/products?category=Jeans",
            "/api/sales?limit=5",
            "/api/inventory",
            "/api/recommendations?only_needed=true",
            "/api/agent?q=What%20should%20I%20reorder%20today%3F",
            "/"
        ]
        
        for ep in endpoints:
            url = base_url + ep
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as response:
                status = response.status
                content = response.read().decode('utf-8')
                print(f"GET {ep} -> Status: {status} (Response size: {len(content)} bytes)")
                assert status == 200

        # Test POST /api/agent
        post_url = base_url + "/api/agent"
        post_data = json.dumps({"query": "Which products are selling fastest?"}).encode('utf-8')
        req = urllib.request.Request(post_url, data=post_data, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as response:
            status = response.status
            res_json = json.loads(response.read().decode('utf-8'))
            print(f"POST /api/agent -> Status: {status} | Source: {res_json['source']}")
            assert status == 200

        print("\n🎉 ALL API ENDPOINTS & FRONTEND STATIC MOUNT TESTED SUCCESSFULLY!")
    finally:
        proc.terminate()

if __name__ == "__main__":
    test_endpoints()
