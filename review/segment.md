# Review area `segment`: `analysis/b1_segment.py`

Scripts (throwaway, under `review/`): `segment_delta.py`, `segment_exchange.py`, `segment_weight.py` (ad hoc, superseded), `segment_weight2.py`. Run with `OMP/OPENBLAS/MKL_NUM_THREADS=1`, venv python. No existing file was modified or re-run.

## (A) Confirmed bugs

None found. Both requested invariants hold to floating-point precision (see C).

## (B) Methodological weaknesses / caveats

**B1. The move weight is token-count weighted, not type-level.** `_score` (lines 63-74; `_lrise` at 59-61) and `logpost` (lines ~104-130, route denominator at 129) treat a type with count `c` as `c` consecutive Pólya-urn draws (`_lrise(n, a, c)`), so the odds of a type's analysis scale with its token count. Probe on a converged synthetic Zipf state (60 types, `segment_weight2.py`), inserting one probe type with count `c`:

| c | 1 | 3 | 10 | 30 | 100 | 300 |
|---|---|---|---|---|---|---|
| log-odds(unigram − best affix split) | 5.40 | 13.32 | 31.84 | 64.08 | 120.57 | 188.08 |

Roughly 0.6 nats per token in this state. The math is internally correct (C1, C2), but the docstring's "type-level sampler" / "moves whole types" / "approximately the MDL factorisation" (module docstring, lines 1-11) understates this: the decision for frequent types is nearly deterministic, and hapaxes are soft. This affects interpretation of the stage-1 segmentation (frequent types dominate the affix inventory), not the sampler's correctness. Either document it as intended, or add a type-level (c→1) variant and compare.

**B2. Annealed sampler is not a sampler of `exp(logpost)` for T≠1.** `sweep()` uses `score/temp`, and `run` sets `temp = max(0.02, t0*(1-it/(sweeps-6)))` (line 102). The Gibbs identity (C1) and stationarity (C2) hold only at T=1. For `temp ≤ 0.05` the step is `argmax` (line 95), i.e. greedy mode-seeking. The returned state is therefore a mode-ish point after annealing, not a posterior sample. Fine for stage-1 use; should not be reported as posterior uncertainty.

**B3. `run()` breaks for `sweeps ≤ 6` (reading, not executed).** Line 102 divides by `sweeps - 6`: `ZeroDivisionError` at `sweeps == 6`, negative/inverted temperature schedule for `sweeps < 6`. Only matters if a caller passes small `sweeps`; current callers use the default 60 (grep: `run()` in `b1_naibbe_blind.py`, `b2_power.py`, `b3_affix_mi.py`, `b4_multilang.py`, `b5_variants.py`, `b6_chained.py`, all default or ≥ 60).

**B4. Random initialisation ignores `max_affix` (reading, line 40).** `k = ... rng.randrange(1, len(w))` is not filtered by `options(w)`. The initial state can therefore lie outside the option set; it is repaired on the first sweep, so only `run(sweeps=0)` would return an out-of-constraint analysis. Minor.

**B5. `lgamma` difference loses precision at large counts.** `_lrise` (lines 59-61) is `lgamma(x+c) − lgamma(x)`. Measured drift vs direct log-sum (`segment_delta.py`): 2.4e-9 at n = 1e6, ≤1e-10 for n ≲ 4e4. The real corpus has ~39k tokens, so this is ~1e-10 per term and well below the 1e-9 tolerance, but a synthetic run at 30k tokens already produced max |ΔlogPost − Δscore| = 4.9e-10 (C1), i.e. the margin to 1e-9 is only ~2×. Replacing with `sum(log(x+j))` or `scipy.special.gammaln`-free `log1p` accumulation would remove the concern.

**B6. Route denominator dropped from `_score` (`_score` keeps only the numerator at line 67).** `_score` omits the `−_lrise(NU+NB, 2.0, c)` term that `logpost` has (line 129). This is valid because `NU+NB` equals the same total for every option `k` of the moved type (C1 confirms), but it is an implicit invariant; a future change that makes totals option-dependent would silently break the sampler. Worth a comment.

