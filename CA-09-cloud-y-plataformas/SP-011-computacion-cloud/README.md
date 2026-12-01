# SP-011 · Computación cloud

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 49

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  ID["Identidad federada"] --> RL["Acceso por rol"]
  RL --> IC["Infraestructura como código"]
  IC --> RV["Revisión y aprobación"]
  RV --> CL["Recursos en cloud"]
  CL --> MO["Monitoreo de configuración"]
  MO --> DR["Detección de desvíos"]
  DR --> IC
```

## Arquitectura

Modelo de responsabilidad compartida para servicios en cloud. La frontera está en la matriz de responsabilidad: qué asume el proveedor y qué asume la organización.

### Componentes

- Matriz de responsabilidad compartida por servicio.
- Identidad federada y acceso por rol.
- Infraestructura como código con revisión.
- Monitoreo continuo de la configuración.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Infraestructura declarada como código | Los cambios quedan revisados y versionados; la consola no es la fuente de verdad. |
| Identidad federada desde el proveedor de identidad corporativo | Evita cuentas locales sin dueño en cada cuenta cloud. |

### Alternativas evaluadas

#### Administración por consola sin código · descartada

**Pros:** Rápida para cambios puntuales..

**Contras:** Sin trazabilidad.; Deriva entre ambientes..

**Motivo:** No permite auditar ni reproducir el estado.

#### Cuentas locales por cuenta cloud · descartada

**Pros:** Independiente del proveedor de identidad..

**Contras:** Cuentas sin baja.; Múltiples credenciales por persona..

**Motivo:** Multiplica el riesgo de cuentas huérfanas.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Matriz de responsabilidad del proveedor aprobada.
- Proveedor de identidad corporativo integrado.
- Repositorio de infraestructura como código.

### 1. Definir la matriz de responsabilidad

Pasos:

- Listar cada servicio cloud en uso.
- Asignar responsabilidad por control: proveedor, organización o compartida.
- Aprobar la matriz con el área de riesgo.

**Verificación:** Cada servicio en uso tiene su responsabilidad asignada.

**Evidencia:** Matriz de responsabilidad aprobada.

### 2. Federar la identidad

Pasos:

- Integrar el proveedor cloud con el proveedor de identidad corporativo.
- Asignar roles por función, no por persona.
- Deshabilitar cuentas locales de administración.

**Verificación:** No existen cuentas locales activas en la plataforma.

**Evidencia:** Listado de cuentas y roles.

### 3. Declarar la infraestructura como código

Pasos:

- Versionar cada recurso en el repositorio.
- Revisar cada cambio antes de aplicarlo.
- Bloquear cambios manuales fuera del pipeline.

**Verificación:** Ningún recurso productivo se modifica fuera del pipeline.

**Evidencia:** Historial de cambios y aprobaciones.

### 4. Monitorear la configuración

Pasos:

- Activar el monitoreo de configuración del proveedor.
- Enviar alertas de desvío a la operación.
- Corregir o registrar cada desvío.

**Verificación:** Cada desvío genera alerta y tiene tratamiento.

**Evidencia:** Registro de alertas y tratamiento.

### 5. Revisar la responsabilidad compartida

Pasos:

- Revisar la matriz cada vez que cambia un servicio.
- Verificar que los controles asignados a la organización existen.
- Documentar las brechas.

**Verificación:** La matriz refleja los servicios en uso.

**Evidencia:** Acta de revisión de la matriz.

### Criterios de aceptación

- Matriz de responsabilidad aprobada y vigente.
- Recursos productivos gestionados solo por pipeline.
- Ninguna cuenta local activa de administración.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-011 · Computación cloud"]
  A0["Control de acceso y federación de identidad"]
  P --> A0
  A0_C["AC-01<br/>AC-02<br/>AC-03<br/>AC-04<br/>AC-13"]
  A0 --> A0_C
  A1["Concientización en seguridad cloud"]
  P --> A1
  A1_C["AT-01<br/>AT-02<br/>AT-03"]
  A1 --> A1_C
  A2["Monitoreo y evaluación continuos"]
  P --> A2
  A2_C["CA-01<br/>CA-02<br/>CA-03<br/>CA-04<br/>CA-06<br/>CA-07<br/>AU-06"]
  A2 --> A2_C
  A3["Gestión de configuración e infraestructura como código"]
  P --> A3
  A3_C["CM-01<br/>CM-02<br/>CM-03<br/>CM-04<br/>CM-05"]
  A3 --> A3_C
  A4["Identidad y autenticación"]
  P --> A4
  A4_C["IA-01<br/>IA-02<br/>IA-03<br/>IA-05"]
  A4 --> A4_C
  A5["Gestión de proveedores y servicios externos"]
  P --> A5
  A5_C["SA-01<br/>SA-02<br/>SA-03<br/>SA-04<br/>SA-05<br/>SA-09<br/>SA-10<br/>SA-11<br/>PS-06<br/>PS-07"]
  A5 --> A5_C
  A6["Protección de comunicaciones y datos"]
  P --> A6
  A6_C["SC-01<br/>SC-02<br/>SC-03<br/>SC-04<br/>SC-05<br/>SC-06<br/>SC-07<br/>SC-08<br/>SC-09<br/>SC-11<br/>SC-12<br/>SC-18<br/>SI-02<br/>SI-03<br/>SI-04"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-011/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
