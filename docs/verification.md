# Verification — bond-goldfinger

PROJECT BOND film package for *Goldfinger* (1964), mission codename GRAND SLAM: deterministic models of gold-market cornering, speculative currency attack, layered and network vault defense, and scalar and thermal laser threat physics.

Run these commands from a clean checkout. They validate repository tests, metadata, manuscript sources, and API documentation without network access unless a command explicitly says otherwise.

## Setup

```bash
uv sync --extra dev
```

## Primary gate

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
```

## Additional repository gates

| Surface | Command |
| --- | --- |
| Lint, format, and types | `uv run ruff check src/ scripts/ tests/ && uv run ruff format --check src/ scripts/ tests/ && uv run mypy src/goldfinger scripts` |
| Regenerate tokenized manuscript variables and figures | `uv run python scripts/z_generate_manuscript_variables.py` |
| Refresh hydrated manuscript snapshot | `python scripts/refresh_hydrated_manuscript.py` |

## Public-repository standard checks

These repository-local scripts check the metadata and documentation surfaces required by [repository-standard.md](repository-standard.md):

```bash
python scripts/check_versioning.py --root .
python scripts/check_manuscript.py --root . --render
python scripts/check_manuscript.py --root . --check-render
```

- API reference freshness: `python scripts/build_api_docs.py --root . --check`

## What each check proves

- `scripts/check_versioning.py` verifies that the version matches across the package metadata, `CITATION.cff`, and the newest released `CHANGELOG.md` heading.
- `scripts/check_manuscript.py` validates `docs/manuscript/config.yaml`, confirms every listed section exists and is non-empty, rejects unresolved `{{token}}`/`<<TOKEN>>` placeholders, and writes or verifies a deterministic SHA-256 render manifest under `output/manuscript/`.
- `scripts/build_api_docs.py --check` (where present) verifies that `docs/api/index.md` matches the generated AST-based source index.
- The repository test gates above cover the domain code and fixtures described in the linked guides.

Record exact command output when changing results, figures, or manuscript claims. Passing these checks establishes the documented structural and test properties; it is not a claim of scientific review.
