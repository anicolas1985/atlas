# SP-022 · Seguridad del directorio · 03 Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST). GitHub lo renderiza.

```mermaid
flowchart TD
  P["SP-022 · Seguridad del directorio"]
  A0["Control de acceso y gestión de cuentas"]
  P --> A0
  A0_C["AC-01<br/>AC-02<br/>AC-03"]
  A0 --> A0_C
  A1["Autenticación fuerte e identidad criptográfica"]
  P --> A1
  A1_C["IA-02<br/>IA-04<br/>IA-05<br/>IA-07"]
  A1 --> A1_C
  A2["Protección de la transmisión"]
  P --> A2
  A2_C["SC-08<br/>SC-09<br/>SC-12<br/>SC-17"]
  A2 --> A2_C
  A3["Auditoría integral y no repudio"]
  P --> A3
  A3_C["AU-03<br/>AU-08<br/>AU-09<br/>AU-10<br/>AU-11"]
  A3 --> A3_C
  A4["Controles de sistemas externos y endpoints"]
  P --> A4
  A4_C["AC-20"]
  A4 --> A4_C
```

[Arquitectura](../01-arquitectura/README.md) · [Ingeniería](../02-ingenieria/README.md) · [Volver](../README.md)
