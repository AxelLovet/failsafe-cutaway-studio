"""Scenes of gas-pump-nozzle-shutoff, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - gas pump nozzle shut-off. The nozzle is drawn once, in section, in its own XZ plane ("nozzle local")
# and reused in every shot. No lettering anywhere: the town sign and the idea tag carry pictograms only.
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
CAR = (.20, .47, .56)
TILT = -math.radians(10)
C10, S10 = math.cos(TILT), math.sin(TILT)
HALF = math.pi / 2

# outlines of the nozzle, counter-clockwise seen from the camera
OUT = [(-.62, -.24), (-.5, -.42), (-.02, -.46), (.0, -.70), (.62, -.70), (.68, -.44), (1.12, -.42), (1.3, -.02), (1.52, .02), (1.52, .60), (1.4, .66),
       (1.03, .66), (1.02, 1.02), (.54, 1.04), (.46, 1.08), (-.26, 1.08), (-.5, .99), (-.52, .66), (-.62, .5)]
UP = [(-.6, .17), (-.4, .16), (-.24, .06), (-.14, .06), (.1, .17), (.5, .17), (.5, .62), (-.45, .62), (-.6, .5)]
LOW = [(-.6, -.32), (-.45, -.42), (1.12, -.42), (1.3, -.02), (1.5, .02), (1.5, .17), (1.0, .17), (1.0, -.17), (.1, -.17), (-.14, -.06), (-.24, -.06), (-.4, -.16), (-.6, -.17)]
UR = [(1.0, .47), (1.5, .47), (1.5, .58), (1.4, .62), (1.0, .62)]
FL1 = [(-.6, -.17), (-.4, -.16), (-.24, -.06), (-.14, -.06), (.1, -.17), (1.0, -.17), (1.0, .17), (.1, .17), (-.14, .06), (-.24, .06), (-.4, .16), (-.6, .17)]
FL2 = [(.5, .17), (1.5, .17), (1.5, .47), (1.0, .47), (1.0, .62), (.5, .62)]
LATCH = [(-.24, -.03), (-.07, -.07), (0, -.12), (.02, -.33), (.30, -.33), (.31, -.235), (.27, -.25), (.13, -.25), (.13, 0), (.07, .08), (-.07, .08), (-.24, .04)]

# --- materials -------------------------------------------------------------
def FUEL(): return own("fuel", (1, .50, .04), .50, .30, .08)
def SKIN(): return own("fuelskin", (1, .74, .22), .72, .55, .08)
def FBEAD(): return own("fuelbead", (1, .80, .30), 1, 1.1, .3)
def AIRB(): return own("airbead", (.80, .93, 1), 1, 1.5, .3)
def WATER(): return own("waterbody", (.30, .62, .85), .55, .2, .05)
def CAST(): return mat("paint", (.035, .24, .26), .4)
def COVER(): return mat("paint", (.045, .32, .34), .35)
def SPOUT(): return mat("metal", (.62, .65, .68), .25)
def RUBBER(): return mat("vinyl", (.018, .018, .022), .45)
def CREAMP(): return mat("paint", (.78, .68, .50), .45)
def CARP(): return mat("paint", CAR, .3)

# --- small helpers -----------------------------------------------------------
def nw(x, z, y=0.):
    """Nozzle local point to world, when the spout hangs vertically with its tip at the origin."""
    return (1.0525 + x * C10 + z * S10, y, 2.1047 - x * S10 + z * C10)

def eye(x, z, d, dx=0., dz=0.):
    p = nw(x, z)
    return (p[0] + dx, -d, p[2] + dz)

def keyed(*ks):
    def f(t):
        if t <= ks[0][0]: return ks[0][1]
        for (a, p), (b, q) in zip(ks, ks[1:]):
            if t <= b: return vlerp(p, q, smooth(a, b, t))
        return ks[-1][1]
    return f

def cam(ls, ts, lens=45, f=5., focus=None, shake=.004, seed=1, kick=None, drift=(.07, 0, .04)):
    L, T = keyed(*ls), keyed(*ts)
    camera(lambda t: tuple(a + b * math.sin(.8 * t) for a, b in zip(L(t), drift)), T, lens, f, focus, shake=shake, seed=seed, kick=kick)

def fillet(pts, r=.08, n=4):
    out = [pts[0]]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        la, lb = math.dist(a, p), math.dist(b, p)
        u, v = vlerp(p, a, min(r, la * .49) / la), vlerp(p, b, min(r, lb * .49) / lb)
        for i in range(n + 1):
            k = i / n
            out.append(vlerp(vlerp(u, p, k), vlerp(p, v, k), k))
    return out + [pts[-1]]

def sp(o=0., L=1.5):
    """Centre line of the spout, shifted outwards by o."""
    p = [(-.6, o)] + [(-.65 + (.5 + o) * math.cos(math.radians(90 + 8 * i)), -.5 + (.5 + o) * math.sin(math.radians(90 + 8 * i))) for i in range(11)]
    return p + [(p[-1][0] - .1736 * L, p[-1][1] - .9848 * L)]

def p3(path, y): return [(x, y, z) for x, z in path]

def halfpipe(path, r, m, wall=.03, par=None, y=0., rim=None, n=20):
    """Round pipe along an XZ path, sliced open towards the camera."""
    last = len(path) - 2
    for i, (a, b) in enumerate(zip(path, path[1:])):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz)
        if L < 1e-4: continue
        e0, e1 = (0 if i == 0 else r * .09), (0 if i == last else r * .09)
        cutaway([(r, -e0), (r, L + e1)], m, par, (a[0], y, a[1]), (0, math.atan2(dx, dz), 0), wall=wall, open_=180, n=n, rim=rim)

def bolts(pts, y, r, par=None, m=None):
    for x, z in pts: cyl(r, r * 1.3, (x, y, z), m or BRASS(), par, (HALF, 0, 0), 6)

def track(path, slow=None):
    cum = [0.]
    for a, b in zip(path, path[1:]): cum.append(cum[-1] + math.dist(a, b) * (slow(vlerp(a, b, .5)) if slow else 1.))
    def at(u):
        s = u * cum[-1]
        for i in range(len(path) - 1):
            if s <= cum[i + 1]: return vlerp(path[i], path[i + 1], (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i]))
        return path[-1]
    return at

def dens(path, step=.06):
    out = []
    for a, b in zip(path, path[1:]):
        if math.dist(a, b) > 1e-4: out += line(a, b, step)[:-1]
    return out + [tuple(path[-1])]

def beads(path, phase, m, n=24, size=.03, spread=0., par=None, amount=None, gate=None, slow=None, seed=0):
    """Beads along a path. phase(t) = distance travelled, gate(t, u) -> visible, slow(p) = time weight (small = fast)."""
    rnd, at = random.Random(seed), track(path, slow)
    for i in range(n):
        j = tuple(clamp(rnd.gauss(0, spread), -1.7 * spread, 1.7 * spread) for q in range(3))
        k = rnd.uniform(.8, 1.2)
        o = ball(size * k, path[0], m, par, n=10); o.visible_shadow = False
        def u(t, i=i): return (phase(t) + i / n) % 1
        def loc(t, u=u, j=j):
            p = at(u(t)); g = slow(p) if slow else 1.
            return tuple(a + b * g for a, b in zip(p, j))
        def scl(t, u=u):
            w = u(t); e = min(1, w * 14, (1 - w) * 14) * (clamp(amount(t)) if amount else 1.)
            if gate and not gate(t, w): e = 0.
            g = slow(at(w)) if slow else 1.
            return (e * lerp(2.3, 1, g), e, e * lerp(.75, 1, g))
        bake(o, loc=loc, scale=scl)

def circle(r, y=0., n=28): return [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
def hoop(r, z=0., n=28): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)]

def ping(par, loc, r0, r1, t0, m, dur=.6):
    """Thin ring that opens around a detail to point at it."""
    o = tube(circle(1.), .035, m, par, 8); o.location = loc; o.visible_shadow = False
    def s(t):
        k = (t - t0) / dur
        if k <= 0 or k >= 1: return (0, 0, 0)
        r = lerp(r0, r1, k ** .6)
        return (r, r * (1 - k), r)
    bake(o, scale=s)

# --- the nozzle ----------------------------------------------------------------
def red_path():
    return sp(.06, 1.28)[::-1] + fillet([(-.6, .06), (-.5, .12), (-.42, .26), (-.42, .90), (-.24, .90)], .07)[1:]

def air_path():
    a = [(-1.50, -.30, -1.0), (-1.60, -.28, -1.45), (-1.52, -.32, -1.70), (-1.378, -.26, -1.752), (-1.37, -.09, -1.66)]
    b = p3(sp(.06, 1.2)[::-1], -.09) + p3([(-.5, .12), (-.42, .26), (-.42, .36), (-.19, .36), (-.19, .08)], -.09)
    return dens(a + b + [(-.26, .02, 0), (-.6, .04, 0)], .07)

def gap(p):
    """Width of the fuel channel, 1 = wide, .3 = throat."""
    x = p[0]
    if x <= -.4 or x >= .1: return 1.
    if x < -.24: return lerp(1, .3, (x + .4) / .16)
    return .3 if x < -.14 else lerp(.3, 1, (x + .14) / .24)

def mount(parent=None): return empty((1.0525, 0, 2.1047), parent, (0, TILT, 0))

def tip_ferrule(par):
    e = empty((-1.402, 0, -1.890), par, (0, math.radians(10), 0))
    lathe([(.165, 0), (.205, 0), (.218, .03), (.218, .26), (.205, .29), (.165, .29)], SPOUT(), e, n=48)
    lathe([(.219, .235), (.226, .245), (.219, .255)], BRASS(), e, n=48)
    lathe([(.045, 0), (.082, 0), (.088, .02), (.076, .036), (.05, .036)], SAFE(), e, (0, -.212, .14), (HALF, 0, 0), n=32)
    cyl(.047, .02, (0, -.241, .14), mat("vinyl", (.004, .004, .005), .6), e, (HALF, 0, 0), 28)
    return e

def covers(par, t0=None, body=True, step=.07):
    """Closed outer skin. With t0 it is wiped away from that moment on."""
    m, L = COVER(), []
    if body:
        L.append((prism(OUT, .68, m, par, (0, .07, 0), bevel=.03), 0))
        L.append((prism([(-.34, .30), (.36, .30), (.36, .44), (-.34, .44)], .03, CREAMP(), par, (0, -.28, 0)), 0))
        for x, z in ((-.5, -.3), (-.5, .42), (.98, -.32), (1.42, .5), (1.42, .12), (.06, -.6), (.56, -.6)): L.append((cyl(.035, .04, (x, -.28, z), BRASS(), par, (HALF, 0, 0), 12), 0))
        for i in range(4): L.append((box((.03, .03, .30), (.62 + i * .09, -.28, -.16), CAST(), par, .01), 0))
    P = p3(sp(), 0); a, b = P[-2], P[-1]
    S = [P[0:5], P[4:9], P[8:12]] + [[vlerp(a, b, i * .27), vlerp(a, b, (i + 1) * .27)] for i in range(3)]
    for i, q in enumerate(S): L.append((tube(q, .224, SPOUT(), par, 28), i + 1))
    if t0 is not None:
        for o, i in L: show_from(o, 0, t0 + i * step)

def nozzle(par, inner=True, shut=None, drop=None, bow=None, free=None, hose=True):
    """shut 0..1 closes the main valve, drop 0..1 lowers the lever, bow 0..1 lifts the disc, free 0..1 swings the latch."""
    drop = drop or shut
    tip_ferrule(par)
    lathe([(.20, -.10), (.27, -.08), (.27, .05), (.21, .07)], BRASS(), par, (-.66, .0, 0), (0, HALF, 0), n=8) if not inner else cutaway([(.27, -.10), (.27, .05)], BRASS(), par, (-.64, 0, 0), (0, HALF, 0), wall=.06, open_=180, n=24)
    tube(p3(fillet([(-.15, -.40), (-.15, -1.05), (0, -1.2), (1.6, -1.2), (1.85, -1.0), (1.85, -.25), (1.5, .06)], .14), .14), .045, DARK(), par, 12)
    LV = empty((1.62, .06, -.78), par)
    prism([(-1.2, -.05), (-.5, -.07), (-.15, -.03), (.16, -.13), (.22, -.07), (-.1, .05), (-.6, .05), (-1.2, .05)], .16, STEEL(), LV)
    box((.62, .20, .05), (-.42, 0, -.075), RUBBER(), LV, .02)
    cyl(.05, .34, (-1.14, -.06, 0), BRASS(), LV, (HALF, 0, 0), 20); cyl(.045, .24, (0, 0, 0), BRASS(), LV, (HALF, 0, 0), 20)
    tube([(1.72, .06, -1.18), (1.64, .06, -1.04), (1.62, .06, -.86)], .028, BRASS(), par, 10)
    if drop: bake(LV, rot=lambda t: (0, -.22 * drop(t), 0))
    cyl(.23, .16, (1.59, .13, .32), STEEL(), par, (0, HALF, 0), 32); cyl(.25, .09, (1.70, .13, .32), BRASS(), par, (0, HALF, 0), 6)
    if hose:
        tube([(1.72, .13, .32), (2.2, .13, .33), (2.8, .2, .1), (3.2, .3, -.8), (3.4, .4, -2.4)], .165, RUBBER(), par, 20)
        for i in range(3): cyl(.185, .03, (1.80 + i * .07, .13, .322), DARK(), par, (0, HALF, 0), 24)
    if not inner: return {}
    # housing in section
    prism(OUT, .06, mat("paint", (.60, .53, .40), .5), par, (0, .36, 0))
    for poly in (UP, LOW, UR): prism(poly, .34, CAST(), par, (0, .16, 0), bevel=.012)
    V1 = [(-.4, .16), (-.24, .06), (-.14, .06), (.1, .17), (.1, .235), (-.4, .235)]
    prism(V1, .36, BRASS(), par, (0, .15, 0), bevel=.008); prism([(x, -z) for x, z in V1[::-1]], .36, BRASS(), par, (0, .15, 0), bevel=.008)
    bolts([(-.52, .42), (.40, .50), (-.50, -.31), (.56, -.33), (1.06, -.33), (1.42, .545), (1.40, .09), (.40, .27), (-.1, -.33)], -.02, .032, par)
    f1 = prism(FL1, .22, FUEL(), par, (0, .19, 0), bevel=0); prism(FL2, .22, FUEL(), par, (0, .19, 0), bevel=0)
    # spout, fuel column and the vermilion sensing tube
    halfpipe(sp(0, 1.25), .20, SPOUT(), .035, par, 0, BRASS(), 28)
    col = tube(p3(sp(0, 1.45), .06), .125, FUEL(), par, 16)
    halfpipe(red_path(), .052, SAFE(), .014, par, -.08, SAFE(), 14)
    halfpipe(fillet([(-.42, .36), (-.19, .36), (-.19, .05)], .06), .040, BRASS(), .012, par, -.08, BRASS(), 12)
    cutaway([(.075, -.04), (.075, .04)], BRASS(), par, (-.27, -.05, .90), (0, HALF, 0), wall=.022, open_=180, n=16)
    # main valve: seat, disc, stem, fat spring, bonnet
    cutaway([(.26, .08), (.26, .18)], STEEL(), par, (.75, 0, 0), wall=.07, open_=180, n=30)
    V = empty((.75, -.03, .38), par)
    lathe([(.001, 0), (.21, 0), (.222, .015), (.222, .06), (.09, .075), (.07, .13), (.001, .13)], BRASS(), V, n=44); cyl(.205, .022, (0, 0, -.010), RUBBER(), V)
    cyl(.028, 1.11, (0, 0, -.555), SPOUT(), V, n=16)
    Q = spring(.145, .71, 6, mat("metal", (.72, .74, .76), .22), .032, par, (.75, -.03, .46)); Q.scale = (1, 1, .732)
    if shut:
        bake(V, loc=lambda t: (.75, -.03, .38 - .18 * shut(t)))
        bake(Q, loc=lambda t: (.75, -.03, .46 - .18 * shut(t)), scale=lambda t: (1, 1, (.52 + .18 * shut(t)) / .71))
    cutaway([(.25, 0), (.25, .34), (.17, .42)], BRASS(), par, (.75, 0, .60), wall=.04, open_=180, n=30, rim=STEEL())
    cyl(.17, .05, (.75, 0, 1.005), STEEL(), par); cyl(.10, .09, (.75, 0, 1.07), BRASS(), par, n=6)
    cutaway([(.06, 0), (.06, .10)], BRASS(), par, (.75, -.03, -.47), wall=.025, open_=180, n=16)
    # suction chamber with the round cream disc
    cutaway([(.38, 0), (.38, .30), (.30, .42), (.12, .48)], STEEL(), par, (.1, 0, .60), wall=.035, open_=180, n=40)
    box((.80, .36, .045), (.1, .18, .625), STEEL(), par, .01); cyl(.13, .05, (.1, .02, 1.085), BRASS(), par); cyl(.06, .06, (.1, .02, 1.13), BRASS(), par, n=6)
    for z in (.10, .155): cutaway([(.415, z), (.415, z + .045)], BRASS(), par, (.1, 0, .60), wall=.055, open_=180, n=36)
    bolts([(-.27, .73), (.47, .73)], -.02, .026, par, STEEL())
    R, H = .345, .17; cream = mat("vinyl", (.86, .74, .54), .5); flat = .08
    lift = bow or (lambda t: 0.)
    dome = cutaway([(R * (1 - i / 9), H * (1 - (1 - i / 9) ** 2)) for i in range(10)], cream, par, (.1, 0, .74), wall=.02, open_=180, n=36, rim=cream); dome.scale = (1, 1, flat)
    X = [R * (i / 6 - 1) for i in range(13)]
    edge = strap([[(x, -.02, H * k * (1 - (x / R) ** 2)) for x in X] for k in (flat, 1.)], .06, cream, par, .036); edge.location = (.1, 0, .74)
    W = empty((.1, 0, .74 + H * flat), par)
    lathe([(.001, .012), (.10, .012), (.105, .03), (.05, .045), (.001, .045)], SPOUT(), W, (0, -.05, 0), n=28)
    lathe([(.001, -.045), (.09, -.045), (.10, -.02), (.001, -.018)], SPOUT(), W, (0, -.05, 0), n=28)
    cyl(.020, 1.27, (0, -.10, -.665), SPOUT(), W, n=14); ball(.032, (0, -.10, -1.285), BRASS(), W, n=14)
    s2 = spring(.065, .27, 5, BRASS(), .013, par, (.1, -.05, .80))
    if bow:
        bake(dome, scale=lambda t: (1, 1, lerp(flat, 1, lift(t)))); bake_keys(edge, [lift])
        bake(W, loc=lambda t: (.1, 0, .74 + H * lerp(flat, 1, lift(t))))
        bake(s2, loc=lambda t: (.1, -.05, .80 + H * .92 * lift(t)), scale=lambda t: (1, 1, (.27 - H * .92 * lift(t)) / .27))
    cutaway([(.046, 0), (.046, 1.02)], STEEL(), par, (.1, -.10, -.42), wall=.014, open_=180, n=16)
    # vermilion latch, held by the pin until the disc lifts it
    A = empty((.28, -.10, -.58), par); prism(LATCH, .085, SAFE(), A, bevel=.012)
    cyl(.045, .13, (0, 0, 0), BRASS(), A, (HALF, 0, 0), 20); cyl(.02, .15, (0, 0, 0), DARK(), A, (HALF, 0, 0), 6)
    box((.17, .10, .26), (.28, .02, -.52), STEEL(), par, .02)
    if free: bake(A, rot=lambda t: (0, .72 * free(t), 0))
    return dict(f1=f1, col=col, valve=V, latch=A)

def fuel_run(par, phase, stop=1e9, n=30):
    """Fuel beads through the handle: they race through the throat. After `stop` nothing passes the valve and the rest drains."""
    up = dens([(2.1, .06, .33), (1.02, .06, .32), (.965, .04, .27)], .1)
    dn = dens(p3(fillet([(.965, .27), (.90, .20), (.86, .06), (.72, -.04), (.4, 0), (-.6, 0)], .08), .05) + p3(sp(0, 1.55)[1:], .02), .05)
    beads(up, lambda t: 2.2 * phase(min(t, stop)), FBEAD(), 12, .026, .045, par, seed=4)
    beads(dn, phase, FBEAD(), n, .028, .05, par, slow=gap, seed=5, gate=lambda t, u: u >= (t - stop) / 1.15)

# --- filler neck, tank and the car around them -------------------------------------
def filler(lvl, on, O=None):
    TK = mat("metal", (.50, .55, .58), .35)
    cutaway([(.40, -.86), (.40, .52), (.50, .66), (.54, .72)], TK, O, wall=.045, open_=180, n=48)
    cutaway([(.392, -.80), (.392, .50)], glassy(), O, rot=(0, 0, math.pi), wall=.008, open_=180, n=36, rim=glassy())
    for z in (-.62, -.30, .30): cutaway([(.435, z), (.435, z + .05)], BRASS(), O, wall=.035, open_=180, n=36)
    T = [(-.38, -.84), (-1.86, -.84), (-2.08, -.92), (-2.16, -1.14), (-2.16, -2.62), (-2.08, -2.86), (-1.86, -2.95)]
    strap([p3(T + [(-x, z) for x, z in T[::-1]], .45)], .92, TK, O, .075)
    prism(rrect(4.3, 2.1, .28), .06, mat("metal", (.30, .36, .39), .5), O, (0, .93, -1.89))
    for sg in (-1, 1):
        box((.05, .62, 1.0), (sg * 1.15, .55, -2.42), STEEL(), O, .01); box((.16, .62, .04), (sg * 1.15, .55, -1.91), STEEL(), O, .01)
        cyl(.05, .84, (sg * .72, .46, -2.88), BRASS(), O, (HALF, 0, 0), 14)
    bolts([(sg * x, -.84) for sg in (-1, 1) for x in (.55, .85, 1.15, 1.45, 1.75)], -.03, .03, O)
    top = lambda t: min(lvl(t), -.87)
    E1 = empty((0, 0, -2.91), O); box((4.22, .82, 1), (0, .46, .5), FUEL(), E1, 0); bake(E1, scale=lambda t: (1, 1, max(.01, top(t) + 2.91)))
    s1 = box((4.22, .86, .022), (0, .45, 0), SKIN(), O, 0); bake(s1, loc=lambda t: (0, .45, top(t) + .006 * math.sin(9 * t)))
    E2 = empty((0, 0, -.87), O); lathe([(.001, 0), (.345, 0), (.345, 1), (.001, 1)], FUEL(), E2, n=36); bake(E2, scale=lambda t: (1, 1, max(.001, lvl(t) + .87)))
    s3 = lathe([(.001, 0), (.347, 0), (.350, .012), (.347, .022), (.001, .022)], SKIN(), O, n=36)
    bake(s3, loc=lambda t: (0, 0, lvl(t)), rot=lambda t: (.03 * math.sin(8 * t), .03 * math.cos(7 * t), 0), scale=lambda t: (1, 1, 1) if lvl(t) > -.86 else (0, 0, 0))
    st = lathe([(.10, 0), (.115, -.3), (.13, -.7), (.16, -1)], FUEL(), O, n=24); core = lathe([(.05, 0), (.045, -.5), (.07, -1)], SKIN(), O, n=16)
    for o in (st, core): bake(o, scale=lambda t: (lambda k: (k * (1 + .07 * math.sin(40 * t)), k, max(.001, -lvl(t) * k)))(on(t) if lvl(t) < 0 else 0.))
    for i in range(3):
        r = tube(hoop(1.), .035, SKIN(), O, 8); r.visible_shadow = False
        def grow(t, i=i): k = (t * 1.3 + i / 3) % 1; q = lerp(.12, .325, k) * on(t); return (q, q, q * (1 - k))
        bake(r, loc=lambda t: (0, 0, lvl(t) + .02), scale=grow)
    for i in range(12):
        a, q = i * 2.4, .10 + .012 * i
        b = ball(.028 + .004 * (i % 4), (0, 0, 0), SKIN(), O, n=10); b.visible_shadow = False
        bake(b, loc=lambda t, a=a, q=q, i=i: (q * math.cos(a + t), q * math.sin(a + t), lvl(t) + .03 * abs(math.sin(9 * t + i))), scale=lambda t: (on(t),) * 3)

def bay(O=None, col=(.045, .20, .23), beyond=(.05, .17, .20)):
    """Car body around the tank in section: painted fender on top, ribbed inner panel, chassis, and the station behind."""
    I, P = mat("paint", col, .5), CARP()
    box((9, .12, 4.3), (0, 1.35, -1.46), I, O, 0); box((12, 9, .2), (0, 0, -3.7), mat("concrete", (.30, .26, .21), .8), O, 0)
    for x in (-1.7, -1.0, 1.0, 1.7, 2.5, -2.5): box((.10, .12, 3.9), (x, 1.27, -1.4), I, O, .03)
    for sg in (-1, 1):
        box((3.2, 1.45, .09), (sg * 2.13, .70, .70), P, O, .03); box((3.1, .03, .05), (sg * 2.12, -.04, .70), CREAMP(), O, .01)
        box((3.2, .16, .22), (sg * 2.2, .3, -3.18), STEEL(), O, .02); bolts([(sg * (1.0 + i * .35), -3.18) for i in range(4)], .20, .04, O)
    tube([(-3, .2, -3.42), (-1, .2, -3.42), (.4, .2, -3.5), (3, .2, -3.42)], .10, mat("metal", (.62, .36, .18), .35), O, 16)
    tube(hoop(.545, .735), .035, BRASS(), O, 10)
    fl = empty((-.60, .35, .76), O, (0, -.55, 0)); prism(rrect(.07, .86, .03), .8, P, fl, (0, 0, .46)); cyl(.05, .84, (0, 0, .02), STEEL(), fl, (HALF, 0, 0), 16)
    lathe([(.001, 0), (.26, 0), (.28, .03), (.28, .12), (.12, .14), (.10, .22), (.001, .22)], RUBBER(), fl, (.05, -.05, .52), (0, HALF, 0), n=28)
    strap([[(-.50, -.02, .74), (-.62, -.12, .98), (-.80, -.12, 1.06), (-.86, .10, 1.20)]], .05, RUBBER(), O, .02)
    box((14, .2, 6), (0, 4.2, 2.4), mat("concrete", beyond, .85, scale=2), O, 0)
    for i in range(7): ball(.13 + .04 * (i % 3), (-2.3 + i * .85, 3.7, 1.5 + .9 * ((i * 37) % 10) / 10), mat("emit", (1, .60, .25), emit=2.2), O, n=16)
    for x in (-2.6, 1.9): box((.22, .22, 5), (x, 3.4, 2), STEEL(), O, .03)
    box((14, .3, .3), (0, 3.4, 3.7), CREAMP(), O, .03)

def macro_lights(x=0., e=1.9):
    three_lights((x + .3, 0, .6), e, 1.4); area((x - 2.2, -4.2, -1.8), (x, 0, -1.5), 190, (1, .80, .55), 1.4); area((x + 1.8, -4.4, 3.6), (x + 1, 0, 2.1), 170, (1, .92, .82), 1.2)
    point((x, .78, -1.9), 26, AMBER, .2); area((x, 1.9, 3.4), (x, 4.1, 2.0), 90, (1, .7, .4), 1.5)

def stand():
    """Workshop stand that carries the nozzle from behind."""
    cyl(.07, 3.1, (1.35, .72, .95), STEEL(), n=24); lathe([(.42, 0), (.42, .06), (.16, .12), (.10, .24)], DARK(), None, (1.35, .72, -.60)); box((.5, .34, .18), (1.35, .54, 2.15), BRASS(), None, .03)
    bolts([(1.18, 2.15), (1.52, 2.15)], .36, .04)

# --- street scenes ---------------------------------------------------------------
FX, FY, TS = .55, .40, .17
def toy_nozzle(tip, parent=None, flip=False):
    r = empty((tip[0] + (-1 if flip else 1) * 1.0525 * TS, tip[1], tip[2] + 2.1047 * TS), parent, (0, TILT, math.pi if flip else 0)); r.scale = (TS, TS, TS)
    nozzle(r, inner=False, hose=False); covers(r); return r

def car():
    P, S = CARP(), STEEL()
    prism([(-2.9, .25), (.68, .25), (.78, .40), (.76, .66), (.68, .76), (.30, .80), (-.05, .82), (-.35, 1.28), (-.55, 1.36), (-1.45, 1.36), (-1.65, 1.28), (-2.0, .86), (-2.85, .75), (-2.98, .5)], 1.0, P, None, (0, .70, 0), bevel=.05)
    G = mat("paint", (.10, .20, .27), .12)
    for w in ([(-.95, .88), (-.17, .88), (-.43, 1.24), (-.95, 1.28)], [(-1.88, .88), (-1.03, .88), (-1.03, 1.28), (-1.52, 1.25)]):
        prism(w, .03, G, None, (0, .195, 0)); tube(p3(w + [w[0]], .185), .014, S, None, 8)
    for x in (.10, -2.25):
        disc(.33, .03, mat("vinyl", (.02, .03, .035), .6), None, (x, .195, .30)); w = (HALF, 0, 0)
        lathe([(.18, -.09), (.26, -.08), (.275, -.03), (.275, .03), (.26, .08), (.18, .09)], RUBBER(), None, (x, .17, .275), w); lathe([(.001, 0), (.17, 0), (.175, .02), (.13, .035), (.06, .05), (.001, .055)], S, None, (x, .085, .275), w)
        bolts([(x + .10 * math.cos(i * 1.257), .275 + .10 * math.sin(i * 1.257)) for i in range(5)], .045, .014)
    box((2.0, .02, .035), (-1.05, .19, .60), S, None, .008); box((.012, .02, .55), (-.12, .195, .58), DARK(), None, 0); box((.012, .02, .60), (-1.0, .195, .60), DARK(), None, 0)
    box((.16, .04, .035), (-.32, .175, .74), S, None, .012); box((.10, 1.06, .11), (.80, .70, .36), S, None, .04)
    for y in (.30, 1.10): ball(.06, (.755, y, .57), mat("emit", (1, .55, .12), emit=1.2), None, (.5, 1, 1.4), n=16)
    lathe([(.066, 0), (.10, 0), (.102, .02), (.092, .035), (.07, .035)], S, None, (FX, FY, .768), n=32); cyl(.066, .012, (FX, FY, .800), mat("vinyl", (.01, .01, .012), .6), n=28)
    cyl(.10, .018, (FX, FY + .13, .885), P, None, (1.25, 0, 0), 32); cyl(.012, .12, (FX, FY + .105, .795), S, None, (0, HALF, 0), 10)

def pump(x=1.72, y=.25):
    box((.80, .80, .12), (x, y, .06), mat("concrete", (.62, .56, .46), .8), None, .03); box((.56, .50, .08), (x, y, .16), DARK(), None, .02)
    prism(rrect(.50, 1.30, .09), .44, CREAMP(), None, (x, y, .84), bevel=.03); box((.515, .455, .22), (x, y, .36), CAST(), None, .02)
    box((.40, .02, .30), (x, y - .225, 1.24), CAST(), None, .01); disc(.125, .03, mat("emit", (.95, .85, .65), emit=.7), None, (x, y - .235, 1.24)); tube([(x + a, b + y - .25, c + 1.24) for a, b, c in circle(.13)], .012, BRASS(), None, 8)
    box((.012, .012, .10), (x + .02, y - .258, 1.275), DARK(), None, .002, (0, .5, 0)); ball(.016, (x, y - .258, 1.24), BRASS(), n=10)
    for i in range(10): a = i * .628; box((.008, .008, .02), (x + .105 * math.sin(a), y - .254, 1.24 + .105 * math.cos(a)), DARK(), None, 0, (0, a, 0))
    cyl(.06, .10, (x, y, 1.53), BRASS()); ball(.14, (x, y, 1.68), mat("emit", (1, .74, .40), emit=1.6), None, (1, .7, 1), n=28); tube([(a + x, y, c + 1.68) for a, b, c in circle(.145)], .014, BRASS(), None, 8)
    for sg in (-1, 1): cyl(.022, 1.25, (x + sg * .255, y - .20, .84), STEEL(), n=14)
    cutaway([(.062, 0), (.062, .16), (.082, .20)], STEEL(), None, (1.75, -.05, .44), wall=.010, open_=100, n=24); box((.10, .10, .05), (1.75, .0, .50), STEEL(), None, .01)

def station(dusk=False):
    sky, low = ((.95, .50, .26), (1, .70, .40)) if dusk else ((.20, .46, .78), (.55, .74, .88))
    world(low, .8, sky); box((34, .1, 9), (0, 13, 8.2), mat("emit", sky, emit=.75), None, 0); box((34, .1, 6), (0, 12.8, 1.0), mat("emit", low, emit=.75), None, 0)
    box((26, 24, .2), (0, 1, -.1), mat("concrete", (.42, .38, .33), .85, scale=3), None, 0)
    for i in range(6): box((.025, 7, .006), (-3 + i * 1.2, -.8, .003), mat("concrete", (.20, .18, .16), .9), None, 0)
    box((9, .025, .006), (0, -.95, .003), mat("concrete", (.20, .18, .16), .9), None, 0); box((26, .6, .14), (0, 3.3, .07), mat("concrete", (.62, .56, .46), .8), None, .03)
    gr = mat("vinyl", (.16, .32, .12) if not dusk else (.24, .25, .09), .8)
    for x, r in ((-6, 3.2), (-1.5, 2.6), (3.5, 3.4), (8, 3)): ball(r, (x, 11, -.4), gr, None, (1.5, .4, .75))
    W, T = mat("paint", (.82, .66, .44), .6), CAST()                       # shop with awning and lit window
    box((3.6, 1.6, 2.2), (-1.5, 6, 1.1), W, None, .03); box((3.9, 1.9, .16), (-1.5, 6, 2.26), T, None, .03); box((1.5, .05, .95), (-2.2, 5.18, 1.15), mat("emit", (1, .72, .36), emit=1.3), None, 0)
    for a in (-.75, 0, .75): box((.05, .08, .95), (-2.2 + a, 5.15, 1.15), T, None, .01)
    box((.75, .06, 1.6), (-.55, 5.17, .8), T, None, .02); box((.5, .04, .7), (-.55, 5.13, 1.1), mat("emit", (1, .75, .42), emit=1.), None, 0)
    for i in range(10): box((.34, .8, .05), (-3.05 + i * .345, 4.85, 1.88), CREAMP() if i % 2 else T, None, .01, (.4, 0, 0))
    for x, y, h in ((1.4, 6.2, 1.5), (2.9, 7, 1.9), (-4.4, 6.5, 1.8)):
        cyl(.10, h, (x, y, h / 2), mat("wood", (.24, .12, .05), .6)); [ball(.55 - .08 * j, (x + .3 * math.cos(j * 2.1), y, h + .28 * j), gr, n=20) for j in range(4)]
    for i, (x, z) in enumerate(((-3, 5.2), (1.2, 4.3), (4, 5.6))): [ball(.55 - .1 * j, (x + .55 * j, 12, z + .1 * (j % 2)), mat("emit", (1, .95, .9) if not dusk else (1, .78, .60), emit=.85), None, (1.5, .4, .6), n=18) for j in range(3)]
    box((6.5, 3.2, .22), (.9, 1.9, 3.0), CREAMP(), None, .04); box((6.54, .06, .10), (.9, .29, 3.0), T, None, .01)
    for x in (2.6, -2.6): cyl(.09, 2.9, (x, 2.2, 1.45), STEEL(), n=24); lathe([(.20, 0), (.18, .1), (.09, .16)], DARK(), None, (x, 2.2, 0))
    car(); pump()
    k = (1, .72, .46) if dusk else (1, .93, .82)
    area((-3, -5, 4.6), (.5, 0, .7), 780, k, 1.8); area((4, -4.2, 2.4), (.7, 0, .7), 330, (.62, .78, 1), 2); area((1.4, 3.2, 2.7), (.5, 0, .9), 170, (1, .78, .5), 1.2)

# === SHOTS ==============================================================================
def shot_hook(D, E):
    f, r = E["full"], E["reveal"]
    world((.02, .09, .11), .7, (.08, .24, .28)); bay(beyond=(.36, .26, .17)); rear_quarter()
    par = mount(); grip_frame(par); grip_inside(par); tip_glow(par); grip_skin(par, r)
    lvl = lambda t: lerp(-1.45, -.80, clamp(t / f) ** .85) + .46 * smooth(f - .15, D, t)
    filler_clear(lvl, lambda t: 1.)
    # the skin turns to clear glass: only its outline stays
    out = grip_out()
    g = prism(out, .02, glassy((.70, .88, .92), .05), par, (0, -.31, 0), bevel=0); show_from(g, r)
    ed = tube(p3(out + [out[0]], -.31), .016, own("shelledge", (.75, .92, .95), .75, .35, .3), par, 10); ed.visible_shadow = False; show_from(ed, r)
    for i in range(12):                                                   # bubbles churned up in the tank
        x, y, ph = -.9 + .16 * i, .12 + .05 * (i % 5), (i * .37) % 1; b = ball(.030 + .006 * (i % 3), (x, y, -2.4), SURF(), n=10); b.visible_shadow = False
        bake(b, loc=lambda t, x=x, y=y, ph=ph: (x * .6 + .08 * math.sin(5 * t + ph * 9), y, lerp(-2.7, min(lvl(t), -.9), (t * 1.1 + ph) % 1)))
    hook_lights(); l = point(nw(-.8, .3, -1.0), 0, (1, .85, .6), .1); bake_energy(l, lambda t: 12 * smooth(r - .1, r + .1, t) + 45 * math.exp(-((t - r - .12) / .14) ** 2))
    area((.6, -4.2, .9), nw(.9, -.75), 60, (1, .92, .80), .9)             # lifts lever and guard off the wall
    ping(par, (-1.378, -.27, -1.752), .12, .46, r + .75, mat("emit", (1, .85, .55), emit=2.))
    dust((.6, -1.2, .8), (1.7, .5, 1.8), 18, size=.010)
    # opens on the whole nozzle in the car's fender, pushes in on the rising fuel, then lifts to the see-through handle
    cam([(0, (-1.0, -9.1, 1.5)), (f + .2, (-.45, -8.7, 1.30)), (r + .2, (.45, -8.35, 1.85)), (D, (1.55, -8.0, 1.95))],
        [(0, (1.12, 0, .15)), (f + .2, (1.14, 0, .18)), (r + .2, (1.32, 0, .78)), (D, (1.38, 0, .86))], 45, 4., shake=.005)

def shot_away(D, E):
    tn, pd = E["turn"], E["puddle"]; K, z0 = .24, .655
    forecourt()
    # the nozzle, 1.4 times larger than before, stands with its spout in the brass filler ring
    nz = empty((FX + 1.0525 * K, FY, z0 + 2.1047 * K), None, (0, TILT, 0)); nz.scale = (K, K, K); grip_frame(nz, hose=False); grip_skin(nz)
    tube([(1.23, .43, 1.297), (1.35, .40, 1.30), (1.41, .16, 1.02), (1.42, -.08, .42), (1.52, -.12, .27), (1.61, -.08, .52), (1.63, .02, .98)], .038, RUBBER(), None, 16)
    cyl(.05, .05, (1.63, .02, .98), BRASS(), None, (.1, 0, 0), 8)
    h = person((-.06, -.27, 0), yaw=.8, **HERO); q = lambda t: smooth(tn, tn + .55, t)
    bake(h.root, rot=lambda t: (0, 0, lerp(.85, -.75, q(t)))); bake(h.head, rot=lambda t: (.12 * (1 - q(t)) - .04 * smooth(1.7, 2.2, t), .06 * math.sin(2.4 * t), .30 * smooth(0, .3, t) * (1 - smooth(tn - .15, tn + .1, t)) - .45 * smooth(tn - .1, tn + .3, t)))
    wave = lambda t: smooth(tn + .35, tn + .8, t)
    h.arms(lambda t: {"L": (lerp(-.5, -2.45, wave(t)), .25 + .22 * wave(t) * math.sin(11 * t)), "R": (lerp(-.35, .15, q(t)), .22)})
    h.blink([.35, 1.3, 2.5]); h.brow(lambda t: (.02 * wave(t), -.1)); bake(h.body, loc=lambda t: (0, 0, .5 + .012 * math.sin(6 * t)))
    # ghost of what could happen: fuel runs down the fender and a puddle reaches for the shoes
    grow = lambda t: smooth(pd - .1, pd + .75, t); t1, t2 = D - .42, D - .24
    for i, (a, s0, s1) in enumerate(((.55, 0, t1), (.32, t1, t2), (.14, t2, D - .06))):
        g = own(f"ghost{i}", (1, .52, .05), a, .45 * a, .05)
        for x, y, r, dl in ((.55, -.06, .40, 0), (.25, -.27, .27, .10), (.80, -.30, .24, .16), (.38, -.50, .22, .24), (.02, -.42, .18, .30)):
            o = lathe([(.001, 0), (.96, 0), (1, .5), (.94, 1), (.001, 1)], g, None, (x, y, .008 + .001 * i), n=36); o.visible_shadow = False; show_from(o, s0, s1)
            bake(o, scale=lambda t, r=r, dl=dl: (lambda k: (r * k, r * k * .85, .010))(max(.001, grow(t - dl))))
    drip = dens([(FX + .02, FY - .10, .82), (FX + .02, .20, .80), (FX + .02, .165, .70), (FX + .02, .15, .02)], .08)
    beads(drip, lambda t: 1.6 * t, own("ghostbead", (1, .62, .12), .6, .7, .1), 16, .024, .012, amount=lambda t: smooth(pd - .3, pd - .1, t) * (1 - smooth(D - .5, D - .15, t)), seed=3)
    l = point((.5, -.7, .35), 0, AMBER, .15); bake_energy(l, lambda t: 9 * grow(t) * (1 - smooth(D - .4, D, t)))
    area((.2, -2.4, 2.1), (.85, FY, 1.15), 26, (1, .94, .84), .6)          # small lamp on the nozzle
    dust((.3, -.8, 1), (1, .4, .8), 14, col=(1, .95, .8))
    cam([(0, (-.50, -4.10, 1.40)), (pd, (-.20, -4.10, 1.55)), (D, (.10, -4.10, 1.80))], [(0, (.36, 0, .66)), (pd, (.35, 0, .60)), (D, (.34, -.05, .56))], 45, 4.5, lambda t: (.2, 0, .95))

def workshop():
    world((.16, .10, .06), .8, (.34, .24, .15)); W = mat("wood", (.40, .21, .09), .55, scale=3); K = mat("wood", (.26, .13, .055), .6, scale=3)
    box((9, 3.6, .16), (0, .2, -.68), W, None, .02); box((9, .10, .4), (0, -1.62, -.9), K, None, .02); box((12, .1, 9), (0, 2.75, 2), K, None, 0)
    for i in range(14): box((.60, .06, 7.5), (-4 + i * .62, 2.67, 2.4), W if i % 3 else mat("wood", (.48, .27, .12), .55, scale=3), None, .015)
    box((1.5, .06, 1.7), (-1.15, 2.60, 2.7), mat("emit", (.50, .74, .95), emit=1.1), None, 0)
    for a in (-.77, 0, .77): box((.09, .10, 1.8), (-1.15 + a, 2.56, 2.7), CREAMP(), None, .015)
    for a in (-.87, 0, .87): box((1.62, .10, .09), (-1.15, 2.56, 2.7 + a), CREAMP(), None, .015)
    box((2.6, .5, .08), (1.5, 2.40, .95), K, None, .02)
    for i in range(6):
        x = .45 + i * .42; lathe([(.13, 0), (.14, .03), (.14, .30), (.10, .36), (.10, .40)], [BRASS(), glassy((.7, .85, .8), .4), CREAMP()][i % 3], None, (x, 2.38, .99)); cyl(.115, .06, (x, 2.38, 1.41), DARK())
    for i in range(5):                                                    # spanners on the wall
        x, L = .55 + i * .42, .9 - .09 * i
        box((.08, .04, L), (x, 2.58, 3.0), STEEL(), None, .015)
        for sg in (-1, 1): prism([(-.10, -.07), (.10, -.07), (.12, .06), (.05, .10), (.05, .0), (-.05, .0), (-.05, .10), (-.12, .06)], .05, STEEL(), None, (x, 2.57, 3.0 + sg * L / 2), (0, 0 if sg > 0 else math.pi, 0))
        cyl(.02, .12, (x, 2.58, 3.0 + L / 2 - .10), BRASS(), None, (HALF, 0, 0), 10)
    for i in range(9): cyl(.05 + .012 * (i % 3), .06, (-1.5 + .33 * i + .1 * (i % 2), -.75 + .14 * (i % 3), -.57), BRASS() if i % 2 else STEEL(), n=6)
    lathe([(.09, 0), (.12, .03), (.30, .26), (.31, .28)], CAST(), None, (.4, 1.9, 4.0), (math.pi, 0, 0)); tube([(.4, 1.9, 4.0), (.4, 1.9, 6)], .02, DARK()); area((.4, 1.7, 3.7), (.8, 2.6, 1.8), 110, (1, .75, .45), .6)

def shot_tube(D, E):
    h, tr = E["hole"], E["trace"]
    workshop(); stand(); par = mount(); nozzle(par); covers(par, .45, body=False)
    lid = empty((0, -.31, 1.08), par); prism(OUT, .05, COVER(), lid, (0, 0, -1.08), bevel=.02); prism(rrect(.74, .16, .04), .03, CREAMP(), lid, (.02, -.03, -.70))
    for x, z in ((-.5, -.3), (-.5, .42), (.98, -.32), (1.42, .5), (.06, -.6), (.56, -.6)): cyl(.035, .04, (x, -.03, z - 1.08), BRASS(), lid, (HALF, 0, 0), 12)
    for x in (-.15, .35, .85): cyl(.035, .22, (x, -.30, 1.09), BRASS(), par, (0, HALF, 0), 14)
    bake(lid, rot=lambda t: (-2.95 * smooth(.12, 1.15, t) - ring(t - 1.15, .10, 3, 5), 0, 0))
    hole = (-1.378, -.27, -1.752); gl = mat("emit", (1, .88, .60), emit=2.2); ping(par, hole, .09, .26, h, gl); ping(par, hole, .09, .22, h + .7, gl)
    s0 = tr - .62; beads(air_path(), lambda t: .62 * max(0, t - s0), AIRB(), 26, .027, .004, par, amount=lambda t: smooth(s0 - .05, s0 + .1, t), gate=lambda t, u: u <= (t - s0) * .80, seed=2)
    ping(par, (.1, -.45, .80), .40, .58, D - .75, gl, .7)
    three_lights((.8, 0, 1.4), 2., 1.5); area((-1.6, -3.4, .8), (0, 0, .2), 70, (1, .86, .68), .8); area((2.6, -4.2, 3.2), (1.1, 0, 2.2), 150, (1, .90, .78), 1.2)
    l = point((-.25, -.75, .25), 0, (1, .60, .35), .06); bake_energy(l, lambda t: 5 * math.exp(-((t - h - .1) / .35) ** 2) + 1.5 * smooth(1.4, 2.1, t))
    dust((.5, -.9, 1.2), (1.2, .5, 1.5), 20, size=.006)
    cam([(0, (2.1, -6.5, 2.5)), (.9, (1.5, -5.8, 2.1)), (h - .05, (-.30, -1.70, .34)), (tr - .6, (.12, -1.52, .22)), (tr + .15, (.05, -2.3, 1.55)), (D, (.75, -3.75, 2.35))],
        [(0, (.98, 0, 1.30)), (.9, (.85, 0, 1.25)), (h - .05, (0, -.1, .07)), (tr - .6, (0, -.1, .10)), (tr + .15, (.18, 0, 1.40)), (D, (1.15, 0, 2.06))], 45, 5.6)

def pump_room():
    world((.03, .13, .16), .8, (.12, .30, .34)); P, CU = mat("paint", (.07, .27, .31), .5), mat("metal", (.80, .42, .22), .3)
    box((12, .2, 10), (0, 2.5, 2), P, None, 0); box((12, 8, .2), (0, 0, -1.1), mat("concrete", (.32, .28, .22), .8), None, 0)
    for i in range(10): box((.06, .06, 8), (-3.4 + i * .76, 2.38, 2), mat("paint", (.05, .20, .24), .5), None, .01)
    for x, r in ((-1.25, .15), (-.80, .10), (2.35, .17)):
        cyl(r, 9, (x, 2.0, 2), CU if r < .16 else BRASS(), n=28)
        for z in (-.3, 1.5, 3.3): cyl(r * 1.45, .12, (x, 2.0, z), BRASS(), n=8); box((r * 3, .3, .07), (x, 2.2, z + .3), DARK(), None, .01)
    tube([(-3, 1.9, 3.7), (-.2, 1.9, 3.7), (.3, 1.9, 3.5), (.4, 1.9, 2.4), (.8, 1.9, 2.15), (4, 1.9, 2.15)], .11, CU, None, 18)
    for x, z in ((-.25, 1.15), (1.55, 3.15), (1.7, .9)):
        disc(.27, .10, BRASS(), None, (x, 2.2, z)); disc(.225, .03, mat("emit", (.92, .84, .66), emit=.75), None, (x, 2.14, z)); box((.025, .02, .20), (x + .05, 2.11, z + .06), DARK(), None, .004, (0, .7, 0)); cyl(.05, .3, (x, 2.3, z - .33), STEEL())
        for i in range(8): box((.012, .01, .04), (x + .19 * math.sin(i * .785), 2.12, z + .19 * math.cos(i * .785)), DARK(), None, 0, (0, i * .785, 0))
    area((-1.5, .6, 4.2), (0, 2.4, 1.6), 260, (1, .74, .46), 1.6); area((2.8, .4, .2), (1, 2.4, 1.4), 130, (.6, .85, 1), 1.4)

def shot_venturi(D, E):
    sq, dr = E["squeeze"], E["draw"]
    pump_room(); stand(); par = mount(); nozzle(par)
    fuel_run(par, lambda t: .22 * t + .34 * max(0, t - sq + .15), n=46); s0 = dr - .32
    beads(air_path(), lambda t: .72 * max(0, t - s0), AIRB(), 34, .029, .005, par, amount=lambda t: smooth(s0 - .05, s0 + .12, t), gate=lambda t, u: u <= (t - s0) * .92, seed=2)
    tug = dens([(-.42, -.09, .34), (-.42, -.09, .37), (-.19, -.09, .36), (-.19, -.09, .08), (-.27, .0, 0), (-.6, .04, 0)], .05)
    beads(tug, lambda t: 1.3 * t, AIRB(), 9, .022, .004, par, amount=lambda t: smooth(2.7, 3.1, t) * (1 - smooth(dr + .7, dr + .9, t)), seed=6)     # suction starts at the throat
    gl = mat("emit", (1, .88, .60), emit=2.2); ping(par, (-.19, -.30, 0), .10, .34, sq, gl); ping(par, (-.19, -.30, 0), .34, .10, 3.05, gl); ping(par, (-1.378, -.27, -1.752), .30, .10, s0 - .1, gl, .5)
    three_lights((.8, 0, 1.6), 2.1, 1.4); area((-1.9, -3.6, .6), (0, 0, .6), 120, (1, .86, .66), 1.); l = point(nw(-.2, .0, -.7), 0, AMBER, .08); bake_energy(l, lambda t: 2 + 5 * smooth(sq - .2, sq + .2, t) * (1 + .15 * math.sin(20 * t)))
    dust((.6, -1, 1.5), (1.2, .4, 1.3), 16, size=.006)
    cam([(0, eye(.75, .10, 3.0, .7, .5)), (sq - .1, eye(-.08, .02, 2.05, .25, .25)), (3.3, eye(-.14, .0, 1.85, -.25, .12)), (dr - .35, (-.45, -4.7, 1.15)), (D, (.15, -4.25, 1.45))],
        [(0, nw(.60, -.02)), (sq - .1, nw(-.02, -.05)), (3.3, nw(-.14, -.06)), (dr - .35, (.50, 0, .78)), (D, (.54, 0, .90))], 45, 5.6)

def shot_cover(D, E):
    sw, ct = E["swallow"], E["cut"]
    world((.10, .07, .04), .7, (.30, .20, .10)); bay(col=(.30, .20, .10)); par = mount(); nozzle(par); tip_glow(par)
    lvl = lambda t: lerp(-.24, .10, clamp(t / sw)) + .22 * smooth(sw - .1, ct + .15, t) + .012 * math.sin(10 * t)
    filler_clear(lvl, lambda t: 1.); fuel_run(par, lambda t: .8 * t)
    beads(air_path(), lambda t: .55 * min(t, ct), AIRB(), 40, .024, .004, par, seed=2, gate=lambda t, u: u >= (1.1 if t > ct else clamp((t - sw - .04) / (ct - sw)) * .62))
    for i in range(14):                                                   # foam and last bubbles round the tip
        a, ph = i * 2.4, (i * .31) % 1; r = .27 + .03 * (i % 2); b = ball(.010 + .004 * (i % 4), (0, 0, 0), SURF(), n=10); b.visible_shadow = False
        bake(b, loc=lambda t, a=a, ph=ph, r=r: (r * math.cos(a), -abs(r * math.sin(a)), lerp(-.5, lvl(t), (t * 1.6 + ph) % 1)))
    for i in range(5):
        b = ball(.020 - .002 * i, (0, 0, 0), AIRB(), n=12); t0 = ct - .10 + i * .06
        bake(b, loc=lambda t, i=i, t0=t0: (-.03 + .025 * i + .02 * math.sin(18 * t + i), -.29, min(lvl(t) + .02, .14 + .5 * max(0, t - t0))), scale=lambda t, t0=t0: (1, 1, 1) if t0 < t < t0 + .42 else (0, 0, 0))
    three_lights((0, 0, .3), 1.15, .9); area((-.9, -2.2, 1.6), (0, 0, .2), 32, (1, .84, .60), .5); point((.0, .28, .62), 5, AMBER, .06)
    cam([(0, (-.55, -1.95, .72)), (sw, (-.28, -1.70, .58)), (D, (.22, -1.42, .50))], [(0, (0, 0, .14)), (sw, (0, 0, .14)), (D, (0, 0, .17))], 45, 5.6, lambda t: (0, -.2, .16), kick=lambda t: .006 * math.exp(-8 * abs(t - ct)))

def cream_lab():
    world((.45, .38, .28), .8, (.70, .62, .50)); T, G = mat("paint", (.72, .62, .46), .4), mat("concrete", (.44, .36, .26), .8)
    box((12, .2, 10), (0, 2.0, 2), T, None, 0); box((12, 8, .2), (0, 0, -1.1), mat("wood", (.34, .18, .08), .5), None, 0)
    for i in range(16): box((.022, .02, 9), (-3.2 + i * .46, 1.895, 2), G, None, 0)
    for i in range(14): box((10, .02, .022), (0, 1.895, -1 + i * .46), G, None, 0)
    box((10, .06, .20), (0, 1.88, 3.35), CAST(), None, .01); box((10, .06, .20), (0, 1.88, 1.05), CAST(), None, .01); tube([(-4, 1.7, 1.55), (4, 1.7, 1.55)], .05, BRASS())
    for i in range(6):
        x = -.4 + i * .52; tube([(x, 1.68, 1.60), (x, 1.62, 1.50), (x, 1.62, 1.42)], .012, STEEL(), None, 8)
        if i % 2: gear(.17, .05, 12, BRASS(), None, (x, 1.62, 1.26))
        else: tube([(x + a, 1.62, 1.26 + c) for a, b, c in circle(.14)], .03, STEEL(), None, 10)
    area((-.8, -.2, 4.6), (.8, 2, 2), 150, (1, .86, .66), 1.5)

def shot_disc(D, E):
    bu, re = E["bulge"], E["release"]
    cream_lab(); stand(); par = mount()
    bow = lambda t: clamp(.10 * smooth(.7, 1.6, t) * (1 + .6 * math.sin(24 * t)) * (1 - smooth(bu, bu + .2, t)) + 1.0 * smooth(bu - .08, bu + .95, t) + ring(t - bu - .95, .05, 4, 5))
    free = lambda t: clamp(smooth(re, re + .18, t) - abs(ring(t - re - .18, .14, 4, 6))); drop = lambda t: .72 * clamp((t - re - .08) / (D - re - .12)) ** 1.7
    nozzle(par, shut=drop, bow=bow, free=free)
    # the fuel keeps running, in deep amber so that it can not be mistaken for air
    AMB = own("fuelamber", (1, .50, .04), 1, .40, .4)
    beads(dens([(2.1, .06, .33), (1.02, .06, .32), (.965, .04, .27)], .1), lambda t: 1.2 * t, AMB, 12, .026, .045, par, seed=4)
    beads(dens(p3(fillet([(.965, .27), (.90, .20), (.86, .06), (.72, -.04), (.4, 0), (-.6, 0)], .08), .05) + p3(sp(0, 1.55)[1:], .02), .05), lambda t: .55 * t, AMB, 30, .028, .05, par, slow=gap, seed=5)
    # the last five air beads leave the chamber for the throat, each smaller than the one before; no new air comes up the vermilion tube
    at = track(dens([(.16, -.08, .95), (-.05, -.08, .95), (-.24, -.09, .90), (-.42, -.09, .90), (-.42, -.09, .36), (-.19, -.09, .36), (-.19, -.09, .08)], .06))
    gone = bu - .28
    for i in range(5):
        b = ball(.030 * (1 - .13 * i), (0, 0, 0), AIRB(), par, n=12); b.visible_shadow = False; s0 = -.25 + i * (gone - .75 + .25) / 4
        def way(t, s0=s0): return (t - s0) / .75
        def size(t, way=way):
            u = way(t); e = min(1, u * 8, (1 - u) * 5) * (1 - .5 * u) if 0 < u < 1 else 0.
            return (e, e, e)
        bake(b, loc=lambda t, way=way: at(clamp(way(t))), scale=size)
    gl = mat("emit", (1, .70, .30), emit=2.2); ping(par, (.1, -.30, .80), .12, .27, bu, gl); ping(par, (.28, -.32, -.62), .14, .46, re, gl, .5)
    three_lights(nw(.2, .3), 2., 1.2); area((2.0, -3.4, .9), nw(.4, -.6), 95, (1, .90, .76), .8); point(nw(.1, .95, -.65), 5, (1, .85, .62), .07)
    l = point(nw(.15, -.7, -.8), 0, AMBER, .07); bake_energy(l, lambda t: 5 * smooth(re - .7, re, t) + 9 * math.exp(-6 * abs(t - re)))
    cam([(0, eye(.05, .75, 2.45, -.65, -.55)), (bu, eye(.1, .80, 1.95, -.30, -.30)), (bu + .9, eye(.1, .70, 1.95, .15, -.15)), (re - .12, eye(.30, -.50, 2.15, .50, .35)), (D, eye(.45, -.55, 2.60, .85, .15))],
        [(0, nw(.08, .72)), (bu, nw(.1, .73)), (bu + .9, nw(.1, .62)), (re - .12, nw(.34, -.62)), (D, nw(.48, -.68))], 45, 5.6, kick=lambda t: .012 * math.exp(-9 * (t - re)) if t > re else 0)

def shot_snap(D, E):
    sl, ck = E["slam"], E["click"]
    world((.30, .24, .17), .8, (.50, .42, .32)); bay(col=(.46, .38, .27), beyond=(.34, .27, .19)); par = mount()
    shut = lambda t: clamp(.28 * smooth(0, sl - .08, t) + .72 * smooth(sl - .08, sl, t) - abs(ring(t - sl, .20, 6, 9)))
    drop = lambda t: clamp(.35 * smooth(0, sl - .1, t) + .50 * smooth(sl - .1, sl + .03, t) + .15 * smooth(ck - .08, ck, t)) + ring(t - ck, .10, 7, 8)
    n = nozzle(par, shut=shut, drop=drop, bow=lambda t: 1 - .85 * smooth(ck - .1, ck + .2, t), free=lambda t: 1.)
    k = lambda t: max(.001, 1 - smooth(sl + .15, sl + .95, t)); bake(n["f1"], scale=lambda t: (1, k(t), 1)); bake(n["col"], scale=lambda t: (1, k(t - .15), 1))
    fuel_run(par, lambda t: .9 * t if t < sl else .9 * sl + .75 * (t - sl), sl, 36); on = lambda t: 1 - smooth(sl + .5, sl + 1.15, t)
    filler(lambda t: .27 + .05 * smooth(0, sl + .7, t) + .008 * math.sin(12 * t) * on(t), on)
    gl = mat("emit", (1, .85, .50), emit=2.2); ping(par, (.75, -.36, .18), .16, .46, sl, gl, .35); ping(par, (.75, -.36, .18), .20, .62, ck, gl, .5); ping(None, (0, -.44, .32), .34, .52, ck + .1, gl, .55)
    rnd = random.Random(4)                                                # droplets knocked loose by the slam
    for i in range(18):
        a, s = rnd.uniform(0, 6.28), rnd.uniform(.4, 1.1); b = ball(rnd.uniform(.010, .022), (0, 0, 0), FBEAD(), par, n=8)
        bake(b, loc=lambda t, a=a, s=s: (lambda x: (.75 + .22 * math.cos(a) + s * .35 * math.cos(a) * x, -.10 - .3 * s * x, .20 + s * x - 3 * x * x))(max(0, t - sl)), scale=lambda t: (1, 1, 1) if sl <= t < sl + .36 else (0, 0, 0))
    macro_lights(0, 1.7); area((3.0, -3.6, 3.2), nw(.75, .3), 120, (1, .92, .80), .9); point(nw(.75, .6, -.75), 5, (1, .8, .5), .08)
    cam([(0, eye(.75, .42, 2.45, .75, -.35)), (sl + .30, eye(.75, .36, 2.20, .50, -.20)), (ck - .1, (2.9, -5.3, .75)), (D, (2.45, -4.9, .95))],
        [(0, nw(.75, .30)), (sl + .30, nw(.75, .26)), (ck - .1, (.86, 0, 1.22)), (D, (.84, 0, 1.20))], 45, 5., kick=lambda t: (.035 * math.exp(-11 * (t - sl)) if t >= sl else 0) + (.014 * math.exp(-12 * (t - ck)) if t >= ck else 0))

def bathroom():
    world((.40, .26, .15), .8, (.60, .44, .28)); W, K = mat("wood", (.36, .18, .075), .5, scale=3), CAST(); stage((.30, .16, .07), (.50, .30, .17), 3.2, -.14)
    box((3.5, 2.5, .13), (0, -.15, -.065), W, None, .02); box((3.4, 2.4, .012), (0, -.15, .002), CREAMP(), None, 0)
    for i in range(11):
        for j in range(8):
            if (i + j) % 2: box((.30, .29, .010), (-1.5 + i * .30, -1.17 + j * .29, .009), K, None, .004)
    box((3.5, .12, 2.75), (0, 1.10, 1.37), mat("paint", (.80, .55, .33), .6), None, .01)
    for i in range(12): box((.10, .012, 1.75), (-1.6 + i * .29, 1.035, 1.85), mat("paint", (.86, .70, .48), .6), None, 0)
    box((3.4, .04, .86), (0, 1.03, .45), K, None, .01); box((3.4, .09, .06), (0, 1.0, .90), W, None, .015); box((3.4, .07, .12), (0, 1.0, .07), W, None, .015)
    for i in range(7): box((.38, .03, .58), (-1.44 + i * .48, 1.0, .47), mat("paint", (.05, .30, .32), .45), None, .02)
    for sg in (-1, 1): box((.12, 2.4, 2.75), (sg * 1.72, -.05, 1.37), mat("paint", (.80, .55, .33), .6), None, .01)
    box((.50, .03, .62), (-1.12, 1.04, 1.50), mat("emit", (.45, .72, .95), emit=1.1), None, 0)
    for a in (-.26, 0, .26): box((.045, .06, .68), (-1.12 + a, 1.0, 1.50), CREAMP(), None, .01)
    for a in (-.33, 0, .33): box((.58, .06, .045), (-1.12, 1.0, 1.50 + a), CREAMP(), None, .01)
    tube([(1.12, .96, .82), (1.12, .84, .82), (1.45, .84, .82), (1.45, .96, .82)], .016, BRASS()); strap([[(1.28, .82, .52), (1.28, .82, .83), (1.28, .87, .83), (1.28, .87, .58)]], .22, mat("vinyl", (.88, .82, .70), .8), None, .02, (1, 0, 0))

def shot_story(D, E):
    da, fl, idea = E["date"], E["flush"], E["idea"]
    bathroom(); PO, W = mat("vinyl", (.90, .87, .80), .22), mat("wood", (.36, .18, .075), .5, scale=3); X, Y = .55, .50
    # town sign, pictograms only: hills, little houses and an oil barrel
    cyl(.035, 2.42, (-.96, .42, 1.21), W, n=16); box((.72, .07, .07), (-.66, .42, 2.36), W, None, .015); lathe([(.12, 0), (.11, .05), (.05, .10)], DARK(), None, (-.96, .42, .01))
    S = empty((-.60, .40, 2.32)); bake(S, loc=lambda t: (-.60, .40, 2.32 + .7 * (1 - smooth(0, da, t))), rot=lambda t: (ring(t - da + .05, .30, 1.7, 1.6), ring(t - da + .05, .12, 1.3, 1.5), 0))
    for x in (-.2, .2): tube([(x, 0, .02), (x, 0, -.14)], .010, BRASS(), S, 8)
    prism(rrect(.62, .36, .05), .04, CREAMP(), S, (0, 0, -.31)); prism(rrect(.57, .31, .04), .05, K_ground(), S, (0, 0, -.31)); prism([(-.27, -.13), (.27, -.13), (.27, -.05), (.14, .01), (.02, -.05), (-.12, .03), (-.27, -.04)], .06, mat("paint", (.30, .45, .18), .5), S, (0, 0, -.31), bevel=.004)
    for x, h in ((-.17, .08), (-.05, .10), (.07, .07)): prism([(-.045, 0), (.045, 0), (.045, h), (0, h + .05), (-.045, h)], .075, CREAMP(), S, (x, 0, -.41), bevel=.004); box((.022, .08, .03), (x, -.001, -.375), BRASS(), S, .002)
    cyl(.042, .11, (.19, -.02, -.36), BRASS(), S, n=20); [cyl(.045, .012, (.19, -.02, -.36 + a), DARK(), S, n=20) for a in (-.03, .03)]
    # toilet, cistern and bowl cut open
    cutaway([(.17, 0), (.16, .05), (.105, .13), (.12, .22), (.21, .34), (.24, .41)], PO, None, (X, Y - .06, .01), wall=.035, open_=130, rim=PO); cyl(.10, .16, (X, Y - .06, .10), PO)
    lathe([(.001, 0), (.15, 0), (.185, .05), (.001, .05)], WATER(), None, (X, Y - .06, .27), n=30); tube([(X + a, Y - .06 + b, .435) for a, b, c in hoop(.225)], .028, W, None, 12)
    cyl(.235, .03, (X, Y + .20, .68), W, None, (1.42, 0, 0), 40); box((.14, .26, .10), (X, Y + .24, .34), PO, None, .03)
    plate(rrect(.66, .46, .06), rrect(.58, .38, .04), .26, PO, None, (X, Y + .30, 1.05), .012); box((.62, .02, .42), (X, Y + .42, 1.05), PO, None, 0)
    box((.70, .30, .04), (X + .10, Y + .36, 1.42), PO, None, .015, (0, -.42, 0)); [tube([(X + a, Y + .40, .84), (X + a, Y + .47, .74)], .022, BRASS()) for a in (-.24, .24)]
    wl = lambda t: 1 - .82 * smooth(fl, fl + .75, t) + .78 * smooth(fl + 1.05, fl + 2.5, t); zs = lambda t: .865 + .30 * wl(t)
    wt = empty((X, Y + .30, .865)); box((.57, .22, .30), (0, 0, .15), WATER(), wt, 0); bake(wt, scale=lambda t: (1, 1, max(.02, wl(t))))
    pv = empty((X + .24, Y + .20, 1.08)); tube([(0, 0, 0), (-.18, 0, .015), (-.30, 0, 0)], .010, BRASS(), pv, 8); ball(.062, (-.32, 0, 0), mat("metal", (.80, .42, .22), .28), pv, n=20); bake(pv, rot=lambda t: (0, math.asin(clamp((zs(t) - 1.08) / .32, -.9, .9)), 0))
    cyl(.025, .30, (X + .24, Y + .30, 1.0), BRASS(), n=16); st = cyl(.055, .035, (X + .02, Y + .24, .885), BRASS(), n=20); bake(st, loc=lambda t: (X + .02, Y + .24, .885 + .10 * smooth(fl - .08, fl + .04, t) * (1 - smooth(fl + .8, fl + .95, t)))); tube([(X + .02, Y + .24, .90), (X + .02, Y + .24, 1.24)], .006, STEEL(), None, 6)
    pipe = [(X + .02, Y + .26, .84), (X + .02, Y + .24, .60), (X, Y + .22, .46), (X, Y + .10, .40)]; tube(pipe, .042, glassy((.75, .88, .92), .30), None, 16); [cyl(.052, .03, (X + .02, Y + .255, z), BRASS(), n=20) for z in (.81, .62)]
    gush = lambda t: smooth(fl, fl + .08, t) * (1 - smooth(fl + .95, fl + 1.3, t)); wb = own("waterbead", (.55, .80, .95), .9, .5, .05)
    beads(dens(pipe, .05), lambda t: 2.4 * t, wb, 26, .026, .012, amount=gush, seed=2)
    beads([(X + lerp(.19, .04, i / 40) * math.cos(i * .47), Y - .06 + lerp(.19, .04, i / 40) * math.sin(i * .47), lerp(.39, .30, i / 40)) for i in range(41)], lambda t: 1.1 * t, wb, 34, .022, .008, amount=lambda t: gush(t - .12), seed=3)
    ch = empty((X + .40, Y + .16, 1.26)); tube([(0, 0, 0), (0, 0, -.44)], .007, BRASS(), ch, 6); capsule(.022, .030, .09, (0, 0, -.46), W, ch); tube([(X + .28, Y + .24, 1.27), (X + .41, Y + .16, 1.27)], .012, BRASS(), None, 8); bake(ch, loc=lambda t: (X + .40, Y + .16, 1.26 - .09 * smooth(fl - .15, fl, t) * (1 - smooth(fl + .2, fl + .45, t))), rot=lambda t: (0, .10 * math.sin(5 * t) * smooth(fl, fl + .3, t), 0))
    # the inventor
    f = person((-.42, .05, 0), (.36, .20, .09), hair=(.20, .13, .08), pants=(.05, .07, .10), shirt=(.80, .74, .62), yaw=.15); cp = mat("vinyl", (.17, .22, .20), .75)
    ball(.335, (0, .035, .475), cp, f.head, (1.02, 1.06, .54), (-.10, 0, 0)); ball(.20, (0, -.27, .455), cp, f.head, (1.15, .85, .14), (.18, 0, 0)); ball(.03, (0, .03, .655), cp, f.head, n=12)
    capsule(.022, .019, .085, (0, 0, -.375), mat("vinyl", (.78, .45, .30), .42), f.arm["L"], n=14); up = lambda t: smooth(idea - .50, idea - .05, t); hear = lambda t: smooth(fl, fl + .25, t)
    f.arms(lambda t: {"L": (-2.75 * up(t) - .15 * math.sin(2 * t) * (1 - up(t)) + ring(t - idea, .15, 3, 4), lerp(.22, .34, up(t))), "R": (-.45 * hear(t) - .10 * math.sin(3 * t), .25)})
    bake(f.root, rot=lambda t: (0, 0, .15 + .55 * hear(t) - .45 * up(t))); bake(f.head, rot=lambda t: (-.14 * up(t) - .10 * smooth(.1, .5, t) * (1 - smooth(1.6, 2.2, t)), .05 * math.sin(1.9 * t), -.45 * smooth(.05, .4, t) * (1 - smooth(1.5, 2.1, t)) + .35 * hear(t) * (1 - .3 * up(t))))
    f.blink([1.0, 2.3, 3.9, 5.9], lambda t: 1 + .18 * smooth(fl, fl + .1, t) * (1 - smooth(fl + .6, fl + .9, t)) + .22 * up(t)); f.brow(lambda t: (.035 * hear(t) + .02 * up(t), -.12)); bake(f.body, loc=lambda t: (0, 0, .5 + .010 * math.sin(4 * t) + .05 * math.exp(-((t - idea) / .12) ** 2)))
    # thought bubble: the float idea, a barrel that shuts its own tap
    idea_bubble(idea)
    area((-2.4, -4.2, 3.2), (0, .2, .9), 480, (1, .82, .60), 1.6); area((2.8, -3.6, 2.2), (.2, .2, 1.), 230, (.68, .82, 1), 1.6); area((-.9, .7, 2.5), (0, .3, .8), 45, (1, .80, .52), .6)
    dust((0, -.6, 1.2), (1, .4, .9), 18, size=.005)
    # wide enough for the raised finger and the pop, then straight in on the bubble
    cam([(0, (.55, -3.0, 1.75)), (1.7, (.10, -3.15, 1.60)), (fl - .05, (1.05, -2.70, 1.35)), (fl + 1.2, (.75, -2.55, 1.20)), (idea - .1, (-.10, -4.05, 1.60)), (idea + .58, (.36, -3.45, 2.32)), (D, (.62, -3.28, 2.38))],
        [(0, (-.52, .1, 1.40)), (1.7, (-.46, .1, 1.22)), (fl - .05, (.36, .4, .74)), (fl + 1.2, (.40, .4, .70)), (idea - .1, (.08, .1, 1.35)), (idea + .58, (.53, 0, 2.20)), (D, (.53, 0, 2.20))], 45, 4., lambda t: vlerp((0, .15, 1.), (.53, -.15, 2.35), smooth(idea, idea + .5, t)))

def K_ground(): return mat("paint", (.10, .34, .42), .5)

def shot_close(D, E):
    sp_, dv = E["stop"], E["dive"]; go, cut = dv + .32, dv + .82; bt = sp_ + 1.49
    station(True); world((.45, .36, .28), .75, (.40, .44, .48))
    mv = empty((0, 0, 0)); bake(mv, loc=lambda t: (lerp(-.10, 0, smooth(0, sp_ * .6, t)), 0, .16 * (1 - smooth(sp_ * .35, sp_, t)) + abs(ring(t - sp_, .018, 5, 8))))
    toy_nozzle((1.75, -.05, .50), mv, True); tube([(1.30, -.07, .965), (1.20, -.09, .85), (1.26, -.10, .34), (1.45, -.14, .20), (1.92, -.12, .25), (2.03, .0, .70), (1.99, .10, 1.05)], .028, RUBBER(), mv, 14)
    # the driver hangs up, screws the cap on, then steps forward and shows the coins that were not spent
    h = person((1.10, .22, 0), yaw=1.2, **HERO); q = lambda t: smooth(sp_ + .25, sp_ + 1.0, t); b = lambda t: smooth(bt, bt + .55, t)
    tw = lambda t: smooth(sp_ + .88, sp_ + 1.02, t) * (1 - smooth(bt - .08, bt + .05, t)); look = lambda t: smooth(bt + .2, bt + .6, t) * (1 - smooth(dv - .35, dv - .05, t))
    bake(h.root, loc=lambda t: (lerp(lerp(1.10, 1.01, q(t)), .93, b(t)), lerp(.22, -.35, b(t)), .015 * math.sin(math.pi * q(t)) + .025 * abs(math.sin(2 * math.pi * b(t)))), rot=lambda t: (0, 0, lerp(lerp(1.2, -1.15, q(t)), .10, b(t))))
    ra = lambda t: (lerp(-1.2, -.85, b(t)), lerp(.28, 1.1, b(t)))
    h.arms(lambda t: {"L": (lerp(lerp(lerp(-1.65, -1.2, smooth(.1, sp_, t)), -1.35, q(t)) + .5 * math.sin(math.pi * q(t)), -.15, b(t)), lerp(.10 + .16 * tw(t) * math.sin(13 * t), .28, b(t))), "R": ra(t)})
    bake(h.head, rot=lambda t: (.12 * tw(t) + .16 * look(t), .04 * math.sin(2.2 * t), .35 * smooth(0, .3, t) * (1 - q(t)) + .45 * math.sin(math.pi * q(t)) + .42 * look(t)))
    h.blink([.75, 1.9, 3.25]); h.brow(lambda t: (.02 * q(t) + .015 * b(t), -.08)); bake(h.body, loc=lambda t: (0, 0, .5 + .006 * math.sin(4 * t)))
    coin_palm(h, ra, bt, bt + .68)
    l0 = area((1.0, -2.3, 1.8), (1.35, -.55, .82), 0, (1, .90, .72), .4); bake_energy(l0, lambda t: 16 * b(t))
    cap = empty((.36, FY, .83)); lathe([(.001, 0), (.092, 0), (.098, .012), (.098, .045), (.085, .055), (.001, .055)], RUBBER(), cap, n=28); box((.13, .028, .035), (0, 0, .068), STEEL(), cap, .010); [box((.010, .012, .042), (.098 * math.cos(i * .524), .098 * math.sin(i * .524), .026), DARK(), cap, .002, (0, 0, i * .524)) for i in range(12)]
    c0, c1 = sp_ + .85, bt; bake(cap, loc=keyed((sp_ + .45, (.36, FY, .800)), (sp_ + .68, (.45, FY, .90)), (c0, (FX, FY, .86)), (c1, (FX, FY, .806))), rot=lambda t: (0, 0, -7.5 * smooth(c0, c1, t)))
    dust((1, -.8, 1), (1, .4, .8), 14, col=(1, .80, .50))
    # the dive lands in the macro set of the first shot, so the loop closes on the opening frame
    M = 40.; O = empty((M, 0, 0)); bay(O, beyond=(.36, .26, .17)); rear_quarter(O); par = mount(O); nozzle(par, inner=False); tip_glow(par); covers(par); filler_clear(lambda t: -1.45, lambda t: 1., O); hook_lights(M, 1.4)
    l = point((M - .10, -.62, .14), 0, (1, .16, .05), .05); bake_energy(l, lambda t: 6 + 3 * math.sin(7 * (t - cut)))
    gl = mat("emit", (1, .85, .55), emit=2.); ping(par, (-1.378, -.27, -1.752), .12, .46, cut + .05, gl, .55); ping(par, (-1.378, -.27, -1.752), .12, .40, cut + .28, gl, .55)
    # the camera rests during the coin beat, then dives past the driver to the filler
    La = keyed((0, (.65, -4.05, 1.35)), (sp_ + .9, (1.02, -3.75, 1.20)), (bt, (.95, -3.60, 1.22)), (bt + .6, (1.03, -3.02, 1.38)), (go, (1.05, -2.99, 1.38)), (cut, (.36, -.44, 1.12)))
    Ta = keyed((0, (1.18, .1, .60)), (sp_ + .9, (1.10, .1, .58)), (bt, (.98, .1, .60)), (bt + .6, (1.10, -.5, .78)), (go, (1.10, -.5, .78)), (cut, (FX, FY, .78)))
    Lb = keyed((cut, (M - .35, -5.4, .75)), (cut + .32, (M - .97, -8.85, 1.46)), (D, (M - 1.0, -9.1, 1.5))); Tb = keyed((cut, (M + .45, 0, .10)), (cut + .32, (M + 1.09, 0, .15)), (D, (M + 1.12, 0, .15)))
    camera(lambda t: La(t) if t < cut else Lb(t), lambda t: Ta(t) if t < cut else Tb(t), 45, 4., shake=.003)

def SURF(): return own("fuelsurf", (1, .56, .07), .62, .50, .35)

def NECKB(): return own("neckback", (1, .44, .02), .88, .34, .5)

def NECKF(): return own("neckfront", (1, .46, .02), .27, .45, .5)

def REDGLOW(): return own("safeglow", VERMILION, 1, .45, .4)

def tip_glow(par):
    """Self-lit vermilion collar on the sensing hole, so it keeps its colour under fuel and at a distance."""
    e = empty((-1.402, 0, -1.890), par, (0, math.radians(10), 0))
    lathe([(.047, 0), (.088, 0), (.096, .022), (.082, .041), (.052, .041)], REDGLOW(), e, (0, -.212, .14), (HALF, 0, 0), n=36)
    cyl(.050, .02, (0, -.248, .14), mat("vinyl", (.004, .004, .005), .6), e, (HALF, 0, 0), 28)
    return e

def filler_clear(lvl, on, O=None):
    """Filler neck and tank in section without any glass in front: clear amber fuel, deep at the back and thin in front of the spout."""
    TK, AM = mat("metal", (.50, .55, .58), .35), own("tankfuel", (1, .48, .03), .55, .34, .35)
    cutaway([(.40, -.86), (.40, .52), (.50, .66), (.54, .72)], TK, O, wall=.045, open_=180, n=48)
    for z in (-.62, -.30, .30): cutaway([(.435, z), (.435, z + .05)], BRASS(), O, wall=.035, open_=180, n=36)
    T = [(-.38, -.84), (-1.86, -.84), (-2.08, -.92), (-2.16, -1.14), (-2.16, -2.62), (-2.08, -2.86), (-1.86, -2.95)]
    strap([p3(T + [(-x, z) for x, z in T[::-1]], .45)], .92, TK, O, .075)
    prism(rrect(4.3, 2.1, .28), .06, mat("metal", (.30, .36, .39), .5), O, (0, .93, -1.89))
    for sg in (-1, 1):
        box((.05, .62, 1.0), (sg * 1.15, .55, -2.42), STEEL(), O, .01); box((.16, .62, .04), (sg * 1.15, .55, -1.91), STEEL(), O, .01)
        cyl(.05, .84, (sg * .72, .46, -2.88), BRASS(), O, (HALF, 0, 0), 14)
    bolts([(sg * x, -.84) for sg in (-1, 1) for x in (.55, .85, 1.15, 1.45, 1.75)], -.03, .03, O)
    # fuel in the tank
    top = lambda t: min(lvl(t), -.87)
    E1 = empty((0, 0, -2.91), O); box((4.22, .82, 1), (0, .46, .5), AM, E1, 0); bake(E1, scale=lambda t: (1, 1, max(.01, top(t) + 2.91)))
    s1 = box((4.22, .86, .022), (0, .45, 0), SURF(), O, 0); bake(s1, loc=lambda t: (0, .45, top(t) + .006 * math.sin(9 * t)))
    # fuel in the neck: a deep amber half behind the spout, a thin clear film in front of it
    E2 = empty((0, 0, -.87), O)
    cutaway([(.345, 0), (.345, 1)], NECKB(), E2, wall=.02, open_=180, n=36, rim=NECKB())
    lathe([(.001, 0), (.343, 0), (.343, 1), (.001, 1)], NECKF(), E2, n=40)
    bake(E2, scale=lambda t: (1, 1, max(.001, lvl(t) + .87)))
    s3 = lathe([(.001, 0), (.345, 0), (.349, .010), (.345, .020), (.001, .020)], SURF(), O, n=40)
    bake(s3, loc=lambda t: (0, 0, lvl(t)), rot=lambda t: (.03 * math.sin(8 * t), .03 * math.cos(7 * t), 0), scale=lambda t: (1, 1, 1) if lvl(t) > -.86 else (0, 0, 0))
    rim = tube(hoop(.346), .008, own("meniscus", (1, .70, .18), 1, .8, .4), O, 8); rim.visible_shadow = False
    bake(rim, loc=lambda t: (0, 0, lvl(t) + .014), rot=lambda t: (.03 * math.sin(8 * t), .03 * math.cos(7 * t), 0), scale=lambda t: (1, 1, 1) if lvl(t) > -.86 else (0, 0, 0))
    # falling stream
    st = lathe([(.10, 0), (.115, -.3), (.13, -.7), (.16, -1)], AM, O, n=24); core = lathe([(.05, 0), (.045, -.5), (.07, -1)], SURF(), O, n=16)
    for o in (st, core): bake(o, scale=lambda t: (lambda k: (k * (1 + .07 * math.sin(40 * t)), k, max(.001, -lvl(t) * k)))(on(t) if lvl(t) < 0 else 0.))
    for i in range(3):
        r = tube(hoop(1.), .035, SURF(), O, 8); r.visible_shadow = False
        def grow(t, i=i): k = (t * 1.3 + i / 3) % 1; q = lerp(.12, .325, k) * on(t); return (q, q, q * (1 - k))
        bake(r, loc=lambda t: (0, 0, lvl(t) + .02), scale=grow)
    for i in range(10):
        a, q = i * 2.4, .12 + .014 * i
        b = ball(.022 + .004 * (i % 4), (0, 0, 0), SURF(), O, n=10); b.visible_shadow = False
        bake(b, loc=lambda t, a=a, q=q, i=i: (q * math.cos(a + t), q * math.sin(a + t), lvl(t) + .03 * abs(math.sin(9 * t + i))), scale=lambda t: (on(t),) * 3)

def rear_quarter(O=None):
    """Outer skin of the car's rear fender with its wheel, cut away at the filler neck: says 'car' at first glance."""
    P, S, wx, wz = CARP(), STEEL(), 2.70, -2.25
    arc = [(wx + 1.5 * math.cos(math.radians(a)), wz + 1.5 * math.sin(math.radians(a))) for a in [189.6 - i * 199.2 / 28 for i in range(29)]]
    prism([(1.02, -2.5)] + arc + [(4.5, -2.5), (4.5, .64), (1.10, .64), (1.02, .56)], .10, P, O, (0, -.12, 0), bevel=.02)
    cyl(.085, 3.4, (2.76, -.07, .665), P, O, (0, HALF, 0), 24)
    box((.045, .15, 3.06), (1.005, -.12, -.97), CREAMP(), O, .012)                # cut edge of the body
    tube(p3(arc, -.185), .045, S, O, 12)
    box((3.4, .035, .06), (2.78, -.185, .22), S, O, .012); box((3.4, .025, .03), (2.78, -.18, .10), CREAMP(), O, .008)
    ball(.10, (1.36, -.17, -.22), mat("emit", (1, .55, .12), emit=1.3), O, (1.5, .5, .8), n=20); tube([(a * 1.55 + 1.36, -.18, c * .9 - .22) for a, b, c in circle(.11)], .016, S, O, 8)
    bolts([(1.09, z) for z in (.40, -.55, -1.10, -2.38)], -.18, .028, O)
    disc(1.52, .03, mat("vinyl", (.02, .03, .035), .6), O, (wx, -.04, wz))
    w = (HALF, 0, 0)
    lathe([(.88, -.30), (1.27, -.28), (1.35, -.12), (1.35, .10), (1.27, .22), (.88, .26)], RUBBER(), O, (wx, -.36, wz), w, n=56)
    ww = tube(circle(1.05, 0, 48), .032, CREAMP(), O, 10); ww.location = (wx, -.615, wz)
    lathe([(.001, 0), (.86, 0), (.88, .08), (.66, .16), (.32, .22), (.001, .26)], S, O, (wx, -.58, wz), w, n=48)
    lathe([(.001, 0), (.20, 0), (.21, .04), (.14, .10), (.001, .12)], BRASS(), O, (wx, -.80, wz), w, n=32)
    bolts([(wx + .47 * math.cos(i * 1.257 + .3), wz + .47 * math.sin(i * 1.257 + .3)) for i in range(5)], -.79, .055, O)
    box((14, .2, 3), (0, 4.22, 6.7), mat("concrete", (.36, .26, .17), .85, scale=2), O, 0)

