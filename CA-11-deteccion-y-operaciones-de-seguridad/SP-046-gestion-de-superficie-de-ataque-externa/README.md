# SP-046 · Gestión de superficie de ataque externa

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 28

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  DE["Descubrimiento externo"] --> IN["Inventario de exposición"]
  IN --> DN["Higiene de DNS"]
  IN --> CE["Certificados y TLS"]
  IN --> VU["Vulnerabilidades expuestas"]
  VU --> PR["Priorización"]
  PR --> RE["Remediación"]
  RE --> DE
```

## Arquitectura

Superficie externa de la organización: activos, servicios e información expuestos a internet que un adversario puede descubrir. La frontera es lo que es visible desde afuera, incluidos entornos olvidados.

### Componentes

- Descubrimiento continuo de activos externos.
- Higiene de DNS y de subdominios.
- Gestión de certificados y TLS.
- Priorización de exposiciones.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Descubrimiento continuo y no anual | Los activos externos cambian a diario, incluidos los que nadie recuerda. |
| Subdominios huérfanos dados de baja o reclamados | Un subdominio abandonado puede ser tomado por un atacante. |

### Alternativas evaluadas

#### Inventario manual de activos públicos · descartada

**Pros:** Control directo..

**Contras:** Incompleto por definición..

**Motivo:** Lo que se olvida es lo que más se explota.

#### Escaneo de puertos aislado · descartada

**Pros:** Simple..

**Contras:** No ve activos en cloud ni subdominios..

**Motivo:** Cubre solo una parte de la superficie.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Lista de dominios corporativos.
- Autorización para escanear activos propios.
- Responsable de DNS designado.

### 1. Descubrir activos externos

Pasos:

- Enumerar dominios y subdominios.
- Identificar direcciones y servicios expuestos.
- Incluir activos en cloud y terceros autorizados.

**Verificación:** Todo activo expuesto aparece en el inventario.

**Evidencia:** Inventario de exposición.

### 2. Revisar la higiene de DNS

Pasos:

- Verificar registros huérfanos y apuntados a servicios dados de baja.
- Reclamar o eliminar subdominios abandonados.
- Revisar la configuración de correo.

**Verificación:** No hay registros huérfanos.

**Evidencia:** Reporte de higiene de DNS.

### 3. Gestionar certificados

Pasos:

- Inventariar certificados con fecha de vencimiento.
- Renovar con anticipación.
- Alertar sobre certificados débiles.

**Verificación:** Ningún certificado vence sin renovación.

**Evidencia:** Inventario de certificados.

### 4. Evaluar vulnerabilidades expuestas

Pasos:

- Escanear los activos externos con autorización.
- Priorizar por exposición e impacto.
- Registrar cada hallazgo con dueño.

**Verificación:** Cada hallazgo externo tiene dueño.

**Evidencia:** Reporte de hallazgos externos.

### 5. Remediar y medir

Pasos:

- Corregir o dar de baja el activo.
- Verificar la corrección desde afuera.
- Publicar la reducción de superficie.

**Verificación:** Cada corrección se verifica desde afuera.

**Evidencia:** Métricas de superficie.

### Criterios de aceptación

- Inventario externo continuo.
- Subdominios huérfanos eliminados o reclamados.
- Hallazgos externos críticos dentro de plazo.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-046 · Gestión de superficie de ataque externa"]
  A0["Descubrimiento de activos e inventario continuo"]
  P --> A0
  A0_C["CM-08<br/>CM-13<br/>PM-05<br/>RA-09"]
  A0 --> A0_C
  A1["Higiene de DNS y dominios"]
  P --> A1
  A1_C["SC-20<br/>CM-02<br/>CM-03"]
  A1 --> A1_C
  A2["Evaluación continua de vulnerabilidades y exposición"]
  P --> A2
  A2_C["RA-05<br/>CA-07<br/>SI-04<br/>RA-03"]
  A2 --> A2_C
  A3["Gestión de superficie cloud y API"]
  P --> A3
  A3_C["AC-20<br/>SA-09<br/>SC-07<br/>AC-17"]
  A3 --> A3_C
  A4["Ciclo de vida de certificados y TLS"]
  P --> A4
  A4_C["SC-23<br/>SC-20<br/>IA-09"]
  A4 --> A4_C
  A5["Superficie de terceros y cadena de suministro"]
  P --> A5
  A5_C["SA-09<br/>SA-04<br/>PM-16"]
  A5 --> A5_C
  A6["Priorización de remediación y respuesta"]
  P --> A6
  A6_C["RA-07<br/>SI-02<br/>IR-04<br/>SI-05"]
  A6 --> A6_C
  A7["Gobierno y métricas del programa EASM"]
  P --> A7
  A7_C["CA-02<br/>PM-14<br/>AU-02<br/>AU-12<br/>CM-11"]
  A7 --> A7_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-046/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
