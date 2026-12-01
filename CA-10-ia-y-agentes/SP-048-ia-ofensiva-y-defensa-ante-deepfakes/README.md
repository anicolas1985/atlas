# SP-048 · IA ofensiva y defensa ante deepfakes

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Borrador · **Controles NIST únicos:** 19

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  IN["Instrucción de alto valor"] --> VE{"Verificación fuera de banda"}
  VE -->|confirmada| EJ["Ejecución"]
  VE -->|no confirmada| BL["Bloqueo y alerta"]
  IN --> DP["Detección de contenido sintético"]
  DP --> VE
  BL --> RG["Registro del intento"]
```

## Arquitectura

Amenazas en las que el atacante usa IA generativa para imitar voces, videos o mensajes de personas de confianza. La frontera es el proceso de verificación de instrucciones de alto valor, que no debe depender de reconocer a la persona.

### Componentes

- Verificación fuera de banda para instrucciones de alto valor.
- Detección de contenido sintético donde sea viable.
- Formación y simulacros por rol.
- Registro de intentos y de verificaciones.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| La verificación no depende de reconocer la voz ni el video | Un deepfake de calidad suficiente supera la percepción humana. |
| Canal de verificación distinto del canal de la instrucción | Si ambos canales pueden ser suplantados, la verificación no sirve. |

### Alternativas evaluadas

#### Confiar en reconocer la voz del ejecutivo · descartada

**Pros:** Sin costo..

**Contras:** Ya no es confiable..

**Motivo:** Los deepfakes de voz son hoy suficientemente buenos para engañar.

#### Detección automática como único control · evaluada

**Pros:** Escalable..

**Contras:** Falsos positivos y negativos.; Carrera tecnológica..

**Motivo:** Complemento, no reemplazo de la verificación.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Lista de instrucciones de alto valor definida.
- Canal de verificación independiente habilitado.
- Procedimiento de escalamiento aprobado.

### 1. Definir las instrucciones de alto valor

Pasos:

- Listar transferencias, cambios de datos bancarios y accesos privilegiados.
- Asignar el monto o criterio que dispara la verificación.
- Aprobar la lista con el área de finanzas y seguridad.

**Verificación:** Toda instrucción de la lista requiere verificación.

**Evidencia:** Lista aprobada.

### 2. Establecer la verificación fuera de banda

Pasos:

- Definir un canal independiente para confirmar cada instrucción.
- Usar un código o una llamada a un número registrado previamente.
- Prohibir confirmar por el mismo canal de la instrucción.

**Verificación:** La verificación nunca usa el canal de la instrucción.

**Evidencia:** Procedimiento de verificación.

### 3. Incorporar la detección de contenido sintético

Pasos:

- Evaluar herramientas de detección sobre casos de prueba.
- Integrar la detección como alerta, no como decisión.
- Medir falsos positivos y negativos.

**Verificación:** La detección se evalúa con casos conocidos.

**Evidencia:** Resultados de evaluación.

### 4. Formar y simular

Pasos:

- Diseñar simulacros de instrucción falsa por rol.
- Medir si la persona aplica el procedimiento.
- Repetir la formación según resultados.

**Verificación:** Los simulacros muestran aplicación del procedimiento.

**Evidencia:** Resultados de simulacros.

### 5. Registrar intentos

Pasos:

- Registrar cada intento detectado con su contexto.
- Revisar los intentos y ajustar el procedimiento.
- Informar tendencias a la dirección.

**Verificación:** Cada intento detectado tiene registro y revisión.

**Evidencia:** Registro de intentos y revisiones.

### Criterios de aceptación

- Procedimiento de verificación fuera de banda vigente.
- Simulacros realizados con resultados registrados.
- Ninguna instrucción de alto valor ejecutada sin verificación.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-048 · IA ofensiva y defensa ante deepfakes"]
  A0["Detección de deepfakes y verificación de autenticidad"]
  P --> A0
  A0_C["SI-10<br/>SC-23<br/>SA-11<br/>SA-08"]
  A0 --> A0_C
  A1["Suplantación de ejecutivos y verificación de instrucciones de alto valor"]
  P --> A1
  A1_C["IA-02<br/>IA-03<br/>IR-04<br/>PS-06"]
  A1 --> A1_C
  A2["Detección de phishing generado por IA"]
  P --> A2
  A2_C["AT-02<br/>AT-03<br/>SI-03<br/>SI-04"]
  A2 --> A2_C
  A3["Controles contra identidades sintéticas"]
  P --> A3
  A3_C["IA-02<br/>SA-04<br/>SA-11<br/>RA-05"]
  A3 --> A3_C
  A4["Defensa contra clonación de voz y vishing"]
  P --> A4
  A4_C["IA-02<br/>AT-02<br/>IR-04<br/>SC-23"]
  A4 --> A4_C
  A5["Inteligencia de amenazas adversarial con IA"]
  P --> A5
  A5_C["PM-16<br/>RA-03<br/>SI-05<br/>CA-07"]
  A5 --> A5_C
  A6["Investigación de vulnerabilidades acelerada por IA"]
  P --> A6
  A6_C["RA-05<br/>SI-05<br/>PM-16<br/>RA-03"]
  A6 --> A6_C
  A7["Controles de procedencia y divulgación de contenido de IA"]
  P --> A7
  A7_C["AU-02<br/>SA-08<br/>SC-23"]
  A7 --> A7_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-048/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
