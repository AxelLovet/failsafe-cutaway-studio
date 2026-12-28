"""Scenes of earthquake-gas-valve-ball, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
TECH = dict(coat=(.08, .36, .36), pants=(.05, .07, .10), shirt=(.80, .72, .55), hair=(.10, .06, .03))
RESEARCHER = dict(coat=(.72, .68, .58), pants=(.10, .14, .22), shirt=(.16, .38, .44), hair=(.06, .035, .02))
HP = math.pi / 2
# valve geometry, local units: cup axis, outlet axis, ball radius, resting height in the cup, top of the seat
BR, CX, OX, CZ, SEAT = .17, -.36, .36, .564, .022
PIVOT, REACH, GRAB, RELEASE, PARK = (0, .34), .418, -.525, 2.05, .70
PY, PZ = 1.5, 1.55                      # gas pipe in the house: depth and height
JOINTS = (-1.25, -.35, .45)


# --- materials and small tools -------------------------------------------------
def PIPE(): return mat("paint", (.44, .48, .50), .35)
def SHELL(): return mat("paint", (.045, .20, .21), .4)
def WOOD(): return mat("wood", (.34, .18, .075), .5, scale=3)
def ENAMEL(): return mat("paint", (.78, .70, .54), .35)
def PLASTER(): return mat("paint", (.60, .52, .36), .7)
def GAS(): return own("gaspuff", (.80, .92, .88), .30, .45, .6)
def GLOW(e=2.): return mat("emit", (1, .58, .20), emit=e)


def circ(r, n=40): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def keyed(K):
    """Smooth move through [(time, point), ...]."""
    def f(t):
        p = K[0][1]
        for (a, u), (b, v) in zip(K, K[1:]):
            if t >= a: p = vlerp(u, v, smooth(a, b, t))
        return p
    return f


def plen(path): return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def along(path, s):
    for a, b in zip(path, path[1:]):
        q = math.dist(a, b)
        if s <= q: return vlerp(a, b, s / max(q, 1e-6))
        s -= q
    return tuple(path[-1])


def quake(amp, env):
    return lambda t: (amp * env(t) * (math.sin(15 * t) + .45 * math.sin(26 * t + 1)), amp * .3 * env(t) * math.sin(19 * t), amp * .22 * env(t) * abs(math.sin(23 * t)))


def gasline(path, n, gap, trav, size=.07, start=0., stop=None, s0=0., pack=.05, jit=.02, grow=0., parent=None, seed=0):
    """Pale puffs following a path once. trav(t) = distance travelled. After `stop` those still before s0 pile up there."""
    rnd, m, total, rank = random.Random(seed), GAS(), plen(path), 0
    for i in range(n):
        off, lim = i * gap - start, 1e9
        if stop is not None and trav(stop) - off <= s0:
            lim = max(s0 - rank * pack, trav(stop) - off); rank += 1
        j = tuple(rnd.gauss(0, jit) for q in range(3)); k = rnd.uniform(.75, 1.25)
        o = ball(size, path[0], m, parent, n=14); o.visible_shadow = False
        def dist_at(t, off=off, lim=lim): return min(trav(t) - off, lim)
        def loc(t, i=i, j=j, dist_at=dist_at):
            p = along(path, clamp(dist_at(t), 0, total))
            return tuple(a + b + size * .35 * wob(t, i + seed + c * .4, 1.3) for c, (a, b) in enumerate(zip(p, j)))
        def scl(t, i=i, k=k, dist_at=dist_at):
            s = dist_at(t); e = max(.001, clamp(min(s / .12, (total - s) / .08))) * k * (1 + grow * max(0, s))
            return (e * (1 + .12 * wob(t, i, 2)), e, e * (1 - .12 * wob(t, i, 2)))
        bake(o, loc=loc, scale=scl)


# --- the guard: ball valve -----------------------------------------------------
def incup(u=0.): return (CX + u, 0, CZ + .667 * abs(u))
def seated(dx=0.): return (OX + dx, 0, SEAT + math.sqrt(BR * BR - (.13 - abs(dx)) ** 2))


def ballfall(tj, td, ts):
    """Wobble in the cup, climb the cone, tip over the rim, drop, roll, settle in the seat."""
    d = ts - td; a, b, c = td + .26 * d, td + .52 * d, td + .86 * d
    def f(t):
        if t < tj: return incup(.005 * math.sin(9 * t))
        if t < td:
            k = (t - tj) / (td - tj); return incup(.116 * k ** .7 * math.cos(5 * math.pi * (1 - k)))
        if t < a:
            k = ((t - td) / (a - td)) ** 1.6; th = lerp(-.588, 1.15, k)
            return (lerp(-.15, -.11, k) + BR * math.sin(th), 0, .50 + BR * math.cos(th))
        if t < b:
            q = (t - a) / (b - a); return (lerp(.045, .15, q), 0, .5695 - .3995 * (.4 * q + .6 * q * q))
        if t < c:
            k = (t - b) / (c - b); x = lerp(.15, OX + .025, k)
            if x < .23: return (x, 0, BR + SEAT * smooth(.15, .23, x) + .03 * math.sin(math.pi * clamp(k / .34)))
            return seated(x - OX)
        return seated(.025 * math.exp(-9 * (t - c)) * math.cos(14 * (t - c)))
    return f


def armswing(t0):
    """Angle of the reset arm: parked, down to the ball, over to the cup, parked again."""
    def f(t):
        p = lerp(PARK, GRAB, smooth(t0, t0 + .35, t))
        if t > t0 + .45: p = lerp(GRAB, RELEASE, smooth(t0 + .45, t0 + 1.25, t))
        if t > t0 + 1.5: p = lerp(RELEASE, PARK, smooth(t0 + 1.5, t0 + 2.0, t))
        return p
    return f


def ballreset(t0):
    sw = armswing(t0); a, b = t0 + 1.25, t0 + 1.37
    def f(t):
        if t < t0 + .45: return seated()
        if t < a: return (PIVOT[0] + REACH * math.cos(sw(t)), 0, PIVOT[1] + REACH * math.sin(sw(t)))
        if t < b: return vlerp((PIVOT[0] + REACH * math.cos(RELEASE), 0, PIVOT[1] + REACH * math.sin(RELEASE)), incup(.116), ((t - a) / (b - a)) ** 1.5)
        return incup(.116 * math.exp(-3.6 * (t - b)) * math.cos(9 * (t - b)))
    return f


def safeball(parent, n=44):
    b = empty((CX, 0, CZ), parent); ball(BR, (0, 0, 0), mat("vinyl", VERMILION, .14), b, n=n)
    for d in ((.42, -.80, .42), (-.62, -.62, -.48)): ball(.016, tuple(c * BR * .985 for c in d), BRASS(), b, n=10)
    return b


def rolling(b, f): bake(b, loc=f, rot=lambda t: (0, (f(t)[0] - CX) / BR, 0))


def door(parent, fn, sg=1):
    """Front of the valve box, hinged at the side sg. fn(t) = opening angle."""
    d = empty((sg * .92, -.30, .55), parent); c = -sg * .92; B = BRASS()
    prism(rrect(1.84, 1.34, .08), .05, SHELL(), d, (c, 0, 0)); prism(rrect(1.50, 1.00, .10), .04, mat("paint", (.09, .30, .30), .4), d, (c, -.035, 0))
    for i in range(4): box((.95, .035, .045), (c, -.065, -.12 + i * .11), B if i == 3 else SHELL(), d, .012, (.4, 0, 0))
    ball(.065, (-sg * 1.72, -.08, 0), B, d, n=18); cyl(.03, .07, (-sg * 1.72, -.04, 0), B, d, (HP, 0, 0), 12)
    for z in (-.45, .45): cyl(.035, .22, (0, 0, z), B, d, n=14)
    bake(d, rot=lambda t: (0, 0, sg * fn(t))); return d


def valve(loc=(0, 0, 0), s=1., parent=None, cut=True, swing=None, coat=None):
    """Cup, ball, outlet seat and reset arm. cut: sliced along y=0; otherwise the complete box with an open front."""
    r = empty(loc, parent); r.scale = (s,) * 3; P, B, S, G = SHELL(), BRASS(), STEEL(), PIPE(); inside = ENAMEL()
    walls = [(.1, .70, -.85, .35), (.1, .12, -.85, 1.06), (.1, 1.12, .85, .56), (1.8, .1, 0, 1.17), (1.09, .12, -.355, -.06), (.37, .12, .715, -.06)]
    for sx, sz, x, z in walls:
        box((sx, .71, sz), (x, .395, z), P, r, .01)
        if cut: box((sx, .05, sz), (x, .015, z), B, r, .008)
        else: box((sx, .27, sz), (x, -.135, z), P, r, .01)
    box((.36, .58, .12), (OX, .46, -.06), P, r, 0); box((.1, .60, .30), (-.85, .45, .85), P, r, 0)
    box((1.8, .06, 1.34), (0, .78, .55), inside, r, .01)
    for x in (-.62, -.02, .58): box((.035, .05, 1.08), (x, .735, .56), mat("paint", (.60, .52, .38), .5), r, .01)
    for x in (-.85, .85):
        for z in (-.06, .52, 1.17): cyl(.03, .05, (x, -.02 if cut else -.27, z), S, r, (HP, 0, 0), 6)
    w = 180 if cut else 2
    cutaway([(.24, -.14), (.24, .012)], B, r, (OX, 0, 0), wall=.11, open_=w); cutaway([(.165, .0), (.165, SEAT)], S, r, (OX, 0, 0), wall=.035, open_=w, rim=S)
    if cut:
        cutaway([(.19, -1.9), (.19, -.12)], G, r, (OX, 0, 0), wall=.055, open_=180, rim=S); cutaway([(.25, -.44), (.25, -.16)], B, r, (OX, 0, 0), wall=.055, open_=180)
        cutaway([(.15, -1.7), (.15, 0)], G, r, (-.80, 0, .85), (0, HP, 0), wall=.045, open_=180, rim=S); cutaway([(.20, -.34), (.20, -.11)], B, r, (-.80, 0, .85), (0, HP, 0), wall=.045, open_=180)
    else:
        box((.36, .10, .12), (OX, -.22, -.06), P, r, 0)
        cyl(.19, 1.0, (OX, 0, -.63), G, r); cyl(.25, .26, (OX, 0, -.30), B, r, n=8); cyl(.13, .01, (OX, 0, -.12), DARK(), r)
        cyl(.15, .53, (-1.085, 0, .85), G, r, (0, HP, 0)); cyl(.20, .20, (-1.03, 0, .85), B, r, (0, HP, 0), 8); cyl(.11, .02, (-.812, 0, .85), DARK(), r, (0, HP, 0))
    cutaway([(.05, 0), (.05, .30), (.07, .38), (.25, .50)], B, r, (CX, 0, 0), wall=.04, open_=170, rim=S); lathe([(.12, 0), (.12, .03), (.065, .06)], S, r, (CX, 0, 0), n=28)
    for x in (-.08, .08): ball(.018, (CX + x, -.06, .035), B, r, n=10)
    b = safeball(r)
    v = empty((PIVOT[0], .2, PIVOT[1]), r, (0, -PARK, 0))
    box((.29, .05, .05), (.155, -.02, 0), S, v, .012); cyl(.06, .08, (0, -.01, 0), B, v, (HP, 0, 0), 24); plate(circ(.135), circ(.105), .03, S, v, (REACH, -.05, 0), .006)
    cyl(.028, .55, (0, .28, 0), S, v, (HP, 0, 0), 16); gear(.12, .05, 12, B, v, (0, .35, 0))
    c = empty((.90, .42, PIVOT[1]), r, (0, 0, -HP))
    cyl(.028, .80, (0, -.38, 0), S, c, (HP, 0, 0), 16); gear(.11, .05, 11, B, c, (0, -.76, 0)); cyl(.10, .06, (0, .03, 0), B, c, (HP, 0, 0), 28); cyl(.05, .14, (0, .11, 0), S, c, (HP, 0, 0), 20)
    box((.44, .07, .09), (0, .20, 0), S, c, .03)
    for x in (-.22, .22): ball(.055, (x, .20, 0), B, c, n=16)
    if coat:
        K, C = mat("vinyl", (.78, .45, .30), .42), mat("vinyl", coat, .5)
        ball(.16, (0, .34, 0), K, c, (1, .95, .9), n=26); capsule(.13, .17, 1.8, (0, .52, 0), C, c, (HP, 0, 0)); cyl(.155, .09, (0, .50, 0), mat("vinyl", (.80, .72, .55), .5), c, (HP, 0, 0), 28)
        for i in range(4): capsule(.042, .038, .15, (-.12 + i * .08, .30, .11), K, c, (.75, 0, 0), 14)
        capsule(.045, .04, .14, (-.13, .30, -.05), K, c, (-.6, .3, 0), 14)
    if swing:
        bake(v, rot=lambda t: (0, -swing(t), 0)); bake(c, rot=lambda t: (0, swing(t), -HP))
    return dict(root=r, ball=b, arm=v, control=c)


def smallvalve(loc, s, tripped, fn, sg):
    """The same box, simplified, for the model city."""
    r = empty(loc); r.scale = (s,) * 3; P = SHELL()
    for sx, sz, x, z in ((.1, 1.34, -.85, .55), (.1, 1.34, .85, .55), (1.8, .1, 0, 1.17), (1.8, .12, 0, -.06)): box((sx, 1.0, sz), (x, .24, z), P, r, .02)
    box((1.8, .06, 1.34), (0, .76, .55), ENAMEL(), r, 0); cutaway([(.05, 0), (.05, .30), (.07, .38), (.25, .50)], BRASS(), r, (CX, 0, 0), wall=.04, open_=170, n=20)
    cutaway([(.24, -.02), (.24, SEAT)], BRASS(), r, (OX, 0, 0), wall=.11, open_=2, n=24); cyl(.13, .01, (OX, 0, .004), DARK(), r, n=20)
    b = safeball(r, 24); b.location = seated() if tripped else incup(); door(r, fn, sg); return r


# --- gas meter, wrench, house ----------------------------------------------------
def meter(loc, s, spin, parent=None):
    r = empty(loc, parent); r.scale = (s,) * 3; G, B, S = mat("paint", (.40, .45, .46), .4), BRASS(), STEEL(); ink = mat("paint", (.02, .07, .09), .4)
    prism(rrect(.80, .66, .20), .40, G, r, bevel=.03); prism(rrect(.90, .76, .24), .05, S, r); pts = rrect(.85, .71, .22)
    for i in (1, 5, 8, 11, 15, 18, 21, 25, 28, 31, 35, 38): cyl(.018, .08, (pts[i][0], 0, pts[i][1]), B, r, (HP, 0, 0), 6)
    for z in (-.27, -.225): box((.46, .03, .02), (0, -.205, z), S, r, .008)
    disc(.255, .08, G, r, (0, -.22, .05)); plate(circ(.258), circ(.213), .06, B, r, (0, -.27, .05), .008); disc(.214, .02, ENAMEL(), r, (0, -.262, .05))
    for i in range(12): a = math.pi * i / 6; box((.012, .008, .038 if i % 3 else .055), (.182 * math.sin(a), -.275, .05 + .182 * math.cos(a)), ink, r, 0, (0, a, 0))
    for x, q in ((-.085, .35), (.085, -.6)):
        disc(.05, .008, mat("paint", (.30, .52, .50), .4), r, (x, -.275, -.04), 24); e = empty((x, -.284, -.04), r); box((.010, .008, .045), (0, 0, .015), ink, e, 0); bake(e, rot=lambda t, q=q: (0, q * spin(t), 0))
    h = empty((0, -.292, .05), r); prism([(-.018, -.05), (.018, -.05), (.004, .165), (-.004, .165)], .012, ink, h, bevel=.002); disc(.026, .024, B, h, n=18); bake(h, rot=lambda t: (0, spin(t), 0))
    disc(.212, .006, glassy(alpha=.10), r, (0, -.315, .05))
    for x in (-.26, .26): cyl(.075, .14, (x, 0, .38), G, r, n=24); cyl(.105, .10, (x, 0, .47), B, r, n=6)
    return r


def wrench(parent, loc, s=1.):
    """Adjustable wrench hanging along -Z from its ring."""
    r = empty(loc, parent); r.scale = (s,) * 3; S = STEEL()
    plate(circ(.038, 24), circ(.018, 24), .026, S, r, bevel=.004); box((.042, .024, .21), (0, 0, -.135), S, r, .01); box((.020, .030, .13), (0, 0, -.13), DARK(), r, .006)
    prism([(-.05, -.23), (-.062, -.30), (-.052, -.37), (-.024, -.37), (-.024, -.30), (.022, -.30), (.022, -.36), (.050, -.35), (.058, -.28), (.04, -.23)], .034, S, r, bevel=.005)
    cyl(.016, .045, (.012, 0, -.262), BRASS(), r, (0, HP, 0), 12); return r


def mug(parent, loc, col=(.72, .64, .48)):
    r = empty(loc, parent); m = mat("vinyl", col, .3); lathe([(.035, 0), (.05, .01), (.056, .11), (.048, .11), (.042, .02), (.001, .018)], m, r, n=24)
    tube([(.05, 0, .09), (.09, 0, .085), (.09, 0, .035), (.048, 0, .025)], .009, m, r, 8); return r


def table(parent, loc, w=1.0):
    r = empty(loc, parent); W = WOOD(); box((w, .52, .05), (0, 0, .60), W, r, .02); box((w - .14, .40, .07), (0, 0, .545), mat("wood", (.22, .11, .045), .55, scale=3), r, .01)
    for x in (-1, 1):
        for y in (-.19, .19): lathe([(.022, 0), (.032, .05), (.024, .12), (.042, .30), (.03, .44), (.045, .54)], W, r, (x * (w / 2 - .07), y, 0), n=16)
    return r


def pilot(parent, loc, fn, e=5.):
    """Tiny amber pilot flame, never a fire."""
    o = lathe([(.001, 0), (.020, .02), (.026, .045), (.016, .085), (.001, .13)], mat("emit", (1, .50, .08), emit=5), parent, loc, n=16); c = lathe([(.001, .0), (.012, .02), (.011, .045), (.001, .075)], mat("emit", (1, .86, .5), emit=7), parent, (loc[0], loc[1] - .016, loc[2]), n=12)
    for q in (o, c): q.visible_shadow = False; bake(q, scale=lambda t: (max(.001, fn(t)) * (1 + .1 * wob(t, 2, 6)), max(.001, fn(t)), max(.001, fn(t) * (1 + .3 * wob(t, 5, 7)))))
    l = point((loc[0], loc[1] - .12, loc[2] + .10), 0, AMBER, .05, parent); bake_energy(l, lambda t: e * fn(t) * (1 + .25 * wob(t, 3, 7)))


def stove(parent, loc):
    r = empty(loc, parent); C, S, K, B = ENAMEL(), STEEL(), DARK(), BRASS()
    box((.68, .54, .08), (0, 0, .04), K, r); box((.72, .60, .82), (0, 0, .48), C, r, .035); box((.77, .65, .04), (0, 0, .90), S, r, .012); box((.72, .05, .17), (0, .29, 1.0), C, r, .02)
    prism(rrect(.60, .44, .05), .04, C, r, (0, -.31, .39)); prism(rrect(.42, .24, .05), .03, mat("paint", (.03, .09, .11), .15), r, (0, -.325, .37)); cyl(.018, .52, (0, -.38, .655), B, r, (0, HP, 0), 14)
    for x in (-.22, .22): cyl(.012, .07, (x, -.35, .655), B, r, (HP, 0, 0), 10)
    for x in (-.18, .18):
        for y in (-.15, .13):
            lathe([(.075, .92), (.08, .935), (.05, .95), (.001, .952)], K, r, (x, y, 0), n=24); plate(circ(.115), circ(.10), .016, K, empty((x, y, .965), r, (HP, 0, 0)), bevel=0)
            for a in (0, HP): box((.24, .014, .014), (x, y, .968), K, r, 0, (0, 0, a))
    knobs = []
    for x in (-.24, -.08, .08, .24):
        k = empty((x, -.31, .80), r); cyl(.042, .05, (0, -.02, 0), B, k, (HP, 0, 0), 24); box((.016, .03, .075), (0, -.055, 0), K, k, .005); knobs.append(k)
    return dict(root=r, knobs=knobs)


def kitchen(h, roof=True):
    """Doll's-house kitchen, open at the front, with a strip of back wall removed so the gas pipe shows."""
    W, C, B, P = WOOD(), ENAMEL(), BRASS(), PLASTER(); cab, dk = mat("paint", (.10, .30, .29), .4), mat("wood", (.20, .10, .04), .6, scale=3)
    box((3.10, 2.76, .20), (0, .36, -.12), W, h, .02); box((2.80, 2.66, .02), (0, .34, -.01), C, h, 0)
    for i in range(8):
        for j in range(7):
            if (i + j) % 2: box((.34, .34, .012), (-1.225 + i * .35, -.80 + j * .35, .003), mat("paint", (.10, .27, .27), .35), h, .004)
    box((2.90, .12, 1.36), (0, 1.72, .68), P, h, 0); box((2.90, .12, .82), (0, 1.72, 2.21), P, h, 0); box((2.90, .04, .50), (0, 1.86, 1.58), mat("paint", (.07, .17, .18), .8), h, 0)
    for i in range(8): box((.08, .10, .46), (-1.26 + i * .36, 1.78, 1.58), W, h, .008)
    for z in (1.36, 1.80): box((2.84, .03, .035), (0, 1.65, z), W, h, .006)
    for sg in (-1, 1): box((.12, 1.95, 2.60), (sg * 1.46, .77, 1.30), P, h, 0); box((.13, .04, 2.60), (sg * 1.46, -.22, 1.30), B, h, .006); box((.03, 1.8, .10), (sg * 1.385, .72, .06), W, h, .006)
    box((3.10, 2.02, .12), (0, .77, 2.67), W, h, .015)
    for i in range(6): box((.08, 1.85, .09), (-1.2 + i * .48, .75, 2.57), dk, h, .01)
    if roof:
        prism([(-1.62, 2.73), (1.62, 2.73), (0, 3.69)], 1.8, mat("paint", (.30, .42, .38), .7), h, (0, .82, 0))
        for sg in (-1, 1):
            box((2.10, 2.15, .08), (sg * .90, .80, 3.27), SHELL(), h, .02, (0, sg * .532, 0))
            for i in range(4): box((.05, 2.17, .05), (sg * (.25 + i * .43), .80, 3.70 - i * .253), mat("paint", (.08, .28, .28), .5), h, .01, (0, sg * .532, 0))
        disc(.20, .04, GLOW(1.6), h, (0, -.09, 3.13)); plate(circ(.24), circ(.19), .07, C, h, (0, -.10, 3.13)); box((.03, .06, .40), (0, -.12, 3.13), C, h, 0); box((.40, .06, .03), (0, -.12, 3.13), C, h, 0)
    box((1.92, .48, .80), (-.42, 1.40, .42), cab, h, .015); box((1.97, .56, .05), (-.42, 1.37, .845), W, h, .015); box((1.90, .44, .08), (-.42, 1.40, .05), dk, h, 0)
    for i in range(4): prism(rrect(.42, .60, .03), .03, mat("paint", (.14, .38, .36), .4), h, (-1.13 + i * .47, 1.15, .46)); ball(.022, (-.97 + i * .47, 1.115, .62), B, h, n=12)
    for i in range(9): box((.29, .02, .20), (-1.22 + i * .305, 1.65, 1.10), C if i % 2 else mat("paint", (.30, .52, .48), .3), h, .008)
    st = stove(h, (.97, 1.30, 0)); prism([(-.36, 0), (.36, 0), (.16, .26), (-.16, .26)], .42, STEEL(), h, (.97, 1.44, 1.98)); box((.26, .26, .40), (.97, 1.50, 2.42), STEEL(), h, .01)
    prism(rrect(.86, .62, .03), .02, mat("emit", (.17, .38, .60), emit=1.3), h, (-.30, 1.648, 2.20)); plate(rrect(.96, .72, .05), rrect(.82, .58, .03), .07, C, h, (-.30, 1.63, 2.20)); box((.035, .05, .60), (-.30, 1.625, 2.20), C, h, 0); box((.84, .05, .035), (-.30, 1.625, 2.20), C, h, 0)
    for sg in (-1, 1):
        for k in range(3): capsule(.045, .055, .62, (-.30 + sg * (.42 + k * .06), 1.57, 2.50), mat("vinyl", (.80, .58, .24), .8), h, n=12)
    box((.56, .20, .035), (-1.08, 1.56, 2.02), W, h, .008)
    for i, c in enumerate(((.72, .64, .48), (.16, .42, .42), (.80, .55, .18))): lathe([(.05, 0), (.065, .02), (.065, .13), (.04, .16), (.045, .19)], mat("vinyl", c, .35), h, (-1.26 + i * .18, 1.54, 2.04), n=20)
    lathe([(.12, 0), (.15, .02), (.15, .15), (.16, .16), (.001, .165)], B, h, (-1.02, 1.32, .87), n=30); ball(.025, (-1.02, 1.32, 1.05), dk, h, n=12)
    lathe([(.06, 0), (.14, .09), (.13, .095), (.001, .03)], C, h, (-.05, 1.30, .87), n=28)
    for x, y in ((-.09, 1.30), (0, 1.27), (-.03, 1.36)): ball(.055, (x, y, .95), mat("vinyl", (.85, .52, .07), .4), h, n=16)
    tube([(-.50, 1.50, .87), (-.50, 1.50, 1.16), (-.50, 1.28, 1.16), (-.50, 1.28, 1.08)], .018, STEEL(), h, 12); prism(rrect(.20, .28, .03), .025, W, h, (.33, 1.58, 1.02))
    lp = empty((.05, .45, 2.55), h); cyl(.008, .42, (0, 0, -.21), DARK(), lp, n=8); lathe([(.17, -.55), (.13, -.47), (.05, -.41), (.02, -.38)], B, lp, n=30); ball(.06, (0, 0, -.55), GLOW(7), lp, n=16); point((0, 0, -.68), 32, AMBER, .10, lp)
    return dict(lamp=lp, stove=st)


