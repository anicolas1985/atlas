# Procesos y RACI de API REST (borrador propuesto)

[Patrón](../README.md) · [Política](Politica.md) · [Excepciones](Excepciones.md) · [Runbook](Runbook.md) · [Adopción](Adopcion.md)

> Borrador propuesto. Los roles son genéricos y deben asignarse en la organización. Los plazos son hipótesis de laboratorio.

## RACI
R = ejecuta, A = responde (uno solo), C = se consulta, I = se informa.

| Actividad | Dueño de la API | Plataforma / Gateway | Dueño del Authorization Server | Seguridad de la información | SOC |
|---|---|---|---|---|---|
| Inventariar y publicar la API | A/R | C | I | C | I |
| Registrar cliente OAuth (redirect URI, PKCE) | C | I | A/R | C | I |
| Configurar gateway según la política | C | A/R | C | C | I |
| Aprobar cambios de parámetros | A | R | C | C | I |
| Ejecutar los casos de validación | C | R | C | A | I |
| Rotar claves de firma y JWKS | I | C | A/R | C | I |
| Monitorear rechazos y pérdida de telemetría | I | C | I | C | A/R |
| Aprobar una excepción | C | C | C | A | I |
| Retirar una versión | A/R | R | I | C | I |

## P1. Alta o cambio de una API
1. El dueño registra la API en el inventario con sus datos, consumidores y tenants.
2. Se registra el cliente OAuth con redirect URI exacta y PKCE S256.
3. Plataforma aplica la configuración de la política; cualquier valor distinto de la base requiere aprobación (ver [Adopción](Adopcion.md)).
4. Se ejecutan los casos de [Validación](../Validacion.md) aplicables y se guarda la evidencia: versión, fecha, ejecutor y artefactos sin secretos.
5. Seguridad de la información revisa la evidencia y autoriza la publicación por el control de cambios.

**Salida:** API en el inventario, evidencia archivada y registro de aprobación.

## P2. Revisión periódica
- **Frecuencia propuesta:** cada 90 días para parámetros y excepciones vigentes; anual para la política.
- **Entradas:** inventario, excepciones activas, hallazgos del SOC y resultados de los casos.
- **Salidas:** parámetros confirmados o cambiados con su aprobación, y excepciones renovadas o cerradas.

## P3. Rotación de claves de firma
1. El dueño del Authorization Server publica la clave nueva en el JWKS antes de usarla.
2. El gateway la incorpora respetando la edad máxima de caché del JWKS.
3. Se retira la clave vieja cuando ya no hay tokens vigentes firmados con ella.
4. Se verifica el caso [V23](../Validacion.md#v23) y se registra el cambio.

## P4. Retiro de una versión
1. Se anuncia el retiro a los consumidores con la fecha acordada.
2. Se actualiza el inventario.
3. Al llegar la fecha, la versión responde 410 y se verifica con [V18](../Validacion.md#v18).

## Registros del proceso
Inventario de APIs, registro de excepciones, evidencia de validación y registro de cambios de parámetros. Ninguno debe contener secretos.
