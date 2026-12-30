"""Scenes of car-gear-p-lock, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
CASEC = (.05, .21, .24)
KNOBC = (.02, .17, .20)
PITCH = 2 * math.pi / 10
HALF = math.pi / 2
HOOK_LOC, HOOK_TGT = (.10, -1.95, -.32), (.0, -.15, -.37)
KNOB_START, KNOB_SPEED = -.30, .384


# --- small helpers -----------------------------------------------------------
def lit(c, s, e=1.):
    """Key, fill and top light whose distance and power follow the subject size s."""
    x, y, z = c
    area((x - 2.4 * s, y - 3.2 * s, z + 1.3 * s), c, 105 * e * s * s, (1, .89, .75), 1.1 * s)
    area((x + 2.8 * s, y - 2.4 * s, z + .4 * s), c, 58 * e * s * s, (.55, .78, 1), 1.4 * s)
    area((x + .5 * s, y - 1.0 * s, z + 2.9 * s), c, 60 * e * s * s, (1, .74, .46), 1.2 * s)

def pin(r, h, loc, m, parent=None, n=24):
    """Cylinder with its axis towards the camera."""
    return cyl(r, h, loc, m, parent, (HALF, 0, 0), n)

def bolt(loc, r, parent=None, m=None):
    lathe([(r * 1.25, 0), (r * 1.25, r * .25), (r, r * .3), (r, r * .9), (r * .8, r)], m or BRASS(), parent, loc, (HALF, 0, 0), n=6, sharp=True)

def letterp(h, parent, loc, depth=.05):
    """Raised capital P, h tall."""
    m = own("pcream", (.95, .86, .68), 1., .45, .3)
    arc = [math.radians(-90 + 180 * i / 20) for i in range(21)]
    outer = [(-.2, -.10)] + [(.06 + .30 * math.cos(a), .20 + .30 * math.sin(a)) for a in arc] + [(-.2, .5)]
    inner = [(-.10, .09)] + [(.06 + .11 * math.cos(a), .20 + .11 * math.sin(a)) for a in arc] + [(-.10, .31)]
    plate([(x * h, z * h) for x, z in outer], [(x * h, z * h) for x, z in inner], depth, m, parent, loc, .012 * h)
    prism([(-.30 * h, -.5 * h), (-.08 * h, -.5 * h), (-.08 * h, .5 * h), (-.30 * h, .5 * h)], depth + .004, m, parent, loc, bevel=.012 * h)

def knob(parent, loc=(0, 0, 0), s=1.):
    """The shift knob: round, petrol, brass ring, cream P. Radius .6 at s=1, face at y=-.14."""
    k = empty(loc, parent); k.scale = (s, s, s)
    lathe([(.001, -.35), (.28, -.34), (.48, -.22), (.585, -.06), (.60, .02), (.60, .08), (.57, .125), (.53, .14), (.001, .14)], mat("vinyl", KNOBC, .22), k, rot=(HALF, 0, 0), n=72)
    lathe([(.535, .10), (.535, .16), (.553, .176), (.580, .166), (.594, .10)], BRASS(), k, rot=(HALF, 0, 0), n=72)
    letterp(.90, k, (-.027, -.155, .06))
    return k

def hand(parent, loc, rot, s=1., arm=1.6):
    """Toy hand: thumb tip at the origin, arm running down local -Z."""
    h = empty(loc, parent, rot); h.scale = (s, s, s); K = mat("vinyl", SKIN, .42)
    capsule(.125, .15, .55, (0, 0, 0), K, h, n=30)
    ball(.085, (0, -.098, -.005), mat("vinyl", (.93, .66, .52), .25), h, (.85, .42, 1.05))
    ball(.27, (0, .14, -.74), K, h, (1.08, .78, 1.05))
    for x in (-.27, -.09, .09, .27): capsule(.085, .095, .34, (x, .30, -.44), K, h, n=18)
    lathe([(.20, -1.12), (.245, -1.10), (.255, -1.02), (.245, -.94), (.20, -.92)], mat("vinyl", HERO["shirt"], .5), h, (0, .12, 0), n=30)
    capsule(.25, .31, arm, (0, .12, -1.16), mat("vinyl", HERO["coat"], .5), h, n=30)
    for z in (-1.3, -1.42): ball(.03, (.05, -.135, z), BRASS(), h, n=12)
    return h

# --- the parking mechanism ----------------------------------------------------
# Wheel centre at the origin, radius 1, ten teeth. A gap lies under the pawl when th = 0, a tooth when th = half a pitch.
def outline(n, r, tooth):
    p = []
    for i in range(n):
        for f, q in ((0, 1 - tooth), (.25, 1 - tooth), (.35, 1), (.65, 1), (.75, 1 - tooth)):
            a = 2 * math.pi * (i + f + .5) / n; p.append((r * q * math.cos(a), r * q * math.sin(a)))
    return p

def tooth_lift(th):
    """Smallest pawl angle that the tooth under the tip allows."""
    u = th / PITCH; e = abs(u - math.floor(u + .5)); return .235 * smooth(.09, .16, e)

def cam_lift(s):
    """Pawl angle given by the cam when the rod is at s (0 out, 1 Park)."""
    r = .06 + .32 * clamp((.03 + .62 * s) / .45); return math.asin(clamp((.38 - r) / .8, 0, .5))

def cam_at(d, s):
    """Cam position: follows the rod until the pawl stops it."""
    r = .38 - .8 * math.sin(d); v = ((r - .06) / .32 * .45 - .03) / .62
    return min(s, lerp(v, 1., clamp(1 - d / .05)))

def rod_in(t, b):
    """Rod that brings the pawl on the teeth and then drops it into the gap arriving at b."""
    return .28 * smooth(b - 1.0, b - .45, t) + .72 * smooth(b - .30, b - .04, t)

def mech(th, rod, dl=None, loc=(0, 0, 0), scale=1., parent=None):
    """Opened gearbox: toothed wheel, vermilion pawl, cam, spring and rod in a cut housing."""
    root = empty(loc, parent); root.scale = (scale, scale, scale)
    dl = dl or (lambda t: max(cam_lift(rod(t)), tooth_lift(th(t))))
    P, P2 = mat("paint", CASEC, .45), mat("paint", (.03, .13, .15), .5)
    # housing
    plate(rrect(4.9, 3.1, .40), rrect(4.5, 2.7, .25), 1.06, P, root, (-1.1, .33, .2))
    plate(rrect(4.86, 3.06, .39), rrect(4.54, 2.74, .26), .03, BRASS(), root, (-1.1, -.21, .2), .008)
    box((4.7, .1, 2.9), (-1.1, .88, .2), P, root, .01)
    for x in (-3.0, -2.35, -1.7, 1.0): box((.09, .14, 2.6), (x, .78, .2), P2, root, .02)
    for z in (-.75, 1.35): box((4.4, .12, .08), (-1.1, .78, z), P2, root, .02)
    for x in (-3.1, -2.1, -1.1, -.1, .9):
        for z in (-1.25, 1.65): bolt((x, -.22, z), .055, root, DARK())
    for x, z in ((-3.45, 1.0), (-3.45, -.5), (1.25, .9), (1.25, -.5)): bolt((x, -.22, z), .055, root, DARK())
    lathe([(.30, 0), (.50, .02), (.50, .16), (.44, .20), (.30, .20)], BRASS(), root, (0, .84, 0), (HALF, 0, 0))
    # toothed wheel
    W = empty((0, 0, 0), root); bake(W, rot=lambda t: (0, th(t), 0)); out = outline(10, 1., .24)
    plate(out, [(.54 * math.cos(math.atan2(z, x)), .54 * math.sin(math.atan2(z, x))) for x, z in out], .30, STEEL(), W, bevel=.018)
    plate([(.70 * math.cos(q * PITCH / 4), .70 * math.sin(q * PITCH / 4)) for q in range(40)], [(.50 * math.cos(q * PITCH / 4), .50 * math.sin(q * PITCH / 4)) for q in range(40)], .36, DARK(), W, bevel=.015)
    for i in range(5):
        a = 2 * math.pi * i / 5 + .3
        box((.44, .16, .13), (.36 * math.cos(a), 0, .36 * math.sin(a)), STEEL(), W, .025, (0, -a, 0))
        bolt((.60 * math.cos(a + .6), -.18, .60 * math.sin(a + .6)), .045, W)
    pin(.21, .42, (0, 0, 0), BRASS(), W); pin(.10, 1.2, (0, .34, 0), DARK(), W); bolt((0, -.27, 0), .09, W, STEEL())
    # pawl, the only vermilion part
    A = empty((-.95, 0, 1.15), root); bake(A, rot=lambda t: (0, -dl(t), 0))
    prism([(-.80, -.10), (-.25, -.16), (0, -.20), (.45, -.14), (.66, -.09), (.77, -.13), (.85, -.335), (.88, -.355), (1.02, -.355), (1.05, -.335), (1.13, -.13), (1.20, -.02),
           (1.22, .09), (1.17, .16), (1.08, .20), (.90, .205), (.45, .17), (.20, .24), (0, .26), (-.20, .22), (-.45, .10), (-.78, .06), (-.85, .02), (-.86, -.05)], .27, SAFE(), A, bevel=.028)
    pin(.19, .33, (0, 0, 0), SAFE(), A, 32); lathe([(.12, 0), (.14, .01), (.14, .04), (.12, .05)], BRASS(), A, (0, -.165, 0), (HALF, 0, 0), n=28); bolt((0, -.20, 0), .07, A, DARK())
    pin(.09, 1.0, (-.95, .36, 1.15), DARK(), root); lathe([(.24, 0), (.20, .30), (.14, .34)], P2, root, (-.95, .84, 1.15), (HALF, 0, 0), n=28)
    # rod, spring and cam
    xr, xc = (lambda t: -3.22 + .62 * rod(t)), (lambda t: -1.67 + .62 * cam_at(dl(t), rod(t)))
    R = empty((-3.22, 0, .66), root); bake(R, loc=lambda t: (xr(t), 0, .66)); X = (0, HALF, 0)
    cyl(.05, 2.0, (.50, 0, 0), STEEL(), R, X, 20); cyl(.24, .07, (.02, 0, 0), BRASS(), R, X, 32); cyl(.12, .16, (-.08, 0, 0), DARK(), R, X, 24)
    C = empty((-1.67, 0, .66), root); bake(C, loc=lambda t: (xc(t), 0, .66))
    lathe([(.001, -.80), (.31, -.80), (.36, -.78), (.38, -.74), (.38, -.47), (.365, -.42), (.21, -.20), (.09, -.03), (.06, 0), (.001, 0)], BRASS(), C, rot=X, n=48)
    for z in (-.69, -.58): lathe([(.37, z - .02), (.388, z - .015), (.388, z + .015), (.37, z + .02)], DARK(), C, rot=X, n=48)
    sp = spring(.21, .69, 6, STEEL(), .036, root, (-3.16, 0, .66), X)
    bake(sp, loc=lambda t: (xr(t) + .06, 0, .66), scale=lambda t: (1, 1, max(.2, (xc(t) - .80 - xr(t) - .06) / .69)))
    box((1.65, .92, .08), (-2.05, .38, .24), P2, root, .02); cyl(.13, .34, (-3.45, 0, .66), BRASS(), root, X, 28)
    # small return spring that keeps the pawl away outside Park
    tail = lambda t: 1.15 - .64 * math.sin(dl(t)) + .085 * math.cos(dl(t))
    rs = spring(.085, .32, 5, STEEL(), .016, root, (-1.59, 0, 1.23))
    bake(rs, loc=lambda t: (-.95 - .64 * math.cos(dl(t)), 0, tail(t)), scale=lambda t: (1, 1, max(.1, (1.55 - tail(t)) / .32)))
    return dict(root=root, wheel=W, pawl=A, rod=R)

def roadwheel(r, th, loc, parent=None):
    """Toy car wheel facing the camera, turned by th."""
    e = empty(loc, parent); s = r / .8; e.scale = (s, s, s); bake(e, rot=lambda t: (0, th(t), 0)); X = (HALF, 0, 0); T = mat("vinyl", (.035, .036, .042), .65)
    lathe([(.001, -.2), (.60, -.2), (.72, -.22), (.785, -.13), (.785, .13), (.72, .22), (.60, .20), (.555, .10), (.001, .10)], T, e, rot=X, n=56)
    for i in range(24): q = 2 * math.pi * i / 24; box((.05, .30, .10), (.775 * math.cos(q), 0, .775 * math.sin(q)), T, e, .012, (0, -q, 0))
    lathe([(.60, .19), (.60, .212), (.66, .226), (.68, .20)], mat("vinyl", (.85, .77, .60), .4), e, rot=X, n=56)
    lathe([(.42, .08), (.44, .17), (.52, .19), (.56, .16), (.56, .08)], STEEL(), e, rot=X, n=56)
    for i in range(5):
        a = 2 * math.pi * i / 5; box((.42, .08, .13), (.28 * math.cos(a), -.14, .28 * math.sin(a)), STEEL(), e, .03, (0, -a, 0)); bolt((.17 * math.cos(a + .63), -.17, .17 * math.sin(a + .63)), .028, e)
    pin(.13, .16, (0, -.15, 0), BRASS(), e)
    return e

def chain(a, b, r, th, y, parent=None):
    """Roller chain around two equal sprockets at a and b (x, z), driven by the angle th."""
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L; nx, nz = -uz, ux; H = math.pi * r; T = 2 * L + 2 * H
    def at(s, yy):
        s = s % T
        if s < L: return (a[0] + nx * r + ux * s, yy, a[1] + nz * r + uz * s)
        if s < L + H: q = (s - L) / r; return (b[0] + r * (nx * math.cos(q) + ux * math.sin(q)), yy, b[1] + r * (nz * math.cos(q) + uz * math.sin(q)))
        if s < 2 * L + H: q = s - L - H; return (b[0] - nx * r - ux * q, yy, b[1] - nz * r - uz * q)
        q = (s - 2 * L - H) / r; return (a[0] - r * (nx * math.cos(q) + ux * math.sin(q)), yy, a[1] - r * (nz * math.cos(q) + uz * math.sin(q)))
    for o in (-.05, .05): tube([at(T * i / 60, y + o) for i in range(61)], .022, DARK(), parent, 8)
    n = 42
    for i in range(n):
        c = cyl(.046, .15, at(T * i / n, y), BRASS(), parent, (HALF, 0, 0), 10); bake(c, loc=lambda t, i=i: at(r * th(t) + T * i / n, y))

def drive(M, th, c2, r, parent=None, y=-.44):
    """Sprockets and chain from the toothed wheel M (built at the parent's origin) to a road wheel at c2."""
    pin(.09, .40, (0, -.36, 0), STEEL(), M["wheel"]); gear(.31, .07, 14, STEEL(), M["wheel"], (0, y, 0)); bolt((0, y - .08, 0), .07, M["wheel"])
    w = roadwheel(r, th, (c2[0], 0, c2[1]), parent); k = .8 / r
    pin(.09 * k, .40 * k, (0, -.34 * k, 0), STEEL(), w); gear(.31 * k, .07 * k, 14, STEEL(), w, (0, y * k, 0)); bolt((0, (y - .08) * k, 0), .07 * k, w)
    chain((0, 0), c2, .30, th, y, parent); return w

def steering(loc, rot, r, parent=None):
    e = empty(loc, parent, rot)
    tube([(r * math.cos(2 * math.pi * i / 28), r * math.sin(2 * math.pi * i / 28), 0) for i in range(29)], r * .10, mat("wood", (.24, .10, .04), .35), e, 12)
    for i in range(3): a = 2 * math.pi * i / 3 + HALF; box((r * .9, r * .16, r * .06), (r * .5 * math.cos(a), r * .5 * math.sin(a), 0), STEEL(), e, .004, (0, 0, a))
    cyl(r * .24, r * .16, (0, 0, .01), BRASS(), e, n=24); cyl(r * .10, r * 2.2, (0, 0, -r * 1.1), DARK(), e, n=16)
    return e

# --- console set shared by the hook and the last shot ---------------------------
def console(kz, th, rod, thumb, glow, dl=None):
    """Cream console, sliding P knob with the thumb, opened gearbox window beneath. thumb(t): 0 on the knob, 1 away."""
    world((.32, .22, .13), .75, (.55, .42, .28)); CR, WD = mat("paint", (.76, .62, .42), .5), mat("wood", (.30, .14, .055), .4, scale=3)
    plate(rrect(5, 7, .1), rrect(1.90, 1.36, .14), .14, CR, None, (0, .36, -1.65))
    plate(rrect(2.06, 1.52, .21), rrect(1.88, 1.34, .13), .07, BRASS(), None, (0, .27, -1.65), .015)
    for x in (-.86, 0, .86):
        for z in (-.935, -2.365): bolt((x, .235, z), .022, None, DARK())
    plate(rrect(.52, 1.30, .22), rrect(.32, 1.10, .15), .05, BRASS(), None, (0, .275, .02), .012); prism(rrect(.34, 1.12, .15), .02, DARK(), None, (0, .285, .02))
    for sg in (-1, 1):
        box((.62, .08, 5.6), (sg * 1.42, .27, -.9), WD, None, .03); box((.035, .06, 5.6), (sg * 1.09, .27, -.9), BRASS(), None, .01)
        for i in range(15): capsule(.011, .011, .055, (sg * .97, .285, .95 - i * .125), mat("vinyl", (.30, .14, .05), .6), None, n=8)
    for i in range(13): capsule(.011, .011, .055, (-.69 + i * .11, .285, -.80), mat("vinyl", (.30, .14, .05), .6), None, (0, HALF, 0), 8)
    for i in range(4):
        pin(.048, .05, (.78, .28, .42 - i * .24), BRASS(), None, 20); ball(.034, (.78, .25, .42 - i * .24), mat("emit", (1, .62, .22), emit=2.2 if i == 0 else .35), n=14)
    K = empty((0, 0, 0)); bake(K, loc=lambda t: (0, 0, kz(t))); knob(K); pin(.10, .40, (0, .30, 0), STEEL(), K)
    h = hand(K, (.19, -.28, -.26), (-.30, -1.35, 0), 1., 1.1); bake(h, loc=lambda t: vlerp((.19, -.28, -.26), (1.75, -.62, -.50), thumb(t)))
    M = mech(th, rod, dl, (.25, .66, -1.72), .42)
    lit((0, -.1, -.35), 1.15, 1.05); area((-.75, -2.0, -1.75), (0, .7, -1.5), 46, (1, .86, .68), .8)
    l = point((.05, .22, -1.10), 0, (1, .62, .30), .06); bake_energy(l, lambda t: 2.5 + 7 * glow(t))
    dust((0, -.5, -.6), (.9, .4, 1.1), 18, 4, size=.004)
    return M

def shot_hook(D, E):
    p = E["push"]; b = 2.63; T = 1.5                                   # b: the finger drops into the gap
    kz = lambda t: KNOB_START + .40 * (1 - (1 - clamp(t / T)) ** 1.44) + ring(t - T, .020, 5, 8)
    # speed and phase of the wheel continue the last frame of the closing shot
    th = lambda t: .95 * min(0, t - b) + ring(t - b, .05, 4.5, 4.5)
    rod = lambda t: .34 * smooth(.45, p + .25, t) + .66 * smooth(b - .30, b - .04, t)
    dl = lambda t: max(cam_lift(rod(t)), tooth_lift(th(t))) + abs(ring(t - b, .035, 4, 7))
    flash = lambda t: math.exp(-5 * (t - b)) if t > b else 0
    console(kz, th, rod, lambda t: smooth(1.85, 2.5, t), lambda t: smooth(p - .3, p + .4, t) + 1.2 * flash(t), dl)
    k, q = (lambda t: smooth(1.5, 2.35, t)), (lambda t: smooth(0, 1.5, t))
    def loc(t):
        a = vlerp(HOOK_LOC, (-.04, -2.50, -.28), q(t)); c = vlerp((-.34, -3.35, -.92), (.06, -3.0, -1.04), smooth(1.9, D + .3, t)); return vlerp(a, c, k(t))
    def tgt(t):
        a = vlerp(HOOK_TGT, (.0, -.15, -.29), q(t)); c = vlerp((-.02, .6, -1.16), (.04, .6, -1.24), smooth(1.9, D + .3, t)); return vlerp(a, c, k(t))
    camera(loc, tgt, 45, 5., lambda t: vlerp((0, -.17, -.2), (.1, .55, -1.3), k(t)), shake=.0035,
           kick=lambda t: (.006 * math.exp(-9 * (t - T)) if t > T else 0) + .010 * flash(t))

# --- the pawl bites: warm workshop bench --------------------------------------------
def workshop():
    world((.16, .10, .05), .7, (.35, .24, .14)); W, WD = mat("wood", (.42, .22, .09), .5, scale=2), mat("wood", (.20, .095, .04), .55, scale=3)
    box((16, .2, 13), (0, 5.2, 1.5), W, None, 0)
    for i in range(15): box((.05, .06, 13), (-7 + i * 1.0, 5.08, 1.5), WD, None, 0)
    box((14, 7.5, .3), (0, 1.6, -3.45), W, None, .04)
    for i in range(7): box((14, .035, .02), (0, -1.6 + i * 1.0, -3.295), WD, None, 0)
    for z in (2.7, .2):
        box((12, 1.0, .14), (0, 4.6, z), WD, None, .03)
        for x in (-4.5, -1.5, 1.5, 4.5): prism([(0, -.7), (.12, -.7), (.12, 0), (0, 0)], .7, DARK(), None, (x, 4.7, z - .07))
    rnd = random.Random(6)
    for z in (2.77, .27):
        for i in range(9):
            x = -4.6 + i * 1.12; h = rnd.uniform(.55, .95); c = rnd.choice([(.10, .34, .36), (.75, .55, .22), (.70, .62, .46)])
            lathe([(.24, 0), (.27, .04), (.27, h * .75), (.18, h * .9), (.18, h)], mat("vinyl", c, .3), None, (x, 4.5, z), n=24); cyl(.20, .10, (x, 4.5, z + h + .04), BRASS(), None, n=24)
    for i, x in enumerate((-3.4, -2.6, -1.8)):
        cyl(.05, 1.5, (x, 5.0, 4.6), STEEL(), None, n=12); box((.5 if i % 2 else .28, .14, .30), (x, 5.0, 5.3), DARK(), None, .04)

def shot_catch(D, E):
    b, h = E["bite"], E["halt"]; workshop()
    th = lambda t: 1.55 * min(0, t - b) + ring(t - b, .055, 4.5, 4.5); rod = lambda t: rod_in(t, b)
    rock = lambda t: th(t) + ring(t - b, .30, 1.7, 1.5) * (1 - smooth(h - .30, h, t)) + ring(t - h, .05, 4, 7)
    M = mech(th, rod); drive(M, rock, (.3, -2.2), .8)
    roadwheel(.8, rock, (.3, 2.1, -2.2)); pin(.10, 2.9, (.3, 1.15, -2.2), STEEL())
    for y in (.75, 1.5): box((.42, .22, 1.0), (.3, y, -2.78), mat("paint", CASEC, .45), None, .04); pin(.20, .26, (.3, y, -2.2), BRASS())
    for y in (0, 2.1):
        for x in (-.15, .75):
            o = pin(.17, .5, (x, y, -3.08), BRASS()); bake(o, rot=lambda t: (HALF, 0, 0)); e = empty((x, y, -3.08)); bake(e, rot=lambda t: (0, -rock(t) * 4.7, 0)); box((.30, .54, .05), (0, 0, 0), DARK(), e, .01)
    for x in (-3.0, 1.0): box((.26, .5, 2.0), (x, .62, -2.32), mat("paint", CASEC, .45), None, .04); box((.7, .8, .12), (x, .62, -3.24), DARK(), None, .03)
    for x, r in ((-2.1, .16), (-1.65, .12), (2.0, .2)): lathe([(r, 0), (r, .10), (r * .55, .10)], STEEL(), None, (x, -.9, -3.3), n=6, sharp=True)
    lit((-.4, 0, .3), 2.2, 1.0); area((-3.5, -5, -.6), (.3, .5, -2), 420, (1, .82, .60), 2); area((0, 1.6, 5.5), (0, 5, 1.5), 480, (1, .72, .42), 2.5)
    l = point((.5, -.7, 1.7), 0, AMBER, .15); bake_energy(l, lambda t: 14 + (90 * math.exp(-5 * (t - b)) if t > b else 0))
    sparks((.12, -.18, .92), b, b + .08, 16, direction=(.5, -.8, .9), speed=1.8, spread=.5, size=.012); dust((0, -1, .5), (2, 1, 2), 24, 3, size=.010)
    k = lambda t: smooth(b + .22, h - .05, t); q = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp(vlerp((1.7, -4.9, 2.35), (1.1, -4.5, 1.9), smooth(0, b, t)), vlerp((4.9, -9.0, 1.9), (4.2, -8.7, 1.4), q(t)), k(t)),
           lambda t: vlerp((-.25, 0, .72), (-.25, .3, -.72), k(t)), 45, 3.5, lambda t: vlerp((0, -.1, 1.0), (0, -.1, -.4), k(t)), shake=.006,
           kick=lambda t: .035 * math.exp(-7 * (t - b)) if t > b else 0)

