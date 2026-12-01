![ATLAS · Arquitectura de seguridad](../../../../.atlas/visual/domain-04.svg)

[ATLAS](../../../../README.md) / [Gestión de Secretos](../../README.md)
# Dynamic Secrets

Patrón de referencia propuesto: emitir credenciales de alcance limitado bajo demanda y revocarlas al finalizar su lease. Preferir identidad directa cuando el destino la soporte; evitar credenciales persistentes si es viable.

## Arquitectura y límites de confianza
```mermaid
%%{init: {"flowchart":{"curve":"linear"}}}%%
flowchart LR
 subgraph Z1[Zona de aplicación]
 A[Workload]
 end
 subgraph Z2[Zona de seguridad]
 I[IdP]
 V[Secrets Manager]
 end
 subgraph Z3[Zona de datos]
 D[Base de datos]
 end
 A -->|Paso 01 Identidad + assertion| I
 I -->|Paso 02 JWT firmado| A
 A -->|Paso 03 JWT + rol| V
 V -->|Paso 04 token de sesión| A
 A -->|Paso 05 token + rol BD| V
 V -->|Paso 06 crear credencial + permisos| D
 D -->|Paso 07 resultado| V
 V -->|Paso 08 usuario + secreto + lease| A
 A -->|Paso 09 conexión TLS| D
 V -->|Paso 10 revocación| D
 V -->|Paso 11 metadatos de auditoría| S[SIEM]
```
## Secuencia
```mermaid
sequenceDiagram
 participant A as Workload
 participant I as IdP
 participant V as Secrets Manager
 participant D as Base de datos
 participant S as SIEM
 A->>I: Paso 01 Identidad + assertion
 I-->>A: Paso 02 JWT firmado
 A->>V: Paso 03 JWT + rol
 V-->>A: Paso 04 Token de sesión
 A->>V: Paso 05 Solicitud credencial BD
 V->>D: Paso 06 Crear credencial
 D-->>V: Paso 07 Resultado
 V-->>A: Paso 08 Usuario + password + lease
 A->>D: Paso 09 Conexión TLS
 V->>D: Paso 10 Revocación al expirar
 V->>S: Paso 11 Evento sin secreto
```
## Controles y amenazas
| Amenaza | Control orientativo | Ubicación |
|---|---|---|
| Robo de identidad | Validar emisor, audiencia, vigencia y rol | Paso 03 |
| Privilegios excesivos | Rol BD de mínimo privilegio | Paso 06 |
| Exposición de credencial | TLS, evitar logs y almacenamiento persistente | Paso 08/Paso 09 |
| Credencial vencida reutilizada | Revocación y verificación de sesiones existentes | Paso 10 |
| Falta de trazabilidad | Eventos sin secretos en claro | Paso 11 |

## Parametría
[Baseline](Baseline.md): TTL ilustrativo 15 min recomendado y 60 min máximo propuesto; no aprobado corporativamente. La expiración de un lease no garantiza por sí sola que una sesión de BD ya establecida se cierre.

## Explorar
[Implementación Vault](Implementacion.md) · [Operación](Operacion.md) · [Validación y métricas](Validacion.md) · [Flujos estructurados](.engineering/flows.yaml)

## Preguntas regentes
Orientativas y no vinculantes: ¿El destino permite revocación efectiva? ¿La aplicación renueva o reemplaza credenciales sin indisponibilidad? ¿Cómo se protege el acceso administrativo al motor?

## Estado corporativo
Reference: propuesta. Current, Target, GAP y ADR: sin evidencia autorizada; pendientes. No se afirma validación empírica.

## Estándares y fundamentos técnicos

- [Basado en catálogo NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5 y AC-6 como mapeo candidato de gestión de autenticadores y mínimo privilegio.
- [Documentación técnica de Vault Database Secrets Engine](https://developer.hashicorp.com/vault/docs/secrets/databases): implementación específica de referencia.

Fundamento técnico orientativo; no implica revisión exhaustiva por cláusula, cumplimiento ni validación de la configuración.
