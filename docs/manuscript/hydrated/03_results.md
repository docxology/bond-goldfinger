# Results

## Market corner: price shock and convergence

Under the reference intel, removing 30% of the
floatable supply moves the equilibrium price from
$1850.00$/oz to **$2460.90$/oz**, a
**33.0%** appreciation at elasticity
1.25. Price approaches the shocked equilibrium geometrically
over the 40-step tâtonnement window, ending at a relative
residual of 3.32e-10 against a convergence tolerance of
1e-06 (converged: true). Tâtonnement
reaches $P^*$ only in the limit, so convergence is asserted against that
tolerance rather than by exact equality.

![Operation Grand Slam: tatonnement price trajectory toward the shocked equilibrium.](../../../output/figures/market_corner_trajectory.png){#fig:corner}

The figure shows the reference price, the shocked equilibrium price, and the
deterministic adjustment path. The corner is economically self-reinforcing:
a larger sterilized fraction yields a higher equilibrium, which in turn
raises the value of the seized stockpile.

## Vault defense: layered score and penetration

The 6 concentric layers of the reference vault score
**0.780** — classified **medium** security — with an
overall sequential-penetration probability of
**0.009%**. The weakest layer is the
**fence**; because the composite score is weighted, the largest
marginal fortification gain is at **vault_door**.

![Fort Knox-style layered defense: per-layer ratings and composite defense-in-depth score.](../../../output/figures/vault_layered_score.png){#fig:vault}

## Vault network: penetration and hardening

The network model locates the vault's true weak point. Across the
10-zone graph, the minimum-effort intrusion path from the
perimeter to the gold chamber is **15.20** effort and runs
through the **secret tunnel** (6 zone transitions),
bypassing the costly guarded spine. 6 edges are
critical — removing each one forces a strictly costlier route. Spending the
10-unit hardening budget at 0.50
effort per unit raises the minimum required intrusion effort from
15.20 to **20.20** (a lift of
5.00), closing off the tunnel as the free ride. The
allocation is greedy rather than exactly optimal, so its lift is normally a
lower bound on what the same budget could buy; here the bound is *measured*,
not just disclaimed. At a small verification budget of
3 units we enumerate every allocation of that budget
across the graph's edges and confirm the greedy result achieves the maximum
achievable lift (1.50, greedy matches optimal:
true), so on this graph the greedy allocation is
exactly optimal at small budgets.

![Vault network: minimum-effort intrusion path through the secret tunnel, before and after hardening.](../../../output/figures/vault_network.png){#fig:vault_net}

## Macroeconomic attack: speculative reserve drain

The speculative-attack model turns gold accumulation into a monetary weapon.
With the reference intel the shadow floating rate crosses parity at
5.19 time units, forcing the peg's collapse **before** the
gradual reserve floor at 21.28 (suddenness
16.09), and the subsequent float depreciates the
currency by **336%**.

![Speculative attack on the gold peg: reserve drain and attack time.](../../../output/figures/reserve_crisis.png){#fig:reserve_crisis}

## Laser threat: burn-through time

At 5000 W the reference steel plate
(50 mm) is breached in **0.72 s**,
denoted a **serious** threat against the
1000 W mission threshold. Doubling
power halves burn-through time; doubling thickness doubles it, so the
defensive levers on the laser side are plate thickness and material (higher
$\rho c \Delta T$).

![Laser threat physics: burn-through time vs beam power for the reference vault plate.](../../../output/figures/laser_burn_through.png){#fig:laser}

## Laser thermal engagement: beam focus and heat conduction

Accounting for Gaussian divergence and heat conduction, the reference beam
melts the plate surface at focus in 0.0020 s and retains an
effective engagement range of **65.0 m** within the
5.0 s threat window (Rayleigh range
9.36 m, focus waist 1.78 mm). Defocusing
with range lengthens melt time, so a defender pushing the engagement beyond the
Rayleigh range materially degrades the threat.

![Laser engagement: surface melt time grows as the Gaussian beam defocuses with distance.](../../../output/figures/laser_engagement.png){#fig:laser_engagement}

All 6 model results above are computed by the pure
domain core and injected here as generated variables — none is typed by hand,
including the counts in this sentence. Re-running the pipeline reproduces
identical numbers from the module `REFERENCE_*` constants.

The no-hardcoding claim is gated, with a stated limit. Every computed result
token is classified, and each one whose value is a numeric literal of at least
three characters is searched for in the rendered prose (the numbered sections
and `preamble.md`), with a positive control that pastes each value in turn and
confirms the scan flags it. The remaining computed tokens — bare small integers
such as the module and layer counts, and categorical words such as the vault
verdict and the laser severity — **are not scanned**, because searching prose
for `6` or `medium` finds ordinary English rather than a pasted result. Those
tokens are listed explicitly in the test with the reason, and a further test
asserts the list is exactly what the rule rejects, so the hole cannot widen
silently. It is a real hole nonetheless: a hand-typed module count in this
prose would not be caught by the scan.
