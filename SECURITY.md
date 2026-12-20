# Security Policy

## What this tool does with your models
`powerbi-validation-agent` reads semantic models (PBIP / TMDL) and, if you point it at an open Power BI Desktop instance, runs **read-only** DAX queries on it.

- It **never writes** to the source model or report. The generated project goes to a new folder; a hash of the source definition is checked before and after, and the output folder is refused if it is inside the source project.
- The DAX runner (`scripts/run_dax.ps1`) only accepts **local** servers (`localhost:<port>`) and only queries that start with `EVALUATE` or `DEFINE`.
- Nothing is published, uploaded or sent anywhere by the tool.

## What you should still watch for
- The generated working copy **keeps the source model's partitions and parameters** (including data-source server names). It contains no credentials, but do not publish it.
- Running the tester against a model with DirectQuery sends read-only queries to your data source with **your** identity.
- `docs/limitations.md` lists what has and has not been verified.

## Supported versions
Only the latest release receives fixes.

## Reporting a vulnerability
Please **do not open a public issue** for a security problem. Use the private channel of this repository: **Security tab → "Report a vulnerability"**.
Include the version (`scripts/pbv/__init__.py`), what you did, and what you expected. This is a personal project maintained on a best-effort basis: there is no guaranteed response time.
