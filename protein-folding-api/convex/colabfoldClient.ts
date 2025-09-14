/**
 * ColabFold API Client for Convex
 * Integrates with the production ColabFold API service
 */

import { v } from "convex/values";
import { action, internalMutation } from "./_generated/server";
import { internal } from "./_generated/api";

// Configuration
const COLABFOLD_API_URL = process.env.COLABFOLD_API_URL || "http://localhost:8000";
const COLABFOLD_API_KEY = process.env.COLABFOLD_API_KEY || "";

interface ColabFoldJobRequest {
  sequence: string;
  jobId: string;
  webhookUrl?: string;
  options?: {
    numModels?: number;
    numRecycles?: number;
    useTemplates?: boolean;
    useAmber?: boolean;
  };
}

interface ColabFoldJobResponse {
  job_id: string;
  status: string;
  message: string;
  estimated_time?: number;
  queue_position?: number;
}

interface ColabFoldResult {
  job_id: string;
  status: string;
  sequence: string;
  sequence_length: number;
  pdb_data?: string;
  pdb_url?: string;
  confidence_scores?: number[];
  pae_matrix?: number[][];
  global_confidence?: number;
  num_models: number;
  processing_time: number;
  artifacts?: Record<string, string>;
}

/**
 * Submit a protein folding job to ColabFold API
 */
export const submitToColabFold = action({
  args: {
    jobId: v.id("proteinJobs"),
    sequence: v.string(),
    webhookUrl: v.optional(v.string()),
    options: v.optional(v.object({
      numModels: v.optional(v.number()),
      numRecycles: v.optional(v.number()),
      useTemplates: v.optional(v.boolean()),
      useAmber: v.optional(v.boolean()),
    })),
  },
  handler: async (ctx, args): Promise<ColabFoldJobResponse> => {
    const { jobId, sequence, webhookUrl, options } = args;

    try {
      // Prepare request payload
      const payload: ColabFoldJobRequest = {
        sequence,
        jobId,
        webhookUrl: webhookUrl || `${process.env.CONVEX_URL}/http/colabfold-webhook`,
        options: {
          numModels: options?.numModels || 5,
          numRecycles: options?.numRecycles || 3,
          useTemplates: options?.useTemplates || false,
          useAmber: options?.useAmber || false,
        },
      };

      // Submit to ColabFold API
      const response = await fetch(`${COLABFOLD_API_URL}/api/v1/fold`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": COLABFOLD_API_KEY,
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const error = await response.text();
        throw new Error(`ColabFold API error: ${response.status} - ${error}`);
      }

      const result: ColabFoldJobResponse = await response.json();

      // Update job status in database
      await ctx.runMutation(internal.colabfoldClient.updateJobSubmitted, {
        jobId,
        colabfoldJobId: result.job_id,
        estimatedTime: result.estimated_time,
      });

      return result;

    } catch (error) {
      console.error("Failed to submit to ColabFold:", error);

      // Update job status to failed
      await ctx.runMutation(internal.colabfoldClient.updateJobFailed, {
        jobId,
        error: error instanceof Error ? error.message : "Unknown error",
      });

      throw error;
    }
  },
});

/**
 * Check status of a ColabFold job
 */
export const checkColabFoldStatus = action({
  args: {
    jobId: v.id("proteinJobs"),
    colabfoldJobId: v.string(),
  },
  handler: async (ctx, args) => {
    const { jobId, colabfoldJobId } = args;

    try {
      const response = await fetch(`${COLABFOLD_API_URL}/api/v1/status/${colabfoldJobId}`, {
        headers: {
          "X-API-Key": COLABFOLD_API_KEY,
        },
      });

      if (!response.ok) {
        throw new Error(`Failed to get status: ${response.status}`);
      }

      const status = await response.json();

      // Update job status in database
      await ctx.runMutation(internal.colabfoldClient.updateJobStatus, {
        jobId,
        status: status.status,
        progress: status.progress,
      });

      return status;

    } catch (error) {
      console.error("Failed to check ColabFold status:", error);
      throw error;
    }
  },
});

/**
 * Retrieve results from ColabFold API
 */
