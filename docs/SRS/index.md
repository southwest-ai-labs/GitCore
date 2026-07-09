# SRS - Software Requirements Specification

**Project:** GitCore Protocol
**Version:** 3.7.1
**Status:** Inline + xavier memory

This directory contains the Software Requirements Specification for GitCore.
Detailed requirement traces, non-functional constraints, and interface specs
are stored in xavier as structured memory.

## xavier Structure

| Path | Content |
|------|---------|
| projects/gitcore/requirements | Functional requirements |
| projects/gitcore/non-functional | Non-functional requirements |
| projects/gitcore/interfaces | System interfaces |
| projects/gitcore/glossary | Glossary of terms |

## Local Files

| File | Purpose |
|------|--------|
| index.md | This file — SRS index |
| REQUIREMENTS.md | Functional requirements with IDs and traceability |
| ARCHITECTURE.md | Architecture decisions mapped to requirements |

## Query from xavier

```bash
curl -X POST http://localhost:8006/memory/search \
  -H "Authorization: Bearer ***" \
  -H "Content-Type: application/json" \
  -d '{"query":"gitcore requirements"}'
```
