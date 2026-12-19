# ATLAS: guía para agentes

- Biblioteca de arquitectura de seguridad: 13 dominios, 90 capacidades, 94 patrones. Doc en español (voseo).
- Fuente de verdad: Markdown/JSON/YAML por patrón. Los HTML, ZIP, Parquet y `Explorar/Por-ID.md` son derivados: regenerar con `python3 .atlas/feature-02/f02.py refresh --apply`, no editar.
- Verificación: `python3 .atlas/feature-02/f02.py audit` y las pruebas de `.atlas/feature-02/` y `pruebas/test_politica.py` (ver `.github/workflows/atlas-integrity.yml`).
- No afirmar pruebas ejecutadas sin evidencia: todo es propuesto y sintético.
- Consultar ATLAS por MCP: `.mcp.json` (requiere `.venv-mcp`, ver `Explorar/MCP.md`).
