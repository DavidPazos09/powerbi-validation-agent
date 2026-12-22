# Backlog

Tareas pendientes, sin orden de entrega cerrado. Lo que está **verificado** y lo que no está en [`limitations.md`](limitations.md); lo ya entregado, en [`../CHANGELOG.md`](../CHANGELOG.md).

## Cuando terminen los desarrollos en curso
- [ ] **Tabla «Métrica desglosada por los campos que participan en su cálculo»: el valor se repite en cada fila.** Petición del mantenedor, a partir de un caso real.

  **Síntoma.** Con una métrica cuya fórmula filtra por algunos de los mismos campos que la tabla agrupa, la tabla muestra todas las combinaciones de esos campos, pero la columna de la métrica repite el mismo valor oficial en las filas, en vez de repartirse entre las combinaciones.

  **Causa (análisis de la fórmula; no se reprodujo en vivo).** Un `CALCULATE` **sustituye** el filtro de cada columna que nombra, de modo que una fila de otro grupo vuelve a calcular lo mismo. No es un fallo de la tabla: es lo que la fórmula pide. Una medida con filtros propios no se puede desglosar por esos mismos campos sin reescribirla.

  **Medición** (un modelo de producción de 180 métricas, análisis de texto heurístico): el 43 % (79) admitiría una versión derivada por fila con seguridad (agregaciones simples, `CALCULATE` sobre medidas simples con filtros sencillos, sumas de medidas simples). El resto (86) lleva `DIVIDE`, `FILTER`, `ALL`, `VAR/IF`, `SELECTEDVALUE`…, y ningún porcentaje es derivable: un ratio por fila no es el ratio del total repartido y las filas no suman el valor oficial. Además, 15 métricas dependen de un grupo de cálculo de formato y ya están marcadas `manual`.

  **Opciones estudiadas.**
  - **A. Valor derivado por fila** (la métrica restringida a cada combinación): es lo que se espera ver, pero exige reescribir la fórmula y solo es fiable en las derivables. Una cifra derivada presentada como si fuera la oficial es el peor fallo para una herramienta de validación.
  - **B. Recuento de registros por combinación**: siempre correcto y automático, pero no es la métrica.
  - **C. Valor oficial una sola vez, sin repetirlo en cada fila**: fiel y sencillo, pero no responde a «¿cómo se reparte?».

  **Recomendación (sin implementar).** B para todas las métricas, A solo cuando se pueda derivar con seguridad y rotulada «versión derivada», una **comprobación de que las filas suman el total oficial** (con aviso si no) y «valor por fila no disponible» en ratios y complejas. Antes de construirlo, **hacer un prototipo** con una métrica simple contra un modelo real: generar a mano la versión derivada, ejecutarla en Desktop y comprobar que suma el valor oficial.

  **Mínimo viable alternativo:** un aviso visible junto a la tabla («el valor se repite porque la fórmula filtra por estos campos»). **Hecho** en la plantilla 0.2.1 (ver `CHANGELOG.md`); el resto sigue pendiente.

  **Qué no se sabe todavía:** si la derivación automática funciona sobre un caso real, si las filas derivadas suman el valor oficial y qué fracción de las derivables lo cumple. El análisis con el caso real está en `docs/internal/` (no publicado).

## Aspecto y diseño
Hecho en el rediseño visual (ver `CHANGELOG.md`): sistema de diseño con tokens, tema propio, navegador de páginas, capturas en `docs/img/`.
- [x] ~~Nombre de métrica largo en la tarjeta «Métrica seleccionada»~~: resuelto mostrándolo en una tabla de una columna (ajusta el texto). Queda el corte con «…» en el segmentador y en la cabecera del desglose.
- [ ] **Sangría de la fórmula DAX**: la celda de tabla no conserva los espacios iniciales. Descartado con evidencia: los espacios Unicode (el motor DAX los rechaza con `Invalid token`) y los tabuladores (el motor los acepta pero la celda no los muestra). Solo quedaría explorar otro tipo de visual.
- [ ] **Panel «Filtros»**: comprobar en vista de lectura y en el servicio que queda oculto (en modo edición de Desktop sigue visible). Desde aquí no se puede: el ajuste generado es idéntico al que escribe Desktop y la documentación de Microsoft dice que oculta el panel a los lectores, pero el puente de Desktop no permite abrir la vista de lectura y la vista previa en el servicio exige un modelo publicado.
- [ ] **Estado «hover»** del navegador de páginas: el catálogo oficial lo lista, pero ninguna herramienta disponible permite simular el ratón; lo confirma una persona.
- [x] ~~Contraste de colores~~ medido (WCAG): todos los textos cumplen (mínimo 4,5; títulos y cifras grandes, 3). Único par bajo: el borde de las tarjetas sobre el lienzo (1,14 frente a 3 para componentes no textuales), decorativo; queda así a propósito.
- [x] ~~Texto alternativo~~ en todos los visuales (`general.altText`).
- [ ] Alto contraste del sistema y lector de pantalla reales (no probados).
- [ ] Más de dos páginas, otras resoluciones y otras tipografías (hoy Segoe UI / Consolas).
- [ ] Alinear cifras a la derecha en las cabeceras de las tablas cuyas columnas elige un parámetro de campo (hoy: cabecera a la izquierda, cifras a la derecha).
- [ ] Automatizar la captura de las páginas (bucle `reload` + `screenshot-all` como paso reproducible, sin datos de cliente).

## Modelos publicados
- [ ] **Informe «solo nombres y valores»** cuando el modelo es visible pero su definición está denegada (`no-formulas`): generar un modelo compuesto sobre el publicado. Hoy la tubería se detiene. Una prueba manual funcionó; falta generarlo y verificarlo, y asumir que no habrá fórmulas (las medidas remotas son `EXTERNALMEASURE`).
- [ ] **Verificar el modo `no-formulas`** con una cuenta de solo lectura (hoy solo con servicio simulado).
- [ ] **Aviso de desfase** entre un PBIP local y el modelo publicado: comparar medidas y avisar de las que difieren.
- [ ] **Aclarar la discrepancia de permisos**: `getDefinition` funcionó mientras `INFO.VIEW.MEASURES()` devolvía las medidas sin fórmula, y la documentación de Microsoft dice que ambas exigen escritura.
- [ ] Probar con cuentas invitadas de otros tenants y con modelos muy grandes (el tiempo máximo de espera de la operación es 180 s).

## Asistentes de IA
- [ ] Probar las skills y `AGENTS.md` con **Codex** y **Claude Code** (hoy solo contrastado con su documentación).
- [ ] Definición de «agente» para cada herramienta que lo admita (su formato y carpeta son propios de cada una).
- [ ] Ejecutar la tubería completa dentro de una sesión del asistente (requiere permisos de herramientas).

## Calidad
- [ ] Segundo y tercer modelo ajenos con **DirectQuery** para ampliar la cobertura de la tubería.
- [ ] Validar el esquema JSON remoto de PBIR cuando haya red (hoy solo validación estructural).
- [ ] Servicio de Power BI, RLS y usuarios distintos del propietario (`INFO.VIEW.MEASURES()` y medidas ocultas).