# --- side view of the car as a doll's house --------------------------------------------
def street_day():
    world((.42, .55, .66), .85, (.30, .52, .80)); box((60, .1, 40), (0, 16, 6), mat("emit", (.30, .56, .84), emit=.95), None, 0)
    box((40, 7, .3), (0, 1.0, -3.15), mat("concrete", (.23, .25, .27), .85, scale=2), None, 0); box((40, 6, .3), (0, 8.0, -2.95), mat("vinyl", (.22, .38, .12), .9), None, 0)
    for i in range(12): box((1.05, .5, .26), (-6.3 + i * 1.1, 2.6, -2.87), mat("concrete", (.62, .58, .50), .85), None, .03)
    for x, c, h in ((-4.6, (.80, .56, .26), 4.2), (-1.2, (.72, .66, .54), 5.0), (2.4, (.25, .48, .50), 4.0), (5.8, (.78, .60, .36), 4.6)):
        box((3.1, 1.5, h), (x, 9.5, -2.8 + h / 2), mat("paint", c, .6), None, .03); prism([(-1.75, 0), (1.75, 0), (0, 1.2)], 1.7, mat("vinyl", (.16, .15, .17), .7), None, (x, 9.5, -2.8 + h))
        for wx in (-.8, .8): box((.78, .08, 1.0), (x + wx, 8.72, -1.0), mat("vinyl", (.88, .82, .68), .5), None, .02); box((.60, .08, .82), (x + wx, 8.68, -1.0), mat("emit", (.45, .68, .85), emit=.7), None, 0)
    for x in (-3.0, .6, 4.0): cyl(.12, 1.6, (x, 7.0, -2.1), mat("wood", (.22, .11, .05), .7), None, n=14); ball(.85, (x, 7.0, -.9), mat("vinyl", (.13, .34, .13), .85), None, (1, .8, 1.15))

