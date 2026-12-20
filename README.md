# Power BI Validation Agent (v0.1 — prueba de concepto)

Arnés agentic (un orquestador + cinco skills + scripts deterministas) que, a partir de un modelo semántico de Power BI,
genera un **PBIP independiente** con una herramienta de validación de métricas: selector de medidas, valor, fórmula DAX,
desglose por campos que participan e inspección de registros. **No modifica el modelo de origen.**

> **Requisito de datos:** el PBIP generado no contiene datos. Para validar **valores** hay que abrirlo y actualizar con un usuario con acceso al origen
> (SQL, SharePoint…). Sin acceso, la herramienta sigue mostrando métricas y **fórmulas DAX**, pero los valores saldrán vacíos; ver `docs/limitations.md`.

> **Estado honesto:** estructura, TMDL (parser de Microsoft), referencias y consultas DAX de solo lectura están verificados;
> la **apertura en Desktop, el segmentador y el render** están confirmados por una persona en 3 modelos (uno sintético incluido y dos de producción, con y sin DirectQuery); no hay pruebas automáticas de render. Léase `docs/limitations.md`.

- `AGENTS.md` — instrucciones del orquestador · `.agents/skills/` — las 5 skills · `scripts/` — implementación
- `docs/architecture.md`, `docs/getting-started.md`, `docs/limitations.md`
- `examples/synthetic-model/` — modelo sintético de demostración (sin datos reales)

Inicio rápido: ver `docs/getting-started.md`. Licencia: **MIT** (ver `LICENSE` y `NOTICE`). Requiere Power BI Desktop y los CLI de Microsoft instalados por separado; no se redistribuye código de terceros.
