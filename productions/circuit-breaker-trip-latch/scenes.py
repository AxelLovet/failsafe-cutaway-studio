"""Scenes of circuit-breaker-trip-latch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - circuit breaker trip latch. XZ is the section plane, the breaker's front (lever side) is at -X.
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SPARKY = dict(coat=(.08, .30, .42), pants=(.10, .08, .06), shirt=(.75, .70, .60), hair=(.10, .05, .02))
CHAR, GREY = (.060, .066, .072), (.36, .38, .39)
AX, OPEN = .06, .70                     # contact arm: pivot x, opening angle
LX, LZ, TIP, FINGER = -.36, -.50, .24, 1.10   # latch: pivot, tipping angle, height of the link pin above the pivot
ON, OFF = .60, -.60                     # lever angles
GAP, BMAX = .115, .17                   # bimetal travel to the latch, largest travel
HOOK_CAM, HOOK_AIM, HOOK_ANG = (-.30, -2.12, .34), (0, -.20, -.10), .45


def SHELL(): return mat("paint", (.05, .17, .20), .4)
def INNER(): return mat("paint", (.60, .50, .36), .6)
def CREAMY(): return mat("paint", (.78, .68, .52), .5)
def COPPER(): return mat("metal", (.84, .40, .17), .28)
def WOOD(): return mat("wood", (.30, .15, .06), .5, scale=3)
def SOOT(): return mat("paint", (.018, .035, .042), .6)


# --- timing helpers ----------------------------------------------------------
def snap(t, t0, dur=.09, amp=.09):
    return smooth(t0, t0 + dur, t) + ring(t - t0 - dur, amp, 7, 7)

def fall(t, t0, dur=.17):
    x = t - t0 - dur
    b = .20 * math.exp(-6 * x) * abs(math.sin(13 * x)) if x > 0 else 0
    return lerp(ON, OFF, clamp((t - t0) / dur) ** 2) + b

def armpt(x, z, a):
    return (AX + x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a))


# --- small parts -------------------------------------------------------------
def bolt(x, z, y=-.03, r=.045, parent=None, m=None, turn=.6):
    disc(r, .05, m or BRASS(), parent, (x, y, z), 24)
    box((r * 1.4, .014, r * .28), (x, y - .027, z), DARK(), parent, .002, (0, turn, 0))

def toggle(parent, ang, col=CHAR, w=.42):
    """The breaker lever, pointing to local -X, turning about local Y. Same part in section and front views."""
    e = empty((0, 0, 0), parent); m = mat("paint", col, .36)
    prism([(0, -.12), (0, .12), (-.42, .085), (-.50, .10), (-.56, .06), (-.56, -.06), (-.50, -.10), (-.42, -.085)], w, m, e, bevel=.024)
    disc(.17, w * .98, m, e)
    rib = mat("paint", tuple(min(1, c * 1.7) for c in col), .45)
    for i in range(4):
        for sg in (-1, 1): box((.030, w * .88, .030), (-.21 - .065 * i, 0, sg * (.106 - .0054 * i)), rib, e, .010)
    box((.014, w * .72, .034), (-.562, 0, 0), CREAMY(), e, .005)
    bake(e, rot=lambda t: (0, ang(t), 0))
    return e

def heat_mat(k): return own("heat%d" % k, (1, .50, .12), .17, 2.0 + 1.3 * k, .5, (1, .46 + .04 * k, .10))

def heat(make, times, off=None):
    """Stacked translucent shells switched on one after another: a part that glows hotter and hotter."""
    for k, t0 in enumerate(times):
        o = make(heat_mat(k), k)
        show_from(o, t0, off - .07 * k if off else 1e9)

def arc_segments(P, width, n=20):
    """Electric arc as a chain of glowing beads following P(u, t) -> (x, y, z)."""
    core, halo = mat("emit", (1, .88, .66), emit=26), own("archalo", (1, .55, .16), .20, 5, .5, (1, .55, .16))
    for i in range(n):
        for m, fat in ((core, 1.), (halo, 3.4)):
            o = ball(1, (0, 0, 0), m, None, n=10); o.visible_shadow = False
            def ab(t, i=i): return P(i / n, t), P((i + 1) / n, t)
            def loc(t, ab=ab): a, b = ab(t); return vlerp(a, b, .5)
            def rot(t, ab=ab): a, b = ab(t); return (0, math.atan2(b[0] - a[0], b[2] - a[2]), 0)
            def scl(t, ab=ab, fat=fat, i=i):
                a, b = ab(t); w = width(t) * fat * (1 + .35 * wob(t, i + 3, 11))
                return (w, w, (math.dist(a, b) * .62 + w * .3) if w > 1e-5 else 0)
            bake(o, loc=loc, rot=rot, scale=scl)


# --- the breaker in section ----------------------------------------------------
def case():
    S, B = SHELL(), BRASS()
    box((1.98, .05, 2.40), (.21, .285, .11), INNER(), None, 0)
    for size, loc in (((2.02, .56, .07), (.21, 0, 1.30)), ((2.02, .56, .07), (.21, 0, -1.08)), ((.07, .56, 2.45), (1.19, 0, .11)),
                      ((.07, .56, 1.72), (-.765, 0, -.24)), ((.07, .56, .11), (-.765, 0, 1.28))):
        box(size, loc, S, None, .012)
        box((max(.03, size[0] - .03), .014, max(.03, size[2] - .03)), (loc[0], -.284, loc[2]), B, None, .004)
    for x, z in ((-.66, 1.19), (1.08, 1.19), (-.66, -.97), (1.08, -.97)):
        cyl(.065, .5, (x, .03, z), S, None, (math.pi / 2, 0, 0), 24); bolt(x, z, -.23, .045)
    for z in (-.66, .20, .42): box((.16, .10, .025), (-.655, .22, z), S, None, .006)
    for x in (-.50, .02, .44): box((.025, .08, .24), (x, .23, 1.12), S, None, .006)
    box((.05, .52, .05), (-.80, 0, .60), S, None, .01); box((.05, .52, .05), (-.80, 0, 1.24), S, None, .01)
    # dark arc board behind the contacts
    box((.76, .02, .98), (.775, .245, .10), SOOT(), None, 0)

def terminals():
    B, C = BRASS(), COPPER()
    for z in (.95, -.74):
        box((.30, .34, .26), (.98, .06, z), B, None, .02); box((.20, .02, .16), (.98, -.115, z), STEEL(), None, .01)
        bolt(.98, z, -.14, .068, None, STEEL(), .4); box((.05, .26, .34), (.80, .10, z), SHELL(), None, .01)
    tube([(.55, .12, .60), (.71, .12, .66), (.71, .10, .95), (.86, .06, .95)], .024, C)
    tube([(.66, .14, -.18), (.72, .16, -.42), (.60, .16, -.60)], .022, C)
    rope([line((-.06, .06, -.97), (.34, .06, -1.0)) + line((.37, .06, -.995), (.84, .06, -.80))], C, .030)

def chute():
    """Comb of parallel steel plates with a notch in front of the contacts."""
    P = mat("metal", (.62, .65, .68), .26)
    for i in range(9):
        z = -.20 + i * .08
        box((.28, .32, .022), (.94, .02, z), P, None, .005)
        for y in (-.105, .145): box((.10, .07, .022), (.77, y, z), P, None, .005)
    box((.05, .34, .90), (1.105, .02, .105), CREAMY(), None, .01)
    box((.40, .02, .84), (.92, .19, .105), CREAMY(), None, .005)
    tube([(.68, 0, -.165), (.75, 0, -.29), (1.10, 0, -.29)], .019, COPPER())
    tube([(.55, 0, .37), (.70, 0, .50), (1.10, 0, .50)], .019, COPPER())

def magnet(plunge):
    """Copper coil on a spool; plunge(t) is how far the plunger has shot out to the left."""
    q = (0, math.pi / 2, 0); K = CREAMY()
    cyl(.092, .50, (.34, 0, .60), K, None, q, 28)
    for x in (.10, .58): cyl(.170, .034, (x, 0, .60), K, None, q, 36); cyl(.110, .050, (x, 0, .60), BRASS(), None, q, 28)
    spring(.122, .41, 9.5, COPPER(), .0225, None, (.135, 0, .60), q)
    box((.60, .24, .035), (.34, .06, .80), STEEL(), None, .008); box((.035, .24, .38), (.635, .06, .63), STEEL(), None, .008)
    for x in (.16, .52): bolt(x, .80, -.055, .03, None, None, 1.2)
    p = empty((0, 0, .60)); cyl(.050, .46, (.20, 0, 0), STEEL(), p, q, 24); cyl(.074, .045, (-.03, 0, 0), STEEL(), p, q, 24)
    cyl(.022, .19, (-.02, -.02, 0), BRASS(), p, (math.pi / 2, 0, 0), 16)
    bake(p, loc=lambda t: (-plunge(t), 0, .60))

def latch_part(L):
    R = SAFE(); e = empty((LX, 0, LZ))
    prism([(-.05, -.05), (.05, -.05), (.055, .27), (.10, .30), (.155, .36), (.16, .444), (.11, .460), (.045, .470),
           (.034, .52), (.030, FINGER), (-.030, FINGER), (-.036, .52), (-.055, .42)], .11, R, e, bevel=.010)
    disc(.088, .13, R, e); disc(.054, .11, R, e, (0, 0, FINGER)); bolt(0, 0, -.08, .046, e)
    cyl(.024, .20, (0, -.03, FINGER), BRASS(), e, (math.pi / 2, 0, 0), 16)
    bake(e, rot=lambda t: (0, -L(t), 0))
    cyl(.034, .30, (LX, .14, LZ), STEEL(), None, (math.pi / 2, 0, 0), 20)
    s = spring(.045, .30, 6, STEEL(), .010, None, (-.725, 0, -.20), (0, math.pi / 2, 0))
    bake(s, scale=lambda t: (1, 1, max(.3, (.305 - .30 * math.sin(L(t))) / .30)))
    # little link between latch and plunger
    k = empty((LX, -.09, LZ + FINGER)); box((.34, .024, .060), (.17, 0, 0), BRASS(), k, .008)
    for x in (0, .34): disc(.052, .028, BRASS(), k, (x, 0, 0), 24); disc(.026, .040, STEEL(), k, (x, -.01, 0), 18)
    def pin(t): return (LX - FINGER * math.sin(L(t)), LZ + FINGER * math.cos(L(t)))
    bake(k, loc=lambda t: (pin(t)[0], -.09, pin(t)[1]), rot=lambda t: (0, -math.asin(clamp((.60 - pin(t)[1]) / .34, -.9, .9)), 0))

def contact_arm(A):
    M, silver = BRASS(), mat("metal", (.80, .80, .78), .20)
    e = empty((AX, 0, 0))
    prism([(-.31, -.04), (.52, -.04), (.54, 0), (.50, .045), (.10, .080), (-.09, .080), (-.31, .030)], .13, M, e, bevel=.010)
    disc(.098, .17, STEEL(), e); bolt(0, 0, -.10, .050, e); cyl(.075, .05, (.46, 0, -.065), silver, e, n=32)
    for x in (.18, .32): disc(.020, .15, STEEL(), e, (x, 0, .012), 16)
    bake(e, rot=lambda t: (0, -OPEN * A(t), 0))
    cyl(.045, .34, (AX, .12, 0), STEEL(), None, (math.pi / 2, 0, 0), 20); box((.22, .06, .22), (AX, .24, 0), SHELL(), None, .015)
    cyl(.075, .05, (.52, 0, -.115), silver, None, n=32); box((.24, .17, .05), (.60, 0, -.165), COPPER(), None, .010)
    box((.08, .22, .10), (.64, .12, -.24), SHELL(), None, .010)
    # fat coil spring under the arm
    s = spring(.084, .38, 5.5, mat("metal", (.58, .62, .66), .22), .020, None, (.28, 0, -.42))
    def top(t): x, z = armpt(.22, -.04, OPEN * A(t)); return x - .28, z + .42
    bake(s, rot=lambda t: (0, math.atan2(*top(t)), 0), scale=lambda t: (1, 1, math.hypot(*top(t)) / .38))
    lathe([(.115, -.03), (.115, .02), (.095, .02), (.095, 0), (.001, 0)], BRASS(), None, (.28, 0, -.425), n=32)
    box((.32, .42, .05), (.28, .05, -.475), SHELL(), None, .010); box((.06, .30, .54), (.28, .12, -.77), SHELL(), None, .010)

def strip_path(d, dx=0.):
    return [(-.12 + dx - d * (i / 8) ** 1.9, 0, -.92 + .62 * i / 8 - .5 * d * d * (i / 8)) for i in range(9)]

def bimetal(B, hot=None):
    """Upright strip of two bonded metals: brass on the outside of the bend, steel towards the latch."""
    for dx, m in ((.0145, BRASS()), (-.0145, mat("metal", (.36, .40, .45), .30))):
        o = strap([strip_path(0, dx), strip_path(BMAX, dx)], .18, m, None, .028); bake_keys(o, [lambda t: B(t) / BMAX])
    if hot:
        def shell(m, k):
            o = strap([strip_path(0), strip_path(BMAX)], .186 + .004 * k, m, None, .062 + .004 * k); bake_keys(o, [lambda t: B(t) / BMAX]); return o
        heat(shell, hot)
    box((.18, .26, .10), (-.12, .02, -.975), STEEL(), None, .012); box((.05, .24, .16), (-.055, .02, -.88), BRASS(), None, .010)
    bolt(-.12, -.975, -.12, .036)
    s = cyl(.026, .05, (-.17, 0, -.325), BRASS(), None, (0, math.pi / 2, 0), 18)
    bake(s, loc=lambda t: (-.170 - B(t) * .93, 0, -.325 - .5 * B(t) ** 2))

def mech(L, A, V, B=None, hot=None):
    """Complete open breaker. L(t): latch angle, A(t): contacts 0..1 open, V(t): lever angle, B(t): bimetal travel."""
    case(); terminals(); chute(); contact_arm(A); latch_part(L); magnet(lambda t: FINGER * math.sin(L(t)))
    bimetal(B or (lambda t: 0.), hot)
    toggle(empty((-.56, 0, .92)), V); bolt(-.56, .92, -.235, .060)
    cyl(.05, .30, (-.56, .16, .92), STEEL(), None, (math.pi / 2, 0, 0), 20)

def workshop(wall, floor, shelf=True, window=False):
    """Bench the open breaker stands on, with a wall behind it."""
    stage(floor, wall, 2.2, -1.12); W = WOOD(); rnd = random.Random(4)
    if shelf:
        for z in (1.62, 2.62):
            box((5.2, .42, .07), (0, 1.88, z), W, None, .01)
            for x in (-1.7, 0, 1.7): box((.06, .34, .20), (x, 1.92, z - .13), DARK(), None, .01)
        for i in range(9):
            x = -1.75 + i * .44; c = rnd.choice([(.70, .52, .24), (.12, .34, .36), (.68, .62, .50), (.24, .36, .22)])
            if i % 3 == 0: cyl(.17, .20, (x, 1.86, 1.86), COPPER(), None, (math.pi / 2, 0, 0), 28); cyl(.21, .03, (x, 1.75, 1.86), CREAMY(), None, (math.pi / 2, 0, 0), 28)
            else: lathe([(.12, 0), (.14, .03), (.14, .27), (.10, .32), (.10, .37)], mat("vinyl", c, .4), None, (x, 1.86, 1.655), n=24); cyl(.115, .05, (x, 1.86, 2.04), BRASS(), None, n=24)
    if window:
        box((3.3, .05, 2.0), (-.2, 2.08, 2.45), mat("emit", (.20, .46, .80), emit=1.1), None, 0)
        for x in (-1.88, -.75, .38, 1.48): box((.09, .12, 2.1), (x, 2.0, 2.45), CREAMY(), None, .015)
        for z in (1.42, 2.45, 3.48): box((3.5, .12, .09), (-.2, 2.0, z), CREAMY(), None, .015)
        box((3.8, .40, .07), (-.2, 1.9, 1.35), W, None, .015)
        for x in (-1.3, .9):
            lathe([(.12, 0), (.17, .24), (.19, .24), (.19, .30)], mat("vinyl", (.72, .56, .34), .6), None, (x, 1.85, 1.39), n=24)
            for j in range(7): a = j * .9; ball(.13, (x + .15 * math.cos(a), 1.82 + .08 * math.sin(a), 1.82 + .07 * (j % 3)), mat("vinyl", (.13, .36, .14), .5), None, (.55, .35, 1.4), (0, .6 * math.cos(a), 0), 14)
    for x, h, c in ((-1.45, .85, (.72, .48, .10)), (-1.68, .70, (.10, .32, .36)), (1.75, .9, (.62, .55, .40))):
        cyl(.075, h * .5, (x, .9, -1.12 + h * .25), mat("vinyl", c, .4), None, n=20); cyl(.022, h * .6, (x, .9, -1.12 + h * .75), STEEL(), None, n=14)
    rope([[(1.75 + .34 * math.cos(i * .3), .35 + .30 * math.sin(i * .3), -1.08 + .0022 * i) for i in range(70)]], mat("vinyl", (.70, .58, .36), .6), .035, strands=1, sides=8)


# --- the row of breakers seen from the front (hook and closing shot) ---------------
def bank(ang, jolt, lamp):
    S = SHELL(); P = mat("paint", (.035, .115, .14), .5)
    box((9, .1, 7), (0, .62, 0), P, None, 0)
    for i in range(-2, 3):
        b = empty((i * .72, 0, 0)); bake(b, loc=lambda t, i=i: (i * .72, 0, jolt(t) * (.16 if i == 0 else .08)))
        plate(rrect(.695, 1.34, .06), rrect(.605, .88, .05), .22, S, b, bevel=.014)
        box((.66, .04, .96), (0, .40, 0), SOOT(), b, 0)
        for sg in (-1, 1):
            box((.695, .40, 1.10), (0, .23, sg * 1.225), S, b, .025); box((.50, .03, .30), (0, .03, sg * .93), P, b, .015)
            bolt(0, sg * .93, .0, .095, b, None, .5 + i); box((.56, .03, .022), (0, .025, sg * 1.16), SOOT(), b, .004)
            box((.60, .018, .020), (0, -.112, sg * .53), BRASS(), b, .004)
            for x in (-.27, .27): disc(.022, .03, STEEL(), b, (x, -.11, sg * .60), 16)
        f = empty((0, .16, 0), b, (0, 0, math.pi / 2)); f.scale = (1.35, 1.35, 1.35)
        if i == 0: toggle(f, ang)
        else: toggle(f, lambda t, i=i: ON + jolt(t) * (1 if i > 0 else -1), GREY)
    three_lights((0, -.2, 0), 1.25, 1.1)
    a = area((-1.7, -1.15, .75), (0, -.25, -.05), 10, (1, .58, .24), .35); bake_energy(a, lambda t: 58 * lamp(t))
    c = area((1.25, -.65, 1.35), (.1, -.1, 0), 10, (1, .66, .34), .4); bake_energy(c, lambda t: 34 * lamp(t))
    dust((0, -.8, 0), (.6, .4, .7), 26, 2, size=.0035)

def shot_hook(D, E):
    world((.05, .10, .12), .8, (.16, .22, .24)); td, ts = E["drop"], E["still"]
    def ang(t):
        if t < td: return lerp(HOOK_ANG, OFF, clamp(t / td) ** 1.35)
        x = t - td; return OFF + .30 * math.exp(-4.2 * x) * abs(math.sin(math.pi * x / .26)) * (1 - smooth(ts - .15, ts, t))
    jolt = lambda t: ring(t - td, .13, 7, 5)
    bank(ang, jolt, lambda t: 1 - .30 * smooth(td, td + .06, t) + .30 * smooth(td + .15, ts, t) + .22 * math.exp(-((t - ts - .55) / .30) ** 2))
    g = point((-.8, -1.0, .2), 0, (1, .80, .55), .05); bake(g, loc=lambda t: (lerp(-.9, .9, smooth(ts - .1, D, t)), -1.05, .10)); bake_energy(g, lambda t: 5 * smooth(ts - .1, ts + .3, t))
    k = lambda t: smooth(.3, D + .4, t)
    camera(lambda t: vlerp(HOOK_CAM, (.26, -1.98, .24), k(t)), lambda t: vlerp(HOOK_AIM, (0, -.25, -.26), k(t)), 45, 4.0,
           lambda t: (0, .16 - .72 * math.cos(ang(t)), .72 * math.sin(ang(t))), shake=.002, kick=lambda t: .030 * math.exp(-8 * (t - td)) if t >= td else 0)

def shot_latch(D, E):
    world((.10, .08, .06), .7, (.24, .20, .15)); tr, to = E["release"], E["open"]
    L = lambda t: .075 * snap(t, tr, .07, .25) + .035 * smooth(tr + .3, to - .02, t) + (TIP - .11) * snap(t, to, .07, .12)
    A = lambda t: snap(t, to + .02, .09, .09) + (.012 * wob(t, 3, 14) * smooth(tr, to, t) if t < to else 0)
    workshop((.34, .22, .12), (.32, .17, .07)); mech(L, A, lambda t: fall(t, to + .10))
    # side shell: the breaker opens like a doll's house
    h = empty((1.235, -.315, 0)); S = SHELL()
    box((2.03, .05, 2.45), (-1.015, 0, .11), S, h, .02); box((1.80, .03, 2.20), (-1.015, .03, .11), INNER(), h, .01)
    for z in (-.75, -.30, .15, .60, 1.05): box((1.55, .03, .05), (-1.0, -.035, z), S, h, .012)
    for x in (-.13, -1.90):
        for z in (-.98, 1.20): bolt(x, z, -.04, .06, h)
    for z in (-.7, .9): cyl(.045, .30, (1.245, -.315, z), BRASS(), None, n=20)
    bake(h, rot=lambda t: (0, 0, 2.15 * smooth(-.28, tr - .04, t)))
    three_lights((.1, 0, .1), 1.7, 1.4); area((-1.6, -2.4, 1.8), (0, 0, 0), 60, (1, .80, .55), .7)
    f = point((.55, -.22, .06), 0, (1, .66, .30), .05); bake_energy(f, lambda t: 16 * math.exp(-7 * (t - to)) if t >= to else 0)
    sparks((.52, -.06, -.05), to + .02, to + .14, 22, direction=(.6, -.5, .7), speed=1.0, spread=.45, size=.005)
    dust((0, -.9, .1), (.9, .4, .9), 24, 5, size=.004)
    k = lambda t: smooth(.15, to - .1, t); j = lambda t: smooth(to, D + .3, t)
    camera(lambda t: vlerp(vlerp((-.55, -5.7, .75), (-.12, -2.95, .22), k(t)), (.42, -2.75, .30), j(t)),
           lambda t: vlerp(vlerp((.18, 0, -.02), (.04, 0, -.13), k(t)), (.14, 0, -.06), j(t)), 45, 4.0, lambda t: (0, -.05, 0), shake=.004,
           kick=lambda t: .03 * math.exp(-8 * (t - to)) if t >= to else 0)

def shot_spark(D, E):
    world((.03, .06, .08), .6, (.10, .16, .20)); tp, ts, tc = E["part"], E["spark"], E["slice"]
    A = lambda t: .30 * smooth(tp, tp + .22, t) + .70 * smooth(tp + .35, ts + .15, t)
    workshop((.05, .15, .18), (.20, .10, .05), False); mech(lambda t: TIP, A, lambda t: OFF)
    s = lambda t: smooth(ts + .20, tc, t); flare = lambda t: smooth(ts - .12, ts + .05, t)
    def P(u, t):
        x1, z1 = armpt(.46, -.09, OPEN * A(t)); g = z1 + .09; b = math.sin(math.pi * u)
        x = lerp(.53, x1, u) + b * g * lerp(.25, .75, flare(t)); z = lerp(-.09, z1, u); q = s(t)
        jx = b * g * .20 * wob(t, u * 5 + 1, 9) + b * g * .10 * wob(t, u * 17 + 4, 15)
        return (lerp(x, .735 + .03 * b, q) + jx * (1 - .55 * q), lerp(-.03, -.07, q), lerp(z, lerp(-.275, .485, u), q) + .10 * g * b * wob(t, u * 9 + 40, 10))
    live = lambda t: smooth(tp + .02, tp + .10, t) * (1 - smooth(tc - .01, tc + .07, t))
    arc_segments(P, lambda t: live(t) * (.0060 + .0075 * flare(t)) * (1 + .22 * wob(t, 77, 12)))
    # chopped into ten short pieces between the plates
    core, halo = mat("emit", (1, .84, .58), emit=22), own("archalo", (1, .55, .16), .20, 5, .5, (1, .55, .16))
    for i in range(10):
        z = -.243 + .0815 * i; gone = tc + .55 + .09 * ((i * 3) % 5)
        for m, fat in ((core, 1.), (halo, 2.7)):
            o = ball(1, (.76, -.10, z), m, None, n=12); o.visible_shadow = False
            def life(t, gone=gone): return smooth(tc - .02, tc + .05, t) * (1 - smooth(gone - .50, gone + .12, t))
            bake(o, loc=lambda t, i=i, z=z: (.755 + .26 * smooth(tc, tc + 1.0, t) + .022 * wob(t, i + 9, 8), -.115, z),
                 rot=lambda t, i=i: (0, .5 * wob(t, i + 30, 9), 0), scale=lambda t, life=life, fat=fat: (.0115 * fat * life(t), .0115 * fat * life(t), .030 * life(t) * (1 + .12 * fat)))
    l = point((.66, -.28, .10), 0, (1, .74, .42), .04)
    bake(l, loc=lambda t: (lerp(.60, .86, smooth(ts, tc + .6, t)), -.30, .10))
    bake_energy(l, lambda t: (1 + .35 * wob(t, 5, 13)) * (2.2 * live(t) + 6.5 * flare(t) * live(t) + 5.0 * smooth(tc - .02, tc + .04, t) * (1 - smooth(tc + .15, tc + 1.0, t))))
    sparks((.62, -.06, .10), ts - .05, ts + .25, 34, direction=(.7, -.5, .5), speed=1.0, spread=.5, size=.0035, seed=3)
    sparks((.76, -.13, .15), tc - .02, tc + .14, 26, direction=(-.4, -.6, .5), speed=.8, spread=.5, size=.003, seed=8)
    plume((.90, -.16, .30), .16, .45, 8, lambda t: .7 * smooth(tc + .35, tc + .8, t), "steam", .5, 4)
    three_lights((.7, 0, .1), .95, 1.0); area((-.3, -1.6, 1.2), (.7, 0, .1), 20, (1, .74, .46), .5)
    dust((.7, -.6, .1), (.5, .25, .5), 18, 6, size=.0025)
    k = lambda t: smooth(ts - .5, tc + .2, t); j = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.30, -1.42, .20), (1.00 - .10 * j(t), -1.78 + .16 * j(t), .30), k(t)), lambda t: vlerp((.52, 0, -.03), (.82, 0, .01), k(t)), 45, 4.5,
           lambda t: vlerp((.52, -.05, 0), (.80, -.13, .1), k(t)), shake=.003, kick=lambda t: .012 * math.exp(-5 * (t - ts)) if t >= ts else 0)


# --- the cosy room with the wall in section ------------------------------------------
def framed(x, y, z, w, h, col):
    box((w, .05, h), (x, y, z), WOOD(), None, .012); box((w - .10, .02, h - .10), (x, y - .03, z), CREAMY(), None, .004)
    box((w - .22, .02, h - .22), (x, y - .04, z), mat("vinyl", col, .7), None, .004); ball(min(w, h) * .16, (x + w * .08, y - .05, z + h * .06), mat("vinyl", (.85, .60, .22), .6), None, (1, .15, 1), n=18)

def cosy_room():
    sage, cream, W = mat("paint", (.36, .42, .28), .7), CREAMY(), WOOD()
    box((5.2, 5.4, .14), (-.94, -.9, -.07), mat("wood", (.34, .17, .07), .5, scale=3), None, 0)
    for i in range(12): box((.012, 5.4, .006), (-2.9 + i * .37, -.9, .002), mat("wood", (.14, .07, .03), .6, scale=3), None, 0)
    box((4.4, .12, 3.1), (-1.02, 1.74, 1.5), sage, None, 0); box((.12, 4.4, 3.1), (-2.2, 0, 1.5), sage, None, 0)
    box((4.4, .06, .16), (-1.02, 1.66, .08), cream, None, .01); box((4.4, .05, .06), (-1.02, 1.66, 1.02), cream, None, .01)
    for i in range(10): box((.03, .03, .86), (-2.0 + i * .34, 1.665, .58), cream, None, .006)
    box((4.6, 2.6, .12), (-.9, .55, 3.02), cream, None, .01)
    lathe([(1.02, 0), (1.02, .02), (.98, .03), (.001, .03)], mat("vinyl", (.74, .62, .42), .9), None, (-.2, -.35, .003), n=56)
    lathe([(.80, 0), (.80, .034), (.74, .036), (.001, .036)], mat("vinyl", (.10, .30, .34), .9), None, (-.2, -.35, .003), n=56)
    # dusk window
    box((.80, .03, .95), (.62, 1.68, 1.75), mat("emit", (.13, .27, .50), emit=1.0), None, 0)
    for x in (.22, .62, 1.02): box((.05, .07, 1.0), (x, 1.64, 1.75), cream, None, .01)
    for z in (1.27, 1.75, 2.23): box((.86, .07, .05), (.62, 1.64, z), cream, None, .01)
    # bookshelf
    rnd = random.Random(8)
    for z in (.30, .78, 1.26, 1.74): box((.92, .32, .045), (-1.12, 1.50, z), W, None, .008)
    for x in (-1.58, -.66): box((.045, .32, 1.85), (x, 1.50, .92), W, None, .008)
    for z in (.32, .80, 1.28):
        for i in range(10):
            h = rnd.uniform(.26, .38); box((.058, .22, h), (-1.50 + i * .080, 1.46, z + h / 2 + .005), mat("vinyl", rnd.choice([(.12, .32, .36), (.72, .52, .18), (.70, .62, .48), (.20, .32, .16), (.14, .18, .30)]), .6), None, .006, (0, rnd.uniform(-.04, .04), 0))
    framed(-.20, 1.66, 2.05, .62, .50, (.12, .34, .38))

def armchair(parent):
    U = mat("vinyl", (.07, .24, .29), .75)
    box((.92, .82, .26), (0, .06, .37), U, parent, .07); box((.74, .72, .10), (0, -.02, .45), mat("vinyl", (.10, .32, .37), .75), parent, .04)
    box((.96, .22, 1.02), (0, .48, .82), U, parent, .10)
    for sg in (-1, 1):
        box((.17, .84, .42), (sg * .50, .06, .53), U, parent, .07)
        for y in (-.26, .42): cyl(.035, .24, (sg * .42, y, .12), WOOD(), parent, n=14)
        for z in (.75, 1.0): ball(.022, (sg * .20, .365, z), BRASS(), parent, n=10)

def shot_wall(D, E):
    world((.10, .10, .10), .8, (.24, .24, .24)); tg, ti = E["glow"], E["inside"]; cosy_room(); cream, W = CREAMY(), WOOD()
    c = empty((-.28, 0, 0), None, (0, 0, .18)); armchair(c); g = sit(person((0, 0, .12), parent=c, **HERO))
    g.arms(lambda t: {"L": (-1.05, -.12), "R": (-1.05 - .18 * math.sin(math.pi * smooth(.15, .95, t)), -.12)})
    bake(g.head, rot=lambda t: (.12 + .02 * math.sin(t * 2), 0, .10 * math.sin(t * 1.3))); g.blink([.9, 2.1, 3.2]); g.brow(lambda t: (.008, -.05))
    bk = empty((0, -.37, .27), g.body, (-.35, 0, 0)); cov = mat("vinyl", (.12, .36, .30), .5)
    for sg in (-1, 1): box((.19, .016, .27), (sg * .095, -.012, 0), cov, bk, .005, (0, 0, sg * .16)); box((.175, .022, .25), (sg * .09, .010, .004), cream, bk, .004, (0, 0, sg * .16))
    disc(.045, .012, BRASS(), bk, (.095, -.038, .02), 20)
    pg = empty((0, .022, .02), bk); box((.17, .004, .25), (.085, 0, 0), cream, pg, 0); bake(pg, rot=lambda t: (0, 0, lerp(.15, math.pi - .15, smooth(.15, .95, t))))
    # side table, crowded power strip, table lamp
    box((.62, .52, .05), (.80, -.12, .50), W, None, .012)
    for x in (.54, 1.06):
        for y in (-.33, .09): box((.05, .05, .48), (x, y, .24), W, None, .008)
    box((.56, .34, .03), (.80, -.12, .20), W, None, .008); box((.54, .13, .065), (.79, -.27, .558), cream, None, .02)
    cols = [(.10, .30, .34), (.68, .50, .16), (.20, .22, .24), (.60, .54, .44), (.16, .32, .20)]
    for i, col in enumerate(cols):
        x = .585 + i * .098; m = mat("vinyl", col, .45)
        box((.078, .085, .10), (x, -.27, .64), m, None, .014); cyl(.020, .06, (x, -.27, .71), m, None, n=12)
        tube([(x, -.27, .72), (x + .02, -.24, .80 + .03 * (i % 2)), (x - .03 + .03 * i, -.02, .74), (x - .04 + .03 * i, .16, .50), (x - .04 + .02 * i, .20, .02)], .012, m, sides=8)
    ball(.014, (1.035, -.338, .565), mat("emit", (1, .55, .12), emit=9), None, n=10)
    lathe([(.09, 0), (.09, .02), (.02, .04), (.02, .34)], BRASS(), None, (.92, .02, .525), n=24)
    lathe([(.17, .30), (.10, .54), (.095, .54), (.165, .30)], own("shade", (.95, .72, .42), 1., 1.5, .6, (1, .62, .28)), None, (.92, .02, .525), n=32)
    lp = point((.92, -.10, .98), 0, (1, .62, .28), .08); bake_energy(lp, lambda t: 15 * (1 + .30 * smooth(tg, ti, t) * wob(t, 2, 9)))
    # the wall, cut open: plasterboard, studs, dark cavity, outer brickwork
    pl = mat("concrete", (.74, .66, .52), .8, scale=5); st = mat("wood", (.56, .34, .16), .6, scale=3); br = mat("concrete", (.42, .33, .24), .85, scale=5)
    for x in (1.18, 1.66): box((.06, 2.35, 2.96), (x, .60, 1.48), pl, None, .004)
    box((.42, .12, 2.96), (1.42, .10, 1.48), st, None, .006); box((.42, .02, 2.90), (1.42, .03, 1.48), mat("wood", (.085, .052, .034), .8, scale=3), None, 0)
    for z in (.06, .98, 2.02, 2.90): box((.42, .55, .09), (1.42, -.22 if z < .1 or z > 2.8 else -.08, z), st, None, .008)
    for i in range(20): box((.14, 2.3, .125), (1.77, .60 + .02 * (i % 2), .07 + i * .147), br, None, .012)
    rnd = random.Random(6); fl = mat("vinyl", (.50, .38, .20), .95)
    for i in range(26): ball(rnd.uniform(.06, .10), (rnd.uniform(1.27, 1.57), rnd.uniform(.0, .03), rnd.choice([rnd.uniform(.2, .9), rnd.uniform(1.1, 1.9), rnd.uniform(2.1, 2.8)])), fl, None, (1.1, .5, .9), n=12)
    hot_cable(tg + .8, D - .40)
    tube([(1.54, -.28, 2.96), (1.55, -.28, 1.5), (1.54, -.28, .10)], .028, mat("vinyl", (.10, .30, .34), .5))
    for z in (2.45, 1.02): box((.15, .03, .035), (1.435, -.445, z), BRASS(), None, .006); bolt(1.375, z, -.465, .014)
    box((.15, .20, .24), (1.275, -.35, .64), STEEL(), None, .012); box((.02, .20, .24), (1.142, -.33, .64), cream, None, .008)
    tube([(1.05, -.27, .56), (1.09, -.30, .57), (1.13, -.33, .62)], .018, cream, sides=10); box((.06, .09, .09), (1.11, -.33, .64), cream, None, .014)
    hp = point((1.36, -.52, 1.43), 0, (1, .36, .06), .08); bake_energy(hp, lambda t: 1.5 * smooth(tg + .8, D - .4, t) * (1 + .25 * wob(t, 8, 5)))
    wisp((1.395, -.45, 1.52), .56, -.09, lambda t: smooth(ti - .55, ti + .30, t), 28, 5)
    # outside: evening garden
    box((6, .1, 7), (4.8, 2.6, 2), mat("emit", (.16, .32, .54), emit=.9), None, 0); box((5, 5.4, .14), (4.2, -.9, -.10), mat("concrete", (.16, .26, .12), .9), None, 0)
    for i in range(7): ball(.34, (2.35 + .42 * i, 1.4 - .1 * (i % 2), .22 + .10 * (i % 3)), mat("vinyl", (.10, .28, .13), .8), None, n=18)
    area((-2.0, -4.2, 2.8), (-.2, 0, .9), 210, (1, .82, .60), 1.6); area((2.6, -3.8, 2.2), (1.2, 0, 1.1), 80, (.62, .80, 1), 1.3); area((-.6, .9, 2.8), (-.2, 0, .8), 45, (1, .72, .42), .8)
    dust((.3, -1.0, 1.3), (1.4, .5, .9), 22, 3, size=.005)
    k = lambda t: smooth(tg + .10, ti - .20, t); j = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.02 + .10 * j(t), -4.75 + .35 * j(t), 1.50), (1.54 - .12 * j(t), -1.98 + .20 * j(t), 1.50), k(t)), lambda t: vlerp((.16, 0, .90), (1.42, -.3, 1.36), k(t)), 45, 4.0,
           lambda t: vlerp((-.2, -.3, 1.2), (1.41, -.41, 1.43), k(t)), shake=.004)


def shot_slow(D, E):
    world((.12, .09, .06), .7, (.26, .20, .14)); th, tb, tt = E["heat"], E["bend"], E["trip"]
    B = lambda t: .030 * smooth(th - .8, tb, t) + (GAP - .030) * smooth(tb - .12, tb + .24, t) + .020 * smooth(tb + .18, tt, t) + .030 * smooth(tt, tt + .5, t)
    L = lambda t: clamp((B(t) - GAP) / .18, 0, .115) + (TIP - .11) * snap(t, tt, .08, .14)
    A = lambda t: snap(t, tt + .03, .09, .09)
    workshop((.38, .26, .14), (.32, .17, .07))
    mech_layers(L, A, lambda t: fall(t, tt + .12), B, [lerp(th - 1.0, tb + .2, i / 7) for i in range(8)])
    # current creeping along the braid into the foot of the strip
    flow([(.84, -.05, -.80), (.37, -.05, -.97), (.05, -.05, -.95)], lambda t: smooth(.05, .4, t) * (1 - smooth(tt - .05, tt + .05, t)),
         mat("emit", (1, .42, .07), emit=2.6), 16, .60, .013, .003, 2)
    three_lights((-.1, 0, -.2), 1.35, 1.1); area((-.9, -1.9, .5), (-.12, 0, -.55), 16, (1, .88, .72), .5)
    # warm glow on the wall behind the strip, not on its camera side
    h = point((.10, .14, -.52), 0, (1, .42, .09), .06); bake_energy(h, lambda t: 2.6 * smooth(th - 1.0, tb, t) * (1 - .4 * smooth(tt + .2, D, t)))
    f = point((.52, -.2, .08), 0, (1, .68, .32), .05); bake_energy(f, lambda t: 9 * math.exp(-7 * (t - tt)) if t >= tt else 0)
    dust((-.1, -.7, -.3), (.6, .3, .6), 20, 8, size=.003)
    k = lambda t: smooth(0, th - .45, t); m = lambda t: smooth(th - .6, tt, t); j = lambda t: smooth(tt - .05, D + .2, t)
    camera(lambda t: vlerp(vlerp(vlerp((.55, -2.35, .20), (-.02, -1.52, -.26), k(t)), (-.10, -1.60, -.22), m(t)), (.06, -2.05, -.06), j(t)),
           lambda t: vlerp(vlerp((.02, 0, -.30), (-.19, 0, -.55), k(t)), (-.10, 0, -.38), j(t)), 45, 4.5,
           lambda t: (-.15, -.09, -.50), shake=.003, kick=lambda t: .014 * math.exp(-8 * (t - tt)) if t >= tt else 0)


def shot_fast(D, E):
    """The coil pulls its steel plate in (to the right); the rocker turns that pull into a knock that throws the latch off to the left."""
    world((.05, .08, .10), .8, (.14, .22, .27)); ts, ty = E["surge"], E["yank"]
    hum = lambda t: smooth(ts, ts + .06, t) * (1 - smooth(ty + .25, ty + .8, t))
    # before the yank the plate only trembles and creeps; then it slams home
    pre = lambda t: hum(t) * max(0., .016 * smooth(ts, ty, t) + .016 * wob(t, 6, 14))
    L = lambda t: pre(t) if t < ty else lerp(pre(ty), TIP, smooth(ty, ty + .055, t)) + TIP * ring(t - ty - .055, .12, 7, 7)
    A = lambda t: snap(t, ty + .04, .08, .09)
    workshop((.07, .24, .29), (.26, .14, .06)); mech_pull(L, A, lambda t: fall(t, ty + .13))
    # the copper winding itself flashes amber: opaque steps, so every turn stays readable
    q = (0, math.pi / 2, 0)
    steps = [(ts, ts + .12, 9), (ts + .12, ts + .35, 6), (ts + .35, ts + .75, 4), (ts + .75, ts + 1.15, 5), (ts + 1.15, ty - .35, 6), (ty - .35, ty, 7),
             (ty, ty + .16, 9), (ty + .16, ty + .40, 6), (ty + .40, ty + .65, 4), (ty + .65, ty + .90, 2)]
    for a, b, lev in steps: show_from(spring(.122, .41, 9.5, hot_copper(lev), .0240, None, (.135, 0, .60), q), a, b)
    coil = [(.98, -.02, .95), (.72, -.02, .93), (.70, -.02, .68), (.56, -.05, .62)] + [(.135 + .41 * (1 - i / 60), -.155 * math.cos(6.283 * i / 15), .60 + .155 * math.sin(6.283 * i / 15)) for i in range(61)]
    flow(coil, lambda t: hum(t) * (1 - smooth(ty, ty + .1, t)), mat("emit", (1, .48, .10), emit=3.), 26, .85, .013, 0, 5)
    # field rings closing in from the steel plate towards the coil face
    rm = own("fieldring", (.4, .14, .03), .55, 1.3, .5, (1, .36, .05))
    for i in range(3):
        r = tube([(0, .20 * math.cos(a * math.pi / 16), .20 * math.sin(a * math.pi / 16)) for a in range(33)], .006, rm, None, 6); r.visible_shadow = False
        def u(t, i=i): return (t * 1.3 + i / 3) % 1
        bake(r, loc=lambda t, u=u: (-.15 + .21 * u(t), 0, .60), scale=lambda t, u=u: (lambda e: (e, e, e))((1.20 - .42 * u(t)) if .04 < u(t) < .94 and ts < t < ty + .02 else 0))
    l = point((.30, -.46, .70), 0, (1, .50, .13), .08)
    bake_energy(l, lambda t: 1.3 * hum(t) * (1 + .30 * math.sin(t * 24)) + (5 * math.exp(-6 * (t - ts)) if t >= ts else 0) + (5 * math.exp(-7 * (t - ty)) if t >= ty else 0))
    # small sparks where the plate slams on the coil face, larger ones at the parting contacts
    sparks((.07, -.14, .60), ty + .05, ty + .12, 14, direction=(-.3, -.6, .7), speed=.8, spread=.45, size=.004, seed=15)
    sparks((.52, -.06, -.04), ty + .04, ty + .18, 34, direction=(.4, -.6, .6), speed=1.1, spread=.5, size=.0055, seed=12)
    f = point((.52, -.22, .06), 0, (1, .74, .42), .05); bake_energy(f, lambda t: 10 * math.exp(-7 * (t - ty - .04)) if t >= ty + .04 else 0)
    three_lights((-.1, 0, .2), 1.75, 1.2); area((-1.9, -2.0, 1.5), (-.25, 0, .15), 34, (1, .82, .60), .6)
    area((-.75, -1.5, .95), (-.12, 0, .50), 12, (1, .90, .76), .4)
    dust((0, -.8, .2), (.8, .3, .8), 20, 11, size=.004)
    # one framing for the whole action: plate, coil, rocker and the complete latch, before and after the yank
    k = lambda t: smooth(0, ty, t); j = lambda t: smooth(ty + .35, D + .3, t)
    camera(lambda t: vlerp(vlerp((-.92, -2.78, .72), (-.74, -2.88, .60), k(t)), (-.46, -2.92, .40), j(t)), lambda t: vlerp(vlerp((-.07, 0, .10), (-.07, 0, .06), k(t)), (-.07, 0, .03), j(t)), 45, 5.0,
           lambda t: (-.16, -.10, .45), shake=.003, kick=lambda t: .022 * math.exp(-8 * (t - ty)) if t >= ty else .002 * hum(t))


def mitten(move):
    """Large rounded vinyl hand gripping the raised lever, in the hero's sleeve."""
    r = empty((0, 0, 0)); K, C = mat("vinyl", (.78, .45, .30), .42), mat("vinyl", HERO["coat"], .5)
    ball(.19, (-1.21, -.02, 1.27), K, r, (.95, 1.15, 1.12), (0, .3, 0), 32)
    capsule(.105, .085, .27, (-1.16, -.03, 1.415), K, r, (0, -1.36, 0)); capsule(.090, .072, .20, (-1.17, -.10, 1.13), K, r, (0, -1.02, 0))
    capsule(.150, .175, .30, (-1.27, 0, 1.20), K, r, (0, .92, 0))
    lathe([(.185, 0), (.235, .02), (.245, .08), (.235, .14), (.185, .16)], mat("vinyl", HERO["shirt"], .5), r, (-1.55, 0, 1.00), (0, .92, 0), n=36)
    capsule(.215, .27, 1.5, (-1.53, 0, 1.01), C, r, (0, .92, 0), 32)
    bake(r, loc=move); return r

