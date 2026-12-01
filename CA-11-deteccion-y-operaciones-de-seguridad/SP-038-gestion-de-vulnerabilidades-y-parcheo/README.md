# SP-038 · Gestión de vulnerabilidades y parcheo

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 20

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  IN["Inventario de activos"] --> ES["Escaneo continuo"]
  ES --> PR["Priorización por riesgo"]
  PR --> PA["Parche con plazo"]
  PR --> EX["Excepción con vencimiento"]
  PA --> VE["Verificación"]
  EX --> RV["Revisión de excepción"]
  VE --> ME["Métricas"]
  RV --> ME
```

## Arquitectura

Proceso continuo de descubrir, evaluar, priorizar, parchar y verificar vulnerabilidades. La frontera es el inventario: no se puede parchar lo que no se conoce.

### Componentes

- Inventario de activos actualizado.
- Escaneo de vulnerabilidades continuo.
- Priorización por riesgo.
- Gestión de parches y de excepciones.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Priorizar por riesgo y no por cantidad de hallazgos | Corregir todos los hallazgos de igual forma no reduce el riesgo más expuesto. |
| Excepciones con vencimiento y dueño | Una excepción sin vencimiento se vuelve una vulnerabilidad permanente. |

### Alternativas evaluadas

#### Parchar en orden de llegada · descartada

**Pros:** Simple de operar..

**Contras:** Deja expuesto lo más crítico..

**Motivo:** No reduce el riesgo.

#### Escaneo anual · descartada

**Pros:** Bajo costo..

**Contras:** Foto estática..

**Motivo:** Las vulnerabilidades aparecen entre escaneos.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Inventario de activos con dueño.
- Herramienta de escaneo con cobertura del inventario.
- Criterios de criticidad aprobados.

### 1. Descubrir y mantener el inventario

Pasos:

- Descubrir activos en red y en cloud.
- Asignar dueño y criticidad a cada activo.
- Comparar el inventario contra el descubrimiento cada mes.

**Verificación:** Todo activo descubierto está en el inventario.

**Evidencia:** Inventario con dueño y criticidad.

### 2. Escanear de forma continua

Pasos:

- Programar escaneos según criticidad del activo.
- Autenticar los escaneos para obtener cobertura real.
- Medir la cobertura del escaneo.

**Verificación:** La cobertura de escaneo es la del inventario.

**Evidencia:** Reporte de cobertura.

### 3. Priorizar por riesgo

Pasos:

- Combinar severidad, explotabilidad y exposición.
- Ordenar la cola por riesgo, no por fecha.
- Revisar la priorización cada semana.

**Verificación:** La cola de remediación sigue el orden de riesgo.

**Evidencia:** Cola priorizada con criterio.

### 4. Parchar con plazo

Pasos:

- Asignar plazo según criticidad.
- Aplicar el parche en ventana aprobada.
- Registrar la fecha de corrección.

**Verificación:** Ningún hallazgo crítico supera su plazo.

**Evidencia:** Reporte de parches y plazos.

### 5. Gestionar excepciones y medir

Pasos:

- Registrar cada excepción con dueño y vencimiento.
- Revisar excepciones vencidas.
- Publicar métricas de cierre y de antigüedad.

**Verificación:** No hay excepciones vencidas sin aprobación.

**Evidencia:** Métricas y excepciones revisadas.

### Criterios de aceptación

- Inventario con cobertura del escaneo verificada.
- Hallazgos críticos dentro de plazo.
- Excepciones con dueño y vencimiento.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-038 · Gestión de vulnerabilidades y parcheo"]
  A0["Descubrimiento de activos e inventario"]
  P --> A0
  A0_C["CM-08<br/>CM-08"]
  A0 --> A0_C
  A1["Escaneo y detección de vulnerabilidades"]
  P --> A1
  A1_C["RA-05<br/>SI-02<br/>CA-07<br/>SI-04<br/>CM-06"]
  A1 --> A1_C
  A2["Priorización basada en riesgo"]
  P --> A2
  A2_C["RA-03<br/>RA-05<br/>PM-16<br/>CA-02<br/>RA-02"]
  A2 --> A2_C
  A3["Ciclo de vida de parches"]
  P --> A3
  A3_C["SI-02<br/>CM-03<br/>CM-04<br/>CM-02<br/>SA-10"]
  A3 --> A3_C
  A4["Gestión de excepciones y aceptación de riesgo"]
  P --> A4
  A4_C["RA-03<br/>CA-02<br/>PM-09<br/>PL-02<br/>CM-03"]
  A4 --> A4_C
  A5["Métricas, reportes y gobierno"]
  P --> A5
  A5_C["CA-07<br/>PM-14<br/>RA-05<br/>AU-06<br/>PM-05"]
  A5 --> A5_C
  A6["Automatización e integración de herramientas"]
  P --> A6
  A6_C["RA-05<br/>SI-02<br/>CM-03<br/>CA-07<br/>SA-09"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-038/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
