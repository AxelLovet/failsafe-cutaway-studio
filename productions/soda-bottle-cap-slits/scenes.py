"""Scenes of soda-bottle-cap-slits, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# ---------------------------------------------------------------- constants
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
PITCH, Z0, ZB, ZP, ZT = .19, .28, .24, 1.04, 1.13   # thread pitch, first turn, cap skirt bottom, cap roof underside, cap top
FRONT = [45 * i for i in range(8)]                   # slit angles in degrees, 0 faces the camera, 90 is to the right

def CAPM(): return mat("paint", (.88, .77, .56), .4)
def CUTM(): return mat("paint", (.78, .45, .15), .45)
def THREADM(): return mat("paint", (.92, .84, .66), .35)
def PET(): return mat("vinyl", (.09, .36, .36), .28)
def SLITM(): return own("slitglow", VERMILION, 1, .9, .32)
def GASM(): return own("gasbead", (.82, .92, 1), .82, .75, .12)
def SODA(): return own("soda", (.80, .42, .07), 1, .16, .12)
def SILVER(): return mat("metal", (.74, .77, .80), .27)
def AMBERM(e=5.): return mat("emit", (1, .55, .14), emit=e)
def WOODM(): return mat("wood", (.30, .15, .06), .5, scale=3)

# ---------------------------------------------------------------- small helpers
def pol(r, a, z):
    q = math.radians(a)
    return (r * math.sin(q), -r * math.cos(q), z)

def keys(ks):
    """Smooth path through [(time, point), ...]."""
    def f(t):
        p = ks[0][1]
        for (t0, a), (t1, b) in zip(ks, ks[1:]):
            if t >= t0: p = vlerp(a, b, smooth(t0, t1, t))
        return p
    return f

def bump(t, t0, w): return math.exp(-((t - t0) / w) ** 2)

def helix(r, z0, a0, a1, tr, m, parent=None, sides=12):
    n = max(6, int((a1 - a0) / 1.6))
    pts = []
    for i in range(n + 1):
        a = lerp(a0, a1, i / n)
        pts.append(pol(r, a, z0 + PITCH * a / 360))
    return tube(pts, tr, m, parent, sides)

def wedge(rad, th, gapdeg, m, parent, z):
    """Horizontal disc with a missing sector towards the camera."""
    n = 40
    pts = []
    for i in range(n + 1):
        q = math.radians(lerp(90 + gapdeg / 2, 450 - gapdeg / 2, i / n))
        pts.append((rad * math.cos(q), rad * math.sin(q)))
    pts.append((0, 0))
    return prism(pts, th, m, parent, (0, 0, z), (math.pi / 2, 0, 0), .004)

def glass_radius(z):
    prof = [(-1.3, .70), (-1.22, .82), (-1.0, .85), (-.62, .85), (-.42, .78), (-.22, .60), (-.06, .42), (0, .36)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z <= z1: return lerp(r0, r1, clamp((z - z0) / (z1 - z0)))
    return .36

# ---------------------------------------------------------------- the bottle
def bottle(parent=None, slits=True, m=None, tm=None, lying=False, band=True):
    """Bottle, mouth at z=1, base at z=-1.3. Thread cut by eight vermilion channels when slits is on. Returns the empty of the body."""
    m, tm = m or PET(), tm or THREADM()
    b = empty((0, 0, 0), parent)
    lathe([(.001, -1.3), (.70, -1.3), (.82, -1.22), (.85, -1.0), (.85, -.62), (.78, -.42), (.60, -.22), (.42, -.06), (.36, 0)], glassy((.55, .85, .82), .20), b, n=64)
    liq = lathe([(.001, -1.26), (.66, -1.26), (.775, -1.19), (.805, -1.0), (.805, -.62), (.735, -.42), (.60, -.27), (.58, -.255), (.001, -.25)], SODA(), b, n=64)
    if lying: liq.scale, liq.location = (.74, .96, .98), (-.19, 0, 0)
    lathe([(.858, -1.09), (.864, -1.08), (.864, -.85), (.858, -.84)], CAPM(), b, n=64)
    lathe([(.864, -1.0), (.870, -.995), (.870, -.935), (.864, -.93)], mat("paint", (.03, .22, .25), .4), b, n=64)
    lathe([(.355, -.03), (.355, .97), (.335, 1.0), (.285, 1.0), (.27, .97), (.27, .55), (.001, .54)], m, parent, n=64, sharp=True)
    lathe([(.35, .05), (.485, .075), (.50, .09), (.50, .115), (.485, .13), (.35, .145)], m, parent, n=64)
    if band:
        lathe([(.37, .155), (.465, .155), (.472, .165), (.472, .195), (.465, .205), (.37, .205)], CAPM(), parent, n=64)
        for i in range(16): box((.03, .03, .02), pol(.452, i * 22.5 + 6, .212), CAPM(), parent, .004, (0, 0, math.radians(i * 22.5 + 6)))
    if slits:
        for a in FRONT:
            e = empty((0, 0, 0), parent, (0, 0, math.radians(a)))
            box((.10, .03, .70), (0, -.352, .57), SLITM(), e, .004)
            box((.10, .08, .02), (0, -.315, .995), SLITM(), e, .004)
            for x in (-.056, .056): box((.014, .056, .70), (x, -.372, .57), SLITM(), e, .004)
        for j in range(3):
            for a in FRONT: helix(.375, Z0, 360 * j + a + 10, 360 * j + a + 35, .038, tm, parent)
    else:
        helix(.375, Z0, 0, 1080, .038, tm, parent)
    return b

def cap(parent=None, gapdeg=0, m=None, cm=None, tm=None, ribs=True, ext=40, center=0):
    """Twist cap, seated at z=0 of its parent. gapdeg opens it towards the camera; the inner ridge then reaches ext degrees into the opening."""
    m, cm, tm = m or CAPM(), cm or CUTM(), tm or CUTM()
    r = empty((0, 0, 0), parent, (0, 0, math.radians(center)))
    rings = []
    if gapdeg:
        cutaway([(.50, ZB), (.508, ZB + .03), (.50, ZB + .06), (.50, ZT - .05), (.47, ZT)], m, r, wall=.062, open_=gapdeg, rim=cm)
        wedge(.44, .088, gapdeg, cm, r, ZT - .046)
        wedge(.468, .024, gapdeg, m, r, ZT + .006)
        wedge(.42, .032, gapdeg, mat("paint", (.03, .22, .25), .5), r, ZP - .018)
        z0 = Z0 - .065 + PITCH * center / 360
        lo, hi = (ZB + .055 - z0) / PITCH * 360, (.80 - z0) / PITCH * 360
        for j in range(-1, 5):
            a0, a1 = max(lo, 360 * j + gapdeg / 2), min(hi, 360 * (j + 1) - gapdeg / 2 + ext)
            if a1 - a0 > 10: rings.append(helix(.415, z0, a0, a1, .038, tm, r))
    else:
        lathe([(.001, ZP), (.438, ZP), (.438, ZB), (.50, ZB), (.508, ZB + .03), (.50, ZB + .06), (.50, ZT - .05), (.47, ZT), (.001, ZT + .002)], m, r, n=64, sharp=True)
        lathe([(.36, ZT - .004), (.36, ZT + .010), (.34, ZT + .012), (.001, ZT + .012)], m, r, n=48)
    if ribs:
        for i in range(44):
            a = 360 / 44 * i
            if gapdeg / 2 + 3 <= a <= 360 - gapdeg / 2 - 3 or not gapdeg:
                box((.034, .042, .72), pol(.507, a, .70), m, r, .012, (0, 0, math.radians(a)))
    else:
        if not gapdeg:
            for z in (.30, .80, .86): lathe([(.49, z - .014), (.512, z), (.49, z + .014)], m, r, n=64)
    return dict(root=r, rings=rings)

# ---------------------------------------------------------------- gas
def gas(angs, amt, n=12, speed=1.1, size=.018, seed=0):
    """Pale beads: out of the mouth, over the lip, down the slit channels, out below the cap."""
    for i, a in enumerate(angs):
        path = [pol(.12, a, .86), pol(.24, a, 1.02), pol(.36, a, 1.025), pol(.392, a, .96), pol(.392, a, .27), pol(.62, a, .235), pol(.98, a, .17)]
        flow(path, amt, GASM(), n, speed, size, .008, seed + i)

def jet(a, z, r, amt, w=.34, h=.8, tilt=1.25, n=9, rate=1.5, seed=0, parent=None):
    """Soft puffs shooting outwards at angle a."""
    e = empty(pol(r, a, z), parent, (0, tilt, math.radians(a - 90)))
    plume((0, 0, 0), w, h, n, amt, "steam", rate, seed, e)

# ---------------------------------------------------------------- hands
def grip(parent, skin=SKIN, angs=(110, 135, 160, 185), thumb=-110):
    """Vinyl hand holding the cap from above, in cap coordinates; the wrist sits on the axis."""
    K = mat("vinyl", skin, .42)
    e = empty((0, 0, 0), parent)
    ball(.30, (0, .04, 1.42), K, e, (1.2, 1.12, .72))
    ball(.19, (0, .04, 1.64), K, e)
    for i, a in enumerate(angs):
        end = (.80, .72, .73, .82)[i % 4]
        tube([pol(.18, a, 1.44), pol(.42, a, 1.43), pol(.59, a, 1.32), pol(.612, a, 1.10), pol(.612, a, end)], .082, K, e, 18)
        ball(.084, pol(.612, a, end), K, e, (1, 1, 1.15))
        ball(.045, pol(.665, a, end + .01), mat("vinyl", (.90, .62, .48), .3), e, (.9, .9, 1.1), n=14)
    tube([pol(.16, thumb, 1.40), pol(.44, thumb, 1.38), pol(.61, thumb, 1.24), pol(.622, thumb, .90)], .092, K, e, 18)
    ball(.095, pol(.622, thumb, .90), K, e, (1, 1, 1.15))
    return e

def sleeve(path, coat, parent=None, r=.19):
    C = mat("vinyl", coat, .5)
    tube(path, r, C, parent, 24)
    ball(r * 1.16, path[0], C, parent, (1, 1, .55))
    ball(r * 1.02, path[-1], C, parent)

# ---------------------------------------------------------------- hook / close: one single set
def bench(D, phi, amt, seed=0):
    """Hero and bottle on a workbench in front of a petrol wall. phi(t) in degrees, amt(t) gas 0..1."""
    world((.03, .09, .11), .75, (.10, .24, .28))
    stage((.30, .15, .06), (.05, .18, .20), 4., -1.3)
    W = WOODM()
    for i in range(9): box((.02, 10, .012), (-4.4 + i * 1.1, 0, -1.297), mat("wood", (.12, .05, .02), .6, scale=3), None, 0)
    for z in (.15, 1.95):
        box((8.6, .55, .10), (-.9, 3.62, z), W, None, .02)
        for x in (-4.6, -2.4, -.2, 2.0): box((.08, .42, .26), (x, 3.66, z - .17), BRASS(), None, .02)
    tones = [(.10, .36, .34), (.62, .48, .22), (.16, .30, .40), (.70, .62, .46)]
    for i in range(10):
        x, z = -4.7 + i * .82, .20 if i % 3 else 2.0
        G = mat("vinyl", tones[i % 4], .25)
        lathe([(.001, 0), (.20, 0), (.22, .05), (.22, .55), (.09, .80), (.08, 1.02), (.10, 1.03), (.10, 1.12), (.001, 1.13)], G, None, (x, 3.6, z), n=24)
    for x in (-3.6, -2.3, -.9, 2.7):
        tube([(x, 3.1, 4.2), (x, 3.1, 1.62)], .02, DARK(), None, 8)
        lathe([(.26, 1.40), (.23, 1.52), (.08, 1.64), (.001, 1.65)], BRASS(), None, (x, 3.1, 0), n=28)
        ball(.10, (x, 3.1, 1.38), mat("emit", (1, .62, .24), emit=5), n=16)
        point((x, 2.9, 1.2), 14, AMBER, .15)
    bottle()
    rnd = random.Random(4)
    for i in range(22):
        a, ph, s = rnd.uniform(-70, 110), rnd.random(), rnd.uniform(.010, .022)
        o = ball(s, (0, 0, 0), GASM(), n=8)
        bake(o, loc=lambda t, a=a, ph=ph: (lambda z: pol(glass_radius(z) - .022, a, z))(lerp(-.80, -.30, (ph + .35 * t) % 1)))
    c = cap()["root"]
    bake(c, loc=lambda t: (0, 0, PITCH * phi(t) / 360 + .006 * amt(t) * wob(t, 3, 14)), rot=lambda t: (0, 0, math.radians(phi(t))))
    grip(c, SKIN, (95, 122, 149, 176), -62)
    f = person((1.05, 1.3, -1.3), yaw=-.5, **HERO)
    f.root.scale = (2.6, 2.6, 2.6)
    for k in ("L", "R"): f.arm[k].scale = (.001, .001, .001)
    sleeve([(0, .06, 2.06), (.14, .55, 2.0), (.42, 1.15, 1.42), (.66, 1.38, 1.08)], HERO["coat"])
    sleeve([(.98, .20, -.40), (1.40, .42, .05), (1.62, .80, .70), (1.50, 1.08, 1.02)], HERO["coat"])
    K = mat("vinyl", SKIN, .42)
    ball(.20, (.90, .10, -.42), K, None, (.7, 1.1, 1))
    for z in (-.30, -.44, -.58):
        rr = glass_radius(z) + .072
        tube([pol(rr, a, z) for a in (98, 90, 82, 74, 66, 58)], .072, K, None, 16)
        ball(.074, pol(rr, 58, z), K)
    gas((-45, 0, 45, 90), amt, 11, 1.25, .017, seed)
    jet(-45, .47, .42, amt, .36, .95, 1.25, 10, 1.6, seed + 1)
    jet(90, .47, .42, amt, .36, .95, 1.25, 10, 1.6, seed + 2)
    jet(0, .40, .42, lambda t: .7 * amt(t), .20, .62, 1.75, 7, 1.7, seed + 3)
    jet(45, .40, .42, lambda t: .6 * amt(t), .18, .50, 1.95, 7, 1.7, seed + 4)
    three_lights((0, 0, .55), .95, 1.2)
    area((-3., -5., 4.), (1., 1.3, 1.8), 270, (1, .90, .78), 2.)
    area((-1.9, 1.9, 1.5), (0, 0, .6), 85, (1, .58, .24), .8)
    area((-2.2, .8, 3.2), (-2.4, 4., .8), 130, (.55, .85, .95), 2.)
    dust((0, -.5, .7), (1.4, .7, 1.1), 18, seed, (1, .8, .55), .005)
    return f

HOOKCAM, HOOKAIM = (1.28, -2.07, .75), (0, 0, .50)

def shot_hook(D, E):
    p, g = E["puff"], E["glow"]
    phi = lambda t: 700 + 9 * t + 11 * smooth(p - .10, p + .22, t) + 7 * smooth(g - .1, g + .5, t)
    amt = lambda t: clamp(.74 + .26 * bump(t, p + .12, .22) + .22 * bump(t, g + .15, .35))
    bench_deep(D, phi, amt, 10)
    l = point((.52, -.86, .42), 0, (1, .30, .07), .06)
    bake_energy(l, lambda t: 1.2 + 3 * bump(t, p + .05, .2) + 6 * bump(t, g + .1, .35) + 1.5 * smooth(g, g + .6, t))
    camera(keys([(-.4, HOOKCAM), (D + .2, (1.02, -1.52, .50))]), keys([(-.4, HOOKAIM), (D + .2, (0, -.05, .46))]), 45, .75,
           lambda t: (.20, -.33, .48), shake=.002, seed=2, kick=lambda t: .006 * bump(t, p + .08, .12))

# ---------------------------------------------------------------- section in the kitchen
def kitchen():
    """Tiled wall in soft blue, wooden counter, a bright window: setting of the cap section."""
    world((.16, .26, .30), .8, (.40, .55, .62))
    stage((.42, .23, .10), (.20, .36, .40), 2.75, -1.3)
    T = [mat("paint", (.17, .40, .46), .35), mat("paint", (.24, .49, .53), .35), mat("paint", (.62, .60, .48), .4)]
    for i in range(11):
        for j in range(9):
            box((.50, .06, .50), (-2.7 + i * .54, 2.62, -1.0 + j * .54), T[2 if j == 4 else (i * 3 + j * 5) % 2], None, .02)
    box((1.5, .05, 1.9), (1.75, 2.56, 1.75), mat("emit", (.42, .70, .98), emit=1.5), None, 0)
    plate(rrect(1.75, 2.15, .08), rrect(1.45, 1.85, .06), .16, CAPM(), None, (1.75, 2.50, 1.75))
    box((.06, .10, 1.9), (1.75, 2.48, 1.75), CAPM(), None, .01)
    box((1.5, .10, .06), (1.75, 2.48, 1.75), CAPM(), None, .01)
    box((1.95, .40, .08), (1.75, 2.38, .64), WOODM(), None, .02)
    box((2.2, .45, .08), (-1.65, 2.36, 1.75), WOODM(), None, .02)
    for x in (-2.5, -.8): box((.06, .36, .22), (x, 2.40, 1.62), BRASS(), None, .015)
    for i, col in enumerate([(.72, .56, .26), (.12, .30, .32), (.80, .72, .55), (.32, .42, .28)]):
        x = -2.45 + i * .50
        lathe([(.001, 0), (.16, 0), (.18, .04), (.18, .40), (.13, .46), (.001, .47)], mat("vinyl", col, .3), None, (x, 2.34, 1.79), n=24)
        cyl(.14, .07, (x, 2.34, 2.29), BRASS(), n=24)
    tube([(-2.6, 2.48, 1.30), (-.6, 2.48, 1.30)], .025, BRASS(), None, 10)
    for x in (-2.2, -1.6, -1.0):
        tube([(x, 2.44, 1.30), (x, 2.40, .70)], .022, STEEL(), None, 8)
        ball(.13, (x, 2.40, .58), STEEL(), None, (1, .35, 1.2), n=20)
    lathe([(.001, 0), (.24, 0), (.26, .05), (.30, .80), (.285, .80), (.245, .08), (.001, .07)], glassy((.75, .92, 1), .20), None, (-.98, -.85, -1.3), n=32)
    for i in range(3): box((.16, .16, .16), (-1.02 + i * .09, -.86, -1.10 + i * .14), glassy((.85, .95, 1), .35), None, .03, (.3 * i, .2, .5 * i))
    ball(.24, (1.05, -.35, -1.08), mat("vinyl", (.92, .70, .08), .45), None, (1.25, 1, 1))

def shot_twist(D, E):
    kitchen()
    soda_body()
    deep_neck(None, False)
    groove_edges()
    tt, tr = E["turn"], E["rush"]
    phi = lambda t: -35 - 3 * bump(t, tt - .02, .12) + 58 * smooth(tt, tt + .95, t) + 12 * smooth(tr, D, t)
    c = cap(None, 180)["root"]
    push_up = lambda t: smooth(tr - .1, tr + .3, t)
    bake(c, loc=lambda t: (.004 * push_up(t) * wob(t, 5, 16), 0, PITCH * (phi(t) + 35) / 360), rot=lambda t: (0, 0, math.radians(phi(t))))
    for sg in (-1, 1):                                                # the front half opens like the doors of a doll's house
        h = empty((sg * .5, 0, 0), c)
        leaf = cap(h, 270, ext=0, center=-135 if sg > 0 else 135)["root"]
        leaf.location = (-sg * .5, 0, 0)
        bake(h, loc=lambda t, sg=sg: (sg * (.5 + 1.7 * smooth(.12, .85, t)), -.25 * smooth(.05, .5, t), 0), rot=lambda t, sg=sg: (0, 0, sg * 2.2 * smooth(-.15, .60, t)))
    grip(c)
    sleeve([(0, .06, 1.72), (.28, .30, 2.0), (.80, .70, 2.35), (1.7, 1.3, 2.8)], HERO["coat"])
    amt = lambda t: clamp(.35 * smooth(tt + .35, tt + .7, t) + .65 * smooth(tr - .1, tr + .25, t))
    rush((-90, -45, 0, 45, 90), amt, 12, 1.05, .015, 3)
    out = lambda t: smooth(tr, tr + .3, t) * (.85 + .15 * math.sin(t * 9))
    for i, a in enumerate((-90, -45, 45, 90)): jet(a, .24, .52, out, .34, .85, 1.62, 9, 1.5, 20 + i)
    jet(0, .22, .50, lambda t: .6 * out(t), .20, .45, 2.1, 6, 1.5, 27)
    three_lights((0, 0, .6), 1.0, 1.0)
    area((2.0, 2.0, 2.6), (0, 0, .7), 90, (.70, .88, 1), 1.2)
    area((-1.5, -1., 3.4), (0, 2.6, .9), 170, (1, .93, .82), 2.)
    l = point((.35, -.85, .45), 0, (1, .34, .10), .06)
    bake_energy(l, lambda t: .8 + 3 * bump(t, tr + .15, .3) + 1.0 * smooth(tr, tr + .5, t))
    dust((0, -.6, .8), (1.2, .6, 1.), 14, 5, (1, .9, .7), .005)
    camera(keys([(0, (-.75, -3.45, 1.40)), (D + .3, (.55, -2.60, .86))]), keys([(0, (0, 0, .72)), (D + .3, (.02, 0, .55))]), 45, 1.2,
           lambda t: (0, -.36, .6), shake=.003, seed=4, kick=lambda t: .005 * bump(t, tr + .1, .15))

def shot_hold(D, E):
    kitchen()
    bottle()
    th = E["hook_on"]
    phi = lambda t: 35 + 3 * smooth(0, D, t)
    gapz = lambda t: -.036 * (1 - smooth(th - .55, th, t)) + (ring(t - th, .008, 5, 6) if t > th else 0) + .004 * wob(t, 8, 9) * smooth(0, .3, t) * (1 - smooth(th - .2, th, t))
    c = cap(None, 180)["root"]
    bake(c, loc=lambda t: (0, 0, PITCH * (phi(t) + 35) / 360 * 0 + PITCH * phi(t) / 360 + gapz(t)), rot=lambda t: (0, 0, math.radians(phi(t))))
    grip(c)
    sleeve([(0, .06, 1.72), (.28, .30, 2.0), (.80, .70, 2.35), (1.7, 1.3, 2.8)], HERO["coat"])
    for j in range(3):                                                # amber line where ridge and thread segment touch
        A = 360 * (j + 1)
        show_from(helix(.424, Z0 - .034, A - 34, A - 17, .011, AMBERM(7), None, 8), th + .10 * abs(j - 1))
    l = point((-.12, -.66, .60), 0, (1, .56, .18), .05)
    bake_energy(l, lambda t: .8 + 7 * bump(t, th + .08, .2) + 3.6 * smooth(th - .1, th + .3, t))
    gas((-90, -45, 0, 45), lambda t: 1., 20, .95, .017, 9)
    jet(-45, .24, .52, lambda t: .8, .26, .7, 1.8, 8, 1.4, 31)
    jet(0, .22, .50, lambda t: .7, .20, .5, 2.1, 7, 1.4, 32)
    jet(45, .24, .52, lambda t: .8, .26, .7, 1.8, 8, 1.4, 33)
    three_lights((-.1, 0, .6), 1.1, 1.0)
    area((1.4, -2.0, 1.6), (-.3, -.2, .6), 38, (1, .84, .62), .6)
    area((-1.5, -1., 3.4), (-1., 2.6, .9), 170, (1, .86, .66), 2.)
    dust((0, -.6, .6), (.6, .3, .6), 10, 6, (1, .85, .6), .003)
    camera(keys([(-.2, (.95, -2.05, 1.02)), (D + .3, (.26, -1.30, .72))]), keys([(-.2, (-.08, 0, .60)), (D + .3, (-.25, -.18, .565))]), 45, 1.4,
           lambda t: (-.24, -.33, .6), shake=.002, seed=7, kick=lambda t: .004 * bump(t, th + .04, .08))

# ---------------------------------------------------------------- the sunny car
def car():
    world((.05, .13, .16), .8, (.35, .52, .62))
    PT, TAN, PIPE = mat("paint", (.035, .13, .16), .5), mat("vinyl", (.60, .34, .14), .5), mat("vinyl", (.82, .70, .48), .5)
    box((9, 9, .2), (0, 0, -1.05), mat("concrete", (.05, .11, .13), .9, scale=9), None, 0)
    for i in range(5):                                                # channelled upholstery
        x = -1.45 + i * .70
        box((.69, 2.5, .52), (x, .15, -.25), TAN, None, .13)
        box((.69, .40, 2.1), (x, 1.62, .98), TAN, None, .15, (-.14, 0, 0))
        if i: tube([(x - .35, -1.05, -.10), (x - .35, -.9, .0), (x - .35, 1.2, .0)], .018, PIPE, None, 8)
    tube([(-1.8, -1.08, -.02), (1.7, -1.08, -.02)], .035, PIPE, None, 10)
    tube([(-1.8, 1.58, 2.06), (1.7, 1.58, 2.06)], .035, PIPE, None, 10)
    box((3.4, 2.3, .35), (-.05, .2, -.68), DARK(), None, .04)
    for x in (-1.2, 1.1): box((.14, 2.6, .10), (x, .1, -.90), STEEL(), None, .02)
    for x in (-.32, .22): cyl(.03, .5, (x, 1.80, 2.2), STEEL(), n=12)
    box((1.15, .30, .58), (-.05, 1.80, 2.62), TAN, None, .14)
    plate(rrect(8.4, 6.2, .2), rrect(4.6, 1.75, .35), .22, PT, None, (0, 2.75, 2.35 - .25))  # body side, window opening in the middle
    plate(rrect(4.85, 2.0, .42), rrect(4.6, 1.75, .35), .12, BRASS(), None, (0, 2.60, 2.10))
    box((.10, .16, 1.75), (-1.35, 2.68, 2.10), PT, None, .02)
    box((14, .1, 9), (0, 6.5, 3.2), mat("emit", (.36, .66, .96), emit=1.35), None, 0)
    ball(.42, (1.75, 6.1, 3.75), mat("emit", (1, .80, .42), emit=9), n=24)
    for i, (x, h, w) in enumerate([(-3.2, 2.2, 1.0), (-2.1, 1.7, .9), (-.9, 2.5, .8), (.4, 1.6, 1.2), (2.6, 1.9, 1.3)]):
        box((w, .3, h), (x, 5.8, 1.2 + h / 2 - .6), mat("paint", [(.60, .46, .30), (.32, .48, .50), (.72, .60, .42)][i % 3], .7), None, .02)
        for q in range(3): box((w * .55, .05, .12), (x, 5.62, 1.15 + q * .38), mat("paint", (.10, .20, .25), .3), None, 0)
    box((8, 8, .15), (0, -.6, 3.75), mat("vinyl", (.55, .50, .40), .9), None, .02)
    box((.80, 2.4, .55), (-2.35, -.1, -.35), PT, None, .08)             # console and gear lever
    tube([(-2.15, -.5, -.1), (-2.10, -.55, .55)], .035, STEEL(), None, 10)
    ball(.12, (-2.10, -.55, .64), mat("vinyl", (.75, .62, .40), .3), n=20)
    strap([[(1.98, 1.50, 2.6), (1.92, .95, 1.5), (1.80, .55, .35), (1.62, -.35, .06)]], .17, mat("vinyl", (.12, .20, .22), .8))
    box((.24, .30, .07), (1.60, -.48, .07), STEEL(), None, .02, (0, 0, .15))
    box((.12, .10, .03), (1.59, -.56, .115), BRASS(), None, .01, (0, 0, .15))

def shot_warm(D, E):
    car_v2()
    sunglasses_v2((-.15, -1.22, .012), -.50)
    ts, tw = E["sun"], E["swell"]
    S, YAW, LEVEL = .30, .15, .60
    sun, sw = lambda t: smooth(ts - .55, ts + .20, t), lambda t: smooth(tw - .35, tw + .70, t)
    press = lambda t: clamp(sw(t) * (.88 + .07 * math.sin((t - tw) * 11)) + .05 * smooth(tw + .7, D, t))
    # lies along the seat, neck to the left and slightly towards us; the bulging belly lifts it a little
    lift = lambda t: .385 + S * 1.24 * .11 * press(t)
    root = empty((-.72, -.25, .385), None, (0, -math.pi / 2, YAW))
    root.scale = (S, S, S)
    bake(root, loc=lambda t: (-.72, -.25, lift(t)), rot=lambda t: (.010 * sw(t) * wob(t, 2, 8), -math.pi / 2, YAW))
    pet_bottle_v2(root, press, LEVEL)
    deep_neck(root, False)
    c = cap(root, 150)["root"]                                        # section opened towards the camera, up and to the front
    creak = lambda t: sw(t) * (.6 * math.sin(t * 23) + .4 * wob(t, 6, 15))
    bake(c, loc=lambda t: (.008 * creak(t), 0, PITCH * 38 / 360 + .022 * sw(t) + .012 * creak(t)), rot=lambda t: (0, 0, math.radians(38 + 5 * creak(t))))
    rnd = random.Random(8)
    FIZZ = own("fizz", (.95, .85, .68), 1, .35, .15)
    def spot(z, x, t):                                                # just inside the clear wall, on the camera side
        R = (pet_radius_v2(z) - .022) * (1 + (swell_k(z) - 1) * press(t))
        x = clamp(x, -.92 * R, min(.90 * R, LEVEL - .05))
        return (x, -math.sqrt(max(.001, R * R - x * x)), z)
    prog = lambda t: .22 * t + .50 * max(0, t - ts) ** 1.5 / 1.5
    for i in range(50):                                               # rising stream; local +x is up
        z, ph, s, k = rnd.uniform(-2.25, -.35) if i % 5 else rnd.uniform(-4.95, -4.42), rnd.random(), rnd.uniform(.026, .050), rnd.uniform(.7, 1.3)
        o = ball(s, (0, 0, 0), FIZZ, root, n=8)
        def u(t, ph=ph, k=k): return (ph + k * prog(t)) % 1
        bake(o, loc=lambda t, z=z, u=u: spot(z, lerp(-.85, LEVEL, u(t)), t),
             scale=lambda t, u=u: (lambda e: (e, e, e))(max(.001, (.55 + .55 * sun(t)) * min(1, u(t) * 7, (1 - u(t)) * 7))))
    for i in range(80):                                               # crowd that gathers under the surface and in the shoulder
        z1 = rnd.uniform(-2.28, -.22) if i % 6 else rnd.uniform(-4.95, -4.40)
        x1, s, t0 = LEVEL - .05 - abs(rnd.gauss(0, .20)), rnd.uniform(.030, .066), rnd.uniform(ts - .2, tw + .9)
        o = ball(s, (0, 0, 0), FIZZ, root, n=8)
        bake(o, loc=lambda t, z1=z1, x1=x1, t0=t0, i=i: spot(z1, lerp(-.80, x1, smooth(t0, t0 + .75, t)) + .025 * wob(t, i, 3), t),
             scale=lambda t, t0=t0: (lambda e: (e, e, e))(max(.001, smooth(t0 - .05, t0 + .3, t) * (.8 + .35 * sw(t)))))
    # low sun through the side window: the opening throws a bright patch over cushion and bottle
    l = area((3.6, .8, 3.2), (0, -.2, .3), 60, (1, .66, .30), .30)
    bake(l, loc=lambda t: (3.6, 1.15 - .35 * smooth(0, tw, t), 3.0 + .2 * smooth(0, tw, t)))
    bake_energy(l, lambda t: 60 + 900 * sun(t) + 80 * sw(t))
    three_lights((0, 0, .5), .95, 1.6)
    area((-1.2, -2.2, 2.4), (0, .9, .6), 75, (.80, .92, 1), 1.6)
    area((-.8, -.6, 2.3), (1.4, .8, .8), 30, (1, .86, .68), .9)
    g = point((-1.08, -.78, .72), 0, (1, .42, .16), .05)
    bake_energy(g, lambda t: .8 + 1.6 * press(t))
    dust((.3, -.2, 1.0), (1.0, .8, .7), 26, 12, (1, .74, .36), .007)
    camera(keys([(-.2, (-2.25, -3.52, 1.94)), (tw - .1, (-2.10, -3.24, 1.80)), (D + .3, (-2.00, -2.56, 1.48))]),
           keys([(-.2, (0, -.10, .05)), (tw - .1, (-.05, -.12, .08)), (D + .3, (-.45, -.20, .18))]), 45, 4.0,
           lambda t: (-.55, -.42, .45), shake=.004, seed=9, kick=lambda t: .003 * sw(t))

# ---------------------------------------------------------------- the seventies
def seventies():
    world((.20, .15, .08), .8, (.42, .34, .20))
    stage((.36, .19, .08), (.46, .33, .13), 3.1, -1.3)
    A, B, C = mat("paint", (.70, .54, .26), .6), mat("paint", (.10, .30, .30), .6), mat("paint", (.80, .70, .48), .6)
    for i in range(8):
        for j in range(7):
            x, z = -3.0 + i * .86 + (.43 if j % 2 else 0), -.6 + j * .74
            disc(.33, .03, A, None, (x, 2.985, z), 28)
            disc(.21, .03, B if (i + j) % 2 else C, None, (x, 2.965, z), 24)
            disc(.09, .03, A, None, (x, 2.945, z), 16)
    box((9, .12, .22), (0, 2.92, -1.18), WOODM(), None, .02)
    box((2.3, .5, .09), (-1.65, 2.72, .35), WOODM(), None, .02)
    for x in (-2.5, -.8): box((.07, .4, .24), (x, 2.76, .20), BRASS(), None, .015)
    box((.95, .32, .58), (-1.95, 2.68, .69), WOODM(), None, .05)       # transistor radio
    disc(.20, .04, DARK(), None, (-2.15, 2.50, .69), 28)
    for q in range(5): box((.34, .03, .015), (-2.15, 2.47, .57 + q * .06), BRASS(), None, 0)
    for z in (.58, .80): disc(.06, .08, BRASS(), None, (-1.68, 2.49, z), 20)
    tube([(-2.38, 2.68, .98), (-2.30, 2.68, 1.14), (-1.60, 2.68, 1.14), (-1.52, 2.68, .98)], .02, STEEL(), None, 8)
    lathe([(.001, 0), (.16, 0), (.21, .15), (.12, .38), (.15, .44), (.001, .43)], mat("vinyl", (.12, .36, .38), .3), None, (-.95, 2.70, .40), n=28)
    for i in range(5): ball(.11, (-.95 + .15 * math.cos(i * 1.3), 2.70, .98 + .10 * math.sin(i * 2.1)), mat("vinyl", (.86, .66, .16), .6), n=14)
    tube([(-1.35, 1.9, 5.), (-1.35, 1.9, 2.75)], .025, DARK(), None, 8)
    lathe([(.46, 2.25), (.44, 2.40), (.26, 2.66), (.08, 2.78), (.001, 2.79)], mat("paint", (.85, .55, .12), .4), None, (-1.35, 1.9, 0), n=36)
    ball(.15, (-1.35, 1.9, 2.27), mat("emit", (1, .68, .30), emit=6), n=18)
    point((-1.35, 1.7, 2.0), 60, AMBER, .2)

def shot_missile(D, E):
    seventies()
    A7, B7, C7 = mat("paint", (.70, .54, .26), .6), mat("paint", (.10, .30, .30), .6), mat("paint", (.80, .70, .48), .6)
    for i, j in [(i, j) for i in range(8) for j in (7, 8)] + [(8, j) for j in range(7)]:   # wallpaper goes on for the wide final framing
        x, z = -3.0 + i * .86 + (.43 if j % 2 else 0), -.6 + j * .74
        disc(.33, .03, A7, None, (x, 2.985, z), 28)
        disc(.21, .03, B7 if (i + j) % 2 else C7, None, (x, 2.965, z), 24)
        disc(.09, .03, A7, None, (x, 2.945, z), 16)
    tq, t1, tp = E["quarter"], E["oneturn"], E["pop"]
    j1, j2 = tq + 1.0, tq + 1.65                                      # the two moments when a stacked turn lets go
    G, GT = mat("vinyl", (.10, .34, .17), .22), mat("vinyl", (.42, .66, .38), .3)
    bottle(None, False, G, GT, band=False)
    helix(.375, Z0, 1074, 1132, .038, GT)                             # the top green turn runs on a little further
    rnd = random.Random(2)
    c = cap(None, 180, SILVER(), mat("metal", (.90, .90, .88), .22), mat("metal", (.30, .33, .36), .30), False, 75)
    for z in (.30, .86, .92): cutaway([(.505, z - .016), (.522, z), (.505, z + .016)], SILVER(), c["root"], wall=.03, open_=181, rim=SILVER())
    fly = lambda t: 1 - (1 - clamp((t - tp) / 1.25)) ** 3
    turn = lambda t: smooth(tq, tq + .65, t)
    strain = lambda t: smooth(t1, tp, t) * (1 if t < tp else 0)
    phi = lambda t: -45 - 4 * bump(t, tq - .15, .14) + 90 * turn(t) + 10 * smooth(t1 + .4, tp, t)
    # quarter twist along the thread, then two pitches up: only the lowest ridge is left under the top green turn
    base = lambda t: PITCH * phi(t) / 360 + PITCH * (smooth(j1, j1 + .25, t) + smooth(j2, j2 + .25, t)) - abs(ring(t - j1 - .25, .012, 4, 8)) - abs(ring(t - j2 - .25, .012, 4, 8))
    # the cap stops in the air just above the mouth, far from the figure
    bake(c["root"], loc=lambda t: (.008 * strain(t) * wob(t, 1, 18) - .05 * fly(t), -.06 * fly(t), base(t) + .005 * strain(t) * wob(t, 4, 20) + .62 * fly(t)),
         rot=lambda t: (.08 * fly(t), .02 * strain(t) * wob(t, 6, 10) + .16 * fly(t), math.radians(phi(t)) - .35 * fly(t)))
    def spread(t):                                                    # ridges spring outwards while they jump over a green turn
        k = 0
        for a, b in ((j1, j1 + .25), (j2, j2 + .25), (tp, tp + .5)): k = max(k, smooth(a - .09, a, t) * (1 - smooth(b, b + .10, t)))
        return (1 + .10 * k, 1 + .10 * k, 1)
    for o in c["rings"]: bake(o, scale=spread)
    offs = [j1, j2, t1 - .3]
    for j in range(3):                                                # faint contact lines go out turn by turn
        A = 360 * (j + 1)
        show_from(helix(.430, Z0 - .034, A - 42, A + 24, .009, AMBERM(1.8), None, 8), tq + .7, offs[j])
    show_from(helix(.438, Z0 - .034, 1036, 1108, .019, AMBERM(10), None, 10), t1 - .3, tp)
    l = point((.02, -.70, .80), 0, (1, .56, .16), .04)
    bake_energy(l, lambda t: (.6 + 6 * smooth(t1 - .35, t1 + .15, t) * (1 + .30 * math.sin(t * 8))) * (1 - smooth(tp, tp + .15, t)))
    for i in range(40):                                               # pressure crowding under the roof of the cap
        a, r, ph, s = rnd.uniform(0, 360), rnd.uniform(.02, .24), rnd.random(), rnd.uniform(.012, .024)
        o = ball(s, (0, 0, 0), GASM(), n=8)
        bake(o, loc=lambda t, a=a, r=r, ph=ph: (lambda u: pol(r * (1 + .8 * u * fly(t)), a + 40 * t, .60 + (.40 + base(t) + .55 * fly(t)) * u))((ph + t * .7) % 1),
             scale=lambda t, ph=ph: (lambda e: (e, e, e))(min(1, ((ph + t * .7) % 1) * 6, (1 - (ph + t * .7) % 1) * 6)))
    x_in, z_in = lambda t: 1 - smooth(.05, .75, t) + smooth(tq + 1.0, tq + 1.8, t), lambda t: 1 - smooth(.60, 1.15, t) + smooth(tq + .72, tq + 1.22, t)
    seen = lambda t: 1 if t < tq + 2.0 else .001
    off = lambda t: (1.9 * x_in(t), -.05 * x_in(t), .62 * z_in(t) + base(t))
    COAT = (.05, .30, .36)
    h = empty((0, 0, 0))
    bake(h, loc=off, rot=lambda t: (0, 0, math.radians(phi(t))), scale=lambda t: (seen(t),) * 3)
    grip(h, (.86, .58, .42), (112, 137, 162, 187), -112)
    ha = empty((0, 0, 0))
    bake(ha, loc=off, scale=lambda t: (seen(t),) * 3)
    sleeve([(0, .06, 1.74), (.30, .25, 2.02), (.85, .55, 2.35), (1.9, 1.0, 2.8)], COAT, ha)
    # the figure starts close behind the bottle and steps to the right and back while the close-up hides it
    f = person((1.42, 1.25, -1.3), COAT, (.86, .58, .42), (.22, .10, .04), (.20, .13, .07), "short", yaw=-.55, shirt=(.80, .66, .36))
    f.root.scale = (2.45, 2.45, 2.45)
    away = lambda t: smooth(t1, t1 + 1.0, t)
    back = lambda t: smooth(tp + .08, tp + .70, t)
    bake(f.root, loc=lambda t: (lerp(1.42, 2.0, away(t)), lerp(1.25, 1.5, away(t)), -1.3), rot=lambda t: (0, 0, lerp(-.55, -.85, away(t))))
    bake(f.body, rot=lambda t: (.10 * smooth(0, 3, t) * (1 - back(t)) - .31 * back(t) - .02 * smooth(tp + .7, D, t), .06 * back(t), 0))
    bake(f.head, rot=lambda t: (.16 * (1 - back(t)) - .05 * back(t), .03 * math.sin(t * 1.4), 0))
    f.arms(lambda t: (lerp(-.15, -2.25, back(t)), lerp(.2, .75, back(t))))
    f.brow(lambda t: (.035 * back(t), .25 * back(t)))
    f.blink([1.2, 3.9, 6.4], lambda t: 1 + .18 * back(t))
    bake(f.mouth, scale=lambda t: (1.2 - .15 * back(t), .4, .35 + .75 * back(t)))
    burst = lambda t: smooth(tp, tp + .12, t) * (1 - .55 * smooth(tp + .4, D, t))
    plume((0, 0, 1.0), .42, .75, 18, burst, "steam", .8, 41)
    for i, a in enumerate((-100, -50, 60)): jet(a, 1.02, .30, lambda t: .8 * burst(t), .26, .6, .9, 6, .8, 45 + i)
    three_lights((0, 0, .75), 1.15, 1.3)
    area((-3.0, -5.2, 4.2), (1.9, 1.5, 1.5), 480, (1, .88, .72), 2.)
    area((4.4, -2.6, 2.4), (2.1, 1.6, 1.5), 150, (.55, .78, 1), 1.6)
    area((-1.0, .2, 3.6), (0, 3.1, 1.0), 170, (1, .82, .55), 2.)
    area((1.6, .2, 4.4), (1.8, 3.1, 2.0), 130, (1, .84, .60), 2.)
    dust((0, -.6, 1.), (1.4, .7, 1.4), 20, 14, (1, .8, .5), .006)
    camera(keys([(0, (-.95, -3.45, 1.45)), (tq, (-.35, -2.95, 1.10)), (tq + 1.5, (.80, -2.45, 1.10)), (t1 + .2, (.66, -1.85, .98)), (tp - .05, (.46, -1.66, .95)), (tp + .80, (.95, -7.80, 2.0)), (D + .5, (1.0, -7.60, 1.9))]),
           keys([(0, (.04, 0, .84)), (tq, (0, 0, .76)), (tq + 1.5, (-.01, 0, .84)), (t1 + .2, (-.02, 0, .90)), (tp - .05, (-.02, -.05, .90)), (tp + .80, (1.08, .5, 1.12)), (D + .5, (1.08, .5, 1.14))]), 45, 1.8,
           keys([(0, (0, -.4, .7)), (tq, (0, -.4, .7)), (t1, (0, -.42, .82)), (tp, (0, -.42, .82)), (tp + .8, (1.0, .5, 1.6))]), shake=.003, seed=11,
           kick=lambda t: .003 * strain(t) + (.03 * math.exp(-6 * (t - tp)) if t >= tp else 0))

# ---------------------------------------------------------------- the inventor
def office():
    world((.12, .08, .05), .8, (.30, .20, .12))
    stage((.26, .12, .05), (.34, .20, .10), 1.75, 0, w=10)
    W, DW = WOODM(), mat("wood", (.17, .075, .03), .55, scale=3)
    for i in range(13): box((.03, .05, 3.2), (-3.0 + i * .5, 1.63, 1.6), DW, None, .008)
    rnd = random.Random(6)
    cols = [(.70, .54, .30), (.12, .28, .30), (.42, .30, .16), (.78, .68, .48), (.22, .34, .26)]
    for z in (.95, 1.42, 1.89):                                       # shelves full of files
        box((2.3, .34, .045), (-.75, 1.42, z), W, None, .01)
        x = -1.82
        for i in range(22):
            w, h = rnd.uniform(.05, .11), rnd.uniform(.26, .38)
            if x + w < .33: box((w * .92, .24, h), (x + w / 2, 1.42, z + .023 + h / 2), mat("paint", cols[rnd.randrange(5)], .6), None, .008)
            x += w
    for x in (-1.92, .42): box((.06, .36, 2.2), (x, 1.42, 1.1), W, None, .01)
    box((.95, .04, 1.15), (1.15, 1.60, 1.60), mat("emit", (.16, .36, .56), emit=1.2), None, 0)
    plate(rrect(1.12, 1.32, .05), rrect(.93, 1.13, .04), .10, W, None, (1.15, 1.55, 1.60))
    box((.04, .06, 1.15), (1.15, 1.54, 1.60), W, None, .005)
    box((.95, .06, .04), (1.15, 1.54, 1.60), W, None, .005)
    for i, (x, h) in enumerate(((.82, .32), (1.02, .50), (1.28, .28), (1.48, .42))): box((.17, .02, h), (x, 1.572, 1.03 + h / 2), mat("paint", (.05, .13, .18), .6), None, 0)
    for i in range(5): box((.035, .02, .035), (.80 + i * .17, 1.556, 1.18 + .07 * (i % 3)), mat("emit", (1, .70, .30), emit=4), None, 0)
    box((2.3, .84, .06), (.05, -.64, .63), W, None, .015)              # drafting table
    box((2.1, .05, .12), (.05, -.98, .55), DW, None, .01)
    for x in (-.95, 1.05):
        for y in (-.95, -.32): box((.08, .08, .60), (x, y, .30), DW, None, .01)
    box((.58, .40, .008), (-.42, -.80, .664), mat("paint", (.86, .80, .64), .8), None, 0, (0, 0, .10))
    ink = mat("vinyl", (.03, .16, .22), .6)
    for r in (.07, .11, .13): tube([(-.55 + r * math.cos(i * .2618), -.80 + r * math.sin(i * .2618), .670) for i in range(25)], .003, ink, None, 6)
    for i in range(5): box((.18, .004, .003), (-.29, -.88 + i * .04, .670), ink, None, 0, (0, 0, .10))
    box((.62, .035, .012), (-.40, -.985, .668), BRASS(), None, .004, (0, 0, .10))
    lathe([(.001, 0), (.055, 0), (.06, .12), (.05, .12), (.045, .01), (.001, .01)], mat("vinyl", (.10, .30, .32), .4), None, (-.78, -.50, .66), n=20)
    for i in range(4): cyl(.008, .20, (-.79 + i * .014, -.50 + .01 * i, .78), mat("paint", [(.85, .62, .15), (.12, .32, .35)][i % 2], .5), None, (.12 * i - .2, .10 * i - .15, 0), 8)
    cyl(.10, .025, (.98, -.42, .675), BRASS(), n=28)                   # brass lamp
    tube([(.98, -.42, .68), (1.03, -.40, 1.10), (.90, -.42, 1.55), (.70, -.48, 1.66)], .014, BRASS(), None, 10)
    s = empty((.66, -.50, 1.63), None, (0, .30, 0))
    lathe([(.15, -.10), (.14, -.06), (.06, .05), (.03, .07), (.001, .075)], mat("paint", (.05, .26, .24), .35), s, n=32)
    ball(.045, (0, 0, -.06), mat("emit", (1, .74, .38), emit=12), s, n=16)
    point((.63, -.52, 1.48), 16, (1, .68, .34), .06)

def shot_walker(D, E):
    office()
    tf, tv = E["file"], E["vent"]
    COAT, K = (.13, .22, .34), (.80, .52, .38)
    f = person((-.18, .02, 0), COAT, K, (.34, .32, .30), (.06, .06, .07), "short", yaw=.12, shirt=(.86, .82, .72))
    for x in (-.105, .105): tube([(x + .072 * math.cos(i * .2618), -.300 - .012 * math.cos(i * .2618) * (1 if x > 0 else -1) * -1, .265 + .072 * math.sin(i * .2618)) for i in range(25)], .009, BRASS(), f.head, 8)
    tube([(-.035, -.306, .272), (0, -.312, .280), (.035, -.306, .272)], .008, BRASS(), f.head, 8)
    put = lambda t: smooth(tf - 1.35, tf, t)
    spin = lambda t: .10 * math.sin(t * 1.1) + .85 * smooth(tf + .35, tv + .7, t)
    # left arm: shows the file, lowers it to the table, lets go and withdraws upwards
    lean = lambda t: .10 * put(t) - .06 * smooth(tf + .2, tf + .9, t) + .02 * smooth(tv - .4, tv, t)
    pitch = lambda t: lerp(-2.17 + .15 * smooth(0, tf - 1.35, t) + .03 * math.sin(t * 3) * (1 - put(t)), -1.125, put(t)) - .50 * smooth(tf + .12, tf + .75, t) + .05 * math.sin((t - tf) * 2) * smooth(tf + .75, tf + 1.2, t)
    f.arms(lambda t: {"L": (pitch(t), 0), "R": (-1.72 + .10 * math.sin(spin(t) * 5), .30)})
    bake(f.body, rot=lambda t: (lean(t), .02 * math.sin((t - tf) * 1.2) * smooth(tf + .1, tf + .8, t), 0))
    bake(f.head, rot=lambda t: (.12 + .05 * math.sin(t * 1.6), 0, lerp(-.10 - .22 * put(t), .42, smooth(tf + .15, tf + .7, t))))
    f.brow(lambda t: (.012 + .022 * smooth(tv, tv + .3, t), -.08))
    f.blink([.9, 2.3, 3.8, 5.2])
    def hand(t):                                                      # centre of the left hand in the figure's own space
        b, q = lean(t), lean(t) + pitch(t)
        return (-.225, -.4 * math.sin(b) + .335 * math.sin(q), .5 + .4 * math.cos(b) - .335 * math.cos(q))
    def edge(t):                                                      # edge of the folder that the hand holds
        x, y, z = hand(t)
        return (x, y, z - lerp(.030, .055, put(t)))
    def tip(t):                                                       # hanging at first; the lower edge then slides forward on the table
        return math.asin(clamp((edge(t)[2] - .669) / .33, 0, .97))
    held = lambda t: min(t, tf)
    fo = empty((0, 0, 0), f.root)                                     # manila folder; its origin is the held edge, it extends to local -y
    M = mat("paint", (.84, .62, .32), .7)
    INK = mat("vinyl", (.08, .28, .30), .6)
    box((.44, .32, .010), (.03, -.16, .005), M, fo, .003)
    box((.42, .30, .016), (.03, -.164, .017), mat("paint", (.92, .88, .76), .8), fo, .003)
    box((.44, .32, .008), (.03, -.16, .029), M, fo, .003)
    box((.13, .05, .008), (-.12, .015, .029), M, fo, .003)
    box((.20, .10, .004), (.03, -.13, .034), mat("paint", (.90, .86, .74), .8), fo, .002)
    for i in range(3): box((.15, .006, .003), (.03, -.105 - i * .025, .037), INK, fo, 0)
    strap([[(-.192, -.24, .036), (.03, -.24, .038), (.252, -.24, .036)]], .025, INK, fo)
    ball(.016, (.03, -.24, .042), BRASS(), fo, n=12)
    bake(fo, loc=lambda t: edge(held(t)), rot=lambda t: (tip(held(t)), 0, 0))
    SK = mat("vinyl", K, .42)
    dg = empty((0, 0, 0), f.root)                                     # thumb in front of the edge, fingers behind it
    bake(dg, loc=edge, rot=lambda t: (tip(held(t)), 0, 0))
    tube([(.012, .030, .035), (.008, -.010, .066), (.0, -.050, .064), (-.004, -.085, .056)], .021, SK, dg, 12)
    ball(.0225, (-.004, -.085, .056), SK, dg, n=14)
    fi = empty((0, 0, 0), dg)
    for x in (-.045, -.005, .035):
        tube([(x, .030, .020), (x, .022, -.012), (x, -.030, -.022), (x, -.090, -.022)], .019, SK, fi, 10)
        ball(.020, (x, -.090, -.022), SK, fi, n=12)
    bake(fi, scale=lambda t: (lambda e: (e, e, e))(max(.001, 1 - smooth(tf - .40, tf - .08, t))))   # slide out before the folder lies flat
    root = empty((.24, -.55, .66))                                    # oversized model: silver cap on a short green bottle neck
    root.scale = (.42, .42, .42)
    G, GT = mat("vinyl", (.10, .34, .17), .22), mat("vinyl", (.42, .66, .38), .3)
    lathe([(.001, 0), (.68, 0), (.71, .03), (.68, .11), (.58, .20), (.48, .27), (.44, .33), (.44, 1.10), (.41, 1.13), (.001, 1.13)], G, root, n=64)
    lathe([(.43, .325), (.545, .345), (.56, .365), (.56, .39), (.545, .41), (.43, .43)], G, root, n=64)
    helix(.462, .475, 0, 800, .038, GT, root)
    turner = empty((0, 0, 0), root)
    bake(turner, loc=lambda t: (0, 0, PITCH * spin(t) / 6.2832 + .004 * smooth(tv, tv + .1, t) * wob(t, 2, 15)), rot=lambda t: (0, 0, spin(t)))
    vent_cap(turner)
    puff = lambda t: smooth(tv - .02, tv + .22, t) * (.85 + .15 * math.sin(t * 10))
    for i, a in enumerate((-90, -45, 0, 45)):
        jet(a, .98, .64, lambda t, a=a: puff(t) * (.6 if a == -45 else 1), .24, .85, 1.15, 8, 1.35, 60 + i, turner)
        flow([pol(.58, a, .95), pol(.85, a, 1.02), pol(1.25, a, 1.22)], puff, GASM(), 7, 1.3, .020, .02, 70 + i, turner)
    three_lights((.1, -.2, 1.), 1.0, 1.1)
    area((-1.6, -2.4, 2.4), (0, -.2, 1.), 60, (1, .82, .58), .9)
    area((0, .4, 2.9), (-.4, 1.7, 1.3), 50, (1, .72, .42), 1.4)
    g = point((.24, -1.12, .92), 0, (1, .36, .12), .05)
    bake_energy(g, lambda t: .4 + 2.0 * smooth(tv - .2, tv + .2, t))
    dust((.1, -.6, 1.2), (.9, .5, .6), 26, 17, (1, .78, .45), .004)
    camera(keys([(-.2, (-.55, -3.38, 1.62)), (tf, (-.22, -3.15, 1.52)), (D + .3, (.42, -2.70, 1.34))]),
           keys([(-.2, (-.02, -.25, .95)), (tf, (.0, -.28, .94)), (D + .3, (.09, -.40, .93))]), 45, 1.8,
           keys([(0, (-.30, -.30, 1.1)), (tf + .4, (-.05, -.45, 1.0)), (tv, (.22, -.78, 1.05))]), shake=.003, seed=13)

# ---------------------------------------------------------------- back to the first frame
def shot_close(D, E):
    th, tg = E["hiss_go"], E["gap"]
    phi = lambda t: 648 - 5 * bump(t, th - .15, .16) + 26 * smooth(th - .05, th + .55, t) + 26 * clamp((t - th) / (D - th)) ** 1.25
    amt = lambda t: clamp(.74 * smooth(th, th + .30, t) + .26 * bump(t, th + .35, .25))
    f = bench(D, phi, amt, 10)
    bake(f.head, rot=lambda t: (.20 - .10 * smooth(th, th + .4, t) + .03 * math.sin(t * 2), .05 * math.sin(t * 1.3), -.12))
    f.brow(lambda t: (.026 * smooth(th, th + .25, t), -.10 * smooth(th + .3, th + .8, t)))
    f.blink([.45, 1.9], lambda t: 1 + .12 * bump(t, th + .25, .3))
    bake(f.mouth, scale=lambda t: (1.2 + .5 * smooth(th + .2, th + .7, t), .4, .35 + .25 * bump(t, th + .3, .3)))
    l = point((.52, -.86, .42), 0, (1, .30, .07), .06)
    bake_energy(l, lambda t: 1.2 + 5 * bump(t, th + .2, .3) + 6 * bump(t, tg + .25, .35) + .4 * smooth(tg, D, t))
    camera(keys([(-.3, (-.55, -5.05, 1.95)), (tg - .75, (-.25, -4.65, 1.75)), (D, HOOKCAM)]),
           keys([(-.3, (.52, .3, 1.20)), (tg - .75, (.46, .25, 1.12)), (D, HOOKAIM)]), 45, .75,
           keys([(0, (.40, .20, 1.1)), (tg - .75, (.25, -.1, .8)), (D, (.20, -.33, .48))]), shake=.002, seed=2)

def deep_neck(parent=None, cuts=True):
    """Bottle neck with eight real recesses: teal lands stand proud, the vermilion floor and walls lie behind the thread surface."""
    P, T = PET(), THREADM()
    FLOOR = own("slitfloor", VERMILION, 1, .38, .4)
    WALL = own("slitwall", (.62, .035, .008), 1, .10, .45, VERMILION)
    SHADE = own("slitshade", (.10, .008, .004), 1, 0, .7)
    ro, ri, w = .37, .28, .062                                        # land surface, foot of the land, half width of a slit
    qo, qi = math.degrees(math.asin(w / ro)), math.degrees(math.asin(w / ri))
    lathe([(.285, .13), (.285, .965), (.265, .98), (.24, .98), (.225, .96), (.225, .55), (.001, .54)], P, parent, n=64, sharp=True)
    lathe([(.355, -.03), (.36, .14), (.285, .147)], P, parent, n=64)
    lathe([(.35, .05), (.485, .075), (.50, .09), (.50, .115), (.485, .13), (.35, .145)], P, parent, n=64)
    lathe([(.37, .155), (.465, .155), (.472, .165), (.472, .195), (.465, .205), (.37, .205)], CAPM(), parent, n=64)
    for i in range(16): box((.03, .03, .02), pol(.452, i * 22.5 + 6, .212), CAPM(), parent, .004, (0, 0, math.radians(i * 22.5 + 6)))
    for a in FRONT:
        e = empty((0, 0, 0), parent, (0, 0, math.radians(a)))
        pts = []
        for i in range(11):
            q = math.radians(lerp(45 - qo, qo, i / 10))
            pts.append((ro * math.sin(q), ro * math.cos(q)))
        for i in range(11):
            q = math.radians(lerp(qi, 45 - qi, i / 10))
            pts.append((ri * math.sin(q), ri * math.cos(q)))
        prism(pts, .83, P, e, (0, 0, .555), (math.pi / 2, 0, 0), .006)
        box((.122, .03, .82), (0, -.279, .555), FLOOR, e, 0)
        for sg in (-1, 1):
            box((.008, .078, .82), (sg * .058, -.322, .555), WALL, e, 0)
            box((.016, .008, .82), (sg * .047, -.293, .555), SHADE, e, 0)
    CF = CUTM()
    for j in range(3):
        for a in FRONT:
            a0, a1 = 360 * j + a + 9.7, 360 * j + a + 35.3
            helix(.38, Z0, a0, a1, .04, T, parent)
            if cuts:
                for q in (a0, a1): cyl(.0405, .006, pol(.38, q, Z0 + PITCH * q / 360), CF, parent, (0, math.pi / 2, math.radians(q)), 18)

def gas_deep(angs, amt, n=12, speed=1.1, size=.018, seed=0):
    """Like gas(), but the beads run down inside the recessed slits."""
    for i, a in enumerate(angs):
        path = [pol(.12, a, .86), pol(.24, a, 1.02), pol(.33, a, 1.02), pol(.335, a, .95), pol(.335, a, .34), pol(.50, a, .262), pol(.66, a, .235), pol(.98, a, .17)]
        flow(path, amt, GASM(), n, speed, size, .006, seed + i)

def bench_deep(D, phi, amt, seed=0):
    """Same set as bench(), with the neck whose slits are really cut into the wall."""
    world((.03, .09, .11), .75, (.10, .24, .28))
    stage((.30, .15, .06), (.05, .18, .20), 4., -1.3)
    W = WOODM()
    for i in range(9): box((.02, 10, .012), (-4.4 + i * 1.1, 0, -1.297), mat("wood", (.12, .05, .02), .6, scale=3), None, 0)
    for z in (.15, 1.95):
        box((8.6, .55, .10), (-.9, 3.62, z), W, None, .02)
        for x in (-4.6, -2.4, -.2, 2.0): box((.08, .42, .26), (x, 3.66, z - .17), BRASS(), None, .02)
    tones = [(.10, .36, .34), (.62, .48, .22), (.16, .30, .40), (.70, .62, .46)]
    for i in range(10):
        x, z = -4.7 + i * .82, .20 if i % 3 else 2.0
        G = mat("vinyl", tones[i % 4], .25)
        lathe([(.001, 0), (.20, 0), (.22, .05), (.22, .55), (.09, .80), (.08, 1.02), (.10, 1.03), (.10, 1.12), (.001, 1.13)], G, None, (x, 3.6, z), n=24)
    for x in (-3.6, -2.3, -.9, 2.7):
        tube([(x, 3.1, 4.2), (x, 3.1, 1.62)], .02, DARK(), None, 8)
        lathe([(.26, 1.40), (.23, 1.52), (.08, 1.64), (.001, 1.65)], BRASS(), None, (x, 3.1, 0), n=28)
        ball(.10, (x, 3.1, 1.38), mat("emit", (1, .62, .24), emit=5), n=16)
        point((x, 2.9, 1.2), 14, AMBER, .15)
    lathe([(.001, -1.3), (.70, -1.3), (.82, -1.22), (.85, -1.0), (.85, -.62), (.78, -.42), (.60, -.22), (.42, -.06), (.36, 0)], glassy((.55, .85, .82), .20), n=64)
    lathe([(.001, -1.26), (.66, -1.26), (.775, -1.19), (.805, -1.0), (.805, -.62), (.735, -.42), (.60, -.27), (.58, -.255), (.001, -.25)], SODA(), n=64)
    lathe([(.858, -1.09), (.864, -1.08), (.864, -.85), (.858, -.84)], CAPM(), n=64)
    lathe([(.864, -1.0), (.870, -.995), (.870, -.935), (.864, -.93)], mat("paint", (.03, .22, .25), .4), n=64)
    deep_neck()
    rnd = random.Random(4)
    for i in range(22):
        a, ph, s = rnd.uniform(-70, 110), rnd.random(), rnd.uniform(.010, .022)
        o = ball(s, (0, 0, 0), GASM(), n=8)
        bake(o, loc=lambda t, a=a, ph=ph: (lambda z: pol(glass_radius(z) - .022, a, z))(lerp(-.80, -.30, (ph + .35 * t) % 1)))
    c = cap()["root"]
    bake(c, loc=lambda t: (0, 0, PITCH * phi(t) / 360 + .006 * amt(t) * wob(t, 3, 14)), rot=lambda t: (0, 0, math.radians(phi(t))))
    grip(c, SKIN, (95, 122, 149, 176), -62)
    f = person((1.05, 1.3, -1.3), yaw=-.5, **HERO)
    f.root.scale = (2.6, 2.6, 2.6)
    for k in ("L", "R"): f.arm[k].scale = (.001, .001, .001)
    sleeve([(0, .06, 2.06), (.14, .55, 2.0), (.42, 1.15, 1.42), (.66, 1.38, 1.08)], HERO["coat"])
    sleeve([(.98, .20, -.40), (1.40, .42, .05), (1.62, .80, .70), (1.50, 1.08, 1.02)], HERO["coat"])
    K = mat("vinyl", SKIN, .42)
    ball(.20, (.90, .10, -.42), K, None, (.7, 1.1, 1))
    for z in (-.30, -.44, -.58):
        rr = glass_radius(z) + .072
        tube([pol(rr, a, z) for a in (98, 90, 82, 74, 66, 58)], .072, K, None, 16)
        ball(.074, pol(rr, 58, z), K)
    gas_deep((-45, 0, 45, 90), amt, 11, 1.25, .017, seed)
    jet(-45, .47, .42, amt, .36, .95, 1.25, 10, 1.6, seed + 1)
    jet(90, .47, .42, amt, .36, .95, 1.25, 10, 1.6, seed + 2)
    jet(0, .40, .42, lambda t: .6 * amt(t), .18, .62, 1.75, 6, 1.7, seed + 3)
    jet(45, .40, .42, lambda t: .5 * amt(t), .16, .50, 1.95, 6, 1.7, seed + 4)
    three_lights((0, 0, .55), .95, 1.2)
    area((-3., -5., 4.), (1., 1.3, 1.8), 270, (1, .90, .78), 2.)
    area((-1.9, 1.9, 1.5), (0, 0, .6), 85, (1, .58, .24), .8)
    area((-2.2, .8, 3.2), (-2.4, 4., .8), 130, (.55, .85, .95), 2.)
    dust((0, -.5, .7), (1.4, .7, 1.1), 18, seed, (1, .8, .55), .005)
    return f

def long_radius(z):
    """Outer radius of the long soda bottle at height z."""
    prof = [(-2.9, .62), (-2.82, .74), (-2.6, .78), (-.95, .78), (-.72, .74), (-.42, .60), (-.15, .45), (0, .37)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z <= z1: return lerp(r0, r1, clamp((z - z0) / (z1 - z0)))
    return .37

def vent_cap(parent):
    """Oversized silver twist cap: low and wide, grip ribs, rolled lower rim, eight openings edged in vermilion. Skirt from z=.65 to 1.28."""
    M = SILVER()
    lathe([(.001, 1.17), (.52, 1.17), (.52, .66), (.58, .652), (.625, .67), (.64, .70), (.625, .73), (.585, .75), (.585, 1.21), (.555, 1.262), (.001, 1.275)], M, parent, n=72)
    lathe([(.43, 1.255), (.43, 1.285), (.41, 1.292), (.001, 1.292)], M, parent, n=56)
    for i in range(80):
        a = 4.5 * i
        d = abs((a + 22.5) % 45 - 22.5)
        if d > 11: box((.028, .040, .43), pol(.588, a, .985), M, parent, .010, (0, 0, math.radians(a)))
    for a in FRONT:
        e = empty((0, 0, 0), parent, (0, 0, math.radians(a)))
        plate(rrect(.19, .36, .06), rrect(.11, .28, .035), .05, SAFE(), e, (0, -.602, .97), .008)
        box((.115, .02, .285), (0, -.587, .97), mat("vinyl", (.01, .03, .04), .6), e, 0)

def soda_body(parent=None):
    """Body, soda and label below the neck, identical to the hook's bottle; combine with deep_neck()."""
    lathe([(.001, -1.3), (.70, -1.3), (.82, -1.22), (.85, -1.0), (.85, -.62), (.78, -.42), (.60, -.22), (.42, -.06), (.36, 0)], glassy((.55, .85, .82), .20), parent, n=64)
    lathe([(.001, -1.26), (.66, -1.26), (.775, -1.19), (.805, -1.0), (.805, -.62), (.735, -.42), (.60, -.27), (.58, -.255), (.001, -.25)], SODA(), parent, n=64)
    lathe([(.858, -1.09), (.864, -1.08), (.864, -.85), (.858, -.84)], CAPM(), parent, n=64)
    lathe([(.864, -1.0), (.870, -.995), (.870, -.935), (.864, -.93)], mat("paint", (.03, .22, .25), .4), parent, n=64)

