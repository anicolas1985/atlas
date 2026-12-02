# Feature 01 — Knowledge Library

[Inicio](../../README.md) · [Engineering Hub](Engineering-Hub.md) · [Patrones por capacidad](Patrones-por-Capacidad.md) · [Fuentes y autoridad](Fuentes.md)

## Propósito
Biblioteca de arquitectura e ingeniería transversal a los 13 dominios. El conocimiento no equivale a controles implantados ni a requisitos obligatorios. Las referencias externas y reconstrucciones propuestas se distinguen de Current, Target, GAP y ADR corporativos.

## Método de construcción
| Capa | Resultado esperado |
|---|---|
| Dominio | Mapa de capacidades, riesgos y dependencias |
| Capacidad | Preguntas regentes, alcance, arquitectura, controles, parametría y evidencias |
| Patrón | Alternativas, límites de confianza, flujos, adopción contextual |
| Ingeniería | Contratos, configuraciones reproducibles, procedimientos y pruebas |
| Autoridad | Fuente formal aplicable, alcance, vigencia y excepción autorizada |
| Operación | Monitoreo, fallas, escalamiento, rollback y recuperación |

## Controles transversales
- Identidad y autorización: mínimo privilegio, denegación por defecto donde corresponda, separar identidad de permiso.
- Protección de datos: clasificación, minimización, cifrado y ciclo de vida de claves; no registrar secretos.
- Integridad: cambios versionados, procedencia, aprobación según autoridad y verificación.
- Observabilidad: eventos correlacionables, cobertura y calidad de fuente, retención contextual.
- Resiliencia: dependencias, degradación, fallos seguros según impacto, restauración verificada.
- Gestión de riesgo: amenazas contextualizadas, evidencia, dueño y tratamiento; no convertir un GAP en incumplimiento.

## Contrato de ingeniería
Cada control propuesto tiene riesgo, alcance, fuente, autoridad, configuración, dependencia, fallo esperado, prueba y evidencia. Una prueba no ejecutada se declara propuesta. Los parámetros numéricos no son corporativos salvo instrumento formal.

## Fuentes primarias de referencia
- [NIST CSF](https://www.nist.gov/cyberframework)
- [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/final)
- [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final)
- [OWASP API Security](https://owasp.org/www-project-api-security/)
- [OWASP ASVS](https://asvs.owasp.org/)
- [CIS Controls v8.1](https://www.cisecurity.org/controls/v8-1)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)
- [NIST SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

Las fuentes se identificaron como referencias públicas; varias se consultaron directamente; no se declara revisión exhaustiva, equivalencia normativa ni adopción. OSA preservado con atribución y licencia de origen.

## Criterio de aceptación
No confundir presencia de ficha con completitud de ingeniería. Estado: 13 dominios, 90 capacidades, 93 escenarios de referencia (al menos uno por capacidad; Seguridad de APIs tiene cuatro) incluyendo Dynamic Secrets; profundizar patrones y contratos según aplicabilidad, completar mapeos y validar configuraciones y pruebas. La arquitectura corporativa queda pendiente de evidencia autorizada. 

## Convención editorial de fundamentos

En cada patrón, identificar la base técnica por nombre y versión cuando esté determinada: «Basado en estándar X», «Basado en marco X», «Basado en especificación X» o «Basado en documentación técnica X», según la naturaleza de la fuente. No confundir un patrón OSA, guía o documentación de fabricante con una norma formal. La expresión indica fundamento técnico propuesto, no cobertura exhaustiva, cumplimiento, aprobación ni validación. Conservar atribución y enlaces originales.
