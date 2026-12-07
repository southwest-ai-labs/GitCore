#!/usr/bin/env node
/**
 * gitcore — Unified SWAL GitCore v4.0 CLI
 *
 * Single entrypoint for protocol status, anti-leak auditing, public repo
 * hardening, lean initialization, global hook verification, and DAG tasks.
 *
 * Zero external npm dependencies; delegates leak checks to
 * scripts/swal-leak-gate.mjs and public hardening to scripts/harden-public-repo.sh.
 */

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const GITCORE_ROOT = path.resolve(__dirname, "..");
const SWAL_ROOT = process.env.SWAL_ROOT || path.resolve(GITCORE_ROOT, "..", "..");
const GATE_SCRIPT = path.join(GITCORE_ROOT, "scripts", "swal-leak-gate.mjs");
const HARDEN_SCRIPT = path.join(GITCORE_ROOT, "scripts", "harden-public-repo.sh");
const PROTOCOL_VERSION = fs.existsSync(path.join(GITCORE_ROOT, "VERSION"))
  ? fs.readFileSync(path.join(GITCORE_ROOT, "VERSION"), "utf8").trim()
  : "4.0.0";

const C = {
  red: "\x1b[31m",
  green: "\x1b[32m",
  yellow: "\x1b[33m",
  cyan: "\x1b[36m",
  dim: "\x1b[2m",
  bold: "\x1b[1m",
  reset: "\x1b[0m",
};

function run(cmd, args, cwd = process.cwd(), env = {}) {
  try {
    const stdout = execFileSync(cmd, args, {
      cwd,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
      maxBuffer: 32 * 1024 * 1024,
      env: { ...process.env, ...env },
    });
    return { code: 0, stdout: stdout.trim(), stderr: "" };
  } catch (err) {
    return {
      code: typeof err.status === "number" ? err.status : 1,
      stdout: (err.stdout || "").toString().trim(),
      stderr: (err.stderr || "").toString().trim(),
    };
  }
}

function getArg(flag, fallback = null) {
  const args = process.argv.slice(2);
  const idx = args.indexOf(flag);
  if (idx !== -1 && idx + 1 < args.length) return args[idx + 1];
  return fallback;
}

function hasFlag(flag) {
  return process.argv.slice(2).includes(flag);
}

function discoverRepos(root = SWAL_ROOT) {
  const repos = [];
  for (const group of ["apps", "cores", "periferia"]) {
    const gdir = path.join(root, group);
    if (!fs.existsSync(gdir)) continue;
    for (const name of fs.readdirSync(gdir).sort()) {
      const full = path.join(gdir, name);
      try {
        if (fs.statSync(full).isDirectory() && fs.existsSync(path.join(full, ".git"))) {
          repos.push({ group, name, rel: `${group}/${name}`, path: full });
        }
      } catch {
        // ignore unreadable entries
      }
    }
  }
  return repos;
}

function getRepoMeta(repoPath) {
  const vis = run("git", ["config", "--get", "swal.repo-visibility"], repoPath).stdout || "unset";
  const remote = run("git", ["remote", "get-url", "origin"], repoPath).stdout || "";
  const hasTokenInRemote = /https?:\/\/[^/]*:[^@]+@/.test(remote);
  const verPath = path.join(repoPath, ".git-core-protocol-version");
  const ver = fs.existsSync(verPath) ? fs.readFileSync(verPath, "utf8").trim() : "-";
  const agentsPath = path.join(repoPath, "AGENTS.md");
  const agentsLines = fs.existsSync(agentsPath)
    ? fs.readFileSync(agentsPath, "utf8").split(/\r?\n/).length
    : 0;
  const fjsonPath = path.join(repoPath, ".gitcore", "features.json");
  const fjsonKb = fs.existsSync(fjsonPath) ? Math.round(fs.statSync(fjsonPath).size / 1024) : 0;
  const hasRegistryJson = fs.existsSync(path.join(repoPath, ".gitcore", "skill-registry.json"));
  const rootEntries = fs.readdirSync(repoPath);
  const runtimeJunk = rootEntries.filter((f) =>
    /\.(db|db-shm|db-wal|sqlite|sqlite3|zip)$/.test(f) || f === "clippy_output.txt"
  );
  return {
    vis,
    remote,
    hasTokenInRemote,
    ver,
    agentsLines,
    fjsonKb,
    hasRegistryJson,
    runtimeJunk,
  };
}

