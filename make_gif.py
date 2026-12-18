"""
Animated GIFs for the README (seed 0, baseline parameters). Writes ./figures.

    python make_gif.py        # about 1 min

seal_recovery.gif  the colony finds the short gap, it is sealed, the colony re-routes
memory.gif         side by side after convergence: wipe the scent vs replace every ant
"""
import copy, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle
from trial import make_colony, WORLD, WALL_X, UP_Y, HALF
from ants import seal_gap
from new_experiments import intervene

os.makedirs("figures", exist_ok=True)


def image(c):
    """Same colours as viewer.py: red = food scent, blue = home scent, grey = wall."""
    f = np.clip(c.food_pher / 2.5, 0, 1)
    h = np.clip(c.home_pher / 2.5, 0, 1)
    img = np.stack([1 - h, 1 - f - h, 1 - f], axis=-1).clip(0, 1)
    img[c.blocked] = 0.25
    return img


def panel(ax, c):
    im = ax.imshow(image(c), interpolation="nearest")
    dots, = ax.plot(c.x, c.y, ".", ms=1.6, color="black", alpha=0.45)
    ax.add_patch(Circle((WORLD["home"][1], WORLD["home"][0]), WORLD["home_radius"], fill=False, ec="green", lw=1.2))
    ax.add_patch(Circle((WORLD["food"][1], WORLD["food"][0]), WORLD["food_radius"], fill=False, ec="darkorange", lw=1.2))
    ax.axis("off")
    return im, dots


def recent(c, window=250):
    """Food arrivals in the last `window` ticks, scaled to a per-1,000-tick rate."""
    return sum(1 for t, _ in c.trip_lengths if t > c.tick - window) * 1000 // window


def update(c, im, dots):
    im.set_data(image(c)); dots.set_data(c.x, c.y)


# ---------------- seal and recovery ----------------
SEAL, END, EVERY = 5000, 9000, 50
c = make_colony(0, True)
fig, ax = plt.subplots(figsize=(4.8, 3.9), dpi=90)
im, dots = panel(ax, c)
title = ax.set_title("", fontsize=8)


def frame(_):
    for _ in range(EVERY):
        if c.tick == SEAL:
            seal_gap(c, WALL_X, UP_Y, HALF)
        c.step()
    update(c, im, dots)
    phase = "short gap open" if c.tick <= SEAL else "short gap SEALED"
    title.set_text(f"tick {c.tick:,}  |  {phase}  |  food arrivals per 1,000 ticks: {recent(c)}")


fig.tight_layout(pad=0.2)
FuncAnimation(fig, frame, frames=END // EVERY).save("figures/seal_recovery.gif", writer=PillowWriter(fps=18))
plt.close(fig)

# ---------------- memory: wipe scent vs replace ants ----------------
T, AFTER, EVERY = 5000, 2000, 20
base = make_colony(0, True)
for _ in range(T):
    base.step()
runs = [("scent wiped, ants kept", copy.deepcopy(base), "wipe_scent"),
        ("every ant replaced, scent kept", copy.deepcopy(base), "new_ants")]
fig, axes = plt.subplots(1, 2, figsize=(8, 3.6), dpi=80)
arts = []
for ax, (label, col, kind) in zip(axes, runs):
    arts.append((panel(ax, col), ax.set_title("", fontsize=8.5), label, col, kind))
sup = fig.suptitle("", fontsize=9)
PAUSE = 15  # frames of the converged colony before anything is erased


def frame2(i):
    for (im, dots), ttl, label, col, kind in arts:
        if i == PAUSE:
            intervene(col, kind)
        if i >= PAUSE:
            for _ in range(EVERY):
                col.step()
        update(col, im, dots)
        ttl.set_text(f"{label}\nfood arrivals per 1,000 ticks: {recent(col)}")
    sup.set_text("converged colony" if i < PAUSE else f"{(i - PAUSE) * EVERY:,} ticks after erasing")


fig.tight_layout(pad=0.3)
FuncAnimation(fig, frame2, frames=PAUSE + AFTER // EVERY).save("figures/memory.gif", writer=PillowWriter(fps=15))
plt.close(fig)
print("gifs written")
