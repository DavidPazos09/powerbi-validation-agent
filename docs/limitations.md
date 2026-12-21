# Limitaciones y estado de verificación (v0.1)

Lo que **no** está probado o no se soporta. Este documento manda sobre cualquier otro texto del repositorio.

## Pendiente de verificar
| Pendiente | Motivo / cómo cerrarlo |
|---|---|
| Validación del esquema JSON remoto de PBIR | Si la red no alcanza `developer.microsoft.com/json-schemas`, `powerbi-report-author validate` solo hace comprobaciones estructurales (`--no-schema`). El tester lo avisa (S15). |
| Render automático de los visuales | No hay pruebas automáticas de render: la apertura, el segmentador y el aspecto los confirmó una persona. Para capturas: `powerbi-desktop screenshot-all`. |
| Modelos remotos y modelos compuestos | No soportados (ver límite 3). |
| Servicio de Power BI, RLS y otros usuarios | Solo se probó en Desktop con el propietario del modelo (ver límite 5). |

## Lo que sí está verificado (con su evidencia)
Tres modelos: uno **sintético** (incluido en el repositorio), uno de **producción con DirectQuery** a una base SQL en Azure y otro de **producción solo Import** desde ficheros Excel.

- **Apertura en Power BI Desktop 2.161**: confirmada por una persona en los tres modelos (M1), así como el funcionamiento del segmentador y el render (M2/M3).
- **Sintético**: con el PBIP abierto, el tester ejecutó DAX de solo lectura sobre el modelo generado: todas las medidas devuelven un valor único (D1), valores idénticos entre catálogo y modelo (D2), filas de los 3 parámetros de campo = catálogo (D3), nombre y fórmula resueltos (D4).
- **Producción con DirectQuery**: barrido **completo** de todas las métricas con DAX de solo lectura sobre el modelo generado (timeout de 45 s por consulta). D1: todas devuelven un valor único salvo 2 medidas muy pesadas que agotan el tiempo **sin filtro de fechas** (iteran por fecha sobre DirectQuery); con un filtro de un día respondieron en pocos segundos y coinciden con su expresión (verificadas solo para esa fecha). D2: todas las ejecutadas dan valor idéntico al de la medida del modelo. D3 y D4 correctos. Valores contrastados por una persona en el informe para varias métricas.
- **Producción solo Import**: la tubería lo procesa de extremo a extremo con comprobaciones estáticas en `pass` (origen intacto por hash; parser TMDL de Microsoft correcto). Su ejecución destapó **dos fallos propios**, ya corregidos y con tests:
  1. El check `S5b` marcaba como error columnas `Tabla[Col]`, que sí son válidas en modelos de Desktop. La regla se acotó a nombres sin ningún corchete (contrastada con tres modelos reales).
  2. Las referencias a columnas que la propia medida define (`ADDCOLUMNS(..., "Alias", ...)` → `[Alias]`) se tomaban por rotas y degradaban medidas a `manual` sin motivo. Ahora se reconocen como alias locales; las restantes `manual` usan `TREATAS`.

  Sin acceso al origen de datos solo se validó a nivel de estructura y fórmula (ver sección siguiente).
- **Lección**: la primera versión del modelo sintético NO abría (`PFE_TM_RELATIONSHIP_END_COLUMN_INVALID`): las columnas de tablas calculadas deben enlazarse con corchetes (`sourceColumn: [Col]`). El parser TMDL de Microsoft lo había aceptado, así que **«TMDL válido» ≠ «abre en Desktop»**. Se añadió el check estático S5b (probado con un caso negativo). Siguen sin detectarse otros fallos que solo el motor de Desktop descubre: abrir el PBIP sigue siendo obligatorio (M1).
- TMDL generado aceptado por `TmdlSerializer` de Microsoft en los tres modelos.
- Filas `NAMEOF` de los 3 parámetros de campo evalúan en el motor y coinciden con el catálogo.
- Medidas dinámicas de nombre/DAX probadas con las expresiones exactas generadas (incluye medida oculta y nombre con comillas simples).
- Origen intacto: hash sha256 del árbol de definición antes/después + guardia de rutas.
- Idempotencia: dos ejecuciones → árboles de ficheros idénticos byte a byte.

