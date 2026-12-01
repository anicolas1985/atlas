# Feature 02 — Continuous Knowledge Management

Estado: implementación incremental en SAE-En-Construccion. No confiere autoridad normativa ni promueve contenido a otras audiencias.

## Trabajar desde un IDE (VS Code, Cursor, etc.)

Requisitos: Git, Python 3.10+, acceso autorizado al repositorio. No requiere API key ni instalar paquetes Python. Abrir la raíz del repositorio en el IDE.

Primera vez:
```bash
git clone --branch SAE-En-Construccion https://github.com/anicolas1985/atlas.git
cd atlas
```

Cada sesión, con el árbol limpio:
```bash
git switch SAE-En-Construccion
git pull --ff-only
```

Editar Markdown, modelos declarativos o metadatos desde el IDE. Para mover carpetas usar git mv y conservar atlas-id.json.

Antes de publicar:
```bash
python3 .atlas/feature-02/maintain.py refresh
python3 .atlas/feature-02/maintain.py refresh --apply
python3 .atlas/feature-02/test_maintain.py
python3 .atlas/feature-02/maintain.py audit
git status --short
git diff
git diff --cached
```
Revisar errores y resolver destinos ambiguos antes de continuar. Seleccionar los cambios en Source Control del IDE o usar git add con rutas explícitas; luego:
```bash
git commit -m "ATLAS: actualizar conocimiento"
git push origin SAE-En-Construccion
```
No usar force push. Si hay divergencias, resolverlas antes de publicar. Las comprobaciones de GitHub Actions son de solo lectura. No promueven ramas.

## Comandos
| Comando | Resultado |
|---|---|
| audit | Enlaces locales y artefactos faltantes |
| index | Índice por ID |
| repair-links | Propuesta de reparación por renombre |
| graph | Grafo de entidades registradas |
| dashboard | Inventario y vacíos explícitos |
| diagrams | Secuencias Mermaid derivadas de flows.yaml |
| refresh | Reparación, índice, grafo, dashboard y diagramas |
| monitor | Consulta revisiones públicas autorizadas |
| plan | Propuesta de revisión de fuentes y vacíos |

Todos son de solo lectura por defecto; --apply escribe artefactos locales, no hace commit ni push. Para consultar fuentes y guardar propuesta:
```bash
python3 .atlas/feature-02/maintain.py plan
python3 .atlas/feature-02/maintain.py plan --apply
```
Revisar .atlas/feature-02/derived/review-plan.json. No ejecuta contenido remoto ni importa textos. Actualizar last_sha en sources.json solo tras revisar la revisión y licencia. No enviar documentación interna a servicios externos.

## Renombrar o mover
Conservar ID estable. Ejecutar refresh antes del commit; si el movimiento ya fue confirmado, indicar --base SHA_ANTERIOR. Si se movió desde el explorador del IDE, agregar los archivos al staging primero para permitir detección Git. Revisar enlaces ambiguos y cambios antes de aplicar. El reparador cubre enlaces Markdown inline simples y renombres detectados; no garantiza reparar anchors, enlaces externos compartidos, HTML ni referencias indirectas.

## Límites
Grafo inicial limitado a entidades registradas y relaciones padre/hijo. Dashboard cuenta pendientes explícitos, no cobertura total. Generador de secuencias acepta el subconjunto plano de YAML de flows.yaml; no reemplaza diagramas revisados ni infiere controles. No hay ingestión autónoma, IA, actualización OSCAL, PR automático ni promoción automática. Ejecución CI no confirmada. El alcance All In de F01 sigue pendiente.

## Exportar a SharePoint

[Manual de exportación HTML](SharePoint.md). El exportador genera un paquete de revisión local, no publica automáticamente.