def hook_lights(x=0., e=1.6):
    """Light for the wide macro set of the first and the last picture."""
    three_lights((x + .5, 0, .8), e, 1.4)
    area((x - 2.2, -4.2, -1.8), (x, 0, -1.5), 170, (1, .80, .55), 1.4); area((x + 1.8, -4.6, 3.8), (x + 1.3, 0, 2.2), 210, (1, .92, .82), 1.2)
    area((x + 3.6, -4.6, .2), (x + 2.6, 0, -1.7), 150, (1, .88, .72), 1.2); area((x + .6, 1.9, 3.4), (x + .6, 4.1, 2.2), 150, (1, .72, .42), 1.6)

def idea_bubble(idea, at=(.55, 0, 2.40)):
    """Large thought bubble: a barrel fills, the float rides up with the fuel and its rod turns the flap shut."""
    W, BW = mat("wood", (.36, .18, .075), .5, scale=3), mat("wood", (.46, .24, .10), .5, scale=4)
    pop = lambda t: max(.001, smooth(idea - .14, idea + .10, t) + ring(t - idea - .08, .10, 3, 7)); B = empty(at); bake(B, scale=lambda t: (pop(t),) * 3); cl = mat("vinyl", (.52, .64, .72), .7)
    for x, z, r in ((0, 0, .62), (-.36, .38, .42), (.36, .38, .42), (-.38, -.32, .42), (.38, -.32, .42), (0, .55, .42), (0, -.50, .42), (.46, .02, .34), (-.46, .02, .34)): ball(r, (x, .62, z), cl, B, (1, .30, 1), n=30)
    for i, (x, z, r) in enumerate(((-.25, 1.62, .045), (-.13, 1.75, .070))): b = ball(r, (x, .05, z), cl, n=18); bake(b, scale=lambda t, i=i: (max(.001, smooth(idea - .35 + .1 * i, idea - .22 + .1 * i, t)),) * 3)
    # linkage: the lever on the flap (length L) and the float rod (length R) stay joined
    L, R, Z = .40, .74, .42
    rise = lambda t: smooth(idea + .45, idea + 1.15, t); th = lambda t: max(0., (1.02 + .03 * math.sin(9 * t)) * (1 - rise(t)))
    ex = lambda t: L * math.cos(th(t)); fz = lambda t: Z - L * math.sin(th(t)) - math.sqrt(R * R - ex(t) ** 2); lv = lambda t: fz(t) - .01
    run = lambda t: 1 - smooth(idea + .88, idea + 1.12, t)
    # barrel in section, on a plinth
    cutaway([(.40, 0), (.425, .20), (.43, .35), (.425, .50), (.40, .70)], BW, B, (0, -.02, -.78), wall=.04, open_=180, n=48, rim=W); cyl(.385, .04, (0, -.02, -.76), BW, B); cyl(.45, .035, (0, -.02, -.797), W, B)
    for z in (.08, .55): cutaway([(.436, z), (.436, z + .055)], BRASS(), B, (0, -.02, -.78), wall=.022, open_=180, n=44)
    fu = empty((0, -.02, -.75), B); cutaway([(.372, 0), (.372, 1)], NECKB(), fu, wall=.02, open_=180, n=36, rim=NECKB()); lathe([(.001, 0), (.370, 0), (.370, 1), (.001, 1)], NECKF(), fu, n=40)
    bake(fu, scale=lambda t: (1, 1, max(.02, lv(t) + .75)))
    sf = lathe([(.001, 0), (.371, 0), (.374, .008), (.371, .016), (.001, .016)], SURF(), B, n=40); bake(sf, loc=lambda t: (0, -.02, lv(t)))
    # supply pipe in section, fuel standing above the flap
    halfpipe([(0, .80), (0, .12)], .15, BRASS(), .03, B, -.02, n=28); cyl(.20, .06, (0, -.02, .80), BRASS(), B); cyl(.13, .08, (0, -.02, .86), STEEL(), B, n=6)
    for z in (.12, .60): cutaway([(.185, z), (.185, z + .05)], STEEL(), B, (0, -.02, 0), wall=.035, open_=180, n=32)
    cyl(.113, .32, (0, -.02, .61), NECKB(), B)
    st = empty((0, -.02, .41), B); lathe([(.095, 0), (.075, -.35), (.10, -1)], NECKB(), st, n=24); bake(st, scale=lambda t: (run(t), run(t), max(.001, .41 - lv(t))))
    beads([(0, -.13, .36), (0, -.13, -.62)], lambda t: 1.8 * t, FBEAD(), 14, .026, .012, B, amount=run, gate=lambda t, u: .36 - .98 * u > lv(t), seed=5)
    # flap with its lever
    pv = empty((0, -.02, Z), B); cyl(.112, .034, (0, 0, 0), STEEL(), pv, n=32); cyl(.016, .34, (0, -.08, 0), BRASS(), pv, (HALF, 0, 0), 12); box((L, .024, .036), (L / 2, -.18, 0), BRASS(), pv, .006); cyl(.034, .034, (0, -.20, 0), STEEL(), pv, (HALF, 0, 0), 6)
    bake(pv, rot=lambda t: (0, th(t), 0))
    # butterfly float, half out of the fuel
    G = empty((0, -.20, -.63), B)
    for sg in (-1, 1): ball(.14, (sg * .14, 0, .02), REDGLOW(), G, (1.1, .75, .62), (0, sg * -.22, 0), 26)
    ball(.060, (0, 0, .03), BRASS(), G, n=18); bake(G, loc=lambda t: (0, -.20, fz(t)))
    rd = empty((0, -.20, -.63), B); cyl(.014, R, (0, 0, R / 2), BRASS(), rd, n=12); ball(.030, (0, 0, R), STEEL(), rd, n=14)
    bake(rd, loc=lambda t: (0, -.20, fz(t)), rot=lambda t: (0, math.asin(clamp(ex(t) / R, -1, 1)), 0))
    ping(B, (0, -.30, Z), .14, .32, idea + 1.12, mat("emit", (1, .55, .12), emit=1.8), .4)
    # idea tag with a little butterfly float
    tg = empty((-.50, -.05, .44), B); tg.scale = (1.7, 1.7, 1.7); tube([(0, 0, .10), (.02, 0, -.10)], .005, W, tg, 6); prism([(-.13, -.055), (.13, -.055), (.13, .055), (-.10, .055), (-.15, 0)], .016, CREAMP(), tg, (.02, 0, -.15), bevel=.004)
    for sg in (-1, 1): ball(.024, (.02 + sg * .026, -.010, -.15), BRASS(), tg, (1.1, .4, .6), n=12)
    bake(tg, rot=lambda t: (0, .10 * math.sin(4 * t), 0))
    l = area((.1, -2.8, 3.5), (at[0], 0, at[2]), 0, (1, .94, .84), .8); bake_energy(l, lambda t: 25 + 70 * smooth(idea - .2, idea + .2, t))

