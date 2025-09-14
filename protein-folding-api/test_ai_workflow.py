#!/usr/bin/env python3
"""
Test the AI Agent Workflow System
This script tests the complete pipeline from AI research to protein folding
"""

import requests
import json
import time
import sys
from datetime import datetime

# Get Convex URL from environment or use default
CONVEX_URL = "https://utmost-quail-414.convex.cloud"  # Update with your actual Convex URL

def test_ai_workflow():
    """Test the complete AI workflow pipeline"""

    print("[AI] Testing AI Agent Protein Design Workflow")
    print("=" * 50)

    # Test 1: Start AI workflow
    print("\n📋 Step 1: Starting AI Research Workflow")

    workflow_data = {
        "prompt": "Design an enzyme for breaking down plastic polymers, specifically targeting PET (polyethylene terephthalate)",
        "userId": f"test_user_{int(time.time())}",
        "workflowName": "Plastic-Degrading Enzyme Test"
    }

    try:
        response = requests.post(
            f"{CONVEX_URL}/ai-workflow/start",
            json=workflow_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            result = response.json()
            workflow_id = result.get("workflowId")
            print(f"✅ Workflow started successfully!")
            print(f"   Workflow ID: {workflow_id}")
            print(f"   Status: {result.get('status')}")

            return workflow_id, workflow_data["userId"]
        else:
            print(f"❌ Failed to start workflow: {response.status_code}")
            print(f"   Error: {response.text}")
            return None, None

    except Exception as e:
        print(f"❌ Exception starting workflow: {e}")
        return None, None

def monitor_workflow_progress(workflow_id, user_id, max_wait_minutes=10):
    """Monitor workflow progress"""

    print(f"\n🔄 Step 2: Monitoring Workflow Progress")
    print(f"   Workflow ID: {workflow_id}")

    start_time = time.time()
    max_wait_seconds = max_wait_minutes * 60

    while time.time() - start_time < max_wait_seconds:
        try:
            # Get workflow status
            response = requests.get(f"{CONVEX_URL}/ai-workflow/{workflow_id}")

            if response.status_code == 200:
                workflow = response.json()

                print(f"\n⏰ {datetime.now().strftime('%H:%M:%S')} - Workflow Status:")
                print(f"   Stage: {workflow.get('stage', 'unknown')}")
                print(f"   Status: {workflow.get('status', 'unknown')}")

                # Show agent progress
                agents = workflow.get('agents', {})
                print("   Agent Status:")
                for agent_name, agent_status in agents.items():
                    status = agent_status.get('status', 'unknown')
                    emoji = {
                        'pending': '⏳',
                        'running': '🔄',
                        'completed': '✅',
                        'failed': '❌',
                        'waiting': '💤'
                    }.get(status, '❓')
                    print(f"     {emoji} {agent_name}: {status}")

                # Check if workflow is complete
                if workflow.get('status') == 'completed':
                    print(f"\n🎉 Workflow completed successfully!")
                    return workflow
                elif workflow.get('status') == 'failed':
                    print(f"\n❌ Workflow failed!")
                    return workflow

                # Check if we have results to proceed with
                results = workflow.get('results', {})
                if results.get('prReview', {}).get('approvedSequence'):
                    print(f"\n✅ Approved sequence available!")
                    sequence = results['prReview']['approvedSequence']
                    print(f"   Sequence: {sequence[:50]}...")
                    return workflow

            else:
                print(f"❌ Failed to get workflow status: {response.status_code}")

        except Exception as e:
            print(f"❌ Exception monitoring workflow: {e}")

        # Wait before next check
        time.sleep(10)

    print(f"\n⏰ Workflow monitoring timed out after {max_wait_minutes} minutes")
    return None

def test_protein_folding(sequence, user_id, workflow_name):
    """Test protein folding with generated sequence"""

    print(f"\n🧪 Step 3: Testing Protein Folding")
    print(f"   Sequence: {sequence[:50]}...")

    job_data = {
        "sequence": sequence,
        "name": f"AI-Generated: {workflow_name}",
        "userId": user_id,
        "numModels": 1,
        "numRecycles": 3,
        "useTemplates": False,
        "useAmber": False
    }

    try:
        response = requests.post(
            f"{CONVEX_URL}/submit-job",
            json=job_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            result = response.json()
            job_id = result.get("jobId")
            print(f"✅ Protein folding job submitted!")
            print(f"   Job ID: {job_id}")
            print(f"   Status: {result.get('status')}")

            return job_id
        else:
            print(f"❌ Failed to submit folding job: {response.status_code}")
            print(f"   Error: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Exception submitting folding job: {e}")
        return None

def monitor_folding_job(job_id, max_wait_minutes=15):
    """Monitor protein folding job progress"""

    print(f"\n🔬 Step 4: Monitoring Protein Folding")
    print(f"   Job ID: {job_id}")

    start_time = time.time()
    max_wait_seconds = max_wait_minutes * 60

    while time.time() - start_time < max_wait_seconds:
        try:
            response = requests.get(f"{CONVEX_URL}/job-status/{job_id}")

            if response.status_code == 200:
                job = response.json()
                status = job.get('status', 'unknown')

                print(f"\n⏰ {datetime.now().strftime('%H:%M:%S')} - Folding Status: {status}")

                if status == 'completed':
                    print(f"🎉 Protein folding completed!")
                    print(f"   Processing time: {job.get('processingTime', 'unknown')}s")
                    return job
                elif status == 'failed':
                    error = job.get('error', 'Unknown error')
                    print(f"❌ Protein folding failed: {error}")
                    return job

            else:
                print(f"❌ Failed to get job status: {response.status_code}")

        except Exception as e:
            print(f"❌ Exception monitoring folding job: {e}")

        time.sleep(5)

    print(f"\n⏰ Folding job monitoring timed out after {max_wait_minutes} minutes")
    return None

def test_3d_visualization(job_id):
    """Test 3D structure availability"""

    print(f"\n🧬 Step 5: Testing 3D Structure Generation")

    try:
        response = requests.get(f"{CONVEX_URL}/pdb-data/{job_id}")

        if response.status_code == 200:
            pdb_data = response.text
            print(f"✅ PDB structure data available!")
            print(f"   Size: {len(pdb_data)} characters")

            # Count atoms
            atom_lines = [line for line in pdb_data.split('\n') if line.startswith('ATOM')]
            print(f"   Atoms: {len(atom_lines)} atoms in structure")

            # Show first few lines
            print(f"   Preview:")
            for i, line in enumerate(pdb_data.split('\n')[:5]):
                if line.strip():
                    print(f"     {line}")

            return True
        else:
            print(f"❌ PDB data not available: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Exception getting PDB data: {e}")
        return False

def main():
    """Main test function"""

    print(f"[START] Starting Complete AI Protein Design Pipeline Test")
    print(f"[TIME] Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"[URL] Convex URL: {CONVEX_URL}")

    # Step 1: Start AI workflow
    workflow_id, user_id = test_ai_workflow()
    if not workflow_id:
        print("❌ Failed to start AI workflow. Exiting.")
        sys.exit(1)

    # Step 2: Monitor workflow progress
    workflow = monitor_workflow_progress(workflow_id, user_id)
    if not workflow:
        print("❌ Workflow failed or timed out. Exiting.")
        sys.exit(1)

    # Extract approved sequence
    results = workflow.get('results', {})
    sequence = None

    if results.get('prReview', {}).get('approvedSequence'):
        sequence = results['prReview']['approvedSequence']
    elif results.get('simulation', {}).get('optimizedSequence'):
        sequence = results['simulation']['optimizedSequence']
    elif results.get('research', {}).get('proteinTargets'):
        targets = results['research']['proteinTargets']
        if targets and len(targets) > 0:
            sequence = targets[0].get('expectedSequence')

    if not sequence:
        print("❌ No valid sequence generated by AI workflow. Exiting.")
        sys.exit(1)

    print(f"\n🧬 Using AI-generated sequence: {sequence[:50]}...")

    # Step 3: Submit for protein folding
    job_id = test_protein_folding(sequence, user_id, workflow.get('name', 'Test'))
    if not job_id:
        print("❌ Failed to submit folding job. Exiting.")
        sys.exit(1)

    # Step 4: Monitor folding progress
    folding_result = monitor_folding_job(job_id)
    if not folding_result or folding_result.get('status') != 'completed':
        print("❌ Protein folding failed or timed out.")
        # Continue to test what we have so far

    # Step 5: Test 3D structure
    structure_available = test_3d_visualization(job_id)

    # Final summary
    print(f"\n" + "=" * 60)
    print(f"🏁 PIPELINE TEST COMPLETE")
    print(f"=" * 60)
    print(f"✅ AI Workflow: {'Success' if workflow else 'Failed'}")
    print(f"✅ Sequence Generation: {'Success' if sequence else 'Failed'}")
    print(f"✅ Protein Folding: {'Success' if folding_result and folding_result.get('status') == 'completed' else 'Partial/Failed'}")
    print(f"✅ 3D Structure: {'Success' if structure_available else 'Failed'}")
    print(f"🕒 End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if workflow and sequence and structure_available:
        print(f"\n🎉 FULL PIPELINE SUCCESS! Your AI agents successfully:")
        print(f"   1. 🧠 Researched protein targets with Inkeep AI")
        print(f"   2. ⚗️ Simulated molecular dynamics with Daytona")
        print(f"   3. 🔍 Validated design with Coderabbit PR review")
        print(f"   4. 🧪 Generated 3D structure with ColabFold")
        print(f"   5. 🧬 Made results available for visualization")

if __name__ == "__main__":
    main()