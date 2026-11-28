# Vista de contexto · Recolección e integridad de eventos de seguridad

## ¿Qué propiedad cruza la frontera?
¿Puede demostrarse el origen y la integridad de la evidencia?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Separar permisos de emisión, transporte y consulta y preservar tiempo y procedencia. |
| Dependencia degradada | Documentar buffers y pérdida potencial si falla el receptor. |
| Verificación | Interrumpir recepción en prueba y comparar eventos emitidos, recibidos y recuperados. |
