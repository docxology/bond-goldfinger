# Manuscript Status

- **Project:** bond-goldfinger
- **Manuscript title:** Goldfinger: GRAND SLAM — Special-Agent Mission Software
- **Location:** `docs/manuscript/` (canonical source). `output/manuscript/` holds token-resolved copies of the numbered sections and `preamble.md` (figure links rebased to `../figures/`) produced by `scripts/z_generate_manuscript_variables.py`; it is generated, never edited by hand.
- **Type:** Maintained film-package manuscript (10 section files: `00_abstract.md` … `07_scope_and_related_work.md`, `08_uncertainty.md`, `99_references.md`), plus `config.yaml`, `preamble.md`, `references.bib` and the `AGENTS.md` / `SYNTAX.md` sidecars.
- **Status file purpose:** Tracks publication-readiness of the content in this directory. The numbered sections are the maintained source; every metric in them is a `{{TOKEN}}` hydrated from `config.yaml` and `src/goldfinger/manuscript_variables.py`, so no result is hand-authored.
- **Current revision:** tracked in git — run `git rev-parse HEAD` for the exact commit that produced this snapshot rather than pinning a SHA that rots.
- **Publication decision / evidence boundary:** `config.yaml` records the journal label `BOND Suite Mission Report` (2026) and states that no DOI has been minted and no deposit exists, so none is declared; the repository is named in `codemeta.json` and `pyproject.toml`. No DOI or host artifact URL is claimed here.