def shot_hold(D, E):
    """The hand never lets go while the inside trips: gripped lever and open contacts share the picture for well over a second. Only at the very end the hand leaves and the lever drops."""
    world((.16, .23, .30), .85, (.34, .46, .58)); th, tf = E["held"], E["free"]
    tr = lerp(th, tf, .33)                 # latch and contacts trip, hand still holding
    tl = min(tf + .30, D - .52)            # fingers start to open
    td = tl + .13                          # lever starts to drop
    L = lambda t: .05 * smooth(th, tr, t) + (TIP - .05) * snap(t, tr, .07, .14)
    A = lambda t: snap(t, tr + .03, .09, .10)
    # after the trip the hand works the lever twice: it moves with the hand, the contacts stay apart
    dip = lambda t, c: math.exp(-((t - c) / .13) ** 2)
    def held(t):
        q = 1 - smooth(tl - .12, tl, t)
        return ON - q * (.06 * (1 - smooth(-.05, th + .15, t)) + .13 * dip(t, tr + .62) + .13 * dip(t, tr + 1.18)) + q * ring(t - tr, .025, 8, 6)
    V = lambda t: held(t) if t < td else fall(t, td)
    hold_set(); mech_layers(L, A, V)
    away = lambda t: smooth(tl + .02, tl + .24, t); lift = lambda t: smooth(tl + .18, D + .15, t)
    lever_grip(held, lambda t: (-.34 * away(t), -.05 * away(t), .03 * away(t) + .16 * lift(t)), lambda t: smooth(tl, tl + .13, t))
    # flash at the parting contacts, then a soft light that keeps the open gap readable
    f = point((.50, -.28, .06), 0, (1, .72, .36), .06)
    bake_energy(f, lambda t: (18 * math.exp(-6 * (t - tr)) if t >= tr else 0) + 2.5 * smooth(tr, tr + .3, t))
    sparks((.52, -.06, -.03), tr + .03, tr + .20, 40, direction=(.4, -.5, .7), speed=1.3, spread=.5, size=.007, seed=21)
    three_lights((-.35, 0, .3), 1.9, 1.5)
    area((-2.6, -3.0, 2.6), (-1.0, 0, 1.1), 42, (1, .86, .66), .9); area((.5, -2.5, .7), (.1, 0, 0), 26, (1, .86, .66), .7)
    area((1.4, 1.3, 3.0), (-.4, 0, .8), 65, (.66, .85, 1), 1.2)
    dust((-.4, -1.0, .4), (1.1, .4, 1.1), 22, 14, size=.0045)
    # three-quarter view from the lever side: hand near and large, latch and contacts right behind it
    k = lambda t: smooth(-.3, D + .3, t)
    aim = lambda t: vlerp((-.48, 0, .10), (-.46, 0, .09), k(t))
    def cam(t):
        a, d, c = lerp(.42, .30, k(t)), lerp(4.55, 4.32, k(t)), aim(t)
        return (c[0] - d * math.sin(a), c[1] - d * math.cos(a), lerp(.92, .70, k(t)))
    camera(cam, aim, 45, 5.6, lambda t: (-.45, -.10, .40), shake=.003,
           kick=lambda t: .016 * math.exp(-8 * (t - tr)) if t >= tr else 0)


