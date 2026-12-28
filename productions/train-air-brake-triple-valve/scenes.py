"""Scenes of train-air-brake-triple-valve, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
CREW = dict(coat=(.10, .30, .42), pants=(.05, .05, .07), shirt=(.75, .70, .58), hair=(.16, .07, .03))
CLERK = dict(coat=(.10, .15, .27), pants=(.04, .04, .06), shirt=(.85, .80, .70), hair=(.22, .20, .18), beard=True)
PI = math.pi
SLOPE = .24          # steepness of the hill, shared by hook and close
PREST, TRAVEL = .60, .36   # piston height at rest and its stroke, in valve units

# ---------------------------------------------------------------- materials
def TL(): return mat("paint", (.06, .25, .28), .4)
def TL2(): return mat("paint", (.11, .36, .38), .4)
def CR(): return mat("paint", (.78, .66, .47), .45)
def WD(): return mat("wood", (.36, .18, .075), .5, scale=3)
def WDK(): return mat("wood", (.17, .08, .035), .55, scale=3)
def RUB(): return mat("vinyl", (.030, .033, .038), .5)
def GRASS(): return mat("concrete", (.055, .17, .16), .95, scale=3)
def STONE(): return mat("concrete", (.27, .27, .26), .9, scale=6)
def AIR(): return own("airbead", (1, .60, .20), 1., 1.5, .4)
def GLOW(): return mat("emit", (1, .60, .25), emit=5.)

# ---------------------------------------------------------------- small geometry helpers
def circ(r, n=40): return [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)]

def up(x, y, z, s=SLOPE):
    """Point given along the sloping track, in world coordinates."""
    return (x * math.cos(s) - z * math.sin(s), y, x * math.sin(s) + z * math.cos(s))

def xprism(poly, length, m, parent=None, loc=(0, 0, 0), bevel=.01):
    """Profile in the YZ plane extruded along X."""
    return prism(poly, length, m, parent, loc, (0, 0, PI / 2), bevel)

def hpipe(x0, x1, z, r, m, parent=None, y=0., wall=.03):
    """Horizontal pipe along X, sliced open towards the camera."""
    return cutaway([(r, 0), (r, x1 - x0)], m, parent, (x0, y, z), (0, PI / 2, 0), wall=wall, open_=170, n=24)

def half(r, h, m, parent, z):
    """Solid half disc (rear half), flat cut side towards the camera."""
    p = [(r * math.cos(PI + PI * i / 24), r * math.sin(PI + PI * i / 24)) for i in range(25)]
    return prism(p, h, m, parent, (0, 0, z), (PI / 2, 0, 0), .006)

def fig(loc, s=1., parent=None, **k):
    f = person(loc, parent=parent, **k); f.root.scale = (s, s, s); return f

def dirn(a, b): return (math.atan2(b[0] - a[0], b[2] - a[2]) + PI / 2) % (2 * PI) - PI / 2

def hose(fn, n, r, m, parent=None):
    """Ribbed rubber hose following fn(u, t) -> (x, y, z)."""
    for i in range(n):
        ua, ub = i / n, (i + 1) / n
        o = lathe([(r * .80, -.5), (r, -.25), (r, .25), (r * .80, .5)], m, parent, n=18)
        def mid(t, ua=ua, ub=ub): return vlerp(fn(ua, t), fn(ub, t), .5)
        def rot(t, ua=ua, ub=ub): return (0, dirn(fn(ua, t), fn(ub, t)), 0)
        def scl(t, ua=ua, ub=ub): return (1, 1, math.dist(fn(ua, t), fn(ub, t)) * 1.12)
        bake(o, loc=mid, rot=rot, scale=scl)

def crowd(parent, n, bx, seed=0, y=-.10, size=.036, amt=None, out=None, stem=0.):
    """Jostling beads of air inside the moving rectangle bx(t) = (x0, x1, z0, z1). out = (first, last, (x, z)): they escape there one by one."""
    rnd = random.Random(seed); m = AIR()
    for i in range(n):
        a, b, yy, s = rnd.random(), (i + rnd.random()) / n, y + rnd.uniform(-.06, .06), size * rnd.uniform(.8, 1.2)
        if stem and abs(a - .5) < stem: a = .5 + math.copysign(stem + .05, a - .5)
        te = rnd.uniform(out[0], out[1]) if out else 0
        o = ball(size, (0, 0, 0), m, parent, n=10); o.visible_shadow = False
        def loc(t, a=a, b=b, yy=yy, i=i, te=te):
            x0, x1, z0, z1 = bx(t)
            p = (lerp(x0, x1, clamp(a + .22 * wob(t, i + seed, 1.7))), yy, lerp(z0, z1, clamp(b + .22 * wob(t, i + seed + .5, 1.9))))
            return vlerp(p, (out[2][0], yy, out[2][1]), smooth(te, te + .5, t)) if out else p
        def scl(t, s=s, te=te, i=i):
            k = s / size * (amt(t) if amt else 1) * (1 - smooth(te + .28, te + .5, t) if out else 1) * (1 + .25 * wob(t, i, 3))
            return (max(k, .001),) * 3
        bake(o, loc=loc, scale=scl)

# ---------------------------------------------------------------- running gear
def wheel(parent, loc, r, ang=None, fine=True):
    w = empty(loc, parent)
    plate(circ(r), circ(r * .80), .17 * r, STEEL(), w, bevel=.02 * r); plate(circ(r * 1.10), circ(r * .82), .05 * r, DARK(), w, (0, .11 * r, 0), .01 * r)
    if fine:
        plate(circ(r * .81), circ(r * .74), .11 * r, BRASS(), w, bevel=.01 * r)
        for i in range(8):
            a = 2 * PI * i / 8; box((.10 * r, .09 * r, .64 * r), (.45 * r * math.sin(a), 0, .45 * r * math.cos(a)), TL2(), w, .015 * r, (0, a, 0))
        prism([(.74 * r * math.cos(a), .74 * r * math.sin(a)) for a in (-.7, -.35, 0, .35, .7)] + [(.50 * r * math.cos(a), .50 * r * math.sin(a)) for a in (.7, 0, -.7)], .10 * r, DARK(), w, bevel=.01 * r)
        disc(.21 * r, .26 * r, BRASS(), w); disc(.10 * r, .36 * r, DARK(), w)
    else: disc(r * .8, .06 * r, TL(), w)
    if ang: bake(w, rot=lambda t: (0, ang(t), 0))
    return w

def shoe(parent, c, r, side, on):
    """Dark brake shoe on a swinging hanger, on the +X (side=1) or -X side of a wheel centred at c."""
    h = 1.15 * r; p = empty((c[0] + side * 1.16 * r, c[1] - .05 * r, c[2] + h), parent); q = 0 if side > 0 else PI
    arc = [-.52 + 1.04 * i / 12 for i in range(13)]
    pts = [(1.14 * r * math.cos(a + q), 1.14 * r * math.sin(a + q)) for a in arc] + [(1.005 * r * math.cos(a + q), 1.005 * r * math.sin(a + q)) for a in arc[::-1]]
    prism([(x - side * 1.16 * r, z - h) for x, z in pts], .17 * r, DARK(), p, bevel=.01 * r)
    box((.08 * r, .15 * r, .46 * r), (side * .01 * r, 0, -h), STEEL(), p, .01 * r); box((.08 * r, .09 * r, h), (side * .02 * r, 0, -h / 2), STEEL(), p, .01 * r)
    disc(.08 * r, .24 * r, BRASS(), p); disc(.05 * r, .22 * r, BRASS(), p, (side * .02 * r, 0, -h))
    bake(p, rot=lambda t: (0, -side * .14 * (1 - on(t)), 0)); return p

def handwheel(parent, loc):
    """Dark hand brake wheel facing the camera, with a brass hub and grip."""
    w = empty(loc, parent); plate(circ(.22), circ(.175), .045, DARK(), w, bevel=.01)
    for i in range(5): a = 2 * PI * i / 5; box((.03, .03, .17), (.10 * math.sin(a), 0, .10 * math.cos(a)), DARK(), w, .006, (0, a, 0))
    disc(.045, .07, BRASS(), w); cyl(.018, .09, (.195, -.05, 0), BRASS(), w, (PI / 2, 0, 0), 12); return w

def car(parent, ang=None, on=None, cut=False, light=24.):
    """The passenger car of the story: teal below, cream above, open platform with hand brake at its front (+X) end. Origin on the rails."""
    r = empty((0, 0, 0), parent); T, T2, C, W, K, B, S = TL(), TL2(), CR(), WD(), DARK(), BRASS(), STEEL(); y0 = -.10 if cut else -.6
    box((3.6, .6 - y0, .10), (.12, (.6 + y0) / 2, .64), K, r); box((3.6, .6 - y0, .07), (.12, (.6 + y0) / 2, .745), W, r)
    for sg in (-1, 1):
        if not (cut and sg < 0):
            box((3.65, .06, .16), (.12, sg * .62, .66), T, r); box((2.85, .06, .56), (-.275, sg * .62, 1.04), T, r)
            for x in (-1.18, -.26, .645): box((.72, .08, .34), (x, sg * .62, 1.04), T2, r, .02)
        else: box((.80, .75, .16), (1.55, -.27, .68), W, r)
        box((2.85, .06, .22), (-.275, sg * .62, 2.08), C, r); box((2.7, .012, .64), (-.275, sg * .60, 1.65), glassy(alpha=.10), r, 0)
        for x in (-1.64, -.72, .20, 1.09): box((.13, .07, .74), (x, sg * .62, 1.65), C, r)
        for z in (1.335, 1.965): box((2.88, .085, .03), (-.275, sg * .62, z), B, r, .006)
        cyl(.025, 1.45, (1.90, sg * .56, 1.48), B, r, n=12); cyl(.02, .8, (1.52, sg * .60 if sg > 0 else .60, 1.35), B, r, (0, PI / 2, 0), 12)
        for x, e in ((1.97, 1), (-1.73, -1)): cyl(.04, .2, (x + e * .12, sg * .42, .62), S, r, (0, PI / 2, 0), 16); cyl(.11, .04, (x + e * .23, sg * .42, .62), S, r, (0, PI / 2, 0), 24)
    box((.06, 1.22, 1.45), (-1.68, 0, 1.46), C, r); box((.06, 1.22, 1.45), (1.12, 0, 1.46), C, r); box((.05, .5, 1.25), (1.16, .1, 1.41), W, r); box((.06, .34, .45), (1.165, .1, 1.68), mat("emit", (1, .66, .34), emit=1.2), r)
    arch = [(.73 * math.cos(PI * i / 18), .33 * math.sin(PI * i / 18)) for i in range(19)]
    xprism(arch, 3.85, mat("paint", (.16, .20, .21), .5), r, (.12, 0, 2.17)); [lathe([(.05, 0), (.05, .08), (.10, .10), (.06, .16), (.001, .17)], B, r, (x, 0, 2.48), n=16) for x in (-1.2, -.3, .6)]
    U = mat("vinyl", (.36, .30, .09), .8)
    for x in (-1.15, -.25): box((.42, .95, .12), (x, .08, 1.02), U, r, .04); box((.12, .95, .72), (x - .24, .08, 1.24), U, r, .05); box((.36, .8, .2), (x, .08, .87), WDK(), r)
    ball(.07, (.3, .1, 2.08), GLOW(), r, n=16); lamp = point((.3, .0, 1.92), light, (1, .62, .30), .1, r)
    for x, e in ((1.97, 1), (-1.73, -1)):
        box((.10, 1.25, .22), (x, 0, .61), K, r); box((.24, .11, .11), (x + e * .16, 0, .60), S, r, .02)
        prism([(e * a, b) for a, b in ((0, -.09), (.13, -.09), (.16, -.02), (.09, -.02), (.09, .04), (.16, .06), (.13, .10), (0, .10))][::e], .15, S, r, (x + e * .24, 0, .60), bevel=.012)
        tube([(x + e * .04, -.24, .53), (x + e * .13, -.24, .46), (x + e * .17, -.24, .30), (x + e * .20, -.24, .16)], .035, RUB(), r, 12); cyl(.05, .06, (x + e * .06, -.24, .52), B, r, (0, PI / 2, 0), 6)
        box((.04, .06, .06), (x + e * .06, -.52, .61), B, r)
    tube([(1.92, -.56, 1.36), (1.92, .56, 1.36)], .025, B, r, 12); [cyl(.014, .56, (1.92, y, 1.07), B, r, n=8) for y in (-.28, 0, .28)]
    for z, y in ((.46, -.70), (.24, -.78)): box((.42, .2, .035), (1.52, y, z), W, r); [box((.025, .03, .34), (1.52 + a, y + .06, z + .14), K, r) for a in (-.2, .2)]
    for sg in (-1, 1):
        x = sg * 1.05; wheel(r, (x, -.45, .30), .30, ang); wheel(r, (x, .45, .30), .30, ang, False); cyl(.04, 1., (x, 0, .30), S, r, (PI / 2, 0, 0), 14)
        shoe(r, (x, -.45, .30), .30, -sg, on or (lambda t: 0.)); box((.07, .8, .07), (x - sg * .35, -.05, .645), K, r)
    cyl(.035, 3.6, (.1, .12, .52), B, r, (0, PI / 2, 0), 12)
    if not cut:
        box((.96, .5, .50), (0, -.35, .33), T, r, .02); box((.80, .04, .36), (0, -.60, .33), T2, r, .015); [ball(.02, (a, -.625, b), B, r, n=8) for a in (-.36, .36) for b in (.19, .47)]
    box((.09, .09, .66), (1.66, -.24, 1.09), K, r); cyl(.03, .5, (1.66, -.24, .55), S, r, n=12); cyl(.025, .14, (1.66, -.31, 1.42), S, r, (PI / 2, 0, 0), 12)
    return dict(root=r, lamp=lamp, hand=handwheel(r, (1.66, -.38, 1.42)))

# ---------------------------------------------------------------- outdoor scenery
def conifer(parent, loc, s, m):
    x, y, z = loc; cyl(.06 * s, .5 * s, (x, y, z + .2 * s), WDK(), parent, n=8)
    for a, b, h in ((.52, .30, .9), (.40, .75, .8), (.26, 1.18, .7)): lathe([(.05 * s, 0), (a * s, .03 * s), (.01, h * s)], m, parent, (x, y, z + b * s), n=12)

def lamppost(parent, loc, h=2.7, e=60., lit=True):
    x, y, z = loc; K = DARK(); cyl(.045, h, (x, y, z + h / 2), K, parent, n=12); lathe([(.13, 0), (.10, .08), (.05, .3)], K, parent, loc, n=14)
    tube([(x, y, z + h - .05), (x - .05, y - .15, z + h + .12), (x - .05, y - .45, z + h + .10)], .025, K, parent, 10); lathe([(.20, 0), (.15, .07), (.05, .13), (.03, .2)], TL(), parent, (x - .05, y - .45, z + h - .10), n=20)
    ball(.095, (x - .05, y - .45, z + h - .12), mat("emit", (1, .55, .18), emit=12), parent, n=14)
    if lit: point((x - .05, y - .55, z + h - .3), e, AMBER, .12, parent)

def hillside(seed=3):
    """Steep hill with the railway climbing to the right. Everything lives in the tilted group that is returned."""
    G = empty((0, 0, 0), None, (0, -SLOPE, 0)); rnd = random.Random(seed); F, F2 = mat("vinyl", (.035, .15, .14), .9), mat("vinyl", (.06, .21, .17), .9)
    box((70, 22, .5), (0, -2, -.55), GRASS(), G, 0); xprism([(1.15, -.32), (.85, -.15), (-.85, -.15), (-1.15, -.32)], 60, STONE(), G, bevel=0)
    for y in (-.45, .45): box((60, .06, .10), (0, y, -.06), STEEL(), G, .01); box((60, .13, .025), (0, y, -.115), STEEL(), G, 0)
    for i in range(38): box((.20, 1.5, .09), (-9 + i * .5, 0, -.15), WDK(), G, .01)
    for i in range(40): s = rnd.uniform(.04, .10); ball(s, (rnd.uniform(-7, 8), rnd.uniform(-1.4, -.95), -.27), STONE(), G, (1.2, 1, .7), n=7)
    for x, y, s in ((-6.2, 3.2, 1.7), (-4.3, 4.6, 2.2), (-2.4, 3.0, 1.5), (-.4, 5.0, 2.3), (1.5, 3.4, 1.6), (3.4, 4.8, 2.1), (5.4, 3.1, 1.8), (7.4, 4.4, 2.2)): conifer(G, (x, y, -.3), s, F if y > 4 else F2)
    for i in range(12): ball(rnd.uniform(.16, .34), (rnd.uniform(-6, 7), rnd.uniform(-3.6, -2.1), -.25), F2 if i % 2 else F, G, (1.4, 1, .8), n=12)
    for x in (-4.6, -.8, 3.0, 6.8): lamppost(G, (x, 1.75, -.3), 2.9, 90)
    for x, z, s, c in ((-14, -5, 11, (.06, .17, .21)), (4, -2, 12, (.08, .20, .25)), (18, 2, 14, (.05, .15, .19))): ball(s, (x, 30, z), mat("concrete", c, .95, scale=.6), None, (1.5, .6, .8))
    return G

# ---------------------------------------------------------------- the valve, its tank and pipes
def valve(parent, loc, sc, drop, lp=-1.0, rp=1.4, brake=True, cover=False):
    """Valve in section: tank air above the vermilion piston, brake pipe air under it. drop(t) 0 = up, 1 = down. Slide block uncovers the right-hand port."""
    r = empty(loc, parent); r.scale = (sc, sc, sc); T, B, S, K = TL2(), BRASS(), STEEL(), DARK()
    for R, z0, z1, op in ((.44, .06, .85, 168), (.30, .93, 1.32, 168), (.30, 1.32, 1.52, 215), (.30, 1.52, 1.61, 168), (.30, 1.61, 1.81, 215)): cutaway([(R, z0), (R, z1)], T, r, wall=.06, open_=op)
    cutaway([(.52, .85), (.52, .93)], B, r, wall=.255, open_=168); cutaway([(.52, -.02), (.52, .06)], B, r, wall=.25, open_=168); cutaway([(.275, -.02), (.275, .06)], B, r, wall=.135, open_=168)
    half(.37, .09, B, r, 1.855); cutaway([(.14, -.50), (.14, -.02)], B, r, wall=.04, open_=168); cutaway([(.18, -.16), (.18, -.04)], S, r, wall=.045, open_=168)
    lathe([(.11, 0), (.11, .09), (.05, .11), (.05, .16), (.001, .17)], S, r, (0, .14, 1.90), n=6)
    for i in range(5):
        a = PI * i / 4; x, y = .48 * math.cos(a), .48 * math.sin(a) + .02
        for z in (.89, .02): cyl(.024, .20, (x, y, z), S, r, n=10); [cyl(.042, .035, (x, y, z + d), S, r, n=6) for d in (-.065, .065)]
    for i in range(3): a = PI * (i + 1) / 4; box((.05, .12, .72), (.47 * math.cos(a), .47 * math.sin(a), .46), T, r, .01, (0, 0, a - PI / 2))
    hpipe(lp, -.24, 1.71, .09, B, r, wall=.024); hpipe(.24, rp, 1.42, .09, B, r, wall=.024)
    for x, z in ((-.40, 1.71), (.34, 1.42)): hpipe(x, x + .07, z, .125, S, r, wall=.034)
    spring(.10, .12, 2.5, S, .014, r, (0, 0, .0))
    if brake:
        hpipe(-3.2, 3.2, -.62, .15, B, r, wall=.04); [hpipe(x, x + .10, -.62, .19, S, r, wall=.045) for x in (-.95, -.30, .20, .85)]
    M = empty((0, 0, PREST), r); V = SAFE()
    lathe([(.05, -.07), (.33, -.07), (.365, -.05), (.365, -.02), (.345, -.012), (.345, .012), (.365, .02), (.365, .05), (.33, .07), (.14, .075), (.10, .13), (.05, .15)], V, M, n=56)
    lathe([(.352, -.011), (.352, .011)], K, M, n=48); cyl(.036, 1.02, (0, 0, .57), V, M, n=18); cyl(.062, .05, (0, 0, 1.06), B, M, n=6)
    box((.10, .24, .36), (.180, -.02, .82), S, M, .015); box((.14, .10, .06), (.08, -.02, .92), B, M, .01); box((.14, .10, .06), (.08, -.02, .72), B, M, .01); [disc(.016, .02, B, M, (.18, -.145, z), 10) for z in (.70, .94)]
    bake(M, loc=lambda t: (0, 0, PREST - TRAVEL * drop(t)))
    cv = None
    if cover:
        cv = empty((0, 0, 0), r)
        for R, z0, z1 in ((.47, .07, .84), (.54, .84, .94), (.54, -.03, .07), (.33, .94, 1.80), (.39, 1.80, 1.90)): cutaway([(R, z0), (R, z1)], TL() if R in (.47, .33) else B, cv, (0, -.06, 0), (0, 0, PI), wall=.03, open_=192)
        for x in (-.2, 0, .2): ball(.03, (x, -.58, .89), S, cv, n=10)
    return dict(root=r, move=M, cover=cv)

def airfill(r, drop, out=None, n=24):
    """Beads of air on both faces of the piston, following it."""
    pz = lambda t: PREST - TRAVEL * drop(t)
    crowd(r, n, lambda t: (-.32, .32, pz(t) + .12, .82), 11, -.14, .036, stem=.10); crowd(r, n // 2, lambda t: (-.19, .06, .98, 1.72), 23, -.12, .036, stem=.0)
    crowd(r, n, lambda t: (-.32, .32, .09, max(.11, pz(t) - .11)), 37, -.14, .036, out=out)

def tank(parent, loc, r=.44):
    """Round air tank seen from its sliced end: cream shell, brass bands, beads inside."""
    k = empty(loc, parent); plate(circ(r, 56), circ(r * .87, 56), .56, CR(), k, bevel=.012); disc(r * .9, .04, TL(), k, (0, .24, 0)); plate(circ(r * 1.05, 56), circ(r * .98, 56), .07, BRASS(), k, (0, -.12, 0), .008); plate(circ(r * 1.05, 56), circ(r * .98, 56), .07, BRASS(), k, (0, .12, 0), .008)
    for i in range(10): a = 2 * PI * (i + .5) / 10; ball(.018 * r / .44, (.935 * r * math.cos(a), -.285, .935 * r * math.sin(a)), STEEL(), k, n=8)
    crowd(k, 24, lambda t: (-.62 * r, .62 * r, -.62 * r, .62 * r), 51, -.20, .040 * r / .44); return k

# ================================================================ 1 HOOK
def shot_hook(D, E):
    world((.66, .36, .22), .8, (.08, .19, .33)); s, ro = E["snap"], E["roll"]; G = hillside(); v = 1.3; tp = ro - .35; a = v / (tp - s)
    # the loose car coasts up, stands still at tp, then runs back with the same constant pull of the hill
    px = lambda t: -1.2 + v * t - (a / 2 * (t - s) ** 2 if t > s else 0)
    lx = lambda t: 3.12 + v * t + .11 * smooth(.45, s, t) + .45 * max(0, t - s) ** 2
    A = car(G, lambda t: px(t) / .3, light=34); L = car(G, lambda t: lx(t) / .3, light=30)
    jolt = lambda t: ring(t - s, .035, 4, 3)
    bake(A["root"], loc=lambda t: (px(t), 0, 0), rot=lambda t: (0, jolt(t) + .012 * math.sin(26 * t) * smooth(.3, s, t) * (1 - smooth(s, s + .3, t)), 0)); bake(L["root"], loc=lambda t: (lx(t), 0, 0), rot=lambda t: (0, -.6 * jolt(t), 0))
    # cream dots on the near wheels make the direction of turning readable
    for sg in (-1, 1):
        e = empty((sg * 1.05, -.45, .30), A["root"]); bake(e, rot=lambda t: (0, px(t) / .3, 0))
        disc(.048, .07, mat("paint", (.92, .84, .64), .4), e, (0, 0, .175), 20); disc(.022, .08, BRASS(), e, (0, 0, .175), 14)
    h = fig((.66, -.24, .78), .8, A["root"], **HERO); h.blink([.35, 2.0, 3.6], lambda t: 1 + .25 * smooth(s, s + .2, t)); h.brow(lambda t: (.035 * smooth(s, s + .2, t), .35 * smooth(s, s + .3, t)))
    h.arms(lambda t: {"L": (-.75 * smooth(s, s + .3, t), .35), "R": (-.75 * smooth(s + .1, s + .4, t), .35)}); bake(h.head, rot=lambda t: (.05, .06 * wob(t, 3, 1.5), lerp(.55, -.75, smooth(tp - .2, tp + .4, t))))
    bake(h.body, rot=lambda t: (0, ring(t - s, .20, 1.6, 2.2) + .12 * smooth(tp, D, t), 0))
    p = fig((-.28, .05, .78), .76, L["root"], coat=(.35, .48, .40), hair=(.35, .2, .08), simple=True); bake(p.head, rot=lambda t: (0, 0, -.3 + .3 * smooth(s, s + .6, t)))
    sparks((2.32, -.05, .62), .50, s + .35, 46, direction=(-.2, -.7, .5), speed=2.2, spread=.7, seed=4, parent=A["root"], size=.014)
    shatter(up(px(s) + 2.32, -.1, .62), s, STEEL(), 14, .09, 1.8, .06, 5., 3)
    fl = point((2.3, -.5, .8), 0, (1, .6, .25), .1, A["root"]); bake_energy(fl, lambda t: 10 * smooth(.5, .9, t) * (1 + wob(t, 2, 9)) * (1 - smooth(s + .3, s + .6, t)) + 60 * math.exp(-((t - s) / .09) ** 2))
    # fixed marks beside the track: a lantern post the car slides back past, and a low fence
    W, C, B, K = WDK(), CR(), BRASS(), DARK(); m = empty((2.3, -1.38, -.3), G)
    box((.11, .11, .86), (0, 0, .43), C, m, .015); box((.13, .13, .07), (0, 0, .62), TL(), m, .01); box((.20, .20, .06), (0, 0, .03), STONE(), m, .01); box((.17, .17, .03), (0, 0, .87), K, m, .008)
    lathe([(.055, 0), (.070, .07), (.050, .15)], GLOW(), m, (0, 0, .885), n=16); lathe([(.085, 0), (.05, .06), (.018, .09)], K, m, (0, 0, 1.03), n=16); [cyl(.007, .15, (.07 * math.cos(q), .07 * math.sin(q), .96), B, m, n=6) for q in (.8, 2.4, 3.9, 5.5)]
    point((2.3, -1.62, .75), 9, AMBER, .08, G)
    for i in range(9): box((.10, .10, .72), (-2.6 + i * 1.05, -2.95, .02), W, G, .02, (0, .05 * (-1) ** i, 0))
    for z in (.08, .28): box((9.2, .045, .075), (1.6, -3.01, z), WD(), G, .012)
    dust((0, -2.5, 1.6), (3, 1.5, 1.8), 30, 2, size=.012)
    area((-5.5, -7, 6), (0, 0, 1), 1150, (1, .80, .60), 2.5); area((6.5, -6, 4), (1, 0, 1.2), 620, (.45, .70, 1), 3); area((1, 6, 5.5), (1, 0, 1.5), 420, (1, .66, .38), 2)
    # the camera follows the climb, then practically stands still while the car leaves it downhill
    j, z = lambda t: smooth(0, s + .3, t), lambda t: smooth(s, D, t)
    fx_ = lambda t: lerp(.55, 1.30, j(t)) - .10 * z(t)
    def cam(t): q = up(fx_(t), 0, 0); return (q[0] - lerp(2.9, 2.0, j(t)), lerp(-9.7, -9.2, j(t)) + .12 * z(t), q[2] + lerp(2.6, 2.1, j(t)))
    camera(cam, lambda t: up(fx_(t), 0, .80), 45, 4, lambda t: up(fx_(t), -.5, 1.2), kick=lambda t: .03 * math.exp(-5 * (t - s)) if t > s else 0)

# ================================================================ 2 ALONE
def shot_alone(D, E):
    world((.30, .44, .52), .95, (.07, .17, .28)); tl = E["lamp"]; W, W2, B = WD(), WDK(), BRASS(); rnd = random.Random(8)
    T = empty((.2, .6, -.75), None, (-.2, 0, 0)); S = empty((0, 0, 0), T); bake(S, loc=lambda t: (0, -(.9 * t + .75 * t * t), 0))
    box((60, 90, .3), (0, 44, -.45), GRASS(), T, 0); box((2.3, 90, .2), (0, 44, -.26), STONE(), T, .05)
    for x in (-.45, .45): box((.075, 90, .12), (x, 44, -.06), mat("metal", (.62, .66, .70), .22), T, .01)
    for i in range(78): box((1.55, .24, .10), (0, 1 + i * .85, -.14), mat("wood", (.30, .17, .09), .7, scale=3), S, 0)
    F, F2 = mat("vinyl", (.04, .16, .16), .9), mat("vinyl", (.07, .24, .20), .9)
    for i in range(22): sg = -1 if i % 2 else 1; conifer(S, (sg * rnd.uniform(3.2, 9), 6 + i * 2.7, -.3), rnd.uniform(1.4, 2.4), F if i % 3 else F2)
    for i in range(5): lamppost(S, ((-1) ** i * 2.0, 9 + i * 10, -.3), 2.7, 160, i < 2)
    for x, z, s in ((-26, -24, 22), (14, -26, 24), (48, -20, 25)): ball(s, (x, 100, z), mat("concrete", (.09, .23, .28), .95, scale=.3), None, (1.4, .5, .75))
    H = empty((0, 46, 1.0), T); bake(H, loc=lambda t: (.03 * wob(t, 1, 2), 48 - 11 * smooth(tl - .4, D + .6, t), 1.0)); on = lambda t: smooth(tl - .12, tl + .35, t) * (1 + .08 * wob(t, 5, 5))
    box((2.2, 3.5, 2.6), (0, 2.2, .55), DARK(), H, .3); cyl(.85, .3, (0, .35, .75), mat("paint", (.05, .12, .14), .5), H, (PI / 2, 0, 0), 28)
    core = ball(.42, (0, 0, 0), mat("emit", (1, .62, .22), emit=22), H, n=16); bake(core, scale=lambda t: (max(.05, on(t)),) * 3)
    for r, d, i in ((1.3, .75, 1), (2.7, .32, 2)):
        g = ball(1, (0, -.8, 0), puff_mat((1, .52, .14), 1.7, d, i), H, n=24); g.visible_shadow = False; bake(g, scale=lambda t, r=r: (max(.01, r * on(t)),) * 3)
    hl = point((0, -2.5, .4), 0, AMBER, .5, H); bake_energy(hl, lambda t: 2600 * on(t))
    # the vestibule of the car
    plate(rrect(4.2, 4.6, .02), rrect(1.46, 1.52, .16), .14, W, None, (.1, .4, 1.62), .01); plate(rrect(1.60, 1.66, .22), rrect(1.44, 1.50, .15), .22, B, None, (.1, .4, 1.62), .015)
    box((1.44, .012, 1.5), (.1, .42, 1.62), glassy(alpha=.07), None, 0); box((1.75, .26, .07), (.1, .30, .78), W2, None, .02); box((.035, .05, 1.5), (.80, .36, 1.62), B, None, .005)
    for i in range(14): box((.02, .03, .72), (-1.6 + i * .25, .32, .36), W2, None, 0)
    box((4, 5, .1), (0, -1.6, -.05), W2, None, 0); box((4, 5, .1), (0, -1.6, 3.05), CR(), None, 0); [box((.1, 5, 3.2), (sg * 1.55, -1.6, 1.5), CR(), None, 0) for sg in (-1, 1)]
    Y = mat("vinyl", (.62, .40, .10), .85)
    for sg, x in ((-1, -.78), (1, .98)):
        for i in range(4): capsule(.055, .065, 1.55, (x + i * .075 * sg, .24 + .02 * (i % 2), 2.50), Y, None, n=12)
    cyl(.022, 2.6, (.1, .22, 2.58), B, None, (0, PI / 2, 0), 12); lathe([(.05, .2), (.14, .12), (.16, .0), (.10, -.10), (.001, -.13)][::-1], mat("emit", (1, .68, .36), emit=3), None, (.72, -.1, 2.72), n=24); cyl(.02, .25, (.72, -.1, 2.95), B, n=10); point((.6, -.5, 2.45), 24, (1, .66, .36), .15)
    prism(rrect(.62, .95, .16), .16, mat("vinyl", (.10, .33, .33), .8), None, (.86, -.75, .62), bevel=.04); tube([(.58, -.75, 1.0), (.62, -.75, 1.16), (1.10, -.75, 1.16), (1.14, -.75, 1.0)], .025, B)
    f = fig((-.40, -.38, 0), 1.15, None, yaw=PI, **HERO); lk = lambda t: smooth(tl, tl + .35, t)
    f.arms(lambda t: {"L": (-1.55 * lk(t) - .25, .15), "R": (-1.35 * smooth(.1, .6, t), .25)}); bake(f.head, rot=lambda t: (.05 + .10 * lk(t), .05 * wob(t, 2, 1.2), lerp(.45, -.22, smooth(tl - .5, tl + .1, t)))); bake(f.body, rot=lambda t: (.04 + .12 * lk(t), .035 * math.sin(4 * t), 0))
    area((-1.2, -2.4, 2.8), (-.2, 0, 1.4), 60, (1, .80, .58), .8); area((1.3, -2.2, 2.2), (0, .3, 1.2), 26, (.55, .78, 1), .8); area((.1, .9, 2.6), (-.3, -.5, 1.4), 45, (.55, .80, 1), .8); area((6, 4, 8), (0, 18, -4), 2600, (.65, .85, 1), 6)
    dust((.1, -.4, 1.7), (.8, .5, .8), 24, 4, size=.004); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.22, -2.50, 2.14), (.38, -2.02, 2.10), k(t)), lambda t: vlerp((.05, .4, 1.50), (.14, .4, 1.50), k(t)), 32, 5, lambda t: vlerp((0, -.3, 1.4), (0, 5, 0), smooth(tl - .5, tl + .1, t)), shake=.007)

# ================================================================ 3 TORN
def carend(parent, sg):
    """End of a car, close up; beam face at x=0, the car extends towards -sg."""
    T, T2, S, B, K = TL(), TL2(), STEEL(), BRASS(), DARK()
    box((.20, 2.2, .58), (-sg * .10, .62, 1.02), T, parent, .03); box((1.9, .16, .40), (-sg * 1.12, -.38, 1.10), T, parent, .02); box((1.9, 2.4, .11), (-sg * .88, .72, 1.38), WD(), parent, .015); box((1.92, .05, .05), (-sg * .88, -.50, 1.38), B, parent, .01)
    for i in range(7): ball(.034, (-sg * (.28 + i * .24), -.47, 1.22 if i % 2 else .98), B, parent, (1, .6, 1), n=12)
    for z in (.84, 1.2): disc(.045, .04, B, parent, (-sg * .10, -.50, z), 6)
    cyl(.08, .32, (sg * .14, 1.15, 1.02), S, parent, (0, PI / 2, 0), 20); cyl(.27, .06, (sg * .31, 1.15, 1.02), S, parent, (0, PI / 2, 0), 32)
    box((.42, .22, .20), (sg * .16, .22, 1.0), S, parent, .03); prism([(sg * a, b) for a, b in ((0, -.17), (.24, -.17), (.31, -.05), (.17, -.05), (.17, .07), (.30, .10), (.25, .20), (0, .20))][::sg], .28, S, parent, (sg * .33, .22, 1.0), bevel=.025); cyl(.045, .52, (sg * .42, .10, 1.03), B, parent, n=14)
    tube([(-sg * .75, -.18, .74), (-sg * .10, -.18, .74), (sg * .02, -.22, .70), (sg * .10, -.25, .62)], .062, B, parent); cyl(.10, .10, (-sg * .16, -.18, .74), S, parent, (0, PI / 2, 0), 6); ball(.095, (sg * .09, -.25, .63), B, parent, n=20)
    for x in (.12, .80): cyl(.028, .95, (-sg * x, -.36, 1.90), B, parent, n=12)
    tube([(-sg * .12, -.36, 2.28), (-sg * 1.7, -.36, 2.28)], .032, B, parent, 12); box((1.4, .1, 1.5), (-sg * 1.55, 1.0, 2.15), CR(), parent, .02); box((.6, .12, .6), (-sg * 1.35, .96, 2.25), mat("emit", (1, .64, .32), emit=1.5), parent, .02)
    box((.10, .10, .75), (-sg * .55, .1, .66), K, parent, .01)

def shot_torn(D, E):
    world((.46, .42, .40), .85, (.12, .27, .40)); tr, vt = E["tear"], E["vent"]; L = empty((-.52, 0, 0)); R = empty((.52, 0, 0)); carend(L, 1); carend(R, -1)
    rx = lambda t: .52 + .52 * t + .42 * max(0, t - tr) ** 1.7; bake(R, loc=lambda t: (rx(t), 0, .012 * wob(t, 3, 4))); bake(L, loc=lambda t: (-.52 + ring(t - tr, .035, 4, 5), 0, 0))
    wheel(L, (-1.05, .30, -.02), .72, lambda t: 1.1 * t - .25 * t * t); shoe(L, (-1.05, .30, -.02), .72, 1, lambda t: 0.); wheel(R, (1.05, .30, -.02), .72, lambda t: rx(t) / .72)
    A = (-.42, -.25, .62); Bx = lambda t: rx(t) - .10; sag = lambda t: lerp(.50, .05, smooth(-.2, tr, t))
    def taut(u, t): q = min(t, tr); return (lerp(A[0], Bx(q), u), -.25, .62 - sag(q) * 4 * u * (1 - u))
    whip = lambda t: ring(t - tr, .30, 1.5, 1.4) + (.13 * smooth(tr, tr + .3, t) + .16 * smooth(vt - .1, vt + .2, t)) * math.sin(15 * t)
    def left(u, t):
        hang = (A[0] + (.50 + .5 * whip(t)) * u ** 1.5, -.25 - .10 * u, .62 - .58 * u + (.12 + .55 * whip(t)) * u * u)
        return vlerp(taut(.5 * u, t), hang, smooth(tr, tr + .28, t))
    def right(w, t):
        q = 1 - w; hang = (Bx(t) - (.20 + ring(t - tr, .4, 1.3, 1.5)) * q ** 1.5, -.25, .62 - .62 * q)
        return vlerp(taut(.5 + .5 * w, t), hang, smooth(tr, tr + .25, t)) if t > tr else taut(.5 + .5 * w, t)
    hose(left, 20, .082, RUB()); hose(right, 20, .082, RUB())
    tip = empty((0, 0, 0)); bake(tip, loc=lambda t: left(1, t), rot=lambda t: (0, dirn(left(.93, t), left(1, t)), 0))
    lathe([(.052, -.03), (.066, .0), (.060, .025)], mat("vinyl", (.62, .52, .38), .7), tip, n=20); lathe([(.045, .0), (.045, .028)], mat("vinyl", (.005, .005, .006), .9), tip, n=20)
    for i in range(9): a = 2 * PI * i / 9; capsule(.014, .005, .07 + .03 * (i % 3), (.066 * math.cos(a), .066 * math.sin(a), .0), RUB() if i % 3 else CR(), tip, (PI + .3 * math.sin(a), .4 * math.cos(a), 0), 8)
    am = lambda t: .50 * smooth(tr, tr + .1, t) + .50 * smooth(vt - .15, vt + .15, t)
    plume((0, 0, .05), .30, 1.35, 24, am, "steam", 2.0, 5, tip); flow([(0, 0, .02), (.02, 0, .5), (.0, 0, 1.3)], am, AIR(), 26, 2.3, .026, .06, 3, tip)
    shatter((.12, -.3, .58), tr, RUB(), 26, .09, 1.7, .07, 5, 6); sparks((.10, -.3, .58), tr, tr + .1, 16, speed=1.5, spread=.7, size=.007, seed=2)
    # ground, rail, bank
    S = empty((0, 0, 0)); bake(S, loc=lambda t: (-.35 * t + .07 * t * t, 0, 0)); box((14, .15, .20), (0, .30, -.85), STEEL(), None, .03); box((14, .32, .05), (0, .30, -.97), STEEL(), None, .01)
    for i in range(9): box((.42, 3.0, .2), (-3.4 + i * .95, .6, -1.09), WDK(), S, .02)
    box((16, 9, .3), (0, 2, -1.32), STONE(), None, 0); rnd = random.Random(2)
    for i in range(60): ball(rnd.uniform(.07, .15), (rnd.uniform(-2.6, 3.0), rnd.uniform(-1.6, 1.6), -1.15), STONE(), S, (1.2, 1, .7), n=7)
    box((24, .3, 5.0), (0, 6.5, -1.4), GRASS(), None, 0, (-.5, 0, .0)); [conifer(None, (-3 + i * 1.5, 6.2 + .7 * (i % 2), .2), 1.5 + .3 * (i % 3), mat("vinyl", (.06, .22, .20), .9)) for i in range(5)]
    lamppost(None, (.55, 4.2, -1.2), 3.6, 90)
    three_lights((0, 0, .7), 2.0); point((.2, -1.5, .3), 22, (1, .75, .5), .3); area((.4, 3, 2.6), (.1, 0, .4), 110, (.6, .82, 1), 1.4); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.85, -4.5, .95), (-.35, -3.75, .28), k(t)), lambda t: vlerp((0, 0, .42), (-.02, 0, .30), k(t)), 45, 4, lambda t: (0, -.25, .5), kick=lambda t: .035 * math.exp(-6 * (t - tr)) if t > tr else 0)

# ================================================================ 4 PISTON
def shot_piston(D, E):
    world((.12, .22, .25), .7, (.30, .30, .26)); op, rv = E["open"], E["reveal"]; bal = lambda t: .07 * wob(t, 4, 1.8) + .05 * math.sin(5 * t); W, B, K = WD(), BRASS(), DARK()
    V = valve(None, (.32, 0, 0), 1., bal, lp=-.72, rp=2.0, cover=True); airfill(V["root"], bal); tank(None, (-.80, .24, 1.62)); q = lambda t: smooth(rv - .1, rv + .75, t)
    bake(V["cover"], loc=lambda t: (1.75 * q(t) ** 1.4, -.75 * smooth(rv - .1, rv + .3, t), 0), rot=lambda t: (0, 0, .9 * q(t)))
    flow([(-.55, -.08, 1.71), (.25, -.08, 1.71), (.28, -.08, 1.3)], lambda t: .9, AIR(), 9, .35, .034, .012, 1); flow([(-1.9, -.08, -.62), (.32, -.08, -.62), (.32, -.08, .05)], lambda t: 1., AIR(), 26, .22, .038, .025, 2); flow([(2.0, -.08, -.62), (.40, -.08, -.62)], lambda t: 1., AIR(), 14, .22, .038, .025, 3)
    # floor in section, frame and doll's-house room above
    box((5, 2.6, .10), (0, .7, 2.32), W, None, .01); box((5, 2.5, .05), (0, .72, 2.24), CR(), None, 0); [box((.12, 2.3, .16), (x, .75, 2.14), K, None, .01) for x in (-1.5, -.45, .95, 1.6)]; box((5, .06, .05), (0, -.60, 2.37), B, None, .01)
    [box((.045, .05, .5), (x, .18, 2.04), K, None, .005) for x in (-1.02, -.58)]; [box((.05, .06, .42), (x, .30, 2.0), K, None, .005) for x in (.16, .48)]
    box((5, .1, 2.8), (0, 1.95, 3.75), CR(), None, 0); box((5, .14, .75), (0, 1.90, 2.74), TL2(), None, .01); box((5, .18, .05), (0, 1.88, 3.13), B, None, .01)
    for x in (-1.0, .75): plate(rrect(1.05, 1.05, .14), rrect(.88, .88, .10), .12, WDK(), None, (x, 1.86, 3.85), .015); box((.9, .03, .9), (x, 1.89, 3.85), mat("emit", (.36, .52, .66), emit=1.0), None, 0); conifer(None, (x + .15, 1.90, 3.40), .38, mat("vinyl", (.06, .2, .2), .9))
    U = mat("vinyl", (.36, .30, .09), .8); box((1.25, .62, .16), (-.15, 1.15, 2.67), U, None, .06); box((1.25, .16, .95), (-.15, 1.52, 3.05), U, None, .07); box((1.15, .5, .22), (-.15, 1.18, 2.48), WDK(), None, .02)
    h = sit(fig((-.15, 1.12, 2.37), 1., None, **HERO)); bake(h.head, rot=lambda t: (.30 * smooth(0, .5, t), 0, .08 * wob(t, 1, 1.4))); h.arms(lambda t: (-.7, .25)); h.brow(lambda t: (.03, .25)); h.blink([.4, 1.3])
    box((.42, .3, .30), (.95, 1.3, 2.55), W, None, .04); tube([(.85, 1.3, 2.70), (.87, 1.3, 2.77), (1.03, 1.3, 2.77), (1.05, 1.3, 2.70)], .018, B, None, 10)
    # under-floor background
    box((6, .12, 3.6), (0, 1.75, .5), mat("paint", (.10, .27, .30), .5), None, 0); [box((.12, .16, 3.4), (x, 1.62, .5), TL(), None, .02) for x in (-1.75, -.62, .62, 1.75)]; box((6, .2, .22), (0, 1.55, .75), TL(), None, .02)
    for i in range(12): ball(.03, (-1.7 + i * .31, 1.44, .75), B, n=8)
    wheel(None, (1.35, .95, -.12), .72, lambda t: -1.6 * t - .35 * t * t); box((6, .14, .16), (0, .95, -.93), STEEL(), None, .02); box((7, 5, .2), (0, 1, -1.32), STONE(), None, 0); [box((.3, 2.6, .14), (-2 + i * .8, .9, -1.14), WDK(), None, .02) for i in range(6)]
    # side of the car that slides away
    P = empty((0, -.78, 0)); g = lambda t: smooth(op, op + .95, t); bake(P, loc=lambda t: (-3.9 * g(t), -.78 - .1 * smooth(op, op + .2, t), 0))
    box((3.7, .07, 3.05), (0, 0, .72), TL(), P, .02); [box((1.05, .10, 2.4), (x, -.01, .72), TL2(), P, .03) for x in (-1.2, 0, 1.2)]; box((3.7, .12, .06), (0, 0, 2.10), B, P, .01); [ball(.03, (-1.7 + i * .34, -.05, 1.99), B, P, n=8) for i in range(11)]
    three_lights((0, 0, .8), 1.9, 1.4); area((-1.5, -2.4, 4.6), (-.1, 1.1, 3.1), 130, (1, .80, .56), 1.2); point((-.5, -.9, .1), 14, (1, .7, .4), .2); point((.1, 1.0, 1.4), 26, (1, .72, .42), .2); rl = point((.15, -.85, .62), 0, (1, .5, .3), .1); bake_energy(rl, lambda t: 11 * smooth(rv, rv + .6, t))
    dust((0, -.5, .8), (1.2, .3, 1.2), 24, 3, size=.005); k = lambda t: smooth(op, rv + .35, t); e = lambda t: smooth(rv, D, t)
    camera(lambda t: vlerp(vlerp((-.5, -5.2, 3.2), (-.75, -4.9, .75), k(t)), (.25, -4.35, 1.05), e(t)), lambda t: vlerp(vlerp((-.10, .3, 2.75), (-.05, 0, .55), k(t)), (-.02, 0, .52), e(t)), 45, 5, lambda t: (0, lerp(.9, -.1, k(t)), .7))

# ================================================================ 5 SHIFT
def shot_shift(D, E):
    world((.34, .24, .15), .8, (.50, .38, .24)); he, pu = E["held"], E["push"]; B, K = BRASS(), DARK()
    def drop(t): return smooth(pu - .02, pu + .42, t) * (1 + ring(t - pu - .42, .05, 4, 6)) - .16 * math.exp(-((t - he) / .22) ** 2) - .10 * math.exp(-((t - .25) / .15) ** 2) + .03 * math.sin(9 * t) * (1 - smooth(pu - .3, pu, t)) + .10 * smooth(1.9, pu - .1, t) * (1 - smooth(pu, pu + .3, t))
    V = valve(None, (0, 0, 0), 1., drop, lp=-1.6, rp=1.8); r = V["root"]; airfill(r, drop, (he + .55, pu - .45, (0, -.62)), 28)
    flow([(-1.4, -.08, 1.71), (-.14, -.08, 1.71)], lambda t: 1., AIR(), 12, .30, .036, .014, 1); am = lambda t: smooth(pu + .25, pu + .5, t)
    flow([(-.14, -.13, 1.71), (-.10, -.13, 1.50), (.12, -.12, 1.43), (.40, -.08, 1.42), (1.6, -.08, 1.42)], am, AIR(), 26, 1.0, .036, .016, 2)
    pipe = lambda t: 1 - smooth(he + .3, pu - .2, t); flow([(0, -.08, .0), (0, -.08, -.60), (1.5, -.08, -.62)], lambda t: smooth(he + .2, he + .6, t) * (1 - smooth(pu - .3, pu + .1, t)), AIR(), 22, .8, .036, .03, 5); flow([(-1.6, -.08, -.62), (0, -.08, -.62)], pipe, AIR(), 14, .35, .036, .03, 6)
    # warm panel behind: planks, brass pipes, gauge and rivets
    box((6, .1, 6), (0, 1.25, .8), mat("paint", (.50, .33, .17), .55), None, 0); [box((.035, .05, 6), (-1.6 + i * .4, 1.18, .8), WDK(), None, 0) for i in range(9)]
    for x, rr in ((-.82, .07), (.80, .05), (.95, .05)): cyl(rr, 6, (x, .95, .8), B if rr > .06 else STEEL(), n=20); [cyl(rr * 1.6, .10, (x, .95, z), K, n=6) for z in (-.1, .95, 2.1)]
    box((6, .10, .22), (0, 1.08, .30), TL(), None, .02); [ball(.032, (-1.5 + i * .25, 1.0, .30), B, n=10) for i in range(13)]
    G = empty((.58, .80, .72)); disc(.20, .10, B, G); disc(.17, .11, CR(), G); [box((.012, .02, .04), (.13 * math.sin(a), -.06, .13 * math.cos(a)), K, G, 0, (0, a, 0)) for a in (-2, -1.2, -.4, .4, 1.2, 2)]; nd = empty((0, -.07, 0), G); box((.018, .012, .13), (0, 0, .05), K, nd, .003); disc(.022, .03, B, nd); bake(nd, rot=lambda t: (0, lerp(1.7, -1.9, smooth(he + .4, pu - .1, t)) + .06 * wob(t, 2, 5), 0)); cyl(.03, .7, (.58, .85, .35), B, n=12)
    three_lights((0, 0, .7), 1.35); point((-.45, -1.1, .35), 9, (1, .72, .45), .2); point((.0, .75, 1.3), 16, (1, .72, .42), .2); point((-.1, .72, .3), 9, (1, .78, .5), .2)
    fl = point((.25, -.8, 1.45), 0, AMBER, .1); bake_energy(fl, lambda t: 9 * am(t)); dust((0, -.5, .7), (.7, .2, .9), 20, 6, size=.003)
    k = lambda t: smooth(he, D - .4, t); z = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.55, -2.35, .72), (.42, -3.15, 1.12), k(t)), lambda t: vlerp((0, 0, .34 + .05 * z(t)), (.02, 0, .62 + .05 * z(t)), k(t)), 45, 4.5, lambda t: (0, -.25, .55), shake=.004, kick=lambda t: .018 * math.exp(-6 * (t - pu - .3)) if t > pu + .3 else 0)

# ================================================================ 6 CLAMP
def shot_clamp(D, E):
    world((.62, .42, .28), .85, (.12, .30, .44)); fl, bi = E["flood"], E["bite"]; G = empty((0, 0, 0), None, (0, -.07, 0)); T, T2, S, B, K = TL(), TL2(), STEEL(), BRASS(), DARK()
    ang = lambda t: -7.5 * t if t < bi else -7.5 * bi - 7.5 * .42 * (1 - math.exp(-(t - bi) / .42)); k = lambda t: .35 * smooth(fl + .2, bi - .55, t) + .65 * smooth(bi - .42, bi, t)
    for sg in (-1, 1): wheel(G, (sg * .95, 0, 0), .62, ang); wheel(G, (sg * .95, 1.5, 0), .62, ang, False); cyl(.07, 1.6, (sg * .95, .8, 0), S, G, (PI / 2, 0, 0), 16); bigshoe(G, (sg * .95, 0, 0), .62, -sg, k)
    drop = lambda t: smooth(fl - .50, fl - .08, t); V = valve(G, (-.10, 0, 1.55), .62, drop, lp=-.86, rp=2.0, brake=False); pz = lambda t: PREST - TRAVEL * drop(t)
    crowd(V["root"], 16, lambda t: (-.32, .32, pz(t) + .12, .82), 11, -.14, .05, stem=.1); crowd(V["root"], 8, lambda t: (-.19, .06, .98, 1.72), 23, -.12, .05)
    tank(G, (-1.02, .22, 2.60), .43); tube([(-2.6, .02, 1.13), (-.18, .02, 1.13), (-.10, .02, 1.18), (-.10, .02, 1.28)], .07, B, G); [cyl(.10, .09, (x, .02, 1.13), S, G, (0, PI / 2, 0), 6) for x in (-1.3, -.55)]
    cutaway([(.056, 1.22), (.056, 2.44)], B, G, (1.16, 0, 0), wall=.015, open_=170, n=20); ball(.075, (1.16, .03, 2.43), B, G, n=16); cutaway([(.09, 1.24), (.09, 1.33)], S, G, (1.16, 0, 0), wall=.03, open_=170, n=20)
    am = lambda t: smooth(fl - .05, fl + .2, t); flow([(-.75, -.08, 2.61), (-.18, -.10, 2.61), (-.12, -.10, 2.46), (.10, -.09, 2.43), (1.16, -.08, 2.43), (1.16, -.08, 1.12)], am, AIR(), 44, .75, .036, .010, 4, G)
    # brake cylinder in section
    xp = lambda t: 1.02 - .30 * k(t); hpipe(.36, 1.36, 1.0, .27, T2, G, wall=.045); cyl(.30, .07, (.35, .02, 1.0), B, G, (0, PI / 2, 0), 36); cyl(.30, .07, (1.39, .02, 1.0), B, G, (0, PI / 2, 0), 36)
    for x in (.35, 1.39): [cyl(.028, .12, (x, -.27 * math.cos(a), 1.0 + .27 * math.sin(a)), S, G, (0, PI / 2, 0), 6) for a in (-.9, -.3, .3, .9)]
    pis = cyl(.215, .09, (1.02, 0, 1.0), S, G, (0, PI / 2, 0), 40); bake(pis, loc=lambda t: (xp(t), 0, 1.0)); cup = cyl(.222, .025, (1.07, 0, 1.0), RUB(), G, (0, PI / 2, 0), 40); bake(cup, loc=lambda t: (xp(t) + .055, 0, 1.0))
    rod = cyl(.042, .87, (.58, 0, 1.0), mat("metal", (.72, .74, .76), .18), G, (0, PI / 2, 0), 18); bake(rod, loc=lambda t: (xp(t) - .435, 0, .985)); sp = spring(.13, .58, 7, B, .016, G, (.39, 0, 1.0), (0, PI / 2, 0)); bake(sp, scale=lambda t: (1, 1, (xp(t) - .045 - .39) / .58))
    crowd(G, 22, lambda t: (xp(t) + .10, 1.33, .82, 1.18), 71, -.12, .036, amt=lambda t: smooth(fl + .15, fl + .8, t))
    # lever in front of the shoes, its push rods reach the back of each shoe
    th = lambda t: .162 - .324 * k(t); L = empty((0, -.25, .05), G); bake(L, rot=lambda t: (0, th(t), 0)); prism([(.055, -.36), (.085, 0), (.05, .97), (0, 1.0), (-.05, .97), (-.085, 0), (-.055, -.36), (0, -.39)], .07, B, L, bevel=.012)
    disc(.055, .10, K, L, (0, -.01, 0), 20); disc(.035, .36, K, L, (0, .12, .93), 20); [disc(.035, .22, K, L, (0, .06, z), 20) for z in (.30, -.30)]
    for sg in (-1, 1):
        o = cyl(.034, .27, (0, 0, 0), S, G, (0, PI / 2, 0), 14); z = .05 - sg * .30; bake(o, loc=lambda t, sg=sg, z=z: (-sg * .30 * math.sin(th(t)) + sg * .115, -.08, z))
    box((.10, .10, 1.35), (0, .16, .68), T, G, .015); box((.66, .10, .09), (0, .13, .71), T, G, .015); cyl(.04, .46, (0, -.06, .05), K, G, (PI / 2, 0, 0), 14)
    box((5, .14, .24), (0, .42, 1.40), T, G, .02); [ball(.028, (-1.8 + i * .3, .34, 1.40), B, G, n=8) for i in range(13)]; [box((.10, .10, 1.7), (x, .46, 2.25), T, G, .01) for x in (-1.55, .45, 1.5)]; [box((.07, .34, .10), (x, .25, 1.29), K, G, .01) for x in (.55, 1.25)]
    box((6, 2.6, .12), (0, .7, 3.16), WD(), G, .01); box((6, .08, .26), (0, -.62, 3.22), T, G, .02); box((6, .11, .04), (0, -.62, 3.36), B, G, .01); box((6, .08, .9), (0, -.60, 3.80), T2, G, .02); box((.05, .05, .55), (-1.02, .3, 3.0), K, G, 0)
    # ground sliding past, with the neighbouring track in the foreground
    M = empty((0, 0, 0), G); bake(M, loc=lambda t: (-ang(t) * .62, 0, 0)); [box((.30, 2.8, .14), (-16.5 + i * .85, .75, -.83), WDK(), M, .02) for i in range(24)]; [box((.30, 1.5, .14), (-16.2 + i * .85, -2.05, -.87), WD(), M, .02) for i in range(24)]
    rnd = random.Random(4); [ball(rnd.uniform(.05, .12), (rnd.uniform(-15, 3), rnd.uniform(-1.25, -.75), -.88), STONE(), M, (1.2, 1, .7), n=7) for i in range(80)]; [conifer(M, (-17 + i * 2.1, 5 + 1.2 * (i % 2), -1.3), 1.5 + .3 * (i % 3), mat("vinyl", (.06, .22, .20), .9)) for i in range(10)]
    for y in (0, 1.5): box((14, .13, .17), (0, y, -.705), S, G, .02); box((14, .28, .03), (0, y, -.79), S, G, 0)
    box((14, .11, .15), (0, -1.65, -.72), S, G, .02); box((14, .24, .03), (0, -1.65, -.79), S, G, 0)
    box((40, 14, .3), (0, 3, -1.08), STONE(), G, 0); ball(9, (-5, 24, -4.5), mat("concrete", (.09, .23, .28), .95, scale=.6), None, (1.6, .5, .8)); ball(9, (9, 26, -4), mat("concrete", (.07, .19, .24), .95, scale=.6), None, (1.5, .5, .9))
    sparks((-.34, -.19, -.05), bi - .05, min(D, bi + .8), 44, direction=(.2, -.5, .9), speed=2.0, spread=.45, seed=1, parent=G, size=.011); sparks((.34, -.19, -.05), bi - .05, min(D, bi + .8), 44, direction=(-.2, -.6, -.5), speed=1.9, spread=.45, seed=2, parent=G, size=.011)
    gl = point((0, -.8, 0), 0, (1, .5, .16), .15, G); bake_energy(gl, lambda t: 5 + 30 * smooth(bi - .05, bi + .05, t) * math.exp(-2.2 * max(0, t - bi)) * (1 + .5 * wob(t, 3, 11)))
    three_lights((0, 0, 1.0), 2.8, 1.6); area((-1.5, -4, 3.5), (0, 0, 1.8), 150, (1, .86, .68), 1.5); point((.3, 1.1, 2.2), 32, (1, .7, .4), .2); point((0, 1.0, .5), 18, (1, .72, .42), .2)
    for sg in (-1, 1): area((sg * .28, .75, .95), (sg * .24, -.15, 0), 26, (1, .66, .34), .4, G)     # warm rim along the backs of the shoes
    # follow the air down to the wheels, arrive before the bite, keep pushing in
    c, z = lambda t: smooth(.15, bi - .15, t), lambda t: smooth(bi - .3, D, t)
    camera(lambda t: vlerp((-1.3, -5.3, 2.3), (.18 - .10 * z(t), -5.45 + .45 * z(t), .62), c(t)), lambda t: vlerp((-.18, 0, 1.75), (0, 0, .20), c(t)), 45, 5.6, lambda t: (0, -.15, .9), kick=lambda t: .02 * math.exp(-3.5 * (t - bi)) if t > bi else .002)

# ================================================================ 7 ARMAGH
def oldcar(parent, x):
    """Dark Victorian carriage, model scale. Origin on the rails."""
    r = empty((x, 0, 0), parent); C, K, W = mat("paint", (.10, .085, .07), .5), DARK(), mat("emit", (.62, .56, .42), emit=.55)
    box((1.42, .60, .52), (0, 0, .58), C, r, .02); xprism([(.35 * math.cos(PI * i / 12), .12 * math.sin(PI * i / 12)) for i in range(13)], 1.5, mat("paint", (.22, .23, .22), .6), r, (0, 0, .84)); box((1.48, .5, .07), (0, 0, .29), K, r, .01); box((1.3, .12, .025), (0, -.36, .20), WDK(), r, .005)
    for i in range(3):
        for a in (-.12, .10): box((.13, .02, .17), (-.46 + i * .46 + a, -.305, .69), W, r, .005)
        box((.012, .02, .48), (-.46 + i * .46 - .21, -.305, .58), BRASS(), r, 0); ball(.012, (-.46 + i * .46 + .19, -.315, .54), BRASS(), r, n=8)
    box((1.43, .015, .02), (0, -.305, .57), BRASS(), r, 0)
    for a in (-.45, .45): plate(circ(.14, 24), circ(.11, 24), .04, STEEL(), r, (a, -.24, .14), .004); [box((.018, .02, .25), (a, -.24, .14), K, r, 0, (0, q * PI / 4, 0)) for q in range(4)]
    for e in (-1, 1): cyl(.045, .10, (e * .76, -.18, .32), K, r, (0, PI / 2, 0), 12)
    return r

def shot_armagh(D, E):
    world((.66, .66, .58), .85, (.30, .39, .43)); dr, st = E["drift"], E["still"]; sl = .12; G = empty((0, 0, 0), None, (0, -sl, 0)); rnd = random.Random(12)
    g1, g2, g3 = [mat("concrete", c, .95, scale=1.5) for c in ((.20, .25, .15), (.26, .29, .18), (.15, .21, .15))]; tree, wall = mat("vinyl", (.12, .19, .11), .95), mat("concrete", (.36, .36, .32), .9, scale=5)
    box((50, 22, .5), (0, 2, -.48), g1, G, 0); xprism([(.65, -.24), (.45, -.07), (-.45, -.07), (-.65, -.24)], 40, STONE(), G, bevel=0); [box((40, .035, .06), (0, y, -.03), STEEL(), G, 0) for y in (-.24, .24)]; [box((.10, .8, .05), (-6 + i * .32, 0, -.075), WDK(), G, 0) for i in range(38)]
    ball(2.7, (-4.95, -1.9, -.75), g2, None, (1.12, .55, 1.0)); ball(2.4, (4.4, -3.6, -1.6), g3, None, (1.3, .6, .9))
    for x, y, z, s, m in ((-6, 9, -2.2, 4.6, g2), (3, 12, -2.5, 6.0, g3), (11, 10, -2, 6.2, g2), (-15, 20, -4, 10, g3)): ball(s, (x, y, z), m, None, (1.5, .7, .85))
    for row, (y, x0) in enumerate(((-2.1, -2.0), (2.6, -5))):                    # dry stone walls
        for i in range(34): ball(rnd.uniform(.10, .15), (x0 + i * .22, y + .05 * math.sin(i), -.14 + .10 * (i % 2)), wall, G, (1.2, .8, .8), n=7)
    for x, y, s in ((-1.7, 3.6, 1.), (2.3, 4.3, 1.1)):                             # cottages
        c = empty((x, y, -.25), G); c.scale = (s, s, s); box((1.2, .7, .6), (0, 0, .3), mat("concrete", (.72, .70, .62), .9), c, .02); prism([(.70, .58), (0, 1.10), (-.70, .58)], .85, mat("wood", (.36, .28, .15), .8, scale=6), c, bevel=.02); box((.16, .2, .4), (.42, 0, 1.0), wall, c); box((.2, .04, .38), (0, -.36, .2), WDK(), c); [box((.17, .04, .17), (a, -.36, .36), mat("emit", (1, .72, .40), emit=.8), c) for a in (-.36, .36)]
    for i in range(12): x, y, s = rnd.uniform(-5, 6), rnd.uniform(3.0, 7.0), rnd.uniform(.35, .65); cyl(.05, .6, (x, y, .0), WDK(), G, n=8); ball(s, (x, y, .3 + s * .8), tree, G, (1, 1, 1.1), n=14)
    for i in range(5): x = -4 + i * 2.3; cyl(.03, 1.9, (x, 1.3, .7), WDK(), G, n=8); box((.42, .04, .04), (x, 1.3, 1.5), WDK(), G, 0)
    for z in (1.54,): [tube([(-4 + i * 2.3 + b * 2.3 / 6, 1.3, z - .10 * math.sin(PI * b / 6)) for b in range(7)], .008, DARK(), G, 6) for i in range(4)]
    for x, y in ((1.6, -1.45), (2.15, -1.25), (-.6, 2.1), (.1, 1.9)): ball(.13, (x, y, -.02), mat("vinyl", (.70, .68, .60), .95), G, (1.4, .9, 1), n=12); ball(.06, (x - .19, y - .02, .05), DARK(), G, n=10)
    # rear carriages wait, then drift away; the front part has gone on ahead
    d = lambda t: -.50 * max(0, t - dr + .15) ** 2; N = empty((0, 0, 0), G); bake(N, loc=lambda t: (d(t), 0, 0)); [oldcar(N, x) for x in (-1.45, .13)]
    H = empty((0, 0, 0), G); bake(H, loc=lambda t: (.06 * t + 3.4 * smooth(.6, 5.4, t), 0, 0)); oldcar(H, 1.72); K = DARK()
    cyl(.26, 1.0, (3.35, 0, .60), mat("paint", (.07, .12, .10), .4), H, (0, PI / 2, 0), 28); box((.5, .62, .75), (2.72, 0, .65), mat("paint", (.07, .12, .10), .4), H, .02); lathe([(.07, 0), (.06, .3), (.10, .36)], K, H, (3.7, 0, .82), n=16); lathe([(.10, 0), (.12, .08), (.02, .16)], BRASS(), H, (3.25, 0, .84), n=16); [disc(.19, .05, K, H, (x, -.25, .19), 24) for x in (2.8, 3.25, 3.7)]
    plume((3.7, 0, 1.2), .42, 1.7, 16, lambda t: .75, "steam", .35, 4, H)
    # one amber lamp in the foreground
    P = empty((.52, -6.6, 2.62)); cyl(.035, 5, (0, 0, -2.5), K, P, n=14); lathe([(.05, -.02), (.13, .02), (.12, .05)], K, P, n=6); lathe([(.095, .05), (.150, .38)], own("lampglass", (1, .60, .22), .45, .9, .1), P, n=6); [cyl(.011, .35, ((.125) * math.cos(a), .125 * math.sin(a), .215), K, P, n=8) for a in [i * PI / 3 for i in range(6)]]
    lathe([(.18, .38), (.19, .40), (.07, .52), (.05, .56), (.065, .59), (.001, .63)], K, P, n=6); box((.46, .025, .025), (0, 0, -.16), K, P, .005); fla = ball(.045, (0, 0, .17), mat("emit", (1, .55, .16), emit=26), P, (1, 1, 1.7), n=14); bake(fla, scale=lambda t: (1 + .12 * wob(t, 1, 4), 1, 1.7 + .35 * wob(t, 2, 5))); lp = point((0, -.05, .2), 0, AMBER, .06, P); bake_energy(lp, lambda t: (6 + 8 * smooth(dr, st, t)) * (1 + .15 * wob(t, 3, 4)))
    halo = ball(1, (0, .3, .2), puff_mat((1, .56, .20), 1., .32, 3), P, n=24); halo.visible_shadow = False; bake(halo, scale=lambda t: (lerp(.32, .55, smooth(dr, st, t)) * (1 + .05 * wob(t, 6, 2)),) * 3)
    plume((-1.5, -3.2, .2), 1.6, .8, 10, lambda t: .45, "steam", .10, 9); dust((.4, -7.4, 2.6), (.8, .4, .9), 22, 8, (1, .8, .55), .005, .03)
    area((-7, -8, 9), (0, 0, .5), 2100, (1, .93, .82), 5); area((8, -5, 6), (1, 0, .5), 900, (.72, .85, 1), 5); area((-1.0, -9.4, 4.0), (.5, -6.6, 2.7), 40, (1, .9, .78), .8)
    a, b = lambda t: smooth(0, dr + 1, t), lambda t: smooth(dr + .9, st + .35, t); z = lambda t: .10 * smooth(st - .4, D + .4, t)
    camera(lambda t: vlerp(vlerp((-1.25, -12.6, 3.5), (-.75, -11.7, 3.1), a(t)), (.18, -10.6 + z(t), 2.72), b(t)), lambda t: vlerp(vlerp((.15, 0, 1.0), (-.15, 0, 1.0), a(t)), (.46, -6.6, 2.42), b(t)), 45, 3.6, lambda t: vlerp((0, 0, .8), (.52, -6.6, 2.8), smooth(dr + 1.0, st - .1, t)), shake=.004)

# ================================================================ 8 LAW
def shot_law(D, E):
    world((.42, .28, .16), .75, (.52, .40, .26)); fp, sm = E["flip"], E["stamp"]; W, W2, B, K = WD(), WDK(), BRASS(), DARK(); rnd = random.Random(6); top = .87
    # room
    box((8, .1, 5), (0, 2.6, 2), mat("paint", (.62, .42, .20), .6), None, 0); box((8, .14, 1.25), (0, 2.52, .6), W, None, 0); box((8, .2, .07), (0, 2.48, 1.24), W2, None, .015); [box((.6, .06, .85), (-2.1 + i * .72, 2.44, .62), W2, None, .02) for i in range(7)]; box((8, 7, .1), (0, 0, -.05), W2, None, 0)
    box((1.05, .06, 1.5), (-.72, 2.52, 2.15), mat("emit", (.40, .62, .82), emit=1.3), None, 0); plate(rrect(1.22, 1.68, .03), rrect(1.02, 1.48, .02), .14, CR(), None, (-.72, 2.48, 2.15), .015); box((.04, .08, 1.5), (-.72, 2.46, 2.15), CR(), None, 0); [box((1.04, .08, .04), (-.72, 2.46, z), CR(), None, 0) for z in (1.9, 2.4)]
    for sg in (-1, 1): [capsule(.07, .085, 1.65, (-.72 + sg * (.60 + .09 * i), 2.33 + .03 * (i % 2), 2.98), mat("vinyl", (.13, .35, .30), .85), None, n=12) for i in range(3)]
    for x in (.33, 1.75): box((.05, .34, 2.6), (x, 2.36, 1.75), W2, None, .01)
    for j, z in enumerate((1.35, 1.80, 2.25, 2.70)):
        box((1.42, .34, .045), (1.04, 2.36, z), W2, None, .005); x = .40
        for i in range(11): w, h = rnd.uniform(.07, .13), rnd.uniform(.24, .36); box((w * .92, .22, h), (x + w / 2, 2.32, z + .025 + h / 2), mat("paint", rnd.choice([(.10, .28, .30), (.55, .40, .18), (.20, .24, .15), (.70, .60, .42), (.12, .16, .28)]), .6), None, .008); x += w + .012
    # deep desk with drawers
    box((2.7, 1.56, .07), (0, -.37, top - .035), W, None, .015); box((2.55, .06, .80), (0, -1.06, .43), W, None, .01)
    for x in (-.85, 0, .85):
        for z in (.66, .34): box((.74, .05, .26), (x, -1.10, z), W2, None, .02); ball(.032, (x, -1.15, z), B, n=14)
    # official behind the desk; the stamping arm swings in one vertical plane, so the stamp meets the sloped paper squarely
    fy, fz, lean, al = .66, .47, .20, .335 * 1.2
    f = fig((0, fy, fz), 1., None, **CLERK); f.body.rotation_euler = (lean, 0, 0); box((.7, .5, .47), (0, fy + .02, .235), W2, None, .02)
    prism(rrect(.85, 1.25, .2), .14, mat("vinyl", (.28, .15, .07), .5), None, (0, 1.10, 1.28), bevel=.04)
    for side in ("L", "R"): f.arm[side].scale = (1, 1, 1.2)
    tilt = .5; pc = tilt - PI / 2; hb = .155; xs = -.225; shy, shz = fy - .4 * math.sin(lean), fz + .5 + .4 * math.cos(lean)
    by = shy + al * math.sin(pc) + hb * math.cos(pc); bz = shz - al * math.cos(pc) + hb * math.sin(pc)
    def pit(t):
        p = lerp(-1.60, -2.15, smooth(sm - .75, sm - .22, t)); p = lerp(p, pc, smooth(sm - .17, sm, t)); return lerp(p, -2.0, smooth(sm + .26, sm + .68, t))
    look = lambda t: smooth(1.9, 2.5, t); f.arms(lambda t: {"L": (pit(t) - lean, 0), "R": (-.62 - .12 * look(t), .10)}); f.blink([.5, 1.9]); f.brow(lambda t: (.02 * look(t), -.18 * (1 - look(t))))
    bake(f.head, rot=lambda t: (.06 + .07 * smooth(sm - .1, sm, t) - ring(t - sm, .06, 3, 5), 0, lerp(-.14, .42, look(t))))
    # sloped writing board with the document
    ink, pap, grey = mat("vinyl", (.005, .035, .05), .5), mat("paint", (.88, .82, .68), .7), mat("vinyl", (.20, .19, .19), .8); U = empty((xs, by, bz), None, (tilt, 0, 0))
    box((.54, .36, .03), (0, -.06, -.021), W2, U, .008); box((.54, .022, .05), (0, -.243, -.012), B, U, .006); box((.46, .32, .006), (0, -.06, -.003), pap, U, .001)
    xprism([(by - .19, top), (by + .10, top), (by + .10, top + .150), (by - .19, top + .004)], .44, W, None, (xs, 0, 0), .004)
    for i, wd in enumerate((.36, .36, .22)): box((wd, .010, .002), (-.18 + wd / 2, -.115 - i * .032, .001), grey, U, 0)
    for sg in (-1, 1): [box((.065, .009, .002), (sg * .165, .055 - i * .032, .001), grey, U, 0) for i in range(4)]
    # imprint: frame and wheel sign, left behind by the stamp
    seal = empty((0, 0, 0), U); [box((.200, .016, .003), (0, y, .0015), ink, seal, 0) for y in (-.067, .067)]; [box((.016, .150, .003), (x, 0, .0015), ink, seal, 0) for x in (-.092, .092)]
    lathe([(.056, 0), (.056, .003)], ink, seal, n=36); lathe([(.040, .003), (.040, .004)], pap, seal, n=36); lathe([(.016, .004), (.016, .005)], ink, seal, n=20); [box((.080, .010, .001), (0, 0, .0045), ink, seal, 0, (0, 0, q * PI / 3)) for q in range(3)]
    bake(seal, loc=lambda t: (0, 0, 0 if t >= sm else -.018))
    # stamp gripped in the hand: flat block, brass collar, turned wooden handle
    hand = empty((0, 0, -.335), f.arm["L"]); hand.scale = (1, 1, 1 / 1.2); st = empty((0, hb, 0), hand, (PI / 2, 0, 0))
    box((.200, .150, .010), (0, 0, .006), ink, st, .002); box((.212, .162, .040), (0, 0, .031), W2, st, .008); lathe([(.045, .050), (.045, .062), (.028, .070)], B, st, n=24)
    lathe([(.024, .066), (.020, .10), (.026, .15), (.022, .195), (.040, .215), (.046, .240), (.034, .265), (.001, .275)], mat("wood", (.46, .22, .08), .4, scale=3), st, n=24)
    # calendar: two leaves flip over the top
    Q = empty((-.72, -.04, top), None, (0, 0, .12)); prism([(.21, 0), (.19, .46), (-.19, .46), (-.21, 0)], .025, W, Q, (0, .06, 0), (-.16, 0, 0), .008); cyl(.016, .40, (0, -.035, .455), B, Q, (0, PI / 2, 0), 12); [cyl(.026, .012, (x, -.035, .455), B, Q, (0, PI / 2, 0), 14) for x in (-.13, -.045, .045, .13)]
    for j in range(3):
        g = empty((0, -.045 - .006 * j, .45), Q); box((.34, .004, .38), (0, 0, -.20), mat("paint", (.90, .85, .72), .7), g, 0); box((.34, .005, .07), (0, -.002, -.045), mat("paint", ((.10, .33, .33), (.62, .42, .12), (.16, .22, .36))[j], .6), g, 0)
        [box((.036, .004, .034), (-.125 + (i % 6) * .05, -.004, -.12 - (i // 6) * .055), mat("vinyl", (.40, .36, .30), .8), g, 0) for i in range(17 + 2 * j)]
        t0 = fp + .42 * (2 - j)
        if j: bake(g, rot=lambda t, t0=t0: (-2.95 * smooth(t0 - .06, t0 + .34, t) - .05 * abs(wob(t, 3, 1)), 0, 0))
    # drawings of the brake lying in the foreground
    def drawing(x, y, yaw, w, d, sheet, lines):
        P = empty((x, y, top), None, (0, 0, yaw)); box((w, d, .004), (0, 0, .002), sheet, P, 0); rr = w * .15
        for sg in (-1, 1):
            cx = sg * w * .25; lathe([(rr, .004), (rr, .0052)], lines, P, (cx, 0, 0), n=40); lathe([(rr * .86, .005), (rr * .86, .006)], sheet, P, (cx, 0, 0), n=40)
            [box((rr * 1.72, .005, .001), (cx, 0, .0065), lines, P, 0, (0, 0, q * PI / 4)) for q in range(4)]; box((.018, rr * 1.2, .0015), (cx - sg * rr * 1.18, 0, .0048), lines, P, 0)
        for yy in (-.40, .40): box((w * .90, .005, .0015), (0, yy * d, .0048), lines, P, 0)
        for xx in (-.45, .45): box((.005, d * .80, .0015), (xx * w, 0, .0048), lines, P, 0)
    mx = .70; blue, chalk = mat("paint", (.05, .20, .27), .7), mat("vinyl", (.80, .76, .62), .8)
    drawing(-.24, -.56, .10, .60, .40, blue, chalk); drawing(mx - .02, -.84, -.06, .64, .36, pap, ink)
    cyl(.034, .52, (-.30, -.93, top + .034), pap, None, (0, PI / 2, .16), 20); [cyl(.037, .03, (-.30 + q * math.cos(.16), -.93 + q * math.sin(.16), top + .034), B, None, (0, PI / 2, .16), 20) for q in (-.15, .15)]
    lathe([(.075, 0), (.085, .012), (.075, .026)], B, None, (-.68, -.50, top), n=32); lathe([(.066, .026), (.066, .028)], pap, None, (-.68, -.50, top), n=32); box((.006, .05, .003), (-.68, -.48, top + .030), ink, None, 0); box((.036, .006, .003), (-.665, -.50, top + .030), ink, None, 0)
    lathe([(.045, 0), (.05, .012), (.02, .03), (.016, .05), (.028, .07), (.001, .085)], B, None, (mx + .25, -.76, top + .004), n=24)
    # ink, pen and books
    lathe([(.045, 0), (.05, .05), (.025, .065), (.028, .08)], K, None, (.13, .16, top), n=18); capsule(.006, .003, .26, (.20, .17, top + .28), CR(), None, (0, .28, 0), 8); [box((.24, .28 - .02 * i, .035), (-.78, .24, top + .018 + .036 * i), mat("paint", c, .6), None, .006, (0, 0, .06 * i)) for i, c in enumerate(((.12, .28, .30), (.58, .42, .18), (.22, .26, .16)))]
    # the big model car: wheels spin, thick shoes swing shut on the treads, wheels run down
    r = .16; my = -.40; mz = top + 1.58 * r; c0, cl = 3.30, 4.05
    ang = lambda t: 3.4 * t if t < cl else 3.4 * cl + 3.4 * .30 * (1 - math.exp(-(t - cl) / .30))
    M = deskmodel((mx, my, mz), r, ang, lambda t: smooth(c0, cl, t))
    bake(M, rot=lambda t: (0, ring(t - cl, .005, 4, 5), 0))
    # warm light from between the wheels rims the backs of the shoes, soft fill from the front
    gl = point((mx, my + .09, mz + .10), 0, (1, .62, .30), .03); bake_energy(gl, lambda t: .7 + .8 * smooth(c0, cl, t) + 1.0 * math.exp(-((t - cl - .1) / .22) ** 2))
    fi = area((mx - .55, -1.75, 1.42), (mx, my, mz), 0, (1, .86, .68), .5); bake_energy(fi, lambda t: 2 + 8 * smooth(1.9, 2.9, t))
    inn = point((mx, my + .16, mz + 4.1 * r), 0, (1, .66, .34), .04); bake_energy(inn, lambda t: .4 + .8 * smooth(cl, D - .3, t))
    area((-2.2, -2.6, 3.2), (0, .3, 1.2), 150, (1, .86, .66), 1.2); area((2.4, -2.2, 2.0), (.2, .2, 1.1), 50, (.72, .85, 1), 1.2); area((-.7, 2.2, 2.7), (0, .6, 1.5), 75, (.70, .86, 1), 1.); area((0, -.5, 4.2), (0, 2.5, 1.8), 170, (1, .80, .55), 1.5)
    dust((0, .2, 1.6), (.9, .5, .6), 16, 5, size=.004); dust((mx, -.95, 1.2), (.45, .2, .35), 14, 9, size=.003)
    # official and stamp first, then across the desk; the camera is already close when the shoes start to move
    k = lambda t: smooth(1.95, 2.95, t); a = lambda t: smooth(0, 2.1, t); z = lambda t: smooth(2.8, D, t)
    camera(lambda t: vlerp(vlerp((-.34, -2.92, 2.36), (-.24, -2.60, 2.28), a(t)), (mx - .16 + .16 * z(t), -2.56 + .08 * z(t), 1.46 - .06 * z(t)), k(t)), lambda t: vlerp((-.22, .2, 1.24), (mx, my - .02, mz - .13), k(t)), 45, 5.6, lambda t: vlerp((-.22, .25, 1.15), (mx, my - .04, mz), k(t)), shake=.003, kick=lambda t: (.012 * math.exp(-8 * (t - sm)) if t > sm else 0) + (.005 * math.exp(-7 * (t - cl)) if t > cl else 0))

# ================================================================ 9 CLOSE
def shot_close(D, E):
    world((.34, .42, .48), .85, (.07, .17, .32)); so, ai, wi = E["stop"], E["air"], E["wind"]; G = hillside(9); T = so + .22; T1, T2, B = TL(), TL2(), BRASS()
    cx = lambda t: .42 * max(0, 1 - t / T) ** 2; A = car(G, lambda t: cx(t) / .3, lambda t: 1., cut=True, light=8); r = A["root"]; bake(r, loc=lambda t: (cx(t), 0, 0), rot=lambda t: (0, ring(t - T + .1, .022, 2.6, 3.2), 0)); warm = lambda t: smooth(wi + .3, wi + 1.7, t)
    bake_energy(A["lamp"], lambda t: 10 + 42 * warm(t))
    for sg in (-1, 1): sparks((sg * 1.05 - sg * .30, -.52, .30), 0, T - .05, 26, direction=(.3, -.4, .3 * -sg), speed=1.7, spread=.4, seed=3 + sg, parent=r, size=.010)
    # lower side: fixed panels, a pane, and the panel that slides off it
    box((1.22, .06, .74), (-1.10, -.62, .95), T1, r, .01); box((.66, .06, .74), (.82, -.62, .95), T1, r, .01); box((.52, .08, .34), (.83, -.62, 1.04), T2, r, .02); box((.86, .08, .34), (-1.10, -.62, 1.04), T2, r, .02); box((1.02, .012, 1.24), (0, -.625, .70), glassy(alpha=.08), r, 0)
    for x in (-.50, .50): box((.035, .08, 1.26), (x, -.62, .69), B, r, .006)
    box((1.0, .08, .035), (0, -.62, .08), B, r, .006); box((1.06, .04, 1.26), (0, .02, .70), mat("paint", (.10, .27, .30), .5), r, 0)
    q = lambda t: smooth(ai - .42, ai + .12, t); P = empty((0, -.69, 0), r); bake(P, loc=lambda t: (-1.06 * q(t), -.69, 0)); box((1.04, .05, 1.25), (0, 0, .70), T1, P, .01); box((.82, .07, .34), (0, 0, 1.04), T2, P, .02); box((.82, .07, .38), (0, 0, .33), T2, P, .02); [ball(.02, (a, -.04, b), B, P, n=8) for a in (-.36, .36) for b in (.19, .47)]
    low = lambda t: 1 - .05 * math.exp(-((t - ai - .5) / .15) ** 2) + .012 * wob(t, 3, 2); V = valve(r, (0, -.34, .32), .44, low, lp=-1.1, rp=1.1, brake=False); crowd(V["root"], 22, lambda t: (-.32, .32, .38, .82), 11, -.16, .045, stem=.1); crowd(V["root"], 9, lambda t: (-.19, .10, .98, 1.72), 13, -.12, .045)
    vl = point((-.10, -.56, .62), 0, (1, .80, .62), .05, r); bake_energy(vl, lambda t: 3.6 * q(t)); vl2 = point((.25, -.95, .55), 0, (1, .62, .42), .1, r); bake_energy(vl2, lambda t: 7 * q(t) * (1 - .5 * smooth(wi, wi + .8, t)))
    # torn hose, still swinging
    sw = lambda t: ring(t + .02, .22, .9, .55); hs = lambda u, t: (2.02 + .14 * u ** .6 + sw(t) * u * u * .55, -.34, .54 - .46 * u); hose(hs, 14, .040, RUB(), r); tip = empty((0, 0, 0), r); bake(tip, loc=lambda t: hs(1, t), rot=lambda t: (0, dirn(hs(.9, t), hs(1, t)), 0)); lathe([(.026, -.02), (.034, 0), (.028, .014)], CR(), tip, n=14); [capsule(.008, .003, .045, (.032 * math.cos(a), .032 * math.sin(a), 0), RUB(), tip, (PI, .4 * math.cos(a), 0), 8) for a in (0, 1.2, 2.5, 3.8, 5.1)]
    # passenger at the window
    h = fig((.64, -.24, .78), .8, r, **HERO); calm = lambda t: smooth(wi + .4, wi + 1.3, t); h.brow(lambda t: (.03 * (1 - calm(t)), .35 * (1 - calm(t)))); h.blink([.7, 1.9, 3.2, 4.3]); h.arms(lambda t: {"L": (-.7 * (1 - calm(t)), .3), "R": (-.7 * (1 - calm(t)), .3)})
    bake(h.head, rot=lambda t: (.08 + .10 * math.exp(-((t - 3.75) / .22) ** 2), .05 * wob(t, 2, 1), lerp(-.2, .55, smooth(wi - .3, wi + .3, t)))); bake(h.body, rot=lambda t: (0, ring(t - so, .16, 1.4, 2.4), 0))
    # crew: up the steps, then the hand brake
    w = fig((1.30, -.10, .78), .8, G, hat="bowler", **CREW); c0 = wi - .75; w1, w2, w3 = lambda t: smooth(c0 - .55, c0, t), lambda t: smooth(c0, c0 + .38, t), lambda t: smooth(c0 + .32, wi - .02, t)
    def at(t): p = vlerp(vlerp((2.75, -1.55, -.10), (1.55, -1.10, .02), w1(t)), (1.52, -.74, .48), w2(t)); p = vlerp(p, (1.36, -.12, .78), w3(t)); return (p[0], p[1], p[2] + .03 * abs(math.sin(11 * t)) * (1 - w3(t)))
    bake(w.root, loc=at, rot=lambda t: (0, SLOPE * .6, lerp(lerp(-1.9, -2.9, w1(t)), .95 - 2 * PI, w3(t)) + 2 * PI))
    e0 = wi + 1.75; turn = lambda t: 11.5 * smooth(wi - .05, e0, t) + ring(t - e0, .10, 1.6, 3); bake(A["hand"], rot=lambda t: (0, turn(t), 0)); act = lambda t: smooth(wi - .3, wi, t); rest = lambda t: smooth(e0 + .15, e0 + .65, t)
    w.arms(lambda t: {"L": (lerp(lerp(-1.9 * w2(t) + .3 * math.sin(11 * t) * (1 - w2(t)), -1.30 + .30 * math.sin(turn(t)), act(t)), -1.05, rest(t)), .05 + .20 * math.cos(turn(t)) * act(t)), "R": (lerp(lerp(-1.7 * w2(t) - .3 * math.sin(11 * t) * (1 - w2(t)), -1.30 - .30 * math.sin(turn(t)), act(t)), -.25, rest(t)), .10 - .15 * math.cos(turn(t)) * act(t))})
    bake(w.body, rot=lambda t: (.16 * act(t) * (1 - .8 * rest(t)) + .05 * math.sin(turn(t)) * act(t), .05 * math.cos(turn(t)) * act(t), 0)); bake(w.head, rot=lambda t: (.12 * (1 - rest(t)), 0, -.45 * rest(t))); w.brow(lambda t: (.0, -.2 * act(t) * (1 - rest(t)))); w.blink([2.6, 4.2])
    lt = empty((2.35, -1.2, -.28), G); lathe([(.09, 0), (.09, .04), (.06, .05)], DARK(), lt, n=16); lathe([(.055, .05), (.07, .12), (.05, .20)], GLOW(), lt, n=16); lathe([(.08, .20), (.05, .26), (.02, .29)], DARK(), lt, n=16); tube([(-.07, 0, .20), (-.05, 0, .36), (.05, 0, .36), (.07, 0, .20)], .008, DARK(), lt, 8); point((0, -.1, .25), 9, AMBER, .06, lt)
    pl = point((1.5, -.05, 2.05), 0, AMBER, .1, r); ball(.05, (1.5, .05, 2.13), GLOW(), r, n=12); bake_energy(pl, lambda t: 7 + 15 * warm(t)); dust((1, -1.4, 1.4), (1.6, .6, 1.2), 26, 4, size=.007)
    three_lights((.9, 0, 1.1), 2.5, 1.5); area((4.5, -6, 4.5), (.9, 0, 1), 520, (1, .84, .66), 2.2); area((-4, -6, 3), (.5, 0, .9), 300, (.55, .78, 1), 2.5)
    k1, k2, k3 = lambda t: smooth(.45, ai - .02, t), lambda t: smooth(wi - .55, wi + .35, t), lambda t: smooth(wi, D, t)
    tx, tz, ds = lambda t: 1.05 - .72 * k1(t) + .85 * k2(t), lambda t: .55 - .02 * k1(t) + .50 * k2(t), lambda t: 5.6 - 1.5 * k1(t) + 1.35 * k2(t) + .30 * k3(t)
    def cam(t): p = up(tx(t), 0, tz(t)); a = lerp(.42, .10, k1(t)) + .22 * k2(t) - .12 * k3(t); return (p[0] + ds(t) * math.sin(a), -.4 - ds(t) * math.cos(a), p[2] + .35 + .35 * k2(t))
    camera(cam, lambda t: up(tx(t), -.4, tz(t)), 45, 4.5, lambda t: up(tx(t), -.5, 1.0), shake=.005, kick=lambda t: .02 * math.exp(-6 * t))

def bigshoe(parent, c, r, side, on, sw=.13, col=(.13, .14, .16)):
    """Oversized graphite brake shoe standing proud of the wheel face, on the +X (side=1) or -X side of a wheel centred at c. on=1: its lining rests exactly on the tread."""
    h = 1.15 * r; p = empty((c[0] + side * 1.16 * r, c[1], c[2] + h), parent); q = 0 if side > 0 else PI
    M, L = mat("paint", col, .45), mat("vinyl", tuple(v * .45 for v in col), .7)
    arc = [-.62 + 1.24 * i / 14 for i in range(15)]
    def sector(r0, r1, dep, m, bev):
        pts = [(r1 * r * math.cos(a + q), r1 * r * math.sin(a + q)) for a in arc] + [(r0 * r * math.cos(a + q), r0 * r * math.sin(a + q)) for a in arc[::-1]]
        prism([(x - side * 1.16 * r, z - h) for x, z in pts], dep * r, m, p, (0, -.12 * r, 0), bevel=bev * r)
    sector(1.003, 1.10, .28, L, .006); sector(1.09, 1.27, .32, M, .02)
    for a in (-.45, .45): disc(.040 * r, .06 * r, BRASS(), p, (1.18 * r * math.cos(a + q) - side * 1.16 * r, -.29 * r, 1.18 * r * math.sin(a + q) - h), 14)
    box((.10 * r, .06 * r, h), (0, -.30 * r, -h / 2), STEEL(), p, .012 * r)
    disc(.085 * r, .62 * r, BRASS(), p, (0, -.03 * r, 0), 24); disc(.070 * r, .10 * r, BRASS(), p, (0, -.31 * r, -h), 20)
    bake(p, rot=lambda t: (0, -side * sw * (1 - on(t)), 0)); return p

def deskwheel(parent, x, ang):
    """Bright wheel of the big desk model, radius 1 in the scaled model group."""
    w = empty((x, 0, 0), parent); P = mat("metal", (.66, .69, .72), .22)
    plate(circ(1., 56), circ(.80, 56), .17, P, w, bevel=.02); plate(circ(1.06, 56), circ(.82, 56), .05, P, w, (0, .115, 0), .01); plate(circ(.81, 56), circ(.74, 56), .13, BRASS(), w, bevel=.01)
    for i in range(8):
        a = 2 * PI * i / 8; box((.10, .09, .64), (.45 * math.sin(a), 0, .45 * math.cos(a)), TL2(), w, .015, (0, a, 0))
    prism([(.74 * math.cos(a), .74 * math.sin(a)) for a in (-.7, -.35, 0, .35, .7)] + [(.50 * math.cos(a), .50 * math.sin(a)) for a in (.7, 0, -.7)], .11, DARK(), w, bevel=.01)
    disc(.21, .26, BRASS(), w); disc(.10, .36, DARK(), w); disc(.075, .20, mat("paint", (.92, .84, .64), .4), w, (-.62, 0, 0), 20)
    bake(w, rot=lambda t: (0, ang(t), 0)); return w

def deskshoe(parent, x, side, on, sw):
    """Thick light graphite brake shoe for deskwheel, on the +X (side=1) or -X side of the wheel at x. on=1: lining rests on the tread."""
    px, h, q = 1.28, 1.20, (0 if side > 0 else PI); p = empty((x + side * px, 0, h), parent)
    M, L = mat("paint", (.25, .27, .30), .4), mat("vinyl", (.035, .038, .045), .7); arc = [-.66 + 1.32 * i / 16 for i in range(17)]
    def sector(r0, r1, dep, m, bev):
        pts = [(r1 * math.cos(a + q), r1 * math.sin(a + q)) for a in arc] + [(r0 * math.cos(a + q), r0 * math.sin(a + q)) for a in arc[::-1]]
        prism([(a - side * px, b - h) for a, b in pts], dep, m, p, (0, -.12, 0), bevel=bev)
    sector(1.003, 1.12, .32, L, .006); sector(1.11, 1.45, .38, M, .03)
    for a in (-.48, .48): disc(.055, .06, BRASS(), p, (1.28 * math.cos(a + q) - side * px, -.33, 1.28 * math.sin(a + q) - h), 16)
    box((.12, .06, h), (0, -.345, -h / 2), STEEL(), p, .012)
    disc(.10, .66, BRASS(), p, (0, -.07, 0), 24); disc(.085, .10, BRASS(), p, (0, -.36, -h), 20)
    bake(p, rot=lambda t: (0, -side * sw * (1 - on(t)), 0)); return p

def deskmodel(loc, r, ang, on, sw=.22):
    """Big desk model of the passenger car: teal below, cream above, two large wheels, thick shoes and one brake cylinder pushing them apart.
    Built in units of the wheel radius r; origin between the wheel centres, stand bottom at z = -1.58."""
    M = empty(loc); M.scale = (r, r, r); T, T2, C, W, W2, B, S, K = TL(), TL2(), CR(), WD(), WDK(), BRASS(), STEEL(), DARK(); c = 1.9
    # stand, track and pale card behind the wheels
    box((6.9, 3.0, .34), (0, .70, -1.41), W2, M, .05); box((6.92, .05, .05), (0, -.81, -1.30), B, M, .01); box((1.3, .05, .16), (0, -.81, -1.45), B, M, .015)
    [box((.30, 1.1, .08), (-3.1 + i * .62, .02, -1.20), W, M, .015) for i in range(11)]
    box((6.7, .15, .13), (0, 0, -1.068), S, M, .015); box((6.7, .32, .035), (0, 0, -1.145), S, M, 0)
    box((6.6, .06, 2.4), (0, 1.0, -.05), C, M, .01)
    # wheels, shoes, cylinder with two push rods that touch the backs of the shoes
    for sg in (-1, 1):
        deskwheel(M, sg * c, ang); cyl(.09, .95, (sg * c, .52, 0), S, M, (PI / 2, 0, 0), 16); deskshoe(M, sg * c, -sg, on, sw)
        back = lambda t: .45 - 1.20 * math.sin(sw * (1 - on(t)))
        rod = cyl(.055, .36, (0, -.12, 0), mat("metal", (.72, .74, .76), .18), M, (0, PI / 2, 0), 16); bake(rod, loc=lambda t, sg=sg: (sg * (back(t) - .18), -.12, 0))
        pad = cyl(.11, .035, (0, -.12, 0), B, M, (0, PI / 2, 0), 20); bake(pad, loc=lambda t, sg=sg: (sg * (back(t) - .0175), -.12, 0))
        cyl(.185, .05, (sg * .125, -.12, 0), B, M, (0, PI / 2, 0), 28)
        cyl(.10, .30, (sg * 3.32, .25, 1.26), S, M, (0, PI / 2, 0), 16); cyl(.26, .08, (sg * 3.50, .25, 1.26), S, M, (0, PI / 2, 0), 28)
    cyl(.16, .22, (0, -.12, 0), T2, M, (0, PI / 2, 0), 28); box((.10, .10, 1.0), (0, -.12, .64), T, M, .015); box((.30, .14, .08), (0, -.12, 1.06), B, M, .015)
    # sole bar and body
    box((6.4, .22, .33), (0, -.06, 1.255), T, M, .02); [ball(.035, (-3.0 + i * .5, -.17, 1.32), B, M, n=8) for i in range(13)]
    box((6.4, 2.2, 1.5), (0, .97, 2.21), T, M, .03); [box((1.75, .08, 1.02), (x, -.14, 2.22), T2, M, .03) for x in (-2.05, 0, 2.05)]
    for z in (1.47, 2.98): box((6.44, .12, .06), (0, -.15, z), B, M, .015)
    for x in (-3.02, -1.03, 1.03, 3.02): box((.36, .14, 1.62), (x, -.06, 3.80), C, M, .03)
    box((6.1, .02, 1.6), (0, -.02, 3.80), glassy(alpha=.10), M, 0); box((6.3, .06, 1.7), (0, 1.95, 3.80), mat("emit", (1, .68, .38), emit=.9), M, 0)
    [box((.06, 2.0, 1.62), (sg * 3.14, .97, 3.80), C, M, .01) for sg in (-1, 1)]
    U = mat("vinyl", (.36, .30, .09), .8); [box((.24, 1.3, .85), (x, 1.05, 3.35), U, M, .08) for x in (-2.2, -.55, .55, 2.2)]
    box((6.4, 2.2, .26), (0, .97, 4.73), C, M, .03); box((6.44, .10, .05), (0, -.15, 4.64), B, M, .01)
    xprism([(1.28 * math.cos(PI * i / 18), .50 * math.sin(PI * i / 18)) for i in range(19)], 6.7, mat("paint", (.16, .20, .21), .5), M, (0, .97, 4.86))
    return M
