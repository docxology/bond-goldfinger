"""Gate on ``data/claim_ledger.yaml``: claims render from live tokens, not literals.

The ledger used to hand-type derived values (``~33 percent``, ``~0.780``)
with nothing in the package reading it, so editing a ``REFERENCE_*`` constant
left the ledger stale while the suite stayed green. Each claim now carries
``{{TOKEN}}`` placeholders resolved from :func:`generate_variables`, and this
module rejects a claim that types a digit outside a placeholder or references an
undeclared token.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import yaml

from goldfinger.manuscript_variables import GOLDFINGER_TOKENS, generate_variables

_PKG_ROOT = Path(__file__).resolve().parents[1]
_LEDGER_PATH = _PKG_ROOT / "data" / "claim_ledger.yaml"
_PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
_DIGIT = re.compile(r"\d")


def _claims() -> list[dict[str, Any]]:
    data = yaml.safe_load(_LEDGER_PATH.read_text(encoding="utf-8"))
    assert isinstance(data, dict), "claim ledger must be a YAML mapping"
    claims = data.get("claims")
    assert isinstance(claims, list) and claims, "claim ledger must declare at least one claim"
    return claims


def _render(template: str, variables: dict[str, str]) -> str:
    return _PLACEHOLDER.sub(lambda match: variables[match.group(1)], template)


def _assert_no_literal_digits(claim: dict[str, Any]) -> None:
    stripped = _PLACEHOLDER.sub("", claim["claim"])
    assert not _DIGIT.search(stripped), (
        f"claim {claim['id']} hand-types a digit outside a token placeholder: {claim['claim']!r}"
    )


def test_ledger_claims_are_unique_and_declare_sources() -> None:
    claims = _claims()
    ids = [claim["id"] for claim in claims]
    assert len(ids) == len(set(ids)), f"duplicate claim ids: {ids}"
    for claim in claims:
        assert claim.get("source"), f"claim {claim.get('id')} declares no source"
        assert claim.get("tokens"), f"claim {claim.get('id')} declares no tokens"


def test_every_claim_placeholder_is_a_declared_live_token() -> None:
    variables = generate_variables(project_root=_PKG_ROOT)
    for claim in _claims():
        used = set(_PLACEHOLDER.findall(claim["claim"]))
        declared = set(claim["tokens"])
        assert used == declared, (
            f"claim {claim['id']} placeholders {sorted(used)} != tokens {sorted(declared)}"
        )
        assert used <= set(GOLDFINGER_TOKENS), (
            f"claim {claim['id']} references undeclared tokens "
            f"{sorted(used - set(GOLDFINGER_TOKENS))}"
        )
        assert used <= set(variables), (
            f"claim {claim['id']} references ungenerated tokens {sorted(used - set(variables))}"
        )


def test_claims_contain_no_hand_typed_digits() -> None:
    """Every number in a claim comes from a token placeholder, not a literal."""
    for claim in _claims():
        _assert_no_literal_digits(claim)


def test_every_claim_renders_without_residue() -> None:
    variables = generate_variables(project_root=_PKG_ROOT)
    for claim in _claims():
        rendered = _render(claim["claim"], variables)
        assert "{{" not in rendered, f"claim {claim['id']} left an unresolved placeholder"
        for token in claim["tokens"]:
            assert variables[token] in rendered, f"claim {claim['id']} did not render token {token}"


def test_the_claim_literal_gate_can_actually_fail() -> None:
    """Positive control: a hand-typed derived number is caught."""
    stale = {
        "id": "stale",
        "claim": "a 30 percent supply cut at elasticity 1.25 raises price by ~33 percent",
    }
    with pytest.raises(AssertionError, match="hand-types a digit"):
        _assert_no_literal_digits(stale)