def coin_palm(h, ra, t0, toss):
    """Open palm at the end of the figure's R arm with four big coins facing the lens. ra(t) = (pitch, outward) of that arm."""
    SK, GD = mat("vinyl", (.78, .45, .30), .42), own("coinface", (1, .60, .08), 1, .18, .32)
    def hand(t):
        p, o = ra(t)
        return (.225 + .335 * math.cos(p) * math.sin(o), .335 * math.sin(p), .4 - .335 * math.cos(p) * math.cos(o))
    P = empty((0, 0, 0), h.body); bake(P, loc=hand, rot=lambda t: (-.85, 0, 0), scale=lambda t: (max(.001, smooth(t0 + .05, t0 + .35, t)),) * 3)
    ball(.095, (0, -.045, 0), SK, P, (1.05, .36, 1), n=30)
    for i in range(4): capsule(.023, .019, .050, (-.057 + .038 * i, -.050, -.074), SK, P, (-.65, 0, 0), 14)      # fingers curl up and keep the coins in
    capsule(.025, .020, .052, (.082, -.050, .012), SK, P, (-.3, -1.05, 0), 14)
    for i, (x, y, z) in enumerate(((-.046, -.086, .010), (.046, -.087, .014), (.0, -.100, -.036), (.003, -.101, .053))):
        C = empty((x, y, z), P)
        cyl(.044, .013, (0, 0, 0), BRASS(), C, (HALF, 0, 0), 36); cyl(.033, .005, (0, -.0075, 0), GD, C, (HALF, 0, 0), 32); cyl(.012, .004, (0, -.0110, 0), BRASS(), C, (HALF, 0, 0), 5)
        if i == 3:                                                        # one coin is tossed and caught again
            def hop(t): u = clamp((t - toss) / .45); return .13 * 4 * u * (1 - u)
            bake(C, loc=lambda t, x=x, y=y, z=z: (x, y - .751 * hop(t), z + .660 * hop(t)), rot=lambda t: (-2 * math.pi * smooth(toss, toss + .45, t), 0, 0))
    return P

