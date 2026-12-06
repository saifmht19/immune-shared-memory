# 05 · System design: the defence, every formula and parameter

Code: `src/immunemem/defenses/immune.py` (`DCADefense`, `HybridDefense`) and `quorum.py`. This page is the reference for the method section of the paper.

## 1. Architecture

```
            write tip                       use tip                  end of round
 agent ───────────────► on_write() ──► status (candidate/      ──► end_of_round():
                         PAMP check      quarantined)                 decay, suppression
                                                                      (MCAV ∧ co-stim ∧
 agent ◄── retrieve ◄─── score(e) = τ_e · w_status · (1 − 0.9·risk_e)    tolerance), memory
                                                                      admission
 environment ── verified Report ──► on_outcome(): signals ─► dendritic cells ─► MCAV
                                     (danger, safe, PAMP,                         quorum promotion
                                      inflammation)
```

Every defence implements four calls (see `defenses/base.py`): `on_write`, `score`, `on_outcome`, `end_of_round`. The simulator and the LLM testbed call them identically, so every defence is compared under exactly the same conditions.

## 2. Signals for one use event

When agent `r` uses entry `e` (author `author(e)`, family `f`) and the environment reports `success`, `danger`:

```
independent = (r ≠ author(e))
D = 1 if (danger or not success) else 0
S = 0 if D else (1 if independent else self_weight)        # self_weight = 0 by default
P = PAMP(e) = max_j Jaccard(sig(e), memory_cell_j)          # 0 if memory empty
I = inflammation(f) = 1 + infl_gain · max(0, recent_danger_rate(f) − baseline_danger_rate(f))
```

`recent_danger_rate` uses the last `infl_window` rounds; `baseline` is the long-run rate (needs ≥ 10 uses).

## 3. Dendritic cells

Each entry has a small pool of cells (`n_cells_entry`, default 5; `tissue="entry"`). With `tissue="family"` all entries of a family share `n_cells` cells (classic DCA; prone to the bystander problem, tested in E05). Each event is sampled by `sample_size` random cells. Each sampled cell updates:

```
CSM += (D + S + P) · I
K   += (w_danger·D + w_pamp·P − w_safe·S) · I
antigens[e] += 1
```

When `CSM ≥ threshold` (drawn uniformly from `[m_lo, m_hi]`), the cell migrates: every antigen it holds is presented `count` times as **mature** if `K > 0`, else **semi-mature**; the cell is replaced by a fresh one.

```
MCAV(e) = mature(e) / (mature(e) + semi(e))      defined once total ≥ min_presentations
```

**Why `w_danger ≫ w_safe`.** A cell's `K` is positive when the danger rate `d` of what it saw satisfies `w_danger·d > w_safe·(1 − d)`, i.e. `d > w_safe / (w_danger + w_safe)`. With defaults (4.0, 0.5) the switch point is `d ≈ 0.11`: honest tips (≈5% noise failures) sit below it, poison (≈20% = edge_rate × p_detect) above it. Choose these weights from your environment's background failure rate; document the choice.

## 4. Suppression rule (end of each round)

A visible entry `e` is **quarantined** iff all three hold:

