# Experimental Setup

## Reference intel

The deterministic reference parameters are **declared in the module
`REFERENCE_*` constants** in `src/goldfinger/`. Those constants are what the
domain core, the mission adapter, the figures, and the token map all read, and
every value below is injected from them as a generated variable, so a change to
the intel changes this section automatically.

`manuscript/config.yaml` carries a human-readable `grand_slam:` mirror of the
same numbers. Nothing loads that block at runtime — it is documentation, not
input — so its only guarantee is that
`tests/test_reference_intel.py` compares it key-for-key and value-for-value
against the module constants and fails if either side is edited alone.

**Market corner** (`market_attack.REFERENCE_MODEL`) — reference price
`$1850.00`/oz clearing a normalized floatable-supply index
of `100.0`; the corner sterilizes
`30%` of that float against a constant demand
elasticity of `1.25`. The tâtonnement runs `40`
steps at adjustment coefficient `0.40`.

**Speculative reserve attack** (`reserve_attack.REFERENCE_ATTACK`) — a
normalised peg at parity `1.00`, foreign interest rate
`0.02`, money-demand semi-elasticity $\alpha$ =
`8.0`, initial domestic credit `0.10`, and
credit growth $\mu$ = `0.10`. The model validates its own
feasibility conditions ($0 < \alpha\mu < 1$, and initial credit small enough
that the peg has not already fallen) before computing an attack time.

**Vault — layered** (`vault_security.REFERENCE_RATINGS`) —
`6` layers (perimeter, fence, guard response, vault door,
combination lock, gold storage), each rated in `[0,1]`, weighted by
`DEFAULT_WEIGHTS` and traversed in `LAYER_ORDER`.

**Vault — network** (`vault_threat_network.REFERENCE_GRAPH`) — an undirected
graph of `10` defensive zones with intrusion-effort edge
costs. The reference intrusion problem is perimeter → gold chamber
(`REFERENCE_TARGET`); the reference defensive posture (`REFERENCE_HARDENING`)
is a budget of `10` units buying
`0.50` effort each.

**Laser — scalar** (`laser_physics.REFERENCE_PHYSICS`) — power
`5000` W onto a focused spot of `1.0e-05` m²
against a steel plate of density `7800` kg/m³ and thickness
`50` mm, specific heat `460` J/(kg·K),
$\Delta T$ = `1200` K, absorptivity `0.60`.
A beam is classified *serious* at or above `1000` W.
This is the *same* plate as the thermal model below: the two modules shipped
different steel (specific heat 500 vs 460 J/(kg·K), and a $\Delta T$ that did
not equal that model's melt-minus-ambient span) until the constants were
reconciled, so $\Delta T$ is now exactly
`1500` K − `300` K and
`tests/test_reference_intel.py` asserts the agreement.

**Laser — thermal** (`laser_thermal.REFERENCE_BEAM`) — an Nd:YAG-class
continuous-wave beam of wavelength `1064` nm focused to a
waist of `1.78` mm, against steel of thermal conductivity
`45` W/(m·K) melting at `1500` K from an
ambient of `300` K, engaged within a
`5.0` s threat window.

## Determinism policy

The mission declares a fixed seed of `2026` and performs **no**
random draws — the seed is recorded in provenance so a replay is auditable,
not because any sampling occurs. Persisted artifacts carry no wall-clock
dependence at all (`wall_time_s = 0.0` in provenance; no clock in the token
map). The manuscript's date is the committed `paper.date` from
`manuscript/config.yaml` — `MANUSCRIPT_DATE` = 2026-08-04 — so
`GOLDFINGER_VERSION_HASH`, which hashes the full token map, identifies the
content rather than the run and is stable across regenerations. Figure output
is byte-deterministic for fixed inputs:
`tests/test_figures.py` renders **every** exported renderer twice — into two
separate directories and again over the same path — and compares the bytes,
parametrised over `figures.FIGURE_RENDERERS` so a renderer added later is
covered without anyone remembering to add it.

## Software environment

- Python: as resolved by `uv` (the package requires `>=3.11`)
- Dependencies: NumPy, Matplotlib, PyYAML, and the frozen `bond-api` protocol
  plus `bond-utilities` (local path dependencies declared in `pyproject.toml`
  under `[tool.uv.sources]`; both travel in-tree as vendored copies under
  `vendor/bond-api` and `vendor/bond-utilities`)
- Dev: pytest, pytest-cov, mypy, ruff, types-PyYAML

## Mission adapter

The BOND-API `MissionProvider` (`src/goldfinger/mission.py`) wraps all
6 models and registers six gadgets
(`market_corner`, `reserve_attack`, `vault_defense`, `vault_hardening`,
`laser_threat`, `laser_thermal`) with a module-level `GadgetRegistry`. It is
discoverable by slug `goldfinger` on `sys.path` and drives the full
brief–recon–plan–execute–debrief lifecycle with deterministic provenance,
and persists the outcome as a schema-validated mission record (via
`bond-utilities`'s `record_provenance_outcome`) whose `input_hash` is a real
fingerprint of the reference intel, not a hand-typed literal — so two outcomes
from unchanged constants carry identical provenance and a one-value edit to
any constant is visible in the hash. The record writes no wall clock (its
`started_at` is a committed sentinel), so it is byte-identical on every run.
The adapter's public shape is frozen across phases; the mission internals
(assets, plan steps, outcome results, lessons) are what deepen.