def groove_edges(parent=None):
    """Camera-side extras for deep_neck(None, False): thread ends overhanging the grooves, and dark groove walls."""
    T, CF = THREADM(), CUTM()
    for j in range(3):
        for a in (270, 315, 0, 45):
            a0, a1 = 360 * j + a + 7.2, 360 * j + a + 37.8
            helix(.38, Z0, a0, a1, .041, T, parent)
            for q in (a0, a1): cyl(.0415, .006, pol(.38, q, Z0 + PITCH * q / 360), CF, parent, (0, math.pi / 2, math.radians(q)), 18)
    DK = own("groovewall", (.13, .010, .004), 1, 0, .7)
    for a in (-90, -45, 0, 45, 90):
        e = empty((0, 0, 0), parent, (0, 0, math.radians(a)))
        for sg in (-1, 1): box((.003, .072, .81), (sg * .0525, -.327, .555), DK, e, 0)

def rush(angs, amt, n=12, speed=1.05, size=.015, seed=0):
    """Gas streaks: out of the mouth, over the lip, down INSIDE the recessed grooves, out below the cap. Stretched along their travel."""
    path = [(.12, .86), (.22, 1.0), (.31, 1.0), (.328, .95), (.328, .34), (.50, .262), (.70, .225), (1.02, .14)]
    segs = [(p, q, math.hypot(q[0] - p[0], q[1] - p[1])) for p, q in zip(path, path[1:])]
    total = sum(s[2] for s in segs)
    rnd = random.Random(seed)
    def at(u):
        s = u * total
        for p, q, l in segs:
            if s <= l:
                k = s / l
                return (lerp(p[0], q[0], k), lerp(p[1], q[1], k), math.atan2(q[0] - p[0], q[1] - p[1]))
            s -= l
        p, q, l = segs[-1]
        return (q[0], q[1], math.atan2(q[0] - p[0], q[1] - p[1]))
    for a in angs:
        e = empty((0, 0, 0), None, (0, 0, math.radians(a)))
        for i in range(n):
            ph, dx, k = (i + rnd.uniform(0, .7)) / n, rnd.uniform(-.022, .022), rnd.uniform(.75, 1.15)
            o = ball(size * k, (0, 0, 0), GASM(), e, n=8)
            o.visible_shadow = False
            def u(t, ph=ph): return (t * speed + ph) % 1
            def fade(t, u=u): return max(.001, clamp(amt(t)) * min(1, u(t) * 10, (1 - u(t)) * 7))
            bake(o, loc=lambda t, u=u, dx=dx: (lambda v: (dx, -v[0], v[1]))(at(u(t))),
                 rot=lambda t, u=u: (at(u(t))[2], 0, 0),
                 scale=lambda t, fade=fade: (.8 * fade(t), .8 * fade(t), 3.0 * fade(t)))

