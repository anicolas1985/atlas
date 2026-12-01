# SP-026 · Entorno PCI completo

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 30

## Arquitectura

Entorno de datos de tarjetas con alcance delimitado por segmentación probada. La frontera es el entorno de datos de tarjetas: todo lo que entre o salga pasa por controles de cifrado, acceso y registro.

### Componentes y decisiones

- Inventario y diagrama del alcance, actualizados con cada cambio.
- Segmentación verificada con pruebas desde fuera del entorno.
- Cifrado en tránsito y en reposo, con custodia de claves separada.
- Registro y revisión de accesos y de cambios sobre todo el entorno.

### Controles de referencia

AC-02, AC-06, AC-18, AC-19, AU-02, AU-06, AU-08, AU-09, CA-07, CM-02, CM-03, CM-08, IR-01, MP-03, MP-06, PE-03, PE-07, PS-03, RA-03, RA-05, SC-07, SC-09, SC-12, SC-13, SI-02, SI-03, SI-04, SI-05, SI-06, SI-07.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Delimitar el alcance y validar el inventario de componentes.
2. Probar la segmentación desde fuera del entorno.
3. Habilitar cifrado, gestión de claves y registro en todo el alcance.
4. Programar escaneos de vulnerabilidades y revisión de cambios.

## Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST).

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

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-026/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
