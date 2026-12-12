# POL-APP-001 · Política de seguridad de aplicaciones y APIs

[Gobierno y Riesgo](../README.md) · [Seguridad de APIs](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/README.md) · [Lineamiento](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Lineamiento.md) · [Matriz de evidencia](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Trazabilidad.md)

> **Borrador 0.1 · 12 de diciembre de 2026.** Pendiente de revisión y aprobación. Sin vigencia corporativa.

## Objetivo y alcance

Proteger la información, la continuidad del servicio y la trazabilidad de las decisiones de acceso durante el diseño, desarrollo, operación y retiro de aplicaciones y APIs. Incluye interfaces internas, públicas y de socios, así como integraciones con terceros. Este piloto desarrolla los requisitos técnicos para APIs.

## Compromisos propuestos

| ID | Obligación propuesta |
|---|---|
| POL-01 | Registrar cada aplicación, API y versión con responsable y estado de ciclo de vida. |
| POL-02 | Evaluar riesgo, datos, dependencias y exposición antes de publicar y ante cambios relevantes. |
| POL-03 | Controlar la identidad y los permisos según el recurso y la operación. Justificar explícitamente el acceso anónimo. |
| POL-04 | Proteger los datos en tránsito, en uso y almacenados. Minimizar los datos expuestos y proteger las credenciales. |
| POL-05 | Limitar el consumo de recursos y el abuso de flujos según impacto y capacidad. |
| POL-06 | Registrar y monitorear decisiones relevantes con retención justificada y acceso restringido. |
| POL-07 | Verificar controles antes de producción y durante la operación con evidencia reproducible. |
| POL-08 | Someter desvíos a aceptación de riesgo documentada, temporal y revisable. |
| POL-09 | Planificar la migración y verificar el retiro de versiones obsoletas. |
| POL-10 | Evaluar las integraciones externas y controlar tanto las conexiones como los datos recibidos. |

## Autoridad y seguimiento

Se propone que Seguridad de la Información mantenga la política, que el dueño del servicio responda por su aplicación y que Riesgo evalúe los desvíos. La organización debe designar la autoridad aprobadora y registrar versión, acta y fecha de vigencia antes de exigir su cumplimiento.

Ante una brecha, registrar impacto, dueño y fecha de corrección. Escalar a Seguridad y al responsable del riesgo antes de promover la versión. Si se requiere continuar, aplicar el [proceso de excepciones](../../07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20APIs/Excepciones.md).

Revisar anualmente y ante incidentes, cambios regulatorios o modificaciones sustanciales de exposición. Informar por período la proporción de APIs inventariadas con dueño, controles aplicables con evidencia vigente y excepciones vencidas. Identificar el universo usado para cada indicador.