# --- hallway -----------------------------------------------------------------------
def hallway(tdrop):
    wall, W, cream = mat("concrete", (.66, .50, .31), .85, scale=2), WOOD(), CREAMY()
    ta, tb_ = mat("paint", (.70, .62, .48), .4), mat("paint", (.10, .25, .28), .4)
    for i in range(15):
        for j in range(10): box((.44, .44, .06), (-2.0 + i * .45, -2.9 + j * .45, -.03), ta if (i + j) % 2 else tb_, None, .006)
    box((7.4, 5, .06), (1.2, -.9, -.09), DARK(), None, 0)
    box((4.6, .14, 3.4), (-.58, 1.37, 1.7), wall, None, 0); box((2.6, .14, 3.4), (4.10, 1.37, 1.7), wall, None, 0); box((1.2, .14, 1.4), (2.26, 1.37, 2.82), wall, None, 0)
    box((.14, 5, 3.4), (-2.1, -.9, 1.7), wall, None, 0); box((7.4, .5, .12), (1.2, 1.1, 3.30), cream, None, .02)
    for x0, x1 in ((-2.0, 1.66), (2.88, 5.0)):
        box((x1 - x0, .05, .72), ((x0 + x1) / 2, 1.28, .40), W, None, .01); box((x1 - x0, .08, .06), ((x0 + x1) / 2, 1.265, .79), cream, None, .012)
        for i in range(int((x1 - x0) / .45)): box((.33, .03, .50), (x0 + .25 + i * .45, 1.245, .40), W, None, .015)
    # breaker panel, same row of levers in small
    box((.86, .14, 1.02), (-.42, 1.24, 1.50), SHELL(), None, .03); box((.72, .04, .88), (-.42, 1.165, 1.50), mat("paint", (.035, .115, .14), .5), None, .015)
    for row in range(2):
        for i in range(4):
            x, z = -.66 + i * .16, 1.70 - row * .40; box((.145, .06, .31), (x, 1.14, z), SHELL(), None, .010); box((.10, .02, .19), (x, 1.108, z), SOOT(), None, .003)
            f = empty((x, 1.115, z), None, (0, 0, math.pi / 2)); f.scale = (.25, .25, .25); toggle(f, (lambda t: fall(t, tdrop - .08)) if (row, i) == (0, 2) else (lambda t: ON), CHAR if (row, i) == (0, 2) else GREY)
    for x in (-.80, -.04):
        for z in (1.04, 1.96): bolt(x, z, 1.165, .024)
    tube([(-.42, 1.24, 2.0), (-.42, 1.24, 3.3)], .045, STEEL()); [box((.16, .05, .04), (-.42, 1.23, z), BRASS(), None, .008) for z in (2.3, 2.9)]
    d = empty((-.86, 1.17, 1.50), None, (0, 0, -1.9)); box((.86, .03, 1.02), (.43, 0, 0), SHELL(), d, .012); ball(.03, (.78, -.03, 0), BRASS(), d, n=14)
    # console, plant, picture, coat hooks
    framed(1.12, 1.27, 1.72, .50, .62, (.14, .34, .38)); box((.62, .30, .05), (1.14, 1.08, .84), W, None, .012)
    for x in (.88, 1.40): box((.05, .24, .82), (x, 1.08, .41), W, None, .01)
    lathe([(.07, 0), (.11, .10), (.09, .20), (.10, .22)], mat("vinyl", (.80, .66, .40), .4), None, (1.28, 1.06, .865), n=24)
    for i in range(8): a = i * .785; capsule(.022, .010, .26, (1.28, 1.06, 1.08), mat("vinyl", (.14, .36, .16), .6), None, (2.6 * 1. + .3 * math.sin(a), .5 * math.cos(a), 0), 10)
    # door frame
    for x in (1.70, 2.82): box((.10, .22, 2.16), (x, 1.32, 1.08), cream, None, .015)
    box((1.22, .22, .10), (2.26, 1.32, 2.15), cream, None, .015); box((.95, .55, .02), (2.26, .80, .012), mat("vinyl", (.40, .28, .13), .95), None, .006)

