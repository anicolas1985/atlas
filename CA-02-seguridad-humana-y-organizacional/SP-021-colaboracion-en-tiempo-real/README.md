# SP-021 · Colaboración en tiempo real

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 19

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  UI["Usuario interno"] --> PL["Plataforma de colaboración"]
  EX["Invitado externo"] --> AP{"Aprobación y vencimiento"}
  AP --> PL
  PL --> PO["Política por clasificación"]
  PO --> DL["Prevención de fuga"]
  PL --> RT["Retención y eliminación"]
  PL --> AU["Registro de auditoría"]
  AU --> AL["Alertas por compartición masiva"]
```

## Arquitectura

Plataformas de colaboración con invitados externos, acceso condicionado y retención definida. La frontera es la sesión o el espacio compartido con alguien de afuera.

### Componentes

- Invitados externos con aprobación y vencimiento.
- Controles de compartir pantalla, grabar y descargar según la clasificación.
- Retención y eliminación de conversaciones y archivos definidas.
- Monitoreo de accesos anómalos y de compartición externa.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Invitados externos con aprobación y vencimiento | Un invitado olvidado es una cuenta activa sin dueño. |
| Permisos por clasificación de la información | Compartir pantalla no tiene el mismo riesgo que compartir una base de datos. |
| Retención y eliminación definidas | Sin plazo, las conversaciones acumulan información que nadie revisa. |

### Alternativas evaluadas

#### Bloquear plataformas no corporativas · descartada

**Pros:** Control total del canal..

**Contras:** Empuja el uso a canales sin control.; Afecta la productividad..

**Motivo:** Genera shadow IT y no reduce el riesgo.

#### Invitados sin control · descartada

**Pros:** Sin fricción..

**Contras:** Acceso externo sin dueño..

**Motivo:** No es aceptable para información sensible.

#### DLP solo en correo · descartada

**Pros:** Ya existe en muchas organizaciones..

**Contras:** No cubre chat ni videoconferencia..

**Motivo:** Deja fuera el canal que más se usa.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Plataformas de colaboración definidas y aprobadas.
- Clasificación de la información vigente.
- Proceso de aprobación para invitados externos.

### 1. Configurar invitados externos

Pasos:

- Permitir invitados solo con aprobación de un responsable interno.
- Definir un vencimiento máximo por invitación.
- Limitar el acceso del invitado a los espacios aprobados.

**Verificación:** Ningún invitado tiene acceso sin vencimiento vigente.

**Evidencia:** Listado de invitados con aprobador y fecha de vencimiento.

### 2. Definir la matriz de permisos

Pasos:

- Asociar cada clasificación de información a un conjunto de permisos.
- Restringir compartir pantalla, grabar y descargar según la clasificación.
- Deshabilitar la compartición pública de enlaces para información confidencial.

**Verificación:** La configuración coincide con la matriz aprobada.

**Evidencia:** Matriz de permisos y captura de la configuración aplicada.

### 3. Configurar retención y eliminación

Pasos:

- Definir el plazo de retención por tipo de conversación y de archivo.
- Configurar la eliminación automática al vencer el plazo.
- Excluir de la eliminación automática lo que tenga retención legal.

**Verificación:** Ningún archivo supera el plazo sin excepción aprobada.

**Evidencia:** Configuración de retención y registro de eliminaciones.

### 4. Activar el monitoreo

Pasos:

- Enviar los eventos de la plataforma al registro central.
- Configurar alertas por compartición masiva o hacia dominios externos.
- Revisar las alertas diariamente en la primera etapa.

**Verificación:** Una compartición masiva genera alerta en menos de una hora.

**Evidencia:** Prueba de alerta y registro de alertas atendidas.

### 5. Formar a los usuarios

Pasos:

- Explicar qué información puede compartirse y con quién.
- Mostrar cómo verificar un invitado.
- Registrar la formación por usuario.

**Verificación:** Cada usuario con acceso a invitados tiene formación registrada.

**Evidencia:** Registro de formación por usuario.

### 6. Revisar accesos

Pasos:

- Revisar mensualmente los invitados vigentes.
- Dar de baja a los invitados vencidos o sin uso.
- Revisar la configuración frente a cambios de la plataforma.

**Verificación:** No hay invitados vencidos activos.

**Evidencia:** Revisión mensual firmada.

### Criterios de aceptación

- Invitados con aprobación y vencimiento en el 100% de los casos.
- Matriz de permisos aplicada y verificada.
- Retención configurada y probada.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-021 · Colaboración en tiempo real"]
  A0["Gestión de cuentas y gobierno de acceso"]
  P --> A0
  A0_C["AC-02<br/>IA-04"]
  A0 --> A0_C
  A1["Acceso remoto y controles de sistemas externos"]
  P --> A1
  A1_C["AC-17<br/>AC-20<br/>CA-03"]
  A1 --> A1_C
  A2["Autenticación y verificación de identidad"]
  P --> A2
  A2_C["IA-02<br/>IA-04"]
  A2 --> A2_C
  A3["Trazas de auditoría y monitoreo"]
  P --> A3
  A3_C["AU-02<br/>AU-06<br/>AU-09"]
  A3 --> A3_C
  A4["Configuración y gestión de cambios"]
  P --> A4
  A4_C["CM-03<br/>CP-09"]
  A4 --> A4_C
  A5["Vulnerabilidades y gestión de riesgo"]
  P --> A5
  A5_C["RA-03<br/>RA-05<br/>CA-02"]
  A5 --> A5_C
  A6["Gestión de incidentes y concientización"]
  P --> A6
  A6_C["IR-04<br/>IR-07<br/>AT-02<br/>AT-03<br/>SI-11"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-021/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
