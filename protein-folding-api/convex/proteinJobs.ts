import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { internal } from "./_generated/api";

// Submit a new protein folding job
export const submitJob = mutation({
  args: {
    sequence: v.string(),
    name: v.optional(v.string()),
    userId: v.string(),
    numModels: v.optional(v.number()),
    numRecycles: v.optional(v.number()),
    useTemplates: v.optional(v.boolean()),
    useAmber: v.optional(v.boolean()),
    priority: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const { sequence, name, userId, priority = 1, ...colabFoldParams } = args;
    
    // Validate sequence (basic amino acid check)
    const validAminoAcids = /^[ACDEFGHIKLMNPQRSTVWY]+$/i;
    if (!validAminoAcids.test(sequence)) {
      throw new Error("Invalid protein sequence - only standard amino acids allowed");
    }

    if (sequence.length > 2000) {
      throw new Error("Sequence too long (max 2000 amino acids for free tier)");
    }

    if (sequence.length < 10) {
      throw new Error("Sequence too short (min 10 amino acids)");
    }

    // Create job record
    const jobId = await ctx.db.insert("proteinJobs", {
      sequence: sequence.toUpperCase(),
      name: name || `Protein_${Date.now()}`,
      status: "queued",
      userId,
      submittedAt: Date.now(),
      sequenceLength: sequence.length,
      ...colabFoldParams,
    });

    // Add to job queue
    await ctx.db.insert("jobQueue", {
      jobId,
      priority,
      createdAt: Date.now(),
      updatedAt: Date.now(),
    });

    return jobId;
  },
});

// Get job status
export const getJobStatus = query({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    const job = await ctx.db.get(args.jobId);
    if (!job) {
      throw new Error("Job not found");
    }
    return job;
  },
});

// Get user's jobs
export const getUserJobs = query({
  args: { 
    userId: v.string(),
    status: v.optional(v.union(
      v.literal("queued"),
      v.literal("processing"),
      v.literal("completed"),
      v.literal("failed")
    ))
  },
  handler: async (ctx, args) => {
    const { userId, status } = args;
    
    if (status) {
      return await ctx.db
        .query("proteinJobs")
        .withIndex("by_user_status", (q) => q.eq("userId", userId).eq("status", status))
        .order("desc")
        .collect();
    } else {
      return await ctx.db
        .query("proteinJobs")
        .withIndex("by_user", (q) => q.eq("userId", userId))
        .order("desc")
        .collect();
    }
  },
});

// Get next queued job for Colab worker
export const getNextQueuedJob = mutation({
  args: { 
    colabNotebookId: v.string(),
    maxPriority: v.optional(v.number())
  },
  handler: async (ctx, args) => {
    const { colabNotebookId, maxPriority = 10 } = args;
    
    // Get highest priority queued job
    const queuedJobs = await ctx.db
      .query("jobQueue")
      .withIndex("by_priority")
      .order("desc")
      .filter((q) => q.lte(q.field("priority"), maxPriority))
      .collect();

    for (const queueItem of queuedJobs) {
      const job = await ctx.db.get(queueItem.jobId);
      if (job && job.status === "queued") {
        // Assign this job to the Colab worker and mark it as processing
        await ctx.db.patch(queueItem._id, {
          assignedTo: colabNotebookId,
          updatedAt: Date.now(),
        });
        await ctx.db.patch(queueItem.jobId, {
          status: "processing",
          colabNotebookId,
        });

        return await ctx.db.get(queueItem.jobId);
      }
    }
    
    return null;
  },
});

// Update job status (called by Colab worker)
export const updateJobStatus = mutation({
  args: {
    jobId: v.id("proteinJobs"),
    status: v.union(
      v.literal("processing"),
      v.literal("completed"),
      v.literal("failed")
    ),
    colabNotebookId: v.optional(v.string()),
    error: v.optional(v.string()),
    processingTime: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const { jobId, status, colabNotebookId, error, processingTime } = args;
    
    const updates: any = {
      status,
      completedAt: status === "completed" || status === "failed" ? Date.now() : undefined,
    };

    if (colabNotebookId) {
      updates.colabNotebookId = colabNotebookId;
    }
    
    if (error) {
      updates.error = error;
    }
    
    if (processingTime) {
      updates.processingTime = processingTime;
    }

    await ctx.db.patch(jobId, updates);
  },
});

// Save protein structure artifacts
export const saveArtifact = mutation({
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

// Save protein results (confidence scores, etc.)
export const saveResults = mutation({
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

// Get job artifacts
export const getJobArtifacts = query({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("proteinArtifacts")
      .withIndex("by_job", (q) => q.eq("jobId", args.jobId))
      .collect();
  },
});

// Get job results
export const getJobResults = query({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    return await ctx.db
      .query("proteinResults")
      .withIndex("by_job", (q) => q.eq("jobId", args.jobId))
      .first();
  },
});

// Get PDB data for a job
export const getPDBData = query({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    const pdbArtifact = await ctx.db
      .query("proteinArtifacts")
      .withIndex("by_job_type", (q) => q.eq("jobId", args.jobId).eq("type", "pdb"))
      .first();
    
    return pdbArtifact?.data || null;
  },
});

// Provide the ColabFold notebook URL (static reference)
export const getColabNotebookUrl = query({
  args: {},
  handler: async () => ({
    url: "https://colab.research.google.com/github/sokrypton/ColabFold/blob/main/AlphaFold2.ipynb#scrollTo=mbaIO9pWjaN0",
  }),
});

// Process a job immediately (for testing or manual triggering)
export const processJobNow = mutation({
  args: { jobId: v.id("proteinJobs") },
  handler: async (ctx, args) => {
    const { jobId } = args;

    // Check if job exists and is queued
    const job = await ctx.db.get(jobId);
    if (!job) {
      throw new Error("Job not found");
    }

    if (job.status !== "queued") {
      throw new Error(`Job is not queued (status: ${job.status})`);
    }

    // Schedule the job for immediate processing
    await ctx.scheduler.runAfter(0, internal.proteinFoldingWorker.processProteinJob, { jobId });

    return { message: "Job scheduled for immediate processing", jobId };
  },
});

// Get all jobs (admin function)
export const getAllJobs = query({
  args: {
    status: v.optional(v.union(
      v.literal("queued"),
      v.literal("processing"),
      v.literal("completed"),
      v.literal("failed")
    )),
    limit: v.optional(v.number())
  },
  handler: async (ctx, args) => {
    const { status, limit = 50 } = args;

    const base = ctx.db.query("proteinJobs");
    const q = status
      ? base.withIndex("by_status", (qi) => qi.eq("status", status))
      : base;

    return await q.order("desc").take(limit);
  },
});

