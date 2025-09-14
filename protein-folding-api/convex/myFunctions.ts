import { query } from "./_generated/server";

// Simple health check.
export const ping = query({
  args: {},
  handler: async () => ({ ok: true, now: Date.now() }),
});
