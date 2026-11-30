# CA-07 · Aplicaciones y APIs

Protección · Integrar seguridad durante desarrollo, entrega y ejecución.

[Volver al modelo](../README.md)

## CA-07.1 · Seguridad antes de publicar software

| Subcapacidad L2 | Patrones vinculados |
|---|---|
| CA-07.1.1 · Política SSDLC y gates | [SP-012 · Ciclo de desarrollo seguro](../../patrones/SP-012/README.md) |
| CA-07.1.2 · Threat modeling | Sin patrón explícito |
| CA-07.1.3 · Revisión de arquitectura de seguridad | Sin patrón explícito |
| CA-07.1.4 · Capacitación de desarrolladores | Sin patrón explícito |

## CA-07.2 · Pruebas antes de llegar a clientes

| Subcapacidad L2 | Patrones vinculados |
|---|---|
| CA-07.2.1 · SAST | Sin patrón explícito |
| CA-07.2.2 · DAST | Sin patrón explícito |
| CA-07.2.3 · SCA | [SP-028 · Pipeline DevOps seguro](../../patrones/SP-028/README.md) |
| CA-07.2.4 · Pentesting | [SP-035 · Pruebas ofensivas de seguridad](../../patrones/SP-035/README.md) |

## CA-07.3 · APIs limitadas a su propósito

| Subcapacidad L2 | Patrones vinculados |
|---|---|
| CA-07.3.1 · API Gateway y gestión de tráfico | [SP-030 · Seguridad de APIs](../../patrones/SP-030/README.md) |
| CA-07.3.2 · Autenticación y autorización OAuth/OIDC | Sin patrón explícito |
| CA-07.3.3 · Validación de entradas y esquemas | Sin patrón explícito |
| CA-07.3.4 · SOA y microservicios | [SP-004 · Publicación y localización SOA](../../patrones/SP-004/README.md), [SP-005 · Consumo interno de servicios SOA](../../patrones/SP-005/README.md) |

## CA-07.4 · Protección activa en producción

| Subcapacidad L2 | Patrones vinculados |
|---|---|
| CA-07.4.1 · WAF | [SP-008 · Servidor web público](../../patrones/SP-008/README.md) |
| CA-07.4.2 · RASP | Sin patrón explícito |
| CA-07.4.3 · Detección de secretos e integración con vault | Sin patrón explícito |
| CA-07.4.4 · Baseline seguro de aplicaciones | [SP-041 · Baseline seguro de aplicaciones (archivado)](../../patrones/SP-041/README.md) |

## Dominios internos ATLAS

- [secretos-y-variables](../../../secretos-y-variables/README.md)
- [aplicaciones-y-productos](../../../aplicaciones-y-productos/README.md)
- [apis-e-integraciones](../../../apis-e-integraciones/README.md)
- [devsecops-y-git](../../../devsecops-y-git/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/foundations/capability-model/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
