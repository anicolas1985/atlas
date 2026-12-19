# Seguridad

ATLAS es documentación y ejemplos sintéticos: no contiene credenciales ni datos reales. Si encontrás un secreto, un dato real o un error que pueda inducir una configuración insegura, no abras un issue público: usá *Report a vulnerability* en la pestaña Security del repositorio.

El servidor MCP local (`.atlas/feature-02/retrieval/atlas_mcp.py`) es de solo lectura, por stdio, sin red ni credenciales.
