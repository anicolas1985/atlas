# Contexto

```mermaid
flowchart TD
 C[Configuración] -->|Referencia| A[Aplicación]
 P[Plataforma] -->|Identidad| A
 A -->|Solicitud autenticada| G[Gestor aprobado]
 G -->|Credencial vigente| A
 A -->|Uso| D[Destino]
 G -->|Identidad y resultado| E[Auditoría]
```
