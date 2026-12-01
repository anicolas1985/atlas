# SP-018 · Sistema de gestión de seguridad de información

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.06.2 · **Controles NIST únicos:** 36

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  D["Dirección"] --> PO["Política aprobada"]
  PO --> AL["Alcance por escrito"]
  AL --> RI["Registro de riesgos con dueño"]
  RI --> TR["Tratamiento o aceptación"]
  TR --> CO["Controles operativos (otros patrones)"]
  CO --> EV["Evidencia"]
  EV --> RV["Revisión por la dirección"]
  RV --> MJ["Plan de mejora"]
  MJ --> RI
```

## Arquitectura

Un sistema de gestión con dirección responsable, alcance definido, ciclo de riesgos y revisión. Las fronteras son el alcance del sistema de gestión y la responsabilidad de la dirección; los controles operativos viven en otros patrones.

### Componentes

- Definir por escrito el alcance: procesos, sistemas, ubicaciones y exclusiones justificadas.
- Aprobar la política por la dirección y asignar responsables por proceso.
- Registrar riesgos con dueño de negocio, tratamiento y aceptación formal.
- Revisar el sistema por la dirección a intervalos fijos y con plan de mejora.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Alcance escrito y aprobado por la dirección | Sin alcance definido no hay auditoría verificable ni límite para los controles. |
| Riesgo con dueño de negocio | Si el riesgo queda en seguridad, nadie decide aceptarlo y nadie lo paga. |
| Revisión por la dirección a intervalo fijo | Sin revisión periódica el sistema se degrada y deja de reflejar el negocio. |

### Alternativas evaluadas

#### Solo controles técnicos, sin sistema de gestión · descartada

**Pros:** Implementación rápida.; Sin responsables ni métricas de gobierno..

**Contras:** No es auditable.; No sostiene decisiones de riesgo..

**Motivo:** No escala a más de un equipo ni sobrevive a un cambio de personal.

#### Certificación completa desde el primer día · evaluada

**Pros:** Reconocimiento externo.; Estructura probada..

**Contras:** Costo y tiempo altos para una primera etapa.; Alcance rígido antes de entender los procesos..

**Motivo:** Se usa como referencia para el diseño, no como primera etapa.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Crear el documento de alcance y aprobarlo por la dirección.
2. Armar el registro de riesgos con dueño y criterio de aceptación.
3. Definir el calendario de revisión por la dirección y el registro de actas.
4. Vincular cada control a un indicador de la métrica de SP-043.

## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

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
