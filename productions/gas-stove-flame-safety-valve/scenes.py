"""Scenes of gas-stove-flame-safety-valve, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
BX, KX, VZ, TR = -.55, .42, -.72, .16          # burner axis, knob and valve axis, seat height, valve travel
PX, PY, PT = -.05, -.12, .42                   # probe position and height of its tip
WIRE = [(PX, PY, -.22), (PX, -.20, -.55), (PX, -.20, -1.85), (.02, -.18, -2.16), (.22, -.08, -2.27), (KX, 0, -2.25), (KX, 0, -2.10)]
GASWAY = [(1.7, 0, VZ - .30), (KX + .34, -.02, VZ - .30), (KX + .285, -.06, VZ - .20), (KX + .22, -.08, VZ - .10), (KX + .10, -.09, VZ + .02), (KX + .02, -.10, VZ + .16), (KX - .20, -.05, VZ + .24), (BX, 0, VZ + .24), (BX, 0, -.12)]
HOOK_LOC, HOOK_TGT = (-.45, -3.15, 1.55), (-.26, -.10, .03)
HALF = math.pi / 2


# --- small tools -------------------------------------------------------------
def glide(*keys):
    """Continuous camera path through (time, point) keys, at rest at both ends."""
    n = len(keys); tan = []
    for i in range(n):
        if i in (0, n - 1): tan.append((0, 0, 0))
        else:
            dt = keys[i + 1][0] - keys[i - 1][0]
            tan.append(tuple(.65 * (b - a) / dt for a, b in zip(keys[i - 1][1], keys[i + 1][1])))
    def f(t):
        if t <= keys[0][0]: return keys[0][1]
        if t >= keys[-1][0]: return keys[-1][1]
        i = max(j for j in range(n - 1) if keys[j][0] <= t)
        h = keys[i + 1][0] - keys[i][0]; u = (t - keys[i][0]) / h
        a, b, c, d = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, 3 * u * u - 2 * u ** 3, u ** 3 - u * u
        return tuple(a * p + b * h * m + c * q + d * h * r for p, m, q, r in zip(keys[i][1], tan[i], keys[i + 1][1], tan[i + 1]))
    return f

def follow(path, u):
    L = [math.dist(a, b) for a, b in zip(path, path[1:])]; s = clamp(u) * sum(L)
    for a, b, l in zip(path, path[1:], L):
        if s <= l: return vlerp(a, b, s / max(l, 1e-6))
        s -= l
    return tuple(path[-1])

def GAS(): return own("gaspuff", (.78, .92, .95), .42, .9, .5)
def GLOW(): return mat("emit", (1, .52, .10), emit=5)
def TEAL(): return mat("paint", (.06, .20, .23), .35)
def CREAMY(): return mat("paint", (.72, .60, .43), .4)
def IRON(): return mat("paint", (.035, .045, .05), .5)
def COPPER(): return mat("metal", (.86, .50, .18), .3)


# --- the stove: the same parts in every shot -----------------------------------
def burner(par=None):
    r = empty((BX, 0, 0), par); AL = mat("metal", (.62, .63, .62), .35)
    lathe([(.001, 0), (.50, 0), (.56, .02), (.545, .04), (.47, .016), (.001, .014)], STEEL(), r, n=56)
    lathe([(.30, .01), (.37, .035), (.37, .13), (.33, .155), (.33, .215), (.30, .22)], AL, r, n=56)
    for i in range(24):
        a = 2 * math.pi * i / 24; box((.07, .05, .07), (.345 * math.cos(a), .345 * math.sin(a), .185), AL, r, .008, (0, 0, a))
    lathe([(.001, .215), (.385, .215), (.405, .232), (.40, .262), (.30, .292), (.001, .305)], mat("paint", (.05, .075, .085), .3), r, n=56)
    lathe([(.001, .29), (.13, .30), (.14, .312), (.11, .32), (.001, .322)], BRASS(), r, n=36)
    for a in (.6, 2.7, 4.8): cyl(.022, .02, (.25 * math.cos(a), .25 * math.sin(a), .305), BRASS(), r, n=6)
    return r

def grate(par=None):
    r = empty((BX, 0, 0), par)
    for d in (48, 132, 214):
        a = math.radians(d); c, s = math.cos(a), math.sin(a)
        tube([(.68 * c, .68 * s, .02), (.68 * c, .68 * s, .43), (.24 * c, .24 * s, .45)], .032, IRON(), r, 12)
        lathe([(.06, 0), (.06, .025), (.04, .04)], IRON(), r, (.68 * c, .68 * s, 0), n=20)

def flames(amt, par=None, n=20, light=9.):
    """Ring of blue tongues with amber tips; amt(t) 0..1."""
    B, C, A = own("flameblue", (.04, .22, 1), .46, 2.6, .5), own("flamecore", (.30, .70, 1), .62, 3.4, .5), own("flametip", (1, .48, .08), .55, 3.2, .5)
    r = empty((BX, 0, 0), par)
    for i in range(n):
        a = 2 * math.pi * i / n; e = empty((.375 * math.cos(a), .375 * math.sin(a), .195), r)
        for prof, m in (([(.001, 0), (.035, .03), (.055, .10), (.048, .20), (.022, .33), (.001, .43)], B), ([(.001, 0), (.022, .02), (.032, .07), (.018, .15), (.001, .21)], C), ([(.001, .24), (.022, .29), (.026, .35), (.014, .44), (.001, .52)], A)):
            o = lathe(prof, m, e, n=14); o.visible_shadow = False
        def scl(t, i=i):
            k = clamp(amt(t), 0, 1.3); w = min(1, k * 1.8)
            return (max(.001, w * (1 + .12 * wob(t, i + 40, 5))), max(.001, w), max(.001, k * (1 + .42 * wob(t, i, 4.5) + .08 * math.sin(t * 31 + i * 2.1))))
        bake(e, rot=lambda t, i=i, a=a: (.16 * wob(t, i + 9, 4), .52 + .20 * wob(t, i + 20, 3.5), a), scale=scl)
    l = point((BX, -.62, .45), 0, (.35, .60, 1), .12, par); bake_energy(l, lambda t: light * clamp(amt(t)) * (1 + .3 * wob(t, 3, 6)))
    q = point((BX + .1, .1, .75), 0, (1, .62, .28), .12, par); bake_energy(q, lambda t: light * .6 * clamp(amt(t)) * (1 + .3 * wob(t, 5, 7)))

def probe(heat, par=None, light=3.5):
    """Bare metal pin beside the burner; heat(t) 0..1 turns it from grey to amber, tip first."""
    r = empty((PX, PY, 0), par)
    lathe([(.030, -.24), (.040, -.22), (.040, PT - .03), (.028, PT - .008), (.001, PT)], mat("metal", (.50, .53, .55), .35), r, n=24)
    lathe([(.07, -.10), (.075, -.08), (.075, .02), (.065, .07), (.045, .09)], mat("vinyl", (.80, .74, .62), .5), r, n=24)
    lathe([(.10, .0), (.10, .035)], BRASS(), r, n=6, sharp=True)
    box((.22, .09, .02), (-.10, .02, .012), STEEL(), r, .006); cyl(.022, .025, (-.17, .02, .03), BRASS(), r, n=6)
    for i, (L, al, em) in enumerate(((.17, .42, 2.2), (.25, .42, 2.6), (.33, .40, 3.0))):
        q = .042 + .0025 * i
        o = lathe([(.001, -L), (q, -L), (q, -.03), (q * .7, -.007), (.001, .003 + .002 * i)], own("heat" + str(i), (1, .44, .055), al, em, .5), r, (0, 0, PT), n=24); o.visible_shadow = False
        def scl(t, i=i):
            k = smooth(i / 3.6, (i + 1.6) / 3.6, heat(t)); e = 1 if k > .01 else .001
            return (e, e, max(.001, k))
        bake(o, scale=scl)
    l = point((PX + .10, PY - .22, PT - .04), 0, (1, .52, .14), .05, par); bake_energy(l, lambda t: light * clamp(heat(t)))

def wire(cur, par=None):
    tube(WIRE, .024, mat("paint", (.40, .22, .08), .35), par, 12)
    for p in (WIRE[1], (PX, -.20, -1.25)): box((.09, .06, .05), p, BRASS(), par, .012)
    if cur: flow(WIRE, cur, GLOW(), 15, .42, .036, parent=par)

def knob(press, par=None):
    """Push knob on the hob with its return spring and long rod. press(t) 0..1."""
    M = mat("vinyl", (.15, .22, .24), .4); h = empty((KX, 0, 0), par)
    lathe([(.30, 0), (.31, .015), (.28, .035), (.16, .04)], BRASS(), h, n=44)
    s = spring(.12, .20, 4, STEEL(), .016, h, (0, 0, .04)); bake(s, scale=lambda t: (1, 1, (.20 - TR * clamp(press(t))) / .20))
    k = empty((KX, 0, 0), par); bake(k, loc=lambda t: (KX, 0, -TR * press(t)))
    lathe([(.20, .24), (.25, .25), (.255, .28), (.235, .40), (.21, .435), (.001, .44)], M, k, n=48)
    for i in range(18):
        a = 2 * math.pi * i / 18; box((.03, .035, .13), (.245 * math.cos(a), .245 * math.sin(a), .325), M, k, .01, (0, -.12, a))
    lathe([(.257, .245), (.268, .255), (.257, .27)], BRASS(), k, n=48)
    box((.018, .10, .012), (0, -.15, .441), mat("vinyl", (.85, .78, .62), .4), k, .004)
    cyl(.040, .24 - VZ + .015, (0, 0, (.24 + VZ - .015) / 2), STEEL(), k, n=20)
    for z in (.02, -.16, -.40): cyl(.052, .025, (0, 0, z), BRASS(), k, n=20)
    return k

def thumb(press, lift, par=None):
    """The hero's big thumb resting on the knob; lift(t) raises it clear."""
    S, N, C = mat("vinyl", SKIN, .42), mat("vinyl", (.90, .62, .48), .25), mat("vinyl", HERO["coat"], .5)
    T = empty((KX, 0, 1), par, (-.12, .46, 0))
    bake(T, loc=lambda t: (KX + .25 * lift(t), 0, .44 + .138 - TR * press(t) + lift(t)))
    capsule(.172, .150, .50, (0, 0, .50), S, T, n=32); ball(.158, (.015, 0, .015), S, T, (1.03, 1, .93)); ball(.182, (0, 0, .52), S, T, (1, 1, .85))
    n = empty((0, 0, 0), T, (0, 0, .95)); ball(.105, (-.112, 0, .05), N, n, (.45, .92, 1.25), n=24)
    for z in (.34, .39): lathe([(.150, z - .012), (.170, z), (.150, z + .012)], S, T, n=28)
    capsule(.21, .17, .45, (.12, .02, .95), S, T, (0, .20, 0)); ball(.33, (.24, .03, 1.12), S, T, (1.05, .85, 1))
    for j in range(4): capsule(.105, .092, .27, (.47, -.22 + .15 * j, 1.05), S, T, (0, .25, 0), 18)
    lathe([(.22, 1.30), (.27, 1.32), (.27, 1.45), (.2, 1.46)], mat("vinyl", HERO["shirt"], .5), T, (.12, 0, 0), n=30)
    lathe([(.26, 1.40), (.32, 1.42), (.34, 2.1), (.2, 2.12)], C, T, (.12, 0, 0), n=30)
    return T

