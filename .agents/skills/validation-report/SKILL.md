---
name: validation-report
description: "Genera el informe PBIR de validación (.pbip + .Report) sobre un scaffold oficial, con selector, valor, fórmula DAX, desglose por campos e inspección de registros, enlazado al modelo de validación. Úsala tras validation-model."
metadata:
  version: 0.1.0
---

# validation-report

**Entrada** — `measures-catalog.json` + `validation-model-manifest.json` [+ `--initial-metric`, `--layout`]. **Salida** — `<name>.pbip`, `<name>.Report/`, `report-manifest.json`.

## Pasos
1. `python scripts/build_report.py --catalog <c> --model-manifest <out>/validation-model-manifest.json`
2. El script llama a `powerbi-report-author scaffold --offline` (base oficial) y escribe páginas/visuales desde `templates/validation-report/layout.json`.
3. Valida de inmediato: `powerbi-report-author validate <pbip> --no-schema` (0 errores esperados).

## Plantilla (genérica, sin marca ni datos de cliente)
Página 1 «Validación de métricas»: slicer de métrica (selección única) · cardVisual valor · cardVisual nombre · tableEx fórmula DAX ·
tableEx métrica por campos · nota Nivel 1/2. Página 2 «Inspección de registros»: slicer `Campos Modelo` + tableEx de registros.

## Reglas
- Estructuras de visual copiadas de las observadas en el informe de referencia (`fieldParameters` con `index/length`, proyección inicial real,
  filtro guardado del slicer). No inventes propiedades: ante duda usa `powerbi-report-author catalog describe` / `formatting`.
- `report-manifest.json` lista cada referencia semántica (tabla/columna/medida) para el tester.
- **El render y la apertura en Desktop NO están verificados por esta skill.**
- Mantén rutas cortas; el tester falla si alguna ruta generada supera 240 caracteres.
