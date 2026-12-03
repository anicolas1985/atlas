![Product Security y DevSecOps](../.atlas/visual/domain-07.svg)

[Inicio](../README.md) · [Explorar](../Explorar/README.md) · [Patrones](../Patrones/README.md)

# Product Security y DevSecOps

Integrar decisiones de seguridad desde diseño hasta despliegue; preservar trazabilidad de código, dependencias y artefactos.

[**Architecture & Engineering Hub del dominio**](Ingenier%C3%ADa.md)

[**Patrones de ingeniería del dominio**](Patrones.md)

## Capacidades de alcance
- [Secure by Design](Secure%20by%20Design/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Secure%20by%20Design/Ingenier%C3%ADa.md) · [Revisión de nuevo flujo de datos sensibles](Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md)
- [Secure SDLC](Secure%20SDLC/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Secure%20SDLC/Ingenier%C3%ADa.md) · [Promoción de release por evidencia](Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md)
- [Threat Modeling](Threat%20Modeling/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Threat%20Modeling/Ingenier%C3%ADa.md) · [DFD y amenazas por límite de confianza](Threat%20Modeling/Patrones/DFD%20y%20amenazas%20por%20l%C3%ADmite%20de%20confianza/README.md)
- [Seguridad de Repositorios Git](Seguridad%20de%20Repositorios%20Git/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Seguridad%20de%20Repositorios%20Git/Ingenier%C3%ADa.md) · [Pull request protegido y revisión independiente](Seguridad%20de%20Repositorios%20Git/Patrones/Pull%20request%20protegido%20y%20revisi%C3%B3n%20independiente/README.md)
- [Seguridad de Pipelines](Seguridad%20de%20Pipelines/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Seguridad%20de%20Pipelines/Ingenier%C3%ADa.md) · [Runner aislado e identidad efímera de despliegue](Seguridad%20de%20Pipelines/Patrones/Runner%20aislado%20e%20identidad%20ef%C3%ADmera%20de%20despliegue/README.md)
- [Seguridad de APIs](Seguridad%20de%20APIs/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Seguridad%20de%20APIs/Ingenier%C3%ADa.md) · [API REST](Seguridad%20de%20APIs/Patrones/API%20REST/README.md) · [API servicio a servicio](Seguridad%20de%20APIs/Patrones/API%20servicio%20a%20servicio/README.md) · [Autorización por función](Seguridad%20de%20APIs/Patrones/Autorizaci%C3%B3n%20por%20funci%C3%B3n/README.md) · [Consumo seguro de APIs externas](Seguridad%20de%20APIs/Patrones/Consumo%20seguro%20de%20APIs%20externas/README.md)
- [Seguridad de Aplicaciones](Seguridad%20de%20Aplicaciones/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Seguridad%20de%20Aplicaciones/Ingenier%C3%ADa.md) · [Validación en servidor y consultas parametrizadas](Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md)
- [Software Supply Chain](Software%20Supply%20Chain/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Software%20Supply%20Chain/Ingenier%C3%ADa.md) · [Verificación de provenance de build](Software%20Supply%20Chain/Patrones/Verificaci%C3%B3n%20de%20provenance%20de%20build/README.md)
- [Gestión de Dependencias](Gesti%C3%B3n%20de%20Dependencias/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Gesti%C3%B3n%20de%20Dependencias/Ingenier%C3%ADa.md) · [SBOM y evaluación de dependencia transitiva](Gesti%C3%B3n%20de%20Dependencias/Patrones/SBOM%20y%20evaluaci%C3%B3n%20de%20dependencia%20transitiva/README.md)
- [Gestión de Variables](Gesti%C3%B3n%20de%20Variables/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Gesti%C3%B3n%20de%20Variables/Ingenier%C3%ADa.md) · [Separación de configuración y secretos](Gesti%C3%B3n%20de%20Variables/Patrones/Separaci%C3%B3n%20de%20configuraci%C3%B3n%20y%20secretos/README.md)
- [Seguridad de Artefactos](Seguridad%20de%20Artefactos/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Seguridad%20de%20Artefactos/Ingenier%C3%ADa.md) · [Firma y verificación por digest](Seguridad%20de%20Artefactos/Patrones/Firma%20y%20verificaci%C3%B3n%20por%20digest/README.md)
- [Security Gates](Security%20Gates/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Security%20Gates/Ingenier%C3%ADa.md) · [Evaluación de política con excepciones acotadas](Security%20Gates/Patrones/Evaluaci%C3%B3n%20de%20pol%C3%ADtica%20con%20excepciones%20acotadas/README.md)
- [Security Testing](Security%20Testing/README.md) — referencia inicial de arquitectura e ingeniería · [Ingeniería](Security%20Testing/Ingenier%C3%ADa.md) · [Prueba reproducible de autorización de objeto](Security%20Testing/Patrones/Prueba%20reproducible%20de%20autorizaci%C3%B3n%20de%20objeto/README.md)

## Preguntas regentes (orientativas, no vinculantes)
¿Qué activos y procesos protege este dominio? ¿Qué amenazas, dependencias y restricciones determinan su diseño? ¿Qué evidencia permitiría evaluar su efectividad?

## Patrones de referencia

- [Ciclo de desarrollo seguro](../Patrones/Fichas/ciclo-de-desarrollo-seguro.md)
- [Pipeline DevOps seguro](../Patrones/Fichas/pipeline-devops-seguro.md)
- [Seguridad de APIs](../Patrones/Fichas/seguridad-de-apis.md)
- [Baseline de aplicaciones seguras](../Patrones/Fichas/baseline-de-aplicaciones-seguras.md)

Clasificación temática propuesta; revisión e integración técnica pendientes.


Estado: capacidades con referencias iniciales de arquitectura e ingeniería; profundidad, revisión y validación pendientes según cada ficha. No constituye obligación normativa.
