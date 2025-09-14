#!/usr/bin/env python3
"""
Test the complete protein folding system
"""

import requests
import json
import time

# Your deployed Convex URL
CONVEX_URL = "https://perceptive-armadillo-373.convex.cloud"

def test_complete_system():
    print("🧪 Testing Complete Protein Folding System")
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
                "name": "Complete System Test",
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
            
            print(f"\n🎯 Next steps:")
            print(f"1. Open Google Colab")
            print(f"2. Upload colab_worker.ipynb")
            print(f"3. Update CONVEX_URL to: {CONVEX_URL}")
            print(f"4. Run all cells in the notebook")
            print(f"5. The worker should pick up job: {job_id}")
            
            print(f"\n🔗 Colab Notebook URL:")
            print(f"   https://colab.research.google.com")
            
            print(f"\n📋 Job Details:")
            print(f"   Job ID: {job_id}")
            print(f"   Sequence: {test_sequence}")
            print(f"   User ID: {test_user_id}")
            
        else:
            print(f"❌ Job submission failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_complete_system()
