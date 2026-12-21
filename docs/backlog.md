# Backlog

Tareas pendientes, sin orden de entrega cerrado. Lo que está **verificado** y lo que no está en [`limitations.md`](limitations.md); lo ya entregado, en [`../CHANGELOG.md`](../CHANGELOG.md).

## Cuando terminen los desarrollos en curso
- [ ] **Afinar la tabla «Métrica desglosada por los campos que participan en su cálculo»** (página de validación). Petición del mantenedor; el alcance se define cuando se retome.
  Puntos que ya se conocen y pueden ser candidatos (no son requisitos acordados):
  - los campos se **infieren** del texto DAX (≈ 98,9 % de coincidencia con un catálogo curado a mano); revisar los casos que fallan y ampliar `fieldOverrides`;
  - para medidas como `COUNTROWS(Tabla)` se usa una columna de respaldo (`table-fallback`), que puede no ser la más útil;
  - en las medidas `partial` y `manual` mostrar filas **no reproduce** el valor: valorar cómo avisarlo en la propia tabla y no solo en el catálogo;
  - orden, formato y anchura de las columnas.

## Aspecto y diseño
- [ ] **Mejorar y cuidar el aspecto visual** del PBIP generado (plantilla `templates/validation-report/layout.json` y tema). Debe mantenerse genérico (sin marca ni datos de cliente) y cada cambio de propiedades debe contrastarse con `powerbi-report-author catalog describe` y abrirse en Desktop.
- [ ] Capturas automáticas de las páginas (`powerbi-desktop screenshot-all`) como evidencia del render; hoy el render lo confirma una persona.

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
