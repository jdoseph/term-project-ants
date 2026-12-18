"""
Statistics and figures for new_experiments.py (results/new_results.jsonl).
Writes figures/fig5_memory.* and figures/fig6_shortcut.*.

    python analyze_new.py
"""
import collections, json, os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from analyze import load, q

plt.rcParams.update({"font.family": "serif", "font.size": 7, "axes.labelsize": 7.5, "axes.titlesize": 7.5,
                     "legend.fontsize": 6.5, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
                     "axes.linewidth": 0.6, "pdf.fonttype": 42})
os.makedirs("figures", exist_ok=True)

d = collections.defaultdict(list)
for r in map(json.loads, open(os.path.join("results", "new_results.jsonl"))):
    d[r["cond"]].append(r)
for k in d:
    d[k].sort(key=lambda r: r["seed"])
FUNC = 3 * np.median([r["pre_rate"] for r in load()["no_scent"]])   # same working rule as the report
BIN = 250


def norm_curve(r):
    """Arrivals per BIN as a fraction of the pre-intervention rate."""
    return np.array(r["curve"]) * (1000 / BIN) / max(r["pre_rate"], 1)


def back_to(r, level=0.9):
    """Ticks after the intervention until two consecutive bins reach `level` x pre rate."""
    post = norm_curve(r)[4:]
    for i in range(len(post) - 1):
        if post[i] >= level and post[i + 1] >= level:
            return i * BIN
    return None


# ---------------- A. where is the memory? ----------------
MEM = [("none", "nothing erased", "0.5"), ("new_ants", "every ant replaced", "tab:green"),
       ("reset_ants", "every ant's state reset", "tab:olive"),
       ("wipe_scent", "scent wiped", "tab:red"), ("wipe_both", "both (fresh start)", "tab:purple")]
print("A. WHERE IS THE MEMORY?  (seeds 0-9, erase at tick 5,000)")
print(f"{'condition':12s} first-1000 / pre   back to 90% (ticks)          final short-gap share")
dip = {}
for k, lab, _ in MEM:
    rs = d[f"memory_{k}"]
    dip[k] = [r["first_1000"] / max(r["pre_rate"], 1) for r in rs]
    bt = [back_to(r) for r in rs]
    ok = sorted(b for b in bt if b is not None)
    print(f"{k:12s} {q(dip[k], 50):5.2f} [{q(dip[k], 25):.2f},{q(dip[k], 75):.2f}]   "
          f"{len(ok):2d}/10 med {q(ok, 50):6.0f}      {q([r['share'][-1] for r in rs], 50):5.1f}%")
for a, b in [("wipe_scent", "new_ants"), ("wipe_scent", "reset_ants"), ("new_ants", "none"),
             ("reset_ants", "none"), ("wipe_scent", "none"), ("wipe_both", "none")]:
    print(f"  {a} vs {b}, first-1000 throughput: MWU p = {stats.mannwhitneyu(dip[a], dip[b]).pvalue:.4f}")

fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.4))
x = np.arange(len(d["memory_none"][0]["curve"])) * BIN - 1000 + BIN / 2
for k, lab, col in MEM:
    rs = d[f"memory_{k}"]
    C = np.array([norm_curve(r) for r in rs]); S = np.array([r["share"] for r in rs])
    axes[0].plot(x, np.median(C, 0), color=col, lw=1.2, label=lab)
    axes[0].fill_between(x, *np.percentile(C, [25, 75], 0), color=col, alpha=0.15, lw=0)
    xs = (np.arange(S.shape[1]) + 0.5) * 500
    axes[1].plot(xs, np.median(S, 0), "o-", ms=2.5, color=col, lw=1.0)
axes[0].axvline(0, color="k", lw=0.8, ls="--"); axes[0].text(40, 1.32, "erase", fontsize=6.5)
axes[0].set(xlabel="ticks relative to erasure", ylabel="throughput / pre-erasure rate",
            ylim=(0, 1.45), title="(a) food delivery, median and IQR of 10 seeds")
axes[1].axhline(50, color="gray", ls=":", lw=0.8)
axes[1].set(xlabel="ticks after erasure", ylabel="% of gap use via the short gap", ylim=(0, 102),
            title="(b) does the colony keep the short route?")
axes[0].legend(loc="lower right", frameon=False, fontsize=6)
fig.tight_layout(pad=0.3)
fig.savefig("figures/fig5_memory.pdf"); fig.savefig("figures/fig5_memory.png", dpi=200); plt.close(fig)

# ---------------- B. late shortcut ----------------
SC = [("shortcut_evap_0.015", "evaporation 0.015", "tab:blue"),
      ("shortcut_evap_0.03", "evaporation 0.03 (baseline)", "k"),
      ("shortcut_evap_0.06", "evaporation 0.06", "tab:orange")]
print("\nB. LATE SHORTCUT  (long route only for 5,000 ticks, then the short gap opens)")
switched = {}
for k, lab, _ in SC:
    rs = d[k]   # all seeds: with only the long route open, the report's working rule does not apply
    switched[k] = (sum(r["share"][-1] >= 50 for r in rs), len(rs))
    print(f"{k:20s} pre-rate med {q([r['pre_rate'] for r in rs], 50):4.0f}   switched {switched[k][0]}/{switched[k][1]}   "
          f"final share med {q([r['share'][-1] for r in rs], 50):5.1f}%   "
          f"rate after/before med {q([r['late_rate'] / r['pre_rate'] for r in rs], 50):.2f}")
(a1, n1), (a2, n2) = switched["shortcut_evap_0.015"], switched["shortcut_evap_0.06"]
allr = [r for k, _, _ in SC for r in d[k]]
rho, p = stats.spearmanr([r["pre_rate"] for r in allr], [r["share"][-1] for r in allr])
print(f"  old-trail strength (pre-rate) vs final short-gap share, all 30: Spearman rho = {rho:.3f}, p = {p:.4f}")
if n1 and n2:
    print(f"  switched, evap 0.015 vs 0.06: Fisher p = {stats.fisher_exact([[a1, n1 - a1], [a2, n2 - a2]]).pvalue:.4f}")

fig, ax = plt.subplots(figsize=(3.4, 2.8))
for k, lab, col in SC:
    rs = d[k]   # all seeds: with only the long route open, the report's working rule does not apply
    if not rs:
        continue
    S = np.array([r["share"] for r in rs]); xs = (np.arange(S.shape[1]) + 0.5) * 500
    for s in S:
        ax.plot(xs, s, color=col, lw=0.4, alpha=0.35)
    ax.plot(xs, np.median(S, 0), "o-", ms=2.5, color=col, lw=1.4,
            label=f"{lab}: {switched[k][0]}/{switched[k][1]} switch")
ax.axhline(50, color="gray", ls=":", lw=0.8)
ax.set(xlabel="ticks after the short gap opens", ylabel="% of gap use via the short gap", ylim=(-2, 102))
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False, fontsize=6)
fig.tight_layout(pad=0.3)
fig.savefig("figures/fig6_shortcut.pdf"); fig.savefig("figures/fig6_shortcut.png", dpi=200); plt.close(fig)
print("\nfigures written: fig5_memory, fig6_shortcut")