def front_door(k):
    h = empty((2.76, 1.30, 0)); P = mat("paint", (.06, .24, .28), .4); L = 1.0
    box((L, .07, 2.06), (-L / 2, 0, 1.05), P, h, .015)
    for x in (-.27, -.73):
        for z, s in ((.42, .56), (1.08, .50)):
            for y in (-.04, .04): box((.33, .025, s), (x, y, z), P, h, .014)
        box((.33, .085, .42), (x, 0, 1.68), own("doorlight", (1, .70, .36), 1., 1.2, .4, (1, .62, .28)), h, .01)
    for y in (-.075, .075): ball(.045, (-.91, y, 1.02), BRASS(), h, n=18); disc(.055, .02, BRASS(), h, (-.91, y * .6, 1.02), 20)
    for z in (.35, 1.05, 1.80): cyl(.022, .14, (0, -.03, z), BRASS(), h, n=12)
    bake(h, rot=lambda t: (0, 0, 1.72 * k(t)))

def shot_help(D, E):
    world((.12, .10, .08), .8, (.28, .23, .17)); ta, tc = E["again"], E["call"]; to = tc + .42; hallway(ta)
    front_door(lambda t: smooth(to, to + .55, t) + ring(t - to - .55, .03, 3, 5))
    # evening street behind the door
    box((8, .1, 6), (2.8, 6.2, 2.2), mat("emit", (.17, .34, .58), emit=1.0), None, 0); box((6, 4.8, .06), (2.6, 3.8, -.03), mat("concrete", (.36, .33, .28), .9), None, 0)
    for i in range(5): box((.7, .6, 1.3 + .3 * (i % 2)), (.9 + i * .85, 5.6, .7), mat("paint", (.12, .22, .28), .8), None, .02); box((.18, .04, .24), (.9 + i * .85, 5.28, .95), mat("emit", (1, .66, .30), emit=2.5), None, 0)
    cyl(.035, 2.2, (2.78, 3.6, 1.1), DARK(), None, n=14); ball(.13, (2.78, 3.6, 2.28), mat("emit", (1, .72, .38), emit=6), None, n=20)
    # hero
    step = lambda t: smooth(ta - .02, ta + .85, t); g = person((.02, .48, 0), **HERO); up = lambda t: smooth(tc - .55, tc + .10, t); off = lambda t: smooth(ta - .05, ta + .25, t)
    bake(g.root, loc=lambda t: (lerp(.06, .34, step(t)), lerp(.48, -.12, step(t)), .045 * abs(math.sin(step(t) * math.pi * 2))), rot=lambda t: (-.05 * math.sin(math.pi * step(t)), 0, lerp(-1.75, .10, smooth(ta + .02, ta + .72, t)) + .35 * smooth(to - .1, to + .4, t)))
    g.arms(lambda t: {"L": vlerp(vlerp((-1.1, .15), (-1.45, .55), off(t)), (-.35, .30), smooth(ta + .9, tc, t)), "R": vlerp(vlerp((-.30, .20), (-1.35, .55), off(t)), (-.25, 2.72), up(t))})
    g.blink([.95, 2.3], lambda t: 1 + .15 * smooth(ta, ta + .15, t) * (1 - smooth(1.2, 1.7, t))); g.brow(lambda t: (.022 * off(t), .28 * off(t) * (1 - .6 * smooth(tc, tc + .5, t))))
    bake(g.head, rot=lambda t: (0, .10 * up(t), .06 * math.sin(t * 2.6)))
    ph = empty((-.02, -.03, -.37), g.arm["R"]); box((.055, .13, .27), (0, 0, 0), mat("paint", (.05, .20, .24), .35), ph, .022); box((.010, .10, .20), (-.030, 0, .01), mat("emit", (1, .74, .40), emit=2.2), ph, .004)
    cyl(.014, .09, (.0, .04, -.17), DARK(), ph, n=10); [ball(.011, (.030, -.03 + .03 * j, -.08), BRASS(), ph, n=8) for j in range(3)]
    # electrician arrives with the tool bag
    w = lambda t: smooth(to + .05, to + 1.05, t); s = person((2.26, 2.7, 0), style="short", beard=True, yaw=-.12, **SPARKY)
    bake(s.root, loc=lambda t: (2.24, lerp(2.75, 1.02, w(t)), .045 * abs(math.sin(w(t) * math.pi * 3))), rot=lambda t: (0, .035 * math.sin(w(t) * math.pi * 3), -.22))
    s.arms(lambda t: {"L": (-.25 - .15 * math.sin(t * 5), lerp(.25, 2.25, smooth(to + .55, to + .95, t)) + .16 * math.sin(t * 11) * smooth(to + .8, to + 1., t)), "R": (.02, .16)})
    s.blink([to + .9]); s.brow(lambda t: (.015, -.06))
    lathe([(.315, 0), (.325, .03), (.30, .13), (.20, .22), (.001, .255)], mat("vinyl", (.72, .52, .14), .5), s.head, (0, .03, .355), (-.12, 0, 0), n=32); box((.34, .20, .025), (0, -.33, .385), mat("vinyl", (.72, .52, .14), .5), s.head, .012, (.12, 0, 0))
    bag = empty((.33, -.02, .10), s.root); lea = mat("vinyl", (.36, .19, .07), .6)
    box((.20, .46, .27), (0, 0, .14), lea, bag, .045); box((.215, .48, .035), (0, 0, .25), BRASS(), bag, .008); tube([(0, -.13, .27), (0, -.10, .43), (0, .10, .43), (0, .13, .27)], .017, lea, bag, 10)
    for y, h_, m in ((-.15, .15, STEEL()), (-.05, .19, BRASS()), (.06, .13, STEEL()), (.16, .17, CREAMY())): cyl(.020, h_, (.045, y, .28 + h_ / 2), m, bag, n=12)
    for y in (-.12, .12): box((.02, .05, .16), (-.105, y, .15), BRASS(), bag, .005)
    area((-2.0, -3.6, 2.7), (.1, .1, .9), 230, (1, .84, .64), 1.5); area((3.9, -2.8, 2.3), (1.9, .8, .9), 150, (.72, .86, 1), 1.3); area((.2, .8, 3.0), (.2, 0, .9), 60, (1, .76, .48), .9)
    warm = area((2.26, -.7, 2.75), (2.26, 1.2, .8), 10, (1, .66, .32), .8); bake_energy(warm, lambda t: 20 + 95 * smooth(to, to + .6, t)); area((2.4, 3.6, 2.4), (2.26, 1.2, 1.0), 110, (1, .62, .28), .6)
    dust((1.0, -.6, 1.4), (1.8, .6, .9), 24, 17, size=.006)
    k = lambda t: smooth(tc + .18, tc + 1.15, t); j = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.28 + .15 * j(t), -3.25, 1.38), (1.70 + .12 * j(t), -2.62 + .12 * j(t), 1.22), k(t)), lambda t: vlerp((.08, .3, .92), (2.24, 1.0, .82), k(t)), 45, 3.6,
           lambda t: vlerp((.25, 0, 1.2), (2.24, 1.0, 1.1), k(t)), shake=.005)


