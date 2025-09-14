import { v } from "convex/values";
import { action, internalMutation, internalQuery } from "./_generated/server";
import { internal } from "./_generated/api";

// Main worker action that processes protein folding jobs
export const processProteinJob = action({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    const { jobId } = args;

    // Get job details
    const job = await ctx.runQuery(internal.proteinFoldingWorker.getJob, { jobId });
    if (!job) {
      throw new Error("Job not found");
    }

    // Update status to processing
    await ctx.runMutation(internal.proteinFoldingWorker.updateJobStatus, {
      jobId,
      status: "processing",
    });

    try {
      // Simulate protein folding process
      const startTime = Date.now();

      // Generate mock protein structure data
      const pdbData = generatePDBStructure(job.sequence, jobId);
      const confidenceData = generateConfidenceScores(job.sequence.length);
      const paeMatrix = generatePAEMatrix(job.sequence.length);

      // Calculate processing time
      const processingTime = (Date.now() - startTime) / 1000;

      // Save PDB artifact
      await ctx.runMutation(internal.proteinFoldingWorker.saveArtifact, {
        jobId,
        type: "pdb",
        filename: `protein_${jobId}.pdb`,
        data: Buffer.from(pdbData).toString('base64'),
        mimeType: "text/plain",
      });

      // Generate and save confidence plot
      const confidencePlot = generateConfidencePlotData(confidenceData.plddt);
      await ctx.runMutation(internal.proteinFoldingWorker.saveArtifact, {
        jobId,
        type: "confidence_plot",
        filename: `confidence_${jobId}.json`,
        data: JSON.stringify(confidencePlot),
        mimeType: "application/json",
      });

      // Generate and save PAE plot
      const paePlot = generatePAEPlotData(paeMatrix);
      await ctx.runMutation(internal.proteinFoldingWorker.saveArtifact, {
        jobId,
        type: "pae_plot",
        filename: `pae_${jobId}.json`,
        data: JSON.stringify(paePlot),
        mimeType: "application/json",
      });

      // Save results
      const globalConfidence = confidenceData.plddt.reduce((a, b) => a + b, 0) / confidenceData.plddt.length;
      await ctx.runMutation(internal.proteinFoldingWorker.saveResults, {
        jobId,
        plddtScores: confidenceData.plddt,
        paeMatrix,
        globalConfidence,
        numResidues: job.sequence.length,
        numModels: job.numModels || 1,
        bestModel: 0,
      });

      // Update job status to completed
      await ctx.runMutation(internal.proteinFoldingWorker.updateJobStatus, {
        jobId,
        status: "completed",
        processingTime,
      });

      return {
        success: true,
        jobId,
        processingTime,
        globalConfidence,
      };

    } catch (error) {
      // Update job status to failed
      await ctx.runMutation(internal.proteinFoldingWorker.updateJobStatus, {
        jobId,
        status: "failed",
        error: error instanceof Error ? error.message : "Unknown error",
      });

      throw error;
    }
  },
});

// Internal query to get job details
export const getJob = internalQuery({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    return await ctx.db.get(args.jobId);
  },
});

// Internal mutation to update job status
export const updateJobStatus = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    status: v.union(
      v.literal("processing"),
      v.literal("completed"),
      v.literal("failed")
    ),
    processingTime: v.optional(v.number()),
    error: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const { jobId, status, processingTime, error } = args;

    const updates: any = {
      status,
      completedAt: status === "completed" || status === "failed" ? Date.now() : undefined,
    };

    if (processingTime !== undefined) {
      updates.processingTime = processingTime;
    }

    if (error) {
      updates.error = error;
    }

    await ctx.db.patch(jobId, updates);
  },
});

// Internal mutation to save artifacts
export const saveArtifact = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    type: v.union(
      v.literal("pdb"),
      v.literal("confidence_plot"),
      v.literal("pae_plot"),
      v.literal("msa"),
      v.literal("log")
    ),
    filename: v.string(),
    data: v.string(),
    mimeType: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const { jobId, type, filename, data, mimeType } = args;

    await ctx.db.insert("proteinArtifacts", {
      jobId,
      type,
      filename,
      data,
      size: data.length,
      mimeType,
      createdAt: Date.now(),
    });
  },
});

// Internal mutation to save results
export const saveResults = internalMutation({
  args: {
    jobId: v.id("proteinJobs"),
    plddtScores: v.array(v.number()),
    paeMatrix: v.array(v.array(v.number())),
    globalConfidence: v.number(),
    numResidues: v.number(),
    numModels: v.number(),
    bestModel: v.number(),
  },
  handler: async (ctx, args) => {
    const { jobId, ...results } = args;

    await ctx.db.insert("proteinResults", {
      jobId,
      ...results,
      createdAt: Date.now(),
    });
  },
});

