![ATLAS · Arquitectura de seguridad](../../../../.atlas/visual/domain-04.svg)

[Patrón](README.md)
# Security Baseline — propuesta orientativa

| ID | Parámetro | Recomendado | Límite propuesto | Fundamento |
|---|---|---|---|---|
| P01 | TTL credencial BD | 900 s | 3600 s | Reducir exposición; ajustar según duración y renovación de sesiones |
| P02 | TLS | 1.3 | mínimo 1.2 | Proteger tránsito; sujeto a baseline transversal aprobado |
| P03 | Revocación | Al expirar o por incidente | Sin límite aprobado | Reducir reutilización |
| P04 | Auditoría | Metadatos sin secretos | No registrar valores en claro | Minimizar exposición |

Valores ilustrativos de diseño, no requisitos normativos ni configuración comprobada. Excepciones a requisitos vinculantes únicamente por proceso formal; divergencias de recomendaciones no requieren por sí mismas excepción normativa.

[Fuente estructurada](.engineering/security-baseline.yaml)