def shot_close(D, E):
    """Lever at rest; after the voice stops the event rewinds to the exact first frame of the hook, so the loop restarts in the swing."""
    world((.05, .10, .12), .8, (.16, .22, .24)); tf, tl = E["fire"], E["lever"]; tb = max(tl + .45, D - 1.0); last = D - 1 / 24
    back = lambda t: smooth(tb, last, t)
    ang = lambda t: lerp(OFF, HOOK_ANG, back(t)) + ring(t - tl, .07, 6, 7) * (1 - back(t))
    lamp = lambda t: lerp(1.25 - .75 * smooth(tf, tl - .1, t) + .10 * wob(t, 4, 3) * (1 - smooth(tl - .4, tl, t)), 1., back(t))
    bank(ang, lambda t: ring(t - tl, .05, 7, 6), lamp)
    # a last ember-coloured glimmer behind the lever that fades out: the fire that never started
    e = point((.20, -.16, .34), 0, (1, .50, .14), .06); bake_energy(e, lambda t: 5.0 * (1 - smooth(tf, tl - .3, t)) * (1 + .35 * wob(t, 9, 5)))
    g = point((-.9, -1.05, .1), 0, (1, .80, .55), .05); bake(g, loc=lambda t: (lerp(-1.0, 1.0, smooth(tf + .5, tl + .5, t)), -1.05, .12)); bake_energy(g, lambda t: 4.5 * smooth(tf + .4, tf + .9, t) * (1 - smooth(tl, tb + .4, t)))
    k = lambda t: smooth(0, tb, t)
    camera(lambda t: vlerp(vlerp((.34, -2.34, .46), (.12, -2.02, .32), k(t)), HOOK_CAM, back(t)), lambda t: vlerp(vlerp((0, -.20, -.20), (0, -.25, -.25), k(t)), HOOK_AIM, back(t)), 45, 4.0,
           lambda t: (0, .16 - .72 * math.cos(ang(t)), .72 * math.sin(ang(t))), shake=.002)