def shot_linkage(D, E):
    ld, bl, sn = E["load"], E["blocked"], E["snapin"]; street_day()
    rod = lambda t: .31 * smooth(.35, ld - .25, t) + .69 * smooth(ld - .12, bl - .08, t)
    end = sn + .08; roll = lambda t: clamp((t - bl - .15) / (end - bl - .15)) ** 1.6
    th = lambda t: -PITCH / 2 * (1 - roll(t)) + ring(t - end, .05, 3.2, 4)
    wait = lambda t: smooth(ld, bl, t) * (1 - smooth(sn - .12, sn, t))
    dl = lambda t: max(cam_lift(rod(t)), tooth_lift(th(t))) + .022 * wait(t) * abs(wob(t, 4, 11))
    car = empty((0, 0, 0)); bake(car, loc=lambda t: (.8 * th(t), 0, 0)); M = mech(th, rod, dl, parent=car); drive(M, th, (.3, -2.2), .8, car)
    # lever, pin and hand
    pin(.055, .72, (-.10, -.28, 0), BRASS(), M["rod"]); Lv = empty((-3.01, -.52, 2.05), car); bake(Lv, rot=lambda t: (0, -math.asin((-.31 + .62 * rod(t)) / 1.39), 0))
    prism([(-.08, -1.50), (.08, -1.50), (.12, 0), (-.12, 0)], .10, STEEL(), Lv, bevel=.02); pin(.20, .20, (0, 0, 0), BRASS(), Lv); bolt((0, -.11, 0), .08, Lv, DARK()); cyl(.065, 1.2, (0, 0, .68), STEEL(), Lv, n=20)
    lathe([(.17, 0), (.14, .12), (.10, .16), (.13, .22), (.08, .30)], mat("vinyl", (.05, .05, .06), .6), Lv, (0, 0, .16), n=24); knob(Lv, (0, 0, 1.62), .70)
    h = hand(Lv, (.13, -.20, 1.44), (-.10, -2.25, 0), .70, 4.2); bake(h, loc=lambda t: vlerp((.75, -.55, 2.0), (.13, -.20, 1.44), smooth(-.25, .32, t)))
    box((.36, .75, .32), (-3.01, -.05, 1.98), mat("paint", CASEC, .45), car, .04)
    # cabin above the gearbox
    CR, UP, WD = mat("paint", (.80, .68, .48), .5), mat("vinyl", (.48, .23, .08), .55), mat("wood", (.32, .15, .06), .4, scale=3)
    box((10, 1.3, .14), (-.5, .45, 1.84), WD, car, .02); plate(rrect(10, 4.4, .1), rrect(3.3, 1.7, .35), .14, CR, car, (-.6, 1.08, 4.08)); plate(rrect(3.5, 1.9, .42), rrect(3.26, 1.66, .34), .10, STEEL(), car, (-.6, .99, 4.08))
    for i in range(20): box((.40, .20, 1.05), (-4.6 + i * .42, .98, 2.44), UP, car, .09)
    box((10, .14, .10), (-.5, .92, 3.03), WD, car, .02); box((1.8, .95, .42), (.75, .40, 2.16), UP, car, .12); box((.42, .95, 1.9), (1.55, .40, 3.0), UP, car, .15, (0, .14, 0)); box((.32, .7, .5), (1.75, .40, 4.2), UP, car, .12)
    ball(.06, (-2.2, .90, 2.75), BRASS(), car); tube([(-2.2, .85, 2.75), (-1.9, .82, 2.78), (-1.65, .85, 2.72)], .03, STEEL(), car)
    box((.26, .2, 1.1), (.3, .55, -1.80), DARK(), car, .04); pin(.09, .9, (.3, .35, -2.2), STEEL(), car)
    box((3.6, .35, .16), (-2.2, .55, -1.52), mat("paint", KNOBC, .4), car, .05); cyl(.10, 3.4, (-2.1, .1, -1.72), STEEL(), car, (0, HALF, 0), 24); cyl(.17, 1.0, (-2.4, .1, -1.72), STEEL(), car, (0, HALF, 0), 28)
    # fixed kerb mark
    for i in range(12): box((1.05, .36, .24), (-6.5 + i * 1.1, -1.15, -2.89), mat("concrete", (.66, .62, .54), .85), None, .03)
    box((.13, .38, .26), (.98, -1.15, -2.88), mat("vinyl", (.95, .70, .16), .5), None, .01); cyl(.045, 1.35, (.98, -.72, -2.32), mat("vinyl", (.92, .86, .72), .4), None, n=20)
    for z in (-2.45, -2.05): cyl(.052, .14, (.98, -.72, z), mat("vinyl", (.95, .70, .16), .5), None, n=20)
    ball(.09, (.98, -.72, -1.62), BRASS()); cyl(.12, .06, (.98, -.72, -2.97), DARK(), None, n=20)
    lit((-1.2, 0, 1.0), 2.8, 1.0); area((-2, -7, -.8), (.2, 0, -2.0), 520, (1, .93, .82), 2.4); area((-3.5, -3.5, 5.2), (-1.5, 1, 3.4), 260, (1, .90, .75), 2)
    l = point((.35, -.8, 1.65), 0, AMBER, .15); bake_energy(l, lambda t: 8 + 14 * wait(t) + (90 * math.exp(-4 * (t - sn)) if t > sn else 0))
    dust((-1, -1.2, .8), (2.4, .8, 2.4), 20, 8, (1, .9, .7), .010)
    k = lambda t: smooth(bl - .15, bl + 1.15, t)
    camera(lambda t: vlerp(vlerp((-2.7, -10.0, 1.9), (-1.7, -9.4, 1.3), smooth(0, bl, t)), vlerp((-.1, -9.7, -.35), (-.5, -9.1, -.45), smooth(bl, D, t)), k(t)),
           lambda t: vlerp((-1.55, 0, .95), (-.55, 0, -.92), k(t)), 45, 4, lambda t: (-.8, -.2, .6), shake=.006, kick=lambda t: .026 * math.exp(-7 * (t - sn)) if t > sn else .001 * wait(t))

