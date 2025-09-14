import { v } from "convex/values";
import { mutation, query, action } from "./_generated/server";
import { api } from "./_generated/api";

// AI Agent Orchestration System
// This handles the multi-agent workflow for protein design

// Agent Types
export type AgentType = "inkeep" | "daytona" | "coderabbit" | "colabfold";
export type WorkflowStage =
  | "research"
  | "simulation"
  | "pr_review"
  | "execution"
  | "folding"
  | "analysis"
  | "completed"
  | "failed";

// Start a new AI-driven protein design workflow
export const startAgentWorkflow = mutation({
  args: {
    prompt: v.string(), // User's research prompt
    userId: v.string(),
    workflowName: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const { prompt, userId, workflowName } = args;

    // Create workflow record
    const workflowId = await ctx.db.insert("agentWorkflows", {
      prompt,
      userId,
      name: workflowName || `Protein Design ${Date.now()}`,
      stage: "research",
      status: "active",
      createdAt: Date.now(),
      updatedAt: Date.now(),

      // Agent progress tracking
      agents: {
        inkeep: { status: "pending", startedAt: undefined, completedAt: undefined },
        daytona: { status: "waiting", startedAt: undefined, completedAt: undefined },
        coderabbit: { status: "waiting", startedAt: undefined, completedAt: undefined },
        colabfold: { status: "waiting", startedAt: undefined, completedAt: undefined },
      },

      // Results from each stage
      results: {
        research: undefined,
        simulation: undefined,
        prReview: undefined,
        sequence: undefined,
        foldingJob: undefined,
        analysis: undefined,
      }
    });

    // Start the first agent (Inkeep research)
    await ctx.scheduler.runAfter(1000, api.aiAgents.executeInkeepResearch, {
      workflowId,
      prompt
    });

    return workflowId;
  },
});

// Execute Inkeep AI research phase
export const executeInkeepResearch = action({
  args: {
    workflowId: v.id("agentWorkflows"),
    prompt: v.string(),
  },
  handler: async (ctx, args) => {
    const { workflowId, prompt } = args;

    try {
      // Update workflow status
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "research",
        agentUpdate: { agent: "inkeep", status: "running", startedAt: Date.now() }
      });

      // Execute research using Gemini 2.0 Flash Lite
      const researchResults = await executeGeminiResearch(ctx, prompt);

      // Save research results
      await ctx.runMutation(api.aiAgents.saveStageResults, {
        workflowId,
        stage: "research",
        results: researchResults,
        agentUpdate: { agent: "inkeep", status: "completed", completedAt: Date.now() }
      });

      // Trigger next stage (Daytona simulation)
      await ctx.scheduler.runAfter(2000, api.aiAgents.executeDaytonaSimulationAction, {
        workflowId,
        researchData: researchResults
      });

    } catch (error) {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "research",
        agentUpdate: {
          agent: "inkeep",
          status: "failed",
          completedAt: Date.now(),
          error: error instanceof Error ? error.message : "Unknown error"
        }
      });
      throw error;
    }
  },
});

// Execute Daytona simulation phase
export const executeDaytonaSimulationAction = action({
  args: {
    workflowId: v.id("agentWorkflows"),
    researchData: v.any(),
  },
  handler: async (ctx, args) => {
    const { workflowId, researchData } = args;

    try {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "simulation",
        agentUpdate: { agent: "daytona", status: "running", startedAt: Date.now() }
      });

      // Extract sequence from research data
      const sequence = researchData.proteinTargets?.[0]?.expectedSequence ||
                      researchData.suggestedSequence ||
                      "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG";

      // Run Daytona molecular dynamics simulation
      const { runDaytonaSimulation } = await import("./daytonaSimulation");
      const simulationResults = await runDaytonaSimulation(ctx, {
        sequence,
        structure: researchData.structure,
        config: {
          temperature: 310, // Body temperature
          pressure: 1.01325,
          simulationTime: 50, // 50ns for production
          forceField: 'AMBER',
          solvent: 'water',
          ensemble: 'NPT'
        },
        workflowId
      });

      // Enhanced results with Daytona insights
      const enhancedResults = {
        ...simulationResults,
        sequence,
        optimizedSequence: sequence, // Can be modified based on simulation
        stabilityAnalysis: {
          score: simulationResults.stabilityScore,
          rmsd: simulationResults.rmsd[simulationResults.rmsd.length - 1],
          foldingEvents: simulationResults.foldingPathway,
          bindingSites: simulationResults.bindingSites
        }
      };

      await ctx.runMutation(api.aiAgents.saveStageResults, {
        workflowId,
        stage: "simulation",
        results: enhancedResults,
        agentUpdate: { agent: "daytona", status: "completed", completedAt: Date.now() }
      });

      // Trigger PR review stage with simulation data
      await ctx.scheduler.runAfter(2000, api.aiAgents.executeCoderabbitPR, {
        workflowId,
        simulationData: enhancedResults
      });

    } catch (error) {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "simulation",
        agentUpdate: {
          agent: "daytona",
          status: "failed",
          completedAt: Date.now(),
          error: error instanceof Error ? error.message : "Unknown error"
        }
      });
      throw error;
    }
  },
});

