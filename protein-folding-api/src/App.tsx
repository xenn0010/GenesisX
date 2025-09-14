"use client";

import { useMutation, useQuery } from "convex/react";
import { api } from "../convex/_generated/api";
import { useState } from "react";
import { GradientBadge, FeatureCard, FooterCTA, StepsTimeline, StatCard } from "./components/ReactBits";
import { GeneticAgent } from "./components/GeneticAgent";

export default function App() {
  return <SimplifiedProteinApp />;
}

function SimplifiedProteinApp() {
  const [inputPrompt, setInputPrompt] = useState("");
  const [isProcessing, setIsProcessing] = useState(false);
  const [sequence, setSequence] = useState("");
  const [userId] = useState(() => `user_${Math.random().toString(36).substr(2, 9)}`);
  const [activeTab, setActiveTab] = useState<"submit" | "workflows" | "results" | "genetic-agent">("genetic-agent");

  const userJobs = useQuery(api.proteinJobs.getUserJobs, { userId });
  const userWorkflows = useQuery(api.aiAgents.getUserWorkflows, { userId });
  const submitJob = useMutation(api.proteinJobs.submitJob);
  const startWorkflow = useMutation(api.aiAgents.startAgentWorkflow);

  const handlePromptSubmit = async () => {
    if (!inputPrompt.trim() || isProcessing) return;

    const prompt = inputPrompt.trim().toLowerCase();
    setIsProcessing(true);

    try {
      if (prompt.includes("design") || prompt.includes("create") || prompt.includes("ai")) {
        await startWorkflow({ prompt: inputPrompt.trim(), userId, workflowName: `AI Design ${Date.now()}` });
        setActiveTab("workflows");
      } else if (prompt.includes("fold") || prompt.includes("predict")) {
        if (sequence) {
          await submitJob({
            sequence: sequence.trim(),
            name: `Protein_${Date.now()}`,
            userId,
            numModels: 1,
            numRecycles: 3,
            useTemplates: false,
            useAmber: false,
          });
          setActiveTab("results");
        }
      }
      setInputPrompt("");
    } catch (error) {
      console.error("Error:", error);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-helix-grid relative">
      <ScienceBG />

      {/* Header */}
      <header className="px-6 py-5">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <DNAIcon />
            <div>
              <h1 className="text-2xl font-semibold brand-text-gradient leading-tight">GenesisX</h1>
              <p className="text-xs text-slate-500 -mt-1 tracking-wide">Biopharmaceuticals</p>
            </div>
          </div>
          <div className="hidden sm:flex items-center gap-2 text-sm text-slate-600">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full glass">
              <span className="inline-block w-2 h-2 rounded-full bg-emerald-500"></span>
              <span className="text-slate-700">Connected</span>
            </div>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="px-6">
        <div className="max-w-7xl mx-auto brand-gradient rounded-2xl p-6 sm:p-10 text-white glow">
          <div className="grid md:grid-cols-2 gap-8 items-center">
            <div>
              <GradientBadge label="AlphaFold/ColabFold Orchestrated by Convex" />
              <h2 className="text-2xl sm:text-3xl font-semibold mb-2">AI‑Assisted Protein Folding</h2>
              <p className="text-white/80 text-sm sm:text-base">Submit sequences, run ColabFold workers, and visualize results — all orchestrated by Convex and our multi‑agent pipeline.</p>
              <div className="mt-5 flex gap-3">
                <a href="#submit" className="inline-flex items-center px-4 py-2 bg-white text-slate-900 rounded-lg text-sm font-medium hover:bg-white/90">Submit Sequence</a>
                <a href="#results" className="inline-flex items-center px-4 py-2 bg-white/10 backdrop-blur rounded-lg text-sm font-medium hover:bg-white/20">View Results</a>
              </div>
            </div>
            <div className="hidden md:block">
              <div className="rounded-xl bg-white/10 backdrop-blur p-4">
                <HeroDNA />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Content */}
      <main className="flex-1 overflow-auto pb-28">
        <div className="max-w-7xl mx-auto p-6" id="submit">
          {/* Tabs */}
          <div className="flex gap-1 mb-6 bg-slate-100 p-1 rounded-lg inline-flex">
            {[{ key: "genetic-agent", label: "🧬 Genetic Agent" }, { key: "submit", label: "Submit Sequence" }, { key: "workflows", label: "AI Workflows" }, { key: "results", label: "Results" }].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key as any)}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${activeTab === tab.key ? "bg-white text-teal-700 shadow-sm" : "text-slate-600 hover:text-slate-900"}`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Genetic Agent Tab */}
          {activeTab === "genetic-agent" && (
            <div className="space-y-6">
              <GeneticAgent onResultsUpdate={(results) => {
                console.log('Genetic Agent Results:', results);
                // Optionally integrate with existing protein folding system
                if (results.target_protein.sequence) {
                  setSequence(results.target_protein.sequence);
                }
              }} />
            </div>
          )}

          {/* Submit Tab */}
          {activeTab === "submit" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-200">
                <h2 className="text-lg font-semibold mb-4">Submit Protein Sequence</h2>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Amino Acid Sequence</label>
                    <textarea
                      value={sequence}
                      onChange={(e) => setSequence(e.target.value)}
                      placeholder="Enter protein sequence (ACDEFGHIKLMNPQRSTVWY)..."
                      rows={6}
                      className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500 font-mono text-sm"
                    />
                  </div>
                  <button
                    onClick={async () => {
                      if (sequence.trim()) {
                        setIsProcessing(true);
                        try {
                          await submitJob({
                            sequence: sequence.trim(),
                            name: `Protein_${Date.now()}`,
                            userId,
                            numModels: 1,
                            numRecycles: 3,
                            useTemplates: false,
                            useAmber: false,
                          });
                          setSequence("");
                          setActiveTab("results");
                        } finally {
                          setIsProcessing(false);
                        }
                      }
                    }}
                    className="w-full brand-gradient hover:opacity-95 text-white px-4 py-2 rounded-lg text-sm font-medium transition-opacity glow"
                  >
                    {isProcessing ? "Submitting..." : "Submit to Queue"}
                  </button>
                  <p className="text-xs text-gray-500">We validate standard amino acids (A C D E F G H I K L M N P Q R S T V W Y). Max length 2000.</p>
                  <SequenceInsights sequence={sequence} />
                </div>
              </div>
              <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-200">
                <h2 className="text-lg font-semibold mb-4">Prompt AI Workflow</h2>
                <div className="space-y-4">
                  <input
                    value={inputPrompt}
                    onChange={(e) => setInputPrompt(e.target.value)}
                    placeholder="e.g., Design a stable enzyme for PET degradation"
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500 text-sm"
                  />
                  <button onClick={handlePromptSubmit} className="w-full bg-navy-900 hover:bg-navy-800 text-white px-4 py-2 rounded-lg text-sm font-medium">
                    {isProcessing ? "Thinking..." : "Start AI Workflow"}
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Workflows Tab */}
          {activeTab === "workflows" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-200">
                <h2 className="text-lg font-semibold mb-4">Active Workflows</h2>
                <div className="space-y-4">
                  {(userWorkflows && userWorkflows.length > 0 &&
                    userWorkflows.map((workflow: any) => (
                      <div key={workflow._id} className="bg-white rounded-lg p-4 border border-slate-200">
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="font-medium">{workflow.name}</div>
                            <div className="text-xs text-gray-500">Stage: {workflow.stage}</div>
                          </div>
                          <span className={`text-xs px-2 py-1 rounded-full ${workflow.status === "active" ? "bg-blue-100 text-blue-700" : "bg-gray-100 text-gray-600"}`}>{workflow.status}</span>
                        </div>
                        <div className="mt-3 grid grid-cols-4 gap-2">
                          {Object.entries(workflow.agents).map(([agent, status]: [string, any]) => (
                            <div key={agent} className="text-center">
                              <div className="text-[11px] font-medium capitalize text-gray-700">{agent}</div>
                              <div className={`text-[10px] ${status.status === "completed" ? "text-green-600" : status.status === "running" ? "text-blue-600" : "text-gray-500"}`}>{status.status}</div>
                            </div>
                          ))}
                        </div>
                        <div className="mt-3 h-1 w-full bg-gray-100 rounded-full overflow-hidden flex">
                          {Object.entries(workflow.agents).map(([agent, status]: [string, any]) => (
                            <div key={agent} className={`flex-1 h-1 ${status.status === "completed" ? "bg-green-500" : status.status === "running" ? "bg-blue-500 animate-pulse" : "bg-gray-300"}`} />
                          ))}
                        </div>
                      </div>
                    ))) || <p className="text-gray-500 text-sm">No active workflows</p>}
                </div>
              </div>
            </div>
          )}

          {/* Results Tab */}
          {activeTab === "results" && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6" id="results">
              {userJobs?.filter((job) => job.status === "completed").slice(0, 4).map((job) => (
                <JobCard key={job._id as any} job={job as any} />
              )) || (
                <div className="col-span-2 text-center py-12">
                  <p className="text-gray-500">No results yet</p>
                  <p className="text-sm text-gray-400 mt-2">Submit a sequence to see results</p>
                </div>
              )}
            </div>
          )}

          {/* Stats Bar + Features */}
          <div className="mt-8 grid grid-cols-1 lg:grid-cols-3 gap-4">
            <StatCard title="Total Predictions" value={String(userJobs?.length || 0)} />
            <StatCard title="AI Workflows" value={String(userWorkflows?.length || 0)} />
            <StatCard title="Success Rate" value={`${userJobs && userJobs.length > 0 ? Math.round((userJobs.filter((j) => j.status === "completed").length / userJobs.length) * 100) : 0}%`} hint="Completed vs all jobs" />
          </div>

          <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
            <FeatureCard title="Convex Queue" desc="Atomic job claiming prevents duplicate runs and keeps state consistent." />
            <FeatureCard title="Colab Workers" desc="Colab notebooks poll and run ColabFold, then push artifacts and scores back." />
            <FeatureCard title="pLDDT / PAE" desc="Confidence metrics saved for downstream analysis and visualization." />
          </div>

          <div className="mt-10 grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl p-6 border border-slate-200">
              <div className="font-medium mb-2">Pipeline</div>
              <StepsTimeline steps={[
                { label: "Submit", desc: "Sequence validated and enqueued in Convex" },
                { label: "Claim", desc: "Colab worker atomically claims job" },
                { label: "Fold", desc: "ColabFold runs; artifacts generated" },
                { label: "Analyze", desc: "pLDDT, PAE, and plots saved" },
              ]} />
            </div>
            <div className="bg-white rounded-xl p-6 border border-slate-2 00">
              <div className="font-medium mb-2">Why GenesisX</div>
              <p className="text-sm text-slate-600 leading-relaxed">Fast, robust, and agent‑ready folding orchestration with clear APIs and a modern UI. Designed for research prompts, reproducibility, and secure worker execution.</p>
            </div>
          </div>

          <div className="mt-10">
            <FooterCTA title="Ready to fold something new?" subtitle="Paste a sequence or kick off a research‑to‑fold workflow." action={{ label: "Start now", href: "#submit" }} />
          </div>
          
        </div>
      </main>

      {/* Bottom Prompt Box */}
      <div className="fixed bottom-0 left-0 right-0 bg-white/90 backdrop-blur border-t border-slate-200 p-4">
        <div className="max-w-4xl mx-auto">
          <div className="relative">
            <input
              type="text"
              value={inputPrompt}
              onChange={(e) => setInputPrompt(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handlePromptSubmit()}
              placeholder="Ask me to fold a protein, design with AI, or analyze results..."
              className="w-full px-4 py-3 pr-24 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500 text-sm"
            />
            <button
              onClick={handlePromptSubmit}
              disabled={!inputPrompt.trim() || isProcessing}
              className="absolute right-2 top-1/2 -translate-y-1/2 brand-gradient hover:opacity-95 disabled:opacity-50 text-white px-4 py-2 rounded-lg text-sm font-medium transition-opacity"
            >
              {isProcessing ? "..." : "Send"}
            </button>
          </div>
          <div className="flex items-center justify-between mt-2">
            <div className="text-xs text-slate-400">Try: "Design an enzyme for plastic degradation" or "Fold this sequence: MKTVRQ..."</div>
            <div className="text-xs text-slate-400">Press Enter to send</div>
          </div>
        </div>
      </div>
    </div>
  );
}

function DNAIcon() {
  return (
    <svg width="40" height="40" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#14b8a6" />
          <stop offset="100%" stopColor="#113447" />
        </linearGradient>
      </defs>
      <path d="M14 6c6 6 14 6 20 12s-14 12-20 18" stroke="url(#g1)" strokeWidth="3" strokeLinecap="round" />
      <path d="M34 6c-6 6-14 6-20 12s14 12 20 18" stroke="url(#g1)" strokeWidth="3" strokeLinecap="round" />
      <path d="M17 14h14M14 24h20M17 34h14" stroke="#2dd4bf" strokeWidth="2" strokeLinecap="round" opacity="0.8" />
    </svg>
  );
}

function HeroDNA() {
  return (
    <svg viewBox="0 0 400 140" className="w-full h-36" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="hg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#a7f3d0" />
          <stop offset="100%" stopColor="#c7d2fe" />
        </linearGradient>
      </defs>
      <path d="M20 20c50 40 110 40 160 80s-110 40-160 80" stroke="url(#hg)" strokeWidth="6" strokeLinecap="round" fill="none" />
      <path d="M180 20c-50 40-110 40-160 80s110 40 160 80" stroke="url(#hg)" strokeWidth="6" strokeLinecap="round" fill="none" />
    </svg>
  );
}

function ScienceBG() {
  return (
    <div aria-hidden className="pointer-events-none select-none absolute inset-0 overflow-hidden">
      <span className="molecule absolute left-[10%] top-[20%]" />
      <span className="molecule absolute left-[25%] top-[60%]" style={{ animationDelay: '0.2s' }} />
      <span className="molecule absolute left-[55%] top-[15%]" style={{ animationDelay: '0.6s' }} />
      <span className="molecule absolute left-[70%] top-[45%]" style={{ animationDelay: '1.1s' }} />
      <span className="molecule absolute left-[85%] top-[25%]" style={{ animationDelay: '0.4s' }} />
      <span className="molecule absolute left-[40%] top-[80%]" style={{ animationDelay: '0.9s' }} />
    </div>
  );
}

function SequenceInsights({ sequence }: { sequence: string }) {
  const seq = (sequence || "").replace(/[^A-Za-z]/g, "").toUpperCase();
  const length = seq.length;
  const hydrophobic = new Set(["A", "V", "L", "I", "P", "W", "F", "M", "G"]);
  let hydroCount = 0;
  for (const c of seq) if (hydrophobic.has(c)) hydroCount++;
  const hydroPct = length ? Math.round((hydroCount / length) * 100) : 0;
  const chargePos = (seq.match(/[KRH]/g) || []).length;
  const chargeNeg = (seq.match(/[DE]/g) || []).length;
  const netCharge = chargePos - chargeNeg;

  return (
    <div className="grid grid-cols-3 gap-3 pt-2">
      <div className="bg-slate-50 rounded-lg p-3 border border-slate-200 text-center">
        <div className="text-lg font-semibold text-slate-900">{length}</div>
        <div className="text-xs text-slate-500">Residues</div>
      </div>
      <div className="bg-slate-50 rounded-lg p-3 border border-slate-200 text-center">
        <div className="text-lg font-semibold text-slate-900">{hydroPct}%</div>
        <div className="text-xs text-slate-500">Hydrophobic</div>
      </div>
      <div className="bg-slate-50 rounded-lg p-3 border border-slate-200 text-center">
        <div className="text-lg font-semibold text-slate-900">{netCharge >= 0 ? "+" + netCharge : netCharge}</div>
        <div className="text-xs text-slate-500">Net Charge (approx)</div>
      </div>
    </div>
  );
}

function JobCard({ job }: { job: any }) {
  const results = useQuery(api.proteinJobs.getJobResults, { jobId: job._id });
  const gc = results?.globalConfidence as number | undefined;
  const angle = Math.max(0, Math.min(100, Math.round(gc ?? 0))) * 3.6;
  const gaugeStyle: React.CSSProperties = { background: `conic-gradient(#10b981 ${angle}deg, #e5e7eb 0deg)` };

  return (
    <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-200">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="font-semibold">{job.name}</h3>
          <p className="text-xs text-gray-500">Completed {new Date(job.completedAt).toLocaleDateString()}</p>
        </div>
        <span className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded-full">Complete</span>
      </div>
      <div className="bg-white rounded-lg p-3 mb-4 border border-slate-200">
        <p className="text-xs font-mono text-gray-600 truncate">{job.sequence}</p>
      </div>
      <div className="flex items-center gap-4 mb-4">
        <div className="relative w-14 h-14 rounded-full grid place-items-center" style={gaugeStyle}>
          <div className="w-10 h-10 bg-white rounded-full grid place-items-center text-[11px] font-medium text-slate-700">{gc ? Math.round(gc) : "–"}%</div>
        </div>
        <div className="text-xs text-slate-600">
          <div>Global confidence (pLDDT mean)</div>
          <div className="text-slate-400">Higher is better</div>
        </div>
      </div>
      <div className="flex gap-2">
        <button className="flex-1 text-xs px-3 py-2 brand-gradient text-white rounded-lg hover:opacity-95">View 3D</button>
        <button className="flex-1 text-xs px-3 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg">Download</button>
      </div>
    </div>
  );
}
