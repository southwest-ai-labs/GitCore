# SRC - Software Requirements Specification

**Project:** GitCore Protocol
**Version:** 3.7.0
**Status:** Stored in xavier memory

All system requirements are stored in xavier (localhost:8006)
as structured memory. This file is a reference index.

## xavier Structure

| Path | Content |
|------|---------|
| projects/gitcore/requirements | Functional requirements |
| projects/gitcore/non-functional | Non-functional requirements |
| projects/gitcore/interfaces | System interfaces |
| projects/gitcore/glossary | Glossary of terms |

## Query from xavier

```bash
curl -X POST http://localhost:8006/memory/search -H "Authorization: Bearer ***" -H "Content-Type: application/json" -d '{"query":"gitcore requirements"}'
```
