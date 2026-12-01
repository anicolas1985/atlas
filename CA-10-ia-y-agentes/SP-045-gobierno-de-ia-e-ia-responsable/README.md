# SP-045 · Gobierno de IA e IA responsable

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 32

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  DT["Datos de entrenamiento con origen"] --> EV["Evaluación de impacto"]
  EV --> DP["Despliegue aprobado"]
  DP --> DE["Decisión del sistema"]
  DE --> SU{"Supervisión humana"}
  SU -->|anula| CO["Corrección"]
  SU -->|aprueba| RE["Resultado registrado"]
  RE --> MN["Monitoreo de desempeño"]
  MN --> EV
```

## Arquitectura

Gobierno de los sistemas de IA: datos de entrenamiento, transparencia, supervisión humana y evaluación de impacto. La frontera es la decisión que el sistema toma sobre personas.

### Componentes

- Registro de datos de entrenamiento y su origen.
- Evaluación de impacto antes del despliegue.
- Mecanismo de supervisión humana con capacidad de anulación.
- Monitoreo de desempeño y sesgo.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Evaluación de impacto obligatoria antes de desplegar | Un modelo que decide sobre personas sin evaluación previa no puede justificarse ante un auditor. |
| Supervisión humana con capacidad de anulación en decisiones de alto impacto | La explicación no alcanza si nadie puede revertir la decisión. |

### Alternativas evaluadas

#### Desplegar y evaluar después · descartada

**Pros:** Entrega más rápida..

**Contras:** El daño ocurre antes de la evaluación..

**Motivo:** La evaluación posterior no evita el daño.

#### Supervisión solo por muestreo mensual · evaluada

**Pros:** Costo bajo..

**Contras:** Decisiones de alto impacto sin revisión..

**Motivo:** Válida solo para decisiones de bajo impacto.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Política de uso de IA aprobada por la dirección.
- Inventario de sistemas de IA en uso.
- Responsable de gobierno de IA designado.

### 1. Inventariar los sistemas de IA

Pasos:

- Listar cada sistema, su propósito y las personas afectadas.
- Clasificar el impacto de cada uno.
- Asignar un responsable por sistema.

**Verificación:** Todo sistema de IA en uso figura en el inventario.

**Evidencia:** Inventario de sistemas clasificado.

### 2. Documentar los datos de entrenamiento

Pasos:

- Registrar origen, licencia y consentimiento de los datos.
- Verificar representatividad y sesgos conocidos.
- Guardar la versión de los datos usada.

**Verificación:** Cada conjunto de datos tiene origen y licencia documentados.

**Evidencia:** Registro de datos de entrenamiento.

### 3. Evaluar el impacto

Pasos:

- Identificar daños posibles por grupo afectado.
- Definir métricas de equidad y de error aceptable.
- Aprobar o rechazar el despliegue con el responsable.

**Verificación:** Ninguna evaluación de alto impacto queda sin aprobación.

**Evidencia:** Evaluación de impacto firmada.

### 4. Establecer la supervisión humana

Pasos:

- Definir qué decisiones requieren revisión humana.
- Asegurar que el revisor puede anular la decisión.
- Registrar cada anulación y su motivo.

**Verificación:** Cada decisión de alto impacto tiene revisión registrada.

**Evidencia:** Registro de revisiones y anulaciones.

### 5. Monitorear el desempeño

Pasos:

- Medir error y sesgo en producción con frecuencia definida.
- Activar revisión si una métrica sale de rango.
- Reevaluar ante cambios del modelo o de datos.

**Verificación:** Una métrica fuera de rango dispara revisión.

**Evidencia:** Reportes de desempeño y acciones.

### Criterios de aceptación

- Inventario de sistemas de IA completo y clasificado.
- Evaluación de impacto aprobada para cada sistema de alto impacto.
- Supervisión humana con anulación probada.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-045 · Gobierno de IA e IA responsable"]
  A0["Establecimiento del sistema de gestión de IA"]
  P --> A0
  A0_C["PM-09<br/>PM-28<br/>PM-14<br/>PL-02"]
  A0 --> A0_C
  A1["Gobierno de datos de entrenamiento"]
  P --> A1
  A1_C["SI-10<br/>PM-25<br/>PT-02<br/>PT-04<br/>SA-03"]
  A1 --> A1_C
  A2["Gestión del ciclo de vida del modelo"]
  P --> A2
  A2_C["SA-11<br/>SA-08<br/>SA-10<br/>CM-02<br/>CM-03<br/>CM-04"]
  A2 --> A2_C
  A3["Transparencia y explicabilidad"]
  P --> A3
  A3_C["PT-05<br/>PT-03<br/>AU-02<br/>AU-03"]
  A3 --> A3_C
  A4["Evaluación de riesgo e impacto de IA"]
  P --> A4
  A4_C["RA-03<br/>RA-07<br/>RA-08<br/>RA-09"]
  A4 --> A4_C
  A5["Supervisión humana y anulación"]
  P --> A5
  A5_C["AC-05<br/>PS-06<br/>AT-02<br/>AT-03<br/>AC-06"]
  A5 --> A5_C
  A6["Monitoreo de IA responsable"]
  P --> A6
  A6_C["CA-07<br/>SI-04<br/>AU-06<br/>CA-02"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-045/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
