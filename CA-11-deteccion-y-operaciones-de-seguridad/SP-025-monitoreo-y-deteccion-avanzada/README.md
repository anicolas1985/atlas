# SP-025 · Monitoreo y detección avanzada

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 27

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  EN["Endpoints"] --> SI["SIEM"]
  RD["Red"] --> SI
  ID["Identidad"] --> SI
  AP["Aplicaciones"] --> SI
  SI --> RG["Reglas de detección versionadas"]
  RG --> AL["Alerta"]
  AL --> RS["Respuesta a incidentes"]
  RS --> PR["Prueba de detección"]
  PR --> RG
```

## Arquitectura

Detección avanzada de actividad adversaria dentro del entorno, asumiendo que la prevención falló. La frontera es la cobertura de fuentes de eventos y la capacidad de correlacionarlas.

### Componentes

- Fuentes de eventos de endpoints, red, identidad y aplicaciones.
- SIEM con reglas de detección versionadas.
- Monitoreo de cambios de configuración.
- Integración con el proceso de respuesta.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Reglas de detección versionadas y probadas | Una regla sin prueba puede dejar de funcionar sin que nadie lo note. |
| Cobertura de fuentes medida y publicada | Una fuente conectada no implica detección si el evento no llega. |

### Alternativas evaluadas

#### SIEM sin reglas propias, solo reglas del proveedor · descartada

**Pros:** Activación rápida..

**Contras:** Sin control sobre lo que se detecta..

**Motivo:** La cobertura depende de decisiones que no controlamos.

#### Detección solo por firmas · descartada

**Pros:** Bajo falso positivo en amenazas conocidas..

**Contras:** No detecta comportamientos nuevos..

**Motivo:** Insuficiente frente a técnicas sin firma.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Inventario de fuentes de eventos.
- SIEM operativo con retención definida.
- Equipo de operación con turnos definidos.

### 1. Conectar las fuentes

Pasos:

- Incorporar endpoints, red, identidad y aplicaciones en prioridad.
- Verificar que cada evento llega con su marca de tiempo correcta.
- Medir la cobertura por tipo de fuente.

**Verificación:** Cada fuente prioritaria envía eventos con hora correcta.

**Evidencia:** Cobertura de fuentes medida.

### 2. Escribir y versionar reglas

Pasos:

- Diseñar reglas por técnica de ataque.
- Versionar cada regla en el repositorio.
- Documentar el propósito y el falso positivo esperado.

**Verificación:** Cada regla tiene propósito documentado y versión.

**Evidencia:** Repositorio de reglas.

### 3. Probar la detección

Pasos:

- Simular técnicas con pruebas controladas.
- Verificar que la alerta se genera.
- Registrar el resultado por regla.

**Verificación:** Cada regla crítica se dispara en la prueba.

**Evidencia:** Resultados de pruebas de detección.

### 4. Monitorear cambios

Pasos:

- Detectar cambios de configuración fuera de la línea base.
- Alertar sobre desvíos de identidad.
- Revisar las alertas diariamente.

**Verificación:** Un cambio fuera de línea base genera alerta.

**Evidencia:** Registro de alertas atendidas.

### 5. Integrar con respuesta

Pasos:

- Derivar cada alerta válida al proceso de incidentes.
- Medir el tiempo entre detección y triage.
- Revisar falsos positivos cada mes.

**Verificación:** Toda alerta válida llega a respuesta.

**Evidencia:** Métricas de tiempo de detección.

### Criterios de aceptación

- Cobertura de fuentes prioritarias verificada.
- Reglas críticas probadas en el último ciclo.
- Alertas válidas derivadas a respuesta.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-025 · Monitoreo y detección avanzada"]
  A0["Monitoreo de eventos de seguridad y SIEM"]
  P --> A0
  A0_C["AU-02<br/>AU-06<br/>SI-04"]
  A0 --> A0_C
  A1["Línea base de configuración y detección de desvíos"]
  P --> A1
  A1_C["CM-01<br/>CM-02<br/>CM-03<br/>CM-05<br/>CM-06"]
  A1 --> A1_C
  A2["Inteligencia de vulnerabilidades y de riesgo"]
  P --> A2
  A2_C["RA-01<br/>RA-02<br/>RA-03<br/>RA-05"]
  A2 --> A2_C
  A3["Monitoreo de accesos e identidades"]
  P --> A3
  A3_C["AC-02<br/>AC-04<br/>AC-17<br/>AC-18<br/>AC-20"]
  A3 --> A3_C
  A4["Integración con respuesta a incidentes"]
  P --> A4
  A4_C["IR-01<br/>IR-03<br/>IR-05"]
  A4 --> A4_C
  A5["Integridad de software e información"]
  P --> A5
  A5_C["SI-03<br/>SI-06<br/>SI-07"]
  A5 --> A5_C
  A6["Arquitectura del sistema y prácticas de desarrollo seguro"]
  P --> A6
  A6_C["SA-03<br/>SA-06<br/>SA-07<br/>SA-08"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-025/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
