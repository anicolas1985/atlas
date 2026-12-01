# SP-002 · Módulo servidor

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · **Controles NIST únicos:** 34

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  IM["Imagen base aprobada"] --> CF["Configuración endurecida"]
  CF --> PR["Acceso privilegiado controlado"]
  PR --> SV["Servidor en operación"]
  SV --> LG["Registro de eventos"]
  SV --> PA["Parcheo por plazo"]
  LG --> SO["Revisión y alertas"]
  PA --> VU["Verificación de vulnerabilidades"]
```

## Arquitectura

Línea base de seguridad para cualquier servidor, sea físico, virtual o en cloud. La frontera es el sistema operativo y sus servicios; las aplicaciones se protegen en otros patrones.

### Componentes

- Línea base de configuración y hardening por imagen.
- Gestión de identidades privilegiadas sobre el servidor.
- Monitoreo y registro de eventos del sistema.
- Gestión de parches y de vulnerabilidades.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Imágenes base aprobadas y versionadas | Cada servidor nace igual; las desviaciones se detectan contra una referencia. |
| Acceso administrativo solo por canal controlado | Un administrador con acceso directo y sin registro es el punto más débil del servidor. |

### Alternativas evaluadas

#### Configuración manual por servidor · descartada

**Pros:** Flexible en el momento..

**Contras:** Deriva de configuración.; Imposible de auditar a escala..

**Motivo:** La deriva es inevitable sin una referencia común.

#### Solo hardening inicial, sin verificación continua · descartada

**Pros:** Esfuerzo acotado..

**Contras:** La configuración cambia con el tiempo..

**Motivo:** Sin verificación continua, el hardening se pierde en meses.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Inventario de servidores con propietario.
- Canal de acceso administrativo definido.
- Pipeline de construcción de imágenes disponible.

### 1. Construir la imagen base

Pasos:

- Partir de una imagen oficial y aplicar la línea base de hardening.
- Eliminar servicios y paquetes innecesarios.
- Firmar la imagen y registrar su versión.

**Verificación:** Ninguna imagen se despliega sin firma válida.

**Evidencia:** Registro de construcción e imagen firmada.

### 2. Configurar el acceso administrativo

Pasos:

- Permitir administración solo desde el canal controlado.
- Deshabilitar el acceso directo con contraseña.
- Registrar cada sesión administrativa.

**Verificación:** Ningún acceso administrativo ocurre fuera del canal.

**Evidencia:** Registro de sesiones administrativas.

### 3. Activar el registro

Pasos:

- Enviar eventos de autenticación, cambios y ejecución al registro central.
- Definir retención según la clasificación del servidor.
- Probar la alerta de un cambio no autorizado.

**Verificación:** Un cambio no autorizado genera alerta.

**Evidencia:** Prueba de alerta documentada.

### 4. Gestionar parches y vulnerabilidades

Pasos:

- Escanear el servidor con frecuencia definida.
- Aplicar parches según criticidad y plazo.
- Registrar excepciones con vencimiento.

**Verificación:** No hay vulnerabilidades críticas fuera de plazo.

**Evidencia:** Reporte de escaneo y de parches.

### 5. Verificar la deriva

Pasos:

- Comparar la configuración real contra la imagen aprobada.
- Corregir o reportar cada desvío.
- Revisar la línea base cada ciclo.

**Verificación:** Cada desvío tiene corrección o excepción aprobada.

**Evidencia:** Informe de comparación de configuración.

### Criterios de aceptación

- Imágenes firmadas y versionadas.
- Ningún acceso administrativo fuera del canal controlado.
- Verificación de deriva realizada en el último ciclo.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-002 · Módulo servidor"]
  A0["Control de acceso y gestión de privilegios"]
  P --> A0
  A0_C["AC-03<br/>AC-05<br/>AC-06<br/>AC-07<br/>AC-10"]
  A0 --> A0_C
  A1["Auditoría, monitoreo y análisis"]
  P --> A1
  A1_C["AU-02<br/>AU-03<br/>AU-06<br/>AU-08<br/>AU-09<br/>AU-11"]
  A1 --> A1_C
  A2["Gestión de configuración y hardening de servidores"]
  P --> A2
  A2_C["CM-02<br/>CM-06<br/>CM-07<br/>CM-08"]
  A2 --> A2_C
  A3["Protección física y ambiental"]
  P --> A3
  A3_C["PE-02<br/>PE-03<br/>PE-05<br/>PE-06<br/>PE-09<br/>PE-16"]
  A3 --> A3_C
  A4["Gestión de vulnerabilidades y ciclo de parches"]
  P --> A4
  A4_C["RA-05<br/>SI-02<br/>SI-05<br/>SI-07"]
  A4 --> A4_C
  A5["Servicios criptográficos y comunicaciones seguras"]
  P --> A5
  A5_C["SC-12<br/>SC-13<br/>SC-02<br/>SC-10"]
  A5 --> A5_C
  A6["Respuesta a incidentes y recuperación"]
  P --> A6
  A6_C["IR-04<br/>IR-05<br/>IR-06<br/>CP-09<br/>CP-10"]
  A6 --> A6_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-002/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