// Helper function to generate mock PDB structure
function generatePDBStructure(sequence: string, jobId: string): string {
  const lines: string[] = [];
  lines.push("HEADER    PROTEIN STRUCTURE PREDICTION");
  lines.push(`TITLE     PREDICTED STRUCTURE FOR SEQUENCE OF LENGTH ${sequence.length}`);
  lines.push(`REMARK    GENERATED BY CONVEX WORKER`);
  lines.push(`REMARK    JOB ID ${jobId}`);
  lines.push(`REMARK    TIMESTAMP ${new Date().toISOString()}`);
  lines.push("");

  // Generate a simple alpha helix structure
  const maxResidues = Math.min(50, sequence.length);
  for (let i = 0; i < maxResidues; i++) {
    const aa = sequence[i];
    const x = i * 1.5;
    const y = Math.sin(i * 0.3) * 2.0;
    const z = Math.cos(i * 0.3) * 2.0;

    // N atom
    lines.push(
      `ATOM  ${String(i * 4 + 1).padStart(5)}  N   ${aa} A${String(i + 1).padStart(4)}    ${x.toFixed(3).padStart(8)}${y.toFixed(3).padStart(8)}${z.toFixed(3).padStart(8)}  1.00 50.00           N`
    );

    // CA atom
    lines.push(
      `ATOM  ${String(i * 4 + 2).padStart(5)}  CA  ${aa} A${String(i + 1).padStart(4)}    ${(x + 1.0).toFixed(3).padStart(8)}${y.toFixed(3).padStart(8)}${z.toFixed(3).padStart(8)}  1.00 50.00           C`
    );

    // C atom
    lines.push(
      `ATOM  ${String(i * 4 + 3).padStart(5)}  C   ${aa} A${String(i + 1).padStart(4)}    ${(x + 2.0).toFixed(3).padStart(8)}${y.toFixed(3).padStart(8)}${z.toFixed(3).padStart(8)}  1.00 50.00           C`
    );

    // O atom
    lines.push(
      `ATOM  ${String(i * 4 + 4).padStart(5)}  O   ${aa} A${String(i + 1).padStart(4)}    ${(x + 3.0).toFixed(3).padStart(8)}${y.toFixed(3).padStart(8)}${z.toFixed(3).padStart(8)}  1.00 50.00           O`
    );
  }

  lines.push("END");
  return lines.join("\n");
}

// Helper function to generate confidence scores
function generateConfidenceScores(sequenceLength: number): { plddt: number[] } {
  const plddt: number[] = [];

  for (let i = 0; i < sequenceLength; i++) {
    // Generate realistic confidence scores (higher in middle, lower at ends)
    let score = 0.6 + Math.random() * 0.35;

    // Lower confidence at termini
    if (i < 5 || i >= sequenceLength - 5) {
      score *= 0.7;
    }

    plddt.push(score);
  }

  return { plddt };
}

// Helper function to generate PAE matrix
function generatePAEMatrix(sequenceLength: number): number[][] {
  const matrix: number[][] = [];

  for (let i = 0; i < sequenceLength; i++) {
    const row: number[] = [];
    for (let j = 0; j < sequenceLength; j++) {
      const distance = Math.abs(i - j);
      let pae: number;

      if (distance === 0) {
        pae = 0.1;
      } else if (distance <= 5) {
        pae = 0.1 + Math.random() * 0.2;
      } else if (distance <= 20) {
        pae = 0.3 + Math.random() * 0.3;
      } else {
        pae = 0.5 + Math.random() * 0.5;
      }

      row.push(pae);
    }
    matrix.push(row);
  }

  return matrix;
}

// Helper function to generate confidence plot data
function generateConfidencePlotData(plddtScores: number[]): any {
  return {
    type: "line",
    data: {
      labels: plddtScores.map((_, i) => i + 1),
      datasets: [{
        label: "pLDDT Confidence Score",
        data: plddtScores,
        borderColor: "rgb(75, 192, 192)",
        backgroundColor: "rgba(75, 192, 192, 0.2)",
        tension: 0.1
      }]
    },
    options: {
      responsive: true,
      plugins: {
        title: {
          display: true,
          text: "Per-Residue Confidence Scores"
        },
        annotation: {
          annotations: {
            threshold: {
              type: "line",
              yMin: 0.7,
              yMax: 0.7,
              borderColor: "rgb(255, 99, 132)",
              borderWidth: 2,
              borderDash: [5, 5],
              label: {
                content: "Confidence threshold",
                enabled: true,
                position: "end"
              }
            }
          }
        }
      },
      scales: {
        x: {
          title: {
            display: true,
            text: "Residue Position"
          }
        },
        y: {
          title: {
            display: true,
            text: "pLDDT Score"
          },
          min: 0,
          max: 1
        }
      }
    }
  };
}

// Helper function to generate PAE plot data
function generatePAEPlotData(paeMatrix: number[][]): any {
  return {
    type: "heatmap",
    data: paeMatrix,
    options: {
      title: "Predicted Aligned Error (PAE) Matrix",
      xLabel: "Residue Position",
      yLabel: "Residue Position",
      colorScale: "viridis",
      reverseScale: true,
      min: 0,
      max: 1
    }
  };
}

// Scheduled function to process queued jobs automatically
export const processQueuedJobs = action({
  args: {},
  handler: async (ctx): Promise<{ processed: number; timestamp: number }> => {
    // Get all queued jobs
    const queuedJobs = await ctx.runQuery(internal.proteinFoldingWorker.getQueuedJobs, {});

    console.log(`Found ${queuedJobs.length} queued jobs`);

    // Process each job
    for (const job of queuedJobs) {
      try {
        console.log(`Processing job ${job._id}`);
        await ctx.runAction(internal.proteinFoldingWorker.processProteinJob, { jobId: job._id });
        console.log(`Successfully processed job ${job._id}`);
      } catch (error) {
        console.error(`Failed to process job ${job._id}:`, error);
      }

      // Add a small delay between jobs
      await new Promise(resolve => setTimeout(resolve, 1000));
    }

    return {
      processed: queuedJobs.length,
      timestamp: Date.now()
    };
  },
});

// Internal query to get queued jobs
export const getQueuedJobs = internalQuery({
  args: {},
  handler: async (ctx) => {
    return await ctx.db
      .query("proteinJobs")
      .withIndex("by_status", (q) => q.eq("status", "queued"))
      .take(10); // Process up to 10 jobs at a time
  },
});