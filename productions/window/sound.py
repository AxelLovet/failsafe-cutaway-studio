"""Sound design of the airplane window episode."""
ROOTS = {"hook": 58.3, "cruise": 58.3, "press": 58.3, "bolts": 46.2, "panes": 55, "hole": 55, "crack": 49, "blowout": 46.2, "grip": 43.7, "landed": 65.4, "close": 65.4}
MAJOR, QUIET = ("landed", "close"), ("blowout",)

def cabin(S, d, g=1.):
    """Steady airliner rumble."""
    return S.fade(S.filt(S.noise(d), 60, 420) * .55 + S.np.sin(2 * S.np.pi * 92 * S.T(d)) * .05, .15, .25) * g
def glass(S, n=26, d=1.3):
    y = S.np.zeros(int((d + .7) * S.SR)); r = S.np.random.default_rng(3)
    for i in range(n):
        a = int(abs(r.normal(0, .22)) * S.SR); f = r.uniform(2100, 7200); p = S.modal([f, f * 1.52, f * 2.3], [18, 26, 34], .4) * r.uniform(.08, .3); y[a:a + len(p)] += p
    return y
def gust(S, d): return S.fade(S.filt(S.noise(d), 140, 2600) * (.8 + .2 * S.np.sin(2 * S.np.pi * 2.3 * S.T(d))), .02, .12)

def sfx(k, D, e, put, S):
    if k in ("hook", "panes", "hole", "close"): put(0, cabin(S, D), .5)
    if k == "hook": put(e["pull"], S.fade(S.wind(.7), .02, .3), .35); put(e["point"] + .3, S.modal([1240, 2480], [22, 30], .3), .12)
    if k == "cruise": put(0, gust(S, D), .32); put(0, cabin(S, D), .6)
    if k == "press": put(0, cabin(S, D), .6); put(0, S.boom(1., 50), .4)
    if k == "bolts":
        put(0, gust(S, D), .3); put(0, S.fade(S.filt(S.noise(D), 300, 1500) * (S.np.sin(2 * S.np.pi * 31 * S.T(D)) > 0), .1, .1), .10)
        for i, x in enumerate(e["pops"]): put(x, S.clank(2.1 + .2 * i), .5)
    if k == "panes": [put(e["split"] + .15 * i, S.modal([880 * (1 + .25 * i), 1900], [9, 14], .8), .16) for i in range(3)]; put(e["hole"], S.chime(), .25)
    if k == "hole": put(e["flow"], S.fade(S.filt(S.noise(1.9), 1800, 6500), .1, .8), .13); put(e["load"], S.boom(.9, 55), .5)
    if k == "crack":
        for i in range(7): put(e["crack"] + .13 * i, S.modal([3100 + 300 * i, 5200], [40, 60], .15), .3)
        put(e["burst"], glass(S), .9); put(e["burst"], S.boom(1.4, 46), .9); put(e["burst"], S.fade(gust(S, .9), .01, .7), .6); put(e["burst"] + .5, S.fade(S.filt(S.noise(max(.5, D - e["burst"] - .6)), 2500, 7000), .2, .5), .09)
    if k == "blowout": put(0, cabin(S, e["blow"] + .1), .6); put(e["blow"], S.boom(1.8, 40), 1.); put(e["blow"], S.clank(.8), .7); put(e["blow"], glass(S, 14), .4); put(e["blow"], gust(S, D - e["blow"]), .75)
    if k == "grip": put(0, gust(S, D), .5)
    if k == "landed": put(0, cabin(S, D), .7); put(e["touch"], S.screech(.35), .35); put(e["touch"] + .02, S.boom(.9, 52), .7); put(e["touch"] + .35, S.fade(gust(S, max(.6, D - e["touch"] - .4)), .4, .3), .35)
    if k == "close": put(e["smile"], S.chime(), .25)