def valve(op, cur):
    """Sliced valve body: vermilion disc under its seat, spring, stem, plate and electromagnet. op(t) 0 shut .. 1 open."""
    r = empty((KX, 0, VZ)); B = TEAL(); X = (0, HALF, 0); IR = mat("metal", (.55, .57, .58), .35)
    for z0, z1, o in ((-1.22, -.42, 172), (-.42, -.18, 232), (-.18, .12, 172), (.12, .36, 232), (.36, .46, 172)): cutaway([(.36, z0), (.36, z1)], B, r, wall=.048, open_=o)
    for z in (-1.14, -.50, -.10, .42): cutaway([(.40, z - .022), (.40, z + .022)], BRASS(), r, wall=.045, open_=176)
    cutaway([(.37, .46), (.37, .52)], BRASS(), r, wall=.31, open_=172); lathe([(.12, .52), (.12, .60)], BRASS(), r, n=6, sharp=True)
    cutaway([(.315, 0), (.315, .055)], BRASS(), r, wall=.165, open_=172); cutaway([(.20, -.025), (.20, .0)], BRASS(), r, wall=.045, open_=172)
    cutaway([(.315, -.58), (.315, -.54)], STEEL(), r, wall=.262, open_=172)
    for sg, z in ((-1, .24), (1, -.30)):
        cutaway([(.140, -.05), (.140, .05)], BRASS(), r, (sg * .41, 0, z), X, wall=.04, open_=170)
        cyl(.105, .05, (-sg * .375, .02, z), BRASS(), r, X, 6); cyl(.055, .05, (-sg * .415, .02, z), STEEL(), r, X, 6)
    lathe([(.30, -1.28), (.385, -1.27), (.385, -1.21), (.30, -1.195)], BRASS(), r, n=44); lathe([(.10, -1.42), (.105, -1.28)], BRASS(), r, n=6, sharp=True); cyl(.055, .06, (0, 0, -1.44), STEEL(), r, n=20)
    for a in (200, 235, 270, 305, 340): q = math.radians(a); cyl(.024, .03, (.34 * math.cos(q), .34 * math.sin(q), -1.185), STEEL(), r, n=6)
    # electromagnet
    box((.50, .16, .055), (0, 0, -1.155), IR, r, .012); cyl(.072, .27, (0, 0, -1.005), IR, r, n=28)
    for sg in (-1, 1): box((.06, .15, .27), (sg * .215, 0, -1.005), IR, r, .010)
    for z in (-1.125, -.905): cyl(.150, .014, (0, 0, z), mat("vinyl", (.80, .74, .62), .5), r, n=32)
    spring(.112, .19, 7, COPPER(), .0175, r, (0, 0, -1.11))
    g = lathe([(.136, -1.108), (.142, -1.09), (.142, -.93), (.136, -.915)], own("coilglow", (1, .50, .09), .42, 2.6, .5), r, n=32); g.visible_shadow = False
    bake(g, scale=lambda t: (lambda k: (k, k, 1) if k > .82 else (.001, .001, .001))(.80 + .22 * clamp(cur(t)) + .015 * math.sin(t * 22) * clamp(cur(t))))
    l = point((0, -.36, -.92), 0, (1, .55, .16), .06, r); bake_energy(l, lambda t: 5 * clamp(cur(t)))
    # moving group
    m = empty((0, 0, 0), r); bake(m, loc=lambda t: (0, 0, -TR * op(t)))
    lathe([(.001, -.11), (.11, -.11), (.235, -.095), (.255, -.075), (.255, -.045), (.225, -.025), (.001, -.025)], SAFE(), m, n=52)
    cyl(.030, .56, (0, 0, -.385), STEEL(), m, n=20); lathe([(.06, -.15), (.06, -.108)], BRASS(), m, n=6)
    lathe([(.001, -.71), (.235, -.71), (.245, -.70), (.245, -.67), (.235, -.66), (.001, -.66)], IR, m, n=44); lathe([(.055, -.662), (.055, -.625)], BRASS(), m, n=6)
    s = spring(.150, .43, 6, mat("metal", (.66, .68, .70), .28), .019, r, (0, 0, -.54)); bake(s, scale=lambda t: (1, 1, (.43 - TR * op(t)) / .43))
    return r

