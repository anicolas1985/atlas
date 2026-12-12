# LIN-API-001 · Lineamiento de seguridad de APIs

[Seguridad de APIs](README.md) · [Política](../../01.%20Gobierno%20y%20Riesgo/Pol%C3%ADticas/POL-APP-001.md) · [Lineamiento](Lineamiento.md) · [Estándar](Estandar.md) · [Arquitectura](Arquitectura.md) · [Ingeniería](Ingenier%C3%ADa.md) · [Trazabilidad](Trazabilidad.md) · [Excepciones](Excepciones.md)

> **Borrador 0.1 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Cómo decidir qué aplicar

El dueño del servicio identifica consumidores, operaciones, datos y límites de confianza. Con Arquitectura selecciona los patrones aplicables y documenta el motivo de cada exclusión. Los criterios generales acompañan a todas las APIs. Los de flujos sensibles, terceros y retiro se activan cuando existe ese escenario.

| ID | Principio | Riesgo y decisión de diseño | Política | Criterio |
|---|---|---|---|---|
| LIN-01 | Inventario y ciclo de vida | Evitar rutas sin dueño. Registrar cada versión desde el diseño hasta el retiro. | POL-01 | [STD-API-001](Estandar.md#std-api-001) |
| LIN-02 | Clasificación | Ajustar los controles a la exposición y al daño posible. | POL-02 | [STD-API-002](Estandar.md#std-api-002) |
| LIN-03 | Autorización por objeto y función | Impedir acceso entre tenants y privilegios indebidos dentro del mismo tenant. | POL-03 | [STD-API-012](Estandar.md#std-api-012) |
| LIN-04 | Identidad | Distinguir a las personas de los servicios para evitar suplantaciones. | POL-03 | [STD-API-003](Estandar.md#std-api-003) |
| LIN-05 | Datos mínimos | Limitar la exposición de propiedades al propósito autorizado. | POL-04 | [STD-API-004](Estandar.md#std-api-004) |
| LIN-06 | Entradas y salidas | Evitar que datos inesperados alteren la operación. | POL-04 | [STD-API-005](Estandar.md#std-api-005) |
| LIN-07 | Transporte | Preservar confidencialidad y autenticidad entre zonas. | POL-04 | [STD-API-006](Estandar.md#std-api-006) |
| LIN-08 | Secretos | Reducir la exposición de credenciales durante todo su ciclo de vida. | POL-04 | [STD-API-007](Estandar.md#std-api-007) |
| LIN-09 | Recursos | Evitar que el consumo de un cliente afecte a otros. | POL-05 | [STD-API-008](Estandar.md#std-api-008) |
| LIN-10 | Flujos sensibles | Limitar el abuso de operaciones de negocio aun con identidad válida. | POL-05 | [STD-API-009](Estandar.md#std-api-009) |
| LIN-11 | Configuración segura | Cerrar vías de acceso ajenas al diseño aprobado. | POL-03 | [STD-API-010](Estandar.md#std-api-010) |
| LIN-12 | Observabilidad | Detectar pérdida de visibilidad sin exponer datos sensibles. | POL-06 | [STD-API-011](Estandar.md#std-api-011) |
| LIN-13 | Dependencias externas | Controlar destinos y datos recibidos de terceros. | POL-10 | [STD-API-013](Estandar.md#std-api-013) |
| LIN-14 | Aseguramiento | Detectar desvíos antes de promover una versión. | POL-07 | [STD-API-014](Estandar.md#std-api-014) |
| LIN-15 | Excepciones | Evitar desvíos indefinidos. | POL-08 | [STD-API-015](Estandar.md#std-api-015) |
| LIN-16 | Retiro de versiones | Evitar que permanezcan interfaces obsoletas. | POL-09 | [STD-API-016](Estandar.md#std-api-016) |

Para una lectura interactiva entre tenants, seguir LIN-02, LIN-03 y LIN-04 desde la identidad hasta la respuesta. Si la misma operación invoca un proveedor, sumar LIN-13. Registrar la evidencia de ambos recorridos en la [matriz](Trazabilidad.md).
