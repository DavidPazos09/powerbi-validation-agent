# Releasing

How a version of `powerbi-validation-agent` is published. It is a small project: one maintainer, one branch.

## Versioning
Semantic versioning, `MAJOR.MINOR.PATCH`; tags look like `vX.Y.Z`.

- **Patch:** fixes that do not change how the tool is used (a wrong check, a doc error).
- **Minor:** a new check, a new visual in the template, a new supported model feature.
- **Major (once past 1.0):** a change that breaks existing generated projects or the JSON contracts (`model-manifest.json`, `measures-catalog.json`, ...).
- While the major version is `0`, minor bumps may include breaking changes; the changelog says so.

The single source of truth for the version is `scripts/pbv/__init__.py` (`__version__`). `CHANGELOG.md` mirrors it.

## Steps
1. **Clean tree and green tests**
   ```powershell
   python tests/make_synthetic_model.py
   python -m unittest discover -s tests -v
   ```
2. **Audit what will be published** (never skip this one)
   ```powershell
   python scripts/audit_publish.py --denylist work/denylist.txt
   ```
   It must end with `Hallazgos: 0`. Add any new sensitive term to `work/denylist.txt` (a local file, not versioned).
3. **Bump the version** in `scripts/pbv/__init__.py`, and move the "Unreleased" entries of `CHANGELOG.md` under a new `## [X.Y.Z] - YYYY-MM-DD` heading. Update the compare links at the bottom.
4. **Export the audited files** into a separate clone (so nothing unaudited is committed):
   ```powershell
   python scripts/audit_publish.py --denylist work/denylist.txt --export <new-empty-folder>
   ```
   Copy the result over your clone of the repository, `git add -A`, review `git status`.
5. **Commit, tag, push**
   ```powershell
   git commit -m "Release vX.Y.Z"
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin main --follow-tags
   ```
6. **GitHub Release** from the changelog entry:
   ```powershell
   gh release create vX.Y.Z --title "vX.Y.Z" --notes-file <file-with-the-changelog-entry>
   ```
7. **Check the CI** of the tagged commit is green, and that a fresh clone passes the tests.

## Rules
- **Review every image by eye before publishing.** `audit_publish.py` cannot read pictures (it lists them as "not scanned"). Screenshots must come from the synthetic model, cropped to the report canvas (no window title, no filter pane, no user name).
- Never rewrite published history to "tidy" a release. If something sensitive slipped in, treat it as an incident (see `SECURITY.md`), not as a release step.
- The changelog states what is **verified** and what is not; do not move a limitation out of "Known limitations" without evidence.