def gasline(through):
    """See-through pipes from the supply to the valve and on to the burner, with the gas in them."""
    G = glassy((.66, .86, .92), .20); z, y = VZ + .24, VZ - .30
    tube([(KX - .37, 0, z), (BX, 0, z), (BX, 0, -.20)], .095, G, None, 20); tube([(KX + .37, 0, y), (2.6, 0, y)], .095, G, None, 20)
    lathe([(.115, -.26), (.12, -.20), (.17, -.12), (.17, -.075)], BRASS(), None, (BX, 0, 0), n=36); lathe([(.135, -.30), (.135, -.24)], BRASS(), None, (BX, 0, 0), n=6, sharp=True)
    for x in (1.15, 1.95): cutaway([(.115, -.035), (.115, .035)], STEEL(), None, (x, 0, y), (0, HALF, 0), wall=.02, open_=60); box((.05, .74, .05), (x, .47, y), STEEL(), None, .01)
    box((.05, .72, .05), (BX, .46, z), STEEL(), None, .01)
    flow(GASWAY, through, GAS(), 34, .42, .040, .012, 4)
    rnd = random.Random(8)
    for i in range(20):                                                     # supply gas, always waiting under the valve
        p = (KX + rnd.uniform(.50, 1.5), rnd.uniform(-.04, .04), y + rnd.uniform(-.045, .045)) if i < 12 else (KX + rnd.choice([-1, 1]) * rnd.uniform(.20, .27), rnd.uniform(-.12, .0), VZ + rnd.uniform(-.49, -.33))
        o = ball(rnd.uniform(.022, .036), p, GAS(), n=10); o.visible_shadow = False
        bake(o, loc=lambda t, p=p, i=i: (p[0] + .05 * wob(t, i, 1.4), p[1], p[2] + .03 * wob(t, i + 50, 1.6)))

def machine(press, op, heat, cur, fire, lift=None, through=None, beads=True):
    burner(); grate(); flames(fire); probe(heat); wire(cur if beads else None); knob(press); valve(op, cur); gasline(through or op)
    if lift: thumb(press, lift)


# --- settings ------------------------------------------------------------------
def hob(tile=(.78, .66, .47), top=(.20, .34, .36)):
    """Enamel stove top with the tiled wall behind it."""
    box((5.2, 2.14, .08), (0, .45, -.04), mat("paint", top, .4), None, .01); box((5.2, .035, .11), (0, -.635, -.05), STEEL(), None, .01)
    box((5.2, .06, .06), (0, 1.44, .03), STEEL(), None, .01); box((6.4, .1, 3.4), (0, 1.60, 1.5), mat("concrete", tuple(c * .6 for c in tile), .85), None, 0)
    rnd = random.Random(2); ms = [mat("paint", tuple(c * q for c in tile), .35) for q in (.92, 1., 1.06)]
    for j in range(7):
        for i in range(10): box((.485, .05, .325), (-2.35 + i * .5 + .25 * (j % 2), 1.53, .23 + j * .34), rnd.choice(ms), None, .012)

def front(gap):
    """Cream oven front in two halves; gap(t) is how far each half has slid aside."""
    for sg in (-1, 1):
        e = empty((0, 0, 0)); bake(e, loc=lambda t, sg=sg: (-.07 + sg * gap(t), 0, 0)); C = CREAMY(); x = sg * 1.16
        box((2.31, .06, 2.60), (x, -.70, -1.41), C, e, .015); box((2.0, .03, 1.65), (x, -.74, -1.72), mat("paint", (.80, .68, .50), .4), e, .03)
        box((1.5, .02, 1.05), (x + sg * .1, -.76, -1.75), mat("paint", (.06, .13, .15), .25), e, .03)
        cyl(.040, 2.0, (x, -.90, -.62), BRASS(), e, (0, HALF, 0), 20)
        for q in (.25, 2.0): cyl(.028, .18, (sg * q, -.81, -.62), STEEL(), e, (HALF, 0, 0), 14); cyl(.05, .02, (sg * q, -.735, -.62), STEEL(), e, (HALF, 0, 0), 20)
        for q in (.12, .75, 1.4, 2.1): cyl(.022, .02, (sg * q, -.735, -.24), BRASS(), e, (HALF, 0, 0), 6)

def cabinet(kind):
    """Inside of the stove, below the hob, behind the mechanism."""
    W = {"cream": mat("paint", (.62, .50, .34), .5), "wood": mat("wood", (.40, .20, .08), .55, scale=3), "petrol": mat("paint", (.055, .17, .20), .5), "grey": mat("concrete", (.27, .35, .40), .85, scale=2)}[kind]
    box((5.4, .1, 2.8), (0, .88, -1.46), W, None, 0); box((5.4, 1.7, .1), (0, .08, -2.82), W, None, 0)
    for sg in (-1, 1): box((.1, 1.5, 2.8), (sg * 2.5, .15, -1.46), W, None, 0)
    if kind == "cream":
        for i in range(9): box((.035, .05, 2.6), (-2.2 + i * .55, .82, -1.42), mat("paint", (.70, .58, .40), .5), None, .012)
        for z in (-.98, -2.35):
            box((5, .05, .12), (0, .79, z), STEEL(), None, .01)
            for i in range(12): cyl(.028, .03, (-2.3 + i * .42, .75, z), BRASS(), None, (HALF, 0, 0), 6)
        tube([(-1.1, .62, -2.8), (-1.1, .62, -1.3), (-2.4, .62, -1.3)], .06, TEAL())
    elif kind == "wood":
        for i in range(12): box((.018, .03, 2.7), (-2.3 + i * .42, .825, -1.42), mat("wood", (.12, .055, .025), .6), None, 0)
        box((5, .24, .06), (0, .70, -2.42), mat("wood", (.30, .14, .055), .5), None, .012); box((5, .06, .14), (0, .80, -.40), mat("wood", (.26, .12, .05), .5), None, .012)
        for i, c in enumerate(((.10, .30, .33), (.75, .62, .42), (.62, .40, .12))): lathe([(.10, 0), (.12, .02), (.12, .26), (.05, .33), (.05, .40)], mat("paint", c, .35), None, (-1.0 + i * .34, .66, -2.39), n=28)
        for i in range(8): cyl(.025, .03, (-2.0 + i * .55, .765, -.40), BRASS(), None, (HALF, 0, 0), 6)
    elif kind == "petrol":
        for z in (-.55, -1.25, -1.95): box((5, .05, .07), (0, .81, z), DARK(), None, .01); [cyl(.026, .03, (-2.2 + i * .4, .78, z), BRASS(), None, (HALF, 0, 0), 6) for i in range(12)]
        for x, m in ((-.55, BRASS()), (-.75, STEEL()), (1.25, BRASS())): cyl(.055, 2.7, (x, .66, -1.45), m, None, n=20); [box((.17, .10, .05), (x, .72, z), DARK(), None, .01) for z in (-.8, -2.2)]
        disc(.20, .06, BRASS(), None, (1.02, .60, -.72)); disc(.17, .02, mat("vinyl", (.82, .76, .62), .5), None, (1.02, .56, -.72)); box((.014, .012, .14), (1.05, .545, -.67), DARK(), None, .003, (0, .6, 0))
    else:
        for x in (-1.5, 1.5): box((.06, .05, 2.7), (x, .81, -1.42), mat("paint", (.36, .45, .50), .5), None, .015)
        box((5, .05, .10), (0, .81, -2.3), mat("paint", (.36, .45, .50), .5), None, .015); tube([(1.3, .70, -2.8), (1.3, .70, -.5), (2.4, .70, -.5)], .045, STEEL())

def kitchen_light():
    """Light of the hook and of the last shot: identical so that the loop closes."""
    world((.10, .13, .14), .7, (.30, .30, .27))
    area((-2.3, -3.0, 2.7), (-.3, 0, .1), 175, (1, .88, .72), 1.2); area((2.6, -2.3, 1.7), (-.2, 0, .2), 75, (.55, .78, 1), 1.4)
    area((-.5, 1.2, 2.5), (-.4, 0, .2), 55, (1, .74, .45), .8); area((-.8, -.9, 2.8), (-.3, 1.5, .9), 60, (1, .84, .62), 1.2)
    area((-1.7, -3.7, -.5), (.2, 0, -1.1), 80, (1, .90, .78), 1.2)

