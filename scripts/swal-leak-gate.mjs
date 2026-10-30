#!/usr/bin/env node
/**
 * SWAL Leak Gate — Canonical, visibility-aware anti-leak guard
 * =============================================================
 * GitCore protocol component. This is the SINGLE source of truth for stopping
 * internal laboratory material and secrets from reaching a public surface.
 *
 * Supersedes the two overlapping ad-hoc gates:
 *   - scripts/swal-husky-guard.mjs (secrets + SaaS plane, no planning cover)
 *   - apps/xavier/scripts/check-strategy-leak.sh (strategy/econ/PII, xavier only)
 *
 * Modes:
 *   --staged   Files entering the commit (pre-commit hook)      [default]
 *   --push     Commits about to be pushed (pre-push hook)
 *   --all      Every tracked + untracked-not-ignored file (audit)
 *
 * Content scope (staged/push): public content rules (strategy, economics,
 * private names) only inspect lines ADDED by the change, so text that already
 * exists upstream in a touched file does not block it. Secret rules still scan
 * the whole file and always fail hard. Path rules are unchanged. --all scans
 * every line.
 *   --json     Machine-readable output
 *
 * Exit codes: 0 = clean, 1 = violations, 2 = gate misconfigured (fail-closed).
 *
 * Bypass: git commit --no-verify   (document the reason; never silent)
 *
 * Policy override (optional, per repo): .gitcore/leak-policy.json
 *   {
 *     "visibility": "public" | "private",
 *     "block": ["glob/**"],          extra hard-blocked paths
 *     "allow": ["exact/path"],       documented exceptions (path or path:line)
 *     "warn_only": ["glob/**"],      downgrade block -> warning
 *     "content_rules": true          set false only for a private mirror
 *   }
 */

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const argv = process.argv.slice(2);
const isPush = argv.includes("--push");
const isAll = argv.includes("--all");
const asJson = argv.includes("--json");
const root = process.cwd();

const C = {
  red: "\x1b[31m", green: "\x1b[32m", yellow: "\x1b[33m",
  cyan: "\x1b[36m", bold: "\x1b[1m", reset: "\x1b[0m",
};

function git(args) {
  try {
    return execFileSync("git", args, { cwd: root, encoding: "utf8", stdio: "pipe" }).trim();
  } catch {
    return "";
  }
}

function gitRaw(args) {
  try {
    return execFileSync("git", args, { cwd: root, encoding: "utf8", stdio: "pipe", maxBuffer: 64 * 1024 * 1024 });
  } catch {
    return null;
  }
}

function readPolicy() {
  const p = path.join(root, ".gitcore", "leak-policy.json");
  if (!fs.existsSync(p)) return {};
  try {
    return JSON.parse(fs.readFileSync(p, "utf8"));
  } catch {
    console.error(`${C.red}leak-gate: .gitcore/leak-policy.json is not valid JSON${C.reset}`);
    process.exit(2);
  }
}

const policy = readPolicy();

// ---------------------------------------------------------------------------
// Visibility. Fail-closed: unknown => public => strict rules apply.
// ---------------------------------------------------------------------------
function resolveVisibility() {
  if (policy.visibility === "public" || policy.visibility === "private") return policy.visibility;

  const env = process.env.SWAL_REPO_VISIBILITY;
  if (env === "public" || env === "private") return env;

  const configured = git(["config", "swal.repo-visibility"]);
  if (configured === "public" || configured === "private") return configured;

  const remote = git(["remote", "get-url", "origin"]);
  if (!remote) return "private"; // No remote: local-only working copy, nothing can leak yet.

  try {
    const out = execFileSync("gh", ["repo", "view", "--json", "isPrivate", "-q", ".isPrivate"], {
      cwd: root, encoding: "utf8", stdio: "pipe",
    }).trim();
    if (out === "true") return "private";
    if (out === "false") return "public";
  } catch {
    /* gh unavailable or unauthenticated */
  }

  // GitHub remote with no answer: assume the worst.
  return "public";
}

// ---------------------------------------------------------------------------
// Rule sets
// ---------------------------------------------------------------------------

