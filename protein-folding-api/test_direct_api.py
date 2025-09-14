#!/usr/bin/env python3
"""
Direct API test for Convex functions
"""

import requests
import json
import time

CONVEX_URL = "https://utmost-quail-414.convex.cloud"

def test_direct_convex():
    """Test direct Convex API access"""

    # Test the basic Convex API structure
    endpoints_to_test = [
        "/",
        "/api",
        "/http",
        "/http/ai-workflow/start",
        "/ai-workflow/start"
    ]

    for endpoint in endpoints_to_test:
        print(f"[TEST] Trying endpoint: {endpoint}")

        try:
            response = requests.get(f"{CONVEX_URL}{endpoint}")
            print(f"[RESULT] GET {endpoint}: {response.status_code}")

            if response.status_code != 404:
                print(f"[CONTENT] {response.text[:200]}...")

        except Exception as e:
            print(f"[ERROR] {e}")

        print()

def test_protein_job_direct():
    """Test direct protein job submission"""

    print("[TEST] Testing direct protein job submission...")

    # Try to submit a simple protein job
    job_data = {
        "sequence": "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG",
        "name": "Test Protein",
        "userId": "test_user_123"
    }

    endpoints = [
        "/submit-job",
        "/http/submit-job",
        "/api/submit-job"
    ]

    for endpoint in endpoints:
        print(f"[TEST] Trying POST {endpoint}...")

        try:
            response = requests.post(
                f"{CONVEX_URL}{endpoint}",
                json=job_data,
                headers={"Content-Type": "application/json"}
            )

            print(f"[RESULT] POST {endpoint}: {response.status_code}")
            print(f"[CONTENT] {response.text}")

            if response.status_code == 200:
                result = response.json()
                job_id = result.get("jobId")
                if job_id:
                    print(f"[SUCCESS] Job created: {job_id}")
                    return job_id

        except Exception as e:
            print(f"[ERROR] {e}")

        print()

    return None

def main():
    """Main test function"""

    print("[MAIN] Testing Direct Convex API Access")
    print("=" * 50)

    # Test 1: Basic endpoint discovery
    test_direct_convex()

    # Test 2: Protein job submission
    job_id = test_protein_job_direct()

    if job_id:
        print(f"[SUCCESS] Successfully created job: {job_id}")

        # Test job status
        print(f"\n[TEST] Checking job status...")

        status_endpoints = [
            f"/job-status/{job_id}",
            f"/http/job-status/{job_id}",
            f"/api/job-status/{job_id}"
        ]

        for endpoint in status_endpoints:
            try:
                response = requests.get(f"{CONVEX_URL}{endpoint}")
                print(f"[STATUS] GET {endpoint}: {response.status_code}")
                if response.status_code == 200:
                    print(f"[JOB] {response.text}")
                    break
            except Exception as e:
                print(f"[ERROR] {e}")

    print("[MAIN] Direct API test completed")

if __name__ == "__main__":
    main()