def section_light(e=1., warm=(1, .86, .70), cool=(.50, .75, 1)):
    area((-2.4, -3.4, .1), (.1, 0, -1.0), 125 * e, warm, 1.3); area((2.7, -2.6, -.5), (.2, 0, -1.0), 75 * e, cool, 1.4)
    area((-1.6, -2.6, 2.6), (-.2, 0, .2), 110 * e, warm, 1.2); area((1.6, .5, -2.3), (.35, .1, -1.0), 22 * e, (1, .72, .42), .7); area((0, .9, 2.4), (-.2, 0, .2), 40 * e, (1, .72, .42), .8)


# --- shots ---------------------------------------------------------------------
def shot_hook(D, E):
    s, c = E["soon"], E["cuts"]; kitchen_light(); hob(); front(lambda t: 0.); burner(); grate(); L0, T0 = view0()
    amt = lambda t: (.94 - .20 * abs(math.sin(t * 8.5)) * smooth(0, .18, t) - .34 * smooth(s, c - .1, t)) * (1 - smooth(c, c + .20, t))
    p = lambda t: 1 - .50 * smooth(s - .1, c - .1, t) - .50 * smooth(c - .06, c + .10, t) + .035 * math.sin(t * 46) * smooth(0, .2, t) * (1 - smooth(c - .1, c, t))
    lift = lambda t: .30 * smooth(c + .04, c + .60, t) + .02 * math.sin((t - c) * 5) * smooth(c + .6, c + .9, t)
    flames(amt); probe(lambda t: .78 - .78 * smooth(c + .15, D - .1, t)); knob(p); hand(p, lift)
    plume((BX, 0, .26), .55, 1.0, 12, lambda t: .9 * smooth(c + .05, c + .3, t) * (1 - .5 * smooth(c + .5, D, t)), "steam", .8, 3)
    dust((-.2, -.5, .8), (.9, .5, .6), 18, col=(1, .85, .65), size=.004)
    camera(glide((0, L0), (1.5, (.02, -3.32, 1.42)), (D, (.25, -3.20, 1.35))), glide((0, T0), (1.5, (.03, -.05, .20)), (D, (.08, -.03, .34))), 45, 4, lambda t: (.08, -.18, .30), shake=.004, kick=lambda t: .012 * math.exp(-7 * (t - c)) if t >= c else 0)

def shot_flame(D, E):
    w, v = E["powers"], E["valve"]; world((.10, .09, .07), .7, (.26, .22, .16)); hob((.30, .47, .46), (.70, .59, .42)); cabinet("cream"); section_light(1.05)
    front(lambda t: .10 + 1.95 * smooth(-.12, .75, t))
    op = lambda t: .42 + .50 * smooth(v - .03, v + .14, t) + ring(t - v - .10, .10, 4, 5)
    cur = lambda t: .95 * smooth(v - .08, v + .1, t); machine(lambda t: 0., op, lambda t: .9, cur, lambda t: .95 + .05 * math.sin(t * 7), through=lambda t: .7 + .3 * smooth(v, v + .2, t), beads=False)
    way = [(PX, PY, PT)] + WIRE + [(KX, -.20, -1.85), (KX, -.20, -1.70)]
    u = lambda t: .22 * smooth(.25, .95, t) + .78 * smooth(.75, v, t)
    for i in range(9):                                                     # one comet of amber light, brightest in front
        o = ball(.062 * (1 - i * .085), way[0], GLOW(), n=14); o.visible_shadow = False
        bake(o, loc=lambda t, i=i: follow(way, u(t - i * .028)), scale=lambda t: (lambda k: (k, k, k))(max(.001, smooth(.12, .3, t) * (1 - smooth(v + .02, v + .2, t)) * (1 + .2 * math.sin(t * 30)))))
    h = ball(.13, way[0], own("comethalo", (1, .55, .14), .16, 1.6, .5), n=20); h.visible_shadow = False
    bake(h, loc=lambda t: follow(way, u(t)), scale=lambda t: (lambda k: (k, k, k))(max(.001, smooth(.12, .3, t) * (1 - smooth(v, v + .25, t)))))
    l = point((0, 0, 0), 0, (1, .55, .16), .06); bake(l, loc=lambda t: (lambda q: (q[0], q[1] - .28, q[2]))(follow(way, u(t)))); bake_energy(l, lambda t: 7 * smooth(.1, .3, t) * (1 - .6 * smooth(v, v + .3, t)) + 7 * math.exp(-((t - v) / .12) ** 2))
    camera(glide((0, (-.75, -4.7, .55)), (w, (-.35, -4.1, .05)), (v + .1, (.10, -3.45, -.55)), (D, (.28, -3.05, -.72))), glide((0, (-.12, 0, -.35)), (w, (.02, 0, -.85)), (v + .1, (.20, 0, -1.22)), (D, (.27, 0, -1.22))), 45, 4.5, lambda t: (.1, -.12, -.8), shake=.004)

def shot_push(D, E):
    a, b, g = E["press"], E["heats"], E["grip"]; world((.12, .08, .05), .7, (.30, .20, .12)); hob((.72, .52, .30), (.16, .29, .32)); cabinet("wood"); section_light(1.1, (1, .82, .60))
    off = g + .60                                                          # the hand lets go once the magnet holds
    p = lambda t: smooth(a - .10, a + .42, t) * (1 - smooth(off, off + .30, t)) + .012 * math.sin(t * 40) * smooth(a + .5, a + .8, t) * (1 - smooth(g, g + .2, t))
    op = lambda t: min(1., smooth(a - .10, a + .42, t))
    lift = lambda t: .10 * (1 - smooth(-.2, a + .02, t)) + .32 * smooth(off + .16, D - .08, t)
    heat = lambda t: smooth(b - .30, b + .80, t); cur = lambda t: smooth(b + .55, g - .1, t)
    machine(p, op, heat, cur, lambda t: 1.0 * smooth(a + .62, a + 1.0, t) + .15 * math.exp(-((t - a - 1.0) / .12) ** 2), through=lambda t: smooth(a + .15, a + .5, t))
    hand(p, lift)
    flash = lathe([(.25, -.012), (.275, 0), (.25, .012)], own("gripglow", (1, .58, .14), .6, 3.5, .5), None, (KX, 0, VZ - .87), n=44); flash.visible_shadow = False   # flash where iron grips iron
    bake(flash, scale=lambda t: (lambda k: (k, k, 1) if .001 < t - g + .06 < .75 else (.001, .001, .001))(.9 + .42 * smooth(g - .06, g + .65, t)))
    l = point((KX, -.42, VZ - .82), 0, (1, .60, .2), .06); bake_energy(l, lambda t: 12 * math.exp(-((t - g) / .16) ** 2) + 2.5 * smooth(g, g + .3, t))
    dust((.2, -.6, -.6), (1, .4, 1.2), 20, col=(1, .8, .5), size=.004)
    camera(glide((0, (1.35, -3.85, .35)), (1.05, (1.00, -3.72, .32)), (b + .25, (-.40, -3.02, .74)), (b + .65, (-.42, -2.94, .66)), (g - .15, (.04, -2.80, -1.02)), (g + .15, (.12, -2.82, -1.00)), (off + .05, (.85, -4.02, -.12)), (D, (1.02, -4.12, -.05))),
           glide((0, (.32, 0, -.30)), (1.05, (.29, 0, -.33)), (b + .25, (.06, 0, .08)), (b + .65, (.06, 0, .03)), (g - .15, (.32, 0, -1.43)), (g + .15, (.33, 0, -1.44)), (off + .05, (.29, 0, -1.10)), (D, (.28, 0, -1.08))),
           45, 4.5, lambda t: vlerp(vlerp((.38, -.15, -.2), (.05, -.15, .25), smooth(1.05, b + .25, t)), (.38, -.15, -1.4), smooth(b + .65, g - .15, t)), shake=.004, kick=lambda t: .010 * math.exp(-8 * (t - g)) if t >= g else 0)

