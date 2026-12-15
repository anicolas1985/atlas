![ATLAS · Arquitectura de seguridad](../../.atlas/visual/domain-04.svg)

[ATLAS](../../README.md) / [Identidades y Accesos](../README.md)
# Gestión de Secretos

[Matrices RACI del ciclo de vida y respuesta ante exposición](RACI.md)

Reducir la persistencia, dispersión y exposición de credenciales mediante identidades verificables, autorización granular y un ciclo de vida administrado.

```mermaid
%%{init: {"flowchart":{"curve":"linear"}}}%%
flowchart LR
  A[Workload] -->|1. Identidad verificable| B[Secrets Manager]
  B -->|2. Credencial autorizada| A
  A -->|3. Acceso autenticado| C[Sistema destino]
  B -->|4. Metadatos de auditoría| D[SIEM]
```

## Patrones
- [Dynamic Secrets](Patrones/Dynamic%20Secrets/README.md): emisión temporal por demanda.
- Secret Manager Centralizado, Secret Injection, Secret Rotation, Workload Identity: desarrollo pendiente; no se consideran cubiertos.

## Preguntas regentes (no vinculantes)
¿Puede eliminarse la credencial persistente? ¿Quién autoriza emisión y revocación? ¿Qué sucede si el gestor no está disponible? ¿Cómo se evita la exposición en logs, repositorios y procesos?

## Principios orientativos
Separación de administración y consumo; mínimo privilegio; cifrado en tránsito y reposo; trazabilidad sin secretos en claro; protección del bootstrap; continuidad y revocación verificables.

## Referencias
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Vault Database Secrets Engine](https://developer.hashicorp.com/vault/docs/secrets/databases)

Referencias candidatas; revisión exhaustiva pendiente. No se declara arquitectura corporativa ni obligación normativa.