def pet_radius(z):
    """Outer radius of the full-size soda bottle lying in the car: flat base, long straight sides, shoulder, neck."""
    prof = [(-5.6, .95), (-5.52, 1.08), (-5.35, 1.18), (-5.1, 1.22), (-1.75, 1.22), (-1.4, 1.17), (-1.0, 1.0), (-.6, .74), (-.3, .54), (-.12, .43), (0, .37)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z <= z1: return lerp(r0, r1, clamp((z - z0) / (z1 - z0)))
    return .37

def swell_k(z):
    """How much the straight side of the bottle bulges at height z when the pressure is up."""
    return 1 + .11 * math.exp(-((z + 2.9) / 1.5) ** 2)

def swelling(o, fn):
    """Give a round part of the bottle a shape key that bulges with swell_k; fn(t) 0..1."""
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="k0")
    for p in k.data:
        m = swell_k(p.co.z)
        p.co.x *= m
        p.co.y *= m
    bake_keys(o, [fn])
    return o

def pet_bottle(root, press, level=.60):
    """Long soda bottle for a lying root (local +x is up): clear shell, brown soda with a flat level, one wide label, footed base."""
    def outline(off, z0, z1, n=44):
        return [(pet_radius(lerp(z0, z1, i / n)) + off, lerp(z0, z1, i / n)) for i in range(n + 1)]
    swelling(lathe([(.001, -5.6)] + outline(0, -5.6, 0), glassy((.35, .70, .66), .13), root, n=64), press)
    cola = own("cola", (.17, .050, .012), 1, .12, .12, (.80, .28, .03))
    liq = lathe([(.001, -5.52)] + outline(-.05, -5.5, -.22) + [(.001, -.20)], cola, root, n=72)
    for v in liq.data.vertices: v.co.x = min(v.co.x, level)            # the soda lies level in the bottle
    liq.data.update()
    swelling(liq, press)
    top = lathe([(.001, -5.52)] + outline(-.045, -5.5, -.22) + [(.001, -.20)], own("froth", (.62, .30, .08), 1, .15, .35), root, n=72)
    for v in top.data.vertices:                                       # lighter skin exactly on that level
        x, y = v.co.x, v.co.y
        R = math.hypot(x, y)
        if R > level:
            w = math.sqrt(R * R - level * level)
            v.co.x, v.co.y = (level + .012 if x > 0 else level - .02), clamp(y, -w, w)
        else:
            v.co.x, v.co.y = 0, 0
    top.data.update()
    swelling(top, press)
    swelling(cutaway(outline(.02, -4.3, -2.4, 16), CAPM(), root, rot=(0, 0, -math.pi / 2), wall=.016, open_=2, rim=CAPM()), press)
    e = empty((0, 0, -3.35), root)                                    # raised emblem on the label
    bake(e, scale=lambda t: (lambda m: (m, m, 1))(1 + (swell_k(-3.35) - 1) * press(t)))
    ball(.74, pol(.60, 38, 0), mat("paint", (.03, .24, .28), .4), e, n=40)
    ball(.365, pol(1.0, 38, 0), mat("paint", (.90, .56, .10), .4), e, n=32)
    lathe([(.001, -5.64), (.93, -5.64), (1.08, -5.58), (1.20, -5.42), (1.235, -5.2), (1.235, -5.02), (1.215, -5.0), (.001, -4.99)], PET(), root, n=64)
    for i in range(5): ball(.26, pol(.86, i * 72 + 20, -5.52), PET(), root, (1, 1, .75), n=18)

