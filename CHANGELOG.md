# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/) (see `docs/releasing.md`).

## [Unreleased]

## [0.1.0] - 2026-12-20

First public release: a proof of concept. Read `docs/limitations.md` before relying on it.

### Added
- Orchestrator instructions (`AGENTS.md`) and **five skills** in `.agents/skills/`: `model-inspector`, `measure-catalog`, `validation-model`, `validation-report`, `validation-tester`.
- Deterministic scripts for each skill (Python standard library + PowerShell) and `scripts/run_pipeline.py` to run the five stages in order.
- Generated output: an **independent PBIP** with a field-parameter metric selector, the value of the selected measure, its DAX formula, a breakdown by the fields that take part in its calculation, and a record-inspection page.
- Read-only DAX runner (`scripts/run_dax.ps1`): local servers only, `EVALUATE`/`DEFINE` only.
- Tester with an **evidence class per check** (`static`, `tmdl-parser`, `cli-validate`, `dax-source`, `dax-generated`, `not-run`); it never claims that a visual rendered or that Desktop opened a file.
- Synthetic demo model (`examples/synthetic-model/`), 22 unit/integration tests, and a pre-publication audit (`scripts/audit_publish.py`).

### Verified
- The generated PBIP opens in Power BI Desktop 2.161 and the selector changes value, name and formula (confirmed by a person on three models: one synthetic, two production models with and without DirectQuery).
- Generated TMDL is accepted by Microsoft's `TmdlSerializer`; read-only DAX checks pass on the generated models (see `docs/limitations.md` for scope and numbers).

### Known limitations
- Record inspection does **not** reproduce `CALCULATE` filters, inactive relationships, `TREATAS` or iterators (flagged `partial` / `manual` in the catalog).
- Without access to the data source only structure and formula are validated, not values.
- Not tested with Codex or Claude Code; only one corporate assistant was used to load the skills.
- Remote semantic models (live connection) and `model.bim` are not supported.

[Unreleased]: https://github.com/DavidPazos09/powerbi-validation-agent/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/DavidPazos09/powerbi-validation-agent/releases/tag/v0.1.0