def grip_out():
    """Slim pistol-grip outline of the nozzle: rounded valve body in front, tapering to the hose. Nozzle local XZ."""
    p = [(-.66, 0), (-.66, -.24), (-.46, -.31), (-.06, -.34), (.04, -.47), (.42, -.47), (.54, -.34), (.98, -.31), (1.35, -.10), (1.78, .02), (1.78, .46), (1.42, .52),
         (1.10, .60), (1.02, .79), (.80, .89), (-.05, .89), (-.38, .80), (-.56, .62), (-.66, .26), (-.66, 0)]
    return fillet(p, .10, 3)[:-1]

def PIPE(): return own("spoutsatin", (.34, .37, .40), 1, 0, .32)

def grip_skin(par, t0=None):
    """Closed outside of the slim nozzle with one smooth bent spout. With t0 it disappears at that moment."""
    m, w = COVER(), (HALF, 0, 0)
    L = [prism(grip_out(), .68, m, par, (0, .07, 0), bevel=.025)]
    # rubber grip on the handle
    L.append(prism([(1.08, -.15), (1.36, .0), (1.70, .09), (1.70, .38), (1.38, .43), (1.08, .46)], .06, RUBBER(), par, (0, -.28, 0), bevel=.015))
    for i in range(6): L.append(box((.035, .04, lerp(.40, .20, i / 5)), (1.16 + i * .094, -.31, lerp(.17, .235, i / 5)), CAST(), par, .012))
    # round brass cover over the disc chamber
    L.append(cyl(.29, .06, (.14, -.28, .44), BRASS(), par, w, 48)); L.append(cyl(.225, .05, (.14, -.31, .44), m, par, w, 48)); L.append(cyl(.06, .05, (.14, -.34, .44), BRASS(), par, w, 6))
    for i in range(6): L.append(cyl(.022, .03, (.14 + .257 * math.cos(i * 1.047), -.32, .44 + .257 * math.sin(i * 1.047)), STEEL(), par, w, 6))
    for x, z in ((-.50, -.17), (-.46, .56), (.90, -.18), (.88, .68), (.22, -.38)): L.append(cyl(.035, .04, (x, -.28, z), BRASS(), par, w, 12))
    L.append(cyl(.265, .15, (-.67, 0, 0), BRASS(), par, (0, HALF, 0), 40))
    L.append(tube(dens(p3(sp(0, 1.28), 0), .03), .205, PIPE(), par, 32))
    if t0 is not None:
        for o in L: show_from(o, 0, t0)
    return L

