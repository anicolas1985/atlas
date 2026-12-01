# SP-031 · Monitoreo y respuesta de seguridad

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 32

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  TE["Telemetría"] --> CO["Correlación"]
  CO --> TR["Triage"]
  TR --> OR["Orquestación"]
  OR --> AU["Respuesta automatizada"]
  OR --> MA["Respuesta manual del SOC"]
  AU --> RE["Recuperación"]
  MA --> RE
  RE --> LE["Lecciones y reglas"]
  LE --> CO
```

## Arquitectura

Pipeline completo de detección y respuesta: telemetría, correlación, triage, respuesta y recuperación. La frontera es el ciclo completo; una capa sola no alcanza.

### Componentes

- Recolección de telemetría con gestión de logs.
- Correlación y analítica de detección.
- Triage y orquestación de alertas.
- Respuesta automatizada y manual.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Triage con criterio documentado, no solo por volumen | Una cola sin criterio prioriza lo ruidoso sobre lo importante. |
| Respuesta automatizada solo para acciones reversibles | Una automatización irreversible ante un falso positivo causa su propio incidente. |

### Alternativas evaluadas

#### SOC sin automatización · evaluada

**Pros:** Control total de cada acción..

**Contras:** Escala mal con el volumen..

**Motivo:** Válido en etapas iniciales.

#### Automatizar toda la respuesta · descartada

**Pros:** Velocidad máxima..

**Contras:** Falsos positivos con daño propio..

**Motivo:** La automatización total no es segura sin madurez de detección.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Telemetría de fuentes prioritarias.
- Criterios de triage aprobados.
- Equipo del SOC con turnos y roles definidos.

### 1. Definir la telemetría

Pasos:

- Priorizar fuentes según activos críticos.
- Fijar retención por tipo de evento.
- Verificar la integridad de los logs.

**Verificación:** Los logs prioritarios tienen integridad verificada.

**Evidencia:** Política de telemetría y retención.

### 2. Establecer el triage

Pasos:

- Definir severidad según impacto y confianza.
- Asignar un responsable por severidad.
- Documentar el criterio de escalamiento.

**Verificación:** Cada alerta recibe severidad y responsable.

**Evidencia:** Matriz de severidad.

### 3. Automatizar lo reversible

Pasos:

- Identificar acciones reversibles: bloqueo temporal, aislamiento de cuenta.
- Automatizar solo esas acciones con umbral de confianza.
- Registrar cada acción automática.

**Verificación:** Ninguna acción irreversible se ejecuta sin humano.

**Evidencia:** Lista de acciones automáticas aprobadas.

### 4. Operar el SOC

Pasos:

- Definir turnos y cobertura.
- Practicar el procedimiento con ejercicios.
- Medir tiempo de detección y de respuesta.

**Verificación:** La cobertura de turnos está completa.

**Evidencia:** Plan de turnos y métricas.

### 5. Cerrar el ciclo

Pasos:

- Revisar cada incidente con lecciones.
- Convertir lecciones en reglas o controles.
- Verificar que la regla nueva se dispara.

**Verificación:** Cada lección tiene una acción asignada.

**Evidencia:** Registro de lecciones y reglas nuevas.

### Criterios de aceptación

- Telemetría prioritaria con integridad verificada.
- Acciones automáticas limitadas a las reversibles aprobadas.
- Métricas de detección y respuesta publicadas.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-031 · Monitoreo y respuesta de seguridad"]
  A0["Recolección de telemetría y gestión de logs"]
  P --> A0
  A0_C["AU-02<br/>AU-03<br/>AU-04<br/>AU-05<br/>AU-08<br/>AU-12<br/>SI-04"]
  A0 --> A0_C
  A1["Correlación, analítica e ingeniería de detección"]
  P --> A1
  A1_C["AU-06<br/>AU-07<br/>SI-04<br/>CA-07<br/>RA-05<br/>PM-16"]
  A1 --> A1_C
  A2["Triage, enriquecimiento y orquestación de alertas"]
  P --> A2
  A2_C["IR-04<br/>IR-05<br/>IR-07<br/>SI-05<br/>PM-14"]
  A2 --> A2_C
  A3["Respuesta automatizada y manual"]
  P --> A3
  A3_C["IR-04<br/>IR-06<br/>IR-08<br/>SC-07<br/>AC-02<br/>SI-04"]
  A3 --> A3_C
  A4["Forense, preservación de evidencia y recuperación"]
  P --> A4
  A4_C["AU-09<br/>IR-04<br/>CP-09<br/>CP-10<br/>SI-07"]
  A4 --> A4_C
  A5["Operaciones del SOC y dotación"]
  P --> A5
  A5_C["AT-02<br/>AT-03<br/>IR-02<br/>PS-04<br/>PS-07"]
  A5 --> A5_C
  A6["Integración de inteligencia de amenazas"]
  P --> A6
  A6_C["PM-16<br/>RA-03<br/>RA-05<br/>SI-05<br/>SR-10"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-031/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