// ALWAYS blocked, in any repo. Path globs.
const HARD_BLOCKED_PATHS = [
  { glob: "**/.env", ignore: "**/.env*.example", reason: "Environment secrets file" },
  { glob: "**/.env.*", ignore: "**/.env*.example", reason: "Environment secrets file" },
  { glob: "**/.dev.vars", ignore: "**/.dev.vars.example", reason: "Cloudflare local secrets" },
  { glob: "**/*.pem", reason: "Private key or certificate" },
  { glob: "**/*.key", reason: "Private key" },
  { glob: "**/*.pfx", reason: "Private key bundle" },
  { glob: "**/*.p12", reason: "Private key bundle" },
  { glob: "**/id_rsa", reason: "SSH private key" },
  { glob: "**/id_ed25519", reason: "SSH private key" },
  { glob: "**/*.db-wal", reason: "SQLite runtime journal" },
  { glob: "**/*.db-shm", reason: "SQLite runtime journal" },
  { glob: "**/*.sqlite-wal", reason: "SQLite runtime journal" },
  { glob: "**/*.sqlite-shm", reason: "SQLite runtime journal" },
  { glob: "**/*.profraw", reason: "LLVM profiling artifact" },
];

// Blocked ONLY when the repo is public. These are internal-lab artifacts:
// protocol mandates them in every repo, but they are session/business state.
const PUBLIC_BLOCKED_PATHS = [
  { glob: ".gitcore/planning/**", reason: "Internal planning (PLANNING.md, TASK.md, tasks.json) must not be published" },
  { glob: ".gitcore/chronicles/**", reason: "Session handoff chronicles are internal lab state" },
  { glob: ".gitcore/waves/**", reason: "Internal multi-agent wave definitions" },
  { glob: ".gitcore/releases/**", reason: "Release logs contain local paths and internal scoring" },
  { glob: ".gitcore/sdd/**", reason: "Ephemeral SDD specs are internal working state" },
  { glob: ".gitcore/CONTEXT_LOG.md", reason: "Internal context log" },
  { glob: ".gitcore/STATE.md", reason: "Internal session state" },
  { glob: ".gitcore/TODO.md", reason: "Internal task list" },
  { glob: ".gitcore/features-status.md", reason: "Internal feature status digest" },
  { glob: ".gitcore/implementation-score.json", reason: "Internal maturity scoring" },
  { glob: ".gitcore/_tmp_*", reason: "Temporary scratch files" },
  { glob: ".gitcore/_*.txt", reason: "Temporary scratch files" },
  { glob: ".gitcore/issues/**", reason: "Internal wave issue bodies" },
  { glob: ".gitcore/AGENT_INDEX.md", reason: "Internal agent routing map" },
  { glob: ".gitcore/ARCHITECTURE.md", reason: "Non-public architecture decisions" },
  { glob: ".gitcore/SRC.md", reason: "Internal source reference" },
  { glob: ".gitcore/CONTEXT_*.md", reason: "Internal context file" },
  { glob: "docs/plans/**", reason: "Internal execution plans" },
  { glob: "**/SESSION_HANDOFF*.md", reason: "Session handoff note is internal lab state" },
  { glob: "HANDOFF*.md", reason: "Session handoff note is internal lab state" },
  { glob: "**/HANDOFF*.md", reason: "Session handoff note is internal lab state" },
  { glob: "**/*HANDOFF_PROMPT*.md", reason: "Internal agent handoff prompt" },
  { glob: ".gitcore/skill-registry.json", reason: "Runtime cache with absolute local paths" },
  { glob: ".gitcore/.skill-registry.cache.json", reason: "Runtime cache with absolute local paths" },
  { glob: ".gitcore/features.details/**", reason: "Internal feature detail ledger" },
  { glob: ".skill-registry.cache.json", reason: "Runtime cache with absolute local paths" },
  { glob: ".mcp.json", reason: "Local MCP config with absolute paths" },
  { glob: ".xavier/**", ignore: "**/.xavier/maturity-anchors.json", reason: "Xavier runtime cache (may hold agent memory)" },
  { glob: "**/.xavier/**", ignore: "**/.xavier/maturity-anchors.json", reason: "Xavier runtime cache (may hold agent memory)" },
  { glob: "**/*.db", reason: "Runtime database" },
  { glob: "**/*.sqlite", reason: "Runtime database" },
  { glob: "**/*.sqlite3", reason: "Runtime database" },
  { glob: "**/*.db-shm", reason: "SQLite runtime journal" },
  { glob: "**/*.db-wal", reason: "SQLite runtime journal" },
  { glob: "**/.hermes/**", reason: "Internal Hermes harness state" },
  { glob: "**/.atl/**", reason: "Internal agent ledger cache" },
  { glob: "**/.gestalt/**", reason: "Internal Gestalt daemon logs" },
  { glob: ".xavier-backups/**", reason: "Internal Xavier database backups" },
  { glob: "**/.jules/**", reason: "Internal Jules agent memory" },
  { glob: "**/body-*.md", reason: "Internal multi-agent wave body" },
  { glob: "**/*WAVE*BODY*.md", reason: "Internal multi-agent wave body" },
];

