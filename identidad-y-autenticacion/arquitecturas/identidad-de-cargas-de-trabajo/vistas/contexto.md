# Vista de contexto · Identidad de cargas de trabajo

## ¿Qué propiedad cruza la frontera?
¿Cómo identifica el gestor a la aplicación que pide una credencial?

| Perspectiva | Lectura de diseño |
|---|---|
| Control en la frontera | Vincular identidad, emisor, destinatario y ambiente al proceso consumidor. |
| Dependencia degradada | Si la identidad expira o el emisor deja de ser confiable, denegar nuevas entregas. |
| Verificación | Contrastar una carga habilitada con otra de distinto ambiente y registrar identidad y resultado. |
