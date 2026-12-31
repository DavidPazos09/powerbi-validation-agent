# Power BI Validation Agent

![version](https://img.shields.io/badge/versi%C3%B3n-v0.5.6%20(prueba%20de%20concepto)-orange)
![licencia](https://img.shields.io/badge/licencia-todos%20los%20derechos%20reservados-lightgrey)

Un agente de IA que **genera automáticamente una herramienta de validación de métricas** a partir de un modelo semántico de Power BI,
para que el cliente pueda ver, a nivel funcional, qué calcula cada métrica y con qué campos.

![Página de validación de métricas](assets/validation-page.png)

*Informe generado sobre un modelo sintético de demostración (datos ficticios). La métrica «Agentes conectados» lee una fecha y una hora que se eligen en el panel de filtros, que no sale en la captura.*

## Estado del proyecto

**Este repositorio es el portal público del proyecto: documentación, arquitectura a alto nivel y demostraciones.**

- **El motor es privado.** El código, las instrucciones del agente, las plantillas y las pruebas no se publican; aquí solo se describe qué hace la herramienta y cómo está planteada.
- **Versión actual: v0.5.6**, prueba de concepto. La v0.5.0 fue la primera versión que se documentó desde la edición privada; la v0.5.1 corrige una comprobación de la herramienta y no cambia el informe generado; la v0.5.2 hace que la franja avise cuando su propia comprobación demuestra poco; la v0.5.3 añade un paso opcional para que el desglose no falle con columnas de millones de valores en un origen DirectQuery; la v0.5.4 recoge todo lo anterior en una versión del motor y no cambia lo que muestra el informe; la v0.5.5 deja una sola columna de valor en la tabla de desglose; la v0.5.6 hace que el desglose de una métrica que cuenta registros contra una ventana de fechas y horas conserve una fila por registro, y que los filtros del panel admitan varios valores. Algunas de sus funciones son experimentales y se indican como tales.
- **Lo que se mantiene aquí:** qué hace la herramienta, capturas y demostraciones con datos ficticios y la evolución de las versiones.

## El problema

Validar una métrica con el cliente suele significar abrir el modelo, leer el DAX, localizar los campos implicados y contrastar cifras a mano.
Es lento, se repite en cada modelo y depende de quién lo haga. La herramienta automatiza la preparación para que la conversación con el cliente sea sobre el
resultado y no sobre cómo llegar a él.

## Qué hace

A partir de un modelo de Power BI genera un informe independiente donde se puede:

- **Elegir una métrica** de una lista y ver su **valor** actual.
- Leer su **fórmula DAX** tal como está en el modelo, con el nombre de la métrica elegida como título.
- Ver la métrica **desglosada por los campos que participan** en su cálculo y **comprobar si las filas suman el valor de la tarjeta**.
- **Inspeccionar los registros** de los campos que se elijan.

Además:

- **Trabaja en solo lectura.** No modifica el modelo de origen; esto se comprueba en cada ejecución.
- **Acepta tres orígenes:** un proyecto de Power BI, una instancia abierta de Power BI Desktop, o un modelo publicado en un área de trabajo.
- **Se adapta al tamaño de página** (por ejemplo 1280×720 o 1920×1080), manteniendo las proporciones.
- **Cuida la accesibilidad:** texto alternativo en todos los elementos, contraste de color medido y comprobado con lector de pantalla y alto contraste.

## Una página pensada para lo que se valida

La primera página da el protagonismo a lo que se contrasta: la fórmula, el desglose y la comprobación. Se organiza en dos columnas:

- **Columna izquierda, estrecha:** el valor de la métrica arriba, el selector de métricas debajo y una nota que explica cómo usar la página.
- **Columna derecha, ancha:** la fórmula DAX (su título es el nombre de la métrica elegida, completo aunque sea largo), la tabla de desglose y, bajo la tabla, la franja que dice si las filas cuadran con el valor.

Entre la fórmula, el desglose y la franja ocupan ahora cerca del 64 % del área de la página, frente a cerca del 40 % en la versión anterior (medido sobre el diseño de 1280×720).

## Reparto de la métrica por fila y comprobación (opción experimental)

En una tabla de desglose, una métrica cuya fórmula fija por su cuenta el filtro de uno de los campos (por ejemplo «ventas solo de Bebidas») repetía **el mismo valor en todas las filas**,
y las filas sumaban mucho más que el valor de la tarjeta. No era un error: es lo que pide la fórmula. Pero confundía a quien la revisaba.

La opción experimental añade:

- **Una sola columna de valor, «Valor por fila»,** que muestra cada fila con la parte de la métrica que le corresponde, de modo que **las filas suman el valor de la tarjeta**. Sustituye a la columna de la propia métrica, que repetía el mismo valor en cada fila cuando la fórmula fija su filtro y a veces no cuadraba. En una métrica que no se puede sumar, o que devuelve texto, la columna muestra el valor propio de cada fila, con el formato de la métrica (entero, porcentaje, texto). Sin la opción, la tabla sale como siempre.
- **Una franja de comprobación** que reacciona a los filtros del informe y dice una de cuatro cosas: *las filas suman*, *las filas no suman*
  (suele indicar que la fórmula ignora o fija un filtro del informe), *no aplica* o *sin datos con este filtro*. Si solo queda una fila, avisa de que la comprobación no demuestra nada.
- **Un aviso cuando la comprobación demuestra poco.** Si el único campo del desglose es la propia columna que la métrica suma o cuenta (por ejemplo, el recuento de un identificador repartido por ese identificador), las filas suman por construcción. La franja sigue diciendo *las filas suman* y añade que la comprobación se ha hecho sobre un único campo, que la coincidencia no valida por completo la lógica de la métrica y que, para una validación funcional, conviene revisar los registros y el origen de datos de ese campo. Si el desglose tiene una sola fila manda el aviso anterior (no se muestran los dos a la vez). Cuando la métrica tiene otros campos, la comprobación ya no reparte por la columna que solo suma o cuenta; la tabla de desglose sigue mostrando todos los campos.
- **Desgloses que no caben en la consulta (paso opcional, orígenes DirectQuery).** Una columna con un millón de valores distintos o más (por ejemplo, el identificador que cuenta una métrica) supera el límite de filas de una consulta DirectQuery y la tabla de desglose de esa métrica falla. Una herramienta de solo lectura mide cuántos valores distintos tiene cada columna del desglose; al generar de nuevo el informe con ese resultado, esas columnas se quitan del desglose de las métricas afectadas y, si no queda ninguna, la tabla muestra una sola fila con el valor total y la franja lo explica. Sin ese paso el informe sale como siempre. En un modelo real con DirectQuery (182 métricas) afectaba a 17 y, tras el cambio, 15 cargan; las otras 2 son lentas por sí mismas, y quien valida las acota con los filtros del informe. Comprobado por el agente en Power BI Desktop; las capturas de la tabla de una sola fila, del texto nuevo y de la nota de la franja las ha revisado una persona y las ha dado por correctas.
- **Un texto propio para las métricas derivadas** (un cociente, ratio o porcentaje de otras métricas): explica que se calculan a partir de otras, nombra cuáles y
  cómo validarla (revisar esas métricas por separado y comprobar que la operación entre ellas es correcta), en lugar de un genérico «no aplica».

![Reparto por fila y franja de comprobación](assets/reparto-page.png)

*Una métrica que se puede sumar: las filas suman el valor de la tarjeta y la franja lo confirma. Modelo sintético, datos ficticios.*

![Métrica derivada](assets/derived-page.png)

*Una métrica derivada (un cociente de otras dos): la franja explica por qué sus filas no suman el total y qué revisar. Modelo sintético, datos ficticios.*

Las métricas que no se pueden sumar (ratios, promedios, mínimos y máximos) **no se reparten**: la columna muestra el valor propio de cada fila y la franja lo dice.

## Métricas que leen una selección: panel de filtros (opción experimental)

Algunas métricas **leen una selección** de tablas que no se relacionan con los datos: una fecha y una hora, por ejemplo, con las que la métrica cuenta cuántos agentes estaban conectados en ese instante.
Agrupar el desglose también por esos campos multiplicaría las combinaciones (en el ejemplo sintético, 144.000 para unas 970 filas con valor) y en un modelo con DirectQuery podría superar el límite de filas de la consulta.

Con la opción experimental:

- **Esas columnas salen del desglose.** Se deciden de forma conservadora: ante la duda, una columna sigue siendo un dato.
- **El informe muestra el panel de filtros nativo, plegado y con el estilo del informe**, con un filtro de **selección múltiple por cada parámetro y sin nada preseleccionado**: lo elige quien valida, para que una selección olvidada no cambie una métrica sin avisar.
- **La franja decide por lo que hace la métrica**, sin exigir todos los parámetros: sin valor y sin filtros pide elegir los que necesite; con filtros pero sin resultado para esa combinación lo dice y sugiere probar otros valores; con valor compara el desglose con la tarjeta, dice cuántos parámetros se han elegido y recuerda quitar los filtros al terminar, porque afectan a las demás métricas.

- **El título de la tabla de desglose nombra lo elegido en el panel** (en la captura, «Filtros elegidos: 14/01/2026 · 14»; si un filtro lleva varios valores dice «varios», y si no hay filtros no añade nada). Las fechas se escriben con un formato fijo, no con el de la cultura del modelo.
- **Una métrica que cuenta registros contra una ventana conserva una fila por registro.** Cuando la fórmula borra por su cuenta los filtros de las filas del desglose, todas las filas mostraban el total (en un modelo real con DirectQuery, 187.404 filas con el mismo valor). Ahora el generador decide, para cada métrica, cómo desglosarla: usa la selección en una tabla sin relación con los datos, o reescribe solo la copia oculta que reparte el valor para que cada fila conserve su registro, o, si la fórmula borra los filtros de una forma que todavía no se ha estudiado, deja el desglose como estaba y avisa. **El valor de la tarjeta y la fórmula que se muestra no cambian.** Los registros que se listan son los que intersectan la ventana elegida, también los que empezaron antes o terminan después, con un valor por registro; la franja puede decir que las filas no suman cuando la tarjeta cuenta personas distintas y una persona tiene varios registros.

La captura del principio es de esta versión: el informe sintético con tablas de parámetros, con la fecha y la hora ya elegidas.

## Arquitectura a alto nivel

Un **agente orquestador** coordina cinco etapas especializadas. Cada una recibe el resultado de la anterior y, entre ellas, el trabajo
lo hacen procesos deterministas, no el modelo de lenguaje: así el resultado es repetible.

```mermaid
flowchart LR
    A[Modelo de Power BI] --> B[1. Inspección]
    B --> C[2. Catálogo de métricas]
    C --> D[3. Modelo de validación]
    D --> E[4. Informe]
    E --> F[5. Pruebas]
    F --> G[Informe de validación listo para abrir]
```

Principios de diseño:

- **Solo lectura** sobre el origen, con comprobación de que no ha cambiado.
- **Resultados repetibles:** la misma entrada produce los mismos ficheros.
- **Evidencia honesta:** la herramienta no afirma lo que no ha comprobado y distingue lo automático, lo comprobado por una persona y lo no verificado.
- **Nada del cliente en el repositorio:** el proyecto nunca incluye datos ni nombres de modelos reales.

## Tecnologías y metodología

- **Power BI:** proyectos PBIP/PBIR, definiciones TMDL, DAX, parámetros de campo, conexión de solo lectura a áreas de trabajo.
- **Python** (solo biblioteca estándar) y **PowerShell**, con las herramientas oficiales de Microsoft para crear y automatizar informes.
- **Agentes de IA:** un orquestador con cinco *skills* y reglas de parada explícitas.
- **Calidad:** más de 160 pruebas automáticas, una auditoría previa a cada publicación, integración continua, versionado semántico y changelog por versión.

## Resultados

![Página de inspección de registros](assets/records-page.png)

*Informe generado sobre el modelo sintético de demostración, con datos ficticios.*

## Evolución

| Versión | Qué aportó |
|---|---|
| v0.1.0 | Primera tubería completa: selector de métricas, valor, fórmula, desglose e inspección de registros. |
| v0.2.0 | Modelos publicados en un área de trabajo, en solo lectura y con comprobación previa de permisos. |
| v0.3.0 | Rediseño visual (tema propio, navegación entre páginas) y corrección de un fallo de apertura con métricas de varios campos. |
| v0.3.1 | Nombres de métrica largos visibles completos y página de registros con varios campos preseleccionados. |
| v0.3.2 | Aviso explicativo bajo el desglose, texto alternativo en todos los elementos y comprobación de contraste. |
| v0.3.3 | La fórmula se ve también en el servicio de Power BI; panel de filtros y estado de los botones verificados. |
| v0.4.0 | Tamaño de página configurable (1920×1080), páginas ocultas con navegación por botones y orden de teclado corregido. |
| v0.5.0 | Primera versión de la edición privada: página de validación en dos columnas con más espacio para la fórmula, el desglose y la comprobación; reparto de la métrica por fila y franja de comprobación; explicación de las métricas derivadas; y panel de filtros para las métricas que leen una selección. Las tres últimas son experimentales. |
| v0.5.1 | Corrige una comprobación de la propia herramienta que daba un fallo falso con un modelo sin columnas de parámetro. El informe generado no cambia. |
| v0.5.2 | La franja de comprobación avisa cuando su comprobación demuestra poco (el único campo es la columna que la métrica suma o cuenta) y deja de repartir por esa columna cuando hay otros campos. Las capturas no cambian. |
| v0.5.3 | Paso opcional que mide el tamaño de las columnas del desglose y quita las que superan el límite de filas de un origen DirectQuery; la franja explica la métrica que se queda sin campos. Las capturas no cambian. |
| v0.5.4 | Versión del motor que reúne los cambios anteriores de la franja y del paso opcional de tamaños; no cambia lo que muestra el informe ni el diseño. |
| v0.5.5 | La tabla de desglose con la opción de reparto deja una sola columna de valor, «Valor por fila», que conserva el texto y el formato de cada métrica. Las cuatro capturas se han rehecho y las ha revisado una persona. |
| v0.5.6 | Una métrica que cuenta registros contra una ventana de fechas y horas conserva una fila por registro en el desglose; los filtros del panel admiten varios valores; el título de la tabla nombra los filtros elegidos. Se ha rehecho la captura de la página de validación y la ha revisado una persona. |

## Verificación funcional

| Comprobado automáticamente | Comprobado por una persona | No verificado |
|---|---|---|
| Más de 450 pruebas, estructura del modelo y del informe, consultas de solo lectura sobre los modelos generados, origen intacto, resultados repetibles; las capturas de este portal se rehacen todas juntas y una prueba falla si el diseño cambia sin recapturarlas | **En Power BI Desktop:** apertura con distintos modelos (sintético y reales, con y sin DirectQuery); el selector cambia valor, nombre y fórmula; el reparto y la franja (modelo sintético y un modelo real con DirectQuery); **el diseño de dos columnas de la v0.5.0 con el modelo sintético**. **En el servicio de Power BI, cuenta propietaria y con el diseño anterior al de dos columnas:** la fórmula; el panel de filtros plegado y con estilo, los filtros de selección única y los textos de la franja; el orden de teclado; la navegación entre páginas; lector de pantalla y alto contraste | **El diseño de dos columnas en el servicio de Power BI** y con el modelo de parámetros (las capturas de ese modelo las ha revisado quien las tomó, no una segunda persona); el tamaño 1920×1080 con ese diseño (solo se ha comprobado que las posiciones escalan); otras cuentas, otros tenants y seguridad por filas; un modelo real con DirectQuery en el servicio y su límite de filas; **el panel de filtros de selección múltiple en Power BI Desktop y en el servicio**; que una persona vea en pantalla el informe generado de una métrica de ventana; uso con otros asistentes de IA; render automático |

**Limitaciones conocidas:** la inspección de registros muestra filas pero **no reproduce los filtros propios de la medida**, por eso el desglose lleva una franja de comprobación o, sin la opción de reparto, un aviso fijo; el selector, más estrecho, **corta los nombres de métrica de más de unos 27 caracteres** (el título de la fórmula muestra siempre el nombre completo de la elegida); una fórmula larga se ve con barra de desplazamiento y no conserva la sangría en la tabla; las **métricas no sumables no se reparten**; en un modelo con DirectQuery, una columna con **más de un millón de valores distintos** hace fallar la tabla de desglose de esa métrica salvo que se use el paso opcional de medir tamaños (que no cubre dos columnas que juntas superen el límite ni las métricas lentas por sí mismas); el **rendimiento en modelos con muchas métricas** está por resolver; las fórmulas que borran los filtros de una **columna** (no de toda la tabla) o usan `ALLSELECTED` **no se reescriben todavía**: su desglose queda como antes, con un aviso; la lista por registro de una métrica sobre una tabla DirectQuery de millones de filas no sale cuando el valor por fila lo calcula la propia medida, y con un día sin hora la tabla puede tardar minutos en cargar (137 s medidos en un modelo real).

## Lo que aprendí construyéndolo

- **«El archivo es válido» no significa «se abre»**: una primera versión pasaba el validador de Microsoft y Power BI Desktop la rechazaba. Abrirla, con una persona, sigue siendo obligatorio.
- **Lo que funciona en Desktop puede fallar en el servicio**: la fórmula salía en blanco al publicar; se descubrió abriendo el informe publicado y se resolvió con una copia de respaldo claramente rotulada.
- **Un fallo de apertura solo aparecía con determinadas métricas**: se reprodujo, se corrigió y se protegió con una prueba.
- **La accesibilidad se comprueba usándola**: el orden del teclado resultó ser el inverso en el servicio.
- **Un total que no cuadra no siempre es un error**: una columna que repite el mismo valor en todas las filas puede ser exactamente lo que pide la fórmula. La herramienta ahora lo explica en lugar de dejar que el usuario lo descubra.
- **Las capturas también caducan**: tras un rediseño quedaron imágenes con el diseño anterior sin que nadie lo notara. Ahora se rehacen todas juntas y una prueba falla si no se recapturan.

## Licencia

Todos los derechos reservados (ver [`LICENSE`](LICENSE)). Este repositorio contiene solo documentación e imágenes; el motor que describe no está publicado.
Power BI y Microsoft son marcas de Microsoft Corporation; este proyecto no está afiliado ni respaldado por Microsoft.
