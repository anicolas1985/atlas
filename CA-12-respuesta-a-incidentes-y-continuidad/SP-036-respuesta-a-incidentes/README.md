# SP-036 · Respuesta a incidentes

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 27

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  DT["Detección"] --> TR["Triage y clasificación"]
  TR --> CO["Contención"]
  CO --> EV["Preservación de evidencia"]
  EV --> ER["Erradicación y recuperación"]
  ER --> RP["Revisión posterior"]
  RP --> AC["Acciones asignadas"]
  AC --> PL["Actualización del plan"]
```

## Arquitectura

Enfoque organizado para contener daños, reducir tiempos de recuperación y aprender de cada incidente. La frontera es el proceso: roles, comunicación y decisiones definidos antes del incidente.

### Componentes

- Plan de respuesta con roles y contactos.
- Procedimiento de contención por tipo de incidente.
- Manejo de evidencia.
- Revisión posterior con acciones asignadas.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Roles y contactos definidos antes del incidente | Durante un incidente no hay tiempo para decidir quién decide. |
| Preservar evidencia antes de contener cuando sea posible | Contener sin registrar borra la evidencia del atacante. |

### Alternativas evaluadas

#### Respuesta improvisada por cada incidente · descartada

**Pros:** Sin preparación..

**Contras:** Decisiones lentas y contradictorias..

**Motivo:** No escala ni produce aprendizaje.

#### Plan sin ejercicios · descartada

**Pros:** Esfuerzo menor..

**Contras:** El plan no se valida..

**Motivo:** Un plan no probado falla cuando se necesita.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Lista de roles y contactos actualizada.
- Herramienta de gestión de incidentes disponible.
- Acuerdo con el área legal sobre notificaciones.

### 1. Definir el plan y los roles

Pasos:

- Asignar responsable de incidentes, comunicación y técnico.
- Definir criterios de severidad.
- Publicar contactos de guardia.

**Verificación:** Cada rol tiene titular y suplente.

**Evidencia:** Plan de respuesta aprobado.

### 2. Clasificar y contener

Pasos:

- Clasificar el incidente por severidad y tipo.
- Aplicar el procedimiento de contención del tipo.
- Registrar cada decisión con hora.

**Verificación:** Cada decisión de contención queda registrada.

**Evidencia:** Registro de incidente.

### 3. Preservar evidencia

Pasos:

- Capturar memoria, registros y artefactos antes de modificar sistemas.
- Documentar la cadena de custodia.
- Guardar copias verificadas.

**Verificación:** La evidencia tiene cadena de custodia.

**Evidencia:** Registro de custodia.

### 4. Erradicar y recuperar

Pasos:

- Eliminar el acceso del atacante.
- Restaurar servicios desde estado confiable.
- Verificar que no quedan artefactos.

**Verificación:** Ningún artefacto queda tras la erradicación.

**Evidencia:** Verificación de erradicación.

### 5. Revisar y mejorar

Pasos:

- Realizar revisión posterior sin búsqueda de culpables.
- Asignar acciones con fecha y responsable.
- Actualizar el plan con las lecciones.

**Verificación:** Cada incidente tiene acciones asignadas.

**Evidencia:** Acta de revisión posterior.

### Criterios de aceptación

- Plan de respuesta con roles y suplentes.
- Evidencia preservada con cadena de custodia en cada incidente.
- Revisión posterior con acciones cerradas.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-036 · Respuesta a incidentes"]
  A0["Programa y preparación de respuesta a incidentes"]
  P --> A0
  A0_C["IR-01<br/>IR-02<br/>IR-08<br/>PL-02<br/>PM-14"]
  A0 --> A0_C
  A1["Detección, clasificación y triage"]
  P --> A1
  A1_C["IR-04<br/>IR-05<br/>SI-04<br/>AU-06<br/>CA-07"]
  A1 --> A1_C
  A2["Estrategias de contención"]
  P --> A2
  A2_C["IR-04<br/>SC-07<br/>AC-02<br/>AC-04<br/>SI-04"]
  A2 --> A2_C
  A3["Manejo de evidencia e investigación forense"]
  P --> A3
  A3_C["AU-09<br/>IR-04<br/>AU-02<br/>AU-03<br/>SI-04"]
  A3 --> A3_C
  A4["Comunicación y gestión de partes interesadas"]
  P --> A4
  A4_C["IR-06<br/>IR-07<br/>PM-14<br/>PL-04"]
  A4 --> A4_C
  A5["Erradicación y recuperación"]
  P --> A5
  A5_C["IR-04<br/>CP-10<br/>SI-07<br/>CM-02<br/>RA-05"]
  A5 --> A5_C
  A6["Revisión posterior al incidente y mejora continua"]
  P --> A6
  A6_C["IR-04<br/>IR-06<br/>CA-02<br/>PM-14<br/>AT-03"]
  A6 --> A6_C
  A7["Estructura y preparación del equipo de respuesta"]
  P --> A7
  A7_C["IR-02<br/>PS-01<br/>PS-07<br/>AT-03<br/>PM-14"]
  A7 --> A7_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-036/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
