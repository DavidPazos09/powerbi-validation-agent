# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/) (see `docs/releasing.md`).

## [Unreleased]

## [0.2.0] - 2026-12-21

Adds **published models as an input**. Still a proof of concept: read `docs/limitations.md`.

### Added
- **Published models as input**: `--workspace <name|GUID> --model <name|GUID>` (in `run_pipeline.py`, or `scripts/fetch_published.py` on its own) downloads the model definition
  from a Fabric / Power BI workspace with **read-only** requests and continues with the normal pipeline. Needs an Azure CLI session; `--tenant`, `--az` and `--ca-bundle` are optional.
- **Permission is probed, not assumed**: result `full` (formulas available), `no-formulas` (model visible, definition denied: the pipeline stops with an explanation) or `blocked`. Exit codes `0` / `4` / `2`.
- **Read-only guard in code** (`assert_read_only`): only `GET` on the workspace list, a workspace's model list and long-running-operation URLs, plus one `POST` to `getDefinition`; every other method, path, host or look-alike host is refused.
- Downloaded definition parts are validated: anything that would be written outside the output folder is refused.
- `docs/backlog.md`: pending work, including refining the per-field breakdown table.

### Changed
- `SECURITY.md` now states what is sent to the service, which calls are allowed and what the downloaded definition may contain (data-source server names).
- `S5` (Microsoft TMDL parser) is reported as **not run** when Power BI Desktop is not installed, instead of failing the run.

### Security
- The access token is held in memory only; tests check it is never written to disk, logged or put in an output file. TLS verification is never disabled.

### Verified
- End to end against a real published model (read-only): full pipeline, `PASS-WITH-PENDING`, 0 failures; formulas match the local PBIP of the same model in 178 of 180 measures.
- The PBIP generated from the published model **opens in Power BI Desktop** (confirmed by a person): the selector changes value and DAX formula, and the record-inspection page works.
- 17 new tests against a simulated service (CI needs no tenant).

### Known limitations
- A report that shows only names and values (composite model over the published one) is **not generated** by this pipeline; a manual proof of concept worked, but generating it from scratch is not implemented or verified.
- The `no-formulas` path (an account without access to the definition) has been tested only against the simulated service.
- Behind a TLS-inspecting corporate proxy `--ca-bundle` is required; TLS verification is never turned off.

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

[Unreleased]: https://github.com/DavidPazos09/powerbi-validation-agent/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/DavidPazos09/powerbi-validation-agent/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/DavidPazos09/powerbi-validation-agent/releases/tag/v0.1.0
