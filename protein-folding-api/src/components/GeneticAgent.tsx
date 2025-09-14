import { useState } from 'react';

interface ResearchMap {
  hypothesis: string;
  breakdown: string[];
  target_enzyme: string;
  research_steps: string[];
  expected_outcome: string;
}

interface ProteinDesign {
  sequence: string;
  name: string;
  function: string;
  structure_prediction: string;
  confidence_score: number;
}

interface ResearchResults {
  research_map: ResearchMap;
  target_protein: ProteinDesign;
  inhibitor: ProteinDesign;
  simulation: {
    status: string;
    result?: any;
  };
}

interface GeneticAgentProps {
  onResultsUpdate?: (results: ResearchResults) => void;
}

export function GeneticAgent({ onResultsUpdate }: GeneticAgentProps) {
  const [hypothesis, setHypothesis] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [results, setResults] = useState<ResearchResults | null>(null);
  const [error, setError] = useState<string | null>(null);

  const runResearch = async () => {
    if (!hypothesis.trim() || isProcessing) return;

    setIsProcessing(true);
    setError(null);

    try {
      const response = await fetch('/api/research', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ hypothesis: hypothesis.trim() }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      if (data.success) {
        setResults(data.results);
        onResultsUpdate?.(data.results);
      } else {
        setError(data.error || 'Unknown error occurred');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to connect to server');
    } finally {
      setIsProcessing(false);
    }
  };

  const runAnalysis = async () => {
    if (!hypothesis.trim() || isProcessing) return;

    setIsProcessing(true);
    setError(null);

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ hypothesis: hypothesis.trim() }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      if (data.success) {
        console.log('Analysis results:', data.research_map);
        // You can display analysis results here
      } else {
        setError(data.error || 'Unknown error occurred');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to connect to server');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-purple-600 bg-clip-text text-transparent">
          🧬 GenesisX Genetic Agent
        </h1>
        <p className="text-gray-300">
          AI-powered protein design and genetic engineering research
        </p>
      </div>

      {/* Input Section */}
      <div className="bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-xl p-6 space-y-4">
        <h2 className="text-xl font-semibold text-white">Research Hypothesis</h2>
        <textarea
          value={hypothesis}
          onChange={(e) => setHypothesis(e.target.value)}
          placeholder="Enter your research hypothesis... (e.g., 'Design an enzyme that can break down plastic PET bottles into harmless components')"
          className="w-full h-32 px-4 py-3 bg-gray-900/50 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
          disabled={isProcessing}
        />
        
        <div className="flex gap-3">
          <button
            onClick={runResearch}
            disabled={!hypothesis.trim() || isProcessing}
            className="flex-1 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-600 disabled:to-gray-700 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 disabled:cursor-not-allowed"
          >
            {isProcessing ? (
              <span className="flex items-center justify-center gap-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                Processing...
              </span>
            ) : (
              '🧪 Run Complete Research'
            )}
          </button>
          
          <button
            onClick={runAnalysis}
            disabled={!hypothesis.trim() || isProcessing}
            className="bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 disabled:cursor-not-allowed"
          >
            📋 Analyze Only
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-900/50 border border-red-600 rounded-xl p-4">
          <div className="flex items-center gap-2">
            <span className="text-red-400">❌</span>
            <span className="text-red-300 font-semibold">Error</span>
          </div>
          <p className="text-red-200 mt-2">{error}</p>
        </div>
      )}

      {/* Results Display */}
      {results && (
        <div className="space-y-6">
          {/* Research Map */}
          <div className="bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-xl p-6">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
              <span>📋</span> Research Map
            </h3>
            <div className="space-y-3">
              <div>
                <h4 className="text-sm font-semibold text-blue-400 uppercase tracking-wide">Target Enzyme</h4>
                <p className="text-white">{results.research_map.target_enzyme}</p>
              </div>
              <div>
                <h4 className="text-sm font-semibold text-blue-400 uppercase tracking-wide">Expected Outcome</h4>
                <p className="text-gray-300">{results.research_map.expected_outcome}</p>
              </div>
              <div>
                <h4 className="text-sm font-semibold text-blue-400 uppercase tracking-wide">Research Steps</h4>
                <ul className="text-gray-300 space-y-1">
                  {results.research_map.research_steps.map((step, index) => (
                    <li key={index} className="flex items-start gap-2">
                      <span className="text-blue-400 mt-1">•</span>
                      <span>{step}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          {/* Target Protein */}
          <div className="bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-xl p-6">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
              <span>🧪</span> Designed Protein
            </h3>
            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-3">
                <div>
                  <h4 className="text-sm font-semibold text-green-400 uppercase tracking-wide">Name</h4>
                  <p className="text-white">{results.target_protein.name}</p>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-green-400 uppercase tracking-wide">Function</h4>
                  <p className="text-gray-300">{results.target_protein.function}</p>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-green-400 uppercase tracking-wide">Confidence Score</h4>
                  <div className="flex items-center gap-2">
                    <div className="flex-1 bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-gradient-to-r from-green-500 to-blue-500 h-2 rounded-full"
                        style={{ width: `${results.target_protein.confidence_score * 100}%` }}
                      ></div>
                    </div>
                    <span className="text-white font-semibold">
                      {(results.target_protein.confidence_score * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
              </div>
              <div>
                <h4 className="text-sm font-semibold text-green-400 uppercase tracking-wide">Sequence</h4>
                <div className="bg-gray-900/50 rounded-lg p-3 font-mono text-xs text-gray-300 max-h-32 overflow-y-auto">
                  {results.target_protein.sequence.match(/.{1,60}/g)?.map((line, i) => (
                    <div key={i}>{line}</div>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-1">
                  {results.target_protein.sequence.length} amino acids
                </p>
              </div>
            </div>
          </div>

          {/* Inhibitor */}
          <div className="bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-xl p-6">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
              <span>💊</span> Designed Inhibitor
            </h3>
            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-3">
                <div>
                  <h4 className="text-sm font-semibold text-purple-400 uppercase tracking-wide">Name</h4>
                  <p className="text-white">{results.inhibitor.name}</p>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-purple-400 uppercase tracking-wide">Function</h4>
                  <p className="text-gray-300">{results.inhibitor.function}</p>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-purple-400 uppercase tracking-wide">Confidence Score</h4>
                  <div className="flex items-center gap-2">
                    <div className="flex-1 bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-gradient-to-r from-purple-500 to-pink-500 h-2 rounded-full"
                        style={{ width: `${results.inhibitor.confidence_score * 100}%` }}
                      ></div>
                    </div>
                    <span className="text-white font-semibold">
                      {(results.inhibitor.confidence_score * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>
              </div>
              <div>
                <h4 className="text-sm font-semibold text-purple-400 uppercase tracking-wide">Sequence</h4>
                <div className="bg-gray-900/50 rounded-lg p-3 font-mono text-xs text-gray-300 max-h-32 overflow-y-auto">
                  {results.inhibitor.sequence.match(/.{1,60}/g)?.map((line, i) => (
                    <div key={i}>{line}</div>
                  ))}
                </div>
                <p className="text-xs text-gray-500 mt-1">
                  {results.inhibitor.sequence.length} amino acids
                </p>
              </div>
            </div>
          </div>

          {/* Simulation Status */}
          <div className="bg-gray-800/50 backdrop-blur-sm border border-gray-700 rounded-xl p-6">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
              <span>⚡</span> Simulation Status
            </h3>
            <div className="flex items-center gap-3">
              <div className={`w-3 h-3 rounded-full ${results.simulation.status === 'completed' ? 'bg-green-500' : results.simulation.status === 'failed' ? 'bg-red-500' : 'bg-yellow-500'}`}></div>
              <span className="text-white capitalize">{results.simulation.status}</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