# --- too fast: the pawl hops ----------------------------------------------------------------
def shot_fast(D, E):
    sk = E["skip"]; world((.03, .10, .13), .8, (.12, .30, .36))
    th = lambda t: 4.3 * t + .10 * math.sin(2.1 * t)
    def hop(t):
        u = (th(t) - PITCH / 2) / (2 * PITCH); u = u - math.floor(u); big = 1 + .75 * math.exp(-((t - sk - .10) / .22) ** 2)
        return .240 + .155 * big * 4 * u * (1 - u)
    dl = lambda t: lerp(.383, hop(t), smooth(.02, .22, t)); mech(th, lambda t: smooth(-.3, .35, t), dl)
    # neighbouring gears and shafts around the open housing
    box((16, .2, 12), (0, 2.4, 1), mat("concrete", (.06, .22, .25), .8, scale=2), None, 0)
    g = gear(.95, .16, 22, BRASS(), None, (1.85, 1.35, 1.95)); bake(g, rot=lambda t: (0, -1.2 * th(t), 0)); pin(.14, .9, (1.85, 1.5, 1.95), STEEL())
    g2 = gear(.60, .16, 14, STEEL(), None, (.52, 1.35, 2.55)); bake(g2, rot=lambda t: (0, 1.9 * th(t) + .1, 0)); pin(.10, .9, (.52, 1.5, 2.55), BRASS())
    for x in (-2.6, -1.7): cyl(.13, 6, (x, 1.7, 2.6), STEEL(), None, n=24); lathe([(.13, 0), (.22, .02), (.22, .16), (.13, .18)], BRASS(), None, (x, 1.7, 2.3), n=24)
    tube([(-3.2, 1.6, 2.15), (-.6, 1.6, 2.15), (-.1, 1.6, 2.6), (-.1, 1.6, 5)], .08, BRASS())
    lit((-.1, 0, .9), 1.75, 1.15); area((2.6, -2.6, -1.0), (0, 0, .7), 190, (1, .68, .36), .9); area((0, .4, 4.6), (.2, 2.2, 1.8), 260, (1, .75, .48), 1.6)
    l = point((.35, -.65, 1.45), 0, AMBER, .1); bake_energy(l, lambda t: 10 + 26 * clamp((.30 - hop(t)) / .06) + 60 * math.exp(-((t - sk) / .12) ** 2))
    for i, s in enumerate((.55, 1.35, sk, sk + .85, sk + 1.6)): sparks((.10, -.16, 1.02), s, s + .07, 20 if s == sk else 9, direction=(1.1, -.6, .8), speed=2.0, spread=.45, seed=i, size=.010)
    dust((0, -.8, 1), (1.4, .5, 1.2), 22, 9, size=.007)
    camera(lambda t: vlerp(vlerp((2.5, -4.1, -.35), (1.2, -3.9, .05), smooth(0, sk + .3, t)), (-1.0, -3.7, .55), smooth(sk - .2, D + .4, t)),
           lambda t: vlerp((-.28, 0, .66), (-.12, 0, .74), smooth(0, D, t)), 45, 3.2, lambda t: (.05, -.13, 1.0), shake=.007,
           kick=lambda t: .005 + (.022 * math.exp(-6 * (t - sk)) if t > sk else 0))

