# SP-018 · Sistema de gestión de seguridad de información

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.06.2 · **Controles NIST únicos:** 36

## Arquitectura

Un sistema de gestión con dirección responsable, alcance definido, ciclo de riesgos y revisión. Las fronteras son el alcance del sistema de gestión y la responsabilidad de la dirección; los controles operativos viven en otros patrones.

### Componentes y decisiones

- Definir por escrito el alcance: procesos, sistemas, ubicaciones y exclusiones justificadas.
- Aprobar la política por la dirección y asignar responsables por proceso.
- Registrar riesgos con dueño de negocio, tratamiento y aceptación formal.
- Revisar el sistema por la dirección a intervalos fijos y con plan de mejora.

### Controles de referencia

AT-01, AT-02, AT-03, AU-01, CA-01, CA-02, CA-03, CA-04, CA-05, CA-07, IR-01, PL-01, PL-02, PL-04, PL-09, PL-10, PM-01, PM-02, PM-03, PM-06, PM-09, PM-11, PM-13, PM-29, PM-31, PS-01, PS-09, RA-01, RA-02, RA-03, RA-07, RA-09, SA-02, SR-01, SR-02, SR-03.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Crear el documento de alcance y aprobarlo por la dirección.
2. Armar el registro de riesgos con dueño y criterio de aceptación.
3. Definir el calendario de revisión por la dirección y el registro de actas.
4. Vincular cada control a un indicador de la métrica de SP-043.

## Diagrama

Generado desde `_interno/osa-patrones.json` (áreas clave y controles NIST).

```mermaid
flowchart TD
  P["SP-018 · Sistema de gestión de seguridad de información"]
  A0["Contexto, alcance y partes interesadas"]
  P --> A0
  A0_C["PM-11<br/>RA-03<br/>RA-09<br/>PL-10"]
  A0 --> A0_C
  A1["Liderazgo y responsabilidad del órgano de dirección"]
  P --> A1
  A1_C["PM-01<br/>PM-02<br/>PM-03<br/>PM-13<br/>PM-29<br/>PS-09"]
  A1 --> A1_C
  A2["Marco de políticas"]
  P --> A2
  A2_C["PL-01<br/>PL-04<br/>PL-09<br/>AT-01<br/>PS-01"]
  A2 --> A2_C
  A3["Gestión y tratamiento de riesgos"]
  P --> A3
  A3_C["RA-01<br/>RA-02<br/>RA-03<br/>RA-07<br/>RA-09<br/>PM-09<br/>PL-10<br/>CA-05"]
  A3 --> A3_C
  A4["Recursos, competencia e información documentada"]
  P --> A4
  A4_C["PM-03<br/>PM-13<br/>AT-01<br/>AT-02<br/>AT-03<br/>PL-02<br/>PL-04<br/>AU-01<br/>SA-02<br/>IR-01"]
  A4 --> A4_C
  A5["Gobierno de proveedores y terceros"]
  P --> A5
  A5_C["SR-01<br/>SR-02<br/>SR-03<br/>CA-03"]
  A5 --> A5_C
  A6["Evaluación de desempeño, auditoría y mejora continua"]
  P --> A6
  A6_C["CA-01<br/>CA-02<br/>CA-04<br/>CA-05<br/>CA-07<br/>AU-01<br/>PM-06<br/>PM-31<br/>PL-09"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-018/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
