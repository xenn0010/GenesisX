#!/usr/bin/env node
// Simple protein sequence linter for CI / local checks.
// Usage:
//  - node scripts/sequence_lint.mjs --text "ACDEFG..."
//  - node scripts/sequence_lint.mjs --file path/to/file.fasta

import fs from "fs";
import path from "path";

const args = process.argv.slice(2);
let inputText = "";
let fileArg = null;
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--text" && i + 1 < args.length) {
    inputText = args[i + 1];
    i++;
  } else if (args[i] === "--file" && i + 1 < args.length) {
    fileArg = args[i + 1];
    i++;
  }
}

// If neither --text nor --file provided, scan default repo locations for sequences.
const defaultScan = !inputText && !fileArg;

try {
  if (fileArg) {
    const raw = fs.readFileSync(fileArg, "utf8");
    inputText = raw;
  }
} catch (e) {
  console.error("Failed to read file:", e.message);
  process.exit(2);
}

function parseFastaToSequence(text) {
  // Strip FASTA headers ('>') and whitespace, join lines
  return text
    .split(/\r?\n/)
    .filter((line) => !line.startsWith(">"))
    .join("")
    .replace(/\s+/g, "")
    .toUpperCase();
}

function lintSequence(seq, { min = 10, max = 2000 } = {}) {
  const issues = [];
  const warnings = [];
  const allowed = new Set("ACDEFGHIKLMNPQRSTVWY".split(""));
  const ambiguous = new Set(["B", "Z", "X"]);

  if (!seq) {
    issues.push("Empty sequence");
    return { ok: false, issues, warnings };
  }

  if (seq.length < min) issues.push(`Sequence too short (min ${min})`);
  if (seq.length > max) issues.push(`Sequence too long (max ${max})`);

  if (/[^A-Z]/.test(seq)) {
    issues.push("Sequence contains non-letter characters");
  }
  if (/[\*\-\s\d]/.test(seq)) {
    issues.push("Sequence contains invalid characters (*, -, space, or digits)");
  }

  let hasAmbiguous = false;
  let hasInvalid = false;
  for (const ch of seq) {
    if (ambiguous.has(ch)) hasAmbiguous = true;
    else if (!allowed.has(ch)) hasInvalid = true;
  }
  if (hasAmbiguous) warnings.push("Contains ambiguous residues (B/Z/X)");
  if (hasInvalid) issues.push("Contains non-standard amino acids");

  // Low-complexity heuristic: dominant residue > 60% or long homopolymer run >= 12
  const freq = new Map();
  let runChar = null;
  let runLen = 0;
  let maxRun = 0;
  for (const ch of seq) {
    freq.set(ch, (freq.get(ch) || 0) + 1);
    if (ch === runChar) runLen++;
    else {
      runChar = ch;
      runLen = 1;
    }
    if (runLen > maxRun) maxRun = runLen;
  }
  const maxCount = Math.max(...freq.values());
  if (maxCount / seq.length > 0.6) warnings.push("Low-complexity composition (dominant residue > 60%)");
  if (maxRun >= 12) warnings.push("Long homopolymer run (>=12)");

  return { ok: issues.length === 0, issues, warnings };
}

function walk(dir, files = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, files);
    else files.push(full);
  }
  return files;
}

if (!defaultScan) {
  const normalized = parseFastaToSequence(inputText);
  const result = lintSequence(normalized);
  console.log(JSON.stringify({
    ok: result.ok,
    length: normalized.length,
    issues: result.issues,
    warnings: result.warnings,
  }, null, 2));
  process.exit(result.ok ? 0 : 1);
}

// Default scan: look under protein-folding-api/sequences for .fasta/.fa/.txt
const repoRoot = path.resolve(path.join(process.cwd()));
const candidates = [];
const sequencesDir = path.join(repoRoot, "protein-folding-api", "sequences");
if (fs.existsSync(sequencesDir)) {
  for (const f of walk(sequencesDir)) {
    const ext = path.extname(f).toLowerCase();
    if ([".fasta", ".fa", ".faa", ".txt"].includes(ext)) candidates.push(f);
  }
}

if (candidates.length === 0) {
  console.log(JSON.stringify({ ok: true, scanned: [], message: "No sequence files found" }, null, 2));
  process.exit(0);
}

let ok = true;
const reports = [];
for (const file of candidates) {
  const raw = fs.readFileSync(file, "utf8");
  const normalized = parseFastaToSequence(raw);
  const result = lintSequence(normalized);
  if (!result.ok) ok = false;
  reports.push({ file, length: normalized.length, issues: result.issues, warnings: result.warnings });
}

console.log(JSON.stringify({ ok, reports }, null, 2));
process.exit(ok ? 0 : 1);
