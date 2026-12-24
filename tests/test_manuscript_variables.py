"""Tests for goldfinger manuscript variable hydration and the live token gate."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from goldfinger.manuscript_variables import (
    GOLDFINGER_TOKENS,
    generate_variables,
    load_mission_config,
    manuscript_prose_paths,
    render_manuscript_sections,
)

_PKG_ROOT = Path(__file__).resolve().parents[1]


def _write_config(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    manuscript = root / "docs/manuscript"
    manuscript.mkdir(parents=True, exist_ok=True)
    config = manuscript / "config.yaml"
    config.write_text(
        "paper:\n"
        '  title: "Goldfinger: GRAND SLAM"\n'
        '  subtitle: "Special-Agent Mission Software"\n'
        '  version: "0.1.0"\n'
        '  date: "2026-08-04"\n'
        "authors:\n"
        '  - name: "Daniel Ari Friedman"\n'
        '    orcid: "0000-0001-6232-9096"\n'
        '    affiliation: "Active Inference Institute"\n'
        "keywords:\n"
        '  - "gold-market cornering"\n'
        '  - "vault defense"\n',
        encoding="utf-8",
    )
    (root / "pyproject.toml").write_text(
        '[project]\nname = "goldfinger"\nrequires-python = ">=3.11"\n',
        encoding="utf-8",
    )
    return root


def test_load_mission_config_missing_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_mission_config(tmp_path)


def test_generate_variables_uses_provided_root(tmp_path: Path) -> None:
    root = _write_config(tmp_path)
    variables = generate_variables(require_analysis_outputs=True, project_root=root)
    assert variables["GOLDFINGER_TITLE"] == "Goldfinger: GRAND SLAM"
    assert variables["GOLDFINGER_CODENAME"] == "GRAND SLAM"
    assert variables["GOLDFINGER_VERSION"] == "0.1.0"
    assert variables["MANUSCRIPT_DATE"] == "2026-08-04"


def test_generate_variables_all_tokens_present(tmp_path: Path) -> None:
    root = _write_config(tmp_path)
    variables = generate_variables(project_root=root)
    for token in GOLDFINGER_TOKENS:
        assert token in variables


def test_generate_variables_computed_metrics(tmp_path: Path) -> None:
    root = _write_config(tmp_path)
    variables = generate_variables(project_root=root)
    # Market: 30% supply cut at elasticity 1.25 -> positive double-digit gain.
    assert float(variables["MARKET_PRICE_GAIN_PCT"]) > 25.0
    assert float(variables["MARKET_SHOCKED_PRICE"]) > float(variables["MARKET_REFERENCE_PRICE"])
    # Vault: medium-grade composite, single-digit penetration %.
    assert variables["VAULT_VERDICT"] == "medium"
    assert 0.0 <= float(variables["VAULT_PENETRATION_PCT"]) < 1.0
    # Laser: sub-second burn-through at reference power.
    assert float(variables["LASER_BURN_THROUGH_S"]) < 2.0


def test_generate_variables_version_hash_is_stable(tmp_path: Path) -> None:
    root = _write_config(tmp_path)
    a = generate_variables(project_root=root)
    b = generate_variables(project_root=root)
    assert a["GOLDFINGER_VERSION_HASH"] == b["GOLDFINGER_VERSION_HASH"]


def test_python_requires_token_matches_pyproject() -> None:
    variables = generate_variables(project_root=_PKG_ROOT)
    assert variables["GOLDFINGER_PYTHON_REQUIRES"] == ">=3.11"


def test_python_requires_token_tracks_pyproject(tmp_path: Path) -> None:
    """Positive control: the token follows the declared metadata, not a literal."""
    root = _write_config(tmp_path)
    (root / "pyproject.toml").write_text(
        '[project]\nname = "goldfinger"\nrequires-python = ">=3.12"\n',
        encoding="utf-8",
    )
    variables = generate_variables(project_root=root)
    assert variables["GOLDFINGER_PYTHON_REQUIRES"] == ">=3.12"


def test_generate_variables_requires_pyproject(tmp_path: Path) -> None:
    root = _write_config(tmp_path)
    (root / "pyproject.toml").unlink()
    with pytest.raises(FileNotFoundError, match="pyproject.toml"):
        generate_variables(project_root=root)


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ('project = "not-a-table"\n', r"must contain a \[project\] table"),
        ('[project]\nname = "goldfinger"\n', "non-empty project.requires-python"),
        (
            '[project]\nname = "goldfinger"\nrequires-python = "  "\n',
            "non-empty project.requires-python",
        ),
    ],
)
def test_generate_variables_rejects_invalid_pyproject(
    tmp_path: Path, body: str, message: str
) -> None:
    root = _write_config(tmp_path)
    (root / "pyproject.toml").write_text(body, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        generate_variables(project_root=root)


def test_vault_priority_layer_agrees_with_marginal_improvements() -> None:
    from goldfinger.vault_security import REFERENCE_RATINGS, marginal_improvements

    variables = generate_variables(project_root=_PKG_ROOT)
    assert variables["VAULT_PRIORITY_LAYER"] == marginal_improvements(REFERENCE_RATINGS)[0][0]
    results = (_PKG_ROOT / "docs" / "manuscript" / "03_results.md").read_text(encoding="utf-8")
    assert "{{VAULT_PRIORITY_LAYER}}" in results


def test_market_gain_sensitivity_token_matches_computed_deviation() -> None:
    from goldfinger.market_attack import REFERENCE_MODEL, price_gain

    model = REFERENCE_MODEL
    base = price_gain(
        model["reference_price"], model["supply_0"], model["fraction_removed"], model["elasticity"]
    )
    low = price_gain(
        model["reference_price"],
        model["supply_0"],
        model["fraction_removed"],
        model["elasticity"] * 0.9,
    )
    high = price_gain(
        model["reference_price"],
        model["supply_0"],
        model["fraction_removed"],
        model["elasticity"] * 1.1,
    )
    expected = max(abs(low - base), abs(high - base)) / base * 100.0
    variables = generate_variables(project_root=_PKG_ROOT)
    assert float(variables["MARKET_GAIN_SENSITIVITY_PCT"]) == pytest.approx(expected, abs=0.05)


def test_market_gain_decreases_as_elasticity_rises() -> None:
    """Token direction agrees with the constant-elasticity model."""
    variables = generate_variables(project_root=_PKG_ROOT)
    low = float(variables["MARKET_GAIN_PCT_LOW_ELASTICITY"])
    high = float(variables["MARKET_GAIN_PCT_HIGH_ELASTICITY"])
    assert low > high


def test_uncertainty_bullets_label_the_elasticity_direction_correctly() -> None:
    """The parentheticals must match the direction of the rendered values."""
    section = (_PKG_ROOT / "docs/manuscript/08_uncertainty.md").read_text(encoding="utf-8")
    low_bullet = next(
        line for line in section.splitlines() if "MARKET_GAIN_PCT_LOW_ELASTICITY" in line
    )
    high_bullet = next(
        line for line in section.splitlines() if "MARKET_GAIN_PCT_HIGH_ELASTICITY" in line
    )
    assert "less elastic" in low_bullet
    assert "more elastic" in high_bullet
    variables = generate_variables(project_root=_PKG_ROOT)
    assert float(variables["MARKET_GAIN_PCT_LOW_ELASTICITY"]) > float(
        variables["MARKET_GAIN_PCT_HIGH_ELASTICITY"]
    )


def test_render_manuscript_sections_substitutes_tokens_and_rebases_figures() -> None:
    variables = generate_variables(project_root=_PKG_ROOT)
    rendered = render_manuscript_sections(variables, _PKG_ROOT)
    assert set(rendered) == {path.name for path in manuscript_prose_paths(_PKG_ROOT)}
    assert "preamble.md" in rendered

    results = rendered["03_results.md"]
    assert "{{" not in results
    assert "$" + variables["MARKET_SHOCKED_PRICE"] in results
    figure_links = re.findall(r"\]\(([^)]+\.png)\)", results)
    assert figure_links, "expected rendered figure links"
    assert all(link.startswith("../figures/") for link in figure_links)
    assert all("](output/figures/" not in text for text in rendered.values())

    for link in figure_links:
        resolved = (_PKG_ROOT / "output" / "manuscript" / link).resolve()
        expected = (_PKG_ROOT / "output" / "figures" / Path(link).name).resolve()
        assert resolved == expected, f"figure link {link!r} does not resolve to {expected}"


def test_render_manuscript_sections_rejects_an_unknown_token() -> None:
    variables = generate_variables(project_root=_PKG_ROOT)
    del variables["GOLDFINGER_VERSION"]
    with pytest.raises(KeyError, match="GOLDFINGER_VERSION"):
        render_manuscript_sections(variables, _PKG_ROOT)


def test_all_manuscript_tokens_are_generated_live() -> None:
    """Every ``{{TOKEN}}`` in a *rendered* manuscript file must exist.

    Rendered files are the numbered sections plus ``preamble.md``
    (:func:`manuscript_prose_paths`). Guide files legitimately show literal
    ``{{TOKEN}}`` placeholders and are excluded.
    """
    variables = generate_variables(project_root=_PKG_ROOT)
    prose = manuscript_prose_paths(_PKG_ROOT)
    assert prose, "expected rendered manuscript files to exist"
    tokens: set[str] = set()
    for section in prose:
        text = section.read_text(encoding="utf-8")
        tokens.update(re.findall(r"\{\{([A-Z0-9_]+)\}\}", text))
    assert tokens, "no tokens found in manuscript prose"
    missing = sorted(tok for tok in tokens if tok not in variables)
    assert not missing, f"unresolved manuscript tokens: {missing}"


def test_the_scanned_file_set_includes_the_preamble() -> None:
    """The preamble's six identity tokens are inside the gate, not beside it."""
    names = {path.name for path in manuscript_prose_paths(_PKG_ROOT)}
    assert "preamble.md" in names
    assert "01_introduction.md" in names
    assert "README.md" not in names, "guide files must stay out of the token gate"


def test_prose_paths_omit_a_preamble_that_does_not_exist(tmp_path: Path) -> None:
    """A tree without a preamble yields only its numbered sections."""
    manuscript = tmp_path / "docs/manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "01_intro.md").write_text("# intro\n", encoding="utf-8")
    (manuscript / "README.md").write_text("# guide\n", encoding="utf-8")
    assert [p.name for p in manuscript_prose_paths(tmp_path)] == ["01_intro.md"]


def test_the_live_token_gate_can_actually_fail_on_the_preamble() -> None:
    """Positive control: an unknown token in the preamble is caught.

    Reads the committed preamble, appends a token that is not generated, and
    shows the same membership check the gate performs now reports it.
    """
    variables = generate_variables(project_root=_PKG_ROOT)
    preamble = (_PKG_ROOT / "docs/manuscript" / "preamble.md").read_text(encoding="utf-8")
    contaminated = preamble + "\nversion {{GOLDFINGER_VERSIOM}}\n"
    found = set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", contaminated))
    assert "GOLDFINGER_VERSIOM" in found
    assert [tok for tok in found if tok not in variables] == ["GOLDFINGER_VERSIOM"]
