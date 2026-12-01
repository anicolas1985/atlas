# SP-047 · Frameworks seguros para agentes de IA

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 25

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  AG["Agente"] --> RT["Registro de herramientas"]
  RT --> GR{"Guardrail de acción"}
  GR -->|permitida| EJ["Ejecución aislada"]
  GR -->|fuera de alcance| BL["Bloqueo y registro"]
  EJ --> LG["Registro de acciones"]
  EJ --> CO["Control de costo"]
  LG --> RV["Revisión periódica"]
```

## Arquitectura

Controles para agentes autónomos que llaman herramientas y actúan por sí mismos. La frontera es el conjunto de herramientas y permisos que el agente puede usar; todo lo demás queda fuera.

### Componentes

- Registro de herramientas con permisos explícitos.
- Guardrails que validan cada acción antes de ejecutarla.
- Aislamiento de la ejecución del agente.
- Control de costo y de alcance por tarea.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Herramientas explícitamente registradas; lo no registrado no existe para el agente | Un agente con acceso implícito a herramientas es imposible de auditar. |
| Guardrail antes de ejecutar, no después | Un registro posterior documenta el daño, no lo evita. |

### Alternativas evaluadas

#### Agente con acceso amplio y revisión posterior · descartada

**Pros:** Menor fricción de desarrollo..

**Contras:** El daño ocurre antes de la revisión..

**Motivo:** No es aceptable para acciones con efectos externos.

#### Agente sin herramientas, solo respuestas · evaluada

**Pros:** Riesgo mínimo..

**Contras:** Capacidad limitada..

**Motivo:** Válido para casos de solo consulta.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Lista de herramientas aprobadas por el área de seguridad.
- Entorno de ejecución aislado disponible.
- Política de costos y de alcance por tarea.

### 1. Registrar las herramientas

Pasos:

- Listar cada herramienta con su función y su permiso mínimo.
- Aprobar cada herramienta antes de habilitarla.
- Revisar el registro cada trimestre.

**Verificación:** Ninguna herramienta no registrada es alcanzable por el agente.

**Evidencia:** Registro de herramientas aprobadas.

### 2. Implementar guardrails

Pasos:

- Validar parámetros de cada llamada contra la política.
- Bloquear acciones fuera del alcance de la tarea.
- Requerir aprobación para acciones irreversibles.

**Verificación:** Una acción fuera de alcance queda bloqueada en pruebas.

**Evidencia:** Pruebas de guardrails.

### 3. Aislar la ejecución

Pasos:

- Ejecutar el agente en un entorno sin acceso a recursos no declarados.
- Limitar red, archivos y tiempo de ejecución.
- Destruir el entorno al terminar la tarea.

**Verificación:** El agente no puede acceder a recursos no declarados.

**Evidencia:** Prueba de aislamiento documentada.

### 4. Controlar costo y alcance

Pasos:

- Definir un presupuesto por tarea.
- Cortar la ejecución al alcanzar el límite.
- Registrar consumo por agente.

**Verificación:** Ninguna tarea supera el presupuesto sin aprobación.

**Evidencia:** Reporte de consumo y de cortes.

### 5. Auditar las acciones

Pasos:

- Registrar cada llamada con parámetros y resultado.
- Revisar muestras de acciones bloqueadas.
- Documentar incidentes de comportamiento inesperado.

**Verificación:** Cada acción tiene registro.

**Evidencia:** Muestra de registros revisada.

### Criterios de aceptación

- Registro de herramientas aprobado y vigente.
- Guardrails probados con acciones fuera de alcance.
- Aislamiento de ejecución verificado.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-047 · Frameworks seguros para agentes de IA"]
  A0["Aislamiento de ejecución de agentes y endurecimiento del entorno"]
  P --> A0
  A0_C["SC-07<br/>CM-07<br/>SC-39<br/>AC-06"]
  A0 --> A0_C
  A1["Gobierno de registro de herramientas y plugins"]
  P --> A1
  A1_C["CM-08<br/>CM-03<br/>SA-04<br/>SA-11<br/>AC-03"]
  A1 --> A1_C
  A2["Arquitectura de guardrails"]
  P --> A2
  A2_C["SI-10<br/>AC-04<br/>CM-02<br/>SC-07"]
  A2 --> A2_C
  A3["Seguridad del pipeline RAG y almacenes de datos"]
  P --> A3
  A3_C["SC-28<br/>AC-04<br/>SI-10<br/>CM-08"]
  A3 --> A3_C
  A4["Comunicación y confianza multiagente"]
  P --> A4
  A4_C["AC-04<br/>AC-05<br/>IA-04<br/>AU-03"]
  A4 --> A4_C
  A5["Gobierno de costos, recursos y autonomía"]
  P --> A5
  A5_C["AC-06<br/>AU-02<br/>PM-09<br/>CA-07"]
  A5 --> A5_C
  A6["Gestión del ciclo de vida y despliegue de agentes"]
  P --> A6
  A6_C["CM-03<br/>CM-04<br/>SA-11<br/>RA-03<br/>CM-02"]
  A6 --> A6_C
  A7["Respuesta a incidentes y contención de fallos de agentes"]
  P --> A7
  A7_C["IR-04<br/>IR-06<br/>IR-01<br/>SI-04"]
  A7 --> A7_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-047/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
