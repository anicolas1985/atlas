# SP-014 · Concientización y formación · 03 Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST). GitHub lo renderiza.

```mermaid
flowchart TD
  P["SP-014 · Concientización y formación"]
  A0["Programa de concientización de seguridad"]
  P --> A0
  A0_C["AT-01<br/>AT-02"]
  A0 --> A0_C
  A1["Formación de seguridad por rol"]
  P --> A1
  A1_C["AT-03<br/>PS-02<br/>AT-04"]
  A1 --> A1_C
  A2["Ciclo de vida de seguridad del personal"]
  P --> A2
  A2_C["PS-03<br/>PS-04<br/>PS-05<br/>PS-06"]
  A2 --> A2_C
  A3["Personal de terceros"]
  P --> A3
  A3_C["PS-07<br/>PS-08"]
  A3 --> A3_C
  A4["Cultura de reporte de incidentes"]
  P --> A4
  A4_C["IR-02<br/>PL-04"]
  A4 --> A4_C
  A5["Concientización en continuidad"]
  P --> A5
  A5_C["CP-03"]
  A5 --> A5_C
  A6["Diseño del programa basado en riesgo"]
  P --> A6
  A6_C["RA-03"]
  A6 --> A6_C
```

[Arquitectura](../01-arquitectura/README.md) · [Ingeniería](../02-ingenieria/README.md) · [Volver](../README.md)
