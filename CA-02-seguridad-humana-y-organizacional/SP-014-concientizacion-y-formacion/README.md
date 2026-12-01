# SP-014 · Concientización y formación

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 15

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  AL["Alta de personal"] --> PR["Plan de formación por rol"]
  PR --> FO["Formación práctica"]
  FO --> SI["Simulacros"]
  SI --> ME["Métricas de comportamiento"]
  ME --> PR
  RE["Canal de reporte"] --> EQ["Equipo de respuesta"]
  FO --> RE
```

## Arquitectura

Un programa con contenido por rol, ciclo de vida del personal y un canal de reporte simple. La frontera es el personal, propio o de terceros, que tiene acceso.

### Componentes

- Contenido por rol, con prácticas concretas, no un curso genérico.
- Alta, cambio de puesto y baja del personal con controles de acceso acordes.
- Personal de terceros con las mismas obligaciones.
- Canal de reporte sin castigo por reportar.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Contenido por rol con casos del negocio | Un curso genérico no cambia la conducta de quien tiene privilegios. |
| Formación ligada al alta, cambio y baja | Los cambios de puesto son el momento de mayor riesgo de acceso indebido. |
| Canal de reporte sin castigo | Si reportar cuesta, la gente no reporta. |

### Alternativas evaluadas

#### Curso anual genérico · descartada

**Pros:** Fácil de administrar..

**Contras:** Efecto bajo y medible.; No cambia comportamientos..

**Motivo:** No produce cambios de conducta medibles.

#### Simulacros de phishing como única medida · evaluada

**Pros:** Medición concreta..

**Contras:** Enseña a reconocer solo un tipo de engaño.; Puede generar desconfianza..

**Motivo:** Útil como complemento, no como única medida.

#### Recompensas por reportar · evaluada

**Pros:** Incentiva el reporte..

**Contras:** Puede incentivar falsos reportes..

**Motivo:** No se adoptó por ahora; se revisa con datos de reportes.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Inventario de roles con su nivel de privilegio.
- Integración del alta y baja de personal con el área de RRHH.
- Canal de reporte definido (formulario, correo o herramienta).

### 1. Diseñar el contenido por rol

Pasos:

- Agrupar a las personas por rol y por nivel de acceso.
- Escribir casos concretos del negocio para cada grupo.
- Definir qué debe saber cada grupo, en términos de acción.

**Verificación:** Cada rol tiene al menos un caso práctico de su trabajo.

**Evidencia:** Plan de contenido por rol aprobado.

### 2. Integrar con el ciclo de personal

Pasos:

- Incluir la formación en el alta del personal, con plazo de finalización.
- Requerir formación nueva ante cambio de puesto.
- Vincular la baja con la revocación de accesos y la devolución de equipos.

**Verificación:** Ninguna persona con acceso privilegiado queda sin formación vigente.

**Evidencia:** Reporte de formación completada por persona y rol.

### 3. Ejecutar la formación

Pasos:

- Dar la formación en formatos cortos y repetidos, no en un solo evento anual.
- Incluir ejercicios prácticos sobre el sistema de trabajo real.
- Registrar asistencia y resultados de cada ejercicio.

**Verificación:** Cada ejercicio tiene resultado registrado.

**Evidencia:** Registro de formación y resultados de ejercicios.

### 4. Simular y medir

Pasos:

- Diseñar simulacros de phishing y de ingeniería social por rol.
- Medir el reporte correcto, no solo el clic.
- Dar retroalimentación inmediata a cada persona.

**Verificación:** La tasa de reporte correcto sube entre ciclos.

**Evidencia:** Métricas de simulacros por rol y tendencia.

### 5. Operar el canal de reporte

Pasos:

- Confirmar al reportante la recepción en un plazo corto.
- Clasificar el reporte y derivarlo al equipo de respuesta.
- Garantizar que no hay represalias y documentarlo en la política.

**Verificación:** Todo reporte recibe confirmación y clasificación.

**Evidencia:** Registro de reportes con tiempos de respuesta.

### 6. Revisar y ajustar

Pasos:

- Cada trimestre, comparar métricas con incidentes reales.
- Ajustar el contenido por rol según los incidentes.
- Documentar los cambios en el plan.

**Verificación:** El plan se actualiza con cada incidente relevante.

**Evidencia:** Plan de formación versionado.

### Criterios de aceptación

- Formación vigente para todo el personal con acceso privilegiado.
- Canal de reporte operativo con confirmación en plazo.
- Revisión trimestral de métricas realizada.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-014 · Concientización y formación"]
  A0["Programa de concientización de seguridad"]
  P --> A0
  A0_C["AT-01<br/>AT-02"]
  A0 --> A0_C
  A1["Formación de seguridad por rol"]
  P --> A1
  A1_C["AT-03<br/>PS-02<br/>AT-04"]
  A1 --> A1_C
  A2["Ciclo de vida de seguridad del personal"]
  P --> A2
  A2_C["PS-03<br/>PS-04<br/>PS-05<br/>PS-06"]
  A2 --> A2_C
  A3["Personal de terceros"]
  P --> A3
  A3_C["PS-07<br/>PS-08"]
  A3 --> A3_C
  A4["Cultura de reporte de incidentes"]
  P --> A4
  A4_C["IR-02<br/>PL-04"]
  A4 --> A4_C
  A5["Concientización en continuidad"]
  P --> A5
  A5_C["CP-03"]
  A5 --> A5_C
  A6["Diseño del programa basado en riesgo"]
  P --> A6
  A6_C["RA-03"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-014/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
