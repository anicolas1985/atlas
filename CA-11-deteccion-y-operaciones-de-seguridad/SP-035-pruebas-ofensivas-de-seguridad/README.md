# SP-035 · Pruebas ofensivas de seguridad

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 22

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  AL["Alcance y reglas aprobadas"] --> PP["Pentest"]
  AL --> RT["Red team"]
  PP --> HA["Hallazgos"]
  RT --> HA
  HA --> PU["Purple team: validar detección"]
  PU --> RE["Remediación con plazo"]
  RE --> RV["Reprueba"]
  RV --> AL
```

## Arquitectura

Pruebas ofensivas controladas contra los propios sistemas, para verificar si los controles frenan y detectan técnicas reales. La frontera es el alcance y las reglas de cada prueba, aprobadas antes de empezar.

### Componentes

- Pruebas de penetración con alcance definido.
- Red team con objetivos y reglas de enfrentamiento.
- Purple team para validar la detección.
- Gestión de la remediación de hallazgos.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Alcance y reglas firmados antes de cualquier prueba | Sin autorización escrita, la prueba es un ataque. |
| Validación de detección con purple team después de cada hallazgo | Un hallazgo corregido sin validar la detección puede seguir sin alerta. |

### Alternativas evaluadas

#### Pruebas sin aviso a la operación · evaluada

**Pros:** Mide la respuesta real..

**Contras:** Riesgo de interrumpir operación.; Requiere fuera de dominio legal..

**Motivo:** Solo para ejercicios de red team con autorización de la dirección.

#### Solo escaneo automático · descartada

**Pros:** Bajo costo..

**Contras:** No prueba la cadena de explotación..

**Motivo:** No demuestra si los controles frenan un ataque real.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Autorización escrita de la dirección.
- Marco legal y ético aprobado.
- Equipo de operación informado según el alcance.

### 1. Definir el alcance y las reglas

Pasos:

- Listar los sistemas incluidos y excluidos.
- Definir reglas de enfrentamiento y horarios.
- Obtener autorización escrita.

**Verificación:** Ninguna prueba se ejecuta sin autorización firmada.

**Evidencia:** Autorización y reglas firmadas.

### 2. Ejecutar pentest

Pasos:

- Probar sistemas en alcance con metodología documentada.
- Clasificar hallazgos por explotabilidad e impacto.
- Registrar evidencia de cada hallazgo.

**Verificación:** Cada hallazgo tiene evidencia reproducible.

**Evidencia:** Informe de pentest.

### 3. Ejecutar red team

Pasos:

- Definir objetivos concretos del ejercicio.
- Ejecutar la cadena de ataque dentro de las reglas.
- Registrar qué controles frenaron y cuáles no.

**Verificación:** El ejercicio responde qué objetivo se alcanzó.

**Evidencia:** Informe de red team.

### 4. Validar detección en purple team

Pasos:

- Compartir técnicas con la operación.
- Verificar que cada técnica generó alerta.
- Crear o ajustar reglas donde faltó detección.

**Verificación:** Cada técnica probada tiene alerta o regla nueva.

**Evidencia:** Matriz de técnicas y detecciones.

### 5. Remediar y reprobar

Pasos:

- Asignar plazo por criticidad a cada hallazgo.
- Reprobar el hallazgo después de corregirlo.
- Cerrar solo con evidencia de la reprueba.

**Verificación:** Ningún hallazgo crítico queda cerrado sin reprueba.

**Evidencia:** Registro de remediación y reprueba.

### Criterios de aceptación

- Autorización escrita para cada prueba.
- Hallazgos críticos remediados y reprobados.
- Detecciones validadas para técnicas probadas.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-035 · Pruebas ofensivas de seguridad"]
  A0["Pruebas de penetración y evaluación de vulnerabilidades"]
  P --> A0
  A0_C["CA-08<br/>RA-05<br/>RA-03<br/>CA-02<br/>SA-11"]
  A0 --> A0_C
  A1["Operaciones de red team y simulación de adversarios"]
  P --> A1
  A1_C["CA-08<br/>PM-16<br/>RA-03<br/>SI-04<br/>AT-03"]
  A1 --> A1_C
  A2["Colaboración purple team y validación de detección"]
  P --> A2
  A2_C["CA-08<br/>CA-07<br/>AU-06<br/>SI-04<br/>PM-14"]
  A2 --> A2_C
  A3["Pruebas guiadas por inteligencia: CBEST, TIBER-EU y AASE"]
  P --> A3
  A3_C["PM-16<br/>RA-03<br/>CA-08<br/>IR-04<br/>CA-02"]
  A3 --> A3_C
  A4["Gestión de remediación y mejora continua"]
  P --> A4
  A4_C["CA-05<br/>PM-04<br/>RA-07<br/>CM-04<br/>SA-15"]
  A4 --> A4_C
  A5["Simulación automatizada de brechas y ataques"]
  P --> A5
  A5_C["CA-07<br/>CA-08<br/>SI-04<br/>RA-05<br/>PM-14"]
  A5 --> A5_C
  A6["Marco legal, ético y de gobierno"]
  P --> A6
  A6_C["PL-04<br/>PS-06<br/>PS-07<br/>AC-01<br/>PM-09"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-035/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