def grip_frame(par, hose=True):
    """Everything outside the slim housing: tip, thick pale guard and lever, vermilion latch, hose nut and hose."""
    w, PALE = (HALF, 0, 0), mat("paint", (.80, .80, .76), .4)
    tip_ferrule(par)
    tube(p3(fillet([(-.10, -.26), (-.10, -.80), (.06, -.94), (1.62, -.94), (1.80, -.78), (1.80, -.28), (1.54, .02)], .14), .14), .072, CREAMP(), par, 16)
    LV = empty((1.78, .06, -.5725), par)
    prism([(-1.36, -.07), (-.60, -.10), (-.15, -.08), (.09, -.08), (.11, .06), (-.10, .09), (-.65, .085), (-1.36, .07)], .18, PALE, LV, bevel=.02)
    box((.66, .21, .055), (-.56, 0, -.105), RUBBER(), LV, .02)
    cyl(.05, .36, (-1.30, -.06, 0), BRASS(), LV, w, 20); cyl(.065, .30, (0, .02, 0), BRASS(), LV, w, 20); cyl(.03, .33, (0, .02, 0), DARK(), LV, w, 6)
    box((.17, .10, .20), (.28, .02, -.39), STEEL(), par, .02)
    A = empty((.28, -.10, -.435), par); A.scale = (1, 1, .75); prism(LATCH, .10, SAFE(), A, bevel=.012)
    cyl(.045, .15, (0, 0, 0), BRASS(), A, w, 20); cyl(.02, .17, (0, 0, 0), DARK(), A, w, 6)
    cyl(.23, .16, (1.84, .13, .24), STEEL(), par, (0, HALF, 0), 32); cyl(.25, .09, (1.95, .13, .24), BRASS(), par, (0, HALF, 0), 6)
    if hose:
        tube([(1.96, .13, .24), (2.45, .13, .25), (2.95, .2, .0), (3.25, .3, -.9), (3.4, .4, -2.3)], .165, RUBBER(), par, 20)
        for i in range(3): cyl(.185, .03, (2.05 + i * .07, .13, .242), DARK(), par, (0, HALF, 0), 24)

