#!/usr/bin/env python3
"""
Test Convex functions directly (not HTTP routes)
"""

import requests
import json

# Your deployed Convex URL
CONVEX_URL = "https://perceptive-armadillo-373.convex.cloud"

def test_convex_functions():
    print("🧪 Testing Convex Functions Directly")
    print("=" * 50)
    print(f"Testing against: {CONVEX_URL}")
    
    # Test the ping function
    print(f"\n📋 Testing ping function...")
    
    try:
        # Test ping function via Convex's function API
        response = requests.post(
            f"{CONVEX_URL}/api/ping",
            json={},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Ping function works!")
            print(f"   Result: {result}")
        else:
            print(f"❌ Ping function failed")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    # Test HTTP routes
    print(f"\n📋 Testing HTTP routes...")
    
    try:
        # Test submit-job route
        response = requests.post(
            f"{CONVEX_URL}/submit-job",
            json={
                "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
                "name": "Test Protein",
                "userId": "test_user_123"
            },
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Submit-job status: {response.status_code}")
        print(f"Submit-job response: {response.text}")
        
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_convex_functions()
