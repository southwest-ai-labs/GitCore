
# 2026-07-09: Trace Harness Complete

## Lessons Learned

1. **Siempre re-correr assign-reqids.py después de regenerar mapa-tecnico.json**
   - El mapa pierde req_ids en cada regeneración
   - Orden correcto: `mapa-tecnico.py` → `assign-reqids.py` → `enlazar-srs.py`

2. **--fix-ghost antes de regenerar mapa**
   - Si se agregan paths al scan, hacerlo ANTES de correr mapa-tecnico.py

3. **El skill trace-harness es template genérico**
   - Se usa `{{PROJECT_NAME}}`, `{{REPO}}`, `{{XAVIER_PORT}}` como variables
   - Ver `TEMPLATE.md` para adopción en 1..N proyectos

4. **Xavier auth funciona con ambos headers**
   - `Authorization: Bearer ***` → OK
   - `X-Xavier-Token: ***` → OK
   - El status `unhealthy` de Xavier es solo por el embedding service

5. **GH Action corre pipeline completo**
   - post-merge: scan + mapa + enlace + auto-issue
   - cron 6am: scan + mapa + enlace + drift detector
   - dispatch manual: igual que cron

6. **87 entries tooling sin REQ-ID**
   - Scripts de utilidad: sync-issues, ai-report, git-atomize, hooks
   - No corresponden a requisitos funcionales
   - Posible solución: marcarlos como `tooling` en lugar de asignar REQ-ID