def hot_copper(k):
    """Opaque copper that glows deeper amber with k = 0..9; shading of the strands stays visible."""
    return own("hotcopper%d" % k, (.62, .27, .10), 1., .10 * k, .36, (1, .30, .03))

def layer_path(d, off):
    """Centre line of one bonded layer, offset by off at right angles to the bent strip."""
    out = []
    for i in range(9):
        u = i / 8; tx = -1.9 * d * u ** .9; tz = .64 - .5 * d * d; q = math.hypot(tx, tz)
        out.append((-.12 - d * u ** 1.9 + off * tz / q, 0, -.94 + tz * u - off * tx / q))
    return out

def bimetal_layers(B, hot=None):
    """Strip of two thick bonded metals: steel grey on the left (latch side), brass on the right, dark seam between.
    hot: times at which the strip gets one step warmer; the base colours stay visible."""
    edges = [0.] + list(hot or [])
    for k, t0 in enumerate(edges):
        t1 = edges[k + 1] if k + 1 < len(edges) else 1e9
        for j, (off, col, glow) in enumerate(((.054, (.86, .50, .10), .045), (-.006, (.30, .36, .43), .018))):
            m = own("bilayer_%d_%d" % (j, k), col, 1., glow * k, .36, (1, .34, .05))
            o = strap([layer_path(0, off), layer_path(BMAX, off)], .18, m, None, .052)
            bake_keys(o, [lambda t: B(t) / BMAX])
            if hot: show_from(o, t0, t1)
    seam = strap([layer_path(0, .024), layer_path(BMAX, .024)], .188, mat("vinyl", (.012, .012, .014), .7), None, .010)
    bake_keys(seam, [lambda t: B(t) / BMAX])
    box((.24, .26, .10), (-.10, .02, -.975), STEEL(), None, .012); box((.036, .24, .16), (-.004, .02, -.87), BRASS(), None, .008)
    for x in (-.17, -.03): bolt(x, -.975, -.12, .030)
    s = cyl(.026, .05, (-.17, 0, -.325), BRASS(), None, (0, math.pi / 2, 0), 18)
    bake(s, loc=lambda t: (-.170 - B(t) * .93, 0, -.325 - .5 * B(t) ** 2))

