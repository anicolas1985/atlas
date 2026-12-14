# Matrices RACI de Gestión de Secretos

[Gestión de Secretos](README.md) · [Operación de Dynamic Secrets](Patrones/Dynamic%20Secrets/Operacion.md) · [Validación](Patrones/Dynamic%20Secrets/Validacion.md)

**Estado** — Propuesta de asignación operativa para revisión. Aplica a secretos de aplicaciones y servicios. Producto representa al dueño de la aplicación. Cuando el dueño del secreto sea otro, registrar su delegación antes de usar esta asignación. Las facultades del Comité y la revisión independiente de Auditoría se rigen por los documentos de gobierno aplicables.

**R** ejecuta. **A** responde por la actividad y su cierre. **C** aporta criterio antes de decidir. **I** recibe información. Cada actividad tiene un único A. **A/R** indica que el mismo rol responde y ejecuta.

## Ciclo de vida y cambios planificados

| ID | Actividad | Seguridad | TI | Producto | Gestión de Cambios | Registro o referencia |
|---|---|---|---|---|---|---|
| SEC-RACI-01 | Aprobar los criterios de custodia, acceso y vencimiento | A/R | C | C | I | Estándar vigente por tipo de secreto y gestor autorizado |
| SEC-RACI-02 | Mantener el inventario, el dueño, el propósito y el entorno | C | R | A | I | Inventario con identificadores y metadatos |
| SEC-RACI-03 | Autorizar y habilitar acceso por identidad con mínimo privilegio | C | R | A | I | Aprobación del dueño, identidad y permiso concedido |
| SEC-RACI-04 | Configurar emisión, almacenamiento y vigencia | C | A/R | C | I | Configuración aprobada y [parámetros del patrón](Patrones/Dynamic%20Secrets/Baseline.md) |
| SEC-RACI-05 | Autorizar la ventana y el plan de un cambio de rotación | C | R | C | A | Ticket, dependencias, plan de verificación y reversión |
| SEC-RACI-06 | Ejecutar la rotación y verificar el servicio | I | A/R | C | I | Registro del gestor y resultado de verificación del servicio |
| SEC-RACI-07 | Retirar un secreto en desuso y actualizar su inventario | C | R | A | I | Baja registrada y comprobación de que el acceso dejó de estar habilitado |

## Sospecha de exposición y cambios de emergencia

| ID | Actividad | Seguridad | TI | Producto | Gestión de Cambios | Registro o referencia |
|---|---|---|---|---|---|---|
| SEC-RACI-08 | Clasificar la sospecha y decidir contención, rotación o revocación | A/R | C | C | I | Decisión del incidente y hora de inicio |
| SEC-RACI-09 | Registrar y coordinar el cambio de emergencia | C | R | I | A | Ticket de emergencia vinculado al incidente |
| SEC-RACI-10 | Rotar o revocar y coordinar el restablecimiento con el dueño del servicio | C | A/R | C | I | Identificador del secreto, horas de actuación y resultado técnico |
| SEC-RACI-11 | Verificar el cierre de las sesiones activas tras la revocación | A | R | I | I | Resultado y registro de base de datos según [Dynamic Secrets V04](Patrones/Dynamic%20Secrets/Validacion.md#v04) |
| SEC-RACI-12 | Confirmar el restablecimiento funcional del servicio | I | R | A | I | Validación del servicio por Producto y TI |
| SEC-RACI-13 | Cerrar el incidente cuando la contención esté demostrada | A/R | C | C | I | Evidencia protegida, tiempos observados y acciones pendientes |
| SEC-RACI-14 | Cerrar y revisar el cambio de emergencia | C | R | I | A | Registro del cambio y revisión posterior |

Ante una sospecha de exposición, registrar y coordinar el cambio de emergencia en paralelo con la contención autorizada. Usar identificadores y metadatos en tickets y evidencias.

V04 corresponde a sesiones activas de base de datos y sigue sin ejecución registrada. Si el control debe cubrir sesiones nuevas, otros tipos de secreto o el tiempo máximo de revocación, documentar el criterio y su prueba por separado.
