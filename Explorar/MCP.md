# Cómo usar ATLAS como servidor MCP en Codex

Conectá una copia local de ATLAS a Codex para consultar sus 13 dominios desde otro proyecto. Por ejemplo, mientras revisás un servicio de pagos, podés pedirle al agente que encuentre el requisito de conciliación y compruebe qué evidencia queda pendiente.

## 1. Prepará la copia local

Necesitás Git, Python 3.10 o superior, acceso al repositorio privado y Codex CLI. Los comandos usan Bash en macOS o Linux. Si ya tenés ATLAS, abrí la raíz del repo y pasá al segundo bloque.

```bash
git clone https://github.com/anicolas1985/atlas.git
cd atlas
```

En la raíz de una revisión que contenga esta guía, instalá el SDK en un entorno dedicado y ejecutá la prueba de conexión.

```bash
python3 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r .atlas/feature-02/retrieval/requirements-mcp.txt
.venv-mcp/bin/python .atlas/feature-02/retrieval/check_mcp.py
```

El resultado esperado empieza con `MCP OK · BAN-03 → VB-03 → evidencia pendiente` e incluye la comprobación de relaciones entre dominios. Esta prueba inicia el servidor, descubre las herramientas y recorre el grafo con un cliente MCP local.

## 2. Registrá el servidor

```bash
codex mcp add atlas -- "$PWD/.venv-mcp/bin/python" "$PWD/.atlas/feature-02/retrieval/atlas_mcp.py"
codex mcp get atlas
```

La salida debe indicar `enabled: true` y `transport: stdio`. Codex guarda ambas rutas absolutas en tu perfil de usuario. Abrí una sesión nueva de Codex y revisá `/mcp`. Podés usar el servidor desde otros proyectos con ese perfil.

## 3. Hacé una consulta

> Usá el MCP atlas. Buscá BAN-03, recorré dos saltos y decime cómo verificar que un reintento de transferencia produzca un solo débito. Citá la política y el caso de prueba con su revisión y estado.

| Herramienta | Argumentos que recibe |
|---|---|
| `atlas_buscar` | `{"consulta":"BAN-03","limite":1}` |
| `atlas_recorrer` | `{"identificador":"BAN-03","saltos":2,"limite":12}` |

En este ejemplo, **BAN-03** exige conciliación y un efecto financiero único. **VB-03** propone simular una pérdida de confirmación y reintentar con el mismo identificador. **VB-03::EVIDENCIA** queda pendiente. La respuesta debe indicar que la prueba de negocio sigue sin ejecutarse.

Para buscar dentro del patrón REST, probá también esta consulta.

> Usá atlas_buscar con la consulta «scope insuficiente» y el prefijo PAT-07-API-REST-OAUTH-JWT. Localizá V19, explicá el resultado esperado y citá la fuente.

## Funcionamiento y privacidad

El servidor expone dos operaciones de lectura por entrada y salida estándar. Busca por texto e ID, admite hasta 10 resultados y recorre hasta tres saltos con 24 nodos relacionados por llamada. Para profundizar, repetí el recorrido con un ID devuelto. El modo vectorial opcional sigue disponible en la [línea de comandos](../.atlas/feature-02/retrieval/README.md).

Cada fragmento incluye archivo, línea o puntero JSON, huella SHA-256 y estado. La revisión Git corresponde al inicio del servidor. Usá una copia limpia para citas reproducibles y reiniciá la sesión después de actualizar el repo. El servidor construye el índice en memoria al arrancar. La [skill de ATLAS](../.agents/skills/atlas-knowledge/SKILL.md) orienta la interpretación de los resultados.

Codex recibe los fragmentos devueltos por las herramientas y puede incorporarlos al contexto del modelo. Usá un perfil autorizado para documentación privada. El servidor local funciona sin abrir puertos ni solicitar credenciales bancarias.

## Desconexión y diagnóstico

- Si falta el módulo `mcp`, comprobá que la ruta de Python en `codex mcp get atlas` apunte al entorno del primer paso.
- Si cambiaste de carpeta, eliminá el registro y repetí el paso 2 desde la nueva ubicación.
- Para quitar el servidor de tu perfil, ejecutá `codex mcp remove atlas`.