# --- on a hill --------------------------------------------------------------------------------
def fender(x, m, parent):
    a0 = 32 if x < 0 else 8                                          # the rear one ends higher: room for the big brake shoe
    a = [math.radians(a0 + (172 - a0) * i / 18) for i in range(19)]
    prism([(.56 * math.cos(q), .56 * math.sin(q)) for q in a] + [(.485 * math.cos(q), .485 * math.sin(q)) for q in reversed(a)], .34, m, parent, (x, -.60, .42), bevel=.015)

def toycar(parent, turn):
    """Open tourer facing +X, near side cut away; ground at z=0."""
    B, CR, UP = mat("paint", (.05, .34, .40), .3), mat("vinyl", (.86, .76, .56), .35), mat("vinyl", (.46, .22, .08), .5)
    prism([(.55, .28), (1.72, .28), (1.82, .45), (1.80, .72), (1.55, .88), (.62, 1.02), (.55, 1.02)], 1.0, B, parent, bevel=.05)
    prism([(-1.80, .50), (-1.72, .28), (-.72, .28), (-.72, 1.0), (-1.0, 1.0), (-1.6, .90), (-1.78, .75)], 1.0, B, parent, bevel=.05)
    box((1.4, 1.0, .07), (-.08, 0, .305), DARK(), parent, .01); box((1.36, .08, .62), (-.08, .46, .62), B, parent, .03); box((1.36, .05, .30), (-.08, .40, .66), UP, parent, .02); box((1.36, .12, .05), (-.08, .46, .95), CR, parent, .02)
    box((.50, .80, .34), (-.30, 0, .54), UP, parent, .06); box((.17, .80, .80), (-.62, 0, .98), UP, parent, .07, (0, -.12, 0))
    plate(rrect(.92, .50, .08), rrect(.82, .40, .05), .04, STEEL(), empty((.66, 0, 1.24), parent, (0, -.25, HALF)), bevel=.008); box((.02, .82, .40), (.66, 0, 1.24), glassy(), parent, 0, (0, -.25, 0))
    box((.16, .90, .24), (.50, 0, .95), mat("wood", (.30, .14, .055), .4), parent, .04)
    for x in (-1.15, 1.2): fender(x, CR, parent)
    box((3.3, .06, .05), (0, -.51, .52), CR, parent, .015); wheels = [carwheel(.42, turn, (x, -.62, .42), parent) for x in (-1.15, 1.2)]
    for x in (-1.15, 1.2): pin(.05, 1.2, (x, .0, .42), STEEL(), parent)
    for x in (-1.88, 1.90): cyl(.055, 1.1, (x, 0, .38), STEEL(), parent, (HALF, 0, 0), 20)
    for y in (-.32, .32): lathe([(.05, 0), (.12, .06), (.13, .12), (.11, .13)], BRASS(), parent, (1.74, y, .70), (0, HALF, 0), n=24); ball(.10, (1.87, y, .70), mat("emit", (1, .82, .50), emit=3), parent, (.4, 1, 1), n=16)
    for x in (.85, 1.05, 1.25): box((.05, .02, .20), (x, -.505, .72), DARK(), parent, .008, (0, .2, 0))
    ball(.05, (-1.45, -.50, .74), BRASS(), parent, n=14)
    return wheels