def grip_inside(par):
    """The slim nozzle in section: spout with sensing tube, throat, main valve, disc chamber. Parts under H are 25% flatter than in the big section shots."""
    H = empty((0, 0, 0), par); H.scale = (1, 1, .75)
    prism(grip_out(), .06, mat("paint", (.60, .53, .40), .5), par, (0, .36, 0))
    low = [(-.6, -.32), (-.45, -.40), (.95, -.40), (1.33, -.12), (1.74, .05), (1.74, .17), (1.0, .17), (1.0, -.17), (.1, -.17), (-.14, -.06), (-.24, -.06), (-.4, -.16), (-.6, -.17)]
    ur = [(1.0, .47), (1.74, .47), (1.74, .57), (1.40, .64), (1.0, .66)]
    for poly in (UP, low, ur): prism(poly, .34, CAST(), H, (0, .16, 0), bevel=.012)
    V1 = [(-.4, .16), (-.24, .06), (-.14, .06), (.1, .17), (.1, .235), (-.4, .235)]
    prism(V1, .36, BRASS(), H, (0, .15, 0), bevel=.008); prism([(x, -z) for x, z in V1[::-1]], .36, BRASS(), H, (0, .15, 0), bevel=.008)
    bolts([(-.52, .32), (.40, .38), (-.50, -.23), (.56, -.24), (.92, -.23), (1.62, .39), (1.60, .08), (.40, .20)], -.02, .030, par)
    prism(FL1, .22, FUEL(), H, (0, .19, 0), bevel=0); prism([(.5, .17), (1.76, .17), (1.76, .47), (1.0, .47), (1.0, .62), (.5, .62)], .22, FUEL(), H, (0, .19, 0), bevel=0)
    # spout, fuel column and the vermilion sensing tube, at full size
    cutaway([(.27, -.10), (.27, .05)], BRASS(), par, (-.64, 0, 0), (0, HALF, 0), wall=.06, open_=180, n=24)
    halfpipe(sp(0, 1.25), .20, SPOUT(), .035, par, 0, BRASS(), 28)
    tube(dens(p3(sp(0, 1.45), .06), .03), .125, FUEL(), par, 16)
    red = sp(.06, 1.28)[::-1] + fillet([(-.6, .06), (-.5, .10), (-.42, .20), (-.42, .675), (-.24, .675)], .07)[1:]
    halfpipe(red, .056, SAFE(), .014, par, -.08, SAFE(), 14)
    halfpipe(fillet([(-.42, .28), (-.19, .28), (-.19, .04)], .06), .040, BRASS(), .012, par, -.08, BRASS(), 12)
    cutaway([(.075, -.04), (.075, .04)], BRASS(), H, (-.27, -.05, .90), (0, HALF, 0), wall=.022, open_=180, n=16)
    # main valve with its fat spring
    cutaway([(.26, .08), (.26, .18)], STEEL(), H, (.75, 0, 0), wall=.07, open_=180, n=30)
    V = empty((.75, -.03, .38), H)
    lathe([(.001, 0), (.21, 0), (.222, .015), (.222, .06), (.09, .075), (.07, .13), (.001, .13)], BRASS(), V, n=44); cyl(.205, .022, (0, 0, -.010), RUBBER(), V)
    cyl(.028, 1.08, (0, 0, -.54), SPOUT(), V, n=16)
    Q = spring(.145, .71, 6, mat("metal", (.72, .74, .76), .22), .032, H, (.75, -.03, .46)); Q.scale = (1, 1, .732)
    cutaway([(.25, 0), (.25, .34), (.17, .42)], BRASS(), H, (.75, 0, .60), wall=.04, open_=180, n=30, rim=STEEL())
    cyl(.17, .05, (.75, 0, 1.005), STEEL(), H); cyl(.10, .09, (.75, 0, 1.07), BRASS(), H, n=6)
    # suction chamber with the round cream disc
    cutaway([(.38, 0), (.38, .30), (.30, .42), (.12, .48)], STEEL(), H, (.1, 0, .60), wall=.035, open_=180, n=40)
    box((.80, .36, .045), (.1, .18, .625), STEEL(), H, .01); cyl(.13, .05, (.1, .02, 1.085), BRASS(), H); cyl(.06, .05, (.1, .02, 1.125), BRASS(), H, n=6)
    for z in (.10, .155): cutaway([(.415, z), (.415, z + .045)], BRASS(), H, (.1, 0, .60), wall=.055, open_=180, n=36)
    cream = mat("vinyl", (.86, .74, .54), .5)
    X = [.345 * (i / 6 - 1) for i in range(13)]
    strap([[(.1 + x, -.02, .74 + .03 * (1 - (x / .345) ** 2)) for x in X]], .06, cream, H, .04)
    W = empty((.1, -.05, .765), H)
    lathe([(.001, .012), (.10, .012), (.105, .03), (.05, .045), (.001, .045)], SPOUT(), W, n=28); lathe([(.001, -.045), (.09, -.045), (.10, -.02), (.001, -.018)], SPOUT(), W, n=28)
    cyl(.020, 1.27, (0, -.05, -.665), SPOUT(), W, n=14); ball(.032, (0, -.05, -1.285), BRASS(), W, n=14)
    spring(.065, .27, 5, BRASS(), .013, H, (.1, -.05, .80))
    # fuel racing through the throat and down the spout
    up = dens([(2.0, .06, .24), (1.02, .06, .24), (.965, .04, .20)], .1)
    dn = dens(p3(fillet([(.965, .20), (.90, .15), (.86, .045), (.72, -.03), (.4, 0), (-.6, 0)], .08), .05) + p3(sp(0, 1.55)[1:], .02), .05)
    beads(up, lambda t: 1.65 * t, FBEAD(), 13, .026, .035, par, seed=4)
    beads(dn, lambda t: .75 * t, FBEAD(), 30, .028, .042, par, slow=gap, seed=5)