def sunglasses(loc, yaw):
    """Forgotten sunglasses standing on the cushion, foreground of the car shot."""
    e = empty(loc, None, (0, 0, yaw))
    for sg in (-1, 1):
        disc(.115, .016, mat("vinyl", (.03, .05, .06), .08), e, (sg * .155, 0, .135), 28)
        tube([(sg * .155 + .122 * math.cos(i * .2618), -.004, .135 + .122 * math.sin(i * .2618)) for i in range(25)], .016, BRASS(), e, 8)
        tube([(sg * .275, 0, .17), (sg * .285, .10, .175), (sg * .275, .36, .15), (sg * .265, .46, .03)], .012, BRASS(), e, 8)
    tube([(-.04, -.004, .17), (0, -.01, .19), (.04, -.004, .17)], .012, BRASS(), e, 8)

def pet_radius_v2(z):
    """Outer radius of the full-size soda bottle lying in the car_v2: flat base, long straight sides, shoulder, neck."""
    prof = [(-5.6, .95), (-5.52, 1.08), (-5.35, 1.18), (-5.1, 1.22), (-1.75, 1.22), (-1.4, 1.17), (-1.0, 1.0), (-.6, .74), (-.3, .54), (-.12, .43), (0, .37)]
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z <= z1: return lerp(r0, r1, clamp((z - z0) / (z1 - z0)))
    return .37