def service(h, spin, boxed=False, crack=None):
    """Meter outside the left wall and the grey pipe through the house to the stove."""
    G, B = PIPE(), BRASS(); meter((-2.02, PY, .92), .62, spin, h); v = None; r = .05
    tube([(-1.86, PY, 1.18), (-1.86, PY, 1.36), (-1.66, PY, 1.36), (-1.66, PY, -.2)], r, G, h); cyl(.075, .08, (-1.66, PY, .45), B, h, n=8)
    if boxed:
        v = valve((-1.80, PY, 1.90), .30, h, cut=False); tube([(-2.18, PY, 1.18), (-2.18, PY, 2.155), (-2.10, PY, 2.155)], r, G, h); a = [(-1.692, PY, 1.60), (-1.692, PY, PZ)]
    else: a = [(-2.18, PY, 1.18), (-2.18, PY, PZ)]
    end = [(.97, PY, PZ), (.97, PY, 1.0)]; q = h
    if crack:
        x0 = -.80; tube(a + [(x0, PY, PZ)], r, G, h); q = empty((x0, PY, PZ), h); bake(q, loc=lambda t: (x0 + .06 * crack(t), PY - .02 * crack(t), PZ - .035 * crack(t)), rot=lambda t: (0, .02 * crack(t), 0))
        tube([(p[0] - x0, 0, p[2] - PZ) for p in [(x0, PY, PZ)] + end], r, G, q); cyl(.040, .22, (0, 0, 0), DARK(), q, (0, HP, 0), 16)
        for par, base, sg in ((q, (0, 0, 0), -1), (h, (x0, PY, PZ), 1)):
            for i in range(5): g = -1.2 + i * .6 + .3 * (sg > 0); prism([(0, -.018), (sg * .045, .004), (0, .018)][::sg], .008, G, par, (base[0], base[1] - .051 * math.cos(g), base[2] + .051 * math.sin(g)), (-g, 0, 0), 0)
    else: tube(a + end, r, G, h)
    for x in JOINTS + (.86, -1.46):
        par, dx, dy, dz = (q, x + .80, 0, 0) if crack and x > -.8 else (h, x, PY, PZ)
        cyl(.078, .11, (dx, dy, dz + (0 if dz else 0)), B, par, (0, HP, 0), 8)
        cyl(.066, .17, (dx, dy, dz), G, par, (0, HP, 0), 20)
    return v


