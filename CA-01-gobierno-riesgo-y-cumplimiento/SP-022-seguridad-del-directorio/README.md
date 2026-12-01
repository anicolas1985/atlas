# SP-022 · Seguridad del directorio

Base: [Open Security Architecture](https://www.opensecurityarchitecture.org/) (CC BY-SA 4.0). Redacción interna de ATLAS. Ver [ATRIBUCION.md](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md).

**Estado OSA:** Publicado · 26.02 · **Controles NIST únicos:** 17

## Diagrama de arquitectura

Propuesta de diseño para el tema. Validar con arquitectura antes de adoptarla.

```mermaid
flowchart LR
  DI["Director con dispositivo gestionado"] --> AF["Autenticación fuerte"]
  AF --> CA["Canal dedicado de distribución"]
  CA --> LC["Lectura controlada sin descarga"]
  LC --> RG["Registro de accesos"]
  RG --> AU["Revisión periódica"]
```

## Arquitectura

Canal dedicado para el material del directorio, con identidad fuerte por director, acceso registrado y dispositivos gestionados. La frontera es el canal de distribución; el correo habitual queda fuera.

### Componentes

- Canal aprobado con lectura controlada y sin descarga cuando el material lo exige.
- Autenticación fuerte por director, sin secretos compartidos.
- Dispositivos gestionados o flujo de lectura que no deje copias en el equipo.
- Registro de accesos y de cambios de dispositivo.

### Decisiones de diseño

| Decisión | Motivo |
|---|---|
| Canal dedicado distinto del correo | El correo habitual multiplica copias y reenvíos sin control. |
| Lectura sin descarga para material sensible | Reduce la superficie cuando el dispositivo del director no está gestionado. |
| Autenticación fuerte por director, sin secretos compartidos | Las contraseñas compartidas o reutilizadas son el punto de entrada más probable. |

### Alternativas evaluadas

#### Correo cifrado con adjuntos · descartada

**Pros:** Familiar para los directores.; Sin costo adicional..

**Contras:** Cada reenvío crea una copia fuera de control.; No permite revocar el acceso..

**Motivo:** No controla copias ni permite revocación.

#### Carpeta compartida con permisos · descartada

**Pros:** Barata y conocida..

**Contras:** Permite descarga y sincronización.; Sin registro de lectura detallado..

**Motivo:** Permite copiar el material sin dejar rastro útil.

#### Plataforma dedicada de directorio · evaluada

**Pros:** Controles nativos de lectura y revocación.; Registro de accesos..

**Contras:** Costo y período de adopción.; Requiere que los directores la usen..

**Motivo:** Opción válida si el volumen de materiales lo justifica.

## Ingeniería

Pasos de implementación propuestos. Validar con el equipo antes de tomarlos como norma.

### Prerrequisitos

- Lista de directores y de personas de secretaría autorizadas.
- Acuerdo con la plataforma de distribución o definición del canal interno.
- Política de clasificación de los materiales del directorio.

### 1. Definir el canal de distribución

Pasos:

- Evaluar plataforma dedicada contra solución interna con lectura controlada.
- Configurar el canal sin descarga para material clasificado como confidencial.
- Separar el canal del correo habitual y de los repositorios generales.

**Verificación:** El canal no permite descargar material marcado como sin descarga.

**Evidencia:** Documento de decisión del canal y prueba de descarga bloqueada.

### 2. Configurar autenticación fuerte

Pasos:

- Registrar un factor resistente al phishing para cada director.
- Desactivar métodos de recuperación débiles (SMS o contraseña sola).
- Definir el proceso de alta y baja de directores con verificación de identidad.

**Verificación:** Ningún director puede iniciar sesión solo con contraseña.

**Evidencia:** Reporte de factores registrados por director.

### 3. Controlar dispositivos

Pasos:

- Definir qué dispositivos se permiten (gestionados o de solo lectura).
- Aplicar bloqueo de pantalla, cifrado y versión mínima del sistema operativo.
- Revisar cada dispositivo fuera de la política antes de habilitar el acceso.

**Verificación:** Dispositivo no conforme recibe solo acceso de solo lectura o queda bloqueado.

**Evidencia:** Inventario de dispositivos y estado de cumplimiento.

### 4. Habilitar el registro de accesos

Pasos:

- Activar el log de lectura, descarga y compartición por documento.
- Enviar los eventos al registro central con retención definida.
- Configurar alertas por acceso desde ubicaciones o dispositivos no habituales.

**Verificación:** Cada lectura queda registrada con usuario, documento, fecha y dispositivo.

**Evidencia:** Muestra de registros revisada y alertas probadas.

### 5. Gobernar el material

Pasos:

- Clasificar cada documento antes de subirlo.
- Retirar el material cuando vence su vigencia.
- Revisar la lista de accesos cada trimestre.

**Verificación:** No hay material vencido con acceso activo.

**Evidencia:** Revisión trimestral de accesos firmada por la secretaría.

### 6. Probar y ensayar

Pasos:

- Simular un director con dispositivo no conforme.
- Simular una filtración y ejecutar la revocación de accesos.
- Documentar tiempos de respuesta.

**Verificación:** La revocación completa ocurre dentro del plazo definido.

**Evidencia:** Acta de ensayo con tiempos medidos.

### Criterios de aceptación

- Autenticación fuerte activa para todos los directores.
- Descarga bloqueada para material confidencial.
- Ensayo de revocación realizado en el último semestre.


## Mapa de áreas de control

Áreas clave del patrón en OSA y controles NIST asociados.

```mermaid
flowchart TD
  P["SP-022 · Seguridad del directorio"]
  A0["Control de acceso y gestión de cuentas"]
  P --> A0
  A0_C["AC-01<br/>AC-02<br/>AC-03"]
  A0 --> A0_C
  A1["Autenticación fuerte e identidad criptográfica"]
  P --> A1
  A1_C["IA-02<br/>IA-04<br/>IA-05<br/>IA-07"]
  A1 --> A1_C
  A2["Protección de la transmisión"]
  P --> A2
  A2_C["SC-08<br/>SC-09<br/>SC-12<br/>SC-17"]
  A2 --> A2_C
  A3["Auditoría integral y no repudio"]
  P --> A3
  A3_C["AU-03<br/>AU-08<br/>AU-09<br/>AU-10<br/>AU-11"]
  A3 --> A3_C
  A4["Controles de sistemas externos y endpoints"]
  P --> A4
  A4_C["AC-20"]
  A4 --> A4_C
```

Fuente: [sitio OSA](https://www.opensecurityarchitecture.org/patterns/sp-022/) · [Atribución](https://github.com/anicolas1985/atlas/blob/FINAL/_interno/esqueleto-osa/ATRIBUCION.md)
