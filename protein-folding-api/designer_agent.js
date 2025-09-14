// designer_agent.js
// Simple "Designer Agent" that proposes sequences, uploads to Convex, and enqueues fold jobs.

import fetch from 'node-fetch';

const CONVEX_BASE = process.env.CONVEX_BASE; // e.g. "https://nice-name-123.convex.site"
if (!CONVEX_BASE) {
  console.error("Set CONVEX_BASE env var to your Convex URL (e.g., https://...convex.site)");
  process.exit(1);
}

// --- tiny, safe sequence generator (no LLM required) ---
const AA = "ACDEFGHIKLMNPQRSTVWY".split("");
function makeHelixy(len = 50) {
  // Alpha-helix friendly: enrich A,L,E,K
  const pool = "AAALLLEEEKAKALAEALAKALEAAL".split("").concat(AA);
  let s = "";
  while (s.length < len) s += pool[Math.floor(Math.random() * pool.length)];
  // soften repeats
  s = s.replace(/(.)\1{3,}/g, (_, c) => c.repeat(3));
  return s.slice(0, len);
}
function makeBalanced(len = 45) {
  const pool = (AA.join("") + "ALEK").split("");
  let s = "";
  while (s.length < len) s += pool[Math.floor(Math.random() * pool.length)];
  s = s.replace(/(.)\1{3,}/g, (_, c) => c.repeat(3));
  return s.slice(0, len);
}
function clampSeq(seq) {
  seq = seq.toUpperCase().replace(/[^ACDEFGHIKLMNPQRSTVWY]/g, "");
  if (seq.length < 15) seq = makeBalanced(25);
  return seq;
}

// --- Convex helpers ---
async function getJSON(url, opts) {
  const r = await fetch(url, opts);
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  if (r.status === 204) return null;
  return r.json();
}

// Updated to use our protein folding API endpoints
async function submitProteinSequence(sequence, name, userId = "designer_agent") {
  const body = JSON.stringify({ 
    sequence, 
    name, 
    userId,
    numModels: 1,
    numRecycles: 3,
    useTemplates: false,
    useAmber: false
  });
  
  const { jobId } = await getJSON(`${CONVEX_BASE}/http/submit-job`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body,
  });
  return jobId;
}

// --- Main: generate N sequences and enqueue ---
async function main() {
  const goal = (process.env.GOAL || "short helix peptide demo").toLowerCase();
  const N = Number(process.env.N || 10);

  console.log(`🧬 Designer Agent: goal="${goal}"  count=${N}`);
  console.log(`🔗 Convex URL: ${CONVEX_BASE}`);
  
  for (let i = 1; i <= N; i++) {
    // pick a style based on goal
    const len = 30 + Math.floor(Math.random() * 25); // 30–54 aa
    const seq = clampSeq(goal.includes("helix") ? makeHelixy(len) : makeBalanced(len));
    const name = `variant_${String(i).padStart(2, "0")}`;

    try {
      const jobId = await submitProteinSequence(seq, name);
      console.log(`✅ ${name} enqueued (len=${seq.length})  jobId=${jobId}`);
      
      // Small delay to avoid overwhelming the API
      await new Promise(resolve => setTimeout(resolve, 100));
    } catch (e) {
      console.error(`❌ ${name} failed:`, e.message);
    }
  }
  console.log("🎉 All sequences submitted. Open your Colab worker and run the worker cell.");
}

main().catch((e) => (console.error(e), process.exit(1)));
