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
    b = lambda t: smooth(r - .06, r + .10, t) + ring(t - r - .10, .16, 5, 6)
    hookset_v3(o, b, turn(26, r + .06, h, -.12), lambda t: 1 - smooth(r, r + .12, t), pace(r + .06, h), lambda t: 1 + .5 * smooth(r - .05, r + .12, t), lambda t: smooth(r - .05, r + .20, t))
    sparks((.20, -.21, .69), r + .10, r + .55, 18, direction=(-.4, -1, .3), speed=.9, spread=.22, size=.004)
    dust((0, -.45, .8), (.5, .3, .5), 20, col=(1, .75, .45), size=.004)
    l = point((.05, -.70, .42), 0, (1, .72, .38), .08); bake_energy(l, lambda t: 1.0 + 4.0 * smooth(h - .25, h + .15, t))
    # the camera recoils with the opening hands so that they stay whole in the frame, then drifts
    P, A = loop_view(); k1, k2 = lambda t: smooth(0, r + .16, t), lambda t: smooth(r + .2, D + .4, t)
    camera(lambda t: vlerp(vlerp(P, (0, -2.50, 1.92), k1(t)), (.20, -2.42, 1.85), k2(t)), lambda t: vlerp(vlerp(A, (0, 0, .62), k1(t)), (0, 0, .605), k2(t)), 45, 7., lambda t: vlerp((0, 0, 1.05), (0, -.18, .40), smooth(.7, 1.8, t)), shake=.002, kick=lambda t: .010 * math.exp(-7 * (t - r)) if t >= r else 0)

