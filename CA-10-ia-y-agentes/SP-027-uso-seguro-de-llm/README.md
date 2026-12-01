# SP-027 · Uso seguro de LLM

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 17

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  US["Usuario"] --> FI["Filtro de entrada por clasificación"]
  FI --> MO["Modelo de lenguaje"]
  MO --> VS["Validación de salida"]
  VS --> AC["Acción controlada"]
  FI --> RG["Registro de interacciones"]
  VS --> RG
  AC -.->|requiere aprobación| HU["Revisión humana"]
```

## Arquitectura

Uso de modelos de lenguaje en productos y procesos. La frontera está en lo que entra al modelo y en lo que el sistema hace con su salida; el prompt no es una frontera de seguridad.

### Componentes

- Filtro de datos de entrada según clasificación.
- Modelo y proveedor con residencia de datos definida.
- Validación de salidas antes de usarlas.
- Registro de interacciones para auditoría.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Ningún dato clasificado como confidencial entra al modelo sin aprobación | Los proveedores de modelos pueden retener o usar los datos según el contrato. |
| Las salidas se validan antes de ejecutar cualquier acción | La salida del modelo no es confiable y no debe ejecutar acciones sin control. |

### Alternativas evaluadas

#### Confiar en el prompt de sistema como control · descartada

**Pros:** Sin desarrollo adicional..

**Contras:** Se puede evadir con instrucciones en el contenido..

**Motivo:** El prompt no es una frontera de seguridad.

#### Modelo local sin proveedor externo · evaluada

**Pros:** Control total de los datos..

**Contras:** Costo de infraestructura y capacidades más limitadas..

**Motivo:** Se evalúa para datos de mayor sensibilidad.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Clasificación de datos vigente.
- Contrato con el proveedor del modelo revisado por el área legal.
- Registro central de eventos disponible.

### 1. Clasificar los datos de entrada

Pasos:

- Definir qué clasificaciones pueden entrar al modelo.
- Implementar un filtro que bloquee datos fuera de política.
- Probar el filtro con casos de datos sensibles.

**Verificación:** Ningún dato de clasificación restringida llega al modelo en pruebas.

**Evidencia:** Resultados de pruebas del filtro.

### 2. Evaluar el proveedor del modelo

Pasos:

- Revisar residencia de datos, retención y uso para entrenamiento.
- Documentar el resultado en el registro de riesgo.
- Definir qué se puede enviar a cada proveedor.

**Verificación:** El contrato cubre retención y uso de datos.

**Evidencia:** Evaluación del proveedor firmada.

### 3. Validar las salidas

Pasos:

- Verificar formato y contenido antes de usar la salida.
- Bloquear salidas que contengan datos sensibles.
- Requerir aprobación humana para acciones irreversibles.

**Verificación:** Una salida fuera de formato no llega a la acción.

**Evidencia:** Pruebas de validación de salida.

### 4. Proteger el prompt de sistema

Pasos:

- Separar instrucciones del sistema y contenido del usuario.
- Probar intentos de extracción del prompt.
- Registrar los intentos detectados.

**Verificación:** Los intentos de extracción no revelan instrucciones internas.

**Evidencia:** Resultado de pruebas de extracción.

### 5. Auditar las interacciones

Pasos:

- Registrar entrada, salida y decisión de cada interacción relevante.
- Revisar muestras periódicamente.
- Documentar incidentes de uso indebido.

**Verificación:** Cada interacción relevante tiene registro.

**Evidencia:** Muestra de registros revisada.

### Criterios de aceptación

- Filtro de entrada probado con datos sensibles.
- Validación de salida activa para toda acción.
- Evaluación del proveedor del modelo vigente.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-027 · Uso seguro de LLM"]
  A0["Clasificación de datos en contextos de LLM"]
  P --> A0
  A0_C["AC-04<br/>PT-02<br/>PT-03<br/>SC-04"]
  A0 --> A0_C
  A1["Seguridad de prompts"]
  P --> A1
  A1_C["SI-10<br/>SI-03<br/>SC-07"]
  A1 --> A1_C
  A2["Jailbreaking y evasión de funciones de seguridad"]
  P --> A2
  A2_C["SI-10<br/>AC-03<br/>SA-11"]
  A2 --> A2_C
  A3["Validación de salidas y riesgo de alucinación"]
  P --> A3
  A3_C["SI-10<br/>CA-07<br/>SA-11"]
  A3 --> A3_C
  A4["Seguridad del proveedor y residencia de datos"]
  P --> A4
  A4_C["SA-09<br/>SA-04<br/>PT-02"]
  A4 --> A4_C
  A5["Ataques de inferencia de privacidad en modelos ajustados"]
  P --> A5
  A5_C["PT-02<br/>PT-03<br/>RA-08"]
  A5 --> A5_C
  A6["Extracción de modelos y protección del prompt de sistema"]
  P --> A6
  A6_C["SR-02<br/>SA-09<br/>AU-02"]
  A6 --> A6_C
  A7["Auditoría de interacciones con LLM"]
  P --> A7
  A7_C["AU-02<br/>AU-03<br/>AU-06<br/>CA-07"]
  A7 --> A7_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-027/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
