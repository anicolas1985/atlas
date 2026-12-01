# Feature 02 — Continuous Knowledge Management

[Inicio](../../README.md) · [F01](../feature-01/README.md) · [Patrones](../feature-01/Patrones-por-Capacidad.md) · [HTML](SharePoint.md)

F02 mantiene F01; no modifica automáticamente conocimiento ni promueve ramas. Las referencias no son obligaciones corporativas.

## Operación en IDE

Git y Python 3.10+. Exportación HTML requiere markdown-it-py==3.0.0.

```bash
git switch SAE-En-Construccion
git pull --ff-only
python3 .atlas/feature-02/f02.py audit
python3 .atlas/feature-02/f02.py refresh
python3 .atlas/feature-02/f02.py refresh --apply
python3 .atlas/feature-02/test_maintain.py
python3 .atlas/feature-02/test_f02.py
git diff
git status --short
```

Revisar y seleccionar cambios; commit y push explícitos. No force push.

| Comando | Resultado |
|---|---|
| f02.py audit | IDs, jerarquía, enlaces y contratos; detecta afirmaciones de pruebas sin referencia de evidencia |
| f02.py refresh | Grafo de entidades, flujos, pruebas, controles candidatos y fuentes; dashboard y cobertura |
| f02.py impact --base SHA | Impacto jerárquico de cambios rastreados por Git |
| f02.py plan | Observación pública de fuentes y propuestas de revisión |
| maintain.py repair-links --base SHA | Reparación propuesta por renombres; --apply modifica enlaces |
| maintain.py diagrams | Secuencia legacy YAML derivada |

--apply en f02.py solo escribe derivados cuando la auditoría no detecta errores ni enlaces no resueltos. No hace commit/push. No prueba arquitectura ni autentica la evidencia referenciada. Impacto semántico transversal requiere revisión humana.

## Fuentes

```bash
python3 .atlas/feature-02/f02.py plan
python3 .atlas/feature-02/f02.py plan --apply
```

13 endpoints candidatos de repositorios públicos. No enviar documentación interna. Una revisión de Git no equivale a edición de una norma; revisar licencia, vigencia, cláusulas y alcance antes de actualizar last_sha. Fuentes no disponibles o sin baseline se reportan. No se ingiere contenido remoto automáticamente.

## Derivados

En .atlas/feature-02/derived: graph.json, coverage.json, Dashboard.md, source-index.json, impact.json y review-plan.json (según comando). También Explorar/Por-ID.md. No editar derivados a mano. Los modelos especializados OpenAPI/legacy se registran sin inventar métricas de pruebas.

## Límites

Renombres: conservar ID estable y usar git mv; revisar propuesta antes de aplicar. Reparador de enlaces inline simples; no valida anchors, enlaces HTML ni enlaces externos. No hay validación empírica, ingestión automática, integración OSCAL completa, ni promoción/publicación automática. El workflow de esta rama se dispara por push; los disparos manuales y programados desde la rama predeterminada no se presumen disponibles. No se altera main.

## Informes de CI

Cada push a la rama de construcción genera un artefacto privado de revisión ATLAS-F02-reports y, si la exportación pasa la auditoría, ATLAS-HTML-review. Retención configurada de 7 días. No se publican a SharePoint ni se promueve contenido. La comprobación HTML valida destinos internos e IDs duplicados, no el render visual ni la compatibilidad con SharePoint. Los enlaces excluidos del perímetro de exportación se contabilizan por separado.
