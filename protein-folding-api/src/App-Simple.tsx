import { useState } from "react";
import { GeneticAgent } from "./components/GeneticAgent";

export default function App() {
  return <SimplifiedGeneticApp />;
}

function SimplifiedGeneticApp() {
  const [activeTab, setActiveTab] = useState<"genetic-agent" | "about">("genetic-agent");

  return (
    <div className="min-h-screen flex flex-col bg-helix-grid relative">
      {/* Background Science Effects */}
      <ScienceBG />
      
      {/* Header */}
      <header className="border-b border-slate-200 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <DNAIcon />
              <div>
                <h1 className="text-xl font-bold text-slate-800">GenesisX</h1>
                <p className="text-sm text-slate-600">Genetic Engineering Platform</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-slate-600">System Online</span>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative py-12 px-6 text-center bg-gradient-to-b from-teal-50 to-white">
        <div className="max-w-4xl mx-auto">
          <div className="flex justify-center mb-6">
            <HeroDNA />
          </div>
          <h2 className="text-4xl font-bold text-slate-800 mb-4">
            AI-Powered Genetic Engineering
          </h2>
          <p className="text-xl text-slate-600 mb-8 max-w-2xl mx-auto">
            Design enzymes, predict protein structures, and create inhibitors using advanced AI technology.
          </p>
        </div>
      </section>

      {/* Main Content */}
      <main className="flex-1 overflow-auto pb-28">
        <div className="max-w-7xl mx-auto p-6">
          {/* Tabs */}
          <div className="flex gap-1 mb-6 bg-slate-100 p-1 rounded-lg inline-flex">
            {[
              { key: "genetic-agent", label: "🧬 Genetic Agent" }, 
              { key: "about", label: "ℹ️ About" }
            ].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key as any)}
                className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === tab.key 
                    ? "bg-white text-teal-700 shadow-sm" 
                    : "text-slate-600 hover:text-slate-900"
                }`}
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
              }} />
            </div>
          )}

          {/* About Tab */}
          {activeTab === "about" && (
            <div className="bg-white rounded-xl p-8 shadow-sm border border-slate-200">
              <h3 className="text-2xl font-bold text-slate-800 mb-6">About GenesisX</h3>
              <div className="space-y-4 text-slate-600">
                <p>
                  GenesisX is an advanced genetic engineering platform powered by AI. 
                  Our genetic agent uses the latest Gemini 2.0 Flash Lite model to design 
                  proteins, enzymes, and inhibitors for various applications.
                </p>
                <h4 className="text-lg font-semibold text-slate-800 mt-6">Features:</h4>
                <ul className="space-y-2">
                  <li className="flex items-center gap-2">
                    <span className="text-green-500">✓</span>
                    AI-powered protein design and analysis
                  </li>
                  <li className="flex items-center gap-2">
                    <span className="text-green-500">✓</span>
                    Enzyme engineering for specific applications
                  </li>
                  <li className="flex items-center gap-2">
                    <span className="text-green-500">✓</span>
                    Inhibitor design for therapeutic applications
                  </li>
                  <li className="flex items-center gap-2">
                    <span className="text-green-500">✓</span>
                    Real-time confidence scoring
                  </li>
                  <li className="flex items-center gap-2">
                    <span className="text-green-500">✓</span>
                    Integration with molecular dynamics simulations
                  </li>
                </ul>
                <h4 className="text-lg font-semibold text-slate-800 mt-6">API Endpoints:</h4>
                <div className="bg-gray-50 rounded-lg p-4 font-mono text-sm">
                  <div>GET /health - System health check</div>
                  <div>POST /api/research - Complete research cycle</div>
                  <div>POST /api/analyze - Hypothesis analysis</div>
                  <div>POST /api/design-protein - Protein design</div>
                  <div>POST /api/design-inhibitor - Inhibitor design</div>
                  <div>POST /api/simulate - Run simulations</div>
                </div>
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-slate-800 text-white py-8">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-slate-400">
            GenesisX Genetic Engineering Platform - Powered by AI
          </p>
        </div>
      </footer>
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
    <svg width="120" height="60" viewBox="0 0 120 60" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="heroGradient" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#14b8a6" />
          <stop offset="50%" stopColor="#0891b2" />
          <stop offset="100%" stopColor="#113447" />
        </linearGradient>
      </defs>
      <path d="M20 10c10 10 30 10 40 20s-30 20-40 30" stroke="url(#heroGradient)" strokeWidth="6" strokeLinecap="round" fill="none" />
      <path d="M80 10c-10 10-30 10-40 20s30 20 40 30" stroke="url(#heroGradient)" strokeWidth="6" strokeLinecap="round" fill="none" />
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
