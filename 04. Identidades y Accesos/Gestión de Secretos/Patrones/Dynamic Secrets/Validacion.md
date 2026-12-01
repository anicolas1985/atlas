![ATLAS · Arquitectura de seguridad](../../../../.atlas/visual/domain-04.svg)

[Patrón](README.md)
# Validaciones y métricas

| Prueba propuesta | Resultado esperado | Evidencia |
|---|---|---|
| Identidad autorizada | Emisión con rol correcto y TTL efectivo | Metadatos redaccionados |
| Identidad no autorizada | Denegación sin entrega de credencial | Código de respuesta y evento |
| Acceso fuera del rol | Denegación en destino | Resultado de prueba |
| Expiración | No se aceptan nuevas conexiones con credencial revocada | Prueba de conexión posterior |
| Sesión preexistente | Comportamiento medido y documentado | Resultado por motor BD |
| Falla de revocación | Alerta y procedimiento de contención | Evento y ticket sintético |

Métricas: proporción de emisiones autorizadas exitosas, revocaciones exitosas/intentadas, latencia de revocación, credenciales persistentes restantes. Umbrales corporativos pendientes. Pruebas diseñadas, no ejecutadas.