function cmdStatus() {
  const onlyPublic = hasFlag("--public");
  const asJson = hasFlag("--json");
  const repos = discoverRepos();
  const rows = [];

  for (const r of repos) {
    const meta = getRepoMeta(r.path);
    if (onlyPublic && meta.vis !== "public") continue;
    rows.push({ repo: r.rel, path: r.path, ...meta });
  }

  if (asJson) {
    console.log(JSON.stringify({ protocol_version: PROTOCOL_VERSION, count: rows.length, repos: rows }, null, 2));
    return;
  }

  const hooksPath = run("git", ["config", "--global", "--get", "core.hooksPath"]).stdout || "(unset)";
  console.log(`${C.bold}GitCore v${PROTOCOL_VERSION} Status${C.reset}  ${C.dim}global core.hooksPath: ${hooksPath}${C.reset}\n`);
  for (const row of rows) {
    const flags = [];
    if (row.hasTokenInRemote) flags.push(`${C.red}TOKEN_IN_REMOTE${C.reset}`);
    if (row.agentsLines > 150) flags.push(`${C.yellow}AGENTS:${row.agentsLines}L${C.reset}`);
    if (row.fjsonKb > 100) flags.push(`${C.yellow}feat:${row.fjsonKb}KB${C.reset}`);
    if (row.hasRegistryJson) flags.push(`${C.dim}skill-reg.json${C.reset}`);
    if (row.runtimeJunk.length > 0) flags.push(`${C.yellow}junk:${row.runtimeJunk.length}${C.reset}`);
    const visColor = row.vis === "public" ? C.cyan : row.vis === "private" ? C.dim : C.yellow;
    console.log(
      `  ${row.repo.padEnd(36)} ${visColor}${row.vis.padEnd(8)}${C.reset} v:${row.ver.padEnd(6)} ${flags.join(" ")}`
    );
  }
}

function auditSingleRepo(repoPath, forceVis = null) {
  const env = forceVis ? { SWAL_REPO_VISIBILITY: forceVis } : {};
  const res = run("node", [GATE_SCRIPT, "--all", "--json"], repoPath, env);
  let gate = { visibility: forceVis || "unknown", files: 0, violations: [], warnings: [] };
  try {
    if (res.stdout) {
      gate = JSON.parse(res.stdout);
    } else {
      gate.error = res.stderr || `swal-leak-gate exited with code ${res.code} and empty stdout`;
    }
  } catch (e) {
    gate.error = `Invalid JSON from swal-leak-gate: ${e.message}`;
  }
  const meta = getRepoMeta(repoPath);
  return {
    repo: path.relative(SWAL_ROOT, repoPath) || path.basename(repoPath),
    path: repoPath,
    visibility: gate.visibility,
    files: gate.files || 0,
    violations: gate.violations || [],
    warnings: gate.warnings || [],
    error: gate.error || null,
    hasTokenInRemote: meta.hasTokenInRemote,
    runtimeJunk: meta.runtimeJunk,
    clean: !gate.error && (gate.violations || []).length === 0 && !meta.hasTokenInRemote,
  };
}

function cmdAudit() {
  const repoArg = getArg("--repo");
  const onlyPublic = hasFlag("--public");
  const scanAll = hasFlag("--all");
  const asJson = hasFlag("--json");

  let targets = [];
  if (repoArg) {
    targets = [{ path: path.resolve(repoArg), forceVis: getArg("--visibility") }];
  } else if (onlyPublic || scanAll) {
    for (const r of discoverRepos()) {
      const vis = run("git", ["config", "--get", "swal.repo-visibility"], r.path).stdout;
      if (onlyPublic && vis !== "public") continue;
      targets.push({ path: r.path, forceVis: onlyPublic ? "public" : null });
    }
  } else {
    targets = [{ path: process.cwd(), forceVis: getArg("--visibility") }];
  }

  const results = targets.map((t) => auditSingleRepo(t.path, t.forceVis));
  const totalViolations = results.reduce((acc, r) => acc + r.violations.length + (r.hasTokenInRemote ? 1 : 0), 0);

  if (asJson) {
    console.log(JSON.stringify({ total_repos: results.length, total_violations: totalViolations, results }, null, 2));
    process.exit(totalViolations > 0 ? 1 : 0);
  }

  for (const r of results) {
    const badge = r.clean ? `${C.green}PASS${C.reset}` : `${C.red}FAIL${C.reset}`;
    console.log(`${badge} ${C.bold}${r.repo}${C.reset} (${r.visibility}, ${r.files} files, ${r.violations.length} violations, ${r.warnings.length} warnings)`);
    if (r.error) {
      console.log(`  ${C.red}✖ Error: ${r.error}${C.reset}`);
    }
    if (r.hasTokenInRemote) {
      console.log(`  ${C.red}✖ Token embebido en remote origin URL${C.reset}`);
    }
    for (const v of r.violations.slice(0, 10)) {
      console.log(`  ${C.red}✖${C.reset} ${v.file}${v.line ? `:${v.line}` : ""} [${v.rule}] ${v.reason || ""}`);
    }
    if (r.violations.length > 10) {
      console.log(`  ${C.dim}... y ${r.violations.length - 10} violación(es) más${C.reset}`);
    }
    if (r.runtimeJunk.length > 0) {
      console.log(`  ${C.yellow}⚠${C.reset} Runtime/junk en raíz: ${r.runtimeJunk.join(", ")}`);
    }
  }
  process.exit(totalViolations > 0 ? 1 : 0);
}

