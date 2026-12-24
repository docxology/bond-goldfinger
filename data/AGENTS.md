# data/ — the claim ledger

`claim_ledger.yaml` records the package's claims and what supports each one.

## Rules

- **One record per claim.** A claim without a ledger record is not part of the package's
  results; add the support before adding the claim.
- **Reference tokens, never literals.** A claim's numeric content is a
  `{{TOKEN}}` placeholder resolved from `generate_variables()`, and its
  `source` names the deterministic function that produces it. The gate
  `tests/test_claim_ledger.py` fails if a claim hand-types a digit, references
  an undeclared token, or leaves an unresolved placeholder.
- **The ledger is a declaration, not a result.** It says what is claimed and on what basis; it
  does not make the claim true, and a generated count is not a verification.
- **Deterministic.** Nothing here may depend on wall-clock time or an untracked random draw.