def car_open():
    """The same car with its filler open: a wide brass ring on the fender and nothing standing behind the spout."""
    P, S = CARP(), STEEL()
    prism([(-2.9, .25), (.68, .25), (.78, .40), (.76, .66), (.68, .76), (.30, .80), (-.05, .82), (-.35, 1.28), (-.55, 1.36), (-1.45, 1.36), (-1.65, 1.28), (-2.0, .86), (-2.85, .75), (-2.98, .5)], 1.0, P, None, (0, .70, 0), bevel=.05)
    G = mat("paint", (.10, .20, .27), .12)
    for w in ([(-.95, .88), (-.17, .88), (-.43, 1.24), (-.95, 1.28)], [(-1.88, .88), (-1.03, .88), (-1.03, 1.28), (-1.52, 1.25)]):
        prism(w, .03, G, None, (0, .195, 0)); tube(p3(w + [w[0]], .185), .014, S, None, 8)
    for x in (.10, -2.25):
        disc(.33, .03, mat("vinyl", (.02, .03, .035), .6), None, (x, .195, .30)); w = (HALF, 0, 0)
        lathe([(.18, -.09), (.26, -.08), (.275, -.03), (.275, .03), (.26, .08), (.18, .09)], RUBBER(), None, (x, .17, .275), w); lathe([(.001, 0), (.17, 0), (.175, .02), (.13, .035), (.06, .05), (.001, .055)], S, None, (x, .085, .275), w)
        bolts([(x + .10 * math.cos(i * 1.257), .275 + .10 * math.sin(i * 1.257)) for i in range(5)], .045, .014)
    box((2.0, .02, .035), (-1.05, .19, .60), S, None, .008); box((.012, .02, .55), (-.12, .195, .58), DARK(), None, 0); box((.012, .02, .60), (-1.0, .195, .60), DARK(), None, 0)
    box((.16, .04, .035), (-.32, .175, .74), S, None, .012); box((.10, 1.06, .11), (.80, .70, .36), S, None, .04)
    for y in (.30, 1.10): ball(.06, (.755, y, .57), mat("emit", (1, .55, .12), emit=1.2), None, (.5, 1, 1.4), n=16)
    # brass filler ring with a dark mouth
    lathe([(.074, 0), (.128, 0), (.132, .022), (.118, .048), (.084, .052), (.074, .040)], BRASS(), None, (FX, FY, .766), n=40)
    cyl(.076, .012, (FX, FY, .794), mat("vinyl", (.01, .01, .012), .6), n=32)
    # the fuel cap lies on the deck, well away from the spout
    lathe([(.001, 0), (.070, 0), (.075, .010), (.075, .036), (.064, .045), (.001, .045)], RUBBER(), None, (.24, .62, .803), n=28); box((.10, .022, .028), (.24, .62, .858), S, None, .008, (0, 0, .5))

