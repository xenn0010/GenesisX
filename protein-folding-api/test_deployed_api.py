#!/usr/bin/env python3
"""
Test the deployed Convex API
"""

import requests
import json
import time

# Your deployed Convex URL
CONVEX_URL = "https://perceptive-armadillo-373.convex.cloud"

def test_deployed_api():
    print("🧪 Testing Deployed Protein Folding API")
    print("=" * 50)
    print(f"Testing against: {CONVEX_URL}")
    
    # Test sequence
    test_sequence = "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"
    test_user_id = "test_user_123"
    
    print(f"\n📋 Submitting test job...")
    print(f"Sequence: {test_sequence[:50]}...")
    print(f"User ID: {test_user_id}")
    
    # Submit a job
    try:
        response = requests.post(
            f"{CONVEX_URL}/http/submit-job",
            json={
                "sequence": test_sequence,
                "name": "Test Protein from Python",
                "userId": test_user_id,
                "numModels": 1,
                "numRecycles": 3,
                "useTemplates": False,
                "useAmber": False
            },
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            job_id = result.get("jobId")
            print(f"✅ Job submitted successfully!")
            print(f"   Job ID: {job_id}")
            print(f"   Status: {result.get('status')}")
            
            # Check job status
            print(f"\n🔍 Checking job status...")
            status_response = requests.get(f"{CONVEX_URL}/http/job-status/{job_id}")
            
            if status_response.status_code == 200:
                job_data = status_response.json()
                print(f"✅ Job status retrieved!")
                print(f"   Job ID: {job_data.get('_id')}")
                print(f"   Name: {job_data.get('name')}")
                print(f"   Status: {job_data.get('status')}")
                print(f"   Sequence Length: {job_data.get('sequenceLength')}")
                
                print(f"\n🎉 API is working! Your Colab worker should pick up this job.")
                print(f"   Check your Colab notebook to see if it processes the job.")
                
            else:
                print(f"❌ Failed to get job status: {status_response.status_code}")
                print(f"   Error: {status_response.text}")
        else:
            print(f"❌ Job submission failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_deployed_api()