def shot_brake(D, E):
    st, se = E["strain"], E["set"]; world((.10, .18, .30), .85, (.20, .34, .54)); box((60, .1, 40), (0, 14, 4), mat("emit", (.10, .22, .42), emit=.9), None, 0)
    S = empty((0, 0, -1.30), None, (0, .15, 0)); ST = mat("concrete", (.24, .25, .29), .8, scale=2)
    box((18, 5.6, .3), (0, .2, -.15), ST, S, 0); box((18, 6, .4), (0, 5.4, -.05), mat("concrete", (.42, .38, .34), .85), S, 0)
    # stone retaining wall under the street, so the hill stands on something
    box((18, 5.4, 4.0), (0, .2, -2.3), mat("concrete", (.20, .15, .11), .9, scale=2), S, 0)
    for r in range(4):
        for i in range(10): box((.74, .16, .36), (-3.6 + i * .80 + (r % 2) * .40, -2.52, -.52 - r * .42), mat("concrete", ((.46, .34, .23), (.40, .31, .23), (.52, .40, .28))[(i + 2 * r) % 3], .85), S, .04)
    for i in range(12): box((.95, .28, .22), (-5.5 + i * 1.0, 2.3, .09), mat("concrete", (.62, .56, .46), .8), S, .03)
    for i in range(7): box((.7, .13, .012), (-4.5 + i * 1.5, -1.25, .006), mat("vinyl", (.88, .80, .62), .6), S, 0)
    for i, (x, c, top) in enumerate(((-3.5, (.62, .42, .24), 4.6), (-1.3, (.20, .40, .44), 3.7), (.9, (.70, .56, .36), 4.9), (3.1, (.30, .36, .50), 3.9))):
        box((2.1, 1.4, top + 4), (x, 5.6, (top - 4) / 2), mat("paint", c, .6), None, .02); box((2.24, 1.6, .16), (x, 5.6, top), mat("vinyl", (.80, .70, .52), .6), None, .03)
        for a in (-.5, .5):
            for r in range(3): z = -.30 + r * 1.35 - .15 * x; box((.62, .06, .86), (x + a, 4.88, z), mat("vinyl", (.80, .70, .52), .6), None, .02); box((.48, .06, .72), (x + a, 4.85, z), mat("emit", (1, .66, .30), emit=1.5 if (i + r) % 3 else .35), None, 0); box((.04, .08, .72), (x + a, 4.82, z), DARK(), None, 0)
    # the weight arrives in two steps: the tooth meets the finger, then leans on it; the brake takes it away again
    first = lambda t: .12 * smooth(.05, .9, t) + .88 * smooth(st - .30, st + .30, t); second = lambda t: smooth(st + .62, st + .95, t)
    free = lambda t: 1 - smooth(se + .50, se + 1.0, t); held = lambda t: smooth(se - .10, se, t)
    load = lambda t: smooth(st, st + .35, t) * (.45 + .55 * second(t)) * free(t); pull = lambda t: smooth(se - .80, se, t)
    shiver = lambda t: load(t) * (1 - .75 * held(t))
    # the opened gearbox hangs between two street lamps behind the car; the finger never leaves its gap
    th = lambda t: lerp(.0, -.035 + .090 * first(t) + .020 * second(t), free(t)) + .004 * shiver(t) * math.sin(41 * t)
    M = mech(th, lambda t: 1., lambda t: .004 * load(t), (1.01, 1.30, 2.17), .92)
    bake(M["pawl"], loc=lambda t: (-.95 + .016 * second(t) * free(t) + .005 * shiver(t) * math.sin(41 * t), 0, 1.15 + .007 * shiver(t) * math.sin(53 * t + 1)),
         rot=lambda t: (0, -(.010 * load(t) + .024 * shiver(t) * math.sin(47 * t)), 0))
    for i, s in enumerate((st + .28, st + .90)): sparks((.93, 1.12, 3.0), s, s + .08, 12, direction=(-.3, -.8, .8), speed=1.5, spread=.4, seed=i, size=.009)
    for x in (-1.95, 1.95):
        cyl(.075, 6.2, (x, 2.24, 1.25), DARK(), None, n=20); lathe([(.20, 0), (.16, .25), (.09, .45)], DARK(), None, (x, 2.24, -1.4 - .15 * x), n=20)
        sx = .85 if x < 0 else -.85; tube([(x, 2.24, 4.3), (x + sx * .2, 2.0, 4.6), (x + sx * .7, 1.2, 4.6), (x + sx, .9, 4.38)], .045, DARK())
        lathe([(.06, .16), (.24, .02), (.26, 0), (.20, 0)], DARK(), None, (x + sx, .9, 4.22), n=24); ball(.17, (x + sx, .9, 4.20), mat("emit", (1, .72, .34), emit=5), None, (1, 1, .7)); point((x + sx, .4, 3.95), 95, AMBER, .15)
        box((.24, .24, .24), (x, 2.16, 1.4), BRASS(), None, .03); box((.24, .24, .24), (x, 2.16, 3.2), BRASS(), None, .03)
    prism([(.35, -.55), (.60, -.55), (2.0, .95), (-2.0, .95)], .02, own("beam", (1, .74, .40), .13, .55), None, (0, 1.05, 0), bevel=0)
    # car and driver: the car sags downhill onto the pawl, then stays where the brake holds it
    dx = lambda t: -.12 + .13 * first(t) + .035 * second(t) + .010 * load(t) * (1 - held(t)) * wob(t, 8, 7); C = empty((0, 0, 0), S); bake(C, loc=lambda t: (dx(t), 0, 0)); toycar(C, lambda t: dx(t) / .42)
    xr = -.28; f = sit(person((xr, 0, .34), parent=C, yaw=HALF, **HERO)); steering((.30, .10, 1.10), (0, -1.0, 0), .20, C)
    ball(.088, (0, 0, -.335), mat("vinyl", SKIN, .42), f.arm["L"], (1, .9, 1), n=22)            # mitten that closes around the grip
    pb = lambda t: lerp(-.55, .45, pull(t)) - .10 * smooth(se - 1.2, se - .85, t) * (1 - pull(t))
    out = lambda t: math.asin(clamp(.642 / math.cos(pb(t)), 0, .98))
    lean = lambda t: lerp(.08, -.12, pull(t)) * (1 - smooth(se + .15, se + .55, t))
    pa = lambda t: lerp(lerp(pb(t), -1.25, smooth(se + .12, se + .50, t)), -1.78, smooth(se + .50, se + .90, t))
    f.arms(lambda t: {"L": (pa(t), lerp(out(t), .12, smooth(se + .15, se + .60, t))), "R": (-1.15, .05)})
    f.blink([.7, 2.3, 4.4]); f.brow(lambda t: (.02 * load(t), -.35 * load(t))); bake(f.head, rot=lambda t: (.08 + .10 * pull(t), .05 * load(t), -.62 + .22 * smooth(se, se + .4, t))); bake(f.body, rot=lambda t: (lean(t), 0, 0))
    # thick parking brake lever outside the seat: its angle follows the hand until the brake is set
    px, py, pz, q0 = -.22, -.46, .62, .26
    def hold(t):
        t = min(t, se); a, p, o = lean(t), pb(t), out(t); sp, cc = math.sin(p), math.cos(p) * math.cos(o)
        x = xr + .4 * math.sin(a) - .335 * (sp * math.cos(a) + cc * math.sin(a)); z = .84 + .4 * math.cos(a) + .335 * (sp * math.sin(a) - cc * math.cos(a))
        return math.atan2(x - px, z - pz)
    BR = mat("metal", (.62, .65, .68), .28); Lb = empty((px, py, pz), C); bake(Lb, rot=lambda t: (0, hold(t), 0))
    cyl(.050, .42, (0, 0, .19), BR, Lb, n=22); capsule(.064, .064, .30, (0, 0, .67), mat("vinyl", (.95, .88, .70), .35), Lb, n=24)
    lathe([(.052, 0), (.078, .01), (.078, .045), (.052, .055)], BRASS(), Lb, (0, 0, .285), n=24); lathe([(.036, 0), (.036, .05), (.028, .065), (.001, .07)], BRASS(), Lb, (0, 0, .725), n=20)
    pin(.105, .11, (0, 0, 0), BRASS(), Lb); bolt((0, -.055, 0), .045, Lb, DARK()); box((.17, .08, .30), (px, py, pz - .14), DARK(), C, .02)
    pin(.034, .30, (0, -.11, q0), BR, Lb, 18); pin(.066, .06, (0, -.245, q0), BRASS(), Lb, 22)
    # push rod and a big steel shoe, half as tall as the wheel, that closes on the tyre
    cx, cz = (lambda t: px + q0 * math.sin(hold(t))), (lambda t: pz + q0 * math.cos(hold(t)))
    xe = cx(se); off = lambda t: max(0, cx(t) - xe); sh = empty((-1.15, -.66, .42), C); bake(sh, loc=lambda t: (-1.15 + off(t), -.66, .42))
    an = [math.radians(-36 + 60 * i / 20) for i in range(21)]; arc = lambda r, seq: [(r * math.cos(q), r * math.sin(q)) for q in seq]
    prism(arc(.464, an) + arc(.421, an[::-1]), .22, mat("vinyl", (.50, .25, .09), .8), sh, bevel=.006); prism(arc(.600, an) + arc(.462, an[::-1]), .24, BR, sh, bevel=.018)
    for q in (-.50, -.22, .06, .32): bolt((.532 * math.cos(q), -.12, .532 * math.sin(q)), .026, sh)
    box((.14, .14, .15), (.635, 0, .02), BR, sh, .02); pin(.056, .22, (.66, 0, .02), BRASS(), sh, 22)
    cyl(.038, .50, (.81, 0, -.14), BR, sh, (0, HALF, 0), 18); box((.12, .30, .17), (-.24, -.60, .28), DARK(), C, .02); bolt((-.24, -.75, .28), .032, C)
    Rd = empty((0, -.69, 0), C); bake(Rd, loc=lambda t: (cx(t), -.69, cz(t)), rot=lambda t: (0, math.atan2(-.49 + off(t) - cx(t), .44 - cz(t)), 0)); cyl(.038, .44, (0, 0, .22), BR, Rd, n=20)
    # shift lever on the column, moved to P last
    up = lambda t: smooth(se + .55, se + .95, t); Ls = empty((.40, -.30, 1.24), C); bake(Ls, rot=lambda t: (0, lerp(-.25, .22, up(t)), 0)); cyl(.020, .30, (-.15, 0, 0), STEEL(), Ls, (0, HALF, 0), 12); knob(Ls, (-.33, -.04, 0), .21); pin(.05, .10, (.40, -.30, 1.24), BRASS(), C); tube([(.40, -.28, 1.24), (.46, -.18, 1.16), (.50, -.10, 1.05)], .025, DARK(), C)
    lit((0, 0, .2), 2.2, .85); area((-3.0, -6.5, 3.6), (0, 1.3, 2.3), 450, (1, .85, .66), 2); area((0, 1.5, 6.5), (0, 5, 0), 420, (1, .66, .34), 3); area((-1.3, -3.8, .5), (-.75, -.7, -.75), 115, (1, .88, .70), .8)
    l = point((1.0, .35, 3.45), 0, AMBER, .12); bake_energy(l, lambda t: 8 + 20 * load(t)); dust((0, -.5, 1.4), (2.0, 1.0, 2.0), 26, 5, size=.010)
    w = point((-.45, -1.35, .55), 0, AMBER, .10, S); bake_energy(w, lambda t: 3 + 7 * pull(t) + (30 * math.exp(-5 * (t - se)) if t > se else 0))
    # one move in three beats: the hill, the squeezed finger, the brake; then back until lever and finger are both in view
    k1, k2, k3 = (lambda t: smooth(st - .30, st + .65, t)), (lambda t: smooth(st + 1.15, se - .50, t)), (lambda t: smooth(se + .40, D + .10, t))
    def path(t, hill, finger, brake, end): return vlerp(vlerp(vlerp(hill, finger, k1(t)), brake, k2(t)), end, k3(t))
    def loc(t):
        return path(t, vlerp((-1.3, -9.9, 1.6), (-.7, -9.0, 1.2), smooth(0, st, t)), vlerp((1.15, -4.9, 2.45), (.70, -4.4, 2.30), smooth(st, st + 1.6, t)),
                    vlerp((.25, -5.7, .40), (-.05, -5.3, .25), smooth(se - .9, se + .5, t)), (.10, -6.9, .95))
    def tgt(t): return path(t, (0, 0, .46), (.66, 1.2, 2.18), (-.50, -.5, -.30), (.22, 0, .80))
    camera(loc, tgt, 45, 4.5, lambda t: path(t, (0, .4, 1.2), (.95, 1.15, 2.9), (-.6, -.68, -.6), (0, 0, .4)), shake=.005,
           kick=lambda t: .003 * shiver(t) + (.016 * math.exp(-8 * (t - se)) if t > se else 0))