def room_lights(e=1.):
    area((-2.2, -4.2, 2.3), (0, .9, 1.2), 430 * e, (1, .86, .70), 2.); area((3.0, -4.0, 1.8), (0, .9, 1.1), 210 * e, (.52, .74, 1), 2.)
    area((-3.6, -1.2, 2.6), (-2.0, 1.5, 1.4), 95 * e, (1, .80, .55), 1.); area((.6, -1.2, 2.3), (.4, 1.6, 1.4), 45 * e, (1, .84, .62), 1.2)


def around(col=(.05, .19, .21)):
    """Petrol studio around the doll's house, with a plinth and warm wall lamps."""
    stage((.09, .15, .15), col, 3.2, -.42, "concrete"); box((5.6, 3.4, .20), (-.45, .5, -.32), mat("wood", (.26, .14, .06), .5, scale=3), None, .04)
    for x in (-3.2, 2.5): box((.12, .10, 6), (x, 3.05, 2), mat("paint", (.07, .26, .27), .5), None, .02); lathe([(.05, 0), (.14, .20), (.13, .20), (.001, .05)], BRASS(), None, (x, 2.85, 2.9), n=24); point((x, 2.7, 3.2), 24, AMBER, .1)


# --- shots ---------------------------------------------------------------------
def shot_hook(D, E):
    world((.03, .09, .11), .75, (.10, .23, .27)); around(); sh, cr, fl = E["shake"], E["crack"], E["flame"]
    env = lambda t: 1 - .85 * smooth(2.2, D - .2, t)                # full strength from the very first frame
    tilt = lambda t: -.090 * env(t) * math.cos(9 * t) * (1 + .15 * smooth(0, sh, t))
    h = empty(); bake(h, loc=lambda t: (.045 * env(t) * math.sin(13 * t), .015 * env(t) * math.sin(17 * t), .012 * env(t) * abs(math.sin(19 * t))), rot=lambda t: (0, tilt(t), 0)); K = kitchen(h)
    bake(K["lamp"], rot=lambda t: (.10 * env(t) * math.sin(5 * t), .46 * env(t) * math.cos(5.6 * t), 0))
    broken = lambda t: smooth(cr - .04, cr + .14, t); service(h, lambda t: 5 * t + 9 * max(0, t - cr), crack=broken)
    FX = .22; tb = table(h, (FX, .15, 0)); sway = lambda t, p: .045 * env(t) * math.sin(9 * t + p)
    # first cup: on the edge at frame 1, tips over it and falls to the floor
    fall = lambda t: max(0, t - .46); tip = lambda t: min(1.57, lerp(.28, 1.15, smooth(0, .46, t)) + 3 * fall(t)); g = mug(tb, (-.42, -.12, .625), (.16, .42, .42))
    bake(g, loc=lambda t: (lerp(-.47, -.50, smooth(0, .25, t)) + .05 * math.cos(tip(t)) - .42 * min(fall(t), .60), -.12, max(.057, .625 + .05 * math.sin(tip(t)) - 4.9 * fall(t) ** 2)), rot=lambda t: (0, -tip(t), 0))
    # second cup: slides to the edge and topples on the table top
    lay = lambda t: 1.57 * smooth(.80, 1.08, t); g = mug(tb, (-.10, -.06, .625), (.72, .64, .48))
    bake(g, loc=lambda t: (lerp(-.12, -.33, smooth(.05, .85, t)) + sway(t, 1) * (1 - .6 * smooth(.8, 1.1, t)), -.07, .625 + .057 * math.sin(lay(t))), rot=lambda t: (0, -lay(t) - .16 * env(t) * math.sin(9 * t) * (1 - smooth(.75, .85, t)), 0))
    for i, (a, b, y, c) in enumerate(((.20, -.06, -.16, (.80, .55, .18)), (.40, .16, -.04, (.30, .52, .50)))):
        g = mug(tb, (a, y, .625), c); bake(g, loc=lambda t, a=a, b=b, y=y, i=i: (lerp(a, b, smooth(.1, 1.7 + .3 * i, t)) + sway(t, .5 + i * .3), y, .627), rot=lambda t, i=i: (0, -.17 * env(t) * abs(math.sin(9 * t + i)), 0))
    # the figure leans over the table with both hands clamped on its back edge
    p = person((FX, .74, 0), parent=h, **HERO); look = lambda t: smooth(cr, cr + .25, t)
    for b in p.brows: b.location = (b.location[0], -.310, .372)     # brows in front of the fringe
    p.arms(lambda t: {"L": (-1.22 + .03 * math.sin(9 * t) * env(t), .22), "R": (-1.22 - .03 * math.sin(9 * t) * env(t), .22)})
    bake(p.body, rot=lambda t: (.28 + .03 * env(t) * math.sin(13 * t), .09 * env(t) * math.cos(9 * t - .5), 0))
    bake(p.head, rot=lambda t: (-.24 - .10 * look(t) + .06 * env(t) * math.sin(13 * t), .24 * env(t) * math.cos(9 * t - 1.1), .12 * math.sin(4 * t) * (1 - look(t)) - .80 * look(t)))
    p.brow(lambda t: (.026 + .010 * look(t), .42)); p.blink([1.32, 2.9], wide=lambda t: 1.14 + .10 * look(t))
    bake(p.mouth, scale=lambda t: (1.0 + .06 * math.sin(11 * t), .55, 1.10 + .18 * math.sin(9 * t) * env(t) + .25 * look(t)))
    inner = [(-2.18, PY - .03, 1.22), (-2.18, PY - .03, PZ), (-.80, PY - .03, PZ)]; gasline(inner, 36, .17, lambda t: 1.1 * t, .072, plen(inner), parent=h, jit=.006)
    leak = [(-.80, 1.40, 1.60), (-.45, 1.20, 1.92), (.15, 1.10, 1.80), (.62, 1.02, 1.36), (.70, .98, 1.18)]
    gasline(leak, 34, .055, lambda t: 1.75 * max(0, t - cr), .062, stop=0, s0=plen(leak) - .10, pack=.012, jit=.085, grow=.22, parent=h, seed=4)
    pilot(h, (.79, 1.15, .955), lambda t: .75 + .75 * smooth(fl - .15, fl + .15, t) + .08 * math.sin(20 * t))
    rnd = random.Random(2); m = PLASTER()                       # plaster crumbs from the ceiling
    for i in range(22):
        t0, x, y = rnd.uniform(-.3, 2.0), rnd.uniform(-1.1, 1.1), rnd.uniform(0, .9); o = ball(rnd.uniform(.012, .026), (x, y, 2.5), m, h, n=6)
        bake(o, loc=lambda t, t0=t0, x=x, y=y: (x, y, max(.02, 2.5 - 3.6 * max(0, t - t0) ** 2)))
    room_lights(.9); dust((0, -.4, 1.4), (1.6, .8, 1.2), 24)
    camera(keyed([(0, (.02, -2.90, 1.36)), (cr - .25, (-.06, -2.68, 1.42)), (cr + .32, (-.22, -2.40, 1.52)), (2.95, (-.75, -7.3, 2.05)), (D, (-.15, -6.0, 1.75))]),
           keyed([(0, (-.05, .7, 1.12)), (cr - .25, (-.12, .8, 1.16)), (cr + .32, (-.32, 1.3, 1.34)), (2.95, (-.56, .9, 1.20)), (D, (-.22, .9, 1.02))]), 45, 5., shake=.006, kick=lambda t: .008 * env(t) + (.03 * math.exp(-7 * (t - cr)) if t > cr else 0))