def shot_clear(D, E):
    w, n = E["walk"], E["kneel"]; dusk(); garden(0, 90, 3.0, True, .95)
    for i in range(7): lathe([(.24, 0), (.25, .02), (.22, .035)], mat("concrete", (.52, .42, .30), .8, scale=4), None, (1.45 + .10 * math.sin(i * 2.), -1.3 + i * .55, 0), scale=(1.15, .85, 1), n=20)
    cx, cy, yaw0 = .25, .10, -.5
    p = empty((cx, cy, 0), None, (0, 0, yaw0)); p.scale = (.5, .5, .5); tc = w + .10
    mower_v2(p, turn(26, tc, n + .15, .40), lambda t: 1 - smooth(w - .06, tc, t), lambda t: smooth(w - .14, w, t) + ring(t - w, .2, 5, 6), -yaw0, -1., pace(tc, n + .15))
    sparks((.31, -.13, .58), tc, tc + .35, 16, direction=(.3, -1, .3), speed=1.0, spread=.25, size=.004)
    # round the handle, down the left side, then on one knee at the front edge of the deck
    f = person((.80, 1.10, 0), yaw=yaw0, **HERO)
    path = [(.796, 1.10, 0), (.40, 1.25, 0), (-.25, 1.05, 0), (-.70, .60, 0), (-.70, .25, 0), (-.462, .066, 0)]
    go = lambda t: smooth(w - .04, n + .36, t); cr = lambda t: smooth(n + .02, n + .62, t)
    gait = lambda t: smooth(w, w + .15, t) * (1 - smooth(n + .05, n + .32, t))
    turnto = lambda t: keys(t, [(w - .06, yaw0), (w + .18, -1.8), (w + .50, -1.45), (w + .80, -.85), (w + 1.0, -.2), (w + 1.34, 1.2)])
    kneel(f, "L", lambda t: along(path, go(t)), turnto, cr, gait, lambda t: .5 * math.sin((t - n) * 7) * smooth(n + .65, n + .85, t), lambda t: 1 - smooth(w - .20, w + .05, t))
    bake(f.head, rot=lambda t: (-.48 * cr(t), 0, -.22 * cr(t)))
    f.blink([.9, 2.1]); f.brow(lambda t: (.012 * cr(t), 0))
    for i in range(10): tuft(None, (-.05 + .034 * (i % 4), -.41 + .05 * (i // 4), 0), .25 + .02 * (i % 4), 50 + i, (.30, .52, .10) if i % 2 else (.20, .42, .09), .06)
    three_lights((0, .1, .5), 1.9, 1.5); area((.9, -1.9, 1.5), (.25, 0, .4), 36, (1, .87, .68), .6); area((0, 1.0, 5), (0, 1.5, 0), 190, (.5, .72, 1), 3)
    # warm spot on the hand and the shoe
    l = area((-.45, -1.45, .75), (-.06, -.30, .14), 0, (1, .58, .20), .3); bake_energy(l, lambda t: 5 + 27 * smooth(n, n + .6, t))
    dust((0, -.3, .7), (1.0, .6, .6), 26, col=(1, .72, .4), size=.006)
    k = lambda t: smooth(.1, D + .1, t)
    camera(lambda t: vlerp((.62, -2.60, 2.75), (-.06, -3.20, 1.78), k(t)), lambda t: vlerp((.36, .48, .55), (-.05, -.02, .42), smooth(.2, D - .3, t)), 45, 6.5, lambda t: vlerp((.4, .5, .7), (-.05, -.25, .35), k(t)), shake=.004)

def shot_snap(D, E):
    a, c, s = E["clamp"], E["contact"], E["still"]; workshop()
    # pad held well off the rim, spring stretched; the cable lets go at a, the spring slams the pad home at c
    wait = lambda t: 1.12 + .12 * smooth(0, a, t) - .24 * smooth(a, a + .14, t) + .14 * smooth(a + .30, c - .22, t) + .025 * math.sin(t * 50)
    rel = lambda t: wait(t) * (1 - smooth(c - .16, c, t)) + abs(ring(t - c, .10, 4, 8))
    e = engine_v2(empty((0, 0, 0)), turn(26, c, s, .30), rel, 0., blocks=True); whirl_v2(e["spin"], .60, .22, pace(c, s))
    way = [(.80, .62, 1.12), (.82, .95, 1.14), (.95, 1.4, 1.5), (1.1, 1.95, 2.3)]; tube(way, .032, SLEEVE(), None, 12); tube(way, .014, BRASS(), None, 8)
    sparks((.32, -.33, 1.15), c, c + .75, 46, direction=(-.6, -.7, .45), speed=1.3, spread=.30, size=.005)
    l = point((.42, -.62, 1.34), 0, (1, .50, .16), .06); bake_energy(l, lambda t: 1.5 + (13 * math.exp(-3.2 * (t - c)) if t >= c else 0))
    l2 = point((1.22, -.10, 1.50), 0, (1, .78, .48), .06); bake_energy(l2, lambda t: 3 + 4 * smooth(a - .2, a + .2, t) * (1 - smooth(c + .3, c + .9, t)))
    three_lights((.1, 0, .8), 1.7, 1.2); area((-1.3, -2.0, .75), (0, 0, .28), 42, (1, .80, .55), .7); area((1.8, -1.8, 2.4), (.7, -.1, 1.1), 42, (1, .92, .82), .6); area((0, .4, 3.4), (0, 2.2, 1.6), 130, (1, .80, .55), 2)
    dust((.1, -.8, .9), (.9, .4, .8), 26, size=.005)
    k = lambda t: smooth(c + .15, s + .10, t); q = lambda t: smooth(0, c, t)
    camera(lambda t: vlerp(vlerp((1.12, -1.72, 2.68), (.92, -1.62, 2.52), q(t)), (.38 - .03 * t, -3.62, 1.45), k(t)), lambda t: vlerp(vlerp((.62, -.10, .98), (.59, -.12, .98), q(t)), (.24, 0, .60 - .008 * t), k(t)), 45, 5.6, lambda t: vlerp((.60, -.25, 1.14), (.1, -.2, .6), k(t)), shake=.004, kick=lambda t: .022 * math.exp(-7 * (t - c)) if t >= c else 0)

def shot_spark(D, E):
    g, e = E["ground"], E["quit"]; machine_room()
    # the arm waits wide open, then its heel swings from the right onto the brass contact
    rel = lambda t: 1.30 - .22 * smooth(.10, .55, t) - 1.08 * smooth(g - .26, g, t) + .02 * math.sin(t * 50) * (1 - smooth(g - .3, g - .2, t))
    en = engine(empty((0, 0, 0)), turn(22, g, e + .35, .4), rel, -2.3, blocks=True)
    for q in (-70, -20): box((.22, .16, .12), (.72 * math.cos(math.radians(q)), .72 * math.sin(math.radians(q)), .06), WOODD(), None, .012, (0, 0, math.radians(q + 90)))
    flat(bar((0, 0), (.10, -.30), .075), .07, SAFE(), en["arm"]); cyl(.045, .09, (.10, -.30, 0), SAFE(), en["arm"], n=24); cyl(.018, .02, (.10, -.30, .052), BRASS(), en["arm"], n=12)
    # ignition coil with laminated core
    [box((.24, .022, .16), (-.32, -.47 - i * .025, 1.12), STEEL() if i % 2 else DARK(), None, .003, (0, 0, -.62)) for i in range(5)]
    cyl(.085, .13, (-.34, -.55, 1.17), CREAMY(), None, n=28); cyl(.09, .02, (-.34, -.55, 1.245), BRASS(), None, n=28); cyl(.028, .58, (-.32, -.52, .78), STEEL(), None, n=14)
    # spark plug in a chamber sliced open towards us
    X, Y = .18, -.67
    cutaway([(.17, .49), (.17, .78), (.15, .81)], STEEL(), None, (X, Y, 0), wall=.045, open_=160)
    for i in range(4): cutaway([(.215, .53 + i * .065), (.215, .55 + i * .065)], BRIGHT(), None, (X, Y, 0), wall=.05, open_=160, rim=BRIGHT())
    cyl(.055, .14, (X, Y, .75), BRIGHT(), None, n=24); [cyl(.063, .012, (X, Y, .695 + i * .025), STEEL(), None, n=24) for i in range(5)]
    lathe([(.095, 0), (.095, .06)], BRASS(), None, (X, Y, .82), n=6, sharp=True); lathe([(.065, .88), (.070, .92), (.052, .95), (.062, .98), (.045, 1.01), (.050, 1.04), (.034, 1.07)], mat("vinyl", (.88, .82, .70), .25), None, (X, Y, 0), n=28)
    cyl(.028, .07, (X, Y, 1.10), BRASS(), None, n=16); cyl(.014, .06, (X, Y, .665), BRASS(), None, n=12); tube([(X + .05, Y, .70), (X + .055, Y, .60), (X + .03, Y, .585), (X - .02, Y, .585)], .011, BRIGHT(), None, 8)
    # large brass contact on its own post, left of the heel
    cyl(.024, .53, (.60, -.36, .765), DARK(), None, n=14); cyl(.045, .03, (.60, -.36, .515), BRASS(), None, n=6); cyl(.040, .05, (.60, -.36, .93), CREAMY(), None, n=20)
    flat(bar((.59, -.365), (.71, -.302), .07), .03, BRASS(), None, (0, 0, 1.03))
    box((.024, .15, .19), (.705, -.305, 1.115), BRASS(), None, .006, (0, 0, .321)); ball(.032, (.716, -.301, 1.12), BRASS(), None, n=18)
    # ground strap from the arm's pivot post into the finned block
    tube([(.68, -.045, .98), (.68, -.055, .56), (.52, -.18, .55), (.36, -.17, .64)], .015, BRASS(), None, 10); cyl(.034, .03, (.36, -.17, .64), BRASS(), None, (math.pi / 2, 0, 0), 6)
    J = (0., -.76, 1.30); a = [(-.34, -.55, 1.26), (-.20, -.68, 1.36), J]; b = [J, (.10, -.74, 1.27), (X, Y, 1.13)]
    c = [J, (.30, -.86, 1.16), (.47, -.72, .98), (.55, -.52, .96), (.60, -.36, 1.02)]
    for w in (a, b, c): tube(w, .026, SLEEVE(), None, 12); tube(w, .010, BRASS(), None, 8)
    ball(.038, J, BRASS(), None, n=18)
    live = lambda t: 1 - smooth(e - .20, e + .15, t); G = mat("emit", (1, .46, .07), emit=2.6)
    path = c + [(.70, -.33, 1.06), (.71, -.325, 1.16), (.78, -.29, 1.19), (.70, -.07, 1.19), (.68, -.095, 1.10), (.68, -.065, .98), (.68, -.080, .57), (.52, -.205, .565), (.36, -.195, .64), (.32, -.13, .70)]
    s0 = sum(math.dist(p, q) for p, q in zip(c, c[1:]))
    flow(a, live, G, 4, 1.7, .029); flow(b, lambda t: 1 - smooth(g - .02, g + .10, t), G, 4, 2.4, .029)
    train(path, s0 - .03, .17, 16, 1.0, g, live, G, .033)
    # the flash: big and amber from the first frame, sputters and dies once the contact closes
    pulse = lambda t: (.45 + .55 * abs(math.cos(t * 19))) * (1 - .75 * smooth(g + .02, g + .22, t)) * (1 - smooth(g + .40, g + .62, t))
    F = (X, Y - .03, .622); sz = lambda t, u=1.: (max(.001, u * pulse(t)),) * 3
    core = ball(.050, F, mat("emit", (1, .62, .18), emit=6.), None, n=16); core.visible_shadow = False; bake(core, scale=lambda t: sz(t))
    halo = ball(.120, F, own("sparkhalo", (1, .42, .06), .34, 1.3, .5), None, n=24); halo.visible_shadow = False; bake(halo, scale=lambda t: sz(t))
    star = empty(F); bake(star, scale=lambda t: sz(t), rot=lambda t: (0, .9 * math.floor(t * 12), 0))
    for i in range(5):
        q = i * math.pi / 5; L = .16 if i % 2 else .22; o = prism([(-L, 0), (0, -.013), (L, 0), (0, .013)], .008, mat("emit", (1, .55, .12), emit=5.), star, (0, -.02, 0), (0, q, 0), 0); o.visible_shadow = False
    l = point((X, Y - .12, .64), 0, (1, .55, .18), .04); bake_energy(l, lambda t: 9 * pulse(t))
    # flash where heel and contact meet, warm glow where the current sinks into the block
    l2 = point((.76, -.46, 1.24), 0, (1, .55, .18), .04); bake_energy(l2, lambda t: 1.2 + (8 * math.exp(-4 * (t - g)) + 2.5 * live(t) if t >= g else 0))
    sparks((.745, -.31, 1.14), g, g + .22, 24, direction=(-.1, -1, .6), speed=.9, spread=.28, size=.005)
    l3 = point((.46, -.40, .72), 0, (1, .50, .14), .05); bake_energy(l3, lambda t: 6 * smooth(g + .7, g + 1.1, t) * live(t))
    plume((X, Y - .02, .66), .12, .40, 10, lambda t: .7 * smooth(e, e + .3, t), "steam", .8, 3)
    three_lights((.5, -.35, .9), 1.35, .9); area((-.7, -2.5, 1.1), (.3, -.5, .8), 26, (1, .88, .70), .6); area((1.9, -1.7, 2.1), (.75, -.25, 1.1), 30, (1, .90, .78), .5); area((0, .6, 3.0), (0, 2, 1.4), 90, (.45, .80, .95), 2)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((1.00, -2.95, 2.10), (.62, -2.80, 1.75), k(t)), lambda t: vlerp((.50, -.42, .86), (.44, -.45, .83), k(t)), 45, 6., lambda t: vlerp((.6, -.40, 1.0), (.4, -.45, .9), k(t)), shake=.004)

def shot_pull(D, E):
    q, u = E["squeeze"], E["lift"]; yard_petrol((.5, .25, 0), math.pi / 4)
    shut = lambda t: .48 * smooth(q, q + .55, t) + .06 * smooth(q + .55, u - .1, t) + .46 * smooth(u - .10, u + .55, t)
    rel = lambda t: 1.1 * clamp((shut(t) - .54) / .46) + .025 * math.sin(t * 50) * smooth(u + .5, u + .7, t); op = lambda t: 1 - shut(t)
    stop = (.95, .54, 1.12)
    engine_v2(empty((0, 0, 0)), lambda t: .55 + 9 * max(0, t - u - .35) ** 2, rel, 0., blocks=True, stop=stop)
    H = (.42, .90, 2.10); h = empty(H)
    end = grip_v2(h, op, op, (0,), .48, ((-.87, -.30, -1.59), (.03, -.30, -1.59)), .80, None, .24)
    tube([(.42, 1.23, 2.26), (.44, 1.55, 2.47), (.50, 2.0, 3.0), (.55, 2.4, 3.9)], .118, mat("vinyl", HERO["coat"], .5), None, 24)
    for x in (-.45, .45): box((.13, .15, .10), (x, .60, .53), DARK(), None, .015)
    # cable on the near side of the handle: clear sleeve, brass core, three amber markers fixed to the core
    way = [stop, (.97, .68, 1.12), (.99, .79, 1.17), (.99, .82, 1.30), (.99, .82, 1.60)]
    tube(way, .054, glassy((.62, .86, .95), .20), None, 20); tube(way, .019, BRASS(), None, 12)
    link(lambda t: tuple(a + b for a, b in zip(H, end(t))), lambda t: way[-1], .019, BRASS())
    cyl(.062, .045, (.99, .82, 1.60), BRASS(), None, n=26); cyl(.062, .045, stop, BRASS(), None, (math.pi / 2, 0, 0), 26)
    for i in range(3):
        o = ball(.046, way[0], mat("emit", (1, .46, .07), emit=2.4), None, n=18); o.visible_shadow = False; bake(o, loc=lambda t, i=i: along(way, .10 + i * .25 + .26 * shut(t)))
    # clamps that hold the sleeve on the leg
    tube([(.79, .917, 1.46), (.99, .82, 1.46)], .017, DARK(), None, 10); cyl(.061, .03, (.99, .82, 1.46), DARK(), None, n=24)
    tube([(.66, .796, 1.12), (.965, .66, 1.12)], .017, DARK(), None, 10)
    l = point((.62, -.62, 1.36), 0, (1, .66, .34), .08); bake_energy(l, lambda t: 1.0 + 4 * smooth(u, u + .4, t))
    # warm key from the left, amber rim behind handle and flywheel, very little fill
    three_lights((.5, .2, 1.4), 1.25, 1.1); area((2.7, -.7, 2.9), (.85, .7, 1.7), 42, (1, .84, .62), .6); area((-.7, 2.0, 2.9), (.45, .5, 1.6), 70, (1, .56, .22), .7); area((1.7, -2.0, .8), (0, 0, .35), 20, (1, .80, .55), .6)
    k = lambda t: smooth(.2, D, t)
    camera(lambda t: vlerp((2.70, -1.68, 2.50), (2.92, -2.12, 2.36), k(t)), lambda t: vlerp((.60, .42, 1.52), (.53, .23, 1.29), k(t)), 45, 7., lambda t: vlerp((.8, .7, 1.8), (.6, .0, 1.15), smooth(.7, u + .2, t)), shake=.004)

def shot_careful(D, E):
    c, v = E["crouch"], E["reveal"]; dusk(); garden(0, 85, 3.4, True, 1.0); yaw, s = .9, .55
    p = empty((-.22, .25, 0), None, (0, 0, yaw)); p.scale = (s, s, s)
    # the blade stands still, one tip towards hand and shoe
    mower_clear(p, lambda t: -.45 - yaw, lambda t: 0., lambda t: 1 + .05 * math.sin(t * 2.2), -yaw, v)
    # path of the blade: one thick amber ring at blade height and a thin veil over the swept circle
    e = empty((0, 0, .22), p); grow = lambda t: smooth(v + .15, v + .80, t)
    bake(e, scale=lambda t: (max(.001, grow(t) * (1 + .012 * math.sin(t * 5))), max(.001, grow(t) * (1 + .012 * math.sin(t * 5))), max(.001, grow(t))), rot=lambda t: (0, 0, 1.6 * t))
    rg = tube(circ(.645, 0, 72), .040, mat("emit", (1, .42, .05), emit=1.5), e, 14); rg.visible_shadow = False
    veil = flat(arcpts(.62, 0, 2 * math.pi * 47 / 48, 47), .004, own("sweptveil", (1, .48, .10), .20, .55, .5), e, (0, 0, -.035), 0); veil.visible_shadow = False
    for i in range(3): w = i * 2.0944; o = ball(.062, (.645 * math.cos(w), .645 * math.sin(w), 0), GLOW(), e, n=16); o.visible_shadow = False
    l = point((-.12, .02, .19), 0, (1, .60, .24), .06); bake_energy(l, lambda t: 3.0 * grow(t))
    l2 = area((-.30, -.85, 1.05), (-.10, .18, .12), 0, (1, .92, .80), .3); bake_energy(l2, lambda t: 12 * grow(t))
    # the figure stays down, hand closed round the grass just outside the ring
    f = person((.80, .357, 0), yaw=-1.2, coat=(.10, .36, .46), pants=(.20, .13, .08), shirt=(.80, .70, .50), hair=(.16, .07, .03), style="bun")
    cr = lambda t: smooth(c - .10, c + .75, t)
    tug = lambda t: (math.sin((t - 1.9) * 5.2) if 1.9 < t < v + .2 else 0.) * smooth(1.9, 2.2, t) * (1 - smooth(v - .1, v + .2, t))
    kneel(f, "R", lambda t: (lerp(.80, .642, smooth(0, c + .1, t)), .357, 0), lambda t: -1.2 + .04 * tug(t), cr, lambda t: .5 * (1 - smooth(c - .25, c + .1, t)), tug)
    bake(f.head, rot=lambda t: (-.52 * cr(t) + .14 * smooth(v + .2, v + .8, t), 0, .30 * cr(t) - .22 * smooth(v + .1, v + .6, t) + .04 * math.sin(t * 2.4)))
    f.blink([1.6, 3.2, 4.5, 5.8], lambda t: 1 + .22 * smooth(v + .3, v + .6, t)); f.brow(lambda t: (.035 * smooth(v + .2, v + .6, t), .22 * smooth(v + .4, v + .9, t)))
    gx, gy = .18, -.064
    g = empty((gx, gy, 0)); bake(g, rot=lambda t: (0, .13 * tug(t), 0))
    for i in range(10): tuft(g, (-.04 + .034 * (i % 4), -.05 + .045 * (i // 4), 0), .26 + .02 * (i % 4), 70 + i, (.30, .52, .10) if i % 2 else (.20, .42, .09), .06)
    for i in range(16):                                                       # clippings loosened by each tug
        rnd = random.Random(i); t0, vx, vy = 2.0 + (i % 3) * .60 + rnd.uniform(0, .15), rnd.uniform(-.3, .4), rnd.uniform(-.6, -.1)
        o = box((.05, .012, .006), (gx, gy, .3), mat("vinyl", (.30, .52, .10), .6), None, 0)
        bake(o, loc=lambda t, t0=t0, vx=vx, vy=vy: (gx + vx * clamp(t - t0, 0, .6), gy + vy * clamp(t - t0, 0, .6), max(.012, .30 + .7 * max(0, t - t0) - 2.4 * max(0, t - t0) ** 2)), rot=lambda t, i=i, t0=t0: (i + 7 * clamp(t - t0, 0, .6), 5 * clamp(t - t0, 0, .6), i), scale=lambda t, t0=t0: (1, 1, 1) if t >= t0 else (.001, .001, .001))
    three_lights((.1, 0, .55), 1.7, 1.4); area((.55, -1.6, .85), (.22, -.03, .16), 24, (1, .64, .28), .4); area((-1.2, -2.0, 1.8), (-.2, .2, .5), 38, (1, .84, .62), .7); area((0, 1.2, 5), (0, 2.6, .3), 210, (.52, .74, 1), 2.8)
    dust((.1, -.5, .7), (.9, .5, .6), 26, col=(1, .72, .4), size=.005)
    # low beside the deck while the job looks safe, then up and in: ring, hand and shoe fill the width
    k1, k2, k3 = lambda t: smooth(0, v, t), lambda t: smooth(v - .25, v + 1.3, t), lambda t: smooth(v + .8, D + .5, t)
    camera(lambda t: vlerp(vlerp(vlerp((.78, -3.15, .85), (.32, -2.80, 1.00), k1(t)), (.02, -1.92, 1.80), k2(t)), (.12, -1.80, 1.76), k3(t)), lambda t: vlerp(vlerp((.34, .10, .62), (.17, .08, .47), k1(t)), (.05, .12, .23), k2(t)), 45, 7., lambda t: vlerp((.4, .1, .6), (.06, .02, .15), k2(t)), shake=.004)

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
    r = E["rest"]; tiled_room(); t0 = .15; X = .20
    e = engine_v2(empty((X, 0, 0)), turn(26, t0 + .18, r, .25), lambda t: 1 - smooth(t0, t0 + .18, t), 0., blocks=True); whirl_v2(e["spin"], .60, .22, pace(t0 + .18, r))
    way = [(X + .80, .62, 1.12), (X + .82, .90, 1.16), (X + .88, 1.3, 1.5), (X + .93, 1.9, 2.4)]; tube(way, .032, SLEEVE(), None, 12); tube(way, .014, BRASS(), None, 8)
    gone = lambda t: clamp((min(t, r) - t0) / 3.0)
    dial_v2((-.30, .80, 1.98), gone, .46)
    l = point((-.30, .30, 1.98), 0, (1, .58, .2), .15); bake_energy(l, lambda t: 4 * (1 - gone(t)) + 1.5)
    sparks((X + .32, -.33, 1.15), t0 + .18, t0 + 1.0, 30, direction=(-.6, -.7, .4), speed=1.0, spread=.25, size=.004)
    l2 = point((X - .1, -.75, .42), 0, (1, .75, .42), .1); bake_energy(l2, lambda t: 2 + 7 * smooth(r - .2, r + .2, t))
    three_lights((.1, 0, 1.0), 1.7, 1.4); area((-1.4, -2.2, .7), (.1, 0, .25), 36, (1, .84, .60), .7); area((1.9, -1.8, 2.1), (.6, -.1, 1.1), 36, (1, .94, .85), .6); area((-1.0, -1.6, 2.7), (-.30, .8, 1.98), 32, (1, .90, .74), .6)
    dust((.1, -.8, 1.0), (.9, .4, .9), 20, col=(1, .85, .6), size=.005); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.35, -3.88, 2.10), (.12, -3.72, 1.82), k(t)), lambda t: vlerp((.15, 0, .97), (.16, 0, .95), k(t)), 45, 8., lambda t: vlerp((.1, .1, 1.3), (.1, -.1, .8), k(t)), shake=.004)

def shot_close(D, E):
    y, lo = E["ready"], E["loosen"]
    o = lambda t: OPEN0 * smooth(lo, D - .05, t)
    S = hookset_v2(o, lambda t: 0., lambda t: 26 * (t - D) - .12 - 26 * (.34 + .83), lambda t: 1 + .035 * math.sin(t * 48) * (1 - smooth(lo, D, t)), lambda t: 1.)
    bake(S["garden"], loc=lambda t: (0, -.55 * (D - t) + .18 * math.exp(-3 * max(0, D - t)) - .18, 0))
    f = S["figure"]; bake(f.head, rot=lambda t: (.14 + .035 * math.sin(t * 7), .03 * math.sin(t * 3.5), .10 * math.sin(t * 1.8))); f.blink([.8, 2.0]); f.brow(lambda t: (.008 * math.sin(t * 3), 0))
    # amber beads running down the cable to the waiting red arm
    flow(S["way"], lambda t: smooth(.1, .4, t) * (1 - smooth(lo + .1, lo + .7, t)), GLOW(), 9, .7, .020)
    l = point((.62, -.60, .98), 0, (1, .72, .42), .08); bake_energy(l, lambda t: 6 * smooth(.3, y, t) * (1 - smooth(lo, D - .4, t)))
    dust((0, -.45, .8), (.5, .3, .5), 20, col=(1, .75, .45), size=.004)
    P, A = loop_view(); k1, k2 = lambda t: smooth(0, y + .3, t), lambda t: smooth(y - .35, D, t)
    camera(lambda t: vlerp(vlerp((1.35, -3.55, 2.20), (1.10, -2.75, 1.85), k1(t)), P, k2(t)), lambda t: vlerp(vlerp((.05, .30, 1.22), (.12, .08, .84), k1(t)), A, k2(t)), 45, 7., lambda t: vlerp((.1, .1, 1.0), (0, 0, 1.05), k2(t)), shake=.002)

def pace(t1, t2):
    """Share of full speed that goes with turn(w, t1, t2): 1 while driven, 0 at rest."""
    return lambda t: 1 - clamp((t - t1) / (t2 - t1))

def whirl(spin, r, z, fast):
    """Amber blur of a spinning blade. fast(t): 1 = full disc, then trails that shorten behind the blade, 0 = only the sharp blade."""
    none = (.001, .001, .001)
    for o in list(spin.children):
        if o.type == "EMPTY": bake(o, scale=lambda t: (1, 1, 1) if fast(t) < .6 else none)
    for side in (0, 1):
        for i in range(5):
            m = own("whirl" + str(i), (1, .60, .18), .56 - .07 * i, .95 - .08 * i, .5)
            a1 = side * math.pi - i * math.pi / 5; a0 = a1 - math.pi / 5
            o = flat(arcpts(r, a0, a1, 8) + arcpts(r * .2, a1, a0, 8), .005, m, spin, (0, 0, z), 0); o.visible_shadow = False
            bake(o, scale=lambda t, i=i: (1, 1, 1) if fast(t) > .04 + .17 * i else none)
    for i in range(3):
        m = own("ghost" + str(i), (1, .88, .66), .62 - .16 * i, .9, .5)
        o = box((r * 1.94, r * .22, .012), (0, 0, z + .014 + .005 * i), m, spin, 0, (0, 0, -.24 * i)); o.visible_shadow = False
        bake(o, scale=lambda t, i=i: (1, 1, 1) if fast(t) >= (.6 if i == 0 else .25 + .1 * i) else none)

def window(p, cut=0.):
    """Solid front corners, rims and brass trim that leave one see-through patch in the round deck."""
    k = empty((0, 0, 0), p, (0, 0, cut)); R = math.radians
    sk = [(.776, .12), (.771, .34), (.746, .44), (.706, .488)]
    for q in (90, 270): cutaway(sk, TEAL(), k, rot=(0, 0, R(q)), wall=.046, open_=300, rim=CREAMY())
    for a in (180, 330): flat(arcpts(.712, R(a), R(a + 30), 12) + arcpts(.20, R(a + 30), R(a), 12), .05, TEAL(), k, (0, 0, .475))
    cutaway([(.79, .11), (.79, .15)], CREAMY(), k, rot=(0, 0, math.pi), wall=.05, open_=180, rim=CREAMY())
    flat(arcpts(.735, R(209), R(331), 36) + arcpts(.690, R(331), R(209), 36), .035, BRASS(), k, (0, 0, .485), .006)
    for a in (210, 330):
        c, s = math.cos(R(a)), math.sin(R(a))
        box((.50, .028, .028), (.45 * c, .45 * s, .508), BRASS(), k, .006, (0, 0, R(a)))
        box((.022, .030, .32), (.776 * c, .776 * s, .29), BRASS(), k, .006, (0, 0, R(a)))
    for a in (188, 200, 340, 352): cyl(.022, .025, (.64 * math.cos(R(a)), .64 * math.sin(R(a)), .508), BRASS(), k, n=6)
    return k

def loop_view():
    """Camera place and aim shared by the first frame of the hook and the last frame of the film."""
    return (0., -1.99, 1.66), (0., 0., .51)

def kneel(f, near, where, yaw, cr, gait, tug=lambda t: 0., hold=lambda t: 0.):
    """Walk, then go down on one knee and stretch the arm `near` ("L"/"R") to the ground in front.
    Fully down (cr = 1) the hand is .58 ahead of the root at height .25, the shoe of the same side .37 ahead."""
    n, far = (0, "R") if near == "L" else (1, "L")
    sw = lambda t: .6 * math.sin(t * 13) * gait(t)
    legs(f, lambda t: tuple((-.85 if i == n else .85) * cr(t) + (sw(t) if i == 0 else -sw(t)) for i in (0, 1)))
    def loc(t):
        q = where(t); return (q[0], q[1], drop(.85 * cr(t)) + .04 * abs(math.sin(t * 13)) * gait(t))
    bake(f.root, loc=loc, rot=lambda t: (0, .05 * math.sin(t * 13) * gait(t), yaw(t)))
    bake(f.body, rot=lambda t: (.06 * gait(t) + .75 * cr(t) - .05 * tug(t), 0, 0))
    bake(f.arm[near], scale=lambda t: (1, 1, 1 + .4 * cr(t)))
    s = 1 if near == "L" else -1
    f.arms(lambda t: {near: (-1.15 * hold(t) - s * sw(t) * (1 - hold(t)) - 1.43 * cr(t) + .10 * tug(t), .14 * (1 - cr(t)) + .02), far: (-1.15 * hold(t) + s * sw(t) * (1 - hold(t)) - 1.0 * cr(t), .16)})
    K, a = VSKIN(), f.arm[near]
    for i in range(4): capsule(.019, .016, .045, (-.036 + .024 * i, -.012, -.375), K, a, (-.25 + .05 * i, 0, 0), 12)
    capsule(.021, .017, .040, (s * .048, -.030, -.345), K, a, (-.5, 0, 0), 12)

def engine_v2(p, ang, rel, cut=0., door=None, blocks=False, stop=(.80, .62, 1.12)):
    """Flywheel, crankcase, one straight shaft, round deck and blade_v2, sliced open. cut turns the opening."""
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
    flywheel(spin); blade_v2(spin)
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

def hookset_v2(o, b, ang, rel, fast):
    """Hook and final framing: hands and bar on top, flywheel, red arm, shaft and blade_v2 on one axis below, figure behind."""
    dusk(); g = garden(0, 80, 4.4, True, .8)
    p = empty((0, 0, 0)); p.scale = (.6, .6, .6)
    mower_v2(p, ang, rel, None, 0., -1., fast)
    way = [(.34, .17, .68), (.36, .30, .62), (.42, .38, .64), (.48, .372, .672)]
    tube(way, .024, SLEEVE(), None, 12); tube(way, .010, BRASS(), None, 8)
    point((-.20, -.27, .21), 2.4, (1, .60, .24), .05); point((.22, -.24, .21), 2.0, (1, .55, .2), .05)
    buzz = lambda t: clamp(abs(ang(t + .04) - ang(t)))
    h = empty((0, .12, 1.08)); bake(h, loc=lambda t: (0, .12 + .0015 * math.sin(t * 95) * buzz(t), 1.08 + .003 * math.sin(t * 120) * buzz(t)))
    grip(h, o, b, (.29, -.29), .66, ((-.36, .23, -.76), (.36, .23, -.76)))
    f = person((0, 1.05, 0), yaw=0, **HERO); f.root.scale = (2, 2, 2)
    for k in ("L", "R"): f.arm[k].scale = (.001, .001, .001)
    C = mat("vinyl", HERO["coat"], .5)
    for sg in (-1, 1):
        ball(.15, (sg * .46, 1.03, 1.79), C, None, n=22)
        tube([(sg * .46, 1.03, 1.79), (sg * .58, .84, 1.45), (sg * .29, .72, 1.34), (sg * .29, .45, 1.24)], .112, C, None, 24)
    three_lights((0, 0, .85), 1.6, 1.3); area((.9, .85, 1.85), (0, .05, 1.08), 14, (1, .62, .28), .4)
    area((-1.0, -2.0, .95), (0, -.15, .30), 30, (1, .84, .62), .6); area((1.2, -1.9, 1.5), (.3, -.1, .65), 26, (1, .93, .84), .6)
    area((-2.2, -2.6, 3.4), (0, 1.0, 2.0), 130, (1, .82, .62), 1.2); area((0, 1.2, 5.2), (0, 4.4, .8), 260, (.55, .78, 1), 2.5)
    return dict(garden=g, figure=f, way=way)

def dial_v2(loc, gone, r=.45):
    """Amber dial_v2 facing the camera: three solid wedges with wide dark gaps that empty one after the other. gone(t) = share of three seconds used up."""
    e = empty(loc); disc(r, .10, TEAL(), e); disc(r * .90, .02, mat("paint", (.015, .05, .06), .5), e, (0, -.055, 0))
    circle = lambda q: [(q * math.cos(i * .1309), q * math.sin(i * .1309)) for i in range(48)]
    plate(circle(r * 1.05), circle(r * .90), .09, BRASS(), e, (0, -.05, 0), .012)
    M, S = mat("emit", (1, .42, .05), emit=1.25), mat("paint", (.05, .13, .14), .5)
    pt = lambda q, a: (q * math.sin(a), q * math.cos(a))
    for s in range(3):
        a0, a1 = s * 2.0944 + .21, (s + 1) * 2.0944 - .21; st = (a1 - a0) / 8
        # dark seat that stays when the wedge is gone
        prism([pt(r * .82, lerp(a1, a0, i / 16)) for i in range(17)] + [pt(r * .20, lerp(a0, a1, i / 6)) for i in range(7)], .012, S, e, (0, -.070, 0), bevel=0)
        for j in range(8):
            b0, b1 = a0 + j * st, a0 + (j + 1) * st + (.004 if j < 7 else 0)
            o = prism([pt(r * .20, b1), pt(r * .82, b1), pt(r * .82, (b0 + b1) / 2), pt(r * .82, b0), pt(r * .20, b0)], .035, M, e, (0, -.095, 0), bevel=0); th = (s + (j + 1) / 8) / 3
            bake(o, scale=lambda t, th=th: (1, 1, 1) if gone(t) < th else (.001, .001, .001))
        # one, two, three studs to count the seconds
        for j in range(s + 1):
            x, z = pt(r * .62, (a0 + a1) / 2 + (j - s / 2) * .34); cyl(r * .055, .03, (x, -.125, z), DARK(), e, (math.pi / 2, 0, 0), 16)
    h = empty((0, -.15, 0), e); bake(h, rot=lambda t: (0, 6.28319 * gone(t), 0)); prism([(-.022, -.07), (.022, -.07), (.010, r * .84), (-.010, r * .84)], .018, CREAMY(), h); cyl(.055, .06, (0, -.155, 0), BRASS(), e, (math.pi / 2, 0, 0), 20)
    cyl(.035, loc[2] - r, (0, .02, -r - (loc[2] - r) / 2), BRASS(), e, n=18); cyl(.20, .05, (0, .02, -loc[2] + .025), DARK(), e, n=32)
    return e

def mower_v2(p, ang, rel, bail=None, cut=0., door=None, fast=None):
    """Whole toy mower_v2 in engine_v2 units: front towards -Y, handle towards +Y. bail(t): 0 held, 1 open; None = no small handle.
    door: moment the front patch of the deck turns clear (-1 = always clear). fast(t): blade_v2 blur."""
    e = engine_v2(p, ang, rel, cut, door)
    if door: window(p, cut)
    if fast: whirl_v2(e["spin"], .60, .22, fast)
    for y in (-.55, .55):
        for sg in (-1, 1):
            x = sg * .86
            cyl(.20, .13, (x, y, .20), BLACK(), p, (0, math.pi / 2, 0), 32); cyl(.12, .15, (x, y, .20), CREAMY(), p, (0, math.pi / 2, 0), 24); cyl(.04, .18, (x, y, .20), BRASS(), p, (0, math.pi / 2, 0), 12)
            # stub axle and bolted bracket joining the wheel to the deck
            cyl(.026, .36, (sg * .74, y, .20), STEEL(), p, (0, math.pi / 2, 0), 14)
            flat(bar((sg * .50, y * .92), (sg * .775, y), .11), .035, STEEL(), p, (0, 0, .345))
            box((.028, .11, .20), (sg * .765, y, .265), STEEL(), p, .008)
            cyl(.022, .02, (sg * .69, y * .98, .370), BRASS(), p, n=6)
    if bail:
        tube([(.45, .50, .50), (.45, 1.70, 1.52), (-.45, 1.70, 1.52), (-.45, .50, .50)], .034, STEEL(), p)
        for x in (-.45, .45): box((.12, .14, .09), (x, .50, .52), DARK(), p, .015); cyl(.03, .10, (x, 1.52, 1.36), BRASS(), p, (0, math.pi / 2, 0), 14)
        cyl(.045, .66, (0, 1.70, 1.52), CREAMY(), p, (0, math.pi / 2, 0), 20)
        b = empty((0, 1.52, 1.36), p); bake(b, rot=lambda t: (.62 * bail(t), 0, 0))
        tube([(.40, 0, 0), (.40, .12, .22), (-.40, .12, .22), (-.40, 0, 0)], .030, BLACK(), b)
        way = [(.50, 1.50, 1.34), (.56, 1.05, .98), (.72, .80, 1.06), (.80, .62, 1.12)]
        tube(way, .030, SLEEVE(), p, 12); tube(way, .013, BRASS(), p, 8)
    return e

def blade_v2(parent, r=.58, z=.22):
    """Straight mower_v2 blade_v2 with lifted wings, ground edges and centre bolt."""
    b = empty((0, 0, z), parent); w = r * .23
    box((r * 1.45, w, r * .05), (0, 0, 0), BRIGHT(), b, .006)
    for sg in (-1, 1):
        box((r * .32, w * 1.12, r * .05), (sg * r * .84, 0, r * .03), BRIGHT(), b, .006, (sg * .34, 0, 0))
        box((r * .46, w * .16, r * .06), (sg * r * .74, -sg * w * .52, 0), BRASS(), b, .003)
        cyl(r * .028, r * .07, (sg * r * .42, 0, 0), DARK(), b, n=12)
    cyl(r * .17, r * .09, (0, 0, 0), DARK(), b, n=28)
    lathe([(r * .09, 0), (r * .09, r * .09)], BRASS(), b, (0, 0, r * .04), n=6, sharp=True)
    return b

def whirl_v2(spin, r, z, fast):
    """Amber blur of a spinning blade_v2. fast(t): 1 = full disc, then trails that shorten behind the blade_v2, 0 = only the sharp blade_v2."""
    none = (.001, .001, .001)
    for o in list(spin.children):
        if o.type == "EMPTY": bake(o, scale=lambda t: (1, 1, 1) if fast(t) < .6 else none)
    for side in (0, 1):
        for i in range(5):
            m = own("whirl_v2" + str(i), (1, .60, .18), .56 - .07 * i, .95 - .08 * i, .5)
            a1 = side * math.pi - i * math.pi / 5; a0 = a1 - math.pi / 5
            o = flat(arcpts(r, a0, a1, 8) + arcpts(r * .2, a1, a0, 8), .005, m, spin, (0, 0, z), 0); o.visible_shadow = False
            bake(o, scale=lambda t, i=i: (1, 1, 1) if fast(t) > .04 + .17 * i else none)
    for i in range(3):
        m = own("ghost" + str(i), (1, .88, .66), .62 - .16 * i, .9, .5)
        o = box((r * 1.94, r * .22, .012), (0, 0, z + .014 + .005 * i), m, spin, 0, (0, 0, -.24 * i)); o.visible_shadow = False
        bake(o, scale=lambda t, i=i: (1, 1, 1) if fast(t) >= (.6 if i == 0 else .25 + .1 * i) else none)

def hand_v2(p, x, o, sg=-1):
    """Same hand as hand() up to o = OPEN0; beyond that it lifts off the tube, fingers up, thumb swung round behind and up."""
    K, h = VSKIN(), empty((x, 0, 0), p)
    past = lambda v: clamp((v - OPEN0) / (1 - OPEN0))
    def mix(shut, old, wide, v):
        return lerp(shut, old, v) if v < OPEN0 else lerp(lerp(shut, old, OPEN0), wide, past(v))
    side = 0 if x == 0 else (1 if x > 0 else -1)
    bake(h, loc=lambda t: (x - .04 * side * past(o(t)), .02 * past(o(t)), .05 * past(o(t))))
    ball(.10, (0, .13, .10), K, h, (2.25, 1.15, .75))
    for i in range(4):
        L = (.90, 1.05, 1.0, .85)[i]
        g = lambda t, i=i: o(t - .03 * i)
        a = empty((-.171 + .114 * i, .06, .115), h)
        bake(a, rot=lambda t, g=g, i=i: (mix(-1.54, -2.2, -2.45, g(t)), (i - 1.5) * .05 * past(g(t)), (i - 1.5) * mix(0, .12, .03, g(t))))
        ball(.057, (0, 0, 0), K, a, n=20); capsule(.054, .050, .215, (0, 0, 0), K, a)
        b = empty((0, 0, -.215), a); bake(b, rot=lambda t, g=g: (mix(1.45, .50, .35, g(t)), 0, 0)); capsule(.050, .047, .13 * L, (0, 0, 0), K, b)
        c = empty((0, 0, -.13 * L), b); bake(c, rot=lambda t, g=g: (mix(.95, .40, .35, g(t)), 0, 0)); capsule(.047, .043, .075 * L, (0, 0, 0), K, c)
        ball(.026, (0, -.036, -.075 * L), mat("vinyl", (.90, .62, .48), .3), c, (1, .45, 1.2), n=14)
    th = empty((sg * .215, .10, .03), h)
    bake(th, loc=lambda t: (sg * lerp(.215, .19, past(o(t))), .10, lerp(.03, .14, past(o(t)))), rot=lambda t: (lerp(-.75, 3.3, past(o(t))), 0, 0))
    capsule(.056, .048, .17, (0, 0, 0), K, th)
    tube([(0, .15, .11), (0, .36, .17)], .085, K, h)
    tube([(0, .30, .152), (0, .37, .172)], .128, mat("vinyl", HERO["shirt"], .5), h, 24)

def grip_v2(p, o, b, xs, half, feet, swing=.49, fat=None, crank=0.):
    """Handle and hinged black bar like grip(), with a wider swing. fat(t): thickness factor of the black grip.
    crank > 0: brass lever of that length outside the right leg pulls the cable instead of the clip on the bar.
    Returns the moving cable end as a function of t, in the space of p."""
    fat = fat or (lambda t: 1.)
    cyl(.05, 2 * half, (0, 0, 0), BRIGHT(), p, (0, math.pi / 2, 0), 32)
    for sg, f in zip((-1, 1), feet):
        tube([(sg * half, 0, 0), (sg * half, .06, -.12), (sg * half, .12, -.28), f], .046, STEEL(), p)
        ball(.052, (sg * half, 0, 0), BRASS(), p, n=20); cyl(.045, .13, (sg * half, .12, -.28), BRASS(), p, (0, math.pi / 2, 0), 18)
    for i in range(9): cyl(.0535, .012, (-half * .92 + i * half * .23, 0, 0), BRASS() if i % 4 == 0 else DARK(), p, (0, math.pi / 2, 0), 28)
    e = empty((0, .12, -.28), p); q = lambda t: swing * b(t); bake(e, rot=lambda t: (q(t), 0, 0)); w = half - .09
    tube([(w, 0, 0), (w, -.205, .28), (-w, -.205, .28), (-w, 0, 0)], .033, BLACK(), e)
    # soft grip round the cross bar: local z runs along the bar, so x and y are its thickness
    g = empty((0, -.205, .28), e, (0, math.pi / 2, 0)); bake(g, scale=lambda t: (fat(t), fat(t), 1))
    cyl(.031, 2 * w - .16, (0, 0, 0), BLACK(), g, n=28)
    n = int(w / .07)
    for i in range(-n + 2, n - 1): cyl(.038, .02, (0, 0, i * .07), BLACK(), g, n=20)
    if crank:
        X = half + .09
        cyl(.024, .20, (half + .03, 0, 0), STEEL(), e, (0, math.pi / 2, 0), 16)
        box((.034, crank + .05, .055), (X, -crank / 2, 0), BRASS(), e, .012)
        cyl(.045, .05, (X, 0, 0), BRASS(), e, (0, math.pi / 2, 0), 22); cyl(.034, .055, (X, -crank, 0), DARK(), e, (0, math.pi / 2, 0), 18)
        end = lambda t: (X, .12 - crank * math.cos(q(t)), -.28 - crank * math.sin(q(t)))
    else:
        cyl(.045, .045, (0, 0, .30), BRASS(), g, n=20)
        def end(t):
            c, s = math.cos(q(t)), math.sin(q(t))
            return (.30, .12 - .205 * c - .28 * s, -.28 - .205 * s + .28 * c)
        link(end, lambda t: (.34, .05, -.36), .015, BRASS(), p)
        lathe([(.022, -.05), (.036, -.04), (.036, .03), (.022, .05)], BRASS(), p, (.34, .05, -.38), n=18)
    for i, x in enumerate(xs): hand_v2(p, x, o, -1 if i == 0 else 1)
    return end

def hookset_v3(o, b, ang, rel, fast, fat, rim):
    """Same picture as hookset_v2 at the loop frame; the hands open clear of the tube, the black bar drops further and gets thicker.
    rim(t): 0..1 strength of the amber light behind the bar."""
    dusk(); g = garden(0, 80, 4.4, True, .8)
    p = empty((0, 0, 0)); p.scale = (.6, .6, .6)
    mower_v2(p, ang, rel, None, 0., -1., fast)
    way = [(.34, .17, .68), (.36, .30, .62), (.42, .38, .64), (.48, .372, .672)]
    tube(way, .024, SLEEVE(), None, 12); tube(way, .010, BRASS(), None, 8)
    point((-.20, -.27, .21), 2.4, (1, .60, .24), .05); point((.22, -.24, .21), 2.0, (1, .55, .2), .05)
    buzz = lambda t: clamp(abs(ang(t + .04) - ang(t)))
    h = empty((0, .12, 1.08)); bake(h, loc=lambda t: (0, .12 + .0015 * math.sin(t * 95) * buzz(t), 1.08 + .003 * math.sin(t * 120) * buzz(t)))
    grip_v2(h, o, b, (.29, -.29), .66, ((-.36, .23, -.76), (.36, .23, -.76)), .68, fat)
    f = person((0, 1.05, 0), yaw=0, **HERO); f.root.scale = (2, 2, 2)
    for k in ("L", "R"): f.arm[k].scale = (.001, .001, .001)
    C = mat("vinyl", HERO["coat"], .5)
    for sg in (-1, 1):
        ball(.15, (sg * .46, 1.03, 1.79), C, None, n=22)
        tube([(sg * .46, 1.03, 1.79), (sg * .58, .84, 1.45), (sg * .29, .72, 1.34), (sg * .29, .45, 1.24)], .112, C, None, 24)
    three_lights((0, 0, .85), 1.6, 1.3); area((.9, .85, 1.85), (0, .05, 1.08), 14, (1, .62, .28), .4)
    area((-1.0, -2.0, .95), (0, -.15, .30), 30, (1, .84, .62), .6); area((1.2, -1.9, 1.5), (.3, -.1, .65), 26, (1, .93, .84), .6)
    area((-2.2, -2.6, 3.4), (0, 1.0, 2.0), 130, (1, .82, .62), 1.2); area((0, 1.2, 5.2), (0, 4.4, .8), 260, (.55, .78, 1), 2.5)
    # amber edge on the dropped bar, dark on the loop frame
    for sg in (-1, 1):
        l = area((sg * .62, .42, 1.16), (sg * .12, -.10, .90), 0, (1, .52, .16), .3); bake_energy(l, lambda t: 9 * rim(t))
    return dict(garden=g, figure=f, way=way)

def train(path, s0, gap, n, v, t0, live, m, size):
    """Queue of glowing beads on a path. They wait with the first one at length s0 and all run on at speed v from t0. live(t) 0..1 shows them."""
    total = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
    for i in range(n):
        s = lambda t, i=i: s0 - i * gap + v * max(0, t - t0)
        o = ball(size, path[0], m, None, n=12); o.visible_shadow = False
        bake(o, loc=lambda t, s=s: along(path, s(t) / total), scale=lambda t, s=s: (lambda e: (e, e, e))(max(.001, clamp(live(t)) * clamp(min(s(t) / .05, (total - s(t)) / .06)))))

def yard_petrol(c, yaw):
    """Petrol dusk yard behind a subject at c, turned by yaw so that it faces a camera standing at an angle: dark board fence, hedge, lit house, lantern."""
    world((.05, .10, .11), .6, (.02, .10, .15)); r = empty(c, None, (0, 0, yaw))
    box((18, 16, .2), (0, 2, -.1), mat("concrete", (.045, .16, .06), .9, scale=5), r, 0)
    A, B = mat("wood", (.030, .125, .14), .6, scale=2), mat("wood", (.042, .155, .165), .6, scale=2); rnd = random.Random(12)
    for i in range(25):
        h = 1.42 + .05 * (i % 3)
        prism([(-.145, 0), (.145, 0), (.145, h), (.10, h + .05), (-.10, h + .05), (-.145, h)], .05, A if i % 2 else B, r, (-3.7 + i * .305, 2.5, 0), bevel=.01)
        for z in (.35, 1.15): cyl(.014, .02, (-3.7 + i * .305, 2.465, z), BRASS(), r, (math.pi / 2, 0, 0), 8)
    for z in (.35, 1.15): box((7.8, .06, .11), (0, 2.56, z), WOODD(), r, .01)
    for i in range(11): ball(rnd.uniform(.50, .72), (-4.0 + i * .8, 3.4, 1.15 + rnd.uniform(-.1, .15)), mat("vinyl", (.02, .12, .09) if i % 2 else (.03, .16, .11), .85), r, (1, .8, 1.1), n=20)
    box((8.4, .3, 4.6), (0, 5.4, 2.3), mat("paint", (.05, .15, .18), .7), r, .02)
    for x in (-1.45, -.45):
        box((.62, .06, .95), (x, 5.22, 2.45), mat("emit", (1, .52, .16), emit=1.7), r, 0)
        box((.05, .09, .95), (x, 5.19, 2.45), WOODD(), r, 0); box((.70, .09, .05), (x, 5.19, 2.45), WOODD(), r, 0); box((.80, .14, .07), (x, 5.17, 1.95), WOODD(), r, .01)
    # lantern on a post in front of the fence, left of the machine
    cyl(.035, 1.75, (-.82, 2.2, .87), DARK(), r, n=14); cyl(.09, .04, (-.82, 2.2, 1.76), BRASS(), r, n=20); ball(.11, (-.82, 2.2, 1.88), mat("emit", (1, .60, .22), emit=4.), r, n=20); cyl(.10, .035, (-.82, 2.2, 2.0), BRASS(), r, n=20)
    point((-.82, 1.95, 1.85), 45, AMBER, .15, r)
    for i in range(46):
        x, y = rnd.uniform(-2.4, 2.4), rnd.uniform(-1.4, 2.2)
        if math.hypot(x + .3, y) < 1.15: x += 1.7 if x > 0 else -1.7
        tuft(r, (x, y, 0), rnd.uniform(.07, .14), i, rnd.choice([(.07, .24, .07), (.11, .30, .08), (.05, .18, .07)]))
    area((0, .4, 4.4), (0, 2.8, .9), 170, (.45, .75, .92), 2.5, r)
    return r

def mower_clear(p, ang, rel, bail, cut, door):
    """Whole toy mower whose complete round deck turns to clear glass at `door`, sector after sector. Same parts and colours as mower_v2, lighter blade."""
    k = empty((0, 0, 0), p, (0, 0, cut)); R = math.radians
    skirt = [(.77, .12), (.765, .34), (.74, .44), (.70, .485)]
    for i in range(6):
        # first the sector next to the hand
        s = empty((0, 0, 0), k, (0, 0, R(-120 + i * 60))); t0 = door + .07 * i
        bake(s, scale=lambda t, t0=t0: (max(.001, 1 - smooth(t0, t0 + .14, t)),) * 3)
        cutaway(skirt, TEAL(), s, wall=.04, open_=299, rim=TEAL())
        flat(arcpts(.712, R(59.5), R(120.5), 12) + [(0, 0)], .05, TEAL(), s, (0, 0, .475), 0)
        for a in (75, 105): cyl(.022, .025, (.64 * math.cos(R(a)), .64 * math.sin(R(a)), .508), BRASS(), s, n=6)
    G = glassy((.45, .85, .88), .09); g = cutaway(skirt, G, k, wall=.012, open_=2, rim=G); show_from(g, door)
    tube(circ(.712, .492), .020, BRASS(), k, 10); tube(circ(.775, .13), .026, CREAMY(), k, 10)
    # crankcase, bushings, cowling
    cyl(.34, .035, (0, 0, .487), DARK(), k, n=44)
    cutaway([(.31, .50), (.31, .94), (.27, .98)], STEEL(), k, wall=.05, open_=172, rim=BRASS())
    for i in range(5): cutaway([(.385, .56 + i * .075), (.385, .585 + i * .075)], STEEL(), k, wall=.09, open_=172, rim=STEEL())
    for z in (.53, .94): cutaway([(.13, z - .03), (.13, z + .03)], BRASS(), k, wall=.075, open_=172, rim=BRASS())
    cutaway([(.56, .99), (.57, 1.30), (.53, 1.37)], CREAMY(), p, wall=.03, open_=206, rim=BRASS())
    for q in (35, 90, 145): cyl(.025, .52, (.54 * math.cos(R(q)), .54 * math.sin(R(q)), .75), STEEL(), p, n=12)
    # shaft, flywheel, blade
    spin = empty((0, 0, 0), p); bake(spin, rot=lambda t: (0, 0, ang(t)))
    cyl(.045, 1.12, (0, 0, .74), BRIGHT(), spin, n=24)
    for z in (.66, .82): cyl(.15, .045, (0, 0, z), DARK(), spin, n=32); box((.15, .14, .05), (-.12, 0, z), DARK(), spin, .01)
    cyl(.035, .13, (.10, 0, .74), BRASS(), spin, n=16)
    flywheel(spin); bl = blade_v2(spin); L = mat("paint", (.80, .82, .84), .35)
    box((.85, .140, .036), (0, 0, .002), L, bl, .006)
    for sg in (-1, 1): box((.190, .156, .036), (sg * .487, 0, .020), L, bl, .006, (sg * .34, 0, 0)); cyl(.018, .014, (sg * .24, 0, .024), DARK(), bl, n=12)
    arm = brake(p, rel)
    # wheels with stub axles and brackets
    for y in (-.55, .55):
        for sg in (-1, 1):
            x = sg * .86
            cyl(.20, .13, (x, y, .20), BLACK(), p, (0, math.pi / 2, 0), 32); cyl(.12, .15, (x, y, .20), CREAMY(), p, (0, math.pi / 2, 0), 24); cyl(.04, .18, (x, y, .20), BRASS(), p, (0, math.pi / 2, 0), 12)
            cyl(.026, .30, (sg * .77, y, .20), STEEL(), p, (0, math.pi / 2, 0), 14)
            flat(bar((sg * .57, y * .95), (sg * .775, y), .11), .035, STEEL(), p, (0, 0, .345)); box((.028, .11, .20), (sg * .765, y, .265), STEEL(), p, .008)
    # handle with the released bar
    tube([(.45, .50, .50), (.45, 1.70, 1.52), (-.45, 1.70, 1.52), (-.45, .50, .50)], .034, STEEL(), p)
    for x in (-.45, .45): box((.12, .14, .09), (x, .50, .52), DARK(), p, .015); cyl(.03, .10, (x, 1.52, 1.36), BRASS(), p, (0, math.pi / 2, 0), 14)
    cyl(.045, .66, (0, 1.70, 1.52), CREAMY(), p, (0, math.pi / 2, 0), 20)
    b = empty((0, 1.52, 1.36), p); bake(b, rot=lambda t: (.62 * bail(t), 0, 0))
    tube([(.40, 0, 0), (.40, .12, .22), (-.40, .12, .22), (-.40, 0, 0)], .030, BLACK(), b)
    way = [(.50, 1.50, 1.34), (.56, 1.05, .98), (.72, .80, 1.06), (.80, .62, 1.12)]
    tube(way, .030, SLEEVE(), p, 12); tube(way, .013, BRASS(), p, 8)
    return dict(spin=spin, arm=arm)