def mech_layers(L, A, V, B=None, hot=None):
    """Open breaker like mech(), with the clearly two-coloured bimetal strip."""
    case(); terminals(); chute(); contact_arm(A); latch_part(L); magnet(lambda t: FINGER * math.sin(L(t)))
    bimetal_layers(B or (lambda t: 0.), hot)
    toggle(empty((-.56, 0, .92)), V); bolt(-.56, .92, -.235, .060)
    cyl(.05, .30, (-.56, .16, .92), STEEL(), None, (math.pi / 2, 0, 0), 20)

def wisp(c, h, drift, amount, n=26, seed=0):
    """One thin continuous curl of grey smoke rising from c."""
    ms = [puff_mat((.50, .50, .52), 1., .62, seed + j) for j in range(4)]
    for i in range(n):
        o = ball(1, c, ms[i % 4], None, n=16); o.visible_shadow = False
        def u(t, i=i): return (t * .38 + i / n) % 1
        def loc(t, u=u):
            q = u(t); return (c[0] + drift * q + .045 * q * math.sin(9 * q - 2.2 * t), c[1] - .03 * q, c[2] + h * q)
        def scl(t, u=u):
            q = u(t); r = (.014 + .040 * q) * min(1, q * 10, (1 - q) * 4) * clamp(amount(t)); return (r, r, r * 1.9)
        bake(o, loc=loc, scale=scl)

def hot_cable(t0, t1):
    """Dark insulated cable in the wall, bared in the middle to twisted copper strands which heat up between t0 and t1."""
    skin, char = mat("vinyl", (.055, .050, .055), .5), mat("vinyl", (.014, .012, .012), .75)
    upper = [(1.40, -.38, 1.58), (1.405, -.38, 1.66), (1.44, -.36, 2.10), (1.44, -.36, 2.96)]
    lower = [(1.428, -.38, 1.28), (1.44, -.38, 1.15), (1.42, -.37, .85), (1.30, -.36, .68)]
    tube(upper, .048, skin); tube(lower, .048, skin)
    # molten, ragged ends of the insulation
    for x, z, s in ((1.40, 1.585, 1), (1.428, 1.275, -1)):
        lathe([(.040, -.022), (.054, -.014), (.058, .004), (.053, .022), (.046, .028)], char, None, (x, -.38, z), (0, .05 * s, 0), n=24)
        for a in (-2.4, -1.5, -.7): ball(.016, (x + .046 * math.cos(a), -.38 + .046 * math.sin(a), z - s * .020), char, None, (1, .7, 1.7), n=12)
    # copper strands: one opaque step after the other, hotter each time
    core = [(1.40 + .028 * i / 29 + .010 * math.sin(math.pi * i / 29), -.38, 1.60 - .34 * i / 29) for i in range(30)]
    times = [0.] + [lerp(t0, t1, i / 8) for i in range(9)]
    for k, a in enumerate(times):
        o = rope([core], hot_copper(k), .040, strands=6, sides=8); show_from(o, a, times[k + 1] if k < 9 else 1e9)
    for x, z, dx, dz in ((1.450, 1.50, .045, .055), (1.392, 1.36, -.045, -.050)):
        tube([(x, -.405, z), (x + dx * .7, -.425, z + dz * .4), (x + dx, -.430, z + dz)], .0065, COPPER(), sides=8)
    # the glow creeps outwards along the insulation
    em = own("embershell", (.30, .09, .015), .10, 1.0, .6, (1, .30, .03))
    for k in range(9):
        r, reach, ts = .0505 + .0012 * k, .06 + .055 * k, lerp(t0 + .1, t1, k / 8)
        up = [(1.40, -.38, 1.58), (1.405, -.38, 1.66)] if reach > .09 else [(1.40, -.38, 1.58)]
        q = (reach - .08) / .44; up.append((lerp(1.405, 1.44, q), lerp(-.38, -.36, q), 1.58 + reach) if reach > .09 else (1.404, -.38, 1.58 + reach))
        dn = [(1.428, -.38, 1.28), (1.44, -.38, 1.15)] if reach > .14 else [(1.428, -.38, 1.28)]
        q = (reach - .13) / .30; dn.append((lerp(1.44, 1.42, q), lerp(-.38, -.37, q), 1.28 - reach) if reach > .14 else (1.428 + .012 * reach / .13, -.38, 1.28 - reach))
        for path in (up, dn):
            o = tube(path, r, em); o.visible_shadow = False; show_from(o, ts)

def holding_hand(move):
    """Rounded mitten hand holding the raised lever: fingers over it, thumb below, forearm coming up from the bench."""
    r = empty((0, 0, 0)); K, C = mat("vinyl", (.70, .37, .23), .45), mat("vinyl", HERO["coat"], .5); a = .25
    ball(.20, (-1.22, 0, 1.29), K, r, (.92, 1.12, 1.15), (0, .3, 0), 32)
    for y in (-.145, -.048, .048, .145): capsule(.075, .064, .18, (-1.07, y, 1.47), K, r, (0, -.97, 0), 18)
    ball(.135, (-1.13, 0, 1.42), K, r, (1, 1.45, .95), n=24)
    capsule(.088, .070, .20, (-1.18, -.07, 1.14), K, r, (0, -1.02, 0), 20)
    capsule(.140, .150, .30, (-1.24, 0, 1.16), K, r, (0, a, 0), 24)
    lathe([(.170, 0), (.215, .015), (.225, .07), (.215, .13), (.165, .15)], mat("vinyl", HERO["shirt"], .5), r, (-1.325, 0, .85), (0, a, 0), n=36)
    capsule(.195, .24, 2.2, (-1.325, 0, .85), C, r, (0, a, 0), 32)
    for i in range(2): ball(.022, (-1.335 - .035 * i, -.205, .74 - .13 * i), BRASS(), r, n=12)
    bake(r, loc=move); return r

