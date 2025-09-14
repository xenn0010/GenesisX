GenesisX: Your AI Research Teammate
An autonomous AI agent that accelerates genetic engineering research from years to minutes. We're turning biological discovery into a software development lifecycle.

The Narrative: From Benign to Blight... and Back Again
Our demo tells a powerful story in three acts:

The Hypothesis: We task our AI Teammate with a mission: "Analyze this harmless baker's yeast. Propose a single mutation to one of its proteins that could theoretically turn it into a plant pathogen, like a real fungus that causes blight."

The Weapon: The agent autonomously researches protein databases, compares sequences, and designs the mutation. It then sends this new "blight protein" to ColabFold to visualize the threat it has created.

The Cure: We then give the agent its final order: "Now, design a cure. Create a small molecule that will bind to and neutralize the blight protein you just made." The agent designs an inhibitor peptide and uses ColabFold to simulate the cure docking perfectly with the threat, rendering it harmless.

This entire research cycle, from hypothesis to cure, is completed in minutes, live on stage.

Architecture Overview
This diagram shows how user prompts trigger the agent to use its tools, update its memory, and interact with the world of bioinformatics.

[Frontend: React + Vite] <--> [Convex DB: Real-time State]
       ^
       | (User Prompts & Results)
       v
[Inkeep Agent: The Brain]
       |
       | (Executes Research Plan)
       v
[Daytona: Secure Execution Environment]
       |
       |--> [Tool 1: UniProt API Wrapper]
       |--> [Tool 2: NCBI BLAST API Wrapper]
       |--> [Tool 3: ColabFold API Wrapper]
       |--> [Tool 4: "Genetic Linter" (CodeRabbit Logic)]

Tech Stack
AI Agent Framework: Inkeep

Real-time Database: Convex

Secure Backend Environment: Daytona

"Genetic Linter" Concept: CodeRabbit

Frontend: React, Vite, TailwindCSS

3D Visualization: NGL.js

Bioinformatics APIs: ColabFold, UniProt, NCBI BLAST

🚀 Getting Started: Step-by-Step Setup
1. Prerequisites
Node.js (v18+)

Python (v3.9+)

Git

2. Clone & Install
# Clone the repository
git clone <your-repo-url>
cd GenesisX

# Install frontend dependencies
npm install

# Install backend Python dependencies
pip install -r requirements.txt

3. Environment Variables
Create a file named .env.local in the root of the project. This is the heart of your configuration.

# .env.local

# Inkeep API Key and Agent ID
VITE_INKEEP_API_KEY="YOUR_INKEEP_API_KEY"
VITE_INKEEP_AGENT_ID="YOUR_AGENT_ID"

# Convex Deployment URL
VITE_CONVEX_URL="YOUR_CONVEX_DEPLOYMENT_URL"

# Daytona Environment URL for your backend tools
VITE_DAYTONA_BASE_URL="YOUR_DAYTONA_APP_URL"

4. Run the Application
# Run the React frontend
npm run dev

# In a separate terminal, run the Python backend on Daytona
# (Follow Daytona's instructions for deployment)

Sponsor Tool Integration Guide
This is how each sponsor's technology is a critical part of GenesisX.

1. Inkeep: The Brains of the Operation
Inkeep is our autonomous agent. It receives the high-level mission from the user and uses its tools to execute the research plan.

Integration Steps:

Sign up for an Inkeep account.

Create a new Agent.

In the Agent's "Instructions" or "System Prompt" section, paste the System Prompt from the section below.

Define the agent's Tools, pointing them to your Daytona endpoints (e.g., uniprot_fetch_sequence, colabfold_predict_structure).

Get your API Key and Agent ID and add them to your .env.local file.

The System Prompt for GenesisX:

You are GenesisX, an autonomous AI bioinformatics researcher...
(Paste the full system prompt from our previous conversation here)

2. Convex: The Lab Notebook & Single Source of Truth
Convex provides the real-time database that tracks the status of our research job. The frontend is subscribed to this database, so the UI updates instantly as the agent makes progress.

Integration Steps:

Create a new project on Convex.

In your Convex project, define the schema in the convex/schema.ts file.

Deploy the schema.

Get your Deployment URL from the Convex dashboard and add it to your .env.local file.

Schema (convex/schema.ts):

import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

export default defineSchema({
  jobs: defineTable({
    prompt: v.string(),
    status: v.string(), // e.g., "ANALYZING", "SIMULATING", "COMPLETE"
    phases: v.array(v.object({
        name: v.string(),
        status: v.string(),
        details: v.string(),
        result_url: v.optional(v.string()),
    })),
    finalPdbThreat: v.optional(v.string()),
    finalPdbCure: v.optional(v.string()),
    finalSummary: v.optional(v.string()),
  }),
});

3. Daytona: The Secure Research Lab
Daytona provides the sandboxed environment where our agent's tools (the Python functions) run. This is crucial because it allows our agent to interact with external APIs (like BLAST and ColabFold) securely and reliably.

Integration Steps:

Set up your Daytona environment.

Create a simple Python web server (e.g., using Flask or FastAPI).

Define API endpoints for each of your tools:

/uniprot-fetch

/blast-align

/colabfold-predict

Deploy this server to Daytona.

Get the public URL for your Daytona app and add it to .env.local as VITE_DAYTONA_BASE_URL.

4. CodeRabbit: The "Genetic Linter" Concept
A full Git-based integration is too complex for a hackathon. Instead, we honor the spirit of CodeRabbit's "code review" by building a real validation service.

Integration Steps:

Within your Daytona backend, create a new endpoint /validate-mutation.

This function takes a base sequence and a proposed mutation (e.g., "A112W").

It performs real validation checks:

Is the original amino acid ('A') actually at position 112?

Is the new amino acid ('W') a valid one?

It returns a status: { "status": "APPROVED", "details": "Mutation is valid." } or "REJECTED".

The Inkeep agent will call this endpoint as the "validation" step in its plan, treating it as a programmatic peer review before running an expensive simulation.

How to Demo
Have the application open on a clean screen.

Paste in the full, high-level prompt to kick off the agent.

Narrate the agent's progress as the status updates in real-time on the UI, thanks to Convex. Read the agent's updates out loud.

When the agent calls ColabFold, say: "The agent has now sent the job to ColabFold for simulation. This can take several minutes, so to respect your time, here is a completed run I started just before the demo."

Switch to a pre-loaded tab that shows the final, completed result: the side-by-side 3D models of the "threat" and the "cure," along with the agent's final research summary.