// Explicitly safe in public repos. Documented so agents stop guessing.
export const PUBLIC_ALLOWED_PATHS = [
  ".gitcore/features.json",
  ".gitcore/features-detailed.json",
  ".gitcore/MANIFEST.json",
  ".gitcore/docs/**",
  ".gitcore/scripts/**",
  ".gitcore/PROJECT_README.md",
  "docs/SRS/**",
  "docs/adr/**",
  ".github/ISSUE_TEMPLATE/**",
  "**/ISSUE_TEMPLATE/**",
];

// Content rules: ALWAYS on.
const SECRET_RULES = [
  { re: /sk-ant-[A-Za-z0-9_\-]{20,}/, reason: "Anthropic API key" },
  { re: /sk-proj-[A-Za-z0-9_\-]{20,}/, reason: "OpenAI project key" },
  { re: /ghp_[A-Za-z0-9]{36}/, reason: "GitHub personal access token" },
  { re: /github_pat_[A-Za-z0-9_]{50,}/, reason: "GitHub fine-grained token" },
  { re: /gho_[A-Za-z0-9]{36}/, reason: "GitHub OAuth token" },
  { re: /sk_live_[A-Za-z0-9]{24,}/, reason: "Stripe live secret key" },
  { re: /whsec_[A-Za-z0-9]{24,}/, reason: "Stripe webhook secret" },
  { re: /xox[baprs]-[A-Za-z0-9\-]{10,}/, reason: "Slack token" },
  { re: /sbp_[A-Za-z0-9]{16,}/, reason: "Supabase token" },
  { re: /-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----/, reason: "Unencrypted private key" },
];

// Content rules that BLOCK, applying ONLY to public repos.
// Calibrated for precision: these are unambiguous internal signals.
const PUBLIC_BLOCK_RULES = [
  // --- Token / economics: the exact leak found in audit 2026-09-16 ---
  { re: /\b100[,.]?000[,.]?000[,.]?000\b/, reason: "100B genesis supply figure" },
  { re: /\b40[,.]?000[,.]?000[,.]?000\b/, reason: "40B burn figure" },
  { re: /\b60[,.]?000[,.]?000[,.]?000\b/, reason: "60B post-burn supply figure" },
  { re: /\b(\d+)\s*B\s+(burned|quemados|post-?burn)\b/i, reason: "Supply burn figure" },
  { re: /\bexecuteTGEBurn\b|\bburnTGE\b/, reason: "Internal TGE burn mechanism name" },
  { re: /\b(EmissionController|TierLockEscrow|SWALWrapped|GenesisAllocationVault|DepartmentVault)\b/, reason: "Internal contract name" },
  { re: /\bInvestmentTier\b/, reason: "Internal investment tier model" },
  // "12% APY" (digit before) and "APY 12%" (digit after) are both yield promises.
  { re: /[0-9][0-9.,]*\s*%?\s*\bAPY\b|\bAPY\b[^.\n]{0,20}?[0-9]/, reason: "Yield figure (regulatory red flag: implies passive return)" },
  { re: /\bapy\s*[:=]|\bapy\(\)/, reason: "Yield implementation" },
  { re: /\b(bonding[ _]curve|burn[ _]rate|revenue[ _]share)\b/i, reason: "Internal economic model term" },
  // "token sale/presale" is specific enough to block on its own. Generic
  // "distribution"/"allocation" also appears in legitimate product code
  // (e.g. a reward stub), so require an accompanying figure there.
  { re: /\btoken[ _](sale|presale)\b/i, reason: "Internal token sale reference" },
  { re: /\btoken[ _](allocation|distribution)\b[^.\n]{0,30}[0-9]/, reason: "Token allocation figure" },
  { re: /\bsuministro\b[^.\n]{0,20}[0-9][0-9,.]*[ ]*[BM]\b/, reason: "Supply figure" },
  { re: /\b(pre-?sale|preventa)\b/i, reason: "Presale reference on a public surface" },
  { re: /\bTGE\b/, reason: "Token Generation Event reference" },
  { re: /\btier[ _]pricing\b|\bpriceUsd\b/i, reason: "Internal pricing model" },
  { re: /\bsuministr\w*\s+(g[eé]nesis|total|circulante)\b/i, reason: "Supply allocation figure" },
  { re: /\bprivate\s+saas\s+plane\b/i, reason: "Exposes private SaaS plane" },

  // --- Confidential business / fundraising ---
  { re: /\b(ficha privada piloto|disposicion pago|margen unico de cobro)\b/i, reason: "Confidential business decision" },
  { re: /\bpaquete de ronda con evidencia\b/i, reason: "Confidential fundraising planning" },
  { re: /\[H[0-9]+\.Batch-[0-9]+\]/, reason: "Internal wave batch marker" },

  // --- Personal data ---
  { re: /\/home\/belal\b/, reason: "Personal filesystem path" },
  { re: /[A-Z]:\\+Users\\+belal\b/i, reason: "Personal filesystem path (Windows)" },
  { re: /\/mnt\/ssd-2tb\b/, reason: "Personal filesystem path" },
  { re: /\bberi22@gmail\.com\b/i, reason: "Personal email" },
  { re: /\bbelal@swal\.dev\b/i, reason: "Personal email" },
];

