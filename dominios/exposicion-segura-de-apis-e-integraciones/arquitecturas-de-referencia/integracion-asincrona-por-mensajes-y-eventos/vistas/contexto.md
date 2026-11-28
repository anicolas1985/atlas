# Vista de contexto · Integración asíncrona por mensajes y eventos

## ¿Qué propiedad cruza la frontera?
¿Qué pasa con duplicados y mensajes fuera de orden?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Autenticar productor, validar esquema y procesar según identidad y versión de evento. |
| Dependencia degradada | Aislar mensajes inválidos y documentar cómo reanudar sin duplicar efectos. |
| Verificación | Reproducir duplicados y cambios de orden y reconciliar estados. |
