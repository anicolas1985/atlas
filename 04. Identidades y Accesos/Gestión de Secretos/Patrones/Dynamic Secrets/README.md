[ATLAS](../../../../README.md) / [Gestión de Secretos](../../README.md)
# Dynamic Secrets

Patrón de referencia propuesto: emitir credenciales de alcance limitado bajo demanda y revocarlas al finalizar su lease. Preferir identidad directa cuando el destino la soporte; evitar credenciales persistentes si es viable.

## Arquitectura y límites de confianza
```mermaid
%%{init: {"flowchart":{"curve":"linear"}}}%%
flowchart LR
 subgraph Z1[Zona de aplicación]
 A[C01 Workload]
 end
 subgraph Z2[Zona de seguridad]
 I[C02 IdP]
 V[C03 Secrets Manager]
 end
 subgraph Z3[Zona de datos]
 D[C04 Base de datos]
 end
 A -->|F01 Identidad + assertion| I
 I -->|F02 JWT firmado| A
 A -->|F03 JWT + rol| V
 V -->|F04 token de sesión| A
 A -->|F05 token + rol BD| V
 V -->|F06 crear credencial + permisos| D
 D -->|F07 resultado| V
 V -->|F08 usuario + secreto + lease| A
 A -->|F09 conexión TLS| D
 V -->|F10 revocación| D
 V -->|F11 metadatos de auditoría| S[C05 SIEM]
```
## Secuencia
```mermaid
sequenceDiagram
 participant A as Workload
 participant I as IdP
 participant V as Secrets Manager
 participant D as Base de datos
 participant S as SIEM
 A->>I: F01 Identidad + assertion
 I-->>A: F02 JWT firmado
 A->>V: F03 JWT + rol
 V-->>A: F04 Token de sesión
 A->>V: F05 Solicitud credencial BD
 V->>D: F06 Crear credencial
 D-->>V: F07 Resultado
 V-->>A: F08 Usuario + password + lease
 A->>D: F09 Conexión TLS
 V->>D: F10 Revocación al expirar
 V->>S: F11 Evento sin secreto
```
## Controles y amenazas
| Amenaza | Control orientativo | Ubicación |
|---|---|---|
| Robo de identidad | Validar emisor, audiencia, vigencia y rol | F03 |
| Privilegios excesivos | Rol BD de mínimo privilegio | F06 |
| Exposición de credencial | TLS, evitar logs y almacenamiento persistente | F08/F09 |
| Credencial vencida reutilizada | Revocación y verificación de sesiones existentes | F10 |
| Falta de trazabilidad | Eventos sin secretos en claro | F11 |

## Parametría
[Baseline](Baseline.md): TTL ilustrativo 15 min recomendado y 60 min máximo propuesto; no aprobado corporativamente. La expiración de un lease no garantiza por sí sola que una sesión de BD ya establecida se cierre.

## Explorar
[Implementación Vault](Implementacion.md) · [Operación](Operacion.md) · [Validación y métricas](Validacion.md) · [Flujos estructurados](.engineering/flows.yaml)

## Preguntas regentes
Orientativas y no vinculantes: ¿El destino permite revocación efectiva? ¿La aplicación renueva o reemplaza credenciales sin indisponibilidad? ¿Cómo se protege el acceso administrativo al motor?

## Estado corporativo
Reference: propuesta. Current, Target, GAP y ADR: sin evidencia autorizada; pendientes. No se afirma validación empírica.
