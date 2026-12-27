"""Named original sounds, so an agent designs sound by choosing from a list instead of writing synthesis code."""
import numpy as _np
NAMES = ("boom", "snap", "clank", "click", "chime", "glass", "whoosh", "wind", "screech", "fire", "water", "hiss", "hum", "crowd", "alarm", "heartbeat", "rumble", "spring", "none")
KEYS = {"tense": 49, "neutral": 55, "quiet": 46.2, "warm": 65.4}

def synth(S, name, d):
    N, T, F = S.noise, S.T, S.filt; sin = lambda f, t: _np.sin(2 * _np.pi * f * t)
    if name == "boom": return S.boom(1.4, 48)
    if name in ("snap", "chime"): return getattr(S, name)()
    if name == "clank": return S.clank(1.)
    if name == "click": return S.modal([1900, 3300, 5200], [60, 75, 90], .15) * .8
    if name == "whoosh": x = T(.7); return F(N(.7), 250, 3200) * _np.exp(-((x - .3) / .13) ** 2)
    if name == "wind": return S.wind(d)
    if name == "screech": return S.screech(min(d, 1.8)) * .7
    if name == "crowd": return S.crowd(max(.8, min(d, 3)))
    if name == "glass":
        y = _np.zeros(int(1.1 * S.SR)); r = _np.random.default_rng(8)
        for _ in range(16): a, f = int(abs(r.normal(0, .06)) * S.SR), r.uniform(3200, 8200); p = S.modal([f, f * 1.5], [26, 40], .3) * r.uniform(.15, .4); y[a:a + len(p)] += p
        return y
    if name == "fire":
        r = _np.random.default_rng(5); y = F(N(d), 70, 520) * .5 * (.8 + .2 * sin(1.7, T(d)))
        for _ in range(int(d * 16)): a = r.integers(0, max(1, len(y) - 2000)); c = F(N(.02), 1500) * _np.exp(-T(.02) * 260) * r.uniform(.2, 1.1); y[a:a + len(c)] += c[:len(y) - a]
        return S.fade(y, .15, .25)
    if name == "water": return S.fade(F(N(d), 900, 9000) * .5 + F(N(d), 200, 900) * .25, .04, .25)
    if name == "hiss": return S.fade(F(N(d), 3000, 9500) * .4, .05, .3)
    if name == "hum": t = T(d); return S.fade((sin(50, t) + .5 * sin(100, t) + .3 * sin(200, t) + .12 * sin(300, t)) * .4, .15, .3)
    if name == "alarm": t = T(min(d, 2.)); return S.fade(sin(880, t) * (_np.sin(2 * _np.pi * 3 * t) > 0) * .22, .01, .05)
    if name == "heartbeat":
        y = _np.zeros(int(min(d, 4) * S.SR) + S.SR)
        for b in _np.arange(0, max(.1, min(d, 4) - .3), .85):
            for o, g in ((0, 1), (.22, .65)): x = T(.25); p = sin(52, x) * _np.exp(-x * 18) * g; a = int((b + o) * S.SR); y[a:a + len(p)] += p
        return y
    if name == "rumble": return S.fade(F(N(d), 28, 140) * 1.1, .3, .4)
    if name == "spring": x = T(.6); return sin(1, _np.cumsum(420 + 260 * _np.exp(-x * 5) + 40 * sin(26, x)) / S.SR) * _np.exp(-x * 7) * .5
    raise KeyError(name)
LONG = {"wind", "fire", "water", "hiss", "hum", "rumble", "heartbeat", "crowd", "alarm", "screech"}

def design(score):
    """score: {shot: {'mood': ..., 'sfx': [{'sound','at','gain'}]}} -> ROOTS, MAJOR, QUIET, sfx for studio.audio. 'at' is seconds from shot start."""
    def sfx(k, D, e, put, S):
        for x in score[k]["sfx"]:
            if x["sound"] == "none": continue
            at = min(max(0, x["at"]), D - .1); put(at, synth(S, x["sound"], max(.4, D - at)), min(1., max(.05, x["gain"])) * (.6 if x["sound"] in LONG else 1))
    return {k: KEYS[v["mood"]] for k, v in score.items()}, tuple(k for k, v in score.items() if v["mood"] == "warm"), tuple(k for k, v in score.items() if v["mood"] == "quiet"), sfx
