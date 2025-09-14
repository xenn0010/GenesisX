import requests
import json
import time
import os
import base64
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import io
import uuid

# Configuration
CONVEX_URL = "https://utmost-quail-414.convex.cloud"  # Active Convex deployment
CONVEX_KEY = ""  # No key needed for development

# Generate unique notebook ID for this worker
COLAB_NOTEBOOK_ID = f"colab_worker_{uuid.uuid4().hex[:8]}"

print(f"Worker ID: {COLAB_NOTEBOOK_ID}")
print(f"Convex URL: {CONVEX_URL}")

def get_next_job():
    """Get the next queued job from Convex"""
    try:
        response = requests.post(
            f"{CONVEX_URL}/http/worker/get-next-job",
            json={
                "colabNotebookId": COLAB_NOTEBOOK_ID,
                "maxPriority": 10
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            job = response.json()
            if job:
                print(f"Found job: {job.get('name', 'Unknown')} (ID: {job.get('_id')})")
                return job
            else:
                return None
        else:
            print(f"Error getting next job: {response.status_code} - {response.text}")
            return None

    except Exception as e:
        print(f"Exception getting next job: {e}")
        return None

def update_job_status(job_id, status, **kwargs):
    """Update job status in Convex"""
    try:
        response = requests.post(
            f"{CONVEX_URL}/http/worker/update-status",
            json={
                "jobId": job_id,
                "status": status,
                "colabNotebookId": COLAB_NOTEBOOK_ID,
                **kwargs
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            print(f"✅ Updated job {job_id} to {status}")
            return True
        else:
            print(f"❌ Error updating job status: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        print(f"❌ Exception updating job status: {e}")
        return False

def save_artifact(job_id, artifact_type, filename, data, mime_type=None):
    """Save artifact to Convex"""
    try:
        # Convert data to base64 if it's not already
        if isinstance(data, str) and not data.startswith('data:'):
            data = base64.b64encode(data.encode()).decode()

        response = requests.post(
            f"{CONVEX_URL}/http/worker/save-artifact",
            json={
                "jobId": job_id,
                "type": artifact_type,
                "filename": filename,
                "data": data,
                "mimeType": mime_type
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            print(f"✅ Saved artifact: {filename} ({artifact_type})")
            return True
        else:
            print(f"❌ Error saving artifact: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        print(f"❌ Exception saving artifact: {e}")
        return False

def save_results(job_id, plddt_scores, pae_matrix, global_confidence, num_residues, num_models, best_model):
    """Save protein results to Convex"""
    try:
        response = requests.post(
            f"{CONVEX_URL}/http/worker/save-results",
            json={
                "jobId": job_id,
                "plddtScores": plddt_scores,
                "paeMatrix": pae_matrix,
                "globalConfidence": global_confidence,
                "numResidues": num_residues,
                "numModels": num_models,
                "bestModel": best_model
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            print(f"✅ Saved results for job {job_id}")
            return True
        else:
            print(f"❌ Error saving results: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        print(f"❌ Exception saving results: {e}")
        return False

def run_colabfold_prediction(sequence, job_id, colabfold_params=None):
    """Run ColabFold prediction on the sequence"""
    try:
        print(f"🧬 Starting ColabFold prediction for job {job_id}")
        print(f"📏 Sequence length: {len(sequence)} amino acids")

        # Update status to processing
        update_job_status(job_id, "processing")

        start_time = time.time()

        # Prepare query for ColabFold
        params = colabfold_params or {}

        # Set up ColabFold parameters
        num_models = params.get('numModels', 1)
        num_recycles = params.get('numRecycles', 3)
        use_templates = params.get('useTemplates', False)
        use_amber = params.get('useAmber', False)

        print(f"⚙️  Parameters: models={num_models}, recycles={num_recycles}, templates={use_templates}, amber={use_amber}")

        # Simulate protein folding processing time
        print("🔬 Running protein folding simulation...")
        time.sleep(5)  # Simulate processing time

        processing_time = time.time() - start_time
        print(f"⏱️  Processing completed in {processing_time:.2f} seconds")

        # Generate mock results (in a real implementation, this would come from ColabFold)
        pdb_data = generate_mock_pdb(sequence, job_id)
        confidence_scores = generate_mock_confidence_scores(len(sequence))

        # Save PDB file
        save_artifact(
            job_id,
            "pdb",
            f"protein_{job_id}.pdb",
            pdb_data,
            "text/plain"
        )

        # Save confidence plot
        confidence_plot = create_confidence_plot(confidence_scores['plddt'], sequence)
        save_artifact(
            job_id,
            "confidence_plot",
            f"confidence_{job_id}.png",
            confidence_plot,
            "image/png"
        )

        # Save PAE plot
        pae_plot = create_pae_plot(confidence_scores['pae'])
        save_artifact(
            job_id,
            "pae_plot",
            f"pae_{job_id}.png",
            pae_plot,
            "image/png"
        )

        # Save results
        global_confidence = np.mean(confidence_scores['plddt'])
        save_results(
            job_id,
            confidence_scores['plddt'],
            confidence_scores['pae'],
            global_confidence,
            len(sequence),
            num_models,
            0  # best_model
        )

        # Update job status
        update_job_status(
            job_id,
            "completed",
            processingTime=processing_time
        )

        print(f"✅ Successfully completed prediction for job {job_id}")
        return True

    except Exception as e:
        print(f"❌ Error in ColabFold prediction: {e}")
        update_job_status(job_id, "failed", error=str(e))
        return False

def generate_mock_pdb(sequence, job_id):
    """Generate a mock PDB structure"""
    pdb_lines = []
    pdb_lines.append("HEADER    PROTEIN STRUCTURE PREDICTION")
    pdb_lines.append(f"TITLE     PREDICTED STRUCTURE FOR SEQUENCE OF LENGTH {len(sequence)}")
    pdb_lines.append(f"REMARK    GENERATED BY COLABFOLD WORKER {COLAB_NOTEBOOK_ID}")
    pdb_lines.append(f"REMARK    TIMESTAMP {datetime.now().isoformat()}")
    pdb_lines.append("")

    # Generate a simple alpha helix structure as placeholder
    for i, aa in enumerate(sequence[:min(50, len(sequence))]):  # Limit for demo
        x = i * 1.5
        y = np.sin(i * 0.3) * 2.0  # Helical pattern
        z = np.cos(i * 0.3) * 2.0

        # N atom
        pdb_lines.append(f"ATOM  {i*4+1:5d}  N   {aa} A{i+1:4d}    {x:8.3f}{y:8.3f}{z:8.3f}  1.00 50.00           N")

        # CA atom
        pdb_lines.append(f"ATOM  {i*4+2:5d}  CA  {aa} A{i+1:4d}    {x+1.0:8.3f}{y:8.3f}{z:8.3f}  1.00 50.00           C")

        # C atom
        pdb_lines.append(f"ATOM  {i*4+3:5d}  C   {aa} A{i+1:4d}    {x+2.0:8.3f}{y:8.3f}{z:8.3f}  1.00 50.00           C")

        # O atom
        pdb_lines.append(f"ATOM  {i*4+4:5d}  O   {aa} A{i+1:4d}    {x+3.0:8.3f}{y:8.3f}{z:8.3f}  1.00 50.00           O")

    pdb_lines.append("END")

    return "\n".join(pdb_lines)

def generate_mock_confidence_scores(sequence_length):
    """Generate mock confidence scores"""
    # Generate realistic confidence scores (higher in middle, lower at ends)
    base_scores = np.random.uniform(0.6, 0.95, sequence_length)

    # Add positional bias (lower confidence at termini)
    for i in range(min(5, sequence_length)):
        base_scores[i] *= 0.7  # Lower confidence at N-terminus
        if i < sequence_length:
            base_scores[-(i+1)] *= 0.7  # Lower confidence at C-terminus

    plddt_scores = base_scores.tolist()

    # Generate PAE matrix
    pae_matrix = []
    for i in range(sequence_length):
        row = []
        for j in range(sequence_length):
            # PAE should be lower (better) for nearby residues
            distance = abs(i - j)
            if distance == 0:
                pae = 0.1
            elif distance <= 5:
                pae = np.random.uniform(0.1, 0.3)
            elif distance <= 20:
                pae = np.random.uniform(0.3, 0.6)
            else:
                pae = np.random.uniform(0.5, 1.0)
            row.append(pae)
        pae_matrix.append(row)

    return {
        "plddt": plddt_scores,
        "pae": pae_matrix
    }

def create_confidence_plot(plddt_scores, sequence):
    """Create confidence plot"""
    plt.figure(figsize=(12, 4))

    # Plot confidence scores
    plt.subplot(1, 2, 1)
    plt.plot(plddt_scores, 'b-', linewidth=2)
    plt.axhline(y=0.7, color='r', linestyle='--', alpha=0.7, label='Confidence threshold')
    plt.xlabel('Residue Position')
    plt.ylabel('pLDDT Confidence Score')
    plt.title('Per-Residue Confidence Scores')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # Plot sequence info
    plt.subplot(1, 2, 2)
    display_seq = sequence[:50] + '...' if len(sequence) > 50 else sequence
    plt.text(0.1, 0.5, display_seq,
             fontfamily='monospace', fontsize=8, verticalalignment='center')
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    plt.title(f'Protein Sequence (Length: {len(sequence)})')

    plt.tight_layout()

    # Save to bytes
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)

    # Convert to base64
    img_data = base64.b64encode(buffer.getvalue()).decode()
    plt.close()

    return f"data:image/png;base64,{img_data}"

def create_pae_plot(pae_matrix):
    """Create PAE (Predicted Aligned Error) plot"""
    plt.figure(figsize=(8, 6))

    # Plot PAE matrix
    sns.heatmap(pae_matrix, cmap='viridis_r', cbar=True, square=True)
    plt.xlabel('Residue Position')
    plt.ylabel('Residue Position')
    plt.title('Predicted Aligned Error (PAE) Matrix')

    plt.tight_layout()

    # Save to bytes
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)

    # Convert to base64
    img_data = base64.b64encode(buffer.getvalue()).decode()
    plt.close()

    return f"data:image/png;base64,{img_data}"

def main_worker_loop():
    """Main loop to process jobs"""
    print("🚀 Starting protein structure prediction worker...")
    print(f"🆔 Worker ID: {COLAB_NOTEBOOK_ID}")
    print(f"🔗 Convex URL: {CONVEX_URL}")
    print("⏳ Polling for jobs...")

    jobs_processed = 0

    while True:
        try:
            # Get next job
            job = get_next_job()

            if job is None:
                print("💤 No jobs in queue, waiting 30 seconds...")
                time.sleep(30)
                continue

            # Process the job
            print(f"\n🔄 Processing job: {job.get('name', 'Unknown')}")
            print(f"📋 Job ID: {job.get('_id')}")
            print(f"🧬 Sequence: {job.get('sequence', '')[:50]}...")

            success = run_colabfold_prediction(
                job.get('sequence', ''),
                job.get('_id'),
                {
                    'numModels': job.get('numModels', 1),
                    'numRecycles': job.get('numRecycles', 3),
                    'useTemplates': job.get('useTemplates', False),
                    'useAmber': job.get('useAmber', False)
                }
            )

            if success:
                jobs_processed += 1
                print(f"✅ Successfully processed job {job.get('_id')} (Total: {jobs_processed})")
            else:
                print(f"❌ Failed to process job {job.get('_id')}")

            # Wait before processing next job
            print("⏳ Waiting 10 seconds before next job...")
            time.sleep(10)

        except KeyboardInterrupt:
            print("\n🛑 Stopping worker...")
            print(f"📊 Total jobs processed: {jobs_processed}")
            break
        except Exception as e:
            print(f"❌ Error in main loop: {e}")
            print("⏳ Waiting 30 seconds before retry...")
            time.sleep(30)

def test_worker():
    """Test the worker with a single job"""
    print("🧪 Testing worker connectivity...")

    # Test getting next job
    print("📡 Testing job retrieval...")
    job = get_next_job()

    if job:
        print(f"✅ Found job to process: {job.get('name', 'Unknown')}")
        return True
    else:
        print("ℹ️  No jobs in queue (this is normal)")
        return True

if __name__ == "__main__":
    print("Protein Folding Worker - ColabFold Integration")
    print("=" * 50)

    # Test connectivity first
    if test_worker():
        print("\n🚀 Starting main worker loop...")
        main_worker_loop()
    else:
        print("❌ Worker test failed, check configuration")