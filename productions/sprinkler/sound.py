"""Sound design of the sprinkler episode."""
ROOTS = {"hook": 55, "valve": 55, "heat": 51.9, "burst": 49, "rooms": 58.3, "smoke": 51.9, "mill": 46.2, "mill_out": 49, "close": 65.4}
MAJOR, QUIET = ("close", "mill_out"), ("burst",)

def fire(S, d, g=1.):
    """Low roar with random crackles."""
    r = S.np.random.default_rng(5); y = S.filt(S.noise(d), 70, 520) * .5 * (.8 + .2 * S.np.sin(2 * S.np.pi * 1.7 * S.T(d))); n = len(y)
    for _ in range(int(d * 16)):
        a = r.integers(0, max(1, n - 2000)); c = S.filt(S.noise(.02), 1500) * S.np.exp(-S.T(.02) * 260) * r.uniform(.2, 1.1); y[a:a + len(c)] += c[:n - a]
    return S.fade(y, .15, .25) * g
def spray(S, d): return S.fade(S.filt(S.noise(d), 900, 9000) * .55 + S.filt(S.noise(d), 200, 900) * .25, .04, .25)
def glass(S, n=16):
    y = S.np.zeros(int(1.1 * S.SR)); r = S.np.random.default_rng(8)
    for _ in range(n):
        a = int(abs(r.normal(0, .06)) * S.SR); f = r.uniform(3200, 8200); p = S.modal([f, f * 1.5], [26, 40], .3) * r.uniform(.15, .4); y[a:a + len(p)] += p
    return y

def sfx(k, D, e, put, S):
    if k == "hook": put(e["glint"], S.chime(), .22)
    if k == "valve": put(0, S.boom(1.2, 44), .35); put(e["push"], S.fade(S.filt(S.noise(D - e["push"]), 90, 500), .3, .3), .35)
    if k == "heat": put(0, fire(S, D), .8); put(e["boil"], S.fade(S.filt(S.noise(D - e["boil"]), 2500, 6000) * S.np.linspace(0, 1, int((D - e["boil"]) * S.SR)) ** 2, .1, .02), .16); [put(D - 1.0 + .22 * i, S.modal([3000 + 250 * i, 4900], [45, 60], .12), .22) for i in range(4)]
    if k == "burst": put(0, fire(S, e["pop"] + .2), .6); put(e["pop"], glass(S), .95); put(e["pop"], S.boom(.9, 60), .7); put(e["pop"] + .03, spray(S, D - e["pop"] - .03), .8)
    if k == "rooms":
        put(e["all"], glass(S, 9), .5); put(e["all"], spray(S, e["undo"] - e["all"]), .75); put(e["undo"], S.fade(S.wind(.6), .02, .2), .4); put(e["undo"] + .3, fire(S, D - e["undo"] - .3), .45); put(e["one"], glass(S, 7), .6); put(e["one"] + .03, spray(S, D - e["one"] - .03), .42)
    if k == "smoke": put(e["puff"], S.fade(S.wind(1.), .1, .4), .3); put(e["flame"], fire(S, D - e["flame"]), .9)
    if k == "mill": put(e["light"], S.fade(S.wind(.7), .02, .2), .5); put(e["light"], fire(S, D - e["light"]), 1.)
    if k == "mill_out": put(0, fire(S, e["out"]), 1.); put(e["open"], S.clank(1.6), .6); put(e["open"] + .05, spray(S, D - e["open"] - .05), .7); put(e["out"], S.fade(S.filt(S.noise(1.), 2500, 7000), .02, .8), .35); put(e["out"] + .1, S.crowd(max(.7, D - e["out"] - .1)), .7)
    if k == "close": put(e["look"], S.chime(), .25)