function cmdHarden() {
  const repoPath = path.resolve(getArg("--repo", process.cwd()));
  const vis = getArg("--visibility");
  const apply = hasFlag("--apply");

  if (!fs.existsSync(path.join(repoPath, ".git"))) {
    console.error(`${C.red}Not a git repository: ${repoPath}${C.reset}`);
    process.exit(2);
  }

  if (vis === "public" || vis === "private") {
    run("git", ["config", "swal.repo-visibility", vis], repoPath);
    console.log(`${C.green}✔${C.reset} Set swal.repo-visibility=${vis} in ${repoPath}`);
  }

  const effectiveVis = run("git", ["config", "--get", "swal.repo-visibility"], repoPath).stdout;
  if (effectiveVis === "public") {
    const args = ["--repo", repoPath, apply ? "--apply" : "--check"];
    const res = run("bash", [HARDEN_SCRIPT, ...args], repoPath);
    if (res.stdout) console.log(res.stdout);
    if (res.stderr) console.error(res.stderr);
    process.exit(res.code);
  } else {
    console.log(`${C.dim}Repo visibility is '${effectiveVis || "unset"}'; skipping public harden.${C.reset}`);
  }
}

function cmdInit() {
  const repoPath = path.resolve(getArg("--repo", process.cwd()));
  const vis = getArg("--visibility");
  if (!fs.existsSync(path.join(repoPath, ".git"))) {
    console.error(`${C.red}Not a git repository: ${repoPath}${C.reset}`);
    process.exit(2);
  }

  if (vis === "public" || vis === "private") {
    run("git", ["config", "swal.repo-visibility", vis], repoPath);
  }

  fs.writeFileSync(path.join(repoPath, ".git-core-protocol-version"), `${PROTOCOL_VERSION}\n`, "utf8");
  fs.mkdirSync(path.join(repoPath, ".gitcore", "features"), { recursive: true });
  const tasksFile = path.join(repoPath, ".gitcore", "tasks.jsonl");
  if (!fs.existsSync(tasksFile)) fs.writeFileSync(tasksFile, "", "utf8");

  const agentsFile = path.join(repoPath, "AGENTS.md");
  if (!fs.existsSync(agentsFile)) {
    const name = path.basename(repoPath);
    fs.writeFileSync(
      agentsFile,
      `# AGENTS.md — ${name}\n\n> GitCore v${PROTOCOL_VERSION} Lean Contract\n\n## Commands\n- Test: \`<add test command>\`\n- Lint/Build: \`<add build command>\`\n\n## Memory & Tasks\n- Memory: Xavier MCP / \`xavier search "${name}"\`\n- Wave tasks: \`gitcore tasks ready\`\n`,
      "utf8"
    );
  }
  console.log(`${C.green}✔${C.reset} Initialized GitCore v${PROTOCOL_VERSION} Lean in ${repoPath}`);
}

function readTasks(tasksFile) {
  if (!fs.existsSync(tasksFile)) return [];
  return fs
    .readFileSync(tasksFile, "utf8")
    .split(/\r?\n/)
    .filter((l) => l.trim().length > 0)
    .map((l) => JSON.parse(l));
}

function writeTasks(tasksFile, tasks) {
  fs.mkdirSync(path.dirname(tasksFile), { recursive: true });
  const body = tasks.map((t) => JSON.stringify(t)).join("\n") + (tasks.length ? "\n" : "");
  fs.writeFileSync(tasksFile, body, "utf8");
}

