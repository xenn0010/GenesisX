import { httpRouter } from "convex/server";
import { httpAction } from "./_generated/server";
import { api } from "./_generated/api";

const http = httpRouter();

// Submit a protein folding job
http.route({
  path: "/submit-job",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    try {
      const body = await request.json();
      const { sequence, name, userId, ...colabFoldParams } = body;
      
      if (!sequence || !userId) {
        return new Response(JSON.stringify({ 
          error: "Missing required fields: sequence, userId" 
        }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const jobId = await ctx.runMutation(api.proteinJobs.submitJob, {
        sequence,
        name,
        userId,
        ...colabFoldParams,
      });

      return new Response(JSON.stringify({ 
        jobId, 
        status: "queued",
        message: "Job submitted successfully" 
      }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Unknown error" 
      }), {
        status: 400,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Get job status
http.route({
  path: "/job-status/:jobId",
  method: "GET",
  handler: httpAction(async (ctx, request) => {
    try {
      const url = new URL(request.url);
      const jobId = url.pathname.split("/").pop();
      
      if (!jobId) {
        return new Response(JSON.stringify({ error: "Job ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const job = await ctx.runQuery(api.proteinJobs.getJobStatus, {
        jobId: jobId as any, // Type assertion for now
      });

      return new Response(JSON.stringify(job), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Job not found" 
      }), {
        status: 404,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Get user's jobs
http.route({
  path: "/user-jobs/:userId",
  method: "GET",
  handler: httpAction(async (ctx, request) => {
    try {
      const url = new URL(request.url);
      const userId = url.pathname.split("/").pop();
      const status = url.searchParams.get("status");
      
      if (!userId) {
        return new Response(JSON.stringify({ error: "User ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const jobs = await ctx.runQuery(api.proteinJobs.getUserJobs, {
        userId,
        status: status as any,
      });

      return new Response(JSON.stringify(jobs), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Failed to fetch jobs" 
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Get job artifacts
http.route({
  path: "/job-artifacts/:jobId",
  method: "GET",
  handler: httpAction(async (ctx, request) => {
    try {
      const url = new URL(request.url);
      const jobId = url.pathname.split("/").pop();
      
      if (!jobId) {
        return new Response(JSON.stringify({ error: "Job ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const artifacts = await ctx.runQuery(api.proteinJobs.getJobArtifacts, {
        jobId: jobId as any,
      });

      return new Response(JSON.stringify(artifacts), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Failed to fetch artifacts" 
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Get PDB data
http.route({
  path: "/pdb-data/:jobId",
  method: "GET",
  handler: httpAction(async (ctx, request) => {
    try {
      const url = new URL(request.url);
      const jobId = url.pathname.split("/").pop();
      
      if (!jobId) {
        return new Response(JSON.stringify({ error: "Job ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const pdbData = await ctx.runQuery(api.proteinJobs.getPDBData, {
        jobId: jobId as any,
      });

      if (!pdbData) {
        return new Response(JSON.stringify({ error: "PDB data not found" }), {
          status: 404,
          headers: { "Content-Type": "application/json" },
        });
      }

      return new Response(pdbData, {
        status: 200,
        headers: { 
          "Content-Type": "text/plain",
          "Content-Disposition": `attachment; filename="protein_${jobId}.pdb"`
        },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Failed to fetch PDB data" 
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Colab worker endpoints (for internal use)
http.route({
  path: "/worker/colab-notebook",
  method: "GET",
  handler: httpAction(async (ctx) => {
    const { url } = await ctx.runQuery(api.proteinJobs.getColabNotebookUrl, {});
    return new Response(JSON.stringify({ url }), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  }),
});

http.route({
  path: "/worker/get-next-job",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    try {
      const body = await request.json();
      const { colabNotebookId, maxPriority } = body;
      
      if (!colabNotebookId) {
        return new Response(JSON.stringify({ error: "Colab notebook ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const job = await ctx.runMutation(api.proteinJobs.getNextQueuedJob, {
        colabNotebookId,
        maxPriority,
      });

      return new Response(JSON.stringify(job), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Failed to get next job" 
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Update job status (called by Colab worker)
http.route({
  path: "/worker/update-status",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    try {
      const body = await request.json();
      const { jobId, status, colabNotebookId, error, processingTime } = body;
      
      if (!jobId || !status) {
        return new Response(JSON.stringify({ error: "Job ID and status required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      await ctx.runMutation(api.proteinJobs.updateJobStatus, {
        jobId,
        status,
        colabNotebookId,
        error,
        processingTime,
      });

      return new Response(JSON.stringify({ success: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Failed to update status" 
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Save artifacts (called by Colab worker)
http.route({
  path: "/worker/save-artifact",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    try {
      const body = await request.json();
      const { jobId, type, filename, data, mimeType } = body;
      
      if (!jobId || !type || !filename || !data) {
        return new Response(JSON.stringify({ 
          error: "Missing required fields: jobId, type, filename, data" 
        }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      await ctx.runMutation(api.proteinJobs.saveArtifact, {
        jobId,
        type,
        filename,
        data,
        mimeType,
      });

      return new Response(JSON.stringify({ success: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({ 
        error: error instanceof Error ? error.message : "Failed to save artifact" 
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Save results (called by Colab worker)
http.route({
  path: "/worker/save-results",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    try {
      const body = await request.json();
      const { jobId, plddtScores, paeMatrix, globalConfidence, numResidues, numModels, bestModel } = body;

      if (!jobId || !plddtScores || !paeMatrix) {
        return new Response(JSON.stringify({
          error: "Missing required fields: jobId, plddtScores, paeMatrix"
        }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      await ctx.runMutation(api.proteinJobs.saveResults, {
        jobId,
        plddtScores,
        paeMatrix,
        globalConfidence,
        numResidues,
        numModels,
        bestModel,
      });

      return new Response(JSON.stringify({ success: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Failed to save results"
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// AI Agent Workflow Endpoints

// Start new AI-driven protein design workflow
http.route({
  path: "/ai-workflow/start",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    try {
      const body = await request.json();
      const { prompt, userId, workflowName } = body;

      if (!prompt || !userId) {
        return new Response(JSON.stringify({
          error: "Missing required fields: prompt, userId"
        }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const workflowId = await ctx.runMutation(api.aiAgents.startAgentWorkflow, {
        prompt,
        userId,
        workflowName,
      });

      return new Response(JSON.stringify({
        workflowId,
        status: "started",
        message: "AI agent workflow initiated successfully"
      }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Failed to start workflow"
      }), {
        status: 400,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Get workflow status
http.route({
  path: "/ai-workflow/:workflowId",
  method: "GET",
  handler: httpAction(async (ctx, request) => {
    try {
      const url = new URL(request.url);
      const workflowId = url.pathname.split("/").pop();

      if (!workflowId) {
        return new Response(JSON.stringify({ error: "Workflow ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const workflow = await ctx.runQuery(api.aiAgents.getWorkflow, {
        workflowId: workflowId as any,
      });

      return new Response(JSON.stringify(workflow), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Workflow not found"
      }), {
        status: 404,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Get user's AI workflows
http.route({
  path: "/ai-workflows/:userId",
  method: "GET",
  handler: httpAction(async (ctx, request) => {
    try {
      const url = new URL(request.url);
      const userId = url.pathname.split("/").pop();

      if (!userId) {
        return new Response(JSON.stringify({ error: "User ID required" }), {
          status: 400,
          headers: { "Content-Type": "application/json" },
        });
      }

      const workflows = await ctx.runQuery(api.aiAgents.getUserWorkflows, {
        userId,
      });

      return new Response(JSON.stringify(workflows), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Failed to fetch workflows"
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Webhook endpoints for external integrations

// Inkeep AI webhook
http.route({
  path: "/webhooks/inkeep",
  method: "POST",
  handler: httpAction(async () => {
    try {
      // Process Inkeep AI results and continue workflow
      // This would be called by Inkeep AI service when research is complete

      return new Response(JSON.stringify({ success: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Failed to process webhook"
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Daytona webhook
http.route({
  path: "/webhooks/daytona",
  method: "POST",
  handler: httpAction(async () => {
    try {
      // Process Daytona simulation results
      // This would be called when Daytona environment completes simulation

      return new Response(JSON.stringify({ success: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Failed to process webhook"
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

// Coderabbit webhook
http.route({
  path: "/webhooks/coderabbit",
  method: "POST",
  handler: httpAction(async () => {
    try {
      // Process Coderabbit PR review results
      // This would be called when PR review is complete

      return new Response(JSON.stringify({ success: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    } catch (error) {
      return new Response(JSON.stringify({
        error: error instanceof Error ? error.message : "Failed to process webhook"
      }), {
        status: 500,
        headers: { "Content-Type": "application/json" },
      });
    }
  }),
});

export default http;
