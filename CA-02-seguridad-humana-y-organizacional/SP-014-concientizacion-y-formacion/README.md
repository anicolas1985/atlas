# SP-014 · Concientización y formación

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 15

## Arquitectura

Un programa con contenido por rol, ciclo de vida del personal y un canal de reporte simple. La frontera es el personal, propio o de terceros, que tiene acceso.

### Componentes y decisiones

- Contenido por rol, con prácticas concretas, no un curso genérico.
- Alta, cambio de puesto y baja del personal con controles de acceso acordes.
- Personal de terceros con las mismas obligaciones.
- Canal de reporte sin castigo por reportar.

### Controles de referencia

AT-01, AT-02, AT-03, AT-04, CP-03, IR-02, PL-04, PS-02, PS-03, PS-04, PS-05, PS-06, PS-07, PS-08, RA-03.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Diseñar el contenido por rol con casos del propio negocio.
2. Integrar la formación con el alta, el cambio y la baja de personal.
3. Incluir cláusulas de formación en los contratos de terceros.
4. Publicar el canal de reporte y medir cuántos casos llegan.

## Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST).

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

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-014/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
