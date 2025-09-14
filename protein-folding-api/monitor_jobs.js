// monitor_jobs.js
// Monitor the status of submitted protein folding jobs

import fetch from 'node-fetch';

const CONVEX_BASE = process.env.CONVEX_BASE || "https://perceptive-armadillo-373.convex.cloud";
const USER_ID = process.env.USER_ID || "designer_agent";

async function getJSON(url, opts) {
  const r = await fetch(url, opts);
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  if (r.status === 204) return null;
  return r.json();
}

async function getUserJobs() {
  try {
    const jobs = await getJSON(`${CONVEX_BASE}/http/user-jobs/${USER_ID}`);
    return jobs || [];
  } catch (error) {
    console.error("❌ Failed to fetch jobs:", error.message);
    return [];
  }
}

async function getJobStatus(jobId) {
  try {
    const job = await getJSON(`${CONVEX_BASE}/http/job-status/${jobId}`);
    return job;
  } catch (error) {
    console.error(`❌ Failed to fetch job ${jobId}:`, error.message);
    return null;
  }
}

function formatJobStatus(job) {
  const status = job.status || "unknown";
  const name = job.name || "Unnamed";
  const length = job.sequenceLength || "?";
  const submitted = new Date(job.submittedAt).toLocaleString();
  const completed = job.completedAt ? new Date(job.completedAt).toLocaleString() : "N/A";
  
  let statusIcon = "⏳";
  if (status === "completed") statusIcon = "✅";
  else if (status === "failed") statusIcon = "❌";
  else if (status === "processing") statusIcon = "🔄";
  
  return `${statusIcon} ${name} (${length}aa) - ${status} - Submitted: ${submitted}`;
}

async function monitorJobs() {
  console.log("🔍 Monitoring Protein Folding Jobs");
  console.log("=" * 50);
  console.log(`🔗 Convex URL: ${CONVEX_BASE}`);
  console.log(`👤 User ID: ${USER_ID}`);
  console.log("");
  
  const jobs = await getUserJobs();
  
  if (jobs.length === 0) {
    console.log("📭 No jobs found for this user.");
    return;
  }
  
  console.log(`📋 Found ${jobs.length} jobs:`);
  console.log("");
  
  // Group jobs by status
  const byStatus = {
    queued: [],
    processing: [],
    completed: [],
    failed: []
  };
  
  jobs.forEach(job => {
    const status = job.status || "unknown";
    if (byStatus[status]) {
      byStatus[status].push(job);
    }
  });
  
  // Display jobs by status
  Object.entries(byStatus).forEach(([status, statusJobs]) => {
    if (statusJobs.length > 0) {
      console.log(`📊 ${status.toUpperCase()} (${statusJobs.length}):`);
      statusJobs.forEach(job => {
        console.log(`  ${formatJobStatus(job)}`);
      });
      console.log("");
    }
  });
  
  // Summary
  const total = jobs.length;
  const completed = byStatus.completed.length;
  const failed = byStatus.failed.length;
  const inProgress = byStatus.queued.length + byStatus.processing.length;
  
  console.log("📈 Summary:");
  console.log(`  Total Jobs: ${total}`);
  console.log(`  Completed: ${completed} (${Math.round(completed/total*100)}%)`);
  console.log(`  Failed: ${failed} (${Math.round(failed/total*100)}%)`);
  console.log(`  In Progress: ${inProgress} (${Math.round(inProgress/total*100)}%)`);
}

// Run monitoring
monitorJobs().catch(console.error);