## Alcance de la validación sin acceso al origen de datos
Un PBIP **no incluye datos**: al abrirlo hay que actualizar, y la actualización necesita permisos en el origen (p. ej. una base SQL en Azure, ficheros en SharePoint).
Si el usuario no tiene acceso, la actualización se queda «evaluando» y las tablas permanecen vacías. Eso **no impide validar la herramienta**, pero cambia lo que se puede afirmar:

| Se valida sin datos | NO se valida sin datos |
|---|---|
| El PBIP abre en Desktop y el modelo carga | **El valor numérico** de cada métrica (sobre tablas vacías una medida devuelve blanco, que no prueba nada) |
| El segmentador cambia el nombre y la **fórmula DAX** mostrada | Que el desglose por campos muestre filas reales |
| `D3`: los 3 parámetros de campo evalúan con las filas del catálogo | `D1`/`D2` con valores: igualdad catálogo ↔ modelo sobre datos reales |
| `D4`: nombre y fórmula resueltos con las expresiones generadas | Rendimiento y timeouts de las medidas |

Criterio adoptado (decisión del propietario del proyecto, 20-dic-2026): para un modelo cuyo origen no es accesible, la prueba se da por **superada a nivel de estructura y fórmula**;
la validación de **valores** exige acceso al origen y se anota como no realizada. Los modelos probados con acceso a datos sí tienen valores contrastados.

## Límites funcionales
1. **Dependencias medida→campo inferidas** de texto DAX (escáner heurístico, no un motor DAX). Precisión y exhaustividad ≈ 98,9 % frente a un catálogo curado a mano; use `fieldOverrides`.
2. **Nivel 2 (registros)**: mostrar filas **no reproduce** filtros, relaciones inactivas, `CALCULATE`, `USERELATIONSHIP`, `TREATAS`, iteradores ni grupos de cálculo.
   El catálogo marca `partial`/`manual`; esos casos requieren verificación humana. El desglose por campos usa un respaldo (`table-fallback`) para `COUNTROWS(Tabla)`.
3. **Modelos remotos** (`byConnection`) no se soportan **como origen directo**: se necesita el TMDL. Dos formas de obtenerlo: el PBIP del modelo, o descargarlo del servicio con `--workspace/--model` (límite 12).
   Un **informe compuesto** (DirectQuery a un modelo publicado) que muestre solo nombres y valores **no lo genera esta tubería**: en un modelo compuesto las medidas remotas son `EXTERNALMEASURE` y no hay fórmula que leer.
4. **Modelo `model.bim` (TMSL)** no soportado (convertir a TMDL).
5. **`INFO.VIEW.MEASURES()`** devuelve medidas ocultas en Desktop con el propietario; en el servicio, con RLS o con otro usuario **no verificado**. Las medidas ocultas aparecen en el selector por defecto.
6. Medidas **no escalares** (texto, tablas) pueden ser seleccionables hasta que D1 las detecte; excluya con `excludeNamesRegex`. Medidas muy pesadas sin filtro (DirectQuery) aparecen como `TIMEOUT` en D1 (aviso, no fallo).
7. Mismas tablas de validación en nombre que el modelo ⇒ bloqueo (`NAME_COLLISION`); resuélvalo con `tableNames`.
8. La **copia de trabajo conserva particiones, parámetros y nombres de servidor** del origen. No se puede publicar; no contiene credenciales pero sí topología.
9. Rutas: PBIR/TMDL anidados superan fácilmente 260 caracteres (`WinError 206`). El proyecto **debe vivir en una ruta corta**; el orquestador rechaza salidas demasiado largas.
10. DAX: `run_dax.ps1` solo acepta `localhost` y solo `EVALUATE`/`DEFINE`; usa el cliente ADOMD de Power BI Desktop (instalación de la Store: `WindowsApps`), por lo que necesita Desktop instalado.
11. **Asistente de IA (agente + skills)**: las instrucciones del orquestador están en `AGENTS.md` y las 5 skills en `.agents/skills/<nombre>/SKILL.md`.
    - **Verificado** con un único asistente corporativo interno (no distribuido): reconoció un agente construido sobre estos ficheros, citó sus reglas tal como están escritas,
      listó las 5 skills y confirmó tener `AGENTS.md` en contexto. Es una autodeclaración del modelo, pero reproduce contenido que solo existe en esos ficheros.
      En esa misma prueba, ese asistente **no cargó las skills desde `.agents/skills`** (solo desde su propia carpeta), así que cada herramienta requiere su ruta.
    - **No verificado**: el uso con Codex ni Claude Code (las rutas se contrastaron solo con su documentación: Codex `.agents/skills` y `AGENTS.md`; Claude Code `.claude/skills` y `.claude/agents`);
      que un asistente ejecute la tubería completa en una sesión (requiere permisos de herramientas); ni el comportamiento ante la parada por varias instancias de Desktop.
    - **No se incluye una definición de «agente»**: su formato (campos y carpeta) es propio de cada herramienta.
    - Sin dar confianza al proyecto, muchos asistentes no cargan skills ni ficheros de contexto del repositorio.
