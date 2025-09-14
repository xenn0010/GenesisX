#!/usr/bin/env python3
"""
Test script for the Protein Folding API
This script tests the API endpoints without requiring the Colab worker to be running.
"""

import requests
import json
import time
import sys

# Configuration - Update these with your actual Convex deployment URL
CONVEX_URL = "https://your-convex-deployment.convex.cloud"  # Replace with actual URL
TEST_USER_ID = "test_user_123"

def test_api_endpoints():
    """Test all API endpoints"""
    print("🧪 Testing Protein Folding API Endpoints")
    print("=" * 50)
    
    # Test 1: Submit a job
    print("\n1. Testing job submission...")
    test_sequence = "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"
    
    submit_data = {
        "sequence": test_sequence,
        "name": "Test Protein",
        "userId": TEST_USER_ID,
        "numModels": 1,
        "numRecycles": 3,
        "useTemplates": False,
        "useAmber": False
    }
    
    try:
        response = requests.post(
            f"{CONVEX_URL}/submit-job",
            json=submit_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            job_id = result.get("jobId")
            print(f"✅ Job submitted successfully!")
            print(f"   Job ID: {job_id}")
            print(f"   Status: {result.get('status')}")
        else:
            print(f"❌ Job submission failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception during job submission: {e}")
        return False
    
    # Test 2: Get job status
    print(f"\n2. Testing job status retrieval...")
    try:
        response = requests.get(f"{CONVEX_URL}/job-status/{job_id}")
        
        if response.status_code == 200:
            job_data = response.json()
            print(f"✅ Job status retrieved successfully!")
            print(f"   Job ID: {job_data.get('_id')}")
            print(f"   Name: {job_data.get('name')}")
            print(f"   Status: {job_data.get('status')}")
            print(f"   Sequence Length: {job_data.get('sequenceLength')}")
        else:
            print(f"❌ Job status retrieval failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during job status retrieval: {e}")
    
    # Test 3: Get user jobs
    print(f"\n3. Testing user jobs retrieval...")
    try:
        response = requests.get(f"{CONVEX_URL}/user-jobs/{TEST_USER_ID}")
        
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ User jobs retrieved successfully!")
            print(f"   Number of jobs: {len(jobs)}")
            for i, job in enumerate(jobs[:3]):  # Show first 3 jobs
                print(f"   Job {i+1}: {job.get('name')} - {job.get('status')}")
        else:
            print(f"❌ User jobs retrieval failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during user jobs retrieval: {e}")
    
    # Test 4: Test worker endpoints (simulate Colab worker)
    print(f"\n4. Testing worker endpoints...")
    
    # Get next job
    try:
        response = requests.post(
            f"{CONVEX_URL}/worker/get-next-job",
            json={
                "colabNotebookId": "test_worker_123",
                "maxPriority": 10
            },
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            job = response.json()
            if job:
                print(f"✅ Next job retrieved successfully!")
                print(f"   Job ID: {job.get('_id')}")
                print(f"   Name: {job.get('name')}")
            else:
                print(f"ℹ️  No jobs in queue")
        else:
            print(f"❌ Get next job failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during get next job: {e}")
    
    # Update job status (simulate processing)
    print(f"\n5. Testing job status update...")
    try:
        update_data = {
            "jobId": job_id,
            "status": "processing",
            "colabNotebookId": "test_worker_123"
        }
        
        response = requests.post(
            f"{CONVEX_URL}/worker/update-status",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✅ Job status updated successfully!")
        else:
            print(f"❌ Job status update failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during job status update: {e}")
    
    # Simulate saving artifacts
    print(f"\n6. Testing artifact saving...")
    try:
        # Create mock PDB data
        mock_pdb = f"""HEADER    PROTEIN STRUCTURE PREDICTION
TITLE     PREDICTED STRUCTURE FOR SEQUENCE OF LENGTH {len(test_sequence)}
REMARK    GENERATED BY TEST WORKER
ATOM      1  N   ALA A   1      20.154  16.967  23.862  1.00 11.18           N
ATOM      2  CA  ALA A   1      19.032  16.967  24.862  1.00 11.18           C
END"""
        
        artifact_data = {
            "jobId": job_id,
            "type": "pdb",
            "filename": f"protein_{job_id}.pdb",
            "data": mock_pdb,
            "mimeType": "text/plain"
        }
        
        response = requests.post(
            f"{CONVEX_URL}/worker/save-artifact",
            json=artifact_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✅ Artifact saved successfully!")
        else:
            print(f"❌ Artifact saving failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during artifact saving: {e}")
    
    # Simulate saving results
    print(f"\n7. Testing results saving...")
    try:
        results_data = {
            "jobId": job_id,
            "plddtScores": [0.8, 0.9, 0.7, 0.85, 0.9],
            "paeMatrix": [[0.1, 0.2, 0.3], [0.2, 0.1, 0.4], [0.3, 0.4, 0.1]],
            "globalConfidence": 0.85,
            "numResidues": len(test_sequence),
            "numModels": 1,
            "bestModel": 0
        }
        
        response = requests.post(
            f"{CONVEX_URL}/worker/save-results",
            json=results_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✅ Results saved successfully!")
        else:
            print(f"❌ Results saving failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during results saving: {e}")
    
    # Complete the job
    print(f"\n8. Completing the job...")
    try:
        complete_data = {
            "jobId": job_id,
            "status": "completed",
            "colabNotebookId": "test_worker_123",
            "processingTime": 120.5
        }
        
        response = requests.post(
            f"{CONVEX_URL}/worker/update-status",
            json=complete_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✅ Job completed successfully!")
        else:
            print(f"❌ Job completion failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during job completion: {e}")
    
    # Test 9: Get PDB data
    print(f"\n9. Testing PDB data retrieval...")
    try:
        response = requests.get(f"{CONVEX_URL}/pdb-data/{job_id}")
        
        if response.status_code == 200:
            pdb_content = response.text
            print(f"✅ PDB data retrieved successfully!")
            print(f"   PDB content length: {len(pdb_content)} characters")
            print(f"   First few lines:")
            for line in pdb_content.split('\n')[:5]:
                print(f"     {line}")
        else:
            print(f"❌ PDB data retrieval failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Exception during PDB data retrieval: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API testing completed!")
    print("\nNext steps:")
    print("1. Update CONVEX_URL in this script with your actual deployment URL")
    print("2. Deploy your Convex backend: npx convex deploy")
    print("3. Update the Colab notebook with your Convex URL and key")
    print("4. Run the Colab notebook to start processing jobs")
    print("5. Use the frontend to submit and monitor jobs")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--url":
        if len(sys.argv) > 2:
            CONVEX_URL = sys.argv[2]
            print(f"Using Convex URL: {CONVEX_URL}")
        else:
            print("Please provide a URL: python test_api.py --url https://your-deployment.convex.cloud")
            sys.exit(1)
    
    test_api_endpoints()
