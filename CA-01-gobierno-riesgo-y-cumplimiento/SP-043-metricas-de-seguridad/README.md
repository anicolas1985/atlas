# SP-043 · Métricas de seguridad

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 19

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  F1["SIEM"] --> PI["Pipeline de datos"]
  F2["Vulnerabilidades"] --> PI
  F3["Incidentes"] --> PI
  F4["RRHH y formación"] --> PI
  PI --> CM["Catálogo de métricas con dueño"]
  CM --> TD["Tablero para la dirección"]
  CM --> TT["Tablero técnico"]
  TD --> DC["Decisión y acción"]
  TT --> DC
  DC --> RV["Revisión: ¿cambió algo?"]
  RV --> CM
```

## Arquitectura

Un catálogo de métricas con definición, fuente y frecuencia, y un tablero por audiencia. La frontera es el dato: cada métrica tiene un origen auditable y un dueño.

### Componentes

- Catálogo de métricas con definición, fuente, frecuencia y dueño.
- Un tablero para la dirección y otro para el equipo técnico.
- Revisión periódica de las métricas que dejan de cambiar decisiones.
- Comparación con la industria solo cuando la definición es la misma.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Cada métrica con dueño, fuente y acción asociada | Una métrica sin acción asociada es decoración. |
| Dos tableros según audiencia | La dirección y el equipo técnico necesitan datos distintos. |
| Revisión periódica de qué métricas cambian decisiones | Las métricas que dejan de influir se reemplazan. |

### Alternativas evaluadas

#### Planilla mensual manual · descartada

**Pros:** Simple y rápida al inicio..

**Contras:** Errores y atraso.; No escala..

**Motivo:** El costo de consolidación manual crece con cada fuente.

#### Plataforma comercial de gobierno y riesgo · evaluada

**Pros:** Integraciones listas.; Tableros estándar..

**Contras:** Costo de licencia.; Riesgo de dependencia..

**Motivo:** Se evalúa cuando la cantidad de fuentes lo justifique.

#### Métricas técnicas crudas para la dirección · descartada

**Pros:** Fáciles de obtener..

**Contras:** No permiten decidir.; Generan falsa sensación de control..

**Motivo:** La dirección necesita tendencias y riesgo, no conteos.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Fuentes de datos de SIEM, vulnerabilidades, incidentes y formación disponibles.
- Responsable del catálogo de métricas designado.
- Acuerdo de la dirección sobre las decisiones que las métricas deben apoyar.

### 1. Definir el catálogo de métricas

Pasos:

- Elegir entre cinco y ocho métricas que apoyen decisiones concretas.
- Para cada una, registrar definición, fórmula, fuente, frecuencia y dueño.
- Definir la acción que dispara cada umbral.

**Verificación:** Toda métrica del catálogo tiene dueño, fuente y acción asociada.

**Evidencia:** Catálogo de métricas aprobado.

### 2. Construir el pipeline de datos

Pasos:

- Conectar cada fuente y normalizar los datos a una misma escala temporal.
- Validar la calidad del dato: completitud, duplicados y fechas.
- Guardar el resultado con trazabilidad a la fuente.

**Verificación:** Un valor de métrica puede rastrearse hasta el evento de origen.

**Evidencia:** Registro de ejecución del pipeline y controles de calidad.

### 3. Diseñar los tableros

Pasos:

- Crear un tablero para la dirección con tendencia y riesgo.
- Crear un tablero técnico con detalle operativo.
- Probar que cada tablero responde a una decisión concreta.

**Verificación:** Cada gráfico del tablero de dirección responde a una decisión registrada.

**Evidencia:** Tableros publicados y revisión con la dirección.

### 4. Establecer el ciclo de revisión

Pasos:

- Revisar mensualmente qué métricas cambiaron una decisión.
- Reemplazar o eliminar las que no cambian decisiones.
- Documentar cada cambio del catálogo.

**Verificación:** El catálogo no tiene métricas sin decisión asociada.

**Evidencia:** Acta de revisión y versión del catálogo.

### 5. Comunicar resultados

Pasos:

- Preparar el resumen ejecutivo con tres mensajes y una acción propuesta.
- Presentar tendencias, no solo valores puntuales.
- Registrar la respuesta de la dirección.

**Verificación:** Cada presentación termina con una decisión o una acción asignada.

**Evidencia:** Resumen ejecutivo y registro de decisiones.

### Criterios de aceptación

- Catálogo de métricas vigente con dueño y acción por métrica.
- Pipeline con trazabilidad verificada en el último ciclo.
- Revisión mensual de utilidad realizada.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-043 · Métricas de seguridad"]
  A0["Gobierno y programa de métricas"]
  P --> A0
  A0_C["PM-06<br/>PM-09<br/>PM-14"]
  A0 --> A0_C
  A1["Métricas de vulnerabilidades"]
  P --> A1
  A1_C["RA-05<br/>SI-02<br/>CA-07"]
  A1 --> A1_C
  A2["Métricas de detección y respuesta"]
  P --> A2
  A2_C["IR-04<br/>IR-05<br/>AU-06<br/>SI-04"]
  A2 --> A2_C
  A3["Métricas de pruebas ofensivas"]
  P --> A3
  A3_C["CA-08<br/>CA-02<br/>RA-03"]
  A3 --> A3_C
  A4["Métricas de concientización y riesgo humano"]
  P --> A4
  A4_C["AT-02<br/>AT-03<br/>PM-13"]
  A4 --> A4_C
  A5["Métricas de cumplimiento y eficacia de controles"]
  P --> A5
  A5_C["CA-02<br/>CA-05<br/>PL-02"]
  A5 --> A5_C
  A6["Reporte ejecutivo y diseño de tableros"]
  P --> A6
  A6_C["PM-06<br/>AU-02<br/>PM-09"]
  A6 --> A6_C
  A7["Comparación con la industria"]
  P --> A7
  A7_C["PM-06<br/>RA-03<br/>PM-14"]
  A7 --> A7_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-043/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
