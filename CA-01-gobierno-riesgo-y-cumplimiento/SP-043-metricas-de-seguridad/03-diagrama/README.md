# SP-043 · Métricas de seguridad · 03 Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST). GitHub lo renderiza.

```mermaid
flowchart TD
  P["SP-043 · Métricas de seguridad"]
  A0["Gobierno y programa de métricas"]
  P --> A0
  A0_C["PM-06<br/>PM-09<br/>PM-14"]
  A0 --> A0_C
  A1["Métricas de vulnerabilidades"]
  P --> A1
  A1_C["RA-05<br/>SI-02<br/>CA-07"]
  A1 --> A1_C
  A2["Métricas de detección y respuesta"]
  P --> A2
  A2_C["IR-04<br/>IR-05<br/>AU-06<br/>SI-04"]
  A2 --> A2_C
  A3["Métricas de pruebas ofensivas"]
  P --> A3
  A3_C["CA-08<br/>CA-02<br/>RA-03"]
  A3 --> A3_C
  A4["Métricas de concientización y riesgo humano"]
  P --> A4
  A4_C["AT-02<br/>AT-03<br/>PM-13"]
  A4 --> A4_C
  A5["Métricas de cumplimiento y eficacia de controles"]
  P --> A5
  A5_C["CA-02<br/>CA-05<br/>PL-02"]
  A5 --> A5_C
  A6["Reporte ejecutivo y diseño de tableros"]
  P --> A6
  A6_C["PM-06<br/>AU-02<br/>PM-09"]
  A6 --> A6_C
  A7["Comparación con la industria"]
  P --> A7
  A7_C["PM-06<br/>RA-03<br/>PM-14"]
  A7 --> A7_C
```

[Arquitectura](../01-arquitectura/README.md) · [Ingeniería](../02-ingenieria/README.md) · [Volver](../README.md)