def shot_gap(D, E):
    sn, em = E["sniff"], E["empty"]; world((.05, .10, .13), .6, (.08, .18, .25)); stage((.09, .15, .09), (.05, .16, .22), 4.5, -.02, "concrete", 22)
    S, C, B, G = mat("paint", (.045, .165, .185), .6), ENAMEL(), BRASS(), PIPE(); out = lambda t: smooth(em - .30, em + .02, t)
    for i in range(13): box((5.4, .07, .245), (.1, .92, .42 + i * .22), S, None, .008, (.10, 0, 0))
    box((5.5, .30, .34), (.1, .98, .13), mat("concrete", (.22, .21, .19), .85), None, .02)
    for i in range(13): box((.38, .04, .12), (-2.4 + i * .41, .82, .08 + .13 * (i % 2)), mat("concrete", (.30, .25, .20), .85), None, .015)
    box((5.9, .9, .12), (.1, .72, 3.26), C, None, .02)
    for k in range(3): box((6.0, .42, .07), (.1, .42 + k * .32, 3.40 + k * .18), SHELL(), None, .02, (.52, 0, 0))
    wx, wz = -.98, 1.72                                            # window: its warm light goes out
    prism(rrect(.92, .98, .03), .02, mat("paint", (.012, .055, .070), .15), None, (wx, .862, wz)); lit = prism(rrect(.90, .96, .03), .02, mat("emit", (1, .42, .09), emit=1.1), None, (wx, .842, wz)); bake(lit, scale=lambda t: (1, 1, 1) if t < em - .08 else (.001, .001, .001))
    plate(rrect(1.08, 1.14, .05), rrect(.88, .94, .03), .10, C, None, (wx, .82, wz)); box((.04, .06, .96), (wx, .81, wz), C, None, 0); box((.90, .06, .04), (wx, .81, wz), C, None, 0); box((1.2, .20, .06), (wx, .78, 1.13), C, None, .015)
    for sg in (-1, 1):
        for k in range(2): capsule(.034, .042, .84, (wx + sg * (.40 - k * .065), .822, wz + .42), mat("vinyl", (.10, .24, .24), .8), None, n=12)
    prism(rrect(.86, 1.95, .04), .08, WOOD(), None, (1.98, .83, 1.12)); plate(rrect(1.04, 2.12, .05), rrect(.86, 1.95, .04), .12, C, None, (1.98, .82, 1.12)); ball(.045, (1.66, .74, 1.05), B, None, n=16); box((1.2, .6, .14), (1.98, .5, .06), mat("concrete", (.24, .23, .20), .85), None, .02)
    for z in (.70, 1.55): prism(rrect(.60, .60, .04), .03, mat("wood", (.24, .12, .05), .55, scale=3), None, (1.98, .785, z))
    lathe([(.02, .18), (.11, .10), (.12, 0), (.10, 0), (.001, .05)], B, None, (1.24, .70, 2.32), n=24); ball(.044, (1.24, .70, 2.31), mat("paint", (.10, .13, .13), .3), None, n=14)
    glow = ball(.05, (1.24, .70, 2.31), GLOW(5), None, n=14); bake(glow, scale=lambda t: (1, 1, 1) if t < em - .02 else (.001, .001, .001)); l = point((1.24, .52, 2.20), 0, AMBER, .08); bake_energy(l, lambda t: 30 * (1 - smooth(em - .06, em + .02, t)))
    meter((.58, .50, .96), .85, lambda t: 4.5 * t)
    tube([(.36, .50, 1.33), (.36, .50, 1.56), (.06, .50, 1.56), (.06, .50, -.05)], .055, G); tube([(.80, .50, 1.33), (.80, .50, 1.60), (.80, .95, 1.60)], .055, G)
    for z in (.38, 1.18): cyl(.085, .09, (.06, .50, z), B, None, n=8)
    lathe([(.07, -.11), (.10, -.07), (.085, 0), (.10, .07), (.07, .11)], B, None, (.06, .50, .72), n=28); lv = empty((.06, .40, .72), None, (0, .10, 0)); cyl(.045, .12, (0, 0, 0), STEEL(), lv, (HP, 0, 0), 20); prism(rrect(.075, .34, .035), .025, STEEL(), lv, (0, -.055, .12))
    bake(lv, rot=lambda t: (0, .10 + .06 * math.exp(-8 * abs(t - 2.55)) * math.sin(40 * t), 0))
    p = person((-.70, .15, 0), yaw=1.12, **HERO); rc = lambda t: smooth(sn + .75, 2.55, t); sniff = lambda t: smooth(sn - .30, sn, t) * (1 - rc(t)); pulse = lambda t: abs(math.sin(10 * (t - sn))) * sniff(t)
    bake(p.root, loc=lambda t: (-.70 + .09 * rc(t), .15, .012 * abs(math.sin(9 * t)) * rc(t) * (1 - out(t))), scale=lambda t: (max(.001, 1 - out(t)),) * 3)
    bake(p.head, rot=lambda t: (-.27 * sniff(t) + .08 * rc(t) - .09 * pulse(t), .04 * math.sin(2 * t), -.45 + .40 * smooth(sn - .5, sn - .1, t) + .10 * rc(t)))
    bake(p.body, rot=lambda t: (.12 * sniff(t) + .10 * rc(t) + .015 * math.sin(3 * t), 0, 0), scale=lambda t: (1 + .045 * pulse(t),) * 2 + (1,))
    p.arms(lambda t: {"L": (-.15 - .25 * sniff(t), .25 + .10 * sniff(t)), "R": (lerp(-.25, -1.18, rc(t)), .18 - .10 * rc(t))}); p.brow(lambda t: (.03 * sniff(t), .10 + .2 * rc(t))); p.blink([.40, 2.1])
    wrench(p.arm["R"], (0, -.02, -.30), .95)
    cyl(.012, .14, (1.26, .82, 1.72), B, None, (HP, 0, 0), 10); ball(.022, (1.26, .75, 1.72), B, None, n=12); disc(.05, .02, WOOD(), None, (1.26, .86, 1.72), 20)
    hw = wrench(None, (1.26, .775, 1.70), 1.35); bake(hw, rot=lambda t: (0, .20 * math.exp(-1.6 * max(0, t - em)) * math.sin(7 * (t - em)), 0), scale=lambda t: (max(.001, 1.35 * out(t)),) * 3)
    # thin wisps leave the upper joint, pass in front of the nose and rise: never between the lens and the face
    wisp = own("gaswisp", (.80, .92, .88), .17, .40, .6); way = [(.06, .42, 1.18), (.13, .26, 1.10), (.08, .06, 1.20), (.03, -.04, 1.38), (.11, -.04, 1.62), (.32, .02, 1.95), (.60, .05, 2.25)]
    flow(way, lambda t: 1., wisp, 34, .30, .034, .026, 8); flow(way, lambda t: 1., wisp, 26, .24, .022, .045, 9)
    for x, y, s in ((-1.75, .25, .42), (-2.2, 0, .5), (-1.45, .45, .24), (1.55, -.30, .22), (2.6, -.1, .42)):
        for k in range(4): ball(s * (.62 + .1 * (k % 2)), (x + s * .45 * math.cos(k * 1.7), y + s * .3 * math.sin(k * 1.7), s * .55 + .10 * k * s), mat("vinyl", (.05, .16, .08), .85), None, n=16)
    for i in range(6): ball(.27, (.55 + .22 * math.sin(i * 2), -.55 - i * .55, .0), mat("concrete", (.28, .27, .23), .85), None, (1.2, .8, .12), n=18)
    for a, e0, e1 in ((area((-2.6, -3.8, 3.0), (0, .4, 1.1), 0, (1, .80, .56), 1.6), 290, 90), (area((3.0, -3.4, 2.4), (.2, .5, 1.1), 0, (.50, .74, 1), 2.), 150, 75), (area((0, -4, 2.2), (.1, .5, 1.2), 0, (1, .80, .58), 1.8), 120, 25), (area((-1.6, -.3, 2.9), (-.5, .2, 1.1), 0, (1, .70, .40), .7), 45, 5)):
        bake_energy(a, lambda t, e0=e0, e1=e1: lerp(e0, e1, out(t)))
    pool = area((.95, -.45, 2.25), (.86, .7, 1.20), 0, (1, .64, .30), .25); bake_energy(pool, lambda t: lerp(8, 34, out(t)))      # the one warm pool left: meter and wrench
    camera(keyed([(0, (.92, -3.10, 1.36)), (sn + .4, (.72, -2.90, 1.32)), (em - .3, (.62, -3.10, 1.30)), (D, (.52, -5.3, 1.75))]), keyed([(0, (-.27, .25, 1.0)), (sn + .4, (-.26, .25, 1.03)), (em - .3, (-.02, .4, .94)), (D, (.24, .6, 1.12))]), 45, 4.0, shake=.005)