def pet_bottle_v2(root, press, level=.60):
    """Long soda bottle for a lying root (local +x is up): clear shell, brown soda with a flat level, one wide label, footed base."""
    def outline(off, z0, z1, n=44):
        return [(pet_radius_v2(lerp(z0, z1, i / n)) + off, lerp(z0, z1, i / n)) for i in range(n + 1)]
    swelling(lathe([(.001, -5.6)] + outline(0, -5.6, 0), glassy((.35, .70, .66), .13), root, n=64), press)
    cola = own("cola", (.17, .050, .012), 1, .12, .12, (.80, .28, .03))
    liq = lathe([(.001, -5.52)] + outline(-.05, -5.5, -.22) + [(.001, -.20)], cola, root, n=72)
    for v in liq.data.vertices: v.co.x = min(v.co.x, level)            # the soda lies level in the bottle
    liq.data.update()
    swelling(liq, press)
    top = lathe([(.001, -5.52)] + outline(-.045, -5.5, -.22) + [(.001, -.20)], own("froth", (.62, .30, .08), 1, .15, .35), root, n=72)
    for v in top.data.vertices:                                       # lighter skin exactly on that level
        x, y = v.co.x, v.co.y
        R = math.hypot(x, y)
        if R > level:
            w = math.sqrt(R * R - level * level)
            v.co.x, v.co.y = (level + .012 if x > 0 else level - .02), clamp(y, -w, w)
        else:
            v.co.x, v.co.y = 0, 0
    top.data.update()
    swelling(top, press)
    swelling(cutaway(outline(.02, -4.3, -2.4, 16), CAPM(), root, rot=(0, 0, -math.pi / 2), wall=.016, open_=2, rim=CAPM()), press)
    e = empty((0, 0, -3.35), root)                                    # raised emblem on the label
    bake(e, scale=lambda t: (lambda m: (m, m, 1))(1 + (swell_k(-3.35) - 1) * press(t)))
    ball(.74, pol(.60, 38, 0), mat("paint", (.03, .24, .28), .4), e, n=40)
    ball(.365, pol(1.0, 38, 0), mat("paint", (.90, .56, .10), .4), e, n=32)
    lathe([(.001, -5.64), (.93, -5.64), (1.08, -5.58), (1.20, -5.42), (1.235, -5.2), (1.235, -5.02), (1.215, -5.0), (.001, -4.99)], PET(), root, n=64)
    for i in range(5): ball(.26, pol(.86, i * 72 + 20, -5.52), PET(), root, (1, 1, .75), n=18)