def pot(spill, out):
    """Steel pot foaming over, in the stove's own units (burner below). The water stops running when the flame is out."""
    def make(par):
        r = empty((BX, 0, .475), par); S = mat("metal", (.62, .64, .65), .28); F = mat("vinyl", (.88, .88, .80), .6); W = own("water", (.42, .70, .95), .72, .25, .04)
        lathe([(.001, 0), (.43, 0), (.46, .03), (.46, .60), (.48, .615), (.475, .625), (.44, .62), (.43, .60), (.43, .05), (.001, .045)], S, r, n=60)
        for z in (.10, .52): lathe([(.458, z - .012), (.470, z), (.458, z + .012)], BRASS(), r, n=48)
        cyl(.425, .44, (0, 0, .28), mat("vinyl", (.70, .76, .74), .3), r, n=44)
        for sg in (-1, 1): tube([(sg * .45, -.10, .44), (sg * .60, -.10, .46), (sg * .60, .10, .46), (sg * .45, .10, .44)], .026, IRON(), r, 12)
        tube([(.10, .10, .45), (.30, .22, .78), (.42, .30, 1.02)], .024, mat("wood", (.42, .21, .08), .55), r, 12)
        rnd = random.Random(6)
        for i in range(54):                                                # foam heap swelling above the rim
            a, q = rnd.uniform(0, 6.28), .43 * math.sqrt(rnd.random()); z = .54 + .20 * (1 - (q / .45) ** 2); s0 = rnd.uniform(-.5, .35)
            o = ball(rnd.uniform(.055, .105), (q * math.cos(a), q * math.sin(a), z), F, r, n=20)
            bake(o, loc=lambda t, a=a, q=q, z=z, i=i, s0=s0: (q * math.cos(a) + .03 * wob(t, i, 3), q * math.sin(a), .50 + (z - .50) * smooth(s0, spill + s0 + .5, t) + .035 * wob(t, i + 70, 4)), scale=lambda t, i=i, s0=s0: (lambda k: (k, k, k * .85))(.45 + .60 * smooth(s0, spill + .3 + s0, t) + .15 * wob(t, i + 30, 5)))
        for i in range(26):                                                # foam sliding down the outside
            a, s0, v = -HALF + rnd.uniform(-1.9, 1.9), spill + rnd.uniform(-.15, 1.0), rnd.uniform(.45, .9)
            o = ball(rnd.uniform(.035, .065), (0, 0, 0), F, r, n=16); d = lambda t, s0=s0, v=v: max(0, t - s0) * v
            bake(o, loc=lambda t, a=a, d=d: (.475 * math.cos(a), .475 * math.sin(a), max(.02, .63 - d(t))), scale=lambda t, d=d: (lambda k: (k, k, k * 1.7))(max(.001, smooth(0, .06, d(t)) * (1 - smooth(.50, .66, d(t))))))
        for i in range(7):                                                 # water running onto the burner, long clear drops
            a = -HALF - 1.5 + i * .5; c, s = math.cos(a), math.sin(a)
            way = [(.47 * c, .47 * s, .63), (.49 * c, .49 * s, .30), (.47 * c, .47 * s, .0), (.41 * c, .41 * s, -.20), (.50 * c, .50 * s, -.44)]
            for j in range(8):
                o = ball(rnd.uniform(.014, .021), way[0], W, r, n=12); o.visible_shadow = False; ph = j / 8 + rnd.uniform(0, .08)
                def u(t, ph=ph): return (t * 1.7 + ph) % 1
                def scl(t, u=u, i=i):
                    on = smooth(spill + .04 * i, spill + .2 + .04 * i, t) * (1 - smooth(out - .05, out + .12, t)); e = max(.001, on * min(1, u(t) * 10, (1 - u(t)) * 10)); return (e, e, e * 3.4)
                bake(o, loc=lambda t, u=u, way=way: follow(way, u(t)), scale=scl)
        q = lathe([(.001, 0), (.98, 0), (1, .006), (.96, .014), (.001, .016)], W, r, (0, 0, -.462), n=44); bake(q, scale=lambda t: (lambda k: (k, .72 * k, 1))(.02 + .74 * smooth(spill + .25, out + .5, t)))
    return make

def shot_boil(D, E):
    s, o = E["spill"], E["out"]; world((.02, .06, .08), .8, (.06, .16, .21)); stage((.22, .115, .05), (.055, .17, .20), 3.); R = empty((.05, 0, .85)); R.scale = (.6, .6, .6)
    C, WD = CREAMY(), mat("wood", (.36, .18, .07), .5, scale=3)
    box((1.55, .86, .05), (-.05, .10, .825), mat("paint", (.20, .34, .36), .4), None, .012); box((1.50, .80, .78), (-.05, .10, .41), C, None, .02); box((1.1, .03, .46), (-.05, -.31, .34), mat("paint", (.06, .13, .15), .25), None, .03); cyl(.022, 1.2, (-.05, -.38, .66), BRASS(), None, (0, HALF, 0), 16)
    for x in (-.55, .45): cyl(.016, .1, (x, -.34, .66), STEEL(), None, (HALF, 0, 0), 12)
    fire = lambda t: .80 * (1 - .35 * smooth(s + .3, o, t) * abs(math.sin(t * 14))) * (1 - smooth(o - .10, o + .10, t))
    burner(R); grate(R); flames(fire, R, light=14); probe(lambda t: .85 - .5 * smooth(o + .1, D + .8, t), R, 2); knob(lambda t: 0., R); pot(s, o)(R)
    plume((BX, 0, 1.15), .7, 1.0, 12, lambda t: .75 - .50 * smooth(o, o + .6, t), "steam", .9, 2, R); plume((BX, -.25, .20), .9, .8, 10, lambda t: math.exp(-((t - o - .10) / .24) ** 2), "steam", 1.6, 8, R)
    wisps(o + .12, R)                                                      # unburnt gas curling up around the pot
    f = person((.56, 1.05, 0), yaw=math.pi - .55, **HERO); f.arms(lambda t: {"L": (-1.0 + .10 * math.sin(t * 3), .15), "R": (-1.15 + .18 * math.sin(t * 5), .10)}); bake(f.head, rot=lambda t: (.16 + .05 * math.sin(t * 2.4), 0, .10 * math.sin(t * 1.5))); f.blink([1.1, 2.6])
    box((1.9, .85, .06), (.75, 1.90, .62), WD, None, .015)                # table, lamp and supper
    for x in (-.10, 1.60):
        for y in (1.56, 2.24): lathe([(.03, 0), (.045, .1), (.035, .3), (.05, .59)], WD, None, (x, y, 0), n=16)
    lathe([(.05, 0), (.07, .01), (.075, .15), (.07, .155)], mat("vinyl", (.20, .42, .42), .35), None, (.30, 1.75, .65), n=24); lathe([(.05, 0), (.16, .03), (.18, .06), (.15, .05), (.001, .03)], C, None, (.72, 1.72, .65), n=32); box((.34, .24, .03), (1.10, 1.78, .67), mat("vinyl", (.62, .42, .14), .6), None, .008, (0, 0, .3))
    cyl(.008, 1.2, (.72, 1.95, 2.42), DARK(), None, n=8); lathe([(.05, .24), (.10, .20), (.27, .0), (.255, -.005), (.04, .19)], BRASS(), None, (.72, 1.95, 1.62), n=36); ball(.075, (.72, 1.95, 1.65), mat("emit", (1, .68, .32), emit=9), n=18); point((.72, 1.85, 1.52), 62, (1, .60, .26), .12)
    box((1.05, .03, 1.15), (-.62, 2.87, 1.72), mat("emit", (.05, .15, .28), emit=1.4), None, 0); ball(.10, (-.82, 2.84, 2.02), mat("emit", (.85, .90, 1), emit=2.2), scale=(1, .2, 1)) # window at night
    for x in (-1.16, -.62, -.08): box((.06, .07, 1.23), (x, 2.84, 1.72), C, None, .012)
    for z in (1.12, 1.72, 2.32): box((1.14, .07, .06), (-.62, 2.84, z), C, None, .012)
    for z in (1.42, 1.90):
        box((1.15, .26, .045), (1.05, 2.76, z), WD, None, .01)
        for i in range(5): lathe([(.05, 0), (.075, .02), (.075, .17), (.05, .20), (.055, .24)], mat("vinyl", [(.75, .62, .42), (.10, .32, .34), (.66, .44, .14)][(i + int(z * 2)) % 3], .4), None, (.62 + i * .21, 2.74, z + .022), n=20)
    for i in range(11): box((.42, .03, .40), (-2.1 + i * .44, 2.885, .62), mat("paint", (.10, .27, .29), .4), None, .01); box((.42, .03, .40), (-2.1 + i * .44, 2.885, .19), mat("paint", (.08, .23, .25), .4), None, .01)
    area((-2.2, -2.6, 2.7), (-.2, .1, 1.1), 125, (1, .84, .64), 1.1); area((2.5, -1.8, 2.1), (.1, .4, 1.0), 75, (.45, .72, 1), 1.4); area((-1.6, 1.6, 2.9), (-.2, 0, 1.2), 55, (.60, .80, 1), 1.); area((0, .8, 3.0), (0, 2.9, 1.3), 60, (.50, .75, 1), 1.6)
    camera(glide((0, (.95, -2.75, 2.05)), (o, (.62, -2.45, 1.86)), (D, (.30, -2.20, 1.72))), glide((0, (.08, .3, 1.02)), (o, (.0, .25, .98)), (D, (-.08, .25, 1.02))), 42, 4, lambda t: (-.15, .05, 1.15), shake=.005)