// Execute Coderabbit PR review phase
export const executeCoderabbitPR = action({
  args: {
    workflowId: v.id("agentWorkflows"),
    simulationData: v.any(),
  },
  handler: async (ctx, args) => {
    const { workflowId, simulationData } = args;

    try {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "pr_review",
        agentUpdate: { agent: "coderabbit", status: "running", startedAt: Date.now() }
      });

      // Execute Coderabbit PR review
      const prResults = await executeCoderabbitReview(simulationData);

      await ctx.runMutation(api.aiAgents.saveStageResults, {
        workflowId,
        stage: "pr_review",
        results: prResults,
        agentUpdate: { agent: "coderabbit", status: "completed", completedAt: Date.now() }
      });

      // Trigger ColabFold execution
      await ctx.scheduler.runAfter(2000, api.aiAgents.executeColabFold, {
        workflowId,
        approvedSequence: prResults.approvedSequence || ""
      });

    } catch (error) {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "pr_review",
        agentUpdate: {
          agent: "coderabbit",
          status: "failed",
          completedAt: Date.now(),
          error: error instanceof Error ? error.message : "Unknown error"
        }
      });
      throw error;
    }
  },
});

// Execute ColabFold protein folding
export const executeColabFold = action({
  args: {
    workflowId: v.id("agentWorkflows"),
    approvedSequence: v.string(),
  },
  handler: async (ctx, args) => {
    const { workflowId, approvedSequence } = args;

    try {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "folding",
        agentUpdate: { agent: "colabfold", status: "running", startedAt: Date.now() }
      });

      // Submit to existing protein folding pipeline
      const workflow = await ctx.runQuery(api.aiAgents.getWorkflow, { workflowId });
      if (!workflow) throw new Error("Workflow not found");

      const jobId = await ctx.runMutation(api.proteinJobs.submitJob, {
        sequence: approvedSequence,
        name: `AI-Designed: ${workflow.name}`,
        userId: workflow.userId,
        numModels: 1,
        numRecycles: 3,
        useTemplates: false,
        useAmber: false,
      });

      await ctx.runMutation(api.aiAgents.saveStageResults, {
        workflowId,
        stage: "folding",
        results: { jobId, sequence: approvedSequence },
        agentUpdate: { agent: "colabfold", status: "completed", completedAt: Date.now() }
      });

      // Move to analysis stage
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "analysis",
        agentUpdate: { agent: "colabfold", status: "completed", completedAt: Date.now() }
      });

    } catch (error) {
      await ctx.runMutation(api.aiAgents.updateWorkflowStage, {
        workflowId,
        stage: "folding",
        agentUpdate: {
          agent: "colabfold",
          status: "failed",
          completedAt: Date.now(),
          error: error instanceof Error ? error.message : "Unknown error"
        }
      });
      throw error;
    }
  },
});

// Update agent status
export const updateAgentStatus = mutation({
  args: {
    workflowId: v.id("aiWorkflows"),
    agent: v.string(),
    status: v.string(),
    result: v.optional(v.any()),
  },
  handler: async (ctx, args) => {
    const { workflowId, agent, status, result } = args;

    const workflow = await ctx.db.get(workflowId);
    if (!workflow) throw new Error("Workflow not found");

    await ctx.db.patch(workflowId, {
      [`agents.${agent}.status`]: status,
      [`agents.${agent}.completedAt`]: status === 'completed' ? Date.now() : undefined,
      [`results.${agent}`]: result,
      updatedAt: Date.now(),
    });
  },
});

