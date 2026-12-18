"""
Two follow-up experiments (seeds 0-9, baseline parameters unless noted).
Results go to results/new_results.jsonl; the 150 report trials are untouched.
Resumable and parallel:

    python new_experiments.py          # about 5 min on 8 cores

A. WHERE IS THE MEMORY?  Let the colony converge on the short route for 5,000
   ticks, then erase one part of the system and watch 3,000 more ticks.
     none        nothing erased (reference)
     wipe_scent  both scent fields set to zero; every ant keeps its state
     reset_ants  every ant forgets its heading, load and step count, in place
     new_ants    every ant replaced by a naive ant at the nest; scent kept
     wipe_both   scent wiped and ants replaced (a fresh start)
   If the route is stored in the environment, wiping scent should hurt far
   more than replacing every ant.

B. LATE SHORTCUT.  Only the long route is open for 5,000 ticks; then the short
   gap opens and we watch 6,000 ticks. Do the ants switch to the shortcut
   (Reid et al. 2011) or stay locked on the old trail (Goss et al. 1989)?
   Run at three evaporation rates.
"""
import json, os
from multiprocessing import Pool
import numpy as np
from trial import make_colony, _count, WALL_X, UP_Y, HALF
from ants import seal_gap

OUT = os.path.join("results", "new_results.jsonl")
SEEDS = range(10)
T, BIN = 5000, 250
MEMORY = ["none", "wipe_scent", "reset_ants", "new_ants", "wipe_both"]
SHORTCUT = {"shortcut_evap_0.015": 0.015, "shortcut_evap_0.03": 0.03, "shortcut_evap_0.06": 0.06}


def intervene(c, kind):
    n = c.cfg.n_ants
    if kind in ("wipe_scent", "wipe_both"):
        c.home_pher[:] = 0.0
        c.food_pher[:] = 0.0
    if kind in ("new_ants", "wipe_both"):
        c.y[:] = c.cfg.home[0]
        c.x[:] = c.cfg.home[1]
    if kind in ("reset_ants", "new_ants", "wipe_both"):
        c.carrying[:] = False
        c.since_source[:] = 0
        c.d[:] = c.rng.integers(0, 8, size=n)


def open_gap(c):
    c.blocked[UP_Y - HALF:UP_Y + HALF, WALL_X:WALL_X + 3] = False


def arrivals(c, lo, hi):
    """Food arrivals with lo < tick <= hi, and the per-BIN curve over that span."""
    t = np.array([a for a, _ in c.trip_lengths]) if c.trip_lengths else np.zeros(0)
    counts, _ = np.histogram(t, bins=np.arange(lo, hi + BIN, BIN))
    return int(((t > lo) & (t <= hi)).sum()), counts.tolist()


def share_series(c, ticks, every=5, window=500):
    """Percent of gap occupancy via the short gap, one value per `window` ticks."""
    out = []
    for _ in range(ticks // window):
        s = {"up": 0, "lo": 0}
        for i in range(window):
            c.step()
            if i % every == 0:
                _count(c, s)
        out.append(100 * s["up"] / max(s["up"] + s["lo"], 1))
    return out


def run_memory(seed, kind, post=3000):
    c = make_colony(seed, True)
    for _ in range(T):
        c.step()
    pre_rate, _ = arrivals(c, T - 1000, T)
    intervene(c, kind)
    share = share_series(c, post)
    _, curve = arrivals(c, T - 1000, T + post)
    return dict(seed=seed, cond=f"memory_{kind}", pre_rate=pre_rate, curve=curve,
                share=share, first_1000=arrivals(c, T, T + 1000)[0])


def run_shortcut(seed, name, post=6000):
    c = make_colony(seed, True, evaporation=SHORTCUT[name])
    seal_gap(c, WALL_X, UP_Y, HALF)
    for _ in range(T):
        c.step()
    pre_rate, _ = arrivals(c, T - 1000, T)
    open_gap(c)
    share = share_series(c, post)
    _, curve = arrivals(c, T - 1000, T + post)
    return dict(seed=seed, cond=name, pre_rate=pre_rate, curve=curve, share=share,
                late_rate=arrivals(c, T + post - 1000, T + post)[0])


def job(args):
    seed, cond = args
    if cond.startswith("memory_"):
        return run_memory(seed, cond[len("memory_"):])
    return run_shortcut(seed, cond)


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        done = {(r["seed"], r["cond"]) for r in map(json.loads, open(OUT))}
    todo = [(s, c) for c in [f"memory_{k}" for k in MEMORY] + list(SHORTCUT) for s in SEEDS
            if (s, c) not in done]
    with Pool() as pool:
        for r in pool.imap_unordered(job, todo):
            with open(OUT, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(f"{r['cond']:22s} seed {r['seed']}: pre_rate={r['pre_rate']:5d} "
                  f"final share={r['share'][-1]:5.1f}%", flush=True)
    print("ALL DONE")