function cmdTasks() {
  const sub = process.argv[3] || "ready";
  const repoPath = path.resolve(getArg("--repo", process.cwd()));
  const tasksFile = path.join(repoPath, ".gitcore", "tasks.jsonl");
  const tasks = readTasks(tasksFile);
  const doneIds = new Set(tasks.filter((t) => t.status === "done" || t.status === "closed").map((t) => t.id));

  if (sub === "list" || sub === "ready") {
    const list =
      sub === "ready"
        ? tasks.filter((t) => t.status === "open" && (t.depends_on || []).every((d) => doneIds.has(d)))
        : tasks;
    if (hasFlag("--json")) {
      console.log(JSON.stringify(list, null, 2));
      return;
    }
    if (list.length === 0) {
      console.log(`${C.dim}No ${sub === "ready" ? "ready " : ""}tasks in ${tasksFile}${C.reset}`);
      return;
    }
    for (const t of list) {
      const deps = (t.depends_on || []).length ? ` deps:[${t.depends_on.join(",")}]` : "";
      const isl = (t.file_island || []).length ? ` island:[${t.file_island.join(",")}]` : "";
      console.log(`  [${t.status}] ${C.bold}${t.id}${C.reset} (P${t.priority ?? 2}): ${t.title}${C.dim}${deps}${isl}${C.reset}`);
    }
    return;
  }

  if (sub === "add") {
    const title = process.argv[4];
    if (!title || title.startsWith("--")) {
      console.error("Usage: gitcore tasks add \"<title>\" [--id T-1] [--depends T-0] [--island a,b] [--priority 1]");
      process.exit(2);
    }
    const id = getArg("--id", `T-${String(tasks.length + 1).padStart(3, "0")}`);
    const depends_on = (getArg("--depends", "") || "").split(",").map((s) => s.trim()).filter(Boolean);
    const file_island = (getArg("--island", "") || "").split(",").map((s) => s.trim()).filter(Boolean);
    const priority = Number(getArg("--priority", "2"));
    const task = { id, title, status: "open", priority, depends_on, file_island, created_at: new Date().toISOString() };
    tasks.push(task);
    writeTasks(tasksFile, tasks);
    console.log(`${C.green}✔${C.reset} Added ${id}: ${title}`);
    return;
  }

  if (sub === "close") {
    const id = process.argv[4];
    const target = tasks.find((t) => t.id === id);
    if (!target) {
      console.error(`${C.red}Task not found: ${id}${C.reset}`);
      process.exit(1);
    }
    target.status = "closed";
    target.closed_at = new Date().toISOString();
    const reason = getArg("--reason");
    if (reason) target.close_reason = reason;
    writeTasks(tasksFile, tasks);
    console.log(`${C.green}✔${C.reset} Closed ${id}`);
    return;
  }

  console.error(`Unknown tasks subcommand: ${sub}`);
  process.exit(2);
}

function cmdSyncHooks() {
  const hooksDir = path.join(process.env.HOME || "", ".git-hooks");
  if (!fs.existsSync(hooksDir)) {
    console.error(`${C.red}Missing ${hooksDir}${C.reset}`);
    process.exit(2);
  }
  run("git", ["config", "--global", "core.hooksPath", hooksDir]);
  console.log(`${C.green}✔${C.reset} Set global core.hooksPath=${hooksDir}`);
}

function showHelp() {
  console.log(`${C.bold}gitcore${C.reset} v${PROTOCOL_VERSION} — Unified SWAL GitCore CLI

Usage:
  gitcore status [--public | --json]
  gitcore audit [--repo <dir> | --public | --all] [--json]
  gitcore harden [--repo <dir>] [--visibility public|private] [--apply]
  gitcore init [--repo <dir>] [--visibility public|private]
  gitcore tasks <ready|list|add|close> [--repo <dir>]
  gitcore sync-hooks
`);
}

const cmd = process.argv[2];
switch (cmd) {
  case "status":
    cmdStatus();
    break;
  case "audit":
    cmdAudit();
    break;
  case "harden":
    cmdHarden();
    break;
  case "init":
    cmdInit();
    break;
  case "tasks":
    cmdTasks();
    break;
  case "sync-hooks":
    cmdSyncHooks();
    break;
  case "-h":
  case "--help":
  case undefined:
    showHelp();
    break;
  default:
    console.error(`Unknown command: ${cmd}`);
    showHelp();
    process.exit(2);
}