// Helper mutations
export const updateWorkflowStage = mutation({
  args: {
    workflowId: v.id("agentWorkflows"),
    stage: v.string(),
    agentUpdate: v.optional(v.object({
      agent: v.string(),
      status: v.string(),
      startedAt: v.optional(v.number()),
      completedAt: v.optional(v.number()),
      error: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    const { workflowId, stage, agentUpdate } = args;

    const updates: any = {
      stage: stage as WorkflowStage,
      updatedAt: Date.now(),
    };

    if (agentUpdate) {
      updates[`agents.${agentUpdate.agent}`] = {
        status: agentUpdate.status,
        startedAt: agentUpdate.startedAt,
        completedAt: agentUpdate.completedAt,
        error: agentUpdate.error,
      };
    }

    await ctx.db.patch(workflowId, updates);
  },
});

export const saveStageResults = mutation({
  args: {
    workflowId: v.id("agentWorkflows"),
    stage: v.string(),
    results: v.any(),
    agentUpdate: v.optional(v.object({
      agent: v.string(),
      status: v.string(),
      completedAt: v.optional(v.number()),
    })),
  },
  handler: async (ctx, args) => {
    const { workflowId, stage, results, agentUpdate } = args;

    const updates: any = {
      [`results.${stage}`]: results,
      updatedAt: Date.now(),
    };

    if (agentUpdate) {
      updates[`agents.${agentUpdate.agent}`] = {
        status: agentUpdate.status,
        completedAt: agentUpdate.completedAt,
      };
    }

    await ctx.db.patch(workflowId, updates);
  },
});

// Query functions
export const getWorkflow = query({
  args: { workflowId: v.id("agentWorkflows") },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.workflowId);
  },
});

export const getUserWorkflows = query({
  args: { userId: v.string() },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("agentWorkflows")
      .withIndex("by_user", (q) => q.eq("userId", args.userId))
      .order("desc")
      .collect();
  },
});

// Agent execution using Gemini 2.0 Flash Lite
async function executeGeminiResearch(ctx: any, prompt: string) {
  const apiKey = process.env.GOOGLE_API_KEY;
  if (!apiKey) throw new Error("Missing GOOGLE_API_KEY env var in Convex deployment");

  // Ask for structured JSON back to populate workflow UI
  const system = `You are a protein research assistant. Given a user prompt, propose a few protein targets and one primary candidate sequence to fold. Return only JSON matching the provided schema. Avoid prose.`;

  const schema = {
    type: "object",
    properties: {
      summary: { type: "string" },
      proteinTargets: {
        type: "array",
        items: {
          type: "object",
          properties: {
            name: { type: "string" },
            functionHypothesis: { type: "string" },
            expectedSequence: { type: "string" },
          },
          required: ["name", "functionHypothesis", "expectedSequence"],
        },
      },
      citations: { type: "array", items: { type: "string" } },
      risks: { type: "array", items: { type: "string" } },
      recommendedAssays: { type: "array", items: { type: "string" } },
    },
    required: ["summary", "proteinTargets"],
  } as const;

  const body = {
    contents: [
      {
        role: "user",
        parts: [
          { text: system },
          { text: `Prompt: ${prompt}` },
          { text: "Respond in JSON only." },
        ],
      },
    ],
    generationConfig: {
      temperature: 0.3,
      topK: 32,
      topP: 0.95,
      response_mime_type: "application/json",
      response_schema: schema,
    },
  };

  const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-lite:generateContent?key=${apiKey}`;
  const resp = await ctx.fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`Gemini request failed: ${resp.status} ${errText}`);
  }

  const data = await resp.json();
  // Extract JSON text from model output
  const text = data?.candidates?.[0]?.content?.parts?.[0]?.text || data?.candidates?.[0]?.content?.parts?.[0]?.inlineData?.data;
  let parsed: any;
  try {
    parsed = typeof text === "string" ? JSON.parse(text) : text;
  } catch {
    parsed = { summary: "Research summary unavailable", proteinTargets: [] };
  }
  return parsed;
}

async function executeDaytonaSimulationHelper(researchData: any) {
  // Use Daytona integration
  const { daytonaClient } = await import("./integrations/daytona");

  // Use the best protein target from research
  const bestTarget = researchData.proteinTargets[0];
  const sequence = bestTarget?.expectedSequence || "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG";

  const simulationResults = await daytonaClient.runSimulation({
    sequence,
    simulationType: 'molecular_dynamics',
    duration: 10, // 10ns simulation
    temperature: 310, // Body temperature (37°C)
    pH: 7.4,
    solvent: 'explicit',
    forceField: 'amber'
  });

  return simulationResults;
}

async function executeCoderabbitReview(simulationData: any) {
  // Use Coderabbit integration
  const { coderabbitClient } = await import("./integrations/coderabbit");

  const reviewResults = await coderabbitClient.reviewProteinDesign({
    repositoryUrl: "https://github.com/your-org/protein-designs",
    branchName: `ai-design-${Date.now()}`,
    proteinDesign: {
      sequence: simulationData.optimizedSequence || simulationData.sequence,
      name: `AI-Designed Protein ${Date.now()}`,
      simulationResults: simulationData,
      researchData: simulationData
    },
    reviewCriteria: {
      checkSequenceValidity: true,
      validateStructuralPredictions: true,
      assessStability: true,
      checkSafety: true
    }
  });

  return reviewResults;
}
