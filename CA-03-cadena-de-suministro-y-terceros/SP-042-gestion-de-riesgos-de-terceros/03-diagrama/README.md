# SP-042 · Gestión de riesgos de terceros · 03 Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST). GitHub lo renderiza.

```mermaid
flowchart TD
  P["SP-042 · Gestión de riesgos de terceros"]
  A0["Clasificación de terceros y nivel de riesgo"]
  P --> A0
  A0_C["RA-03<br/>PM-09<br/>SR-02"]
  A0 --> A0_C
  A1["Debida diligencia y evaluación de seguridad"]
  P --> A1
  A1_C["SA-04<br/>SA-09<br/>SR-05<br/>SR-06"]
  A1 --> A1_C
  A2["Requisitos de seguridad contractuales"]
  P --> A2
  A2_C["SA-04<br/>SA-09<br/>PS-07"]
  A2 --> A2_C
  A3["Monitoreo continuo y reevaluación"]
  P --> A3
  A3_C["CA-07<br/>RA-05<br/>SR-06"]
  A3 --> A3_C
  A4["Riesgo de cuarta parte y subprocesadores"]
  P --> A4
  A4_C["SR-03<br/>SR-05<br/>SA-09"]
  A4 --> A4_C
  A5["Respuesta a incidentes y notificación"]
  P --> A5
  A5_C["IR-06<br/>IR-08<br/>SA-09"]
  A5 --> A5_C
  A6["Gestión de accesos y controles de datos"]
  P --> A6
  A6_C["AC-03<br/>AC-06<br/>SC-08<br/>SC-28"]
  A6 --> A6_C
  A7["Verificación de seguros cibernéticos"]
  P --> A7
  A7_C["PM-09<br/>SA-04"]
  A7 --> A7_C
  A8["Planificación de salida y devolución de datos"]
  P --> A8
  A8_C["CP-02<br/>SA-04<br/>SA-09"]
  A8 --> A8_C
  A9["Gobierno del programa TPRM"]
  P --> A9
  A9_C["PM-09<br/>PM-14<br/>PL-02"]
  A9 --> A9_C
```

[Arquitectura](../01-arquitectura/README.md) · [Ingeniería](../02-ingenieria/README.md) · [Volver](../README.md)
