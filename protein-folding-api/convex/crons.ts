import { cronJobs } from "convex/server";
import { internal } from "./_generated/api";

const crons = cronJobs();

// Run every minute to process queued protein folding jobs
crons.interval(
  "process protein folding jobs",
  { minutes: 1 }, // Run every minute
  internal.proteinFoldingWorker.processQueuedJobs
);

// Alternative: Run every 30 seconds for faster processing
// crons.interval(
//   "process protein folding jobs",
//   { seconds: 30 },
//   internal.proteinFoldingWorker.processQueuedJobs
// );

export default crons;