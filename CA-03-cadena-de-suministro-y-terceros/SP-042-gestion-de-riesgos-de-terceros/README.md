# SP-042 · Gestión de riesgos de terceros

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 20

## Arquitectura

Un proceso de tres etapas: clasificar el proveedor por criticidad, evaluarlo antes de contratar y monitorearlo durante la relación. La frontera es el acceso del proveedor a datos y sistemas.

### Componentes y decisiones

- Clasificación por criticidad y tipo de dato que toca.
- Evaluación previa proporcional a la criticidad.
- Cláusulas de seguridad, notificación de incidentes y derecho de auditoría.
- Plan de salida y devolución o borrado de datos al terminar.

### Controles de referencia

AC-03, AC-06, CA-07, CP-02, IR-06, IR-08, PL-02, PM-09, PM-14, PS-07, RA-03, RA-05, SA-04, SA-09, SC-08, SC-28, SR-02, SR-03, SR-05, SR-06.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Crear el inventario de proveedores y clasificar cada uno.
2. Armar el cuestionario de evaluación proporcional a la criticidad.
3. Incorporar las cláusulas tipo al proceso de compras.
4. Programar la reevaluación según la criticidad.

## Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST).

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

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-042/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
