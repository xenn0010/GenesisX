/* eslint-disable */
/**
 * Generated `api` utility.
 *
 * THIS CODE IS AUTOMATICALLY GENERATED.
 *
 * To regenerate, run `npx convex dev`.
 * @module
 */

import type {
  ApiFromModules,
  FilterApi,
  FunctionReference,
} from "convex/server";
import type * as aiAgents from "../aiAgents.js";
import type * as colabfoldClient from "../colabfoldClient.js";
import type * as crons from "../crons.js";
import type * as daytonaSimulation from "../daytonaSimulation.js";
import type * as http from "../http.js";
import type * as integrations_coderabbit from "../integrations/coderabbit.js";
import type * as integrations_daytona from "../integrations/daytona.js";
import type * as integrations_inkeepAI from "../integrations/inkeepAI.js";
import type * as myFunctions from "../myFunctions.js";
import type * as proteinFoldingWorker from "../proteinFoldingWorker.js";
import type * as proteinJobs from "../proteinJobs.js";

/**
 * A utility for referencing Convex functions in your app's API.
 *
 * Usage:
 * ```js
 * const myFunctionReference = api.myModule.myFunction;
 * ```
 */
declare const fullApi: ApiFromModules<{
  aiAgents: typeof aiAgents;
  colabfoldClient: typeof colabfoldClient;
  crons: typeof crons;
  daytonaSimulation: typeof daytonaSimulation;
  http: typeof http;
  "integrations/coderabbit": typeof integrations_coderabbit;
  "integrations/daytona": typeof integrations_daytona;
  "integrations/inkeepAI": typeof integrations_inkeepAI;
  myFunctions: typeof myFunctions;
  proteinFoldingWorker: typeof proteinFoldingWorker;
  proteinJobs: typeof proteinJobs;
}>;
export declare const api: FilterApi<
  typeof fullApi,
  FunctionReference<any, "public">
>;
export declare const internal: FilterApi<
  typeof fullApi,
  FunctionReference<any, "internal">
>;