def sunglasses_v2(loc, yaw):
    """Forgotten sunglasses_v2 standing on the cushion, foreground of the car_v2 shot."""
    e = empty(loc, None, (0, 0, yaw))
    for sg in (-1, 1):
        disc(.115, .016, mat("vinyl", (.03, .05, .06), .08), e, (sg * .155, 0, .135), 28)
        tube([(sg * .155 + .122 * math.cos(i * .2618), -.004, .135 + .122 * math.sin(i * .2618)) for i in range(25)], .016, BRASS(), e, 8)
        tube([(sg * .275, 0, .17), (sg * .285, .10, .175), (sg * .275, .36, .15), (sg * .265, .46, .03)], .012, BRASS(), e, 8)
    tube([(-.04, -.004, .17), (0, -.01, .19), (.04, -.004, .17)], .012, BRASS(), e, 8)

def car_v2():
    """Back seat corner: petrol channelled upholstery, a car_v2 door with crank and side window on the right, seat belt and buckle."""
    world((.06, .14, .17), .85, (.35, .52, .62))
    SEAT, BACK = mat("vinyl", (.035, .17, .21), .5), mat("vinyl", (.045, .205, .25), .5)
    PIPE, DOOR, TAN = mat("vinyl", (.82, .70, .48), .5), mat("paint", (.07, .25, .29), .45), mat("vinyl", (.60, .36, .16), .5)
    box((9, 9, .2), (0, 0, -1.05), mat("concrete", (.10, .17, .18), .9, scale=9), None, 0)
    for i in range(5):
        x = -2.0 + i * .70
        box((.69, 3.0, .92), (x, -.10, -.45), SEAT, None, .13)
        box((.69, .40, 2.6), (x, 1.62, 1.12), BACK, None, .15, (-.14, 0, 0))
        if i: tube([(x - .35, -1.60, -.55), (x - .35, -1.57, -.10), (x - .35, -1.42, .0), (x - .35, 1.25, .0)], .016, PIPE, None, 8)
    tube([(-2.3, -1.58, -.05), (1.12, -1.58, -.05)], .030, PIPE, None, 10)
    box((3.5, 2.6, .20), (-.6, -.1, -.96), DARK(), None, .03)
    box((9, .15, 5), (0, 2.35, 1.2), DOOR, None, 0)
    box((.22, .34, 3.2), (1.26, 1.66, 1.0), DOOR, None, .05)           # rear pillar
    box((6.2, 5.2, .12), (-1.7, 1.2, 2.72), mat("vinyl", (.62, .56, .44), .9), None, .02)
    d = empty((1.42, 0, 0), None, (0, 0, math.pi / 2))                # door plane: local x runs along world y, local +y points into the car_v2
    plate(rrect(4.4, 3.6, .2), rrect(1.9, .95, .20), .14, DOOR, d, (.20, 0, 1.27))
    plate(rrect(2.06, 1.11, .26), rrect(1.86, .91, .18), .07, STEEL(), d, (.20, .085, 1.27))
    box((.07, .10, 1.0), (.98, .02, 1.27), STEEL(), d, .01)            # quarter-light bar
    box((2.3, .05, .34), (.05, .085, .50), TAN, d, .02)                # door card
    for z in (.32, .68): tube([(-1.1, .11, z), (1.2, .11, z)], .012, BRASS(), d, 8)
    box((1.0, .16, .13), (-.15, .15, .42), PIPE, d, .05)               # armrest
    cyl(.075, .06, (.80, .13, .56), STEEL(), d, (math.pi / 2, 0, 0), 24)   # window crank
    tube([(.80, .17, .56), (.72, .18, .66), (.62, .18, .74)], .022, STEEL(), d, 10)
    ball(.045, (.62, .21, .74), mat("vinyl", (.85, .72, .48), .3), d, n=16)
    cyl(.018, .12, (1.05, .06, .80), BRASS(), d, n=12)                 # lock knob
    RZ = -.58                                                         # street outside, square to the view through the window
    box((16, .1, 14), (5.5, 7.5, 2.5), mat("emit", (.36, .66, .96), emit=1.4), None, 0, (0, 0, RZ))
    ball(.20, (5.3, 5.0, 1.22), mat("emit", (1, .80, .42), emit=9), n=24)
    for i, (k, h, w) in enumerate([(-2.4, 1.9, .9), (-1.4, 1.5, .8), (-.5, 2.1, .7), (.4, 1.6, .9), (1.4, 1.95, .8), (2.4, 1.6, .9)]):
        p = (5.0 + k * .836, 5.9 - k * .548)
        box((w, .3, h), (p[0], p[1], -1.4 + h / 2), mat("paint", [(.62, .48, .30), (.34, .50, .52), (.74, .62, .44)][i % 3], .7), None, .02, (0, 0, RZ))
        ball(.26, (p[0] - .55, p[1] - .8, -.10), mat("vinyl", (.18, .36, .16), .8), None, (1, 1, 1.2), n=16)
    strap([[(1.02, 1.56, 2.35), (.66, 1.45, 1.50), (.30, 1.33, .74), (.16, 1.20, .44)]], .16, mat("vinyl", (.70, .60, .42), .8), across=(1, 0, 0))
    b = empty((.14, 1.16, .24), None, (-.25, .25, 0))                 # tongue and buckle
    box((.20, .035, .13), (0, 0, .20), STEEL(), b, .012)
    box((.19, .10, .24), (0, 0, .04), mat("vinyl", (.05, .06, .07), .35), b, .025)
    box((.12, .03, .07), (0, -.055, .08), BRASS(), b, .008)
    box((.07, .03, .26), (0, .01, -.18), STEEL(), b, .008)
