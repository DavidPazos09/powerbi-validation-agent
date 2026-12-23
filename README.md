# Power BI Validation Agent

![version](https://img.shields.io/badge/c%C3%B3digo%20p%C3%BAblico-v0.4.0%20(congelado)-orange)
![License: MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)

Un agente de IA que **genera automáticamente una herramienta de validación de métricas** a partir de un modelo semántico de Power BI,
para que el cliente pueda ver, a nivel funcional, qué calcula cada métrica y con qué campos.

![Página de validación de métricas](assets/validation-page.png)

## Estado del proyecto

**Este repositorio es el portal público del proyecto: documentación, arquitectura a alto nivel y demostraciones.**

- **Hasta la v0.4.0** el código se publicó aquí bajo licencia MIT. Esa edición base queda **congelada como referencia histórica abierta**:
  las etiquetas `v0.1.0` a `v0.4.0`, sus releases y el historial siguen disponibles y no se modifican.
- **A partir de la v0.5.0 el desarrollo del motor es privado.** El código, las instrucciones del agente y las plantillas dejan de
  evolucionar en este repositorio y no se publican nuevas versiones del código.
- **Lo que se mantiene aquí:** qué hace la herramienta, cómo está planteada a nivel general, capturas y demostraciones con datos
  ficticios y la evolución de las versiones.

## El problema

Validar una métrica con el cliente suele significar abrir el modelo, leer el DAX, localizar los campos implicados y contrastar cifras a mano.
Es lento, se repite en cada modelo y depende de quién lo haga. La herramienta automatiza la preparación para que la conversación con el cliente sea sobre el
resultado y no sobre cómo llegar a él.

## Qué hace

A partir de un modelo de Power BI genera un informe independiente donde se puede:

- **Elegir una métrica** de una lista y ver su **valor** actual.
- Leer su **fórmula DAX** tal como está en el modelo.
- Ver la métrica **desglosada por los campos que participan** en su cálculo.
- **Inspeccionar los registros** de los campos que se elijan.

Además:

- **Trabaja en solo lectura.** No modifica el modelo de origen; esto se comprueba en cada ejecución.
- **Acepta tres orígenes:** un proyecto de Power BI, una instancia abierta de Power BI Desktop, o un modelo publicado en un área de trabajo.
- **Se adapta al tamaño de página** (por ejemplo 1280×720 o 1920×1080), manteniendo las proporciones.
- **Cuida la accesibilidad:** texto alternativo en todos los elementos, contraste de color medido y comprobado con lector de pantalla y alto contraste.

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
- **Calidad:** más de 80 pruebas automáticas, una auditoría previa a cada publicación, integración continua, versionado semántico y changelog por versión.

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
| v0.5.0 | Desarrollo privado. |

## Verificación funcional

| Comprobado automáticamente | Comprobado por una persona | No verificado |
|---|---|---|
| Más de 80 pruebas, estructura del modelo y del informe, consultas de solo lectura sobre los modelos generados, origen intacto, resultados repetibles | Apertura en Power BI Desktop con distintos modelos (sintético y reales, con y sin DirectQuery); el selector cambia valor, nombre y fórmula; la fórmula se ve en el servicio; el panel de filtros queda oculto para el lector; la navegación entre páginas; tamaño 1920×1080; lector de pantalla y alto contraste | Orden de teclado tras su corrección; cuentas de solo lectura, otros tenants y seguridad por filas; uso con otros asistentes de IA; render automático |

**Limitaciones conocidas:** la inspección de registros muestra filas pero **no reproduce los filtros propios de la medida**, por eso el desglose lleva un aviso; la sangría de las fórmulas largas no se conserva en la tabla.

## Lo que aprendí construyéndolo

- **«El archivo es válido» no significa «se abre»**: una primera versión pasaba el validador de Microsoft y Power BI Desktop la rechazaba. Abrirla, con una persona, sigue siendo obligatorio.
- **Lo que funciona en Desktop puede fallar en el servicio**: la fórmula salía en blanco al publicar; se descubrió abriendo el informe publicado y se resolvió con una copia de respaldo claramente rotulada.
- **Un fallo de apertura solo aparecía con determinadas métricas**: se reprodujo, se corrigió y se protegió con una prueba.
- **La accesibilidad se comprueba usándola**: el orden del teclado resultó ser el inverso en el servicio.

## Licencia

El código publicado hasta la v0.4.0 se rige por la licencia MIT (ver [`LICENSE`](LICENSE)). Power BI y Microsoft son marcas de Microsoft Corporation;
este proyecto no está afiliado ni respaldado por Microsoft.
