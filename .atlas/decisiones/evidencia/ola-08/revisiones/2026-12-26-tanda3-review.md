# Tanda 3 de la ola 10, dominio 08 Protección de Datos: Separación de roles de administración y uso, Bóveda reversible con permiso de destokenización y Roles separados y consultas parametrizadas (v1)

Los commits 6e2ead1, badf428 y 02737be elevan tres patrones al rigor ADR-002 a ADR-010: Gestión de Claves pasa a 12 parámetros, 12 casos, 8 flujos y 13 filas STRIDE; Tokenización a 15, 15, 9 y 16; Bases de Datos a 11, 11, 7 y 13 (excepción de ADR-002 punto 4, declarada). Verifiqué lo ejecutable con Python 3.11: las pruebas pasan (63, 76 y 60), `f02.py audit` da `gap_count` 97 sin errores estructurales ni enlaces sin resolver, y `build_oscal.py`, `build_diagramas.py` y `build_pruebas.py --check` dan 0 desactualizados. Las citas de SP 800-57 (5.3.1, 5.3.6 con la tabla 1, 9.1, 9.3, 9.4), del suplemento PCI (2.1.1 a 2.3.4) y de OWASP las comparé con el texto de las fuentes; los números de apartado son exactos y no encontré citas inventadas. Las filas STRIDE tienen categoría acorde, mitigación, parámetro y caso, y ningún flujo declara `sin_stride` (coherente con los tres README).

Watch for: (1) varios «should» de las fuentes quedaron como «debe/deben» en las cláusulas citadas, y una condición de PCI 2.2 se presenta como requisito (confirmado); (2) Bases de Datos tiene dos filas STRIDE casi idénticas sobre datos sensibles en el registro, en F02 y en F04, con el mismo parámetro y el mismo caso V04 (probable); (3) V07 de Bases de Datos pasa porque el simulador liga la credencial al servicio, lo que una base real no hace (posible).

**Verdict**: NEEDS_CHANGES

## High-level view

Los tres patrones conservan IDs, flujos, nodos, parámetros, casos y claves de `config.yaml` previos; solo se reasignaron filas STRIDE que citaban un caso que no prueba su amenaza, y cada README lo explica. Los parámetros apoyados solo en OWASP quedan `revisada` con la nota «decisión abierta» (ADR-009).

Las cláusulas citadas mezclan dos registros. Donde la fuente dice «should», varias dicen «debe». Eso toca los parámetros de PCI en Tokenización (2.1.2, 2.1.1, 2.3.3) y dos de OWASP en Bases de Datos. Es un arreglo de redacción, pero el criterio de la tanda pide conservar MUST y SHOULD.

En Tokenización, los cuatro parámetros que citan el suplemento PCI son hipótesis, con la nota «norma de pago, no se marca como verificada» y «fuente no registrada». Los 12 puntos que quedan en la medición son esperados, y el README no afirma conformidad con PCI DSS ni reducción de alcance.

En las pruebas, el punto débil es de diseño: en Bases de Datos, el criterio de V07 depende de una regla del simulador (credencial ligada al servicio) que no existe en una base real.

<details>
<summary>Issues (5)</summary>

1. **Modales de las fuentes degradados a «debe» (confirmado)** - en `parametros.json` y README de Tokenización, PCI 2.1.2 («should be restricted»), 2.3.3 («should be sufficient to detect and alert») y la segunda frase de 2.1.1 («should not allow») dicen «debe/deben». En Bases de Datos, las cláusulas de OWASP Database Security «deben tener contraseñas fuertes y únicas...» y «no debe ser la propietaria» traducen «should». Reescribir con «debería/conviene» y dejar «debe» solo donde la fuente dice «must/shall» (por ejemplo 2.1.1 «must not»).
2. **PCI 2.2 presentado como requisito (confirmado)** - el README de Tokenización dice que el suplemento «pide ... que el comerciante no tenga la capacidad de recuperar el valor»; el texto es una nota condicional («para minimizar la presencia del dato... el comerciante no necesitaría ni tendría la capacidad»). Reformular como condición.
3. **Fila duplicada de datos sensibles en el registro (probable)** - en Bases de Datos, F02 («La auditoría guarda datos sensibles») y F04 («El registro guarda credenciales o tokens») citan el mismo parámetro y el mismo caso V04. Unificar en una fila, en el flujo que escribe el registro, como en los otros dos patrones; si se conservan las dos, justificar la diferencia en el README.
4. **V07 de Bases de Datos depende de una regla del simulador (posible)** - `crit_v07` presenta la credencial real de administración desde `svc-lectura` y espera 401 porque el simulador liga la credencial al par servicio y rol. Una credencial de base real es portadora: quien la tiene se conecta. La fila F06 de elevación («la aplicación se conecta con la credencial de administración») queda cubierta por una propiedad que el modelo asume. Declarar el límite en el README (hoy dice que comprueba la configuración, no la base) o agregar una variante que distinga credencial robada de credencial correcta.
5. **Mitigación de F06 no coincide con lo que prueba V07 (posible)** - la mitigación dice «la credencial de administración solo la usa el servicio de migraciones»; V07 prueba que otro servicio es rechazado, no dónde se guarda esa credencial ni quién puede leerla. Ajustar la redacción de la mitigación o decir en el caso que el almacenamiento queda manual.

