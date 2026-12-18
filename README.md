# Ant colony foraging: where does the representation live?

Code, raw results and figures for the CS 6795 project *Distributed Cognition in
Ant Colony Foraging* (Computational Model/Tool track).

![colony finds the short gap, the gap is sealed, the colony re-routes](figures/seal_recovery.gif)

A simulated colony of 500 ants forages on a grid. Each ant knows only where it
is, which way it faces, whether it carries food, and how many steps it has taken
since its last stop. Everything task-specific lives in two scents on the ground.
The experiments ask whether such a colony can pick the shorter of two routes,
abandon it when it is sealed, and what each part of the model contributes.

## Setup

Python 3.10+ (developed on 3.12).

    pip install -r requirements.txt

## Run

    python viewer.py                 # live animation (shelf world)
    python viewer.py --seal 5000     # seal the short gap at tick 5000
    python viewer.py --control       # equal-length routes

    python final_experiments.py      # all 150 trials; about 25 min on one CPU.
                                     # Resumable: finished trials in results.jsonl are skipped.
    python analyze2.py               # statistics quoted in the report
    python make_figures.py           # the four report figures (writes ./figures)
    python new_experiments.py        # follow-up experiments A and B (80 trials, ~5 min on 8 cores)
    python analyze_new.py            # their statistics and figures 5-6
    python make_gif.py               # README animations
    python test_smoke.py             # route lengths, determinism, results complete (~1 min)

`results/` holds the raw output of the 150 trials used in the report
(`results.jsonl`, plus the Figure 1 snapshots), so `analyze2.py` and
`make_figures.py` run as-is without rerunning the experiments.
`final_experiments.py` appends to `results/results.jsonl` and skips finished
trials, so with the committed file it does nothing. Delete
`results/results.jsonl` and `results/snaps_baseline_seed0.pkl` to rerun from scratch.

## Files

| File | Purpose |
|---|---|
| `ants.py` | Agent model, two scent fields, world builders |
| `trial.py` | One experimental trial: world, protocol, measures |
| `astar.py` | A* baseline (same moves and step cost as the ants) |
| `final_experiments.py` | The 15 conditions x 10 seeds |
| `analyze.py`, `analyze2.py` | Recovery rules and the statistics in the report |
| `make_figures.py` | Report figures |
| `new_experiments.py`, `analyze_new.py` | Follow-up experiments A and B, their stats and figures |
| `make_gif.py` | Animated GIFs |
| `results/new_results.jsonl` | Raw results of the follow-up experiments |
| `test_smoke.py` | Smoke tests |
| `docs/related_work.md` | References and follow-up experiment ideas |
| `viewer.py` | Live demo |
| `tune.py`, `tune2.py`, `tune3.py` | Pilot runs used to choose baseline settings (seeds 100-103) |
| `results/results.jsonl` | Raw results, one line per trial |
| `figures/` | Figures used in the report |

## Method in brief

* World: a wall with two 10-cell gaps placed symmetrically about the nest-food
  line. A shelf under the food makes the lower gap's route longer. A* gives 52
  steps (short gap) and 75 (long gap); without the shelf both are 52.
* Protocol: 5,000 ticks, seal the short gap, 4,000 more ticks.
* Seeds 0-9 are for evaluation; seeds 100-103 were used only for tuning.
* "Recovered": final-1,000-tick throughput >= 0.5 x (52/75) x pre-seal throughput,
  counted only for "working" colonies (pre-seal throughput >= 3 x the no-scent
  median). The working threshold was added after seeing the no-scent result.

No participant data, credentials or API keys are used or stored.

## Follow-up experiments

Run after the report, on seeds 0-9 with the baseline parameters. The 150
report trials are untouched. Statistics come from `analyze_new.py`.

### A. Where is the colony's memory?

The colony converges on the short route for 5,000 ticks. Then one part of the
system is erased, and the next 3,000 ticks are measured. If the route were
stored only in the scent, wiping the scent should hurt far more than replacing
every ant.

![wipe the scent vs replace every ant](figures/memory.gif)

| Erased at tick 5,000 | Delivery in next 1,000 ticks / before (median, IQR) | vs nothing erased |
|---|---|---|
| nothing | 0.78 [0.63, 0.94] | |
| every ant replaced by a naive ant at the nest | 0.80 [0.69, 0.96] | p = 0.79 |
| every ant's own state reset in place | 0.84 [0.75, 0.90] | p = 0.68 |
| both scent fields wiped | 0.90 [0.61, 1.02] | p = 0.57 |
| scent wiped **and** ants replaced | **0.39** [0.37, 0.62] | **p = 0.014** |

(Mann-Whitney U, n = 10 per condition.)

Neither erasure alone measurably hurts the colony. Only erasing both does. The
route is stored redundantly: in the scent field, and in where the ants are
standing and which way they face. Ants spread along a working trail re-lay it
within a few hundred ticks; naive ants dropped at the nest follow the scent
they find. In this model the "representation" is not in the ants or in the
environment alone, but in the coupled system. The short-route preference
returned to about 95% in every condition (Figure 5b).

![Figure 5](figures/fig5_memory.png)

### B. Late shortcut: lock-in or switch?

Only the long route is open for 5,000 ticks; then the short gap opens. Goss et
al. (1989) found Argentine ants mostly stay on the old long trail. Reid et al.
(2011) found they re-route.

| Evaporation | Throughput before opening (median) | Switched to short gap (final share >= 50%) | Final short-gap share (median) |
|---|---|---|---|
| 0.015 | 228 | 6/10 | 65% |
| 0.03 (baseline) | 101 | 8/10 | 95% |
| 0.06 | 86 | 9/10 | 96% |

Most colonies switch, in line with Reid et al. Lock-in appears only in some
colonies and is most common when scent evaporates slowly (4/10 stayed). The
trend is not significant at n = 10 (Fisher 0.015 vs 0.06: p = 0.30). Caveat:
with only the long route open, colonies deliver little food, so the old trail
is weak. A stronger test would let the long trail build up for longer.

![Figure 6](figures/fig6_shortcut.png)

## Known limitations

These are properties of the model as run for the report. They are documented
here rather than changed, because changing them would invalidate the 150
committed trials.

* Trip lengths are counted from the edge of the nest disc (radius 8), while
  A* starts at the nest centre. Single trips can therefore be shorter than the
  A* optimum, and trip-efficiency ratios (A* length / median trip) are biased
  upward by up to about 8 steps per trip.
* `seal_gap` turns gap cells into walls while ants may stand on them. Ants
  trapped there circle until they hit the 1,600-step respawn, which slightly
  lowers post-seal throughput (a conservative bias against "recovered").
* Scent diffusion uses `np.roll`, so scent wraps across opposite grid edges.
  The nest and food sit far from the edges, so the effect should be small.
* Arrivals are stamped with the tick before the step, so each 1,000-tick
  window holds 999 ticks. Pre- and post-seal windows are affected equally.
* `analyze.py`'s printed table does not apply the working-colony filter;
  `analyze2.py` does and gives the reported numbers.
* `tune*.py` are pilot scripts kept for the record; `tune2.py` refers to an
  older shelf (lower route 99 steps).
