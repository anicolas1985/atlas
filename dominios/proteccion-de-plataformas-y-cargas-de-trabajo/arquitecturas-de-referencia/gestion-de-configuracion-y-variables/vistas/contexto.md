# Vista de contexto · Gestión de configuración y variables

## ¿Qué propiedad cruza la frontera?
¿Dónde configuro un timeout y qué valor queda activo?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Versionar configuración ordinaria y precedencia por ambiente; usar referencias para valores sensibles. |
| Dependencia degradada | Detectar deriva y conservar una versión apta para reversión. |
| Verificación | Comparar valor esperado y efectivo, fuente y versión sin exponer secretos. |