// Content rules that WARN only. Ambiguous: legitimate in product copy and
// integration code, suspicious in a strategy document. Never block on these.
const PUBLIC_WARN_RULES = [
  { re: /\b(whitepaper|tokenomics|tokenomic)\b/i, reason: "Economic documentation term (verify the context)" },
  { re: /\bAPY\b/i, reason: "Yield reference (check it is not a return promise)" },
  { re: /\b(ROADMAP|PLANNING|FUNDRAISING|INVESTOR|BACKLOG)\b/i, reason: "Planning/strategy term (verify the context)" },
  { re: /\b(BIZ-01|FUND-01|TOK-01|P0-0[0-9]|ND-[0-9])\b/, reason: "Internal task id (verify the context)" },
  { re: /\b(atlas-saas|swal-saas|hosteler-saas|swal-billing)\b/i, reason: "Names a private companion service" },
  { re: /\b(manteniapp|tripro)\b/i, reason: "Names a client project" },
];

// Filenames blocked in public repos. Restricted to UNAMBIGUOUS business docs:
// a public product ROADMAP is legitimate, a PRICING or FUNDRAISING doc is not.
const PUBLIC_BLOCKED_STRATEGY_FILES = [
  /(^|\/)(PRICING|WHITEPAPER|TOKENOMIC[S]?|FUNDRAISING|INVESTOR[^/]*|BUSINESS_PLAN|COMMERCIAL_STRATEGY|COMPETITIVE_ANALYSIS|DATA-MARKETPLACE|PLAN_UNIFICACION[^/]*)([-_.][^/]*)?\.(md|json|ya?ml)$/i,
  /(^|\/)tasks\.json$/i,
];

// Files whose content is never scanned (they legitimately contain rule text,
// fixtures or generated data). Paths are repo-relative globs.
const CONTENT_SCAN_SKIP = [
  "**/leak-gate.mjs",
  "**/swal-husky-guard.mjs",
  "**/check-strategy-leak.sh",
  "**/.gitcore/leak-policy.json",
  "**/tasks.schema.json",
  "**/package-lock.json",
  "**/pnpm-lock.yaml",
  "**/Cargo.lock",
  "**/*.min.js",
  "**/*.map",
  "**/dist/**",
  "**/node_modules/**",
];

const BINARY_RE = /\.(png|jpe?g|gif|webp|ico|svg|woff2?|ttf|eot|pdf|zip|gz|tar|wasm|so|dylib|dll|exe|bin|mp[34]|mov|avi|lock)$/i;

