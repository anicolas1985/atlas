# SP-026 · Entorno PCI completo

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 30

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  IN["Internet"] --> WA["Borde y WAF"]
  WA --> DM["DMZ"]
  DM --> SG{"Segmentación verificada"}
  SG --> CDE["Entorno de datos de tarjetas"]
  CDE --> KM["Claves en HSM o KMS"]
  CDE --> LG["Registro centralizado"]
  LG --> SO["SIEM y revisión"]
  RC["Red corporativa"] -.->|sin ruta directa| CDE
```

## Arquitectura

Entorno de datos de tarjetas con alcance delimitado por segmentación probada. La frontera es el entorno de datos de tarjetas: todo lo que entre o salga pasa por controles de cifrado, acceso y registro.

### Componentes

- Inventario y diagrama del alcance, actualizados con cada cambio.
- Segmentación verificada con pruebas desde fuera del entorno.
- Cifrado en tránsito y en reposo, con custodia de claves separada.
- Registro y revisión de accesos y de cambios sobre todo el entorno.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Reducir el alcance del entorno de datos de tarjetas por segmentación | Cada sistema dentro del alcance hereda todos los controles del estándar. |
| Claves con custodia separada del entorno de aplicación | Quien usa la clave no debería poder también exportarla. |
| Registro centralizado y revisado | Sin registro revisado no se puede demostrar cumplimiento ni detectar uso indebido. |

### Alternativas evaluadas

#### Entorno completo sin segmentación · descartada

**Pros:** Sin cambios de red..

**Contras:** Todo el entorno entra en alcance.; Costo de cumplimiento muy alto..

**Motivo:** El costo de mantener todo el entorno dentro del alcance supera el beneficio.

#### Tokenización con proveedor de pagos · evaluada

**Pros:** Reduce drásticamente el alcance..

**Contras:** Dependencia del proveedor.; Requiere contrato y control del tercero..

**Motivo:** Depende del modelo de negocio; se evalúa caso por caso.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

1. Delimitar el alcance y validar el inventario de componentes.
2. Probar la segmentación desde fuera del entorno.
3. Habilitar cifrado, gestión de claves y registro en todo el alcance.
4. Programar escaneos de vulnerabilidades y revisión de cambios.

## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-026 · Entorno PCI completo"]
  A0["Segmentación de red y protección de bordes"]
  P --> A0
  A0_C["SC-07<br/>CA-07"]
  A0 --> A0_C
  A1["Cifrado de datos de titulares y gestión de claves"]
  P --> A1
  A1_C["SC-12<br/>SC-13<br/>SC-09"]
  A1 --> A1_C
  A2["Control de acceso y privilegio mínimo"]
  P --> A2
  A2_C["AC-02<br/>AC-06<br/>AC-18<br/>AC-19"]
  A2 --> A2_C
  A3["Registro de auditoría y gestión de logs"]
  P --> A3
  A3_C["AU-02<br/>AU-06<br/>AU-08<br/>AU-09"]
  A3 --> A3_C
  A4["Gestión de vulnerabilidades e integridad del sistema"]
  P --> A4
  A4_C["RA-05<br/>SI-02<br/>SI-03<br/>SI-04<br/>SI-05<br/>SI-06<br/>SI-07"]
  A4 --> A4_C
  A5["Acceso físico y protección de medios"]
  P --> A5
  A5_C["PE-03<br/>PE-07<br/>MP-03<br/>MP-06"]
  A5 --> A5_C
  A6["Evaluación de riesgos, control de cambios e inventario"]
  P --> A6
  A6_C["RA-03<br/>CM-02<br/>CM-03<br/>CM-08<br/>IR-01<br/>PS-03"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-026/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