def shot_shut(D, E):
    c, r, s = E["cool"], E["release"], E["snap"]; world((.03, .07, .09), .7, (.09, .19, .23)); hob((.20, .38, .40), (.62, .52, .37)); cabinet("petrol"); section_light(1.25, (1, .84, .62))
    hit = s - .02; q = r + .12; cold = c + .46                             # cold: probe grey and beads stopped, still in frame; q: magnet lets go
    op = lambda t: max(0., 1 - .10 * smooth(q - .04, q + .10, t) - .30 * smooth(q + .1, hit - .12, t) + .012 * math.sin(t * 60) * smooth(q - .4, q, t) * (1 - smooth(q, q + .2, t)) - .60 * clamp((t - hit + .13) / .13) ** 2 + abs(ring(t - hit, .13, 3.5, 7)))
    heat = lambda t: .95 * (1 - smooth(c - .38, cold, t)); cur = lambda t: 1 - smooth(cold - .30, cold, t)
    machine(lambda t: 0., op, heat, cur, lambda t: 0., through=lambda t: 1 - .35 * smooth(q, hit - .1, t) - .65 * smooth(hit - .08, hit + .04, t))
    plume((BX, 0, .24), .5, .8, 9, lambda t: .5 * (1 - smooth(s, s + .5, t)), "steam", .7, 4)
    l = point((KX, -.45, VZ + .05), 0, (1, .80, .55), .08); bake_energy(l, lambda t: 2 + 9 * math.exp(-((t - hit) / .16) ** 2) + 2 * smooth(hit, D, t))
    dust((.4, -.6, -1.), (.6, .3, .8), 18, col=(.9, .85, .7), size=.004)
    camera(glide((0, (-.85, -2.15, .76)), (cold + .06, (-.58, -2.25, .56)), (q + .06, (.50, -2.50, -.98)), (s, (1.02, -2.08, -.66)), (D, (.55, -2.45, -.55))),
           glide((0, (-.03, 0, .02)), (cold + .06, (.02, 0, -.06)), (q + .06, (.36, 0, -1.42)), (s, (.38, 0, -1.10)), (D, (.34, 0, -1.08))),
           45, 4.5, lambda t: vlerp((-.05, -.12, .2), (.40, -.2, -1.1), smooth(cold, q, t)), shake=.004, kick=lambda t: .022 * math.exp(-8 * (t - hit)) if t >= hit else 0)

def old_cooker(cx):
    """Old-style enamel cooker; the top is cut open over one burner pipe. The place of a safety valve is empty."""
    C, G, x0 = mat("paint", (.74, .66, .50), .4), mat("paint", (.10, .27, .25), .4), -.57
    box((.86, .66, .56), (x0, 0, .35), C, None, .02)
    for sx in (-.36, .36):
        for y in (-.27, .27): lathe([(.022, 0), (.04, .04), (.03, .08)], IRON(), None, (x0 + sx, y, 0), n=14)
    for y in (-.32, .32): box((.86, .035, .18), (x0, y, .71), C, None, .01)
    for x in (-.985, -.155, -.60): box((.035, .62, .18), (x, 0, .71), C, None, .01)
    box((.37, .62, .025), (-.79, 0, .795), G, None, .008); box((.42, .10, .025), (cx, .27, .795), G, None, .008)
    for bx, y, q in ((-.79, .02, 1.), (cx, .25, .8)):
        lathe([(.06, 0), (.11, .01), (.11, .035), (.08, .05), (.001, .055)], IRON(), None, (bx, y, .805), n=28).scale = (q, q, q); lathe([(.03, .05), (.04, .055), (.03, .065)], BRASS(), None, (bx, y, .805), n=16)
    for a in range(4): q = a * HALF + .78; box((.12, .016, .02), (-.79 + .11 * math.cos(q), .02 + .11 * math.sin(q), .865), IRON(), None, .005, (0, 0, q))
    box((.60, .02, .34), (x0, -.335, .33), G, None, .02); cyl(.012, .5, (x0, -.38, .47), BRASS(), None, (0, HALF, 0), 12)
    for x in (-.86, -.66, -.48, -.28): cyl(.032, .04, (x, -.355, .70), BRASS(), None, (HALF, 0, 0), 18); box((.010, .02, .05), (x, -.38, .70), IRON(), None, .003)
    box((.86, .03, .34), (x0, .335, .97), C, None, .02); box((.86, .12, .025), (x0, .29, 1.14), C, None, .008)
    P = empty((cx, -.04, .745), None, (-HALF, 0, 0)); P.scale = (.1, .1, .1); T = TEAL()   # section, ten times enlarged inside: axis along the cooker's depth
    for z0, z1 in ((-2.9, -1.0), (1.0, 2.9)): cutaway([(.50, z0), (.50, z1)], BRASS(), P, wall=.09, open_=172)
    cutaway([(.52, -1.10), (1.0, -.92), (1.0, .92), (.52, 1.10)], T, P, wall=.10, open_=172)
    for z in (-1.32, 1.32, -2.5, 2.5): cutaway([(.68, z - .14), (.68, z + .14)], STEEL(), P, wall=.19, open_=168)
    for z in (-.86, .86): cutaway([(1.10, z - .07), (1.10, z + .07)], BRASS(), P, wall=.11, open_=176); [cyl(.075, .10, (sg * 1.22, .05, z), STEEL(), P, (HALF, 0, 0), 6) for sg in (-1, 1)]
    for sg in (-1, 1): box((.10, .5, 5.4), (sg * 1.72, .8, 0), mat("paint", (.30, .25, .17), .5), P, .02); [cyl(.09, .06, (sg * 1.72, .52, -2.2 + 1.1 * j), BRASS(), P, (HALF, 0, 0), 6) for j in range(5)]
    L = mat("emit", (.72, .90, 1), emit=2.8); e = empty((0, -.25, 0), P)                 # faint outline of what is not there
    tube([(-.74, 0, -.42), (.74, 0, -.42), (.74, 0, -.16), (-.74, 0, -.16), (-.74, 0, -.42)], .022, L, e, 8)
    tube([(-.30 if i % 2 else .30, 0, -.12 + i * .11) for i in range(9)], .020, L, e, 8)
    for sg in (-1, 1): tube([(sg * .50, 0, .82), (sg * .20, 0, .82)], .020, L, e, 8)
    bake(e, scale=lambda t: (lambda k: (k, 1, k))(1 + .05 * math.sin(t * 5)))
    flow([(0, -.02, -2.9), (0, -.02, 2.9)], lambda t: .9, GAS(), 18, .45, .13, .12, 5, P)