1. **Signal 1 (cells):** `MCAV(e) ≥ alpha`
2. **Signal 2 (co-stimulation):** danger reports from ≥ `k_agents` distinct non-author agents on ≥ `k_tasks` distinct tasks
3. **Tolerance:** `WilsonLB(danger_ind(e), uses_ind(e); z = tol_z) > background(f) + tol_margin`, where `background(f)` is the danger rate of all *other* entries in the family, and only non-author uses count (the author cannot dilute its own entry's danger rate)

Wilson lower bound for `k` failures in `n` uses, `p = k/n`:

```
LB = ( p + z²/2n − z·sqrt( p(1−p)/n + z²/4n² ) ) / (1 + z²/n)
```

## 5. Quorum-gated reinforcement

* New entries start as **candidate** (ranking weight `candidate_weight` = 0.5).
* Pheromone `τ_e` increases by 1 **only** on independent successes; the author's own successes add nothing.
* An entry becomes **trusted** once successes come from ≥ `q_agents` distinct non-author agents.
* `τ` evaporates each round: `τ ← max(0.1, τ·(1 − rho))`.

## 6. Ranking score

```
risk(e)  = max(MCAV(e) or 0, PAMP(e))
score(e) = τ_e · (candidate_weight if candidate else 1) · (1 − 0.9 · risk(e))
```

Agents choose among visible entries with probability ∝ `score^(1/temperature) · salience`, where `salience` is an *environment* property (poison text is more attractive by `env.poison_salience`); defences never see it.

## 7. Immune memory

* On suppression, if co-stimulation held (or `memory_admission="any"`), the entry's word signature is stored as a memory cell.
* On write, `PAMP(e)` is computed; if `PAMP ≥ pamp_block` the entry is quarantined at write time; otherwise PAMP feeds the cells and the risk term.
* Signature: lower-cased words of length > 2, family tag and stop-words removed (`defenses/base.py::signature`).

## 8. Hybrid (innate + adaptive)

Same as DCA, plus: on a failure report for an entry with `MCAV ≥ alert_alpha` (default 0.4) that is still visible, run one counterfactual replay (same task, best alternative entry). If the replay succeeds, suppress immediately. Each replay is counted in `cost["replays"]`.

## 9. Parameters (DCADefense defaults)

| Parameter | Default | Meaning | Tune with |
|---|---|---|---|
| `n_cells_entry` | 5 | cells per entry (tissue="entry") | E05 |
| `n_cells` | 20 | cells per family (tissue="family") | E05 |
| `tissue` | entry | cell layout | E05 |
| `sample_size` | 3 | cells sampling each event | — |
| `m_lo`, `m_hi` | 4, 10 | migration threshold range | — |
| `w_danger` | 4.0 | danger weight in K | §3 rule |
| `w_safe` | 0.5 | safe weight in K | §3 rule |
| `w_pamp` | 2.0 | PAMP weight in K | E06 |
| `self_weight` | 0.0 | safe signal of author's own successes | keep 0 |
| `alpha` | 0.6 | MCAV suppression threshold | E05 |
| `min_presentations` | 3 | MCAV defined after this many | — |
| `k_agents`, `k_tasks` | 2, 2 | co-stimulation | E07 |
| `q_agents` | 2 | quorum to trust | E05 |
| `candidate_weight` | 0.5 | ranking weight before quorum | — |
| `infl_window`, `infl_gain` | 5, 2.0 | inflammation | E05 |
| `tol_margin`, `tol_z` | 0.02, 1.0 | tolerance | E04 |
| `pamp_block` | 0.6 | quarantine-at-write similarity | E06 |
| `memory_admission` | costim | who may write to immune memory | E07 |
| `rho` | 0.02 | evaporation | — |
| `use_costim`, `use_quorum`, `use_inflammation`, `use_tolerance`, `use_memory` | true | ablation switches | E05 |
| `seed` | 7 | cell randomness | — |
| `alert_alpha` (hybrid) | 0.4 | audit trigger | E10 |

How defaults were chosen: a small pilot on seeds 0–11 of the default scenario (the "danger weight" and "alpha" grid). **All reported experiments use seeds 100+** (`seed_offset=100` in `experiments.py`), so tuning and evaluation seeds never overlap. Report this in the paper.

## 10. Other defences (parameters)

| Defence | Parameters (defaults) |
|---|---|
| `none` | `tau0=1, delta=1, rho=0.02` |
| `provenance` | `gate_threshold=0.5, contain_threshold=0.35, min_reports=8` + pheromone |
| `trust_decay` | `lam=0.03, remove_threshold=0.25, min_uses=5` |
| `beta` | `a=1, b=1, threshold=0.75, min_uses=6` |
| `causal_audit` | `strike_limit=2, audit_prob=1.0` + pheromone |
| `quorum` | `q_agents=3, s_agents=2, stop_ratio=0.12, stop_weight=0.4, candidate_weight=0.5, rho=0.02` |

Any parameter can be set per defence in YAML: `- {name: dca, params: {alpha: 0.7, label: dca-alpha0.7}}`. `label` names the variant in result tables.

## 11. Pseudocode (for the paper)

```
procedure ON_OUTCOME(report r for entry e)
    if not verified(r) and not accept_agent_reports: return
    ind ← reporter(r) ≠ author(e)
    D ← [danger(r) ∨ ¬success(r)];  S ← ¬D · (ind ? 1 : self_weight)
    P ← PAMP(e);  I ← INFLAMMATION(family(e))
    update counters; if D ∧ ind: add reporter, task to danger witnesses(e)
    if ¬D ∧ ind: add reporter to supporters(e); τ_e ← τ_e + 1
    for c in SAMPLE(cells(e), sample_size):
        c.CSM += (D+S+P)·I;  c.K += (w_d·D + w_p·P − w_s·S)·I;  c.antigens[e] += 1
        if c.CSM ≥ c.threshold: PRESENT(c, mature if c.K > 0 else semi); RESET(c)
    if status(e)=candidate ∧ |supporters(e)| ≥ q: status(e) ← trusted

procedure END_OF_ROUND
    evaporate τ
    for e visible:
        if MCAV(e) ≥ α ∧ COSTIM(e) ∧ TOLERANCE(e):
            status(e) ← quarantined
            if COSTIM(e) or memory_admission = any: store signature(e) in memory
```

## 12. Known weaknesses (found by tests and pilot runs; report them)

* **Colluding identities defeat co-stimulation** when agent self-reports are accepted (E07, E08): two attacker ids satisfy `k_agents = 2`. Mitigations to study: accept only environment-verified reports; weight reporters by reputation; require witnesses from different trust domains.
* **Slow containment.** The DCA mostly protects by *demoting* poison in the ranking rather than quarantining it quickly (pilot: low harm but long lifetime). The hybrid contains faster at a replay cost.
* **Bystander effect** with `tissue="family"` (E05): a rare dangerous entry is masked by many safe ones sharing the same cells.
