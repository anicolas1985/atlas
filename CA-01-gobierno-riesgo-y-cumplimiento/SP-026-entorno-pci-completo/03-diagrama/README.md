# SP-026 · Entorno PCI completo · 03 Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST). GitHub lo renderiza.

```mermaid
flowchart TD
  P["SP-026 · Entorno PCI completo"]
  A0["Segmentación de red y protección de bordes"]
  P --> A0
  A0_C["SC-07<br/>CA-07"]
  A0 --> A0_C
  A1["Cifrado de datos de titulares y gestión de claves"]
  P --> A1
  A1_C["SC-12<br/>SC-13<br/>SC-09"]
  A1 --> A1_C
  A2["Control de acceso y privilegio mínimo"]
  P --> A2
  A2_C["AC-02<br/>AC-06<br/>AC-18<br/>AC-19"]
  A2 --> A2_C
  A3["Registro de auditoría y gestión de logs"]
  P --> A3
  A3_C["AU-02<br/>AU-06<br/>AU-08<br/>AU-09"]
  A3 --> A3_C
  A4["Gestión de vulnerabilidades e integridad del sistema"]
  P --> A4
  A4_C["RA-05<br/>SI-02<br/>SI-03<br/>SI-04<br/>SI-05<br/>SI-06<br/>SI-07"]
  A4 --> A4_C
  A5["Acceso físico y protección de medios"]
  P --> A5
  A5_C["PE-03<br/>PE-07<br/>MP-03<br/>MP-06"]
  A5 --> A5_C
  A6["Evaluación de riesgos, control de cambios e inventario"]
  P --> A6
  A6_C["RA-03<br/>CM-02<br/>CM-03<br/>CM-08<br/>IR-01<br/>PS-03"]
  A6 --> A6_C
```

[Arquitectura](../01-arquitectura/README.md) · [Ingeniería](../02-ingenieria/README.md) · [Volver](../README.md)