# --- nineteen sixty-five --------------------------------------------------------------------------
def shot_story(D, E):
    fi = E["first"]; world((.40, .32, .22), .8, (.62, .54, .42)); CR, WD, TL = mat("paint", (.82, .68, .46), .6), mat("wood", (.36, .17, .065), .4, scale=3), mat("paint", (.10, .36, .38), .4)
    box((9, .2, 6), (0, 1.72, 2.4), CR, None, 0); box((9, .06, .10), (0, 1.60, 1.62), WD, None, .02)
    for i in range(18): box((.38, .05, .96), (-3.6 + i * .42, 1.60, 1.10), mat("paint", (.42, .54, .46), .5), None, .02)
    box((9, 2.3, .10), (0, .55, .57), WD, None, .01)
    for i in range(12): box((.012, 2.3, .006), (-2.2 + i * .4, .55, .622), DARK(), None, 0)
    # showroom window with sky, pendant lamps
    box((1.25, .04, 1.25), (-.98, 1.60, 2.40), mat("emit", (.34, .62, .90), emit=1.1), None, 0); plate(rrect(1.45, 1.45, .08), rrect(1.25, 1.25, .04), .12, mat("vinyl", (.92, .86, .72), .5), None, (-.98, 1.56, 2.40)); box((.05, .08, 1.25), (-.98, 1.55, 2.40), mat("vinyl", (.92, .86, .72), .5), None, .01)
    for x, z in ((-1.25, 2.55), (-.72, 2.30)): ball(.13, (x, 1.575, z), mat("emit", (.95, .97, 1), emit=1.0), None, (1.7, .08, .6), n=16)
    # flip-card calendar on the wall
    cyl(.028, 1.02, (.66, 1.24, 2.74), BRASS(), None, (0, HALF, 0), 20)
    for x in (.20, 1.12): box((.05, .40, .05), (x, 1.42, 2.74), BRASS(), None, .01); ball(.045, (x, 1.24, 2.74), BRASS(), None, n=14)
    cols = ((.92, .86, .72), (.90, .62, .20), (.90, .84, .70), (.20, .50, .50))
    for i in range(8):
        e = empty((.66, 1.24, 2.74)); t0 = .05 + .47 * (7 - i); box((.80, .008, .78), (0, -.030 - .011 * i, -.43), mat("vinyl", (.94, .89, .76), .6), e, .002); box((.80, .010, .16), (0, -.031 - .011 * i, -.12), mat("vinyl", cols[i % 4], .6), e, .002)
        for x in (-.26, .26): pin(.022, .012, (x, -.036 - .011 * i, -.07), BRASS(), e, 12)
        if i: bake(e, rot=lambda t, t0=t0: (-5.98 * smooth(t0, t0 + .50, t), 0, 0))
    # driver, seat, dashboard
    f = sit(person((-.52, .10, .62), (.12, .40, .36), hair=(.10, .045, .02), pants=(.10, .09, .10), shirt=(.85, .80, .68), yaw=1.12)); X = empty((-.52, .10, .62), None, (0, 0, 1.12 - HALF)); UP = mat("vinyl", (.50, .24, .08), .5)
    box((.50, .62, .16), (0, 0, .30), UP, X, .06); box((.16, .62, .80), (-.33, 0, .70), UP, X, .07, (0, -.12, 0)); cyl(.07, .24, (0, 0, .11), STEEL(), X, n=20); cyl(.22, .04, (0, 0, .02), DARK(), X, n=28)
    steer = lambda t: .22 * math.sin(2.2 * t); f.arms(lambda t: {"L": (-1.28 + .45 * steer(t), .02), "R": (-1.28 - .45 * steer(t), .02)})
    f.blink([.9, 2.4, fi + .28]); f.brow(lambda t: (.035 * smooth(fi - .1, fi + .1, t), .1)); bake(f.head, rot=lambda t: (lerp(-.16, .22, smooth(1.9, 2.6, t)) - .12 * smooth(fi, fi + .2, t), 0, lerp(.25, -.70, smooth(1.9, 2.6, t))))
    sw = empty((-.20, -.05, 1.44), None, (0, -1.1, 1.12 - HALF)); wh = steering((0, 0, 0), (0, 0, 0), .22, sw); bake(wh, rot=lambda t: (0, 0, steer(t)))
    prism([(.22, .62), (1.7, .62), (1.7, 1.42), (.62, 1.44), (.30, 1.36), (.20, 1.22), (.34, 1.12)], .85, TL, None, (0, .22, 0), bevel=.04); prism([(.36, 1.38), (.64, 1.455), (1.7, 1.44), (1.7, 1.50), (.62, 1.52), (.30, 1.44)], .90, UP, None, (0, .22, 0), bevel=.02)
    for i, x in enumerate((.58, .92)):
        lathe([(.12, 0), (.145, .01), (.145, .05), (.125, .06)], BRASS(), None, (x, -.20, 1.24), (HALF, 0, 0), n=32); pin(.122, .012, (x, -.264, 1.24), mat("vinyl", (.92, .87, .74), .4), None, 32)
        nd = empty((x, -.275, 1.24)); box((.012, .008, .095), (0, 0, .04), DARK(), nd, 0); bake(nd, rot=lambda t, i=i: (0, -.9 + .8 * smooth(0, D, t) + .5 * wob(t, i, 1.5), 0)); pin(.018, .02, (x, -.278, 1.24), BRASS(), None, 12)
    # counter with the row of blocks and the small opened gearbox
    plate(rrect(3.8, .80, .02), rrect(1.0, .62, .06), .10, WD, None, (0, -1.20, .28), .008); plate(rrect(1.08, .70, .09), rrect(.98, .60, .05), .03, BRASS(), None, (0, -1.26, .28), .006)
    box((3.8, .70, 1.2), (0, -.92, -.72), WD, None, .01); box((3.8, .72, .03), (0, -.92, .69), mat("wood", (.52, .28, .11), .35, scale=3), None, .01); box((3.8, .03, .035), (0, -1.27, .69), BRASS(), None, .008); box((1.85, .03, .05), (0, -.80, .73), BRASS(), None, .01)
    knock = lambda t: ring(t - fi, .030, 4, 7)
    for i in range(5):
        x = -.66 + .33 * i; b = empty((x, -1.0, .846)); c = KNOBC if i == 0 else ((.86, .76, .56), (.88, .60, .20), (.80, .70, .52), (.30, .54, .50))[i - 1]
        box((.28, .28, .28), (0, 0, 0), mat("vinyl", c, .3), b, .035)
        if i == 0:
            letterp(.225, b, (-.006, -.146, 0), .02); bake(b, loc=lambda t, x=x: (lerp(x - 1.0, x, smooth(fi - .62, fi, t)) - .6 * abs(knock(t)), -1.0, .846 + .10 * math.sin(math.pi * clamp((t - fi + .62) / .62))))
        else:
            ball(.035, (0, -.14, 0), BRASS(), b, (1, .4, 1), n=16); s = .55 + .62 * (i - 1)
            bake(b, loc=lambda t, x=x, s=s, i=i: (lerp(x + 1.75, x, smooth(s - .60, s, t)) + ring(t - s, .025, 4, 8) + knock(t) * (1 - .15 * i), -1.0, .846), rot=lambda t, s=s: (0, -ring(t - s, .10, 4, 8), 0))
    th = lambda t: 1.3 * min(0, t - fi - .10) + ring(t - fi - .10, .05, 4, 5); mech(th, lambda t: rod_in(t, fi + .10), None, (.22, -1.03, .24), .20)
    lit((0, -.3, 1.0), 1.45, 1.0); area((-.5, -3.2, .7), (0, -1.0, .30), 34, (1, .90, .74), .7); area((0, -.4, 3.9), (0, 1.6, 2.0), 90, (1, .86, .66), 1.4); area((-.98, 1.45, 2.4), (-.4, 0, 1.2), 40, (.65, .84, 1), 1.0)
    l = point((.20, -1.33, .56), 0, AMBER, .04); bake_energy(l, lambda t: .4 + 1.6 * smooth(fi - .5, fi, t) + (4 * math.exp(-5 * (t - fi)) if t > fi else 0)); dust((0, -.4, 1.6), (1.1, .6, .9), 20, 7, size=.004)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.95, -5.15, 1.95), (-.28, -4.75, 1.45), k(t)), lambda t: vlerp((.0, 0, .88), (-.02, 0, .74), k(t)), 45, 4, lambda t: vlerp((-.3, 0, 1.6), (-.4, -1.1, .85), smooth(1.8, fi - .5, t)), shake=.004,
           kick=lambda t: .007 * math.exp(-8 * (t - fi)) if t > fi else 0)

