# Vista de contexto · Protección del plano de control de Kubernetes

## ¿Qué propiedad cruza la frontera?
¿Quién puede alterar las políticas del clúster?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Segregar administración del clúster de despliegue de aplicaciones y auditar cambios. |
| Dependencia degradada | Proteger acceso de contingencia y su trazabilidad. |
| Verificación | Revisar permisos efectivos y demostrar que un desplegador carece de facultad para cambiar el control. |