// Paths where secret-SHAPED strings are legitimate fixtures, not leaks:
// secret scanners, anonymizers and their tests necessarily contain fake tokens.
// Findings there are downgraded to warnings (never silently ignored: a real key
// pasted into a test would still surface in the report).
const SECRET_FIXTURE_PATHS = [
  "**/tests/**", "**/test/**", "**/__tests__/**", "**/fixtures/**",
  "**/*_test.rs", "**/*_test.go", "**/*.test.ts", "**/*.test.tsx",
  "**/*.test.js", "**/*.test.jsx", "**/*.spec.ts", "**/*.spec.js",
  "**/scanner/**", "**/entropy/**", "**/anonymi*/**", "**/redact/**",
  "**/clavis/**", "**/security/**", "**/*scanner*", "**/*anonymi*",
];

// A real credential is random. Sequential or dictionary filler is a fixture.
// This is the general solution for fake keys pasted outside test directories.
const FILLER_RE = /(0123456789|1234567890|abcdef|fedcba|xxxxxx|aaaaaa|deadbeef|example|placeholder|dummy|fake|sample|changeme|your[_-]?(key|token|secret))/i;

function isFixturePath(file) {
  for (const g of SECRET_FIXTURE_PATHS) if (globToRe(g).test(file)) return true;
  return false;
}