export const getColabFoldResults = action({
  args: {
    jobId: v.id("proteinJobs"),
    colabfoldJobId: v.string(),
  },
  handler: async (ctx, args): Promise<ColabFoldResult> => {
    const { jobId, colabfoldJobId } = args;

    try {
      const response = await fetch(`${COLABFOLD_API_URL}/api/v1/results/${colabfoldJobId}`, {
        headers: {
          "X-API-Key": COLABFOLD_API_KEY,
        },
      });

      if (!response.ok) {
        throw new Error(`Failed to get results: ${response.status}`);
      }

      const results: ColabFoldResult = await response.json();

      // Save results to database
      await ctx.runMutation(internal.colabfoldClient.saveResults, {
        jobId,
        results: {
          pdbData: results.pdb_data,
          pdbUrl: results.pdb_url,
          confidenceScores: results.confidence_scores || [],
          paeMatrix: results.pae_matrix || [],
          globalConfidence: results.global_confidence || 0,
          numModels: results.num_models,
          processingTime: results.processing_time,
          artifacts: results.artifacts,
        },
      });

      return results;

    } catch (error) {
      console.error("Failed to get ColabFold results:", error);
      throw error;
    }
  },
});

/**
 * Process a protein job using ColabFold API
 */
export const processWithColabFold = action({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    const { jobId } = args;

    try {
      // Get job details
      const job = await ctx.runQuery(internal.proteinFoldingWorker.getJob, { jobId });
      if (!job) {
        throw new Error("Job not found");
      }

      // Submit to ColabFold
      const submission = await submitToColabFold(ctx, {
        jobId,
        sequence: job.sequence,
        options: {
          numModels: job.numModels,
          numRecycles: job.numRecycles,
          useTemplates: job.useTemplates,
          useAmber: job.useAmber,
        },
      });

      // Poll for completion (in production, use webhooks instead)
      let attempts = 0;
      const maxAttempts = 120; // 10 minutes with 5-second intervals

      while (attempts < maxAttempts) {
        await new Promise(resolve => setTimeout(resolve, 5000)); // Wait 5 seconds

        const status = await checkColabFoldStatus(ctx, {
          jobId,
          colabfoldJobId: submission.job_id,
        });

        if (status.status === "completed") {
          // Get and save results
          const results = await getColabFoldResults(ctx, {
            jobId,
            colabfoldJobId: submission.job_id,
          });

          return {
            success: true,
            jobId,
            results,
          };
        } else if (status.status === "failed") {
          throw new Error(`ColabFold job failed: ${status.error_message}`);
        }

        attempts++;
      }

      throw new Error("ColabFold job timed out");

    } catch (error) {
      console.error("Failed to process with ColabFold:", error);

      await ctx.runMutation(internal.colabfoldClient.updateJobFailed, {
        jobId,
        error: error instanceof Error ? error.message : "Unknown error",
      });

      throw error;
    }
  },
});

// Internal mutations for updating job status

export const updateJobSubmitted = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    colabfoldJobId: v.string(),
    estimatedTime: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.jobId, {
      status: "processing",
      colabNotebookId: args.colabfoldJobId,
    });
  },
});

export const updateJobStatus = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    status: v.string(),
    progress: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const updates: any = {
      status: args.status,
    };

    if (args.progress !== undefined) {
      updates.processingProgress = args.progress;
    }

    await ctx.db.patch(args.jobId, updates);
  },
});

export const updateJobFailed = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    error: v.string(),
  },
  handler: async (ctx, args) => {
    await ctx.db.patch(args.jobId, {
      status: "failed",
      error: args.error,
      completedAt: Date.now(),
    });
  },
});

export const saveResults = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    results: v.object({
      pdbData: v.optional(v.string()),
      pdbUrl: v.optional(v.string()),
      confidenceScores: v.array(v.number()),
      paeMatrix: v.array(v.array(v.number())),
      globalConfidence: v.number(),
      numModels: v.number(),
      processingTime: v.number(),
      artifacts: v.optional(v.any()),
    }),
  },
  handler: async (ctx, args) => {
    const { jobId, results } = args;

    // Update job status
    await ctx.db.patch(jobId, {
      status: "completed",
      completedAt: Date.now(),
      processingTime: results.processingTime,
    });

    // Save PDB artifact if available
    if (results.pdbData) {
      await ctx.db.insert("proteinArtifacts", {
        jobId,
        type: "pdb",
        filename: `protein_${jobId}.pdb`,
        data: results.pdbData,
        size: results.pdbData.length,
        mimeType: "text/plain",
        createdAt: Date.now(),
      });
    }

    // Save results
    await ctx.db.insert("proteinResults", {
      jobId,
      plddtScores: results.confidenceScores,
      paeMatrix: results.paeMatrix,
      globalConfidence: results.globalConfidence,
      numResidues: results.confidenceScores.length,
      numModels: results.numModels,
      bestModel: 0,
      createdAt: Date.now(),
    });
  },
});