def hold_set():
    """Sunny utility room for the 'hold' shot: pale blue tiles, wooden bench, bright window with a sill above the breaker."""
    stage((.46, .28, .13), (.55, .62, .64), 2.2, -1.12); cream, W = CREAMY(), WOOD()
    ta, tb_ = mat("paint", (.34, .54, .62), .4), mat("paint", (.44, .62, .68), .4)
    for i in range(10):
        for j in range(7): box((.485, .05, .325), (-1.95 + i * .50, 2.08, -.94 + j * .34), ta if (i * 3 + j * 5) % 7 < 4 else tb_, None, .012)
    box((5.2, .40, .08), (.4, 1.92, 1.38), W, None, .015)
    box((4.4, .05, 2.3), (.5, 2.08, 2.60), mat("emit", (.30, .56, .88), emit=1.15), None, 0)
    for x in (-1.60, -.35, .90, 2.15): box((.10, .12, 2.3), (x, 2.0, 2.58), cream, None, .015)
    for z in (1.50, 2.62): box((4.5, .12, .10), (.5, 2.0, z), cream, None, .015)
    # a plant, a jar and a small brass can on the sill
    lathe([(.12, 0), (.17, .24), (.19, .24), (.19, .30)], mat("vinyl", (.72, .56, .34), .6), None, (.25, 1.84, 1.42), n=24)
    for j in range(7):
        a = j * .9; ball(.13, (.25 + .15 * math.cos(a), 1.82 + .08 * math.sin(a), 1.85 + .07 * (j % 3)), mat("vinyl", (.13, .36, .14), .5), None, (.55, .35, 1.4), (0, .6 * math.cos(a), 0), 14)
    lathe([(.13, 0), (.15, .03), (.15, .27), (.11, .32), (.11, .38)], mat("vinyl", (.10, .34, .38), .4), None, (1.25, 1.84, 1.42), n=24); cyl(.125, .05, (1.25, 1.84, 1.82), BRASS(), None, n=24)
    lathe([(.13, 0), (.13, .22), (.10, .27), (.04, .30)], BRASS(), None, (-.62, 1.84, 1.42), n=24)
    # screwdrivers and a coil of wire on the bench
    for x, y, h, c in ((-1.05, 1.25, .95, (.72, .48, .10)), (-1.30, 1.05, .78, (.10, .32, .36))):
        cyl(.075, h * .5, (x, y, -1.12 + h * .25), mat("vinyl", c, .4), None, n=20); cyl(.022, h * .6, (x, y, -1.12 + h * .75), STEEL(), None, n=14)

def lever_grip(turn, move, open_):
    """Rounded mitten hand built in the lever's own coordinates (lever along local -X from its pivot), so it cannot drift off the lever.
    turn(t): same angle as the lever; move(t): offset when the hand leaves; open_(t): 0 closed grip .. 1 fingers spread."""
    r = empty((-.56, 0, .92)); K, C = mat("vinyl", (.70, .37, .23), .45), mat("vinyl", HERO["coat"], .5)
    def loc(t):
        m = move(t); return (-.56 + m[0], m[1], .92 + m[2])
    bake(r, loc=loc, rot=lambda t: (0, turn(t), 0))
    ball(.17, (-.70, 0, .01), K, r, (.86, 1.32, 1.12), n=32)
    ball(.105, (-.72, 0, .135), K, r, (1, 2.0, .92), n=26)
    # four fingers closed over the top of the lever
    f = empty((-.70, 0, .170), r)
    for y in (-.156, -.052, .052, .156): capsule(.068, .060, .17, (0, y, 0), K, f, (0, -1.45, 0), 18)
    bake(f, rot=lambda t: (0, -.95 * open_(t), 0))
    # thumb pressing up from below
    ball(.100, (-.72, -.05, -.125), K, r, n=22)
    h = empty((-.72, -.08, -.172), r); capsule(.078, .064, .22, (0, 0, 0), K, h, (0, -math.pi / 2, 0), 20)
    bake(h, rot=lambda t: (0, .60 * open_(t), 0))
    # wrist, cuff and sleeve coming up from the lower left
    a = empty((-.72, 0, 0), r, (0, .42 - ON, 0))
    capsule(.125, .130, .36, (0, 0, 0), K, a, n=24)
    lathe([(.150, 0), (.205, .015), (.215, .07), (.205, .13), (.150, .15)], mat("vinyl", HERO["shirt"], .5), a, (0, 0, -.47), n=36)
    capsule(.180, .230, 2.0, (0, 0, -.52), C, a, n=32)
    for i in range(2): ball(.022, (.02, -.190 - .003 * i, -.64 - .13 * i), BRASS(), a, n=12)
    return r

def rocker_angle(l):
    """Turn of the rocker (pivot -.24, .36; lower arm .30) that keeps its roller touching the right flank of the latch at latch angle l."""
    dx, dz = -.24 - LX, .36 - LZ
    return math.asin(clamp((dx * math.cos(l) + dz * math.sin(l) - .069) / .30, -.98, .98)) - l

def limb(p, q, w0, w1, depth, m, parent):
    """Flat tapered bar in the XZ plane from p to q (half widths w0, w1)."""
    dx, dz = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dz); nx, nz = -dz / n, dx / n
    return prism([(p[0] - nx * w0, p[1] - nz * w0), (q[0] - nx * w1, q[1] - nz * w1), (q[0] + nx * w1, q[1] + nz * w1), (p[0] + nx * w0, p[1] + nz * w0)], depth, m, parent, bevel=.006)

def latch_free(L):
    """Same vermilion latch as latch_part(), without the link to the plunger: here the rocker knocks it aside."""
    R = SAFE(); e = empty((LX, 0, LZ))
    prism([(-.05, -.05), (.05, -.05), (.055, .27), (.10, .30), (.155, .36), (.16, .444), (.11, .460), (.045, .470),
           (.034, .52), (.030, FINGER), (-.030, FINGER), (-.036, .52), (-.055, .42)], .11, R, e, bevel=.010)
    disc(.088, .13, R, e); disc(.054, .11, R, e, (0, 0, FINGER)); bolt(0, 0, -.08, .046, e)
    cyl(.024, .16, (0, -.01, FINGER), BRASS(), e, (math.pi / 2, 0, 0), 16)
    bake(e, rot=lambda t: (0, -L(t), 0))
    cyl(.034, .30, (LX, .14, LZ), STEEL(), None, (math.pi / 2, 0, 0), 20)
    s = spring(.045, .30, 6, STEEL(), .010, None, (-.725, 0, -.20), (0, math.pi / 2, 0))
    bake(s, scale=lambda t: (1, 1, max(.3, (.305 - .30 * math.sin(L(t))) / .30)))

def magnet_pull(L):
    """Coil that PULLS: a steel armature plate left of the coil snaps right onto the coil face; its rod drags the top of a
    pivoted rocker with it, and the rocker's lower end swings left and knocks the latch aside. Everything follows the latch angle L(t)."""
    q, face = (0, math.pi / 2, 0), (math.pi / 2, 0, 0); K = CREAMY(); bright = mat("metal", (.72, .75, .78), .24)
    # spool, winding and yoke: same coil as in the other shots
    cyl(.092, .50, (.34, 0, .60), K, None, q, 28)
    for x in (.10, .58): cyl(.170, .034, (x, 0, .60), K, None, q, 36); cyl(.110, .050, (x, 0, .60), BRASS(), None, q, 28)
    spring(.122, .41, 9.5, COPPER(), .0225, None, (.135, 0, .60), q)
    box((.60, .24, .035), (.34, .06, .80), STEEL(), None, .008); box((.035, .24, .38), (.635, .06, .63), STEEL(), None, .008)
    for x in (.16, .52): bolt(x, .80, -.055, .03, None, None, 1.2)
    # rocker: brass two-armed lever in front of the latch plane
    px, pz, c, g0 = -.24, .36, .25, -.15
    a0 = rocker_angle(0.); full = rocker_angle(TIP) - a0
    turn = lambda t: min(rocker_angle(L(t)) - a0, full)
    low, top = (-.30 * math.sin(a0), -.30 * math.cos(a0)), (c * math.sin(g0), c * math.cos(g0))
    r = empty((px, 0, pz)); f = empty((0, -.13, 0), r); M = BRASS()
    limb((0, 0), low, .046, .030, .036, M, f); limb((0, 0), top, .046, .030, .036, M, f)
    disc(.064, .044, M, f); disc(.040, .040, M, f, (top[0], 0, top[1]), 28); disc(.040, .040, M, f, (low[0], 0, low[1]), 28)
    bolt(0, 0, -.030, .040, f, STEEL(), .5)
    cyl(.035, .16, (low[0], -.07, low[1]), bright, r, face, 24)          # roller against the latch
    cyl(.018, .20, (top[0], -.07, top[1]), bright, r, face, 18)          # pin through the eye of the rod
    bake(r, rot=lambda t: (0, turn(t), 0))
    cyl(.026, .42, (px, .06, pz), STEEL(), None, face, 20); box((.17, .06, .17), (px, .245, pz), SHELL(), None, .015)
    # armature: plate, rod and steel core; at full travel the plate sits on the coil face (x = .075)
    reach = lambda t: c * (math.sin(g0 + turn(t)) - math.sin(g0 + full))
    p = empty((0, 0, .60)); eye = px + c * math.sin(g0 + full)
    cyl(.132, .046, (.051, 0, 0), bright, p, q, 40); cyl(.062, .030, (.016, 0, 0), M, p, q, 24)
    cyl(.048, .34, (.24, 0, 0), STEEL(), p, q, 24)
    cyl(.022, .051 - eye, ((.051 + eye) / 2, 0, 0), STEEL(), p, q, 18)
    box((.050, .070, .120), (eye, 0, 0), STEEL(), p, .010)
    bake(p, loc=lambda t: (reach(t), 0, .60))

def mech_pull(L, A, V):
    """Open breaker like mech_layers(), with the pulling armature and rocker instead of the direct link."""
    case(); terminals(); chute(); contact_arm(A); latch_free(L); magnet_pull(L)
    bimetal_layers(lambda t: 0.)
    toggle(empty((-.56, 0, .92)), V); bolt(-.56, .92, -.235, .060)
    cyl(.05, .30, (-.56, .16, .92), STEEL(), None, (math.pi / 2, 0, 0), 20)
