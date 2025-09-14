#!/usr/bin/env python3
"""
Test Convex HTTP routes with different URL formats
"""

import requests
import json

# Your deployed Convex URL
CONVEX_URL = "https://perceptive-armadillo-373.convex.cloud"

def test_http_routes():
    print("🧪 Testing Convex HTTP Routes")
    print("=" * 50)
    print(f"Testing against: {CONVEX_URL}")
    
    # Test different URL formats
    urls_to_test = [
        f"{CONVEX_URL}/submit-job",
        f"{CONVEX_URL}/api/submit-job", 
        f"{CONVEX_URL}/functions/submit-job",
        f"{CONVEX_URL}/http/submit-job"
    ]
    
    test_data = {
        "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
        "name": "Test Protein",
        "userId": "test_user_123"
    }
    
    for url in urls_to_test:
        print(f"\n📋 Testing: {url}")
        try:
            response = requests.post(
                url,
                json=test_data,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"   Status: {response.status_code}")
            if response.status_code != 404:
                print(f"   Response: {response.text[:200]}...")
            else:
                print(f"   Response: 404 Not Found")
                
        except Exception as e:
            print(f"   Exception: {e}")
    
    # Test if the base URL works
    print(f"\n📋 Testing base URL: {CONVEX_URL}")
    try:
        response = requests.get(CONVEX_URL)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text[:200]}...")
    except Exception as e:
        print(f"   Exception: {e}")

if __name__ == "__main__":
    test_http_routes()