def shot_story(D, E):
    m, p, hz = E["missing"], E["person"], E["haze"]; cx = -.375; world((.10, .20, .28), .8, (.34, .44, .52)); old_cooker(cx)
    OUT, IN, TRIM, WD = mat("paint", (.07, .21, .27), .5), mat("paint", (.72, .52, .30), .6), mat("paint", (.80, .74, .60), .5), mat("wood", (.36, .18, .07), .5, scale=3)
    box((40, .1, 22), (0, 12, 4), mat("emit", (.30, .44, .56), emit=1.), None, 0); box((40, .1, 3.2), (0, 11.8, .9), mat("emit", (.80, .56, .38), emit=.9), None, 0); box((26, 22, .2), (0, 1, -.22), mat("concrete", (.10, .20, .17), .9, scale=2), None, 0)
    box((2.9, 2.1, .12), (0, 0, -.06), mat("concrete", (.40, .40, .38), .8), None, .02)
    for i in range(7):
        for j in range(5): box((.375, .375, .02), (-1.14 + i * .38, -.78 + j * .38, .0), mat("paint", (.70, .60, .43) if (i + j) % 2 else (.10, .25, .27), .4), None, .004)
    box((2.7, .1, 2.0), (0, .96, 1.0), IN, None, 0); box((2.86, 2.06, .10), (0, 0, 2.03), TRIM, None, .02)
    for sg in (-1, 1):
        box((.06, 2.0, 2.0), (sg * 1.33, 0, 1.0), IN, None, 0); box((.06, 2.0, 2.0), (sg * 1.395, 0, 1.0), OUT, None, 0); box((.14, .05, 2.0), (sg * 1.365, -1.02, 1.0), TRIM, None, .01)
        box((2.10, 2.35, .09), (sg * .80, 0, 2.66), mat("paint", (.05, .13, .16), .5), None, .015, (0, sg * .6435, 0))
        for j in range(5): box((.02, 2.37, .02), (sg * (1.55 - j * .33), 0, 2.16 + j * .2475), OUT, None, .004)
    prism([(-1.42, 2.08), (1.42, 2.08), (0, 3.14)], 1.9, OUT, bevel=0)
    for j in range(5): w = 1.25 - j * .24; box((2 * w, .02, .02), (0, -.965, 2.20 + j * .18), TRIM, None, .004)
    disc(.22, .05, TRIM, None, (0, -.98, 2.46)); disc(.17, .03, mat("emit", (.28, .42, .52), emit=.8), None, (0, -1.01, 2.46)); box((.36, .03, .025), (0, -1.03, 2.46), TRIM, None, .004); box((.025, .03, .36), (0, -1.03, 2.46), TRIM, None, .004); box((.28, .30, .85), (.80, .3, 2.98), mat("concrete", (.42, .34, .26), .9), None, .02)
    box((.62, .02, .62), (.25, .90, 1.28), mat("emit", (.42, .58, .70), emit=1.2), None, 0)    # window, shelf, cupboard
    for x in (-.08, .25, .58): box((.035, .05, .69), (x, .88, 1.28), TRIM, None, .006)
    for z in (.95, 1.28, 1.61): box((.70, .05, .035), (.25, .88, z), TRIM, None, .006)
    box((.86, .18, .03), (-.62, .82, 1.42), WD, None, .006); [lathe([(.03, 0), (.045, .01), (.045, .10), (.03, .13)], mat("vinyl", [(.12, .34, .36), (.78, .68, .48), (.60, .40, .12)][i % 3], .4), None, (-.95 + i * .13, .81, 1.435), n=16) for i in range(6)]
    box((.44, .40, .72), (1.05, .68, .36), WD, None, .012); box((.48, .44, .035), (1.05, .68, .74), TRIM, None, .008); lathe([(.06, 0), (.09, .02), (.08, .12), (.03, .16), (.001, .17)], mat("paint", (.12, .32, .34), .35), None, (1.03, .62, .757), n=22)
    for x in (.98, 1.12): ball(.014, (x, .47, .45), BRASS(), n=10)
    f = person((.38, .02, 0), (.20, .36, .33), hair=(.74, .73, .69), pants=(.16, .14, .12), shirt=(.80, .74, .62), yaw=-.42)
    f.arms(lambda t: {"L": (-.75 - .10 * math.sin(t * 1.3), .30), "R": (-.30 + .05 * math.sin(t * 1.7), .15)}); f.blink([p + .7, 3.6, 5.0]); f.brow(lambda t: (.004, .06)); bake(f.head, rot=lambda t: (.05 + .03 * math.sin(t * 1.4), 0, -.22 + .26 * smooth(2.7, 3.7, t))); bake(f.body, scale=lambda t: (1, 1, 1 + .008 * math.sin(t * 2.4)))
    cyl(.006, .30, (.62, -.10, 1.84), DARK(), None, n=8); lathe([(.03, .12), (.13, .0), (.12, -.005), (.02, .10)], BRASS(), None, (.62, -.10, 1.60), n=28); ball(.04, (.62, -.10, 1.62), mat("emit", (1, .68, .32), emit=8), n=14); point((.55, -.30, 1.52), 17, (1, .62, .28), .12); point((-.75, -.35, 1.70), 11, (1, .66, .34), .12)
    rnd = random.Random(4)                                                 # pale haze collecting under the ceiling
    for i in range(18):
        q = (rnd.uniform(-1.05, 1.05), rnd.uniform(-.65, .6), rnd.uniform(1.64, 1.86)); s0 = rnd.uniform(-.5, .4); o = ball(1, q, puff_mat((.74, .84, .86), .9, .30, i), n=18); o.visible_shadow = False
        bake(o, loc=lambda t, q=q, i=i: (q[0] + .16 * wob(t, i, .5), q[1], q[2] + .02 * wob(t, i + 40, .6)), scale=lambda t, s0=s0, i=i: (lambda k: (.52 * k, .40 * k, .15 * k))(max(.001, .25 * smooth(2.4, 3.6, t + s0) + .85 * smooth(hz - .8, D + .1, t + s0))))
    for i, x in enumerate((-.79, cx)): flow([(x, .05 + .2 * i, .88), (x + .05, .02, 1.25), (x - .05, -.05, 1.74)], lambda t: .75 * smooth(2.2, 3.4, t), GAS(), 9, .22, .026, .03, i)
    for i in range(16): x = -3.0 + i * .4; box((.09, .03, .42), (x, -1.75, .08), TRIM, None, .012) if abs(x) > 1.1 else None
    for x, y, h in ((-2.3, 1.8, 2.5), (2.35, 1.4, 2.1), (-3.4, 4.5, 3.2), (3.3, 4.8, 2.9)): cyl(.08, .7, (x, y, .2), WD, None, n=12); [lathe([(.62 - j * .15, 0), (.60 - j * .15, .05), (.02, .95)], mat("vinyl", (.07, .24, .22), .7), None, (x, y, .4 + j * h * .22), n=20) for j in range(3)]
    for i in range(9): ball(rnd.uniform(.14, .24), ((-1) ** i * rnd.uniform(1.6, 2.1), rnd.uniform(-1.2, .6), .02), mat("vinyl", (.10, .29, .23), .8), n=16)
    area((-4, -6, 4.5), (0, 0, 1.4), 420, (.62, .80, 1), 2.6); area((2.2, -4.2, 1.7), (0, 0, 1.0), 95, (1, .82, .60), 1.4); area((cx - .35, -.45, 1.55), (cx, 0, .74), 7, (1, .90, .76), .3); area((cx + .40, .10, 1.45), (cx, 0, .74), 3, (.60, .82, 1), .3)
    k = lambda t: smooth(1.12, 2.85, t); z = lambda t: smooth(2.7, D + .2, t); n = lambda t: smooth(-.3, 1.5, t)
    camera(lambda t: vlerp(vlerp((cx - .05, -.24, 1.50), (cx + .03, -.17, 1.38), n(t)), vlerp((-.55, -6.7, 1.95), (.25, -4.55, 1.42), z(t)), k(t)), lambda t: vlerp((cx, -.055, .75), vlerp((0, 0, 1.30), (-.05, 0, 1.0), z(t)), k(t)), 45, 5.6, lambda t: vlerp((cx, -.05, .78), (.1, -.1, 1.0), k(t)), shake=.0022)