12. **Modelos publicados (`--workspace` / `--model`)**, con su evidencia y sus límites:
    - **Verificado en un servicio real** (un modelo de producción en un área de pruebas, solo lectura, con la cuenta de la persona que lo probó): la tubería completa (`fetch` → inspect → catalog → model → report → test) terminó con veredicto `PASS-WITH-PENDING` y 0 fallos; las fórmulas del modelo descargado coinciden en 178 de 180 medidas con las del PBIP local del mismo modelo (las 2 distintas se deben a desfase del PBIP local).
    - **El PBIP generado desde el servicio abre en Power BI Desktop** (confirmado por una persona): el segmentador cambia valor y fórmula DAX de las métricas, y la página de inspección de registros funciona.
    - **Solo con servicio simulado** (CI): resolución por nombre y por GUID, ambigüedad, operación de larga duración, denegado (403/404), guardia de solo lectura (escrituras, borrados, refresco, otros hosts y hosts parecidos), rutas fuera de la carpeta, token no escrito y TLS no desactivado.
    - **Se sondea el permiso, no se deduce del rol.** La documentación de Microsoft dice que `getDefinition` exige lectura y escritura y que `INFO.VIEW.MEASURES()` solo da la fórmula con escritura. En la prueba, `getDefinition` funcionó mientras la consulta DAX devolvía las medidas **sin** fórmula; esa discrepancia **no se explicó**. Tampoco pudo consultarse el rol exacto (la lista de roles exige ser administrador).
    - **Una denegación no prueba falta de rol.** En una prueba anterior, `getDefinition`, la consulta DAX y XMLA se denegaron a la vez, y la causa fue que se habían retirado los permisos del área ese mismo día. Un 403/404 solo dice «con esta cuenta, ahora, no».
    - **No verificado**: el uso con una cuenta que solo tenga lectura (modo `no-formulas`), el comportamiento con cuentas invitadas de otros tenants distintos del probado y con modelos de mucho tamaño (el tiempo máximo de espera de la operación es 180 s).
    - **Entorno**: detrás de un proxy corporativo que inspecciona TLS hizo falta `--ca-bundle`. Sin él, la conexión falla con `CERTIFICATE_VERIFY_FAILED`; la verificación nunca se desactiva.
    - **No se genera el informe «solo nombres y valores»** (modo B, compuesto sobre el modelo publicado). Se probó a mano con un modelo base compuesto creado en Desktop y funcionó (valor y nombre cambian al elegir una métrica), pero **generarlo desde cero no está implementado ni verificado**.

## Dependencias de versión
Power BI Desktop 2.161.x (Store) · `@microsoft/powerbi-report-authoring-cli` 0.5.0 (Public preview) · `@microsoft/powerbi-desktop-bridge-cli` 1.1.0 ·
Node 26.15 · Python 3.12 · esquemas: pbip 1.0.0, pbir `definition.pbir` 4.0, report 3.3.0 (scaffold; Desktop escribe 3.5.0), page 2.1.0, visualContainer 2.15.0,
pagesMetadata 1.1.0 · TMDL `compatibilityLevel` heredado del origen (1600–1606 en los modelos probados).
