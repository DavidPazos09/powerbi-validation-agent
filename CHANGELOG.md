# Changelog

Functional history of the project, written for readers of this documentation portal. The engine (code, agent instructions, templates and tests) is
private, so this file describes what the tool does in each version and how far each claim has been verified; it does not list internal files.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).
Release pages and code of the versions below are not part of this repository.

## [Unreleased]

## [0.5.6] - 2026-12-31

A metric that counts records against a window of dates and hours keeps one row per record in the breakdown, and the filters of the filter pane take several values. The picture of the validation page of this portal was retaken; the other three did not change.

### Changed
- **The breakdown of a metric whose formula clears the filters of its own rows keeps one row per record (experimental option).** Such a formula (a filter over a whole table that ignores the row it is evaluated in) made every row of the breakdown show the card's total: on a real model with a DirectQuery source, 187,404 rows with the same value. The generator now decides, per metric, how to break it down: it uses the selection from a table that has no relationship with the data; or it rewrites only the hidden copy that spreads the value over the rows so that each row keeps its record; or, when the formula clears the filters in a way that has not been studied yet, it leaves the breakdown as it was and warns. **The value of the card and the formula shown do not change**; a strategy can be forced for one metric in the configuration. The records listed are the ones that intersect the chosen window, including those that started before it or end after it, with one value per record.
- **The filters of the filter pane take several values**, so several days or hours can be chosen in the same filter (they were single-select). Nothing is preselected.
- **The title of the breakdown table names the chosen filters** (for example "Filtros elegidos: 14/01/2026 · 14"; "varios" when a filter has several values; nothing when there are no filters). Dates use a fixed pattern, not the culture of the model.
- **Two fixes for metrics that read a window:** a column the formula only uses to drop the empty values is no longer a field of the breakdown (every row showed the card's total), and a column read with `MIN` / `MAX` whose result is compared with a column of another table is asked for in the filter pane instead of being a breakdown field.

### Verified
- Automatically: more than 450 automated tests; defects introduced on purpose make them fail.
- By the agent, **not by a person**, in Power BI Desktop, read-only, on one real model with a DirectQuery source: the card does not change and the breakdown of one day and one hour lists 55 records (one value each, 54 people), as an independent count does; the strip says the rows do not add up, which is the expected message when one person has several records.
- By a person: the maintainer looked at the retaken picture of the validation page (synthetic model, fictitious data) and judged it correct. The picture was taken by the agent in Power BI Desktop; it is not recorded that the maintainer opened a generated project himself.

### Not verified
- A person opening a generated project and using the multi-select filters, in Power BI Desktop and in the Power BI service.
- Formulas that clear the filters of a column (not of a whole table) or use `ALLSELECTED`: they are detected but not rewritten, and their breakdown stays as before, with a warning; no case has been measured.
- The list by record of a metric over a DirectQuery table of millions of rows: it does not come out when the value of each row is calculated by the measure itself. With one day and no hour the table took 137 s to load in the real model: it may time out in the report.
- Other models and other data sources.

## [0.5.5] - 2026-12-30

With the experimental share option the breakdown table has a single value column. The four pictures of this portal were retaken together.

### Changed
- **One value column, "Valor por fila", instead of two.** The table used to show the metric's own column and, next to it, the column with the share of each row. The metric's own column repeated the same value on every row where the formula sets its own filter, and on a real model with a DirectQuery source the share column added up to the card's total in 74 of 76 additive metrics against 49 for the metric's column. Now there is only the share column, under a neutral header: for a metric that cannot be added up, or that returns text, it shows the metric's own value per row. Without the option the table is as before.
- **It keeps the text and the format of each metric.** Checking the change showed two things the plan had missed: the share column was blank for a metric that returns text, and it had a single fixed number format while most metrics use their own (whole numbers, percentages). Both were fixed before the change was applied: the column returns each metric's value as it is and takes the metric's own format. For that, the generated model is set to a higher compatibility level (the source model is never touched).

### Verified
- Automatically: more than 350 automated tests, including the new texts and formats; defects introduced on purpose make them fail.
- By a person: the maintainer looked at the four retaken pictures of this portal (synthetic models, fictitious data) and judged them correct. The pictures were taken by the agent in Power BI Desktop; it is not recorded that the maintainer opened a generated project himself.
- By the agent, **not by a person**, in Power BI Desktop: on the synthetic model a whole number without decimals, a percentage with its sign and a text metric; on a generated project of a real model with a DirectQuery source, text metrics show their text and whole numbers keep their format.

### Not verified
- A person opening a generated project in Power BI Desktop with this change.
- The Power BI service (nor what it does with a model whose compatibility level was raised), a percentage metric in the real model's table, and other models.

## [0.5.4] - 2026-12-29

The engine version that gathers the changes of 0.5.2 and 0.5.3 (the note in the strip and the optional step that leaves too-big columns out of the breakdown). **What the report shows and its design do not change**, and the pictures of this portal are not retaken.

### Verified
- By a person: the maintainer reviewed the pictures of the one-row table, of the new text for a metric left with no column and of the strip note, and judged them correct. The pictures were taken by the agent in Power BI Desktop; it is not recorded that the maintainer opened the project himself.

### Not verified
- The Power BI service, other models and other data sources.
- A person opening the generated project in Power BI Desktop with a model with DirectQuery columns of millions of values.

## [0.5.3] - 2026-12-29

The breakdown no longer fails when a column is too big for a DirectQuery source, as an optional step. The pictures of this portal do not change.

### Added
- **An optional step that leaves too-big columns out of the breakdown.** A column with a million distinct values or more (typically the identifier a metric counts) exceeds the row limit of a DirectQuery query and the breakdown table of that metric fails with "error capturing the data of this visual". A read-only tool asks Power BI Desktop, with the model open, how many distinct values each column of the breakdowns has (one query per column, with the user's identity; it prints only counts and stops without writing anything if Desktop stops answering). Generating the report again with that result leaves those columns out of the breakdown of the affected metrics only, and also the ones the metric merely adds up when others remain. A metric left with no column shows one row with its total, and the strip says why. Without the step the report is generated as before.
- **A new strip text for that case**, which quotes the threshold used: the fields of the metric have a million distinct values or more and were left out of the breakdown, the table shows only its total, and to validate it the report should be filtered or the records reviewed.

### Verified
- Automatically: more than 340 automated tests; defects introduced on purpose make them fail.
- By the agent, **not by a person**, in Power BI Desktop on a generated project of a real model with DirectQuery (182 metrics): 17 metrics had such a column and all 17 breakdown tables failed; with the step 15 load and 2 time out because the metric is slow in itself. In a full run of the 182 strips, 5 changed state (two to the new text, one from an error of a control measure to "choose the filters", two from time-out to "the rows add up" on a cold first pass), no other metric changed state or text length, and the errors went from 6 to 1. The one-row table and the strip text were seen rendered in two lines in pictures taken by the agent.

### Not verified
- Whether a person sees the one-row table and the new text as intended when opening the project in Power BI Desktop (the pictures were reviewed by the maintainer: see 0.5.4); the Power BI service; other models and other data sources.
- The threshold is per column: two columns just under the limit can exceed it together. The measured sizes get old if the model changes. Metrics that are slow in themselves stay slow: whoever validates narrows them with the report filters.

## [0.5.2] - 2026-12-29

The check strip says when its own check proves little, and the check no longer splits by the column a metric only adds up. The pictures of this portal do not change.

### Changed
- **The strip warns when the check proves little.** When the only field of a metric's breakdown is the very column the metric adds up or counts (for example a count of an identifier split by that identifier), the rows add up by construction. The strip still says that the rows add up and now adds that the check was made on a single field, that matching does not fully validate the logic of the metric and that, for a functional validation, the records and the data source of that field should be reviewed. With a single row the existing sentence (the check proves nothing) is shown instead: the two are never shown together. A shorter version is used for metrics that read a selection, and the text says "several fields" when there are two or more.
- **The check no longer splits by the column a metric only adds up or counts, when the metric has other fields to split by.** The breakdown table is not affected: it still shows every field. On a real DirectQuery model this took the breakdown of the check from a median of 195 rows to 1, and no metric went from "the rows add up" to "do not add up".

### Verified
- Automatically: more than 300 automated tests, including the new texts and that none of them is longer than the two lines of the strip; defects introduced on purpose make them fail.
- By the agent, **not by a person**, against the engine of Power BI Desktop and read-only, on a generated project of a real model with DirectQuery: the full text of the strip in 55 metrics is identical to the previous version except in the 25 that get the note, where it is the previous text plus the note; the longest text measured fits within the two lines.

### Not verified
- How the strip looks in Power BI Desktop or in the service after this change: only the text it returns was checked. The pictures were not retaken because none of the metrics they show gets a new text.
- A metric whose only field is a column with more than a million distinct values on a DirectQuery table still shows the row-limit error of the source in the strip instead of a state.
- Other models, other accounts and the service.

## [0.5.1] - 2026-12-27

A fix to the checks of the tool. The generated report and the pictures of this portal do not change.

### Fixed
- **A check of the tool's own tester failed on a correct report.** When the filter-pane option is used on a model that has no parameter columns, there is nothing to filter and the report correctly keeps the pane hidden; the tester demanded it visible and reported a failure. It now expects a visible, folded pane only when there are parameter columns, and a hidden pane when there are none. Only the tester's verdict changes.

### Verified
- Automatically: the case with no parameter columns, and that the check still fails when the pane is hidden or unfolded while there are parameters; the rest of the automated tests keep passing.
- Not verified again by a person: the report itself did not change, so nothing was re-checked in Desktop or in the Power BI service for this version.

## [0.5.0] - 2026-12-27

First version of the private edition. A proof of concept; some functions are experimental and are marked as such.

### Changed
- **The validation page gives the weight to what is being validated.** It now has two columns. On the left, narrow: the value of the metric, a much smaller metric selector and a note explaining how to use the page. On the right, wide: the DAX formula, the breakdown table and, under it, the strip that checks the rows against the value. Between them, the formula, the breakdown and the strip go from about 40 % to about 64 % of the page area.
- **The "selected metric" card is gone.** The title of the formula card is now the name of the selected metric, so a long name (130 characters tested) is shown in full. The selector, being narrower, cuts names longer than about 27 characters.
- **The note at the bottom now explains how to use the page** (choose a metric, read its value and formula, compare the breakdown) instead of talking about internal levels of the tool.
- All the screenshots in this portal were retaken with the new design, all together, and an automated test fails if the design changes and they are not retaken.

### Added
- **Per-row share of a metric ("reparto") in the breakdown table (experimental option).** When a metric's formula sets its own filter on one of the fields the table is grouped by, the table used to repeat the same value in every row and the rows added up to far more than the card. A new column shows each row with the part of the metric that belongs to it, so the rows add up to the value of the card.
- **A check strip under the table that reacts to the report filters.** It states one of four things: the rows add up, the rows do not add up (usually the formula ignores or fixes a report filter), not applicable, or no data with the current filter. With a single row it says that the check proves nothing.
- **A specific explanation for derived metrics** (a quotient, ratio or percentage of other metrics). Instead of a generic "not applicable", the strip says the metric is calculated from other metrics, names them (up to three) and explains how to validate it: review those metrics one by one and check that the operation between them is correct. It does not say the metric cannot be validated.
- Metrics that cannot be added up (ratios, averages, minimums, maximums, distinct counts) are not split: the column shows each row's own value and the strip says so.
- **Metrics that read a selection: filter pane (experimental option).** Some metrics read a selection (for example a date and an hour) from tables that are not related to the data. Grouping the breakdown by those fields multiplies the combinations and, on a DirectQuery model, can exceed the row limit of the query. With the option, those columns leave the breakdown (a conservative rule: when in doubt a column stays as data), the report shows the native filter pane, folded and styled like the report, with a single-select filter per parameter and nothing preselected, and the strip decides by what the metric does: it asks for the filters the metric needs, says when a combination has no results, and once the metric returns a value compares the breakdown with the card, says how many parameters were chosen and reminds to remove the filters afterwards because they affect the other metrics.

### Verified
- Automatically: more than 160 automated tests; read-only queries on the generated models, including one real model with DirectQuery (counts only).
- By a person, in Power BI Desktop: the share column and the strip on the synthetic model and on a generated project of a real model with DirectQuery; the text for derived metrics, in the normal case and in the worst case (long metric names); the two-column page with the synthetic model.
- By a person, in the Power BI service (owner account, reading view, **with the design before the two columns**): the folded and styled filter pane, the single-select filters, the texts of the strip, the reminder to remove the filters, the share column and the strip, and the keyboard (Tab) order. Which values were chosen was not recorded.

### Not verified
- The two-column page in the Power BI service, at 1920×1080 (only that the positions scale was checked) and with the model with parameter tables (its pictures were reviewed only by whoever took them).
- Other accounts, other tenants and row-level security; a real DirectQuery model in the service and its row limit.
- Speed on models with many metrics: the strip can take several seconds to calculate.
- Breakdowns over fields that have no relationship between them, other than the parameter case above.

## [0.4.0] - 2026-12-22

Page size, pages hidden in view mode and a keyboard-order fix.

### Fixed
- **Keyboard (Tab) order was reversed in the Power BI service.** A person pressing Tab saw it start on the bottom note and end on the header. The order now follows the reading order (header, navigator, selector, cards, tables, notices). The fix was deduced from that observation.

### Added
- **Configurable page size** (for example 1920×1080): positions, fonts, margins, shadows and column widths scale together, so the look is the same. With no option nothing changes (1280×720).
- **The record-inspection page is hidden in reading view**; the page buttons in the header still reach it.

### Verified
- Pages hidden in view mode and navigation in the Power BI service (synthetic report at 1920×1080, reading view): the page buttons and the navigation work and the report looks right at that size (confirmed by a person).
- Screen reader (Windows Narrator, with Tab) works and Windows high contrast keeps the text legible, both in the service (confirmed by a person).
- The synthetic model at 1920×1080 in Power BI Desktop: both pages look the same as at 1280×720 and open without an error dialog.

## [0.3.3] - 2026-12-22

The formula card showed nothing in the Power BI service. Found by publishing the synthetic report and opening it in reading view.

### Fixed
- **The DAX formula was blank in the Power BI service**, even for the owner of the model in "My workspace" (the cause is not explained). The formula is now read live from the model first and, if it comes out empty, a stored copy is shown with a line saying so.

### Verified
- Synthetic model in Desktop: for all 8 metrics the stored copy and the live formula are identical. On a production model, 180 formulas (the longest has 2,131 characters) evaluate in under a second with identical text (local check only).
- The «Filters» pane is hidden in reading view in the Power BI service (not shown on either page); in edit mode it appears, as expected.
- The formula in the service after the fix, for every metric of the synthetic report (reading view).
- The hover state of the page navigator, checked by a person in Desktop.

### Not verified yet
- The formula in the service with other accounts, with row-level security or with a production model.

## [0.3.2] - 2026-12-22

A notice under the breakdown table, alt text on every visual and a recorded accessibility check.

### Added
- **A notice under the breakdown table**: an amber strip explains that, if the value repeats on every row, the formula sets its own filter on some of those fields (for example with `CALCULATE`), so the table shows the measure as the model computes it, not a split of its total.
- **Alt text** on every visual: the title of the card or table, or the name of the decorative shape.

### Verified
- Colour contrast measured (WCAG): every text pair passes; the only pair below the threshold is the card border over the canvas, decorative and left as is.
- The fix of 0.3.0 for the opening error was also confirmed on a real published model with a two-field initial metric (confirmed by a person in Desktop).

## [0.3.1] - 2026-12-22

Long metric names and a richer starting point for the record-inspection page.

### Added
- The record-inspection page opens with up to three related fields preselected, so it shows several columns side by side.

### Changed
- The selected metric's name is shown in full, on two lines if needed, instead of being cut with "…" (tested with a 130-character name).

## [0.3.0] - 2026-12-21

Visual overhaul of the generated report, plus a fix for a defect that affected earlier versions.

### Added
- **A design system** driven by a set of tokens (palette, fonts, radius): the look changes by editing one block. Generic: no brand and no customer colours.
- **New look**: dark header band with a page navigator, light canvas, white rounded cards with a hairline border and soft shadow, KPI card with an accent bar, formula as a monospaced block, zebra tables and an amber note strip, on an 8 px grid. A custom report theme is generated from the tokens.

### Changed
- Page layout rebalanced after a stress test with a 130-character metric name and a 28-line formula.

### Fixed
- **Opening error with metrics of two or more fields** (defect in 0.1.0 and 0.2.0): Power BI Desktop showed an error dialog when opening the report. Reports generated earlier with such a metric must be regenerated.
- The record-inspection page no longer starts on an empty table.

### Known limitations
- A metric name longer than the KPI card was cut with "…"; the formula loses its indentation inside a table cell.

## [0.2.0] - 2026-12-21

Adds **published models as an input**. Still a proof of concept.

### Added
- **Published models as input**: the model definition is downloaded from a workspace with **read-only** requests and the normal process continues.
- **Permission is probed, not assumed**: the result is `full` (formulas available), `no-formulas` (model visible but definition denied: the process stops with an explanation) or `blocked`.
- A read-only guard: any request that is not a read of the allowed kind is refused. The access token is held in memory only and TLS verification is never disabled.

### Verified
- End to end against a real published model (read-only): full process with 0 failures; formulas match the local project of the same model in 178 of 180 measures.
- The report generated from the published model opens in Power BI Desktop (confirmed by a person): the selector changes value and formula, and the record-inspection page works.

### Known limitations
- A report that shows only names and values (a composite model over the published one) is not generated.
- The `no-formulas` path has been tested only against a simulated service.
- Behind a TLS-inspecting corporate proxy a trusted-certificate file must be supplied.

## [0.1.0] - 2026-12-20

First version: a proof of concept.

### Added
- An orchestrator and **five specialised steps** (model inspection, metric catalog, validation model, report and tests), each backed by deterministic scripts.
- Generated output: an **independent Power BI project** with a metric selector, the value of the selected measure, its DAX formula, a breakdown by the fields that take part in its calculation and a record-inspection page.
- A read-only DAX runner (local servers only). A tester that states how each check was made (static, by the Microsoft parser, by read-only queries or not run) and never claims that a visual rendered or that Desktop opened a file.
- A synthetic demonstration model and a pre-publication audit.

### Verified
- The generated report opens in Power BI Desktop 2.161 and the selector changes value, name and formula (confirmed by a person on three models: one synthetic, two production models with and without DirectQuery).

### Known limitations
- Record inspection does **not** reproduce `CALCULATE` filters, inactive relationships, `TREATAS` or iterators.
- Without access to the data source only structure and formula are validated, not values.
- Not tested with other AI assistants; only one was used to load the skills.
- Remote semantic models (live connection) and `model.bim` are not supported.