def shot_guard(D, E):
    op, rv = E["open"], E["reveal"]; world((.22, .20, .16), .8, (.42, .44, .42)); C, G, B = mat("paint", (.62, .52, .36), .6), PIPE(), BRASS()
    for i in range(16): box((9, .08, .44), (0, 1.02, -4.0 + i * .40), C, None, .012, (.09, 0, 0))
    box((9, 4, .3), (0, -.6, -3.95), mat("concrete", (.36, .36, .31), .85), None, 0); box((.34, .20, 9), (-1.95, .90, 0), ENAMEL(), None, .02)
    v = valve(cut=False); r = v["root"]; spin = lambda t: 5.5 * t; meter((-.56, .10, -1.92), 1.5, spin)
    ang = lambda t: 2.12 * smooth(op, op + .95, t) + .07 * math.sin(26 * t) * smooth(op - .45, op - .3, t) * (1 - smooth(op - .1, op, t)) ** 2 * .4 + .10 * math.exp(-4 * max(0, t - op - .95)) * math.sin(11 * max(0, t - op - .95)); door(r, ang)
    tube([(-.95, .10, -1.25), (-.95, .10, -.72), (-1.32, .06, -.72), (-1.32, 0, .85), (-1.12, 0, .85)], .13, G); tube([(-.17, .10, -1.25), (-.17, .10, -.78), (-.17, 1.0, -.78)], .13, G); cyl(.19, 3.0, (OX, 0, -2.55), G); cyl(.26, .20, (OX, 0, -1.15), B, None, n=8)
    for z in (-2.4, -.35): plate(circ(.27), circ(.18), .07, STEEL(), empty((OX if z < -1 else -1.32, 0, z), None, (HP, 0, 0)))
    for x in (-.65, .65): box((.16, .30, .10), (x, .88, 1.27), STEEL(), None, .02); cyl(.03, .05, (x, .72, 1.27), B, None, (HP, 0, 0), 6)
    b = v["ball"]; seen = lambda t: smooth(rv - .1, rv + .15, t); bake(b, loc=lambda t: incup(.030 * seen(t) * math.exp(-1.6 * max(0, t - rv)) * math.sin(10 * (t - rv))), rot=lambda t: (0, .3 * seen(t) * math.exp(-1.6 * max(0, t - rv)) * math.sin(10 * (t - rv)), 0))
    way = [(-.80, .12, .87), (-.10, .16, .92), (.26, .10, .62), (.36, .02, .20), (.36, 0, -.10)]; gasline(way, 40, .15, lambda t: .75 * t, .055, plen(way), jit=.035, seed=3)
    l = point((-.10, -.12, 1.04), 0, (1, .82, .58), .10); bake_energy(l, lambda t: 5 + 9 * smooth(op, op + .8, t)); g = point((-.75, -.75, .95), 0, (1, .9, .75), .08); bake_energy(g, lambda t: 9 * seen(t))
    for i in range(5): tube([(1.35 + .1 * i, .55, -3.8), (1.40 + .08 * i, .50, -3.0 + .2 * i), (1.55 + .07 * i, .35, -2.5 + .3 * i)], .02, mat("vinyl", (.12, .32, .14), .7), None, 8); ball(.13, (1.52 + .07 * i, .33, -2.45 + .3 * i), mat("vinyl", (.14, .36, .15), .7), None, (.6, .3, 1.2), n=14)
    three_lights((0, 0, .3), 1.9, 1.4); area((-2.4, -4.6, -.4), (-.5, 0, -1.8), 170, (1, .86, .68), 1.5); area((.2, -4.8, 1.9), (0, .4, .5), 130, (1, .92, .80), 1.); dust((0, -1.2, .2), (1.2, .5, 1.4), 20)
    camera(keyed([(0, (-1.15, -5.7, -.55)), (op, (-.80, -5.3, .30)), (rv, (-.42, -4.3, 1.12)), (D, (-.12, -3.15, 1.10))]), keyed([(0, (-.32, 0, -1.15)), (op, (-.10, 0, -.05)), (rv, (0, 0, .30)), (D, (-.02, 0, .33))]), 45, 5., shake=.005)


def shot_jolt(D, E):
    tj, td, ts = E["jolt"], E["drop"], E["seal"]; world((.04, .11, .13), .85, (.12, .28, .32)); stage((.12, .17, .17), (.07, .25, .27), 3.0, -2.6, "concrete")
    G, B = PIPE(), BRASS()
    for x in (-1.9, -1.55, 1.35, 1.75): cyl(.12, 8, (x, 2.55, 0), mat("paint", (.16, .38, .38), .4), None, n=24); [cyl(.17, .16, (x, 2.55, z), B, None, n=8) for z in (-1.3, .3, 1.7)]
    for z in (-1.0, 1.75): tube([(-4, 2.2, z), (4, 2.2, z)], .09, G)
    for x in (-.9, .95): cyl(.24, .10, (x, 2.05, 1.75), B, None, (HP, 0, 0)); disc(.19, .03, GLOW(1.8), None, (x, 1.98, 1.75))
    env = lambda t: smooth(tj - .05, tj + .06, t) * (1 - .72 * smooth(td, ts, t)) * (1 - smooth(ts, ts + .5, t)); v = valve(); qk = quake(.075, env); bake(v["root"], loc=qk, rot=lambda t: (0, .10 * qk(t)[0], 0))
    f = ballfall(tj, td, ts); rolling(v["ball"], f); r = v["root"]; bake(v["arm"], rot=lambda t: (0, -PARK + .06 * env(t) * math.sin(24 * t), 0))
    way = [(-2.3, .16, .85), (-.75, .16, .86), (.05, .22, .88), (.36, .16, .58), (.36, .06, .25), (.36, .06, -1.85)]; s0 = plen(way[:4]) + .06
    gasline(way, 62, .15, lambda t: 1.15 * t, .072, plen(way), stop=ts - .28, s0=s0, pack=.045, jit=.055, parent=r, seed=7)
    rnd = random.Random(9)                                       # fine dust shaken from the ledges
    for i in range(18):
        x, t0 = rnd.uniform(-.75, .75), tj + rnd.uniform(0, 1.0); o = ball(rnd.uniform(.006, .012), (x, .25, 1.1), ENAMEL(), r, n=6); bake(o, loc=lambda t, x=x, t0=t0: (x + .03 * math.sin(9 * t), .30, max(.01, 1.10 - 1.4 * max(0, t - t0) ** 2)))
    three_lights((0, 0, .45), 1.7, 1.2); area((-.6, -3.6, 2.3), (.1, .3, .4), 120, (1, .90, .76), 1.); area((.8, -2.8, -1.2), (.36, .1, -.7), 40, (.60, .82, 1), .8); point((-.2, .45, 1.0), 6, AMBER, .08)
    area((0, .9, 3.6), (0, 3, .5), 150, (1, .74, .44), 1.5); l = point((.75, -.7, .35), 0, (1, .84, .6), .08); bake_energy(l, lambda t: 11 * math.exp(-((t - ts) / .30) ** 2) + 2.5 * smooth(ts, ts + .3, t))
    camera(keyed([(0, (-1.05, -2.95, 1.25)), (tj, (-.80, -2.75, 1.20)), (td, (-.42, -2.55, 1.18)), (ts, (.42, -2.60, .85)), (D, (.72, -3.05, .62))]), keyed([(0, (-.22, 0, .42)), (td, (-.12, 0, .40)), (ts, (.22, 0, .10)), (D, (.22, 0, -.02))]), 45, 5.6, lambda t: (f(t)[0], -.12, f(t)[2]), shake=.004, kick=lambda t: .010 * env(t) + (.018 * math.exp(-10 * (t - ts)) if t > ts else 0))


