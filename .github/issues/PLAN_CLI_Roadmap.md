---
github_issue: 120
title: "PLAN: Git-Core Protocol CLI Retirement & Integration"
labels:
  - enhancement
  - cli
  - rust
  - v1.0-roadmap
assignees: []
---

## 🎯 Goal
Deprecate and remove the `git-core-cli` (Rust) as the primary interface for the protocol, moving all operations to native git and gh commands.

## 🏗️ Architecture Analysis
The current CLI is well-structured using a hexagonal/adapter pattern:
- **Core**: `gc-core` (Business logic)
- **adapters**: `gc-adapter-fs`, `gc-adapter-github`, `gc-adapter-system`
- **Interface**: `gc-cli` (Clap v4)

## 🧩 Gap Analysis

### 1. Feature Gaps
- [ ] **Workflow Management**: Currently a stub. Needs to integrate with `gc-validator` to lint/run workflows.
- [x] **Environment Check**: Add a "doctor" command to verify environment health (GH token, Git config, dependencies).
- [x] **Agent Dispatcher**: Automated agent dispatcher (Prioritization + Branching + Agent Selection).
- [ ] **Context Loading**: Ensure it fully supports the new `.github/agents` structure (Agent v2).

### 2. Distribution
- [ ] **Binaries**: Automate release builds for Windows/Linux/macOS via `release.yml`.
- [ ] **Install Script**: Ensure `install.ps1` and `install.sh` download the correct binary version. (Partially done).

### 3. Documentation
- [ ] **CLI Man Page**: Generate markdown docs for all commands.
- [ ] **Migration Guide**: Guide for moving from scripts to CLI.

## 📅 Roadmap to v1.0

### Phase 1: Core Stability (Current)
- ✅ Project Initialization: Project scaffolding.
- ✅ Task Binding: Issue-branch binding.
- ✅ PR Automation: PR automation.

### Phase 2: Refinement & Developer Experience
- [x] Implement Environment Check (Doctor).
- [x] Implement Agent Dispatcher (Dispatcher).
- [ ] Polish error messages (use `color-eyre` everywhere).
- [ ] Add feedback command command to open GitHub issues with logs.

### Phase 3: Agent Integration
- [ ] Integrate local LLM execution capabilities (optional feature flag).
- [ ] Deep integration with `context-research-agent`.

## 📝 Immediate Action Items
1. Audit `task.rs` and `finish.rs` for edge cases.
2. Create "Good First Issue" tickets for doctor functionality.
3. Set up a "nightly" build workflow.

