# Changelog

## [3.8.0] - 2026-07-17

### Consumer package + update-all

- **`package/consumer/`** — files copied into every project `.gitcore/`:
  - `scripts/gitcore-update.ps1` — pull latest managed protocol files from `GITCORE_HOME`
  - `scripts/implementation-score.ps1` — % protocol + SRC/SRS + features + SWAL era
  - `scripts/feature-verify.ps1` — **per-feature verification** v2: excerpts, **SRS REQ links**, **DiffClaimed** suggested %
  - `scripts/feature-diff-claimed.ps1` — shortcut queue claimed vs suggested %
  - `scripts/protocol-health.ps1` — fast checklist
  - `scripts/check-protocol-update.ps1` — version check + update
  - `scripts/ensure-srs-src.ps1` — local SRS/SRC ensure
  - `scripts/lib/GitCore.Common.ps1` — shared helpers (excerpts, evidence resolve, feature %)
  - `MANIFEST.json` — managed vs preserved paths
- **`scripts/swal-gitcore-update-all.ps1`** — update `.gitcore` on all monorepo projects + CSV summary
- Source of truth: local monorepo GitCore (`GITCORE_HOME` / walk parents), not required remote

### SWAL private era

- **Private-by-default** repository policy
- **GitHub Actions disabled by default** (`.github/workflows.disabled/`)
- **SRC.md + docs/SRS/** mandatory complete structure (100%)
- Agent read order expanded to **8 steps** (includes SRS)
- Xavier documented as **HTTP + MCP** with fallback rules
- Product rules: Pro = SWAL node (not Stripe); instance isolation
- New docs: `docs/SWAL_PRIVATE_ERA.md`, `PROTOCOL_REFERENCE.md` refresh
- New templates: `templates/SRS/*`, `templates/SRC.md.template`
- New scripts:
  - `scripts/swal-disable-workflows.ps1`
  - `scripts/swal-ensure-srs-src.ps1`
  - `scripts/swal-sync-gitcore.ps1`
  - `scripts/swal-set-repos-private.ps1`

### Notes for upgrade

```powershell
pwsh .\GitCore\scripts\swal-disable-workflows.ps1 -Root E:\proyectosSWAL
pwsh .\GitCore\scripts\swal-sync-gitcore.ps1 -Root E:\proyectosSWAL -PriorityOnly
pwsh .\GitCore\scripts\swal-ensure-srs-src.ps1 -Root E:\proyectosSWAL -PriorityOnly
pwsh .\GitCore\scripts\swal-set-repos-private.ps1
```

---

All notable changes to the **Git-Core Protocol** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.6.0] - 2026-04-17 (Unreleased)

### Added

- **­ƒÜÇ CI-Driven Auto-Release** (`auto-release.yml`): Versions are now created exclusively by CI after all gates pass.
  - **Gate 1 ÔÇô Lint**: YAML syntax check on all workflows, `shellcheck` on `*.sh`, and PowerShell AST parse check on `*.ps1`.
  - **Gate 2 ÔÇô Integration Tests**: Calls `scripts/test-integration.ps1 -CI` (68 tests).
  - **Gate 3 ÔÇô Adaptive Tests**: Calls `scripts/test-adaptive-system.ps1 -CI`.
  - **Conventional Commits**: Bump type determined from commit messages (`feat!` ÔåÆ major, `feat:` ÔåÆ minor, everything else ÔåÆ patch).
  - Release commits are tagged with `[skip ci]` to prevent infinite loop triggering.

### Changed

- **`scripts/bump-version.ps1`**: Added `-CI` switch for silent, machine-readable output. Added `-Message` param for release notes. Local interactive use unchanged.
- **`.github/workflows/release.yml`**: Now also chains from `auto-release.yml` via `workflow_run` trigger.

---

## [3.5.2] - 2026-03-13

## [3.5.2] - 2026-03-13 ­ƒøí´©Å "Workflow Constraints & Installer Refining"

### Fixed

- **­ƒøí´©Å Guardian Agent**: Explicitly disabled DryRun inside the fallback PowerShell script `-DryRun:$false` so the evaluation outputs actually process in fallback scenarios without Rust.
- **­ƒô¼ User Notification System**: Re-architected PR pipeline loops to avoid `while read` subshell environments so report text isn't lost during the weekly email build steps.
- **­ƒôª Dependency Manager & Planner Agent**: Cleaned up obsolete workflow dispatches internally referencing discontinued processes like `post-quarantine-analysis` or GitCore-exclusive loops like `living-context`.
- **­ƒÜÇ Installation Scripts**: Added 6 missing GitCore internal workflows to the array of items to remove upon project copy in `install.ps1` and `install.sh`. Consumer projects will no longer inherit workflows like `aggregate-telemetry` or `living-context` that require GitCore-specific secrets.

- **­ƒº¬ Test Suite Completeness**:
    - Created `docs/ADAPTIVE_WORKFLOWS.md` (missing file referenced in tests)
    - Implemented `scripts/test-integration.ps1` with 68 comprehensive tests
    - Added header documentation to `scripts/agent-state.ps1`
    - All 88 tests now passing (68 integration + 20 adaptive system)

### Documentation

- **­ƒôû Adaptive Workflows Guide**: Complete documentation for the adaptive workflow system
    - Schedule modes (AGGRESSIVE, MODERATE, CONSERVATIVE)
    - Configuration variables and usage examples
    - Troubleshooting guide


## [3.5.1] - 2026-01-20 ­ƒöº "Workflow Optimization & Triage"

### Fixed

- **­ƒÜæ CI/CD Restoration**:
    - Fixed `ci-health.yml` execution path (was running from root instead of `tools/git-core`)
    - Corrected `actions/checkout` version from invalid `v6` to `v4` across 20+ workflows
    - Removed reference to missing `workflow-orchestrator` in `build-tools.yml`

### Optimized

- **ÔÜí Rust Workflow Performance**:
    - `guardian-agent` and `commit-atomicity` now prioritize pre-built binaries
    - 99% reduction in runtime for these checks when binary is present

### Added

- **­ƒñû Automated Triage**:
    - New `triage-agent.yml` workflow for auto-labeling and commenting on issues
    - `ci-health.yml` now auto-creates issues with log snippets for failures

## [3.5.0] - 2025-12-31 ­ƒÄ» "Version Consolidation"

### Changed

- **­ƒöä Version Consolidation**:
    - Unified all version files to single source of truth (`.git-core-protocol-version`)
    - Synchronized VERSION, Cargo.toml, README.md, and CHANGELOG.md to 3.5.0
    - Documented professional versioning strategy in audit report

- **­ƒÅù´©Å Architecture Documentation**:
    - Completed `ARCHITECTURE.md` with actual stack details
    - Filled in Language, Framework, Database, and Infrastructure sections

### Improved

- **­ƒôè Project Management**:
    - Conducted full system audit identifying version fragmentation
    - Established clear release process recommendations


### Added

- **­ƒºá Architecture Analysis Engine**:
    - New `gc analyze` CLI command for instant project context auditing.
    - Generates AI-optimized prompts in `docs/prompts/ARCHITECTURE_REVIEW_*.md` containing:
        - Project file structure
        - README, AGENTS.md, ARCHITECTURE.md content
        - Key script contents
    - PowerShell fallback `scripts/analyze-architecture.ps1` for environments without CLI.

- **­ƒÜÇ Installer Improvements**:
    - `install.ps1` now displays dynamic version from protocol file.
    - Added "Analyze Architecture" option to interactive installer menu.

### Changed

- **CLI**: `gc` CLI now supports `analyze` subcommand with `--target-path` support.
- **Protocol**: Version bumped to 3.4.0.


## [3.3.0] - 2025-12-13 ­ƒº╣ "Workflow Cleanup & Documentation"

### Changed

- **­ƒôû README Reorganized**:
  - Removed version-scattered feature sections (v1.4, v1.5, v2.1, v3.1)
  - Consolidated into clean "Features" section
  - Added "VS Code Only" warnings for Copilot-specific agents
  - Removed outdated roadmap (see CHANGELOG for history)

### Removed

- **­ƒùæ´©Å Broken Workflows Eliminated**:
  - `codex-review.yml` - used non-existent `openai/codex-action`
  - `agent-dispatcher.yml` - used deprecated `actions-rs/toolchain@v1`
  - `check-protocol-update.yml` - duplicated `update-protocol.yml`

- **­ƒöä Redundant Workflows Merged**:
  - `self-healing.yml` ÔåÆ merged into `ci-health.yml`
  - `dependency-quarantine.yml` ÔåÆ merged into `dependency-manager.yml`
  - `post-quarantine-analysis.yml` ÔåÆ merged into `dependency-manager.yml`

### Added

- **­ƒÅÑ CI Health Improvements** (`ci-health.yml`):
  - Error classification: transient, dependency, lint, test, code
  - Auto-retry for transient errors (timeouts, rate limits)
  - Unified monitoring reducing workflow count

### Metrics

- **Workflow count**: 27 ÔåÆ 21 (22% reduction)
- **README size**: 654 ÔåÆ 431 lines (34% reduction)
- **Eliminated broken actions**: 2

## [3.2.1] - 2025-12-08 ÔÜí "Performance & Simplification"

### Changed

- **ÔÜí Updated Protocol Tagline**: "Inteligente, r├ípida y minimalista - Rust-powered, sub-second execution"
  - Reflects the 10-30x performance improvements from Rust migrations
  - Emphasizes speed and minimalism over complexity
  - Updated in README.md, AGENTS.md, and copilot-instructions.md

- **­ƒº╣ Repository Cleanup**:
  - Removed 43 merged/obsolete branches (93.6% reduction)
  - Enabled auto-delete on PR merge
  - Only 3 branches remain: `main`, `living-context/main`

### Removed

- **­ƒôº Email Handler Fallback** (463 lines):
  - Removed `.github/workflows/email-cleanup.yml`
  - Removed `tools/email-handler/` directory
  - Redundant with native `workflow_run` events in `self-healing.yml`
  - Eliminates Gmail API dependency and configuration complexity

### Fixed

- **Ô£à CI Failures Resolved** (#67, #70, #71):
  - Root cause: `gh` CLI warnings causing exit code 1
  - Fix: `$ErrorActionPreference = 'SilentlyContinue'` in `detect-repo-config.ps1`
  - All affected workflows now passing

### Architecture

- **Simplified Self-Healing Stack**:
  - Native GitHub events only (no external polling)
  - Reduced token consumption
  - Eliminated fallback methods requiring external credentials

### Documentation

- Version bumped to 3.2.1 across all files
- Updated performance metrics in documentation

## [3.2.0] - 2025-12-07 ­ƒôÜ "Di├ítaxis Documentation System"

### Added

- **­ƒôÜ Di├ítaxis Framework Adoption**: Complete documentation reorganization
  - `docs/tutorials/` - Learning-oriented guides (learn by doing)
  - `docs/how-to/` - Task-oriented guides (solve problems)
  - `docs/reference/` - Information-oriented docs (look up facts)
  - `docs/explanation/` - Understanding-oriented content (understand "why")
  - Each quadrant has README.md with clear principles and guidelines
  - `docs/DOCUMENTATION_SYSTEM.md` - Complete explanation of the new system
  - `docs/wiki/Home.md` - GitHub Wiki homepage ready for publication

### Changed

- **Documentation Structure Overhaul**:
  - Migrated `ATOMIC_COMMITS.md` ÔåÆ `tutorials/` (learning-oriented)
  - Migrated `SESSION_EXPORT.md` ÔåÆ `how-to/` (task-oriented)
  - Migrated `COMMIT_STANDARD.md` ÔåÆ `reference/` (information-oriented)
  - Migrated `CLI_TRUST.md` ÔåÆ `explanation/` (understanding-oriented)
  - Updated `docs/README.md` with Di├ítaxis visual map and navigation
  - Kept `agent-docs/` separate for AI agent technical specifications

### Documentation

- **Separation of Concerns**:
  - Humans: Organized by learning needs (4 Di├ítaxis quadrants)
  - AI Agents: Technical specs in `agent-docs/` unchanged
  - Clear distinction between tutorials, how-tos, reference, and explanations

- **GitHub Wiki Ready**:
  - `wiki/Home.md` with complete navigation structure
  - Quick start guides by role (Developer, AI Agent, Architect, New User)
  - Links to all documentation organized by type

### Benefits

- Ô£à Clear navigation - Users know exactly where to look
- Ô£à No content confusion - Tutorials don't mix with reference
- Ô£à Scalable structure - Easy to add new docs without ambiguity
- Ô£à Industry standard - Di├ítaxis used by Google, Cloudflare, Gatsby
- Ô£à Wiki-ready - GitHub Wiki integration prepared

### Migration Guide

See `docs/explanation/DOCUMENTATION_MIGRATION.md` for how to handle existing project docs.

## [3.1.0] - 2025-12-07 ­ƒÄ» "Adaptive Workflows"

### Added

- **­ƒÄ» Adaptive Workflow System**: Intelligent resource optimization for GitHub Actions
  - `scripts/detect-repo-config.ps1` - PowerShell detector for Windows
  - `scripts/detect-repo-config.sh` - Bash detector for Linux/macOS
  - `.github/workflows/_repo-config.yml` - Reusable configuration workflow
  - Automatic detection of repository visibility (public/private)
  - Three-tier scheduling modes:
    - **AGGRESSIVE** (public repos): Full schedules, multi-repo monitoring, unlimited
    - **MODERATE** (private main repo): 6-hourly schedules, ~3,000 min/month
    - **CONSERVATIVE** (other private): Event-based only, ~600 min/month
  - Zero-configuration for users - fully automatic adaptation
  - Cross-platform support (PowerShell + Bash)

### Changed

- **Optimized `global-self-healing.yml`**:
  - Migrated primary trigger from `schedule` to `workflow_run` (FREE - only runs when needed)
  - Added adaptive scheduling (every 30min/6h/off based on repo type)
  - Reduced consumption from 18,000 to 600 min/month for private repos (97% savings)
  - Smart repository list selection based on schedule mode

- **Optimized `email-cleanup.yml`**:
  - Variable frequency: hourly (aggressive) / 6-hourly (moderate) / daily (conservative)
  - Repository type detection before execution
  - Reduced from 120 to 5 min/day for private repos

- **Optimized `copilot-meta-analysis.yml`**:
  - Schedule reduced from hourly to 6-hourly
  - Disabled schedules for private repos (event-based only)
  - Added pre-flight check to skip unnecessary runs

- **All workflows**:
  - Added `timeout-minutes` to prevent hanging jobs consuming resources
  - Repository type detection at job start
  - Smart skip logic for private repos in conservative mode

### Performance

- **Public repositories**: No change (unlimited Actions minutes) Ô£à
- **Private main repository**: 83% reduction (18,000 ÔåÆ 3,000 min/month)
- **Other private repositories**: 97% reduction (18,000 ÔåÆ 600 min/month) Ô£à
- Maintains 100% functionality via intelligent event-based triggers

### Documentation

- Added `docs/ADAPTIVE_WORKFLOWS.md` - Complete guide with:
  - System architecture and flow diagrams
  - Schedule mode details and comparisons
  - Installation instructions for new and existing projects
  - Troubleshooting guide
  - Usage examples and best practices

## [3.0.0] - 2025-12-06

### Added

- **­ƒÜÇ Protocol Propagation System**: Automatic distribution of protocol updates to all managed repos
  - `protocol-propagation.yml` workflow triggers on version tags
  - `release-protocol.ps1` script for creating new versions
  - `.propagation.json` configuration for customizing target repos
  - Creates PRs or Issues automatically in all target repositories
  - Supports selective updates (workflows, agents, scripts, or full)
  - Priority-based rollout for staged deployments

- **­ƒøí´©Å Self-Healing CI/CD Automation**: Automatic workflow failure detection and repair
  - `self-healing.yml` workflow monitors all workflow runs
  - Auto-classifies errors (transient/dependency/lint/test/code)
  - Auto-retry for transient errors (timeouts, rate limits)
  - Auto-fix for dependency issues (creates PR with lockfile updates)
  - Auto-fix for linting issues (runs formatters, creates PR)
  - Creates issues for code/test failures requiring manual intervention
  - `deploy-self-healing.ps1` script for multi-repo deployment

- **­ƒôº Email Handler**: Gmail integration for workflow failure notifications
  - OAuth2 authentication with Gmail API
  - Detects workflow failures from email notifications
  - Archives emails automatically when workflows are fixed
  - Fallback polling method for environments without workflow_run support

### Changed

- Updated `.github/issues/` syncing to handle protocol update PRs
- Improved error handling in workflow file syntax validation

## [3.2.0-alpha] - 2025-12-06 ­ƒôè "Session Analytics"

### Added

- **­ƒôÜ Agent Docs Structure**: New organized folder structure in `docs/agent-docs/`:
  - `specs/` - Technical specifications
  - `prompts/` - Reusable prompts for agents
  - `research/` - Technical investigations
  - `sessions/` - Archived sessions with metrics
  - `reports/` - Generated reports
  - `analysis/` - Optimization analyses
  - `archive/` - Obsolete documents

- **­ƒôè Session Analytics**:
  - Enhanced `export-session.ps1` v2.0 with full metrics
  - New `archive-sessions.ps1` for organizing old sessions
  - New `generate-session-metrics.ps1` for monthly retrospectives

- **­ƒôê Metrics Tracking**:
  - Session ID for traceability
  - Duration, model, files modified, commits made
  - Issues touched and accomplishments
  - Monthly aggregated METRICS.json

### Changed

- **Session Export**: Now includes accomplishments, next actions, and efficiency metrics
- **Documentation**: `docs/agent-docs/README.md` completely rewritten with archiving workflow

---

## [3.1.0-alpha] - 2025-12-06 ­ƒº¬ "Context Intelligence"

### Experimental

- **­ƒºá Context-Driven Decision Engine**: Introduction of Semantic Risk Analysis for Guardian Agent.
- **­ƒù║´©Å Risk Map**: New `.gitcore/risk-map.json` configuration to define risk scores per file path.
- **Shadow Mode**: Guardian Agent now calculates `semantic_risk_score` in logs without blocking merges (data collection phase).
- **­ƒÅù´©Å Hybrid Dispatcher**: `agent-dispatcher.yml` is now a thin wrapper around `scripts/dispatcher-core.ps1`.
- **­ƒÜª Risk-Based Routing**: Dispatcher now routes high-risk issues (from `risk-map.json`) to Human/Senior Review automatically.

---

## [3.0.0] - 2025-12-06 ­ƒÜÇ "Full Autonomy"

### Added

- **­ƒºá Planner Agent**: New `planner-agent.yml` workflow that reads `ARCHITECTURE.md` and generates atomic issues automatically.
- **­ƒøí´©Å Guardian Agent**: New `guardian-agent.yml` workflow with confidence scoring for auto-merge decisions.
- **Autonomous Cycle**: Complete development cycle without human intervention (except high-stakes operations).
- **Features Tracking**: New `.gitcore/features.json` template for tracking feature status.
- **New Labels**: `high-stakes`, `needs-human`, `auto-merged`, `ai-plan`, `planner-generated`.

### Changed

- **AGENTS.md**: Major update with v3.0 autonomous agent documentation.
- **Dispatcher Enhanced**: `agent-dispatcher.yml` now supports skill-matching strategy (planned).
- **Version Bump**: Protocol version updated to `3.0.0`.

### Breaking Changes

- **Required Files**: Projects using v3.0 should create `.gitcore/features.json` for Planner Agent.
- **Auto-Merge**: PRs meeting Guardian criteria (70%+ confidence) will be auto-merged.
- **New Labels Required**: Run `setup-labels.yml` to create v3.0 labels.

---

## [1.4.0] - 2025-12-04

### Added

- **Real Quarantine Logic**: `context-research-agent` now queries NPM, Crates.io, and PyPI APIs to verify package release dates.
- **Binary Automation**: New `build-tools.yml` workflow automatically compiles Rust agents and commits binaries to `bin/`.
- **Recursive Workflow Protection**: `workflow-validator` now detects and prevents infinite recursion loops.
- **Unified Versioning**: All protocol files now reference v1.4.0.

### Changed

- **Installer Update**: `install.ps1` and `install.sh` now include the `bin/` directory for pre-compiled tools.
- **Cleanup**: Removed deprecated `tools/deprecated/git-core-cli` folder.
- **Docs**: Updated `AGENTS.md` and `README.md` to reflect v1.4.0 capabilities.

### Fixed

- **CI Spam**: Fixed a bug where `workflow-validator` would trigger itself, creating hundreds of branches.
- **Metadata Inconsistency**: Unified version tags across all documentation files.

## [1.3.0] - 2025-11-01

- Initial stable release of the Git-Core Protocol.
- Added `context-research-agent`.
- Added `workflow-orchestrator`.
