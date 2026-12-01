# SP-042 · Gestión de riesgos de terceros

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 20

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  PV["Proveedor"] --> CL["Clasificación por criticidad"]
  CL --> EV["Evaluación proporcional"]
  EV --> CT["Contrato con cláusulas"]
  CT --> MO["Monitoreo continuo"]
  MO --> RE["Reevaluación"]
  MO --> IN["Incidente del proveedor"]
  IN --> NO["Notificación y respuesta"]
  CT --> SA["Plan de salida"]
  SA --> DV["Devolución o borrado de datos"]
```

## Arquitectura

Un proceso de tres etapas: clasificar el proveedor por criticidad, evaluarlo antes de contratar y monitorearlo durante la relación. La frontera es el acceso del proveedor a datos y sistemas.

### Componentes

- Clasificación por criticidad y tipo de dato que toca.
- Evaluación previa proporcional a la criticidad.
- Cláusulas de seguridad, notificación de incidentes y derecho de auditoría.
- Plan de salida y devolución o borrado de datos al terminar.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Evaluación proporcional a la criticidad | Evaluar igual a un proveedor de nómina y a uno de datos de clientes no tiene sentido. |
| Cláusulas tipo en el proceso de compras | Negociar cada cláusula desde cero demora y genera excepciones. |
| Plan de salida obligatorio para proveedores críticos | Si no hay salida, la dependencia se vuelve un riesgo estratégico. |

### Alternativas evaluadas

#### Evaluación igual para todos · descartada

**Pros:** Simple de aplicar..

**Contras:** Costo y tiempo desproporcionados.; Sobre-evaluación de proveedores de bajo riesgo..

**Motivo:** Consume la capacidad del equipo sin mejorar el riesgo real.

#### Cuestionario anual como única evidencia · descartada

**Pros:** Bajo costo..

**Contras:** Es una foto estática.; No detecta cambios entre evaluaciones..

**Motivo:** No refleja el riesgo vigente.

#### Certificaciones del proveedor como única evidencia · evaluada

**Pros:** Verificable de forma externa..

**Contras:** No cubre el alcance específico del servicio..

**Motivo:** Se acepta como complemento, no como reemplazo de la evaluación.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Inventario de proveedores con servicio y tipo de dato.
- Criterio de criticidad aprobado.
- Modelo de cláusulas de seguridad redactado con el área legal.

### 1. Clasificar por criticidad

Pasos:

- Asignar un nivel de criticidad según el dato al que accede y el impacto de una interrupción.
- Identificar el dueño interno de cada proveedor.
- Registrar la clasificación en el inventario.

**Verificación:** Todo proveedor tiene nivel de criticidad y dueño interno.

**Evidencia:** Inventario de proveedores clasificado.

### 2. Evaluar antes de contratar

Pasos:

- Aplicar el cuestionario de seguridad proporcional al nivel de criticidad.
- Solicitar evidencia: certificaciones, informes de prueba o auditorías del proveedor.
- Registrar hallazgos y decidir: aprobar, aprobar con condiciones o rechazar.

**Verificación:** Ningún proveedor crítico se aprueba sin evidencia verificada.

**Evidencia:** Evaluación firmada y decisión registrada.

### 3. Negociar cláusulas

Pasos:

- Incluir obligación de notificar incidentes en un plazo definido.
- Incluir derecho de auditoría o de revisión de evidencia.
- Incluir subcontratación con aprobación previa y responsabilidad del proveedor.
- Incluir la devolución o borrado de datos al terminar.

**Verificación:** El contrato contiene las cláusulas obligatorias del modelo.

**Evidencia:** Contrato con cláusulas verificadas por el área legal.

### 4. Monitorear durante la relación

Pasos:

- Recibir y revisar evidencia periódica según la criticidad.
- Verificar el estado de los incidentes notificados por el proveedor.
- Registrar cualquier cambio de servicio o de subcontratistas.

**Verificación:** La evidencia periódica llega en el plazo acordado.

**Evidencia:** Registro de evidencia recibida y revisiones.

### 5. Reevaluar

Pasos:

- Reevaluar proveedores críticos anualmente y los de riesgo medio cada dos años.
- Reevaluar ante incidente, cambio de servicio o cambio de dueño del proveedor.
- Actualizar la clasificación si cambia el alcance.

**Verificación:** Ningún proveedor crítico supera el plazo de reevaluación.

**Evidencia:** Calendario de reevaluaciones cumplido.

### 6. Preparar la salida

Pasos:

- Documentar el plan de salida para cada proveedor crítico.
- Verificar la capacidad de recuperar los datos en formato utilizable.
- Probar el plan al menos una vez por ciclo en un caso simulado.

**Verificación:** El plan de salida se ha probado en el último ciclo.

**Evidencia:** Plan de salida y acta de prueba.

### Criterios de aceptación

- 100% de proveedores clasificados y con dueño.
- Cláusulas obligatorias en los contratos de proveedores críticos.
- Plan de salida probado para cada proveedor crítico.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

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
