# SP-021 · Colaboración en tiempo real · 03 Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST). GitHub lo renderiza.

```mermaid
flowchart TD
  P["SP-021 · Colaboración en tiempo real"]
  A0["Gestión de cuentas y gobierno de acceso"]
  P --> A0
  A0_C["AC-02<br/>IA-04"]
  A0 --> A0_C
  A1["Acceso remoto y controles de sistemas externos"]
  P --> A1
  A1_C["AC-17<br/>AC-20<br/>CA-03"]
  A1 --> A1_C
  A2["Autenticación y verificación de identidad"]
  P --> A2
  A2_C["IA-02<br/>IA-04"]
  A2 --> A2_C
  A3["Trazas de auditoría y monitoreo"]
  P --> A3
  A3_C["AU-02<br/>AU-06<br/>AU-09"]
  A3 --> A3_C
  A4["Configuración y gestión de cambios"]
  P --> A4
  A4_C["CM-03<br/>CP-09"]
  A4 --> A4_C
  A5["Vulnerabilidades y gestión de riesgo"]
  P --> A5
  A5_C["RA-03<br/>RA-05<br/>CA-02"]
  A5 --> A5_C
  A6["Gestión de incidentes y concientización"]
  P --> A6
  A6_C["IR-04<br/>IR-07<br/>AT-02<br/>AT-03<br/>SI-11"]
  A6 --> A6_C
```

[Arquitectura](../01-arquitectura/README.md) · [Ingeniería](../02-ingenieria/README.md) · [Volver](../README.md)