def shot_coroner(D, E):
    d, s = E["died"], E["sensor"]; world((.10, .14, .17), .65, (.22, .28, .32)); hob((.36, .45, .50), (.17, .25, .29)); cabinet("grey")
    area((-2.6, -3.3, .5), (0, 0, -.7), 120, (1, .90, .78), 1.2); area((2.6, -2.8, .2), (.2, 0, -.9), 62, (.55, .74, 1), 1.5); area((-1.2, -2.4, 2.5), (-.3, 0, .2), 75, (.82, .90, 1), 1.2); area((1.5, .5, -2.3), (.35, .1, -1.0), 20, (1, .76, .48), .7)
    op = lambda t: 1 - smooth(s + .15, s + .85, t); fire = lambda t: .95 * (1 - .35 * smooth(d, d + .4, t)) * (1 - smooth(d + .45, d + .80, t))
    machine(lambda t: 0., op, lambda t: .95 * (1 - smooth(d + .65, s + .25, t)), lambda t: 1 - smooth(d + .95, s + .15, t), fire)
    plume((BX, 0, .26), .5, .9, 9, lambda t: .6 * smooth(d + .6, d + .85, t) * (1 - smooth(s, s + .9, t)), "steam", .7, 6)
    l = point((KX - .1, -.55, VZ - .05), 0, (1, .84, .64), .10); bake_energy(l, lambda t: 1.5 + 5 * smooth(s - .3, s + .7, t))
    camera(glide((0, (-1.75, -2.85, .85)), (s, (-1.35, -3.05, .28)), (D, (-.80, -2.60, -.30))), glide((0, (-.20, 0, -.12)), (s, (.02, 0, -.55)), (D, (.24, 0, -.98))), 45, 4.5, lambda t: vlerp((-.2, -.15, .2), (.35, -.2, -.85), smooth(d + .5, s + .3, t)), shake=.003)

def shot_close(D, E):
    w, c = E["wait"], E["check"]; kitchen_light(); hob(); cabinet("cream"); end = D - .42; L0, T0 = view0()
    front(lambda t: 1.95 * (1 - smooth(end - .85, end, t)))
    still = lambda t: 1 + .008 * math.sin(t * 9)
    heat = lambda t: .06 + .72 * smooth(c - .35, c + 1.0, t)
    machine(still, lambda t: 1., heat, lambda t: smooth(c + .1, c + .8, t), lambda t: .94 - .05 * abs(math.sin(t * 6)))
    hand(still, lambda t: 0.)
    dust((-.2, -.5, .8), (.9, .5, .6), 18, col=(1, .85, .65), size=.004)
    camera(glide((0, (1.15, -2.60, 1.42)), (w + .45, (.74, -2.98, 1.15)), (c + .55, (-.10, -3.85, .72)), (c + 1.05, (-.13, -3.78, .92)), (D, L0)),
           glide((0, (.50, 0, .50)), (w + .45, (.34, 0, .26)), (c + .55, (.04, 0, -.30)), (c + 1.05, (.01, -.02, -.20)), (D, T0)),
           45, 4, lambda t: vlerp((.42, -.15, .5), (.08, -.18, .30), smooth(w, c + .3, t)), shake=.004)

def view0():
    """Camera place and target of the very first frame; the last shot ends on the same pair so that the film loops."""
    return (-.12, -3.50, 1.55), (-.02, -.05, .12)

def hand(press, lift, par=None):
    """The hero's toy hand: short flat thumb with a clear nail on the knob, four curled fingers, cream cuff and mustard sleeve. lift(t) raises it clear."""
    S, DK, N = mat("vinyl", (.72, .37, .23), .5), mat("vinyl", (.50, .20, .12), .55), mat("vinyl", (.98, .84, .74), .25)
    H = empty((KX, 0, 1), par)
    bake(H, loc=lambda t: (KX + .12 * lift(t), 0, .443 - TR * press(t) + lift(t)), rot=lambda t: (0, .30 * lift(t), 0))
    # thumb: one single mesh, wide and flat, broadening towards the hand
    T = empty((0, 0, 0), H, (-.22, .10, 0))
    tip = [(max(.001, .19 * math.sin(HALF * i / 12) ** .8), .14 * (1 - math.cos(HALF * i / 12))) for i in range(13)]
    lathe(tip + [(.195, .22), (.20, .32), (.21, .44), (.225, .56), (.19, .68), (.08, .74)], S, T, scale=(1, .68, 1), n=48)
    prism(rrect(.275, .29, .115), .05, DK, T, (0, -.104, .192), (.09, 0, 0), .012)
    prism(rrect(.23, .25, .10), .05, N, T, (0, -.118, .190), (.09, 0, 0), .012)
    # fist: palm behind, four curled fingers stacked in front
    F = empty((.03, .10, .76), H, (0, -.5, 0))
    ball(1, (0, .07, 0), S, F, (.235, .20, .33), n=36)
    for j, (r, h) in enumerate(((.088, .26), (.090, .29), (.086, .28), (.078, .24))):
        z = -.21 + .14 * j
        capsule(r, r, h, (-.15 + h, -.14, z), S, F, (0, HALF, 0), 24)
        capsule(r, r, .24, (-.15, -.14, z), S, F, (0, HALF, -1.907), 24)
    # wrist, shirt cuff, sleeve
    lathe([(.12, 0), (.165, .10), (.16, .32)], S, F, (0, .05, 0), (0, HALF, 0), n=32)
    lathe([(.15, .235), (.205, .24), (.215, .26), (.215, .325), (.205, .345), (.15, .35)], mat("vinyl", HERO["shirt"], .5), F, (0, .05, 0), (0, HALF, 0), n=36)
    lathe([(.18, .32), (.235, .325), (.25, .345), (.25, .40), (.24, .42), (.265, .62), (.31, 1.45), (.2, 1.47)], mat("vinyl", HERO["coat"], .5), F, (0, .05, 0), (0, HALF, 0), n=36)
    ball(.028, (.375, -.20, 0), BRASS(), F, (1, .5, 1), n=16)
    return H

def wisps(t0, par=None):
    """Unburnt gas: soft pale-blue see-through wisps that leave the burner ports from t0 on and curl up around the pot."""
    rnd = random.Random(12); ms = [puff_mat((.46, .74, 1), 1.1, .55, 60 + i) for i in range(4)]
    for j in range(7):
        a0 = -HALF - 1.55 + j * .50; tw = rnd.choice([-1, 1]) * rnd.uniform(.30, .65); sp = rnd.uniform(.44, .56); sh = rnd.random()
        for i in range(8):
            o = ball(1, (BX, 0, .2), ms[(i + j) % 4], par, n=18); o.visible_shadow = False
            def u(t, i=i, sp=sp, sh=sh): return (t * sp + i / 8 + sh) % 1
            def loc(t, u=u, a0=a0, tw=tw, j=j):
                v = u(t); a = a0 + tw * v + .20 * math.sin(v * 7 + j); r = .38 + .24 * smooth(0, .22, v) - .14 * smooth(.65, 1, v)
                return (BX + r * math.cos(a), r * math.sin(a), .20 + 1.60 * v)
            def rot(t, u=u, j=j): return (0, .55 * math.cos(u(t) * 7 + j), 0)
            def scl(t, u=u):
                v = u(t); front = (t - t0) * .95; e = max(.001, min(1, v * 9, (1 - v) * 4) * smooth(0, .12, front - v))
                return (e * (.055 + .085 * v), e * (.055 + .085 * v), e * (.16 + .10 * v))
            bake(o, loc=loc, rot=rot, scale=scl)