def shot_story(D, E):
    rp, rg, tr = E["ripple"], E["ring"], E["tripped"]; world((.18, .14, .19), .8, (.14, .24, .44)); C0, RR = (.55, 1.72), 2.9; rnd = random.Random(12)
    box((16, 16, .3), (0, 3, -.15), mat("concrete", (.10, .16, .18), .85, scale=3), None, 0)
    for x in (-1.60, 1.58): box((.045, 10, .03), (x, 2, .015), ENAMEL(), None, .01)
    for i in range(9): box((.34, .05, .012), (-3.0 + i * .75, -1.0, .008), ENAMEL(), None, 0)
    for z, hh, c, e in ((.4, 1.6, (1, .50, .20), 1.0), (1.9, 1.6, (.62, .32, .36), .8), (5.4, 5.6, (.14, .22, .42), .9)): box((26, .1, hh), (0, 10.6, z), mat("emit", c, emit=e), None, 0)
    for i in range(6): ball(1.5, (-6 + i * 2.4, 9.5, -.3), mat("vinyl", (.10, .13, .20), .9), None, (1.3, .4, .7 + .2 * (i % 2)), n=20)
    front = lambda t: 1.7 * max(0, t - rp); wave = lambda t, dd: math.exp(-((dd - front(t)) / .26) ** 2) * (t > rp); cols = [(.62, .52, .36), (.12, .34, .35), (.40, .46, .38), (.50, .33, .16)]; k = 0
    spots = [(x, y) for y in (-1.5, -.5, .5, 1.5, 2.5, 3.5) for x in (-3.05, -2.15, 2.15, 3.05)] + [(-2.6 + 1.04 * i, y) for y in (5.4, 6.4, 7.4) for i in range(6)]
    for x, y in spots:
        dd = math.hypot(x - C0[0], y - C0[1]); hh = rnd.uniform(.40, .66) + .22 * max(0, y - 4.4); w = rnd.uniform(.54, .64); k += 1
        if abs(dd - RR) < .48: continue
        b = empty((x, y, 0)); box((w, .58, hh), (0, 0, hh / 2), mat("paint", cols[(k * 3 + k // 4) % 4], .6), b, .02)
        if k % 3: box((w + .06, .64, .05), (0, 0, hh + .02), SHELL(), b, .012)
        else: prism([(-w / 2 - .05, 0), (w / 2 + .05, 0), (0, .22)], .66, SHELL(), b, (0, 0, hh))
        for i in (-1, 1): box((.14, .02, .15), (i * w * .23, -.292, hh * .62), mat("emit", (1, .50, .13), emit=2.), b, 0)
        bake(b, loc=lambda t, x=x, y=y, dd=dd: (x, y, .11 * wave(t, dd)), rot=lambda t, dd=dd: (0, .05 * wave(t, dd) * math.sin(24 * t), 0))
    for x, y in ((-1.88, .25), (-1.88, 2.2), (-1.85, 4.0), (1.86, 1.95), (1.90, 3.05)):
        tube([(x, y, 0), (x + .03, y, .4), (x + .01, y, .82)], .022, WOOD(), None, 8)
        for i in range(5): a = i * 1.257; ball(.15, (x + .11 * math.cos(a), y + .11 * math.sin(a), .82), mat("vinyl", (.10, .30, .15), .7), None, (1.1, .32, .14), (0, .45, a), 12)
    def hoop(m, r): return tube([(math.cos(6.2832 * i / 72), math.sin(6.2832 * i / 72), 0) for i in range(73)], r, m, None, 8)
    grow = lambda t: RR * smooth(rp, rp + 1.8, t); o = hoop(mat("emit", (1, .50, .10), emit=3.5), .012); o.location = (C0[0], C0[1], .05); o.visible_shadow = False; bake(o, scale=lambda t: (max(.001, grow(t)), max(.001, grow(t)), .001 if t < rp else 1.5 + 1.8 * math.exp(-((t - rg) / .25) ** 2)))
    for i in range(3):
        o = hoop(mat("emit", (.62, .88, .90), emit=1.6), .008); o.location = (C0[0], C0[1], .04); o.visible_shadow = False; t0 = rp + .22 * i
        bake(o, scale=lambda t, t0=t0: (lambda q: (q, q, 1))(max(.001, 1.7 * (t - t0)) if t0 < t < t0 + 2.1 else .001))
    ball(.07, (C0[0], C0[1], .03), GLOW(6), None, (1, 1, .4), n=18); l = point((C0[0], C0[1], .5), 0, AMBER, .2); bake_energy(l, lambda t: 5 + 26 * smooth(rp, rp + .2, t) * math.exp(-1.2 * max(0, t - rp)) + 8 * smooth(rg - .2, rg + .3, t))
    # nine boxes, all facing the lens: seven balls down in the outlet, two still in the cup
    lots = [(-.95, 0), (0, 0), (-.95, 1.15), (0, 1.15), (-.95, 2.3), (0, 2.3), (-.95, 3.45), (0, 3.45), (.95, 3.45)]
    for n, (x, y) in enumerate(lots):
        t0 = rg + .02 + n * (tr - rg - .40) / 8; dd = math.hypot(x - C0[0], y - C0[1])
        citybox((x, y, .108), .46, n not in (4, 8), lambda t, t0=t0: 1.46 * smooth(t0, t0 + .32, t) - .10 * math.exp(-6 * max(0, t - t0 - .32)) * abs(math.sin(14 * max(0, t - t0 - .32))), lambda t, dd=dd: .09 * wave(t, dd))
    # the researcher walks down the free lane on the right and stops beside the boxes
    p = person((1.03, 2.35, 0), **RESEARCHER); p.root.scale = (1.2,) * 3; go = lambda t: smooth(.2, tr - .4, t); fin = lambda t: smooth(tr - .45, tr - .1, t); st = lambda t: math.sin(10 * t) * (1 - smooth(tr - .6, tr - .4, t))
    bake(p.root, loc=lambda t: (1.03 + .03 * st(t), lerp(2.35, .15, go(t)), .03 * abs(st(t)) + .014), rot=lambda t: (0, .05 * st(t), .10 * st(t) - .50 * fin(t)))
    bake(p.head, rot=lambda t: (-.10 - .22 * fin(t) + .10 * smooth(tr + .15, tr + .35, t) * math.sin(9 * t), 0, (-.35 + .25 * math.sin(3.1 * (t - rg))) * smooth(rg, rg + .3, t) * (1 - .6 * fin(t))))
    p.arms(lambda t: {"L": (-1.15, -.10), "R": (-1.0 - .25 * math.sin(12 * t) * smooth(rg, rg + .3, t) * (1 - smooth(tr, tr + .2, t)), -.22)}); p.brow(lambda t: (.025 * smooth(tr - .1, tr + .15, t), .05)); p.blink([1.0, 2.9, 4.6, 6.1])
    cb = empty((.06, -.05, -.38), p.arm["L"], (.25, 0, 0)); prism(rrect(.25, .32, .02), .018, WOOD(), cb); prism(rrect(.21, .27, .01), .006, ENAMEL(), cb, (0, .014, -.01)); box((.10, .035, .035), (0, .01, .145), BRASS(), cb, .008); capsule(.010, .006, .14, (0, -.05, -.34), BRASS(), p.arm["R"], (-.8, 0, 0), 10)
    area((-3.4, -4.2, 4.2), (-.2, 1.4, .3), 480, (1, .78, .54), 1.8); area((3.8, -3.2, 4.2), (0, 1.6, .3), 300, (.50, .68, 1), 2.4); area((.5, 7.5, 4.2), (0, 2.2, .4), 330, (1, .56, .30), 2.); area((0, -5.2, 3.0), (0, 1.6, .3), 300, (1, .88, .72), 1.4)
    camera(keyed([(0, (1.5, -6.6, 5.0)), (rp + 1.2, (.95, -6.0, 5.2)), (rg + .3, (.35, -4.8, 5.45)), (tr - .2, (.04, -4.25, 5.55)), (D, (0, -4.1, 5.42))]), keyed([(0, (.25, 2.0, .10)), (rp + 1.2, (.25, 1.7, .10)), (rg + .3, (.08, 1.35, .10)), (tr - .2, (.02, 1.25, .10)), (D, (.02, 1.27, .10))]), 45, 7., shake=.005)


def shot_twist(D, E):
    """One picture, top to bottom: crossed-out nose, the big open guard, one sound pipe, one burner. The shake seats the ball, the pipe empties from the valve down, the flame dies."""
    ns, tm, cu = E["nose"], E["tremble"], E["cutoff"]; tj, td, ts = tm - 1.0, tm - .52, tm - .04      # shake starts, ball tips, ball seated before half time
    world((.20, .20, .17), .8, (.36, .42, .42)); FZ = -2.12; G, B, S, C, W, K = PIPE(), BRASS(), STEEL(), ENAMEL(), WOOD(), DARK()
    stage((.26, .15, .07), (.50, .52, .38), 1.4, FZ)
    env = lambda t: smooth(tj - .05, tj + .10, t) * (1 - .55 * smooth(ts, ts + .3, t)) * (1 - smooth(ts + .4, ts + 1.0, t))
    h = empty(); qk = quake(.045, env); bake(h, loc=qk, rot=lambda t: (0, .10 * qk(t)[0], 0))
    # --- kitchen: tiled lower wall, checked floor, shelf, counter, hanging pans
    teal, pale, cab = mat("paint", (.07, .25, .26), .35), mat("paint", (.12, .34, .33), .35), mat("paint", (.10, .30, .29), .4)
    for i in range(13):
        for j in range(6): box((.31, .04, .29), (-1.98 + i * .33, 1.285, FZ + .17 + j * .31), pale if (i * 5 + j * 3) % 4 == 0 else teal, None, .010)
    box((4.6, .09, .07), (0, 1.26, -.22), W, None, .012)
    for i in range(12):
        for j in range(9):
            if (i + j) % 2: box((.40, .40, .012), (-2.2 + i * .40, -2.2 + j * .40, FZ + .004), C, None, .004)
    box((.80, .26, .04), (-1.18, 1.16, 1.52), W, None, .01)
    for x in (-1.45, -.92): box((.04, .20, .16), (x, 1.19, 1.42), B, None, .008)
    for i, c in enumerate(((.72, .64, .48), (.10, .34, .34), (.80, .55, .18), (.62, .60, .50))): lathe([(.06, 0), (.08, .02), (.08, .17), (.05, .21), (.055, .25)], mat("vinyl", c, .35), None, (-1.46 + i * .19, 1.15, 1.54), n=20)
    box((1.30, .66, .84), (1.36, .94, FZ + .44), cab, None, .015); box((1.36, .74, .06), (1.36, .90, FZ + .89), W, None, .015)
    for x in (1.02, 1.56): prism(rrect(.46, .62, .03), .03, pale, None, (x, .60, FZ + .46)); ball(.026, (x + .16, .57, FZ + .64), B, None, n=12)
    lathe([(.07, 0), (.17, .11), (.16, .115), (.001, .04)], C, None, (1.02, .84, FZ + .92), n=28)
    for x, y in ((-.07, 0), (.06, -.03), (.01, .08)): ball(.066, (1.02 + x, .84 + y, FZ + 1.03), mat("vinyl", (.85, .60, .10), .4), None, n=16)
    tube([(.66, 1.12, -.40), (1.85, 1.12, -.40)], .016, B, None, 10)
    for i, (x, q) in enumerate(((.84, .17), (1.14, .13), (1.42, .19))):
        a = empty((x, 1.09, -.40)); box((.035, .02, .30), (0, 0, -.15), K, a, .006); disc(q, .05, K if i % 2 == 0 else B, a, (0, 0, -.28 - q), 32); plate(circ(q, 32), circ(q - .02, 32), .08, S, a, (0, -.01, -.28 - q), .005)
        bake(a, rot=lambda t, i=i: (0, .015 * math.sin(2 * t + i) + .24 * smooth(tj, tj + .3, t) * math.exp(-.9 * max(0, t - ts)) * math.sin(8 * t + i), 0))
    lp = empty((1.04, .55, 4.0)); cyl(.010, 2.10, (0, 0, -1.05), K, lp, n=8); lathe([(.24, -2.36), (.19, -2.25), (.07, -2.14), (.03, -2.08)], B, lp, n=32); ball(.075, (0, 0, -2.35), GLOW(5), lp, n=18); point((0, -.05, -2.52), 14, AMBER, .08, lp)
    bake(lp, rot=lambda t: (0, .006 * math.sin(2 * t) + .075 * smooth(tj, tj + .3, t) * math.exp(-.8 * max(0, t - ts)) * math.sin(6 * t), 0))
    # --- crossed-out nose above the guard
    nosesign((-.10, .10, 1.87), ns, ns + .20).scale = (1.25,) * 3
    # --- the guard, full width, cut open; its ball leaves the cup and closes the outlet
    v = valve((0, 0, 0), 1., h); f = ballfall(tj, td, ts); rolling(v["ball"], f)
    bake(v["arm"], rot=lambda t: (0, -PARK + .05 * env(t) * math.sin(24 * t), 0))
    for x in (-.65, .65): box((.10, .56, .10), (x, 1.07, .95), S, h, .015); box((.22, .04, .24), (x, 1.31, .95), S, h, .01)
    # --- the sound pipe: straight down, elbow, up into the burner; dark bore, clear front
    BX, LOW = -.25, -1.90; bore = mat("paint", (.015, .075, .09), .6); clear = glassy(alpha=.08)
    cutaway([(.19, 0), (.19, OX - BX)], G, h, (BX, 0, LOW), (0, HP, 0), wall=.055, open_=180, rim=S)
    cutaway([(.15, 0), (.15, .60)], G, h, (BX, 0, LOW), wall=.040, open_=180, rim=S)
    for loc, rot, r, a, L in (((OX, 0, LOW), (0, 0, 0), .132, 0, 1.75), ((BX, 0, LOW), (0, HP, 0), .132, 0, OX - BX), ((BX, 0, LOW), (0, 0, 0), .107, 0, .59)):
        cutaway([(r, a), (r, L)], bore, h, loc, rot, wall=.004, open_=180, rim=bore)
    for x, r, z0, z1 in ((OX, .129, LOW + .1, -.16), (BX, .104, LOW + .1, -1.32)):
        g = cyl(r, z1 - z0, (x, 0, (z0 + z1) / 2), clear, h); g.visible_shadow = False
    for x in (OX, BX): ball(.212, (x, 0, LOW), B, h, n=32)
    cutaway([(.225, -1.68), (.225, -1.58)], B, h, (OX, 0, 0), wall=.034, open_=180); cutaway([(.215, -1.06), (.215, -.96)], B, h, (OX, 0, 0), wall=.024, open_=180)
    box((.05, 1.10, .05), (OX, .75, -1.01), S, h, .008); box((.18, .04, .18), (OX, 1.25, -1.01), S, h, .01)
    # --- stove sliced open around the riser
    box((.74, .55, .86), (-.26, .53, -1.67), C, h, .02); box((.66, .012, .80), (-.26, .250, -1.67), teal, h, 0)
    box((.04, .50, .86), (-.61, .005, -1.67), C, h, .008); box((.04, .50, .38), (.09, .005, -1.43), C, h, .008)
    box((.15, .04, .86), (-.555, -.245, -1.67), C, h, .008); box((.012, .05, .78), (-.476, -.245, -1.70), B, h, .003); box((.74, .04, .06), (-.26, -.245, -1.27), C, h, .008)
    box((.80, 1.08, .04), (-.26, .28, -1.22), S, h, .010); box((.74, .05, .22), (-.26, .79, -1.09), C, h, .015)
    for z in (-1.60, -1.98): cyl(.014, .03, (-.555, -.268, z), B, h, (HP, 0, 0), 6)
    lathe([(.10, -1.34), (.13, -1.30), (.13, -1.20), (.19, -1.17), (.19, -1.13), (.12, -1.10), (.001, -1.09)], B, h, (BX, 0, 0), n=36)
    for i in range(4): a = HP * i + HP / 2; box((.15, .026, .026), (BX + .245 * math.cos(a), .245 * math.sin(a), -1.09), K, h, .005, (0, 0, a)); box((.026, .026, .11), (BX + .31 * math.cos(a), .31 * math.sin(a), -1.145), K, h, .005)
    kn = empty((-.545, -.262, -1.36), h); cyl(.052, .035, (0, -.018, 0), B, kn, (HP, 0, 0), 24); box((.022, .03, .092), (0, -.045, 0), K, kn, .006)
    # --- gas beads: a full row down to the burner; after the seat closes, the row runs out below the ball and stacks up above it
    way = [(-2.3, .02, .85), (-.75, .04, .85), (.05, .22, .88), (.36, .16, .58), (.36, .03, .20), (.36, .02, LOW), (BX, .02, LOW), (BX, .02, -1.32)]
    total = plen(way); s0 = plen(way[:4]) + .10; gap, v0, stop = .165, .95, ts - .06
    trav = lambda t: v0 * t + (total - s0 - .9) * smooth(ts - .05, cu + .55, t)
    gas = own("gasbead", (.84, .95, .91), .78, .55, .6); rnd = random.Random(5); rank = 0
    for i in range(int((total + v0 * stop) / gap) + 8):
        off = i * gap - total; lim = 1e9
        if trav(stop) - off <= s0:
            lim = max(s0 - rank * .085, trav(stop) - off); rank += 1
        k = rnd.uniform(.85, 1.12); jx, jz = clamp(rnd.gauss(0, .022), -.034, .034), clamp(rnd.gauss(0, .015), -.026, .026); o = ball(.056, way[0], gas, h, n=14); o.visible_shadow = False
        def dist_at(t, off=off, lim=lim): return min(trav(t) - off, lim)
        def loc_at(t, i=i, jx=jx, jz=jz, dist_at=dist_at):
            p = along(way, clamp(dist_at(t), 0, total)); return (p[0] + jx + .010 * wob(t, i, 1.4), p[1], p[2] + jz + .010 * wob(t, i + .5, 1.4))
        def scl_at(t, k=k, dist_at=dist_at):
            s = dist_at(t); e = max(.001, clamp(min(s / .10, (total - s) / .08))) * k; return (e, e, e)
        bake(o, loc=loc_at, scale=scl_at)
    # --- crown of small amber flames: sinks and dies when the last bead has arrived
    burn = lambda t: (1 - .45 * smooth(cu, cu + .40, t)) * (1 - smooth(cu + .42, cu + .72, t)); hot, core = mat("emit", (1, .50, .08), emit=4), mat("emit", (1, .84, .46), emit=6)
    for i in range(9):
        a = 2 * math.pi * i / 9; e = empty((BX + .135 * math.cos(a), .135 * math.sin(a), -1.135), h)
        for m, w, y in ((hot, 1., 0), (core, .5, -.022)):
            q = lathe([(.001, 0), (.030, .035), (.036, .075), (.022, .15), (.001, .24)], m, e, (0, y, 0), scale=(w, w, w), n=14); q.visible_shadow = False
        bake(e, scale=lambda t, i=i: (lambda b: (max(.001, b ** .5), max(.001, b ** .5), max(.001, b * (1 + .22 * wob(t, i, 6)))))(max(0., burn(t))))
    l = point((BX, -.12, -.86), 0, AMBER, .08, h); bake_energy(l, lambda t: 9 * burn(t) * (1 + .2 * wob(t, 3, 7)))
    # --- the cook at the stove: startled by the shake, turns the knob twice, only sparks, looks up at the guard
    tw = cu + .78; p = person((-.92, -.366, FZ), parent=h, yaw=.95, **HERO)
    reach = lambda t: smooth(tw - .36, tw - .04, t); turn = lambda t: smooth(tw, tw + .15, t) - .7 * smooth(tw + .20, tw + .30, t) + .7 * smooth(tw + .34, tw + .48, t); sad = lambda t: smooth(tw + .50, tw + .78, t)
    p.arms(lambda t: {"L": (lerp(-.25 - .75 * env(t), -1.0, sad(t)), .20 + .30 * env(t) + .50 * sad(t)), "R": (lerp(-.30 - .45 * env(t), -1.14 + .03 * turn(t), reach(t)), .12 * (1 - reach(t)))})
    bake(p.head, rot=lambda t: (.12 + .04 * math.sin(3 * t) - .10 * env(t) + .10 * reach(t) - .52 * sad(t), .07 * env(t) * math.sin(15 * t) + .10 * sad(t), -.10 + .08 * math.sin(2 * t) - .25 * env(t) - .20 * sad(t)))
    p.brow(lambda t: (.022 * env(t) + .030 * sad(t), .10 + .25 * env(t) + .25 * sad(t))); p.blink([.95, 2.95, tw - .15, tw + .62], wide=lambda t: 1 + .12 * env(t))
    bake(kn, rot=lambda t: (0, 1.5 * turn(t), 0))
    click = lambda t: math.exp(-((t - tw - .14) / .045) ** 2) + math.exp(-((t - tw - .47) / .045) ** 2)
    sp = ball(.030, (BX - .10, -.17, -1.09), mat("emit", (1, .86, .55), emit=14), h, n=10); sp.visible_shadow = False; bake(sp, scale=lambda t: (max(.001, click(t)),) * 3); l = point((BX - .10, -.24, -1.03), 0, (1, .84, .58), .04, h); bake_energy(l, lambda t: 3 * click(t))
    # --- light: bright guard, readable pipe, a glint on the ball as it seats
    three_lights((0, 0, .3), 1.8, 1.4); area((-2.3, -4.3, .5), (-.4, 0, -1.3), 150, (1, .86, .68), 1.5); area((.3, -4.7, 1.9), (0, .4, .4), 105, (1, .92, .80), 1.); area((-.7, -2.7, 2.7), (-.10, .1, 1.87), 32, (1, .90, .74), .8); area((1.9, -2.6, -.5), (.3, 0, -1.1), 38, (.62, .82, 1), .9)
    point((-.10, -.12, 1.04), 5, (1, .84, .62), .10, h); l = point((.75, -.70, .35), 0, (1, .84, .60), .08); bake_energy(l, lambda t: 9 * math.exp(-((t - ts) / .30) ** 2) + 3 * smooth(ts, ts + .3, t)); dust((0, -.9, .2), (1.1, .3, 1.5), 14)
    # --- the whole guard stays in frame from the first to the last picture
    aim = keyed([(0, (-.02, 0, .24)), (ns + .55, (-.01, 0, .20)), (td, (.03, 0, -.10)), (ts + .50, (.04, 0, -.18)), (cu + .60, (-.14, 0, -.90)), (D, (-.15, 0, -.86))])
    camera(keyed([(0, (.42, -5.90, .80)), (ns + .55, (.26, -5.60, .76)), (td, (-.10, -4.85, .66)), (ts + .50, (-.22, -4.68, .60)), (cu + .60, (.14, -5.95, .28)), (D, (-.06, -5.70, .20))]), aim, 45, 5.6, lambda t: (0, -.05, aim(t)[2]), shake=.004, kick=lambda t: .006 * env(t) + (.014 * math.exp(-9 * (t - ts)) if t > ts else 0))


def shot_close(D, E):
    """One take, one set: the technician checks the pipe, turns the handwheel of the guard, the ball travels from the outlet to the cup and stays there."""
    ck, rs, qv = E["checked"], E["reset"], E["quiver"]; r0 = rs - .64; land = r0 + 1.37      # ball leaves the seat at r0 + .45 and lands at `land`
    world((.16, .15, .12), .75, (.26, .32, .32)); around((.10, .30, .31))
    env = lambda t: smooth(qv - .02, qv + .06, t) * (1 - smooth(qv + .35, qv + .75, t)); h = empty(); qk = quake(.016, env); bake(h, loc=qk)
    K = kitchen(h, False); service(h, lambda t: .9 * t)
    bake(K["lamp"], rot=lambda t: (0, .015 * math.sin(2 * t) + .15 * smooth(qv, qv + .15, t) * math.sin(8 * (t - qv)), 0))
    pilot(h, (.79, 1.15, .955), lambda t: smooth(land + 1.1, land + 1.35, t), 3.)      # gas is back at the stove
    ball(.62, (.12, -.50, .012), mat("vinyl", (.72, .50, .18), .95), h, (1.2, .72, .018), n=40); ball(.48, (.12, -.50, .018), mat("vinyl", (.16, .40, .40), .95), h, (1.2, .72, .018), n=40)
    # the guard, large, cut open, standing on its outlet pipe in the kitchen
    VX, VY, VZ, VS = -.45, .10, .70, .50; sw = armswing(r0); v = valve((VX, VY, VZ), VS, h, swing=sw); back = ballreset(r0); B, S, C = BRASS(), STEEL(), ENAMEL()
    f = lambda t: back(t) if t < qv - .02 else incup(.030 * env(t) * math.sin(26 * (t - qv)))
    rolling(v["ball"], f); box((.27, .035, .085), (.150, -.055, 0), B, v["arm"], .015); cyl(.075, .05, (0, -.065, 0), S, v["arm"], (HP, 0, 0), 24)
    for x in (-.40, .40):
        box((.045, .045, .64), (VX + x, VY + .33, .32), DARK(), h, .008); box((.11, .11, .02), (VX + x, VY + .33, .015), S, h, .006)
    cyl(.135, .025, (VX + OX * VS, VY, .018), B, h, n=32)
    c = v["control"]                                               # handwheel with a crank knob on the shaft of the arm
    plate(circ(.35), circ(.295), .07, B, c, (0, .20, 0), .012); box((.62, .055, .075), (0, .20, 0), S, c, .015); box((.075, .055, .62), (0, .20, 0), S, c, .015)
    for i in range(8): q = math.pi * i / 4; ball(.048, (.345 * math.cos(q), .20, .345 * math.sin(q)), C if i % 4 == 2 else B, c, n=14)
    cyl(.035, .12, (0, .28, .322), C, c, (HP, 0, 0), 16); ball(.05, (0, .35, .322), C, c, n=16)
    # gas flows again through the open outlet once the ball is out of the way
    way = [(-1.60, .18, .85), (-.75, .20, .86), (.05, .24, .88), (.36, .16, .58), (.36, .06, .20), (.36, .06, -1.32)]
    gasline(way, 26, .16, lambda t: 1.9 * max(0, t - land - .05), .058, jit=.03, parent=v["root"], seed=6)
    # the technician walks along the pipe, then turns the wheel
    PX, PYY, YW = VX + .87, VY + .36, -1.2; p = person((.95, PYY, 0), parent=h, yaw=YW, **TECH)
    go = lambda t: smooth(.20, 1.35, t); insp = lambda t: 1 - smooth(1.40, 1.80, t); w1 = lambda t: smooth(r0 - .42, r0 - .06, t); w2 = lambda t: smooth(r0 + 2.02, r0 + 2.36, t); walk = lambda t: smooth(.2, .35, t) * (1 - smooth(1.2, 1.35, t))
    bake(p.root, loc=lambda t: (lerp(.95, PX, go(t)) + .13 * w2(t), PYY, .025 * abs(math.sin(10 * t)) * walk(t)), rot=lambda t: (0, .04 * math.sin(10 * t) * walk(t), lerp(-.80, YW, go(t)) + .35 * w2(t)))
    watch = lambda t: w1(t) * (1 - w2(t))
    bake(p.head, rot=lambda t: (-.20 * insp(t) + .16 * watch(t) + .03 * math.sin(3 * t), .06 * w2(t), .22 * insp(t) + .10 * math.sin(5 * t) * insp(t) + .20 * watch(t) + .55 * w2(t)))
    p.brow(lambda t: (.022 * w2(t), -.05)); p.blink([.95, 2.2, land + .55, 5.5])
    def grip(t):
        """Shoulder angles and stretch that keep the right hand on the crank knob."""
        s = sw(t); dx = (VX + 1.30 * VS) - (PX + .225 * math.cos(YW)); dy = (VY + (.42 - .322 * math.sin(s)) * VS) - (PYY + .225 * math.sin(YW)); dz = VZ + (PIVOT[1] + .322 * math.cos(s)) * VS - .90
        lx, ly = dx * math.cos(YW) + dy * math.sin(YW), -dx * math.sin(YW) + dy * math.cos(YW); q = math.sqrt(lx * lx + ly * ly + dz * dz)
        return (math.asin(clamp(ly / q, -1, 1)), math.atan2(-lx, -dz), q / .335)
    def right(t):
        g = grip(t); a = vlerp((-.35, -.15, 1.), g, w1(t)); return vlerp(a, (-1.75 + .04 * math.sin(7 * t), 0., 1.), w2(t))
    ar, al = p.arm["R"], p.arm["L"]; bake(ar, rot=lambda t: (right(t)[0], right(t)[1], 0), scale=lambda t: (1, 1, right(t)[2]))
    bake(al, rot=lambda t: (lerp(-.30, -2.45 + .14 * math.sin(6 * t), insp(t)), .14, 0))
    th = capsule(.027, .023, .085, (0, -.045, -.335), mat("vinyl", (.78, .45, .30), .42), ar, (-HP, 0, 0), 14); bake(th, scale=lambda t: (max(.001, w2(t)),) * 3)
    cyl(.026, .16, (0, 0, -.40), DARK(), al, n=16); lathe([(.03, -.48), (.07, -.615), (.075, -.60), (.035, -.55)], B, al, n=24); ball(.055, (0, 0, -.60), GLOW(7), al, (1, 1, .5), n=16)
    l = point((0, 0, -.74), 0, (1, .84, .58), .06, al); bake_energy(l, lambda t: 1.5 + 7.5 * insp(t))
    for x, t0 in zip(JOINTS[::-1], (ck, ck + .32, ck + .64)):      # each tight joint answers with a small green bead
        o = ball(.034, (x, PY - .09, PZ + .10), mat("emit", (.20, .90, .50), emit=2.5), h, n=16); bake(o, scale=lambda t, t0=t0: (max(.001, smooth(t0, t0 + .12, t) * (1 + .7 * math.exp(-7 * max(0, t - t0 - .1)))),) * 3)
    # open tool box on the floor, the thing that rattles in the quiver
    W = WOOD(); tb = empty((.50, -.30, .02), h, (0, 0, .25)); box((.44, .22, .02), (0, 0, .015), W, tb, .005)
    for sg in (-1, 1): box((.44, .02, .13), (0, sg * .10, .075), W, tb, .006); box((.02, .20, .26 if sg else .1), (sg * .215, 0, .14), W, tb, .006)
    cyl(.014, .43, (0, 0, .245), B, tb, (0, HP, 0), 14)
    for x, y, k in ((-.10, .04, .30), (.03, -.03, .24), (.12, .04, .27)): cyl(.012, k, (x, y, .03 + k / 2), S, tb, n=10); cyl(.022, .09, (x, y, k), mat("vinyl", (.85, .55, .12), .4), tb, n=14)
    bake(tb, loc=lambda t: (.50 + .008 * env(t) * math.sin(31 * t), -.30, .02 + .014 * env(t) * abs(math.sin(27 * t))), rot=lambda t: (0, .05 * env(t) * math.sin(29 * t), .25))
    room_lights(.95); area((-1.0, -2.2, 2.0), (VX, .2, .95), 34, (1, .90, .74), .7); point((VX - .08, VY + .20, VZ + .52), 1.6, AMBER, .05, h)
    g = point((VX - .40, -.35, 1.25), 0, (1, .88, .68), .06); bake_energy(g, lambda t: 1 + 3.5 * smooth(land - .1, land + .2, t) * (1 - .5 * smooth(land + .8, land + 1.4, t))); dust((0, -.5, 1.2), (1.1, .5, .9), 16)
    m0, m1 = r0 + .05, land + .85                                  # macro from the grip until the ball has rested in the cup
    camera(keyed([(0, (.58, -1.10, 1.52)), (.12, (.58, -1.14, 1.52)), (1.02, (.12, -2.85, 1.56)), (1.25, (.06, -2.90, 1.52)), (m0, (-.22, -2.45, 1.16)), (m1, (-.40, -2.15, 1.12)), (qv - .05, (-.10, -3.95, 1.28)), (D, (-.06, -4.15, 1.24))]),
           keyed([(0, (.62, .8, 1.36)), (.12, (.62, .8, 1.36)), (1.02, (-.02, .7, 1.14)), (1.25, (-.05, .6, 1.10)), (m0, (-.35, .1, .83)), (m1, (-.42, .1, .84)), (qv - .05, (-.08, .2, .86)), (D, (-.08, .2, .84))]), 45, 5.6, shake=.004, kick=lambda t: .004 * env(t))

def citybox(loc, s, tripped, fn, bump):
    """Valve box of the model city, with a drop-down front so that the ball faces the lens. fn(t) = opening angle, bump(t) = lift by the ripple."""
    r = empty(loc); r.scale = (s,) * 3; P, B, C = SHELL(), BRASS(), ENAMEL()
    for sx, sz, x, z in ((.1, 1.34, -.85, .55), (.1, 1.34, .85, .55), (1.8, .1, 0, 1.17), (1.8, .12, 0, -.06)): box((sx, 1.0, sz), (x, .24, z), P, r, .02)
    box((1.8, .06, 1.34), (0, .76, .55), C, r, 0); box((2.0, 1.10, .12), (0, .28, -.17), mat("concrete", (.36, .35, .30), .85), r, .02)
    cutaway([(.06, 0), (.06, .26), (.09, .36), (.32, .52)], B, r, (-.42, .06, 0), wall=.045, open_=170, n=20)
    cutaway([(.27, -.02), (.27, .03)], B, r, (.42, .06, 0), wall=.11, open_=2, n=24); cyl(.16, .01, (.42, .06, .006), DARK(), r, n=20)
    ball(.24, (.42, .06, .209) if tripped else (-.42, .06, .62), mat("vinyl", VERMILION, .14), r, n=26)
    d = empty((0, -.30, -.08), r); prism(rrect(1.84, 1.30, .08), .05, P, d, (0, 0, .65)); prism(rrect(1.50, .98, .10), .04, mat("paint", (.09, .30, .30), .4), d, (0, -.035, .65)); prism(rrect(1.60, 1.06, .08), .02, mat("paint", (.34, .40, .34), .5), d, (0, .03, .65))
    ball(.065, (0, -.08, 1.18), B, d, n=14)
    bake(d, rot=lambda t: (fn(t), 0, 0)); bake(r, loc=lambda t: (loc[0], loc[1], loc[2] + bump(t))); return r

def soften(P, k=2):
    """Round the corners of a closed outline."""
    for i in range(k): P = [vlerp(a, b, f) for a, b in zip(P, P[1:] + P[:1]) for f in (.22, .78)]
    return P

def nosesign(loc, t0, t1):
    """Hanging sign: a cream face in side profile that sniffs, crossed out by two thick amber bars at t0 and t1."""
    nz = empty(loc); B, C, INK = BRASS(), mat("vinyl", (.74, .68, .54), .5), mat("paint", (.02, .08, .10), .5); amber = own("amberbar", (.98, .46, .012), 1., .30, .35, (1, .42, .0))
    plate(circ(.38), circ(.345), .05, B, nz, (0, .10, 0), .008); disc(.35, .02, mat("paint", (.02, .11, .13), .6), nz, (0, .13, 0)); cyl(.012, 1.9, (0, .13, 1.32), B, nz, n=10)
    for i in range(8): a = math.pi * (i + .5) / 4; ball(.012, (.362 * math.cos(a), .07, .362 * math.sin(a)), STEEL(), nz, n=8)
    face = empty((.055, .075, .0), nz)
    prof = [(.09, .27), (.00, .245), (-.05, .17), (-.030, .10), (-.10, .02), (-.185, -.055), (-.185, -.105), (-.13, -.125), (-.055, -.120), (-.055, -.145), (-.090, -.170), (-.080, -.195), (-.050, -.202), (-.078, -.222), (-.060, -.262), (.02, -.285), (.12, -.265), (.22, -.17), (.268, -.03), (.25, .11), (.18, .215)]
    prism(soften(prof), .07, C, face, bevel=.004)
    ball(.021, (-.120, -.037, -.092), INK, face, (1.35, .3, .7), n=14)                      # nostril
    tube([(-.085, -.040, -.030), (-.058, -.040, -.050), (-.050, -.040, -.080), (-.068, -.040, -.108)], .007, INK, face, 8)     # wing of the nose
    tube([(-.005, -.040, .085), (.020, -.040, .068), (.050, -.040, .066), (.078, -.040, .082)], .008, INK, face, 8)            # closed eye
    tube([(-.035, -.040, .150), (.02, -.040, .172), (.08, -.040, .160)], .011, INK, face, 8)                                   # brow
    lines = empty((0, 0, 0), nz)                                                              # two sniff lines drawn towards the nostril
    for z, x in ((-.125, -.285), (-.185, -.245)): tube([(x + .13 * i / 8, .06, z + .016 * math.sin(i * 1.55)) for i in range(9)], .0085, mat("emit", (.62, .88, .86), emit=1.2), lines, 8)
    calm = lambda t: 1 - smooth(t0 + .05, t0 + .35, t); bake(lines, loc=lambda t: (.022 * math.sin(9 * t) * calm(t), 0, .006 * math.sin(9 * t) * calm(t)))
    bake(face, rot=lambda t: (0, .07 * math.sin(9 * t) * calm(t), 0))
    for i, (a, q) in enumerate(((HP / 2, t0), (-HP / 2, t1))):
        o = box((.80, .045, .130), (0, -.02 - .05 * i, 0), amber, nz, .02, (0, a, 0)); bake(o, scale=lambda t, q=q: (max(.001, smooth(q, q + .14, t) * (1 + .08 * math.exp(-9 * max(0, t - q - .13)))), 1, 1))
    hit = lambda t: smooth(t0 + .02, t0 + .10, t) * math.exp(-5 * max(0, t - t0)) + smooth(t1 + .02, t1 + .10, t) * math.exp(-5 * max(0, t - t1))
    bake(nz, loc=lambda t: (loc[0], loc[1], loc[2] + .008 * math.sin(3 * t) - .020 * hit(t)), rot=lambda t: (0, .025 * math.sin(2.4 * t) + .05 * hit(t) * math.sin(22 * (t - t0)), 0)); return nz
