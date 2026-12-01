# SP-034 · Ciberresiliencia

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 30

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  SC["Servicio crítico"] --> RS["Degradación controlada"]
  SC --> RI["Respaldo inmutable"]
  RI --> ER["Entorno de recuperación aislado"]
  ER --> VE["Verificación de integridad"]
  VE --> RE["Restauración"]
  RE --> EJ["Ejercicio periódico"]
  EJ --> SC
```

## Arquitectura

Capacidad de anticipar, resistir, recuperarse y adaptarse a eventos cibernéticos adversos. La frontera es el servicio crítico: se diseña para que siga funcionando degradado y se recupere desde un estado confiable.

### Componentes

- Servicios críticos con tolerancia al impacto definida.
- Respaldo inmutable y protegido.
- Entorno de recuperación aislado.
- Ejercicios periódicos de recuperación.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Respaldo inmutable fuera del alcance del atacante | Un respaldo que el atacante puede borrar no sirve para recuperarse. |
| Recuperación en entorno aislado antes de reconectar | Restaurar en la red comprometida reinstala el compromiso. |

### Alternativas evaluadas

#### Respaldo común, sin inmutabilidad · descartada

**Pros:** Costo menor..

**Contras:** Puede ser cifrado o borrado por el atacante..

**Motivo:** No garantiza recuperación.

#### Recuperación directa en producción · descartada

**Pros:** Tiempo menor en el papel..

**Contras:** Reinfecta el entorno..

**Motivo:** El riesgo de reinfección es inaceptable.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Lista de servicios críticos aprobada por la dirección.
- Objetivos de tiempo y de punto de recuperación definidos.
- Entorno de recuperación disponible.

### 1. Identificar servicios críticos

Pasos:

- Listar servicios con impacto alto si se interrumpen.
- Definir la tolerancia al impacto de cada uno.
- Aprobar la lista con el negocio.

**Verificación:** Cada servicio crítico tiene tolerancia definida.

**Evidencia:** Lista aprobada.

### 2. Diseñar la degradación controlada

Pasos:

- Definir qué funciones se mantienen ante falla parcial.
- Probar el modo degradado.
- Documentar el procedimiento de conmutación.

**Verificación:** El modo degradado se prueba y cumple lo definido.

**Evidencia:** Prueba de degradación.

### 3. Configurar respaldo inmutable

Pasos:

- Guardar copias con bloqueo de borrado por período definido.
- Separar credenciales de respaldo del entorno de producción.
- Verificar la integridad de cada copia.

**Verificación:** Ninguna copia puede borrarse dentro del período.

**Evidencia:** Registro de copias y verificación.

### 4. Preparar el entorno de recuperación

Pasos:

- Aislar la red de recuperación.
- Restaurar en el entorno aislado y verificar integridad.
- Reconectar solo después de la verificación.

**Verificación:** Ninguna restauración se reconecta sin verificación.

**Evidencia:** Acta de restauración verificada.

### 5. Ejercitar y medir

Pasos:

- Ejecutar un ejercicio de recuperación por ciclo.
- Medir tiempo real frente al objetivo.
- Corregir las brechas encontradas.

**Verificación:** El tiempo medido cumple el objetivo o tiene plan de corrección.

**Evidencia:** Acta de ejercicio con tiempos.

### Criterios de aceptación

- Respaldo inmutable verificado.
- Ejercicio de recuperación realizado con tiempos medidos.
- Servicios críticos con tolerancia aprobada.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-034 · Ciberresiliencia"]
  A0["Identificación de servicios críticos y tolerancia al impacto"]
  P --> A0
  A0_C["PM-08<br/>PM-11<br/>PL-02<br/>RA-03<br/>RA-09"]
  A0 --> A0_C
  A1["Arquitectura resiliente y degradación controlada"]
  P --> A1
  A1_C["SA-08<br/>SC-36<br/>SC-07<br/>SC-32<br/>SI-13<br/>SI-17"]
  A1 --> A1_C
  A2["Respaldo inmutable y protección de datos"]
  P --> A2
  A2_C["CP-09<br/>CP-06<br/>SC-28<br/>SI-07<br/>SC-13"]
  A2 --> A2_C
  A3["Entorno de recuperación aislado"]
  P --> A3
  A3_C["CP-07<br/>CP-10<br/>CP-02<br/>SC-07<br/>AC-02"]
  A3 --> A3_C
  A4["Resiliencia de identidad y acceso"]
  P --> A4
  A4_C["IA-02<br/>IA-05<br/>AC-02<br/>CP-02<br/>SC-12"]
  A4 --> A4_C
  A5["Pruebas, ejercicios y mejora continua"]
  P --> A5
  A5_C["CP-04<br/>IR-03<br/>PM-14<br/>CA-02<br/>CA-07"]
  A5 --> A5_C
  A6["Alineación regulatoria y gobierno"]
  P --> A6
  A6_C["PM-08<br/>PM-09<br/>PM-30<br/>PL-02<br/>SA-08"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-034/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