def forecourt():
    """Daytime station for the driver shot: the cream shop stands behind the nozzle so its silhouette is clear."""
    sky, low = (.20, .46, .78), (.55, .74, .88)
    world(low, .8, sky); box((34, .1, 9), (0, 13, 8.2), mat("emit", sky, emit=.75), None, 0); box((34, .1, 6), (0, 12.8, 1.0), mat("emit", low, emit=.75), None, 0)
    jo = mat("concrete", (.20, .18, .16), .9)
    box((26, 24, .2), (0, 1, -.1), mat("concrete", (.42, .38, .33), .85, scale=3), None, 0)
    for i in range(6): box((.025, 7, .006), (-3 + i * 1.2, -.8, .003), jo, None, 0)
    box((9, .025, .006), (0, -.95, .003), jo, None, 0); box((26, .6, .14), (0, 3.3, .07), mat("concrete", (.62, .56, .46), .8), None, .03)
    gr = mat("vinyl", (.16, .32, .12), .8)
    for x, r in ((-6, 3.2), (-1.5, 2.6), (3.5, 3.4), (8, 3)): ball(r, (x, 11, -.4), gr, None, (1.5, .4, .75))
    W, T, X = mat("paint", (.82, .66, .44), .6), CAST(), 2.3               # shop with awning, lit window and door
    box((3.8, 1.6, 2.2), (X, 6, 1.1), W, None, .03); box((4.1, 1.9, .16), (X, 6, 2.26), T, None, .03); box((3.84, .06, .22), (X, 5.18, .13), mat("concrete", (.45, .34, .25), .8), None, .01)
    box((1.5, .05, .95), (X - .75, 5.18, 1.15), mat("emit", (1, .72, .36), emit=1.2), None, 0)
    for a in (-.75, 0, .75): box((.05, .08, 1.0), (X - .75 + a, 5.15, 1.15), CREAMP(), None, .01)
    for a in (-.48, .48): box((1.6, .10, .06), (X - .75, 5.15, 1.15 + a), CREAMP(), None, .01)
    box((.75, .06, 1.6), (X + .95, 5.17, .8), T, None, .02); box((.5, .04, .7), (X + .95, 5.13, 1.1), mat("emit", (1, .75, .42), emit=1.), None, 0); ball(.04, (X + .68, 5.11, .72), BRASS(), n=12)
    for i in range(11): box((.34, .8, .05), (X - 1.73 + i * .346, 4.85, 1.88), CREAMP() if i % 2 else T, None, .01, (.4, 0, 0))
    for x, y, h in ((-.6, 6.4, 1.5), (-2.4, 7, 1.9), (5.4, 6.5, 1.8)):
        cyl(.10, h, (x, y, h / 2), mat("wood", (.24, .12, .05), .6)); [ball(.55 - .08 * j, (x + .3 * math.cos(j * 2.1), y, h + .28 * j), gr, n=20) for j in range(4)]
    for x, z in ((-3, 5.2), (1.2, 4.3), (4, 5.6)): [ball(.55 - .1 * j, (x + .55 * j, 12, z + .1 * (j % 2)), mat("emit", (1, .95, .9), emit=.85), None, (1.5, .4, .6), n=18) for j in range(3)]
    box((6.5, 3.2, .22), (.9, 1.9, 3.0), CREAMP(), None, .04); box((6.54, .06, .10), (.9, .29, 3.0), T, None, .01)
    for x in (2.9, -2.6): cyl(.09, 2.9, (x, 2.2, 1.45), STEEL(), n=24); lathe([(.20, 0), (.18, .1), (.09, .16)], DARK(), None, (x, 2.2, 0))
    car_open(); pump()
    area((-3, -5, 4.6), (.5, 0, .7), 780, (1, .93, .82), 1.8); area((4, -4.2, 2.4), (.7, 0, .7), 330, (.62, .78, 1), 2); area((1.4, 3.2, 2.7), (.5, 0, .9), 170, (1, .78, .5), 1.2)
