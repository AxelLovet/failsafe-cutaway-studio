"""Sound design of the elevator episode."""
ROOTS = {"hook": 55, "ropes": 55, "fall": 51.9, "governor": 49, "wedges": 49, "halt": 49, "held": 65.4, "severed": 43.7, "otis": 65.4, "tower": 43.7, "pit": 58.3, "close": 65.4}
MAJOR, QUIET = ("otis", "held", "pit", "close"), ("fall", "pit", "halt", "severed")

def sfx(k, D, e, put, S):
    if k == "hook": put(e["snap"], S.snap(), 1.); put(e["snap"] + .1, S.boom(), .7); put(e["snap"] + .16, S.clank(.7), .4)
    if k == "ropes":
        for i, x in enumerate(e["snaps"]): put(x, S.snap(), .5 + .07 * i); put(x, S.boom(.6, 62), .25)
    if k == "fall": put(e["snap"], S.snap(), .95); put(e["snap"], S.wind(D - e["snap"]), .75)
    if k == "governor": put(0, S.whirr(D, e["trip"]), .9); put(e["trip"], S.clank(1.5), .4); put(e["clamp"], S.clank(.8), .9); put(e["clamp"], S.boom(.8), .5)
    if k == "wedges": put(0, S.wind(e["contact"] + .1)[::1], .35); put(e["contact"], S.clank(1.1), .5); put(e["contact"], S.screech(D - e["contact"] + .1), .5)
    if k == "halt": put(0, S.screech(e["stop"]), .45); put(e["stop"], S.boom(1.6, 42), 1.); put(e["stop"], S.clank(.55), .7)
    if k == "severed":
        for x in e["snaps"]: put(x, S.snap(), .4)
        put(e["brake"], S.snap(), 1.); put(e["brake"], S.boom(1., 44), .6); put(e["brake"] + .1, S.wind(D - e["brake"] - .1), .7)
    if k == "otis": put(e["axe"], S.clank(.9) * .4 + S.np.pad(S.filt(S.noise(.05), 200, 1800), (0, int(.9 * S.SR) - int(.05 * S.SR))), .9)
    if k == "held": put(e["catch"], S.clank(.6), .8); put(e["catch"], S.boom(.7, 60), .45); put(e["catch"] + .3, S.crowd(D - e["catch"] - .3), .8)
    if k == "tower": engine = S.np.sin(2 * S.np.pi * S.np.cumsum(S.np.linspace(88, 70, int(1.5 * S.SR))) / S.SR) * (1 + .6 * S.np.sin(2 * S.np.pi * 23 * S.T(1.5))) * S.np.linspace(0, 1, int(1.5 * S.SR)) ** 2; put(e["impact"] - 1.5, S.fade(engine, .1, .02), .35); put(e["impact"], S.boom(2.2, 38), .8); put(e["impact"], S.filt(S.noise(1.6), None, 700) * S.np.exp(-S.T(1.6) * 3), .3); put(e["drop"], S.snap(), .6); put(e["drop"], S.wind(D - e["drop"]), .8)
    if k == "pit": put(0, S.boom(2., 36), 1.); put(0, S.clank(.45), .7); put(e["wake"], S.chime(), .22)
    if k == "close": put(e["shudder"], S.clank(.5), .45); put(e["shudder"], S.boom(.6), .3); put(e["calm"], S.chime(), .25)
