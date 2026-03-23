# SRC - Source Code Reference

## Overview

This document provides a comprehensive reference to the GitCore source code structure.

---

## Directory Structure

```
GitCore/
├── bin/           # Binary entry points
├── docs/          # Documentation
├── tools/         # CLI tools and utilities
├── scripts/       # Build and utility scripts
├── tests/         # Test suites
├── templates/     # Project templates
├── telemetry/     # Telemetry and analytics
└── .gitcore/      # GitCore metadata
```

---

## Core Modules

### tools/

**Purpose:** CLI tools including git-core, atomicity-checker, context-research-agent.

### docs/

**Purpose:** Project documentation.

### bin/

**Purpose:** Binary entry points.

---

## Build & Run

```bash
# Install dependencies
npm install

# Build
npm run build

# CLI usage
node bin/gc-cli.js <command>
```

---

*Document version: 1.0*
*Last updated: 2026-03-16*
*Part of GitCore Protocol*
