"""Quick checks that the model and the committed results still agree.  python test_smoke.py"""
import json
from trial import route_lengths, run_trial
from analyze import L_UP, L_LO, load


def test_route_lengths():
    assert route_lengths(True) == (L_UP, L_LO)      # shelf: 52 vs 75
    assert route_lengths(False) == (L_UP, L_UP)     # control: both 52


def test_short_trial_deterministic():
    a = run_trial(0, pre=300, post=200)
    b = run_trial(0, pre=300, post=200)
    a.pop("snaps"); b.pop("snaps")
    assert json.dumps(a) == json.dumps(b)


def test_results_complete():
    d = load()
    assert len(d) == 15 and all(len(v) == 10 for v in d.values())


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); print("ok", name)
