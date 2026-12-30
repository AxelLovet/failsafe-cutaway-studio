"""Scenes of lawn-mower-handle-bar, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
OPEN0 = .12                      # how far the fingers are already open on the loop frame
HOOK_LOC, HOOK_AIM = (0., -1.45, 1.72), (0., -.15, .79)
ARM_X, ARM_Y, ARM_Z = .68, .02, 1.12      # pivot of the red arm, flywheel axis = 0, 0
SPRING_A = (1.04, -.16, 1.12)
SWING = .34

BRIGHT = lambda: mat("metal", (.66, .69, .72), .26)
TEAL = lambda: mat("paint", (.025, .23, .24), .35)
CREAMY = lambda: mat("paint", (.80, .68, .50), .4)
BLACK = lambda: mat("vinyl", (.018, .02, .025), .3)
WOOD = lambda: mat("wood", (.34, .17, .07), .5, scale=3)
WOODD = lambda: mat("wood", (.16, .075, .03), .55, scale=3)
VSKIN = lambda: mat("vinyl", SKIN, .42)
GLOW = lambda: mat("emit", (1, .55, .16), emit=3.)
SLEEVE = lambda: glassy((.70, .88, .95), .24)


# ---------------------------------------------------------------- small tools
def turn(w, t1, t2, rest=.45):
    """Angle that spins at w, slows from t1 and stands still at t2 on angle rest."""
    span = t2 - t1
    total = w * (t1 + span / 2)
    def f(t):
        if t < t1: return rest - total + w * t
        u = min(t - t1, span)
        return rest - total + w * (t1 + u - u * u / (2 * span))
    return f

def along(path, u):
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    s = clamp(u) * sum(seg)
    for a, b, l in zip(path, path[1:], seg):
        if s <= l: return vlerp(a, b, s / max(l, 1e-6))
        s -= l
    return tuple(path[-1])

def keys(t, ks):
    if t <= ks[0][0]: return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t < b: return lerp(u, v, smooth(a, b, t))
    return ks[-1][1]

def circ(r, z=0., n=56, c=(0, 0)):
    return [(c[0] + r * math.cos(6.28319 * i / n), c[1] + r * math.sin(6.28319 * i / n), z) for i in range(n + 1)]

def arcpts(r, a0, a1, n=16):
    return [(r * math.cos(lerp(a0, a1, i / n)), r * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]

def flat(poly, depth, m, parent=None, loc=(0, 0, 0), bevel=.008):
    """Horizontal plate from a counter-clockwise XY outline."""
    return prism([(x, -y) for x, y in reversed(poly)], depth, m, parent, loc, (math.pi / 2, 0, 0), bevel)

def bar(a, b, w):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
    return [(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)]

def aim(a, b):
    d = [q - p for p, q in zip(a, b)]
    l = max(1e-5, math.sqrt(sum(x * x for x in d)))
    return (0, math.acos(clamp(d[2] / l, -1, 1)), math.atan2(d[1], d[0])), l

def link(a, b, r, m, parent=None):
    """Straight cable between two moving points a(t), b(t)."""
    o = lathe([(r, -.5), (r, .5)], m, parent, n=12)
    bake(o, loc=lambda t: vlerp(a(t), b(t), .5), rot=lambda t: aim(a(t), b(t))[0], scale=lambda t: (1, 1, aim(a(t), b(t))[1]))
    return o


# ---------------------------------------------------------------- the machine
def blade(parent, r=.58, z=.22):
    """Straight mower blade with lifted wings, ground edges and centre bolt."""
    b = empty((0, 0, z), parent); w = r * .23
    box((r * 1.45, w, r * .05), (0, 0, 0), BRIGHT(), b, .006)
    for sg in (-1, 1):
        box((r * .32, w * 1.12, r * .05), (sg * r * .84, 0, r * .03), BRIGHT(), b, .006, (sg * .34, 0, 0))
        box((r * .46, w * .16, r * .06), (sg * r * .74, -sg * w * .52, 0), BRASS(), b, .003)
        cyl(r * .028, r * .07, (sg * r * .42, 0, 0), DARK(), b, n=12)
    cyl(r * .17, r * .09, (0, 0, 0), DARK(), b, n=28)
    lathe([(r * .09, 0), (r * .09, r * .09)], BRASS(), b, (0, 0, r * .04), n=6, sharp=True)
    return b

def flywheel(spin):
    cyl(.42, .14, (0, 0, 1.12), BRIGHT(), spin, n=64)
    cyl(.35, .02, (0, 0, 1.195), DARK(), spin, n=48)
    for i in range(16):
        q = 6.28319 * i / 16
        box((.17, .02, .10), (.245 * math.cos(q), .245 * math.sin(q), 1.25), STEEL(), spin, .004, (0, 0, q + .35))
    for i in range(5):
        q = 6.28319 * i / 5
        cyl(.018, .02, (.385 * math.cos(q), .385 * math.sin(q), 1.195), BRASS(), spin, n=12)
    box((.10, .06, .09), (-.375, 0, 1.12), BRASS(), spin, .008)
    box((.05, .012, .12), (0, -.418, 1.12), CREAMY(), spin, .003)
    cyl(.11, .10, (0, 0, 1.25), BRASS(), spin, n=32)
    lathe([(.07, 0), (.07, .07)], BRIGHT(), spin, (0, 0, 1.30), n=6, sharp=True)
    ball(.035, (0, 0, 1.38), BRASS(), spin, n=16)

def brake(p, rel, stop=(.80, .62, 1.12)):
    """Red arm, pad, spring and cable end. rel(t): 0 = pad clamped, 1 = pad pulled away."""
    R = SAFE()
    a = empty((ARM_X, ARM_Y, ARM_Z), p)
    bake(a, rot=lambda t: (0, 0, SWING * rel(t)))
    a0, a1 = math.radians(-78), math.radians(-14)
    pad = arcpts(.515, a0, a1) + arcpts(.424, a1, a0)
    flat([(x - ARM_X, y - ARM_Y) for x, y in pad], .13, R, a)
    flat(bar((0, 0), (-.322, -.370), .09), .07, R, a)
    flat(bar((0, 0), (.30, .22), .075), .07, R, a)
    flat(bar((0, 0), (.16, -.12), .07), .07, R, a)
    cyl(.036, .07, (.16, -.12, 0), R, a, n=18); cyl(.05, .07, (.30, .22, 0), R, a, n=20)
    cyl(.078, .10, (0, 0, 0), R, a, n=28)
    cyl(.036, .05, (0, 0, .065), BRASS(), a, n=6); cyl(.020, .16, (.30, .22, 0), BRASS(), a, n=12)
    for x, y in ((-.25, -.29), (-.13, -.15)): cyl(.018, .02, (x, y, .042), BRASS(), a, n=12)
    # fixed bracket: pivot post, spring anchor
    cyl(.032, .58, (ARM_X, ARM_Y, .78), STEEL(), p, n=18); cyl(.055, .03, (ARM_X, ARM_Y, .505), BRASS(), p, n=18)
    flat(bar((ARM_X, ARM_Y), (1.05, -.165), .08), .03, STEEL(), p, (0, 0, 1.02))
    cyl(.024, .18, (SPRING_A[0], SPRING_A[1], 1.09), BRIGHT(), p, n=14); cyl(.040, .02, (SPRING_A[0], SPRING_A[1], 1.185), BRASS(), p, n=14)
    def tail(t):
        q = SWING * rel(t); c, s = math.cos(q), math.sin(q)
        return (ARM_X + .30 * c - .22 * s, ARM_Y + .30 * s + .22 * c, ARM_Z)
    sp = spring(.055, .40, 9, BRASS(), .015, p, SPRING_A)
    bake(sp, rot=lambda t: aim(SPRING_A, tail(t))[0], scale=lambda t: (1, 1, aim(SPRING_A, tail(t))[1] / .40))
    link(tail, lambda t: stop, .016, BRIGHT(), p)
    ball(.034, stop, BRASS(), p, n=16)
    return a

def halfdisc(r, m, parent, z, depth=.05, front=False):
    return flat(arcpts(r, math.pi, 2 * math.pi, 40) if front else arcpts(r, 0, math.pi, 40), depth, m, parent, (0, 0, z))

def engine(p, ang, rel, cut=0., door=None, blocks=False, stop=(.80, .62, 1.12)):
    """Flywheel, crankcase, one straight shaft, round deck and blade, sliced open. cut turns the opening."""
    k = empty((0, 0, 0), p, (0, 0, cut))
    skirt = [(.77, .12), (.765, .34), (.74, .44), (.70, .485)]
    cutaway(skirt, TEAL(), k, wall=.04, open_=176, rim=CREAMY())
    halfdisc(.715, TEAL(), k, .475)
    cutaway([(.79, .11), (.79, .15)], CREAMY(), k, wall=.05, open_=176, rim=CREAMY())
    for i in range(7):
        q = math.radians(14 + i * 25.3)
        cyl(.022, .025, (.64 * math.cos(q), .64 * math.sin(q), .508), BRASS(), k, n=6)
    cutaway([(.31, .50), (.31, .94), (.27, .98)], STEEL(), k, wall=.05, open_=172, rim=BRASS())
    for i in range(5): cutaway([(.385, .56 + i * .075), (.385, .585 + i * .075)], STEEL(), k, wall=.09, open_=172, rim=STEEL())
    for z in (.53, .94): cutaway([(.13, z - .03), (.13, z + .03)], BRASS(), k, wall=.075, open_=172, rim=BRASS())
    # cowling behind the flywheel on three posts
    cutaway([(.56, .99), (.57, 1.30), (.53, 1.37)], CREAMY(), p, wall=.03, open_=206, rim=BRASS())
    for q in (35, 90, 145): cyl(.025, .52, (.54 * math.cos(math.radians(q)), .54 * math.sin(math.radians(q)), .75), STEEL(), p, n=12)
    spin = empty((0, 0, 0), p); bake(spin, rot=lambda t: (0, 0, ang(t)))
    cyl(.045, 1.12, (0, 0, .74), BRIGHT(), spin, n=24)
    box((.018, .02, .24), (0, -.042, .36), BRASS(), spin, .003); box((.018, .02, .16), (0, .042, .74), BRASS(), spin, .003)
    for z in (.66, .82): cyl(.15, .045, (0, 0, z), DARK(), spin, n=32); box((.15, .14, .05), (-.12, 0, z), DARK(), spin, .01)
    cyl(.035, .13, (.10, 0, .74), BRASS(), spin, n=16)
    flywheel(spin); blade(spin)
    arm = brake(p, rel, stop)
    if door:
        # solid front of the deck that opens at a given moment, leaving clear glass
        s = lambda t: max(.001, 1 - smooth(door, door + .45, t))
        e = empty((0, 0, 0), k); bake(e, loc=lambda t: (0, 0, .47 * (1 - s(t))), scale=lambda t: (1, 1, s(t)))
        cutaway(skirt, TEAL(), e, rot=(0, 0, math.pi), wall=.04, open_=184, rim=TEAL())
        lid = empty((0, 0, 0), k); bake(lid, scale=lambda t: (s(t), s(t), 1)); halfdisc(.715, TEAL(), lid, .475, front=True)
        g = cutaway(skirt, glassy((.45, .85, .88), .14), k, rot=(0, 0, math.pi), wall=.012, open_=184, rim=glassy((.45, .85, .88), .3)); show_from(g, door)
    if blocks:
        for q in (20, 90, 160): box((.22, .16, .12), (.72 * math.cos(math.radians(q)), .72 * math.sin(math.radians(q)), .06), WOODD(), k, .012, (0, 0, math.radians(q + 90)))
    return dict(spin=spin, arm=arm)

def mower(p, ang, rel, bail, cut=0., door=None):
    """Whole toy mower in engine units: front towards -Y, handle towards +Y. bail(t): 0 held, 1 open."""
    e = engine(p, ang, rel, cut, door)
    for y in (-.68, .60):
        cyl(.022, 1.72, (0, y, .20), STEEL(), p, (0, math.pi / 2, 0), 12)
        for x in (-.86, .86):
            cyl(.20, .13, (x, y, .20), BLACK(), p, (0, math.pi / 2, 0), 32); cyl(.12, .15, (x, y, .20), CREAMY(), p, (0, math.pi / 2, 0), 24); cyl(.04, .18, (x, y, .20), BRASS(), p, (0, math.pi / 2, 0), 12)
    tube([(.45, .50, .50), (.45, 1.70, 1.52), (-.45, 1.70, 1.52), (-.45, .50, .50)], .034, STEEL(), p)
    for x in (-.45, .45): box((.12, .14, .09), (x, .50, .52), DARK(), p, .015); cyl(.03, .10, (x, 1.52, 1.36), BRASS(), p, (0, math.pi / 2, 0), 14)
    cyl(.045, .66, (0, 1.70, 1.52), CREAMY(), p, (0, math.pi / 2, 0), 20)
    b = empty((0, 1.52, 1.36), p); bake(b, rot=lambda t: (.62 * bail(t), 0, 0))
    tube([(.40, 0, 0), (.40, .12, .22), (-.40, .12, .22), (-.40, 0, 0)], .030, BLACK(), b)
    way = [(.50, 1.50, 1.34), (.56, 1.05, .98), (.72, .80, 1.06), (.80, .62, 1.12)]
    tube(way, .030, SLEEVE(), p, 12); tube(way, .013, BRASS(), p, 8)
    return e


# ---------------------------------------------------------------- hand and bar
def hand(p, x, o, sg=-1):
    """Chubby hand over the bar, fingers towards -Y. o(t): 0 squeezing, 1 open."""
    K, h = VSKIN(), empty((x, 0, 0), p)
    ball(.10, (0, .13, .10), K, h, (2.25, 1.15, .75))
    for i in range(4):
        L = (.90, 1.05, 1.0, .85)[i]
        g = lambda t, i=i: o(t - .03 * i)
        a = empty((-.171 + .114 * i, .06, .115), h); bake(a, rot=lambda t, g=g, i=i: (lerp(-1.54, -2.2, g(t)), 0, (i - 1.5) * .12 * g(t)))
        ball(.057, (0, 0, 0), K, a, n=20); capsule(.054, .050, .215, (0, 0, 0), K, a)
        b = empty((0, 0, -.215), a); bake(b, rot=lambda t, g=g: (lerp(1.45, .50, g(t)), 0, 0)); capsule(.050, .047, .13 * L, (0, 0, 0), K, b)
        c = empty((0, 0, -.13 * L), b); bake(c, rot=lambda t, g=g: (lerp(.95, .40, g(t)), 0, 0)); capsule(.047, .043, .075 * L, (0, 0, 0), K, c)
        ball(.026, (0, -.036, -.075 * L), mat("vinyl", (.90, .62, .48), .3), c, (1, .45, 1.2), n=14)
    capsule(.056, .048, .17, (sg * .215, .10, .03), K, h, (-.75, 0, 0))
    tube([(0, .15, .11), (0, .36, .17)], .085, K, h)
    tube([(0, .30, .152), (0, .37, .172)], .128, mat("vinyl", HERO["shirt"], .5), h, 24)

def grip(p, o, b, xs, half, feet):
    """Steel handle, chunky black control bar hinged on it, hands, cable clip. b(t): 0 held, 1 sprung away."""
    cyl(.05, 2 * half, (0, 0, 0), BRIGHT(), p, (0, math.pi / 2, 0), 32)
    for sg, f in zip((-1, 1), feet):
        tube([(sg * half, 0, 0), (sg * half, .06, -.12), (sg * half, .12, -.28), f], .046, STEEL(), p)
        ball(.052, (sg * half, 0, 0), BRASS(), p, n=20); cyl(.045, .13, (sg * half, .12, -.28), BRASS(), p, (0, math.pi / 2, 0), 18)
    for i in range(9): cyl(.0535, .012, (-half * .92 + i * half * .23, 0, 0), BRASS() if i % 4 == 0 else DARK(), p, (0, math.pi / 2, 0), 28)
    e = empty((0, .12, -.28), p); q = lambda t: .49 * b(t); bake(e, rot=lambda t: (q(t), 0, 0)); w = half - .09
    tube([(w, 0, 0), (w, -.205, .28), (-w, -.205, .28), (-w, 0, 0)], .033, BLACK(), e)
    n = int(w / .07)
    for i in range(-n + 2, n - 1): cyl(.038, .02, (i * .07, -.205, .28), BLACK(), e, (0, math.pi / 2, 0), 20)
    cyl(.045, .045, (.30, -.205, .28), BRASS(), e, (0, math.pi / 2, 0), 20)
    def clip(t):
        c, s = math.cos(q(t)), math.sin(q(t))
        return (.30, .12 - .205 * c - .28 * s, -.28 - .205 * s + .28 * c)
    link(clip, lambda t: (.34, .05, -.36), .015, BRASS(), p)
    lathe([(.022, -.05), (.036, -.04), (.036, .03), (.022, .05)], BRASS(), p, (.34, .05, -.38), n=18)
    for i, x in enumerate(xs): hand(p, x, o, -1 if i == 0 else 1)


# ---------------------------------------------------------------- settings
def tuft(p, loc, h, seed=0, col=(.13, .34, .07), w=.09):
    rnd = random.Random(seed); n = 5; pts = [(-w, 0), (w, 0)]
    for i in range(n):
        x = w - 2 * w * (i + .5) / n
        pts.append((x * 1.7 + rnd.uniform(-.02, .02), h * rnd.uniform(.7, 1.1)))
        if i < n - 1: pts.append((w - 2 * w * (i + 1) / n, h * .25))
    return prism(pts, .014, mat("vinyl", col, .6), p, loc, (0, 0, rnd.uniform(-.9, .9)), 0)

def garden(z=0., tufts=70, far=4.2, house=True, hole=.0, day=False):
    """Toy lawn with grass, picket fence, hedge and a lit house behind."""
    box((18, 16, .2), (0, 3, z - .1), mat("concrete", (.10, .27, .06), .9, scale=5), None, 0)
    rnd, g = random.Random(4), empty((0, 0, 0))
    for i in range(tufts):
        x, y = rnd.uniform(-2.6, 2.6), rnd.uniform(-1.5, far - .5)
        if math.hypot(x, y) < hole: x += 1.6 if x > 0 else -1.6
        tuft(g, (x, y, z), rnd.uniform(.06, .13), i, rnd.choice([(.13, .34, .07), (.20, .42, .09), (.08, .25, .08)]))
    for i in range(23):
        x = -4.2 + i * .38
        prism([(-.12, 0), (.12, 0), (.12, .85), (0, 1.02), (-.12, .85)], .05, CREAMY(), None, (x, far, z), bevel=.01)
    for h in (.28, .68): box((9, .05, .09), (0, far + .05, z + h), CREAMY(), None, .01)
    for i in range(13): ball(rnd.uniform(.55, .85), (-4.8 + i * .8, far + 1.0, z + .75 + rnd.uniform(-.1, .2)), mat("vinyl", (.04, .19, .11) if i % 2 else (.06, .25, .13), .8), None, (1, .8, 1.15), n=20)
    if house:
        box((5.2, .3, 3.4), (-1.6, far + 3, z + 1.7), mat("paint", (.62, .42, .27), .7), None, .02)
        prism([(-3.0, 0), (3.0, 0), (1.5, 1.3), (-1.5, 1.3)], .6, WOODD(), None, (-1.6, far + 3, z + 3.35))
        for x in (-3.2, -1.6, 0.):
            box((.9, .06, 1.1), (x, far + 2.83, z + 2.1), mat("emit", (1, .60, .24), emit=2.2), None, 0)
            box((.06, .09, 1.1), (x, far + 2.80, z + 2.1), CREAMY(), None, 0); box((1.0, .09, .06), (x, far + 2.80, z + 2.1), CREAMY(), None, 0); box((1.1, .14, .08), (x, far + 2.78, z + 1.5), CREAMY(), None, .01)
    if day:
        for i in range(14): ball(rnd.uniform(.3, .6), (-2.6 + (i % 7) * .42 + (i // 7) * 2.8, far + 4, z + 3.1 + .35 * (i // 7) + rnd.uniform(-.12, .2)), mat("emit", (.92, .95, 1), emit=.9), None, (1.4, .5, .8), n=18)
    else:
        for x in (-2.7, 2.5):
            cyl(.04, 2.3, (x, far - .35, z + 1.15), DARK(), None, n=12); ball(.17, (x, far - .35, z + 2.4), mat("emit", (1, .68, .32), emit=5.), None, n=20); point((x, far - .7, z + 2.3), 70, AMBER, .2)
    return g

def dusk(): world((.42, .25, .17), .75, (.03, .13, .22))

def workshop():
    """Warm wooden bench, plank wall, shelf with jars, hanging tools and a window."""
    world((.20, .13, .08), .7, (.30, .22, .15))
    for i in range(7): box((7, .46, .12), (0, -1.6 + i * .48, -.06), WOOD() if i % 2 else mat("wood", (.40, .21, .09), .5, scale=3), None, .012)
    for i in range(15): box((.43, .10, 6), (-3.1 + i * .44, 2.2, 1.6), mat("wood", (.42, .24, .11), .6, scale=2) if i % 2 else mat("wood", (.35, .19, .085), .6, scale=2), None, .012)
    box((3.8, .42, .07), (-.3, 1.95, 1.95), WOODD(), None, .01)
    rnd = random.Random(8)
    for i in range(9):
        x, h, c = -1.9 + i * .39, rnd.uniform(.24, .42), rnd.choice([(.80, .68, .50), (.05, .25, .26), (.75, .48, .14), (.30, .42, .48)])
        lathe([(.13, 0), (.14, .02), (.14, h), (.10, h + .05)], mat("paint", c, .4), None, (x, 1.92, 1.985), n=24); cyl(.11, .05, (x, 1.92, 2.05 + h), BRASS(), None, n=20)
    for i, x in enumerate((-1.35, -1.0, -.65, 1.0, 1.35)):
        L = .55 + .1 * (i % 3)
        box((.07, .04, L), (x, 2.10, 1.25), STEEL(), None, .015); plate(rrect(.20, .18, .07), rrect(.09, .09, .03), .05, STEEL(), None, (x, 2.10, 1.25 + L / 2 + .06)); plate(rrect(.17, .16, .06), rrect(.07, .07, .03), .05, STEEL(), None, (x, 2.10, 1.25 - L / 2 - .05))
    box((.95, .05, 1.0), (1.9, 2.12, 2.4), mat("emit", (.45, .70, .95), emit=1.5), None, 0)
    for x in (1.42, 1.9, 2.38): box((.06, .10, 1.05), (x, 2.09, 2.4), CREAMY(), None, .01)
    for z in (1.88, 2.4, 2.92): box((1.02, .10, .06), (1.9, 2.09, z), CREAMY(), None, .01)
    lathe([(.16, 0), (.17, .03), (.17, .34), (.13, .38)], mat("paint", (.75, .48, .14), .4), None, (-1.25, 1.0, 0), n=28); box((.40, .26, .2), (1.45, 1.2, .1), TEAL(), None, .03)

def machine_room():
    world((.03, .10, .12), .8, (.08, .20, .24))
    box((9, .2, 7), (0, 2.0, 1.5), mat("concrete", (.05, .19, .22), .8, scale=2), None, 0); box((9, 6, .2), (0, 0, -.1), mat("concrete", (.10, .16, .17), .7, scale=3), None, 0)
    for x in (-1.5, .05, 1.6): box((.10, .10, 6), (x, 1.87, 1.5), DARK(), None, .015); [cyl(.03, .04, (x, 1.80, .5 + j * .45), BRASS(), None, (math.pi / 2, 0, 0), 12) for j in range(5)]
    for z, r, m in ((1.75, .09, BRASS()), (1.98, .06, STEEL()), (.55, .11, CREAMY())):
        cyl(r, 8, (0, 1.62, z), m, None, (0, math.pi / 2, 0), 24)
        for x in (-.9, .75, 1.9): cyl(r * 1.35, .10, (x, 1.62, z), DARK(), None, (0, math.pi / 2, 0), 24)
    disc(.27, .10, BRASS(), None, (-.75, 1.68, 1.35)); disc(.23, .02, CREAMY(), None, (-.75, 1.62, 1.35)); box((.02, .02, .19), (-.70, 1.60, 1.40), DARK(), None, .003, (0, .5, 0))
    for x in (-.4, 1.2): ball(.09, (x, 1.75, 2.3), mat("emit", (1, .66, .3), emit=5.), None, n=18); point((x, 1.4, 2.25), 28, AMBER, .15)

def tiled_room():
    world((.50, .42, .32), .7, (.60, .52, .42))
    box((9, .2, 7), (0, 2.1, 1.6), mat("paint", (.78, .66, .48), .5), None, 0); box((9, 7, .2), (0, 0, -.1), mat("concrete", (.42, .30, .19), .6, scale=3), None, 0)
    G = mat("paint", (.52, .42, .30), .7)
    for i in range(16): box((.018, .02, 7), (-3 + i * .4, 1.995, 1.6), G, None, 0)
    for i in range(10): box((9, .02, .018), (0, 1.995, i * .4), G, None, 0)
    box((9, .06, .30), (0, 1.97, .85), TEAL(), None, .01)
    box((1.5, .36, .06), (1.35, 1.82, 1.95), WOOD(), None, .01)
    for i, x in enumerate((.85, 1.25, 1.7)):
        lathe([(.09, 0), (.14, .24), (.15, .26)], mat("paint", ((.70, .42, .12), (.05, .25, .26), (.75, .66, .5))[i], .4), None, (x, 1.80, 1.98), n=24)
        for j in range(3): tuft(None, (x + (j - 1) * .05, 1.80, 2.22), .32, i * 3 + j)
    for x in (.8, 1.9): box((.05, .28, .22), (x, 1.85, 1.82), BRASS(), None, .01)


def hookset(o, b, ang, rel):
    """Hook and final framing: hand and bar in front, blade in the round window of the deck, figure behind."""
    dusk(); z = .42; g = garden(z, 80, 4.4, True, .0)
    top = plate([(x, y) for x, y, q in circ(.62)[:-1]], [(x, y) for x, y, q in circ(.335)[:-1]], .045, TEAL(), None, (0, -.22, .62), .01); top.rotation_euler = (math.pi / 2, 0, 0)
    cutaway([(.665, .47), (.66, .57), (.625, .64)], TEAL(), None, (0, -.22, 0), (0, 0, math.pi), .04, 1.5, rim=TEAL())
    tube(circ(.337, .648, c=(0, -.22)), .017, BRASS(), None, 12); tube(circ(.665, .475, c=(0, -.22)), .022, CREAMY(), None, 12)
    for i in range(12): q = .26 + i * .5236; cyl(.018, .02, (.40 * math.cos(q), -.22 + .40 * math.sin(q), .648), BRASS(), None, n=6)
    for i in range(12): q = i * .5236; box((.13, .02, .02), (.53 * math.cos(q), -.22 + .53 * math.sin(q), .648), CREAMY(), None, .005, (0, 0, q))
    s = empty((0, -.22, 0)); bake(s, rot=lambda t: (0, 0, ang(t))); blade(s, .315, .545); cyl(.028, .07, (0, 0, .59), BRIGHT(), s, n=18)
    point((-.18, -.42, .60), 3.2, (1, .60, .24), .05); point((.24, -.05, .585), 2.6, (1, .55, .2), .05)
    for x in (-.74, .74):
        for y in (-.72, .32): cyl(.17, .12, (x, y, z + .17), BLACK(), None, (0, math.pi / 2, 0), 32); cyl(.10, .14, (x, y, z + .17), CREAMY(), None, (0, math.pi / 2, 0), 24); cyl(.035, .17, (x, y, z + .17), BRASS(), None, (0, math.pi / 2, 0), 12); box((.20, .07, .05), (x * .82, y * .8, .56), STEEL(), None, .01)
    # engine pod with the same flywheel and red brake, at the side of the window
    cyl(.17, .46, (-.72, -.10, .62), STEEL(), None, n=32); [cyl(.20, .014, (-.72, -.10, .50 + i * .055), BRIGHT(), None, n=32) for i in range(5)]
    pod = empty((-.72, -.10, .30), None, (0, 0, -math.pi / 2)); pod.scale = (.5, .5, .5)
    sp = empty((0, 0, 0), pod); bake(sp, rot=lambda t: (0, 0, ang(t))); flywheel(sp); brake(pod, rel, (1.02, .46, 1.12))
    way = [(.34, .05, .62), (.32, .30, .68), (-.10, .36, .70), (-.42, .20, .78), (-.46, -.25, .86), (-.49, -.61, .86)]
    tube(way, .024, SLEEVE(), None, 12); tube(way, .010, BRASS(), None, 8)
    h = empty((0, 0, 1.0)); bake(h, loc=lambda t: (0, .0015 * math.sin(t * 95) * clamp(abs(ang(t + .04) - ang(t))), 1.0 + .003 * math.sin(t * 120) * clamp(abs(ang(t + .04) - ang(t)))))
    grip(h, o, b, (0, .62), .95, ((-.50, .14, -.37), (.50, .14, -.37)))
    f = person((.31, 1.25, .20), yaw=0, **HERO); f.root.scale = (2, 2, 2)
    for k in ("L", "R"): f.arm[k].scale = (.001, .001, .001)
    C = mat("vinyl", HERO["coat"], .5)
    for x0, x1 in ((-.15, 0), (.77, .62)): ball(.15, (x0, 1.22, 1.98), C, None, n=22); tube([(x0, 1.22, 1.98), ((x0 * 1.5 + x1) / 2.5, .95, 1.50), (x1, .60, 1.27), (x1, .33, 1.16)], .112, C, None, 24)
    three_lights((0, -.1, 1.0), 1.75, 1.3); area((.9, .75, 1.75), (0, -.05, 1.0), 16, (1, .62, .28), .4); area((-1.3, -1.6, 1.6), (0, -.1, .8), 26, (1, .86, .68), .7)
    area((-2.2, -2.6, 3.4), (.3, 1.1, 2.1), 130, (1, .82, .62), 1.2); area((0, 1.2, 5.2), (0, 4.4, .8), 260, (.55, .78, 1), 2.5)
    return dict(garden=g, figure=f, way=way)


# ---------------------------------------------------------------- figure helpers
def legs(f, fn):
    """fn(t) -> hip angle of the left and right leg; negative swings forward. Shoes stay on the leg ends."""
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            x = o.location[0]; i = 0 if x < 0 else 1
            if o.location[2] > .4: bake(o, rot=lambda t, i=i: (fn(t)[i], 0, 0))
            else: bake(o, loc=lambda t, x=x, i=i: (x, .43 * math.sin(fn(t)[i]) - .05, .5 - .43 * math.cos(fn(t)[i])))

def drop(a): return -.43 * (1 - math.cos(a))


# ================================================================ SHOTS
def shot_hook(D, E):
    r, h = E["release"], E["halt"]
    o = lambda t: OPEN0 + (1 - OPEN0) * smooth(0, r + .14, t)
    b = lambda t: smooth(r - .06, r + .10, t) + ring(t - r - .10, .22, 5, 6)
    hookset(o, b, turn(26, r + .06, h, .35), lambda t: 1 - smooth(r, r + .12, t))
    dust((0, -.35, .95), (.5, .4, .5), 22, col=(1, .75, .45), size=.004)
    l = point((.05, -.55, .70), 0, (1, .72, .38), .08); bake_energy(l, lambda t: 1.0 + 3.5 * smooth(h - .25, h + .15, t))
    k = lambda t: smooth(.5, D + .4, t)
    camera(lambda t: vlerp(HOOK_LOC, (.20, -1.52, 1.92), k(t)), lambda t: vlerp(HOOK_AIM, (0, -.17, .72), k(t)), 45, 7., lambda t: vlerp((0, -.13, .92), (0, -.2, .68), smooth(.5, 1.6, t)), shake=.002, kick=lambda t: .010 * math.exp(-7 * (t - r)) if t >= r else 0)

def shot_clear(D, E):
    w, n = E["walk"], E["kneel"]; dusk(); garden(0, 90, 3.0, True, .95)
    for i in range(7): lathe([(.24, 0), (.25, .02), (.22, .035)], mat("concrete", (.52, .42, .30), .8, scale=4), None, (1.05 + .10 * math.sin(i * 2.), -1.3 + i * .55, 0), scale=(1.15, .85, 1), n=20)
    p = empty((0, 0, 0), None, (0, 0, .25)); p.scale = (.5, .5, .5)
    tc = w + .10
    mower(p, turn(26, tc, n + .15, .5), lambda t: 1 - smooth(w - .06, tc, t), lambda t: smooth(w - .14, w, t) + ring(t - w, .2, 5, 6), -.05)
    sparks((.27, -.10, .57), tc, tc + .35, 14, direction=(.4, -1, .3), speed=1.0, spread=.25, size=.004)
    f = person((-.29, 1.14, 0), yaw=.25, **HERO)
    path = [(-.29, 1.14, 0), (-.62, 1.05, 0), (-.92, .72, 0), (-1.02, .25, 0), (-.93, -.28, 0)]
    go = lambda t: smooth(w, n + .10, t); cr = lambda t: smooth(n - .05, n + .60, t); amp = lambda t: smooth(w, w + .15, t) * (1 - smooth(n - .12, n + .08, t))
    hip = lambda t: -.95 * cr(t)
    def where(t):
        q = along(path, go(t)); return (q[0], q[1], drop(hip(t)) + .05 * abs(math.sin(t * 13)) * amp(t))
    bake(f.root, loc=where, rot=lambda t: (0, .06 * math.sin(t * 13) * amp(t), keys(t, [(w - .05, .25), (w + .25, -.85), (w + .70, 0.), (n + .15, 1.25)])))
    legs(f, lambda t: (hip(t) + .65 * math.sin(t * 13) * amp(t), hip(t) - .65 * math.sin(t * 13) * amp(t)))
    bake(f.body, rot=lambda t: (.08 * amp(t) + .52 * cr(t), 0, 0)); bake(f.head, rot=lambda t: (-.18 * cr(t), 0, -.35 * cr(t)))
    free = lambda t: smooth(w - .2, w + .05, t)
    f.arms(lambda t: {"L": (lerp(-1.15, .6 * math.sin(t * 13) * amp(t), free(t)) - 1.42 * cr(t), .12), "R": (lerp(-1.15, -.6 * math.sin(t * 13) * amp(t), free(t)) - .75 * cr(t), .16)})
    f.blink([.9, 2.1]); f.brow(lambda t: (.012 * cr(t), 0))
    for i in range(6): tuft(None, (-.40 + .035 * (i % 3), -.36 + .05 * (i // 3), 0), .26 + .02 * i, 50 + i, (.28, .50, .10), .07)
    three_lights((-.2, .1, .5), 1.9, 1.5); area((-1.0, -1.7, 1.2), (-.45, -.32, .15), 34, (1, .62, .26), .4); area((.8, -1.6, 1.5), (0, -.1, .4), 34, (1, .85, .65), .6); area((0, 1.0, 5), (0, 1.5, 0), 190, (.5, .72, 1), 3)
    dust((-.2, -.3, .7), (1.0, .8, .6), 26, col=(1, .72, .4), size=.006)
    k = lambda t: smooth(0, D + .2, t)
    camera(lambda t: vlerp((.62, -2.15, 2.65), (.30, -2.35, 1.90), k(t)), lambda t: vlerp((-.16, .42, .50), (-.42, -.10, .30), smooth(.2, D, t)), 45, 5.6, lambda t: vlerp((-.1, .4, .6), (-.5, -.3, .4), k(t)), shake=.004)

def shot_snap(D, E):
    a, c, s = E["clamp"], E["contact"], E["still"]; workshop()
    rel = lambda t: 1 + .05 * math.sin(t * 55) * smooth(0, a, t) * (1 - smooth(a, a + .1, t)) - .50 * smooth(a, a + .28, t) - .16 * smooth(a + .28, c - .2, t) - .34 * smooth(c - .20, c, t)
    engine(empty((0, 0, 0)), turn(26, c, s, .30), rel, 0., blocks=True)
    way = [(.80, .62, 1.12), (.82, .95, 1.14), (.95, 1.4, 1.5), (1.1, 1.95, 2.3)]; tube(way, .032, SLEEVE(), None, 12); tube(way, .014, BRASS(), None, 8)
    sparks((.32, -.33, 1.15), c, c + .75, 46, direction=(-.6, -.7, .45), speed=1.3, spread=.30, size=.005)
    l = point((.42, -.62, 1.30), 0, (1, .50, .16), .06); bake_energy(l, lambda t: 1.5 + (13 * math.exp(-3.2 * (t - c)) if t >= c else 0))
    three_lights((.1, 0, .8), 1.7, 1.2); area((-1.3, -2.0, .75), (0, 0, .28), 42, (1, .80, .55), .7); area((1.6, -1.8, 2.2), (.5, -.2, 1.1), 40, (1, .92, .82), .6); area((0, .4, 3.4), (0, 2.2, 1.6), 130, (1, .80, .55), 2)
    dust((.1, -.8, .9), (.9, .5, .8), 26, size=.005)
    k = lambda t: smooth(c + .10, s + .15, t); q = lambda t: smooth(0, c, t)
    camera(lambda t: vlerp(vlerp((1.02, -1.62, 1.92), (.70, -1.50, 1.72), q(t)), (.34 - .03 * t, -2.92, 1.12), k(t)), lambda t: vlerp(vlerp((.50, -.20, 1.05), (.40, -.27, 1.06), q(t)), (.13, 0, .60 - .008 * t), k(t)), 45, 5., lambda t: vlerp((.40, -.35, 1.14), (0, -.2, .5), k(t)), shake=.004, kick=lambda t: .022 * math.exp(-7 * (t - c)) if t >= c else 0)

def shot_spark(D, E):
    g, e = E["ground"], E["quit"]; machine_room()
    rel = lambda t: 1 - .35 * smooth(.15, .60, t) - .65 * smooth(g - .28, g, t); p = empty((0, 0, 0))
    engine(p, turn(22, g + .05, D + .25, .4), rel, -2.3, blocks=True)
    for q in (-70, -20): box((.22, .16, .12), (.72 * math.cos(math.radians(q)), .72 * math.sin(math.radians(q)), .06), WOODD(), None, .012, (0, 0, math.radians(q + 90)))
    # ignition coil with laminated core
    [box((.24, .022, .16), (-.32, -.47 - i * .025, 1.12), STEEL() if i % 2 else DARK(), None, .003, (0, 0, -.62)) for i in range(5)]
    cyl(.085, .13, (-.34, -.55, 1.17), CREAMY(), None, n=28); cyl(.09, .02, (-.34, -.55, 1.245), BRASS(), None, n=28); cyl(.028, .58, (-.32, -.52, .78), STEEL(), None, n=14)
    # spark plug in a chamber sliced open towards us
    X, Y = .12, -.66
    cutaway([(.17, .49), (.17, .78), (.15, .81)], STEEL(), None, (X, Y, 0), wall=.045, open_=160)
    for i in range(4): cutaway([(.215, .53 + i * .065), (.215, .55 + i * .065)], BRIGHT(), None, (X, Y, 0), wall=.05, open_=160, rim=BRIGHT())
    cyl(.055, .14, (X, Y, .75), BRIGHT(), None, n=24); [cyl(.063, .012, (X, Y, .695 + i * .025), STEEL(), None, n=24) for i in range(5)]
    lathe([(.095, 0), (.095, .06)], BRASS(), None, (X, Y, .82), n=6, sharp=True); lathe([(.065, .88), (.070, .92), (.052, .95), (.062, .98), (.045, 1.01), (.050, 1.04), (.034, 1.07)], mat("vinyl", (.88, .82, .70), .25), None, (X, Y, 0), n=28)
    cyl(.028, .07, (X, Y, 1.10), BRASS(), None, n=16); cyl(.014, .06, (X, Y, .665), BRASS(), None, n=12); tube([(X + .05, Y, .70), (X + .055, Y, .60), (X + .03, Y, .585), (X - .02, Y, .585)], .011, BRIGHT(), None, 8)
    # brass contact, bracket and wires
    cyl(.024, .56, (.70, -.20, .77), DARK(), None, n=14); cyl(.045, .03, (.70, -.20, .51), BRASS(), None, n=6)
    flat(bar((.70, -.20), (.80, -.155), .06), .03, BRASS(), None, (0, 0, 1.05)); box((.11, .014, .12), (.807, -.143, 1.11), BRASS(), None, .004, (0, 0, -.6435)); ball(.020, (.815, -.133, 1.12), BRASS(), None, n=14)
    J = (-.06, -.74, 1.30); a = [(-.34, -.55, 1.26), (-.24, -.66, 1.33), J]; b = [J, (.06, -.72, 1.26), (X, Y, 1.13)]; c = [J, (.18, -.86, 1.22), (.45, -.78, 1.02), (.66, -.50, .98), (.72, -.24, 1.04), (.80, -.155, 1.06)]; d = [(.80, -.155, 1.06), (.70, -.20, .95), (.70, -.20, .53), (.52, -.24, .52), (.36, -.14, .60), (.30, -.12, .78)]
    for w in (a, b, c): tube(w, .024, SLEEVE(), None, 12); tube(w, .009, BRASS(), None, 8)
    ball(.036, J, BRASS(), None, n=18)
    gr = lambda t: smooth(g - .02, g + .12, t); live = lambda t: 1 - smooth(e - .25, e + .15, t); G = GLOW()
    flow(a, live, G, 5, 1.7, .026); flow(b, lambda t: 1 - gr(t), G, 4, 2.4, .026); flow(c, lambda t: gr(t) * live(t), G, 9, .95, .027); flow(d, lambda t: gr(t) * live(t), G, 9, .95, .024)
    pulse = lambda t: max(0, math.sin(t * 38)) ** 2 * (1 - .72 * smooth(g, g + .5, t)) * (1 - smooth(e - .3, e, t))
    fl = ball(.036, (X, Y - .01, .622), mat("emit", (1, .82, .50), emit=14.), None, (1.3, 1, 1), n=14); fl.visible_shadow = False; bake(fl, scale=lambda t: (max(.001, 1.5 * pulse(t)), max(.001, pulse(t)), max(.001, pulse(t))))
    l = point((X, Y - .06, .62), 0, (1, .65, .28), .03); bake_energy(l, lambda t: 5 * pulse(t))
    l2 = point((.90, -.34, 1.16), 0, (1, .55, .18), .04); bake_energy(l2, lambda t: 4.5 * gr(t) * live(t)); sparks((.815, -.14, 1.12), g, g + .16, 16, direction=(.2, -1, .4), speed=.8, spread=.25, size=.004)
    l3 = point((.42, -.36, .74), 0, (1, .55, .18), .05); bake_energy(l3, lambda t: 5 * smooth(g + .4, g + .9, t) * live(t))
    plume((X, Y - .02, .66), .12, .40, 10, lambda t: .8 * smooth(e, e + .3, t), "steam", .8, 3)
    three_lights((.35, -.4, .9), 1.35, .9); area((-.9, -2.4, 1.1), (.2, -.5, .8), 30, (1, .88, .70), .6); area((1.7, -1.5, 2.0), (.6, -.2, 1.1), 28, (1, .90, .78), .5); area((0, .6, 3.0), (0, 2, 1.4), 90, (.45, .80, .95), 2)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((1.32, -2.42, 1.98), (.18, -2.52, 1.52), k(t)), lambda t: vlerp((.44, -.40, .90), (.27, -.45, .80), k(t)), 45, 5.6, lambda t: vlerp((.6, -.35, 1.1), (.2, -.62, .85), smooth(g, e, t)), shake=.004)

def shot_pull(D, E):
    q, u = E["squeeze"], E["lift"]; world((.42, .62, .82), .85, (.12, .34, .66)); garden(0, 60, 3.2, False, 1.0, True)
    shut = lambda t: .48 * smooth(q, q + .55, t) + .06 * smooth(q + .55, u - .1, t) + .46 * smooth(u - .10, u + .55, t)
    rel = lambda t: clamp((shut(t) - .54) / .46) + .025 * math.sin(t * 50) * smooth(u + .5, u + .7, t); op = lambda t: 1 - shut(t)
    engine(empty((0, 0, 0)), turn(26, .0, .06, .55) if D < 0 else (lambda t: .55 + 9 * max(0, t - u - .35) ** 2), rel, 0., blocks=True)
    h = empty((.42, 1.0, 2.05)); grip(h, op, op, (0,), .62, ((-.87, -.40, -1.54), (.03, -.40, -1.54)))
    tube([(.42, 1.33, 2.21), (.46, 1.65, 2.42), (.70, 2.1, 3.0), (.95, 2.5, 3.9)], .118, mat("vinyl", HERO["coat"], .5), None, 24)
    for x in (-.45, .45): box((.13, .15, .10), (x, .60, .53), DARK(), None, .015)
    way = [(.76, 1.05, 1.66), (.82, 1.00, 1.42), (.84, .86, 1.20), (.80, .62, 1.12)]
    tube(way, .046, SLEEVE(), None, 16); tube(way, .015, BRIGHT(), None, 10)
    for i in range(9):
        o = ball(.031, way[0], BRASS(), None, n=14); bake(o, loc=lambda t, i=i: along(way, .97 - i * .095 - .19 * shut(t)))
    for z, y in ((1.54, 1.03), (1.30, .93)): box((.13, .05, .035), (.80, y + .05, z), DARK(), None, .008)
    l = point((.55, -.62, 1.25), 0, (1, .72, .42), .08); bake_energy(l, lambda t: 1.5 + 6 * smooth(u, u + .4, t))
    three_lights((.35, .2, 1.3), 2.1, 1.4); area((-.9, -1.6, 3.2), (.42, 1.0, 2.05), 75, (1, .90, .76), .8); area((1.9, -1.8, 1.9), (.6, 0, 1.1), 45, (1, .93, .82), .6); area((-1.2, -2.0, .8), (0, 0, .3), 30, (1, .84, .62), .6); area((0, 1.2, 5), (0, 3.4, .8), 200, (.85, .92, 1), 2.5)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((1.50, -2.75, 2.55), (.72, -2.95, 2.25), k(t)), lambda t: vlerp((.36, .32, 1.36), (.30, .25, 1.20), k(t)), 45, 7., lambda t: vlerp((.45, .8, 1.9), (.45, -.1, 1.2), smooth(.6, u, t)), shake=.004)

def shot_careful(D, E):
    c, v = E["crouch"], E["reveal"]; dusk(); garden(0, 85, 3.4, True, 1.0); yaw, s = .45, .55
    p = empty((-.22, .25, 0), None, (0, 0, yaw)); p.scale = (s, s, s)
    mower(p, lambda t: .75, lambda t: 0., lambda t: 1 + .05 * math.sin(t * 2.2), -yaw, door=v)
    # path of the hidden blade
    e = empty((0, 0, .22), p); grow = lambda t: smooth(v + .10, v + .75, t); bake(e, scale=lambda t: (max(.001, grow(t)), max(.001, grow(t)), 1), rot=lambda t: (0, 0, .8 * t))
    tube(circ(.62), .013, mat("emit", (1, .58, .18), emit=4.), e, 10)
    for i in range(14): w = i * .4488; ball(.024, (.62 * math.cos(w), .62 * math.sin(w), 0), GLOW(), e, n=10)
    l = point((0, -.35, .33), 0, (1, .60, .24), .08, p); bake_energy(l, lambda t: 5.5 * grow(t))
    f = person((.80, .0, 0), yaw=-1.2, coat=(.10, .36, .46), pants=(.20, .13, .08), shirt=(.80, .70, .50), hair=(.16, .07, .03), style="bun")
    cr = lambda t: smooth(c - .10, c + .75, t); hip = lambda t: -.95 * cr(t); back = lambda t: smooth(v + .75, v + 1.45, t)
    tug = lambda t: (math.sin((t - 1.9) * 5.2) if 1.9 < t < v + .2 else 0.) * smooth(1.9, 2.2, t) * (1 - smooth(v - .1, v + .2, t))
    bake(f.root, loc=lambda t: (lerp(.98, .80, smooth(0, c + .1, t)), -.03, drop(hip(t)) + .025 * abs(math.sin(t * 9)) * (1 - cr(t))), rot=lambda t: (0, 0, -1.2 + .05 * tug(t)))
    legs(f, lambda t: (hip(t) + .3 * math.sin(t * 9) * (1 - cr(t)), hip(t) - .3 * math.sin(t * 9) * (1 - cr(t))))
    bake(f.body, rot=lambda t: (.52 * cr(t) - .07 * tug(t) - .20 * back(t), 0, 0)); bake(f.head, rot=lambda t: (-.22 * cr(t) + .16 * smooth(v, v + .5, t), 0, .42 * cr(t) - .30 * smooth(v, v + .4, t) + .04 * math.sin(t * 2.4)))
    f.arms(lambda t: {"R": (-1.42 * cr(t) + .13 * tug(t) + .30 * back(t), .10), "L": (-.75 * cr(t) + .1 * math.sin(t * 3), .22)})
    f.blink([1.6, 3.2, 4.5, 5.8], lambda t: 1 + .22 * smooth(v + .3, v + .6, t)); f.brow(lambda t: (.035 * smooth(v + .2, v + .6, t), .22 * smooth(v + .4, v + .9, t)))
    g = empty((.27, -.16, 0)); bake(g, rot=lambda t: (0, .13 * tug(t), 0))
    for i in range(9): tuft(g, (-.05 + .045 * (i % 3), -.05 + .05 * (i // 3), 0), .27 + .02 * (i % 4), 70 + i, (.30, .52, .10) if i % 2 else (.20, .42, .09), .07)
    for i in range(16):                                                       # clippings loosened by each tug
        rnd = random.Random(i); t0, vx, vy = 2.0 + (i % 3) * .60 + rnd.uniform(0, .15), rnd.uniform(-.2, .5), rnd.uniform(-.6, -.1)
        o = box((.05, .012, .006), (.27, -.16, .3), mat("vinyl", (.30, .52, .10), .6), None, 0)
        bake(o, loc=lambda t, t0=t0, vx=vx, vy=vy: (.27 + vx * clamp(t - t0, 0, .6), -.16 + vy * clamp(t - t0, 0, .6), max(.012, .30 + .7 * max(0, t - t0) - 2.4 * max(0, t - t0) ** 2)), rot=lambda t, i=i, t0=t0: (i + 7 * clamp(t - t0, 0, .6), 5 * clamp(t - t0, 0, .6), i), scale=lambda t, t0=t0: (1, 1, 1) if t >= t0 else (.001, .001, .001))
    three_lights((.1, 0, .55), 1.8, 1.4); area((.5, -1.8, 1.0), (.25, -.1, .2), 26, (1, .68, .34), .5); area((-1.2, -2.0, 1.8), (-.2, .2, .5), 45, (1, .84, .62), .7); area((0, 1.2, 5), (0, 2.6, .3), 210, (.52, .74, 1), 2.8)
    dust((.1, -.4, .7), (.9, .6, .6), 26, col=(1, .72, .4), size=.005)
    k1, k2 = lambda t: smooth(0, v, t), lambda t: smooth(v - .15, D + .3, t)
    camera(lambda t: vlerp(vlerp((.75, -3.35, 1.45), (.40, -3.20, 1.30), k1(t)), (-.10, -2.35, 1.38), k2(t)), lambda t: vlerp(vlerp((.22, .10, .60), (.18, .06, .46), k1(t)), (.10, .04, .30), k2(t)), 45, 5.6, lambda t: vlerp((.4, -.1, .6), (.15, -.05, .25), k2(t)), shake=.004)

def dial(loc, gone, r=.45):
    """Three-segment amber dial facing the camera; gone(t) = emptied share of the ring."""
    e = empty(loc); disc(r, .10, TEAL(), e); disc(r * .90, .02, mat("paint", (.02, .07, .08), .5), e, (0, -.055, 0))
    tube([(r * math.cos(i * .1309), -.05, r * math.sin(i * .1309)) for i in range(49)], .030, BRASS(), e, 14)
    M = mat("emit", (1, .52, .13), emit=2.4)
    for i in range(27):
        s, j = i // 9, i % 9; a0 = s * 2.0944 + .07 + j * .2172; a1 = a0 + .195
        pts = [(q * math.sin(a), q * math.cos(a)) for q, a in ((r * .42, a1), (r * .82, a1), (r * .82, (a0 + a1) / 2), (r * .82, a0), (r * .42, a0))]
        o = prism(list(reversed(pts)), .035, M, e, (0, -.08, 0), bevel=0); th = (i + 1) / 27
        bake(o, scale=lambda t, th=th: (lambda k: (k, max(.001, k), k))(max(.001, 1 - smooth(th - .035, th, gone(t)))))
    for s in range(3): a = s * 2.0944; box((.022, .05, r * .50), (r * .62 * math.sin(a), -.085, r * .62 * math.cos(a)), CREAMY(), e, .005, (0, a, 0))
    h = empty((0, -.12, 0), e); bake(h, rot=lambda t: (0, 6.28319 * gone(t), 0)); prism([(-.022, -.07), (.022, -.07), (.010, r * .80), (-.010, r * .80)], .018, CREAMY(), h); cyl(.05, .05, (0, -.13, 0), BRASS(), e, (math.pi / 2, 0, 0), 20)
    cyl(.035, loc[2] - r, (0, .02, -r - (loc[2] - r) / 2), BRASS(), e, n=18); cyl(.20, .05, (0, .02, -loc[2] + .025), DARK(), e, n=32)
    return e

def shot_rule(D, E):
    r = E["rest"]; tiled_room(); t0 = .15
    engine(empty((.12, 0, 0)), turn(26, t0 + .18, r, .25), lambda t: 1 - smooth(t0, t0 + .18, t), 0., blocks=True)
    way = [(.92, .62, 1.12), (.94, .90, 1.16), (1.0, 1.3, 1.5), (1.05, 1.9, 2.4)]; tube(way, .032, SLEEVE(), None, 12); tube(way, .014, BRASS(), None, 8)
    dial((-.42, .82, 1.93), lambda t: clamp((min(t, r) - t0) / 3.0))
    l = point((-.42, .45, 1.93), 0, (1, .58, .2), .15); bake_energy(l, lambda t: 6 * (1 - clamp((min(t, r) - t0) / 3.0)) + 1.5)
    sparks((.44, -.33, 1.15), t0 + .18, t0 + 1.0, 30, direction=(-.6, -.7, .4), speed=1.0, spread=.25, size=.004)
    l2 = point((0, -.75, .42), 0, (1, .75, .42), .1); bake_energy(l2, lambda t: 2 + 7 * smooth(r - .2, r + .2, t))
    three_lights((.1, 0, 1.0), 1.7, 1.4); area((-1.4, -2.2, .7), (.1, 0, .25), 36, (1, .84, .60), .7); area((1.9, -1.8, 2.1), (.6, -.1, 1.1), 36, (1, .94, .85), .6)
    dust((.1, -.8, 1.0), (.9, .4, .9), 20, col=(1, .85, .6), size=.005); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.75, -3.25, 1.75), (-.18, -3.05, 1.35), k(t)), lambda t: vlerp((.13, .1, .96), (.12, .1, .88), k(t)), 45, 7., lambda t: vlerp((.1, 0, 1.2), (.1, -.2, .7), k(t)), shake=.004)

def shot_close(D, E):
    y, lo = E["ready"], E["loosen"]
    o = lambda t: OPEN0 * smooth(lo, D - .05, t)
    S = hookset(o, lambda t: 0., lambda t: 26 * (t - D) + .35 - 26 * (.34 + .83), lambda t: 1 + .035 * math.sin(t * 48) * (1 - .6 * smooth(lo, D, t)))
    bake(S["garden"], loc=lambda t: (0, -.55 * (D - t) + .18 * math.exp(-3 * max(0, D - t)) - .18, 0))
    f = S["figure"]; bake(f.head, rot=lambda t: (.14 + .035 * math.sin(t * 7), .03 * math.sin(t * 3.5), .10 * math.sin(t * 1.8))); f.blink([.8, 2.0]); f.brow(lambda t: (.008 * math.sin(t * 3), 0))
    # amber line running down the cable to the waiting red arm
    flow(S["way"], lambda t: smooth(.1, .4, t) * (1 - smooth(lo + .1, lo + .7, t)), GLOW(), 14, .55, .020)
    l = point((-.80, -.95, 1.15), 0, (1, .72, .42), .08); bake_energy(l, lambda t: 6 * smooth(.3, y, t) * (1 - smooth(lo, D - .4, t)))
    dust((0, -.35, .95), (.5, .4, .5), 22, col=(1, .75, .45), size=.004)
    k1, k2 = lambda t: smooth(0, y + .3, t), lambda t: smooth(y - .35, D, t)
    camera(lambda t: vlerp(vlerp((-1.25, -3.45, 2.20), (-1.05, -2.75, 1.95), k1(t)), HOOK_LOC, k2(t)), lambda t: vlerp(vlerp((.08, .35, 1.42), (-.12, .15, 1.15), k1(t)), HOOK_AIM, k2(t)), 45, 7., lambda t: vlerp((0, 0, 1.1), (0, -.13, .92), k2(t)), shake=.002)