**B7. `searchsorted` edge case (line 95, reading).** If `cumsum(pr)[-1] < rng.random()` through floating rounding, `searchsorted` returns `len(ks)` → `IndexError`. Probability ~1e-16 per draw; negligible.

## (C) Verified-correct items

**C1. Delta logpost = Delta score for a single-type move (task item 1). Verified.**
Script `segment_delta.py`: for each state and each type `w`, computed `logpost` for every option `k` (full state with `an[w]=k`) and `_score(w,k)` with `w`'s counts removed; compared all pairwise differences.
- Small random corpora: 400 corpora (2–7 types, counts 1–6, alphabets of 2–5 glyphs, length ≤6, α ∈ {(1,1,1), (0.5,2,0.3), random in [0.05,3]}, `max_affix` ∈ {None,2,3}, `allow_unigram` random), 4 states each: **52,532 pairwise checks, max |ΔlogPost − Δscore| = 6.6e-14**; max difference of normalised conditionals 1.3e-14. Largest |ΔlogPost| in these checks was 20.6, so the test is not vacuous.
- Large synthetic: 300 types, counts 1–200 (~30k tokens), 3 states: **29,883 pairwise checks, max |Δ| = 4.9e-10** (|ΔlogPost| up to 1154); normalised conditional diff 4.4e-11.

**C2. Exchangeability of `logpost` and of the route prior (task item 2). Verified.**
Script `segment_exchange.py`:
- Independent token-level reference: token-by-token sequential Pólya predictive (route Beta(1,1): (NU+1)/(N+2) or (NB+1)/(N+2); atom DP: (n_x + α·G0(x))/(N_route + α) per U-atom, per P- and S-atom in B), with its own G0 implemented from glyph frequencies × 0.25·0.75^(len−1) (no `lgamma`, no `_lrise`, no blocks).
- 60 tiny corpora (2–4 types, counts 1–3, length ≤4), **all 1,226 configurations** enumerated (full option product):
  - `logpost` over 4 random type orders: max spread **2.1e-14**;
  - token-level reference over 4 random token orders (including shuffled tokens, so blocks are broken up): max |diff vs logpost| **2.8e-14**;
  - route marginal: closed form `lgamma(NU+1)+lgamma(NB+1)−lgamma(N+2)` (= log B(NU+1,NB+1), the Beta(1,1) marginal) vs sequential route product: max |diff| **5.3e-15**.
- So the `_lrise(NU,1.0,c)` route numerator and `_lrise(NU+NB−c,2.0,c)` denominator (lines 67, 129) are used with the correct Pólya arguments: no exchangeability error.
- Brute-force stationarity (`segment_exchange.py`): corpus `{ab:3, a:2, ba:1, bab:2}`, 12 configurations, target π ∝ exp(logpost) computed by enumeration; 120,000 Gibbs sweeps through the real `sweep(temp=1.0)` after 2,000 burn-in: **TV(empirical, π) = 0.0026**; top configuration target 0.3925 vs empirical 0.3937.

**C3. Other formula checks (by reading, consistent with C1–C2).**
- `_lrise(n,a,c)` = log ∏_{j<c}(n+a+j) (line 61): correct rising factorial.
- G0 (`lg0`, lines 43-45): geometric length P(n)=0.25·0.75^(n−1) with glyph unigrams normalised over the type inventory; sums to 1 over strings, so it is a proper base measure for all three DPs.
- Bigram block: prefix and suffix are independent DPs, each with `NB` as denominator and one draw per B-token (bigram branches of `_score` and `logpost`; `logpost` at lines 124-125): matches the token-level product in C2.
- `sweep()` removes `w` before scoring and re-adds the chosen `k`: the removal/restore is consistent with `_score`'s "rest-only" counts (verified by C1).
- Option set (`options()`, immediately after `_score`): `max_affix` and `allow_unigram` filters are applied identically in the sampler and in the C1/C2 enumeration.

VERDICT: no defect found
