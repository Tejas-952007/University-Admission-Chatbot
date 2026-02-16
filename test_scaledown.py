import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get ScaleDown API configuration
SCALEDOWN_API_KEY = os.getenv("SCALEDOWN_API_KEY")
SCALEDOWN_API_URL = os.getenv("SCALEDOWN_API_URL")
SCALEDOWN_MODEL = os.getenv("SCALEDOWN_MODEL", "gemini-2.0-flash")

print(f"Testing ScaleDown API...")
print(f"API URL: {SCALEDOWN_API_URL}")
print(f"Model: {SCALEDOWN_MODEL}")

if not SCALEDOWN_API_KEY:
    print("ERROR: SCALEDOWN_API_KEY not found in environment variables!")
    exit(1)

# Test payload for ScaleDown API
test_payload = {
    "context": "You are a helpful assistant for NMIET College. Here is our knowledge base...",
    "prompt": "What are the admission requirements?",
    "model": SCALEDOWN_MODEL,
    "scaledown.rate": "auto"
}

try:
    # Make the API call to ScaleDown
    response = requests.post(
        f"{SCALEDOWN_API_URL}/compress/raw/",
        headers={
            "x-api-key": SCALEDOWN_API_KEY,
            "Content-Type": "application/json"
        },
        json=test_payload,
        timeout=10
    )
    
    print(f"Response Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        response_data = response.json()
        print(f"SUCCESS: ScaleDown API is working!")
        print(f"Response: {json.dumps(response_data, indent=2)}")
    else:
        print(f"ERROR: ScaleDown API returned status {response.status_code}")
        print(f"Response: {response.text}")
        
except requests.exceptions.RequestException as e:
    print(f"REQUEST ERROR: {e}")
except Exception as e:
    print(f"GENERAL ERROR: {e}")