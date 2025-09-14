#!/usr/bin/env python3
"""
Simple test for AI Agent Workflow System
"""

import requests
import json
import time

CONVEX_URL = "https://utmost-quail-414.convex.cloud"

def test_ai_workflow():
    """Test AI workflow creation"""

    print("[TEST] Starting AI workflow test...")

    workflow_data = {
        "prompt": "Design an enzyme for breaking down plastic polymers",
        "userId": f"test_user_{int(time.time())}",
        "workflowName": "Plastic Enzyme Test"
    }

    try:
        response = requests.post(
            f"{CONVEX_URL}/http/ai-workflow/start",
            json=workflow_data,
            headers={"Content-Type": "application/json"}
        )

        print(f"[HTTP] Response status: {response.status_code}")
        print(f"[DATA] Response: {response.text}")

        if response.status_code == 200:
            result = response.json()
            print(f"[SUCCESS] Workflow started: {result.get('workflowId')}")
            return result.get('workflowId'), workflow_data["userId"]
        else:
            print(f"[ERROR] Failed to start workflow")
            return None, None

    except Exception as e:
        print(f"[EXCEPTION] {e}")
        return None, None

def check_workflow_status(workflow_id):
    """Check workflow status"""

    try:
        response = requests.get(f"{CONVEX_URL}/http/ai-workflow/{workflow_id}")
        print(f"[STATUS] HTTP {response.status_code}")

        if response.status_code == 200:
            workflow = response.json()
            print(f"[WORKFLOW] Stage: {workflow.get('stage')}")
            print(f"[WORKFLOW] Status: {workflow.get('status')}")

            agents = workflow.get('agents', {})
            for agent, status in agents.items():
                print(f"[AGENT] {agent}: {status.get('status')}")

            return workflow
        else:
            print(f"[ERROR] Failed to get status: {response.text}")
            return None

    except Exception as e:
        print(f"[EXCEPTION] {e}")
        return None

def test_protein_folding(sequence, user_id):
    """Test protein folding"""

    print(f"[FOLDING] Testing with sequence: {sequence[:30]}...")

    job_data = {
        "sequence": sequence,
        "name": "AI Test Protein",
        "userId": user_id
    }

    try:
        response = requests.post(
            f"{CONVEX_URL}/http/submit-job",
            json=job_data,
            headers={"Content-Type": "application/json"}
        )

        print(f"[FOLDING] HTTP {response.status_code}")
        print(f"[FOLDING] Response: {response.text}")

        if response.status_code == 200:
            result = response.json()
            return result.get("jobId")
        else:
            return None

    except Exception as e:
        print(f"[EXCEPTION] {e}")
        return None

def main():
    """Main test"""

    print("[MAIN] AI Workflow Test Starting")
    print("=" * 40)

    # Test 1: Start workflow
    workflow_id, user_id = test_ai_workflow()
    if not workflow_id:
        print("[MAIN] Workflow start failed, exiting")
        return

    # Test 2: Check status a few times
    print(f"\n[MAIN] Monitoring workflow {workflow_id}...")

    for i in range(5):  # Check 5 times
        print(f"\n[CHECK {i+1}] Getting workflow status...")
        workflow = check_workflow_status(workflow_id)

        if workflow and workflow.get('status') == 'completed':
            print("[SUCCESS] Workflow completed!")
            break

        # Check for generated sequence in results
        if workflow:
            results = workflow.get('results', {})
            if results.get('research', {}).get('proteinTargets'):
                targets = results['research']['proteinTargets']
                if targets and len(targets) > 0:
                    sequence = targets[0].get('expectedSequence')
                    if sequence:
                        print(f"[SEQUENCE] Found: {sequence[:50]}...")

                        # Test folding with this sequence
                        print(f"\n[MAIN] Testing protein folding...")
                        job_id = test_protein_folding(sequence, user_id)
                        if job_id:
                            print(f"[SUCCESS] Folding job started: {job_id}")
                        else:
                            print(f"[ERROR] Folding job failed")
                        break

        if i < 4:  # Don't sleep on last iteration
            print("[WAIT] Waiting 10 seconds...")
            time.sleep(10)

    print("\n[MAIN] Test completed")

if __name__ == "__main__":
    main()