function globToRe(glob) {
  const escaped = glob
    .replace(/[.+^${}()|[\]\\]/g, "\\$&")
    .replace(/\*\*\//g, "\u0000")
    .replace(/\*\*/g, "\u0001")
    .replace(/\*/g, "[^/]*")
    .replace(/\u0000/g, "(?:.*/)?")
    .replace(/\u0001/g, ".*");
  return new RegExp(`^${escaped}$`);
}

function matchesAny(file, entries) {
  for (const e of entries) {
    const glob = typeof e === "string" ? e : e.glob;
    const ignore = typeof e === "string" ? null : e.ignore;
    if (globToRe(glob).test(file)) {
      if (ignore && globToRe(ignore).test(file)) continue;
      return e;
    }
  }
  return null;
}

function isAllowed(file) {
  for (const a of policy.allow || []) {
    const target = String(a).split(":")[0];
    if (target === file || globToRe(target).test(file)) return true;
  }
  return false;
}

// Files the protocol declares safe to publish. They skip PATH blocks, and their
// content findings are downgraded to warnings (an intentional public ledger may
// legitimately name internal concepts).
function isPublicAllowed(file) {
  for (const g of PUBLIC_ALLOWED_PATHS) {
    const target = String(g).split(":")[0];
    if (target === file || globToRe(target).test(file)) return true;
  }
  return false;
}

function isWarnOnly(file) {
  const list = policy.warn_only || [];
  for (const g of list) if (globToRe(g).test(file)) return true;
  return false;
}

function isScanSkipped(file) {
  for (const g of CONTENT_SCAN_SKIP) if (globToRe(g).test(file)) return true;
  return false;
}

// ---------------------------------------------------------------------------
// File collection
// ---------------------------------------------------------------------------
function collectFiles() {
  if (isAll) {
    const tracked = git(["ls-files"]);
    const untracked = git(["ls-files", "--others", "--exclude-standard"]);
    return [...new Set([...tracked.split("\n"), ...untracked.split("\n")])].filter(Boolean);
  }

  if (isPush) {
    const out = git(["diff", "--name-only", "--diff-filter=ACMR", pushRange()]);
    return out.split("\n").filter(Boolean);
  }

  return git(["diff", "--cached", "--name-only", "--diff-filter=ACMR"]).split("\n").filter(Boolean);
}

let cachedPushRange = null;
function pushRange() {
  if (cachedPushRange) return cachedPushRange;
  const upstream = git(["rev-parse", "--abbrev-ref", "@{u}"]);
  const base = upstream || "origin/HEAD";
  const out = git(["diff", "--name-only", "--diff-filter=ACMR", `${base}...HEAD`]);
  cachedPushRange = out ? `${base}...HEAD` : "HEAD~1...HEAD";
  return cachedPushRange;
}

// Line numbers (1-based, new side) added by this change, or null = scan every
// line (audit mode, or the diff could not be computed: fail safe).
// One diff for the whole change, with rename detection, so a moved file only
// counts the lines it actually adds. Only real "+" lines are taken (never
// context), whatever diff.* settings the user has.
let addedMap;
function buildAddedMap() {
  const args = ["-c", "core.quotePath=false", "-c", "diff.interHunkContext=0",
    "diff", "-U0", "-M", "--no-color", "--no-ext-diff", "--no-textconv",
    "--src-prefix=a/", "--dst-prefix=b/"];
  if (isPush) args.push(pushRange());
  else args.push("--cached");
  const diff = gitRaw(args);
  if (diff === null) return null;
  const map = new Map();
  let file = null;     // current destination path
  let lines = null;    // Set for current file (null until a hunk)
  let binary = false;  // content changed but not shown as text hunks
  let next = 0;
  let inHunk = false;
  // Git appends a tab to header paths that contain spaces.
  const clean = (p) => p.replace(/\t$/, "");
  const flush = () => {
    if (file === null) return;
    // Hunks -> exactly those "+" lines. No hunks and not binary (exact
    // rename, mode-only, empty file) -> nothing added. Binary / -diff content
    // change stays out of the map -> whole-file scan.
    if (lines) map.set(file, lines);
    else if (!binary) map.set(file, new Set());
  };
  for (const line of diff.split("\n")) {
    if (line.startsWith("diff --git ")) {
      flush();
      lines = null; binary = false; inHunk = false;
      // Same-path header "a/P b/P" (mode-only or content change).
      const rest = line.slice(11);
      const n = (rest.length - 5) / 2;
      const p = Number.isInteger(n) && n > 0 ? rest.slice(2, 2 + n) : null;
      file = p !== null && rest === `a/${p} b/${p}` ? p : null;
      continue;
    }
    if (!inHunk) {
      if (line.startsWith("rename to ")) { file = clean(line.slice(10)); continue; }
      if (line.startsWith("Binary files ") || line === "GIT binary patch") { binary = true; continue; }
      if (line.startsWith("+++ ")) {
        file = line === "+++ /dev/null" ? null : clean(line.slice(4)).replace(/^b\//, "");
        continue;
      }
    }
    const m = line.match(/^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@/);
    if (m) {
      inHunk = true;
      next = Number(m[1]);
      if (!lines) lines = new Set();
      continue;
    }
    if (!inHunk) continue;
    if (line.startsWith("+")) lines.add(next++);
    else if (line.startsWith(" ")) next++;
    // "-" lines and "\\ No newline" do not advance the new side
  }
  flush();
  return map;
}

function addedLines(file) {
  if (isAll) return null;
  if (addedMap === undefined) addedMap = buildAddedMap();
  if (!addedMap) return null;
  // Not in the diff with hunks (mode-only, binary, odd path): scan everything.
  return addedMap.has(file) ? addedMap.get(file) : null;
}

function fileContent(file) {
  if (isAll) {
    try {
      const abs = path.resolve(root, file);
      if (!fs.existsSync(abs)) return "";
      const buf = fs.readFileSync(abs);
      return buf.includes(0) ? "" : buf.toString("utf8");
    } catch {
      return "";
    }
  }
  // Untrimmed so line numbers match the diff. Push mode reads the pushed
  // commit, not the index.
  return gitRaw(["show", isPush ? `HEAD:${file}` : `:${file}`]) || "";
}

// ---------------------------------------------------------------------------
// Checks
// ---------------------------------------------------------------------------
function run() {
  const visibility = resolveVisibility();
  const isPublic = visibility === "public";
  const files = collectFiles();
  const violations = [];
  const warnings = [];

  const push = (list, file, line, reason, severity, snippet) =>
    list.push({ file, line, reason, severity, snippet: (snippet || file).slice(0, 120) });

  for (const file of files) {
    if (isAllowed(file)) continue;

    const hard = matchesAny(file, HARD_BLOCKED_PATHS);
    if (hard) {
      push(violations, file, 0, hard.reason, "CRITICAL");
      continue;
    }

    if (isPublic) {
      const pub = matchesAny(file, PUBLIC_BLOCKED_PATHS);
      if (pub && !isPublicAllowed(file)) {
        if (isWarnOnly(file)) push(warnings, file, 0, pub.reason, "WARN");
        else { push(violations, file, 0, pub.reason, "PUBLIC_LEAK"); continue; }
      }

      const isStrategyDoc = PUBLIC_BLOCKED_STRATEGY_FILES.some((re) => re.test(file));
      if (isStrategyDoc && !isPublicAllowed(file)) {
        push(violations, file, 0, "Strategy/economics document must not be published", "PUBLIC_LEAK");
        continue;
      }
    }

    const extra = matchesAny(file, policy.block || []);
    if (extra) { push(violations, file, 0, extra.reason || "Blocked by repo policy", "POLICY"); continue; }

    if (!isPublic && policy.content_rules === false) continue;
    if (BINARY_RE.test(file) || isScanSkipped(file)) continue;

    const content = fileContent(file);
    if (!content) continue;
    const lines = content.split(/\r?\n/);
    const added = addedLines(file);

    for (let i = 0; i < lines.length; i++) {
      const text = lines[i];
      const isAdded = added === null || added.has(i + 1);

      for (const rule of SECRET_RULES) {
        const m = text.match(rule.re);
        if (m) {
          const looksFake = FILLER_RE.test(m[0]);
          if (isFixturePath(file) || looksFake) {
            warnings.push({
              file, line: i + 1,
              reason: `${rule.reason} (${looksFake ? "looks like filler" : "fixture path"} — verify it is not real)`,
              severity: "WARN", snippet: text.trim().slice(0, 120),
            });
          } else {
            push(violations, file, i + 1, rule.reason, "CRITICAL", text.trim());
          }
        }
      }

      // Secrets above always scan the whole file; public content rules only
      // judge lines this change adds (pre-existing upstream text is not new).
      if (!isPublic || !isAdded) continue;

      // Intentional public ledgers: downgrade content findings to warnings.
      const contentDowngraded = isPublicAllowed(file) || isWarnOnly(file);

      for (const rule of PUBLIC_BLOCK_RULES) {
        if (rule.re.test(text)) {
          const entry = `${file}:${i + 1}`;
          if (isAllowed(entry) || contentDowngraded) {
            warnings.push({ file, line: i + 1, reason: rule.reason, severity: "WARN", snippet: text.trim().slice(0, 120) });
          } else {
            push(violations, file, i + 1, rule.reason, "STRICT_PUBLIC", text.trim());
          }
        }
      }

      for (const rule of PUBLIC_WARN_RULES) {
        if (rule.re.test(text)) {
          warnings.push({ file, line: i + 1, reason: rule.reason, severity: "WARN", snippet: text.trim().slice(0, 120) });
        }
      }
    }
  }

  return { visibility, files: files.length, violations, warnings };
}

// ---------------------------------------------------------------------------
// Report
// ---------------------------------------------------------------------------
const result = run();

if (asJson) {
  console.log(JSON.stringify({ ...result, gate: "swal-leak-gate", mode: isAll ? "all" : isPush ? "push" : "staged" }, null, 2));
  process.exit(result.violations.length ? 1 : 0);
}

if (!result.files) {
  if (!isAll) console.log(`${C.green}✔ leak-gate: nothing to check${C.reset}`);
  process.exit(0);
}

console.log(`${C.cyan}${C.bold}[SWAL LEAK GATE]${C.reset} ${result.files} file(s) · ${C.bold}${result.visibility.toUpperCase()}${C.reset} repo`);

for (const w of result.warnings) {
  console.log(`${C.yellow}⚠ ${w.reason}${C.reset} → ${w.file}${w.line ? ":" + w.line : ""}`);
}

if (!result.violations.length) {
  console.log(`${C.green}✔ Zero leaks. Safe to proceed.${C.reset}`);
  process.exit(0);
}

console.error(`\n${C.red}${C.bold}🚨 BLOCKED BY SWAL LEAK GATE — ${result.violations.length} violation(s)${C.reset}\n`);
for (const v of result.violations) {
  console.error(`  ${C.red}✖ [${v.severity}]${C.reset} ${v.reason}`);
  console.error(`    ${C.bold}${v.file}${v.line ? ":" + v.line : ""}${C.reset}`);
  if (v.line) console.error(`    ${v.snippet}`);
  console.error();
}
console.error(`${C.bold}How to fix:${C.reset}`);
console.error(`  1. Internal planning/state (.gitcore/planning, chronicles, waves) belongs in a PRIVATE repo.`);
console.error(`     Public repos must gitignore it:  .gitcore/planning/  .gitcore/chronicles/  .gitcore/waves/`);
console.error(`  2. Move strategy/economics docs out of the public tree, or redact the figure.`);
console.error(`  3. Documented exception? Add the exact path to "allow" in .gitcore/leak-policy.json`);
console.error(`  4. Emergency only: git commit --no-verify  (record why)`);
console.error();
process.exit(1);
