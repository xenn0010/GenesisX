#!/usr/bin/env python3
"""
Check for completed protein folding results
"""

import requests
import json

CONVEX_URL = "https://perceptive-armadillo-373.convex.cloud"

def check_results():
    print("🔍 Checking for Protein Folding Results")
    print("=" * 50)
    print(f"Convex URL: {CONVEX_URL}")
    print("")
    
    # List of job IDs we've submitted
    job_ids = [
        "jd7fdwdh9zteq7vpvp5d5n8ped7qj6s4",  # From earlier test
        "jd73xgne1ja271b24petp4nzss7qj3a3",  # From test_complete_system
        "jd7cfmhe1pc19sdtbfgj7k68m57qjq6e",  # From latest test
        "jd739mrd8hnb7kgvaf4nv5p6ax7qjctt"   # From latest test
    ]
    
    print(f"📋 Checking {len(job_ids)} submitted jobs...")
    print("")
    
    completed_jobs = []
    queued_jobs = []
    failed_jobs = []
    
    for job_id in job_ids:
        try:
            # Try to get job status
            response = requests.get(f"{CONVEX_URL}/http/job-status/{job_id}")
            
            if response.status_code == 200:
                job_data = response.json()
                status = job_data.get('status', 'unknown')
                name = job_data.get('name', 'Unknown')
                
                print(f"📊 Job {job_id[:8]}... - {name} - Status: {status}")
                
                if status == "completed":
                    completed_jobs.append(job_data)
                    print(f"   ✅ COMPLETED! - Sequence length: {job_data.get('sequenceLength', '?')}")
                elif status == "failed":
                    failed_jobs.append(job_data)
                    print(f"   ❌ FAILED - Error: {job_data.get('error', 'Unknown error')}")
                else:
                    queued_jobs.append(job_data)
                    print(f"   ⏳ {status.upper()}")
                    
            else:
                print(f"❌ Job {job_id[:8]}... - Failed to get status ({response.status_code})")
                
        except Exception as e:
            print(f"❌ Job {job_id[:8]}... - Error: {e}")
        
        print("")
    
    # Summary
    print("📈 Summary:")
    print(f"  ✅ Completed: {len(completed_jobs)}")
    print(f"  ⏳ Queued/Processing: {len(queued_jobs)}")
    print(f"  ❌ Failed: {len(failed_jobs)}")
    print(f"  📊 Total: {len(job_ids)}")
    
    if completed_jobs:
        print("\n🎉 Completed Jobs:")
        for job in completed_jobs:
            print(f"  - {job.get('name')} (ID: {job.get('_id')})")
            print(f"    Sequence: {job.get('sequence', '')[:50]}...")
            print(f"    Length: {job.get('sequenceLength')} amino acids")
    else:
        print("\n💤 No completed jobs yet.")
        print("   Jobs are queued and waiting for Colab worker to process them.")
        print("   Set up the Colab worker to start processing!")
    
    if queued_jobs:
        print(f"\n⏳ {len(queued_jobs)} jobs are queued and ready for processing:")
        for job in queued_jobs:
            print(f"  - {job.get('name')} (ID: {job.get('_id')})")

if __name__ == "__main__":
    check_results()