</details>

<details>
<summary>Details</summary>

## Modales de las fuentes en las cláusulas de PCI y de OWASP Database Security

La tanda exige conservar MUST y SHOULD. Las cláusulas de SP 800-57 cumplen: «concede permiso solo tras verificar» (9.1, «shall»), «todo acceso a una clave en claro debe poder rastrearse» (9.3, «shall») y «se sugiere» en 5.3.6. La de PCI 2.3.4 usa «debería», que es el registro correcto. Fallan las siguientes, todas confirmadas contra el texto de las fuentes.

PCI 2.1.2 dice «should be restricted to specifically authorized individuals, applications, and/or systems», y la cláusula de «Rol de destokenización separado» dice «debe quedar restringido». PCI 2.3.3 dice «should provide comprehensive and robust monitoring ... sufficient to detect and alert», y la de «Límite de destokenizaciones por identidad» dice «el monitoreo debe detectar y alertar». En 2.1.1 la primera frase es «must not» y «no debe ser computacionalmente factible» es fiel; la segunda («access to multiple token-to-PAN pairs should not allow...») quedó como «no deben permitir», sin distinguirla de la primera.

En Bases de Datos, OWASP Database Security dice «Database accounts should be: protected with strong and unique passwords, used by a single application» y «the account should not be the owner of the database». Las cláusulas de «Credencial propia por servicio y rol» y «Rol de escritura sin cambios de esquema» dicen «deben tener» y «no debe ser». En la misma hoja, «Database credentials should never be stored in the application source code» es un «should never» y se tradujo «no se guardan nunca», que es aceptable.

El README de Tokenización, en «Qué respalda cada cita y qué falta», dice que el suplemento «pide» que el comerciante no tenga la capacidad de recuperar el valor (2.2). El texto es una nota: para minimizar la presencia del dato en un entorno, «the merchant would not need or have the ability to retrieve the PAN». La cláusula de `parametros.json` lo redacta bien («no necesitaría ni tendría»); el README lo endurece. Como el parámetro es hipótesis y el suplemento es una norma de pago, conviene que el README no suba el grado.

## Filas STRIDE de Bases de Datos: registro con datos sensibles en dos flujos

Las filas de F02 y F04 existían antes de la tanda y el README las declara conservadas. Aun así, la tanda pide filas sin duplicar. F02 («resultado y auditoría», de B a C) y F04 («decisión y correlación», de B a L) describen la misma amenaza, que el registro guarde datos sensibles, con mitigación casi igual, el parámetro «Datos excluidos del registro» y el caso V04. En Gestión de Claves y en Tokenización esa fila vive solo en F04. Dejar una sola, en F04, que es el flujo que escribe en el registro, y quitar la de F02 con V04 intacto como caso de F04. Si se quiere conservar la de F02 porque la respuesta con resultado también puede arrastrar datos, la amenaza debe decir eso y distinguirse de la de F04.

## V07 y la credencial ligada al servicio en el simulador de Bases de Datos

El simulador guarda una credencial por par (servicio, rol) y rechaza con 401 la que no coincide con el par. `crit_v07` presenta la credencial real de administración y la de escritura desde `svc-lectura`, y espera 401. Con `credentials: shared`, el criterio falla, así que la variante defectuosa sí detecta el valor relajado. El límite es de modelo: una credencial de base es portadora, y un atacante que la obtiene se conecta como ese rol sin que nadie compare el servicio de origen. Por eso la fila F06 de elevación («la aplicación se conecta con la credencial de administración») queda cubierta en el simulador por una propiedad que una base real no ofrece. El README ya dice que el simulador «comprueba que `config.yaml` active las reglas del patrón, no que una base de producción las cumpla», y deja el almacenamiento de credenciales como manual. Falta aplicar esa salvedad de forma explícita a V07 y a la mitigación de F06, que afirma que la credencial de administración la usa solo el servicio de migraciones, algo que V07 no prueba.

</details>

<details>
<summary>Archivos cambiados</summary>

Diff completo: `git diff 8552564` en la rama `ola-08-datos`. Cada patrón tocó los mismos once archivos y una prueba nueva.

- `Gestión de Claves/Patrones/Separación de roles de administración y uso/`: README, Validacion, Baseline, arquitectura, casos, config, contrato, diagrama, parametros y politica ampliados; `pruebas/test_roles_simulado.py` nuevo (servicio de claves simulado).
- `Tokenización/Patrones/Bóveda reversible con permiso de destokenización/`: los mismos archivos ampliados; `pruebas/test_tokenizacion_simulado.py` nuevo (bóveda en memoria y HMAC de modelo).
- `Seguridad de Bases de Datos/Patrones/Roles separados y consultas parametrizadas/`: los mismos archivos ampliados; `pruebas/test_roles_sql_simulado.py` nuevo (SQLite en memoria con autorizador por rol).
- `.atlas/oscal/atlas-component-definition.json` y `Explorar/ATLAS.html`: regenerados.

</details>