# --- return to the first frame -------------------------------------------------------------------------
def shot_close(D, E):
    rv = E["reveal"]; low = KNOB_START - .20 * KNOB_SPEED
    kz = lambda t: low * smooth(.20, .90, t) if t < 2 else max(low, KNOB_START - KNOB_SPEED * (D - t))
    rod = lambda t: 1 - smooth(.28, .92, t); th = lambda t: .05 * smooth(.2, .8, t) * 0 + .95 * max(0, t - .85) * smooth(.85, 1.5, t)
    poise = lambda t: smooth(1.0, 1.5, t); dl = lambda t: max(cam_lift(rod(t)), tooth_lift(th(t))) + poise(t) * (.018 * math.sin(4.2 * t) - .02) - .07 * math.exp(-((t - rv - .15) / .22) ** 2)
    console(kz, th, rod, lambda t: smooth(1.0, 1.65, t) - smooth(D - 1.25, D - .32, t), lambda t: .3 + 1.1 * smooth(rv - .35, rv + .15, t) * (1 - .8 * smooth(D - .9, D, t)), dl)
    a, b = (lambda t: smooth(.75, rv, t)), (lambda t: smooth(D - 1.40, D - .02, t))
    def loc(t):
        p = vlerp(vlerp((1.55, -4.25, -.55), (1.15, -4.0, -.75), smooth(0, 1.2, t)), vlerp((-.95, -2.15, -1.95), (-.60, -1.95, -1.80), smooth(rv - .6, D - .8, t)), a(t)); return vlerp(p, HOOK_LOC, b(t))
    def tgt(t): return vlerp(vlerp((.05, 0, -.84), (.02, .6, -1.44), a(t)), HOOK_TGT, b(t))
    camera(loc, tgt, 45, 5., lambda t: vlerp(vlerp((0, 0, -.6), (.1, .60, -1.3), a(t)), (0, -.17, -.2), b(t)), shake=.0035)

def carwheel(r, th, loc, parent=None):
    """Open spoked wheel of the toy car, turned by th: tyre, cream wall, steel rim, spokes and brass hub all visible."""
    e = empty(loc, parent); s = r / .8; e.scale = (s, s, s); bake(e, rot=lambda t: (0, th(t), 0)); T = mat("vinyl", (.035, .036, .042), .65)
    ci = lambda q: [(q * math.cos(2 * math.pi * i / 48), q * math.sin(2 * math.pi * i / 48)) for i in range(48)]
    plate(ci(.785), ci(.59), .42, T, e, bevel=.03)
    for i in range(24): q = 2 * math.pi * i / 24; box((.05, .34, .10), (.775 * math.cos(q), 0, .775 * math.sin(q)), T, e, .012, (0, -q, 0))
    plate(ci(.695), ci(.615), .03, mat("vinyl", (.86, .77, .58), .4), e, (0, -.212, 0), .006)
    plate(ci(.61), ci(.52), .36, STEEL(), e, bevel=.015)
    disc(.54, .04, mat("paint", (.03, .13, .15), .5), e, (0, .12, 0))
    for i in range(8):
        a = 2 * math.pi * i / 8; box((.42, .07, .075), (.33 * math.cos(a), -.06, .33 * math.sin(a)), mat("vinyl", (.86, .77, .58), .4), e, .02, (0, -a, 0))
    disc(.20, .16, STEEL(), e, (0, -.07, 0)); pin(.12, .24, (0, -.12, 0), BRASS(), e)
    for i in range(5): a = 2 * math.pi * i / 5; bolt((.16 * math.cos(a), -.15, .16 * math.sin(a)), .022, e)
    return e
