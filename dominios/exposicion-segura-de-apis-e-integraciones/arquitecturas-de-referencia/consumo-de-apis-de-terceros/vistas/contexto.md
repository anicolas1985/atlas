# Vista de contexto · Consumo de APIs de terceros

## ¿Qué propiedad cruza la frontera?
¿Qué confianza se deposita en la respuesta del proveedor?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Validar origen, contrato y límites antes de usar respuestas en decisiones internas. |
| Dependencia degradada | Definir vencimiento, reintentos y reconciliación ante respuestas ambiguas. |
| Verificación | Simular indisponibilidad y respuestas fuera de contrato sin registrar datos sensibles. |
