"""Scenes of railway-crossing-gate-counterwei, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
CREAMY, TEAL, GLOW = (.80, .68, .50), (.025, .15, .17), (1, .50, .10)
GZ = -2.0                                    # ground below the gate pivot, which is the origin
ARM = 3.4                                    # length of the road side of the arm
F1, F2 = math.radians(-20), math.radians(-52)    # directions of the gear meshes
P1 = (.54 * math.cos(F1), .54 * math.sin(F1))
MX, MZ = P1[0] + .475 * math.cos(F2), P1[1] + .475 * math.sin(F2)
AXY = (math.pi / 2, 0, 0)                    # turns a cylinder so that its axis lies along Y
AXX = (0, math.pi / 2, 0)                    # ... along X


# ---------------------------------------------------------------- small helpers
def rad(a): return math.radians(a)
def cream(): return mat("paint", CREAMY, .42)
def teal(): return mat("paint", TEAL, .42)
def copper(): return mat("metal", (.80, .33, .12), .3)
def circ(r, n=48): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def always(v): return lambda t: v


def curve(keys, t):
    """Smooth curve through (time, value, slope) keys."""
    if t <= keys[0][0]: return keys[0][1] + keys[0][2] * (t - keys[0][0])
    for (a, va, sa), (b, vb, sb) in zip(keys, keys[1:]):
        if t <= b:
            h = b - a; u = (t - a) / h
            return va * (2 * u ** 3 - 3 * u * u + 1) + h * sa * (u ** 3 - 2 * u * u + u) + vb * (3 * u * u - 2 * u ** 3) + h * sb * (u ** 3 - u * u)
    return keys[-1][1]


def route(keys, t):
    """Eased travel through (time, point) keys, for cameras."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b: return vlerp(p, q, smooth(a, b, t))
    return keys[-1][1]


def rig(tg, s=1., e=1., key=(1, .86, .68), fill=(.45, .70, 1), rim=(1, .70, .42)):
    """Warm key, cool fill and rim, scaled with the size of the subject."""
    x, y, z = tg
    area((x - 2.4 * s, y - 3.4 * s, z + 1.7 * s), tg, 150 * e * s * s, key, 1.2 * s)
    area((x + 2.8 * s, y - 2.6 * s, z + .5 * s), tg, 75 * e * s * s, fill, 1.5 * s)
    area((x + .9 * s, y + 2.6 * s, z + 2.2 * s), tg, 110 * e * s * s, rim, 1.2 * s)


def mate(phi, th, ta, tb):
    """Angle of a gear with tb teeth driven at direction phi by a gear with ta teeth at angle th, teeth in gaps."""
    return phi + math.pi - math.pi / tb + (phi - th) * ta / tb


def bolts(pts, y, r, parent, m=None):
    for x, z in pts: disc(r, .03, m or BRASS(), parent, (x, y, z), 6)


# ---------------------------------------------------------------- the crossing gate
def slab_stack(parent):
    """Five thick vermilion counterweights on steel studs, short end of the arm."""
    s = empty((0, 0, 0), parent); V = SAFE()
    for i in range(5):
        x = -.50 - .15 * i
        box((.125, .50, .62), (x, 0, 0), V, s, .03)
        box((.060, .03, .34), (x, -.25, 0), V, s, .012)
        for z in (-.24, .24): disc(.022, .03, BRASS(), s, (x, -.252, z), 6)
    return s


def arm_set(parent):
    """Everything that turns with the arm: hub, bracket, striped beam, studs and slabs."""
    V, S, K = SAFE(), STEEL(), DARK()
    hz = lambda x: lerp(.12, .07, (x - .16) / (ARM - .16))
    prism([(.16, -.12), (ARM, -.07), (ARM, .07), (.16, .12)], .12, V, parent, bevel=.015)
    for x in (.85, 1.50, 2.15, 2.80):
        a, b = hz(x) + .004, hz(x + .26) + .004
        prism([(x, -a), (x + .26, -b), (x + .26, b), (x, a)], .130, cream(), parent, bevel=.004)
    box((.07, .15, .17), (ARM + .02, 0, 0), BRASS(), parent, .02)
    disc(.25, .30, K, parent); disc(.205, .05, S, parent, (0, -.165, 0)); disc(.10, .07, BRASS(), parent, (0, -.20, 0)); disc(.06, .06, S, parent, (0, -.25, 0), 6)
    bolts([(.155 * math.cos(q), .155 * math.sin(q)) for q in [i * math.pi / 3 + .3 for i in range(6)]], -.20, .024, parent)
    box((.42, .20, .30), (.40, 0, 0), S, parent, .025); bolts([(x, z) for x in (.32, .52) for z in (-.09, .09)], -.11, .028, parent)
    box((.34, .20, .24), (-.25, 0, 0), S, parent, .02); box((.05, .48, .58), (-.405, 0, 0), S, parent, .015)
    box((.86, .10, .12), (-.82, 0, 0), K, parent, .01)
    for y in (-.15, .15):
        for z in (-.18, .18):
            cyl(.026, .90, (-.80, y, z), S, parent, AXX, 14); cyl(.052, .05, (-1.20, y, z), BRASS(), parent, AXX, 6)
    return slab_stack(parent)


def wheel(R, x, y, z, r, teeth, depth, ang, m):
    e = empty((x, y, z), R); gear(r, depth, teeth, m, e, tooth=.045 / r)
    if r > .3:
        disc(r * .74, depth + .012, DARK(), e); disc(r * .27, depth + .07, STEEL(), e)
        for i in range(5):
            q = 2 * math.pi * i / 5 + .3
            box((r * .58, depth + .03, r * .16), (r * .48 * math.cos(q), 0, r * .48 * math.sin(q)), m, e, .008, (0, -q, 0))
        bolts([(r * .19 * math.cos(i * 1.5708), r * .19 * math.sin(i * 1.5708)) for i in range(4)], -depth / 2 - .04, .016, e)
    else: disc(r * .5, depth + .04, STEEL(), e)
    bake(e, rot=lambda t: (0, -ang(t), 0)); return e


def motor(R, ang):
    """Round cream motor seen end-on and cut open: ring, two dark magnets, slotted cream rotor, steel brake drum."""
    dk = mat("metal", (.05, .065, .09), .5)
    plate(circ(.345), circ(.285), .30, cream(), R, (MX, .71, MZ), .012); plate(circ(.350), circ(.325), .03, BRASS(), R, (MX, .555, MZ), .004)
    disc(.29, .03, mat("paint", (.05, .21, .23), .5), R, (MX, .85, MZ))
    for i in range(12):
        q = 2 * math.pi * i / 12
        if 1.7 < q < 2.8 or 4.3 < q < 5.2: continue
        box((.05, .26, .035), (MX + .355 * math.cos(q), .71, MZ + .355 * math.sin(q)), cream(), R, .008, (0, -q, 0))
    for c in (0, math.pi):
        ar = [c + rad(-48 + 96 * i / 14) for i in range(15)]
        prism([(.283 * math.cos(q), .283 * math.sin(q)) for q in ar] + [(.222 * math.cos(q), .222 * math.sin(q)) for q in ar[::-1]], .26, dk, R, (MX, .70, MZ), bevel=.004)
        for q in (c - .55, c + .55): disc(.015, .02, BRASS(), R, (MX + .253 * math.cos(q), .565, MZ + .253 * math.sin(q)), 6)
    r = empty((MX, .66, MZ), R); disc(.207, .24, cream(), r)
    for i in range(8):
        q = 2 * math.pi * i / 8
        box((.055, .25, .034), (.178 * math.cos(q), 0, .178 * math.sin(q)), copper() if i % 4 else teal(), r, .006, (0, -q, 0))
    disc(.145, .16, STEEL(), r, (0, -.19, 0)); disc(.105, .02, DARK(), r, (0, -.275, 0)); disc(.045, .05, BRASS(), r, (0, -.29, 0), 6)
    for i in range(3): q = 2 * math.pi * i / 3; box((.055, .02, .024), (.075 * math.cos(q), -.285, .075 * math.sin(q)), BRASS(), r, .005, (0, -q, 0))
    cyl(.035, .75, (0, .06, 0), STEEL(), r, AXY, 18); bake(r, rot=lambda t: (0, -ang(t), 0)); return r


def brake(R, grip, glow, light=True):
    """The electromagnet pulls the armature up and so presses the shoe on the drum; the spring pushes it off again."""
    b = empty((MX, .47, MZ), R); bake(b, loc=lambda t: (MX, .47, MZ - .09 * (1 - grip(t))))
    ar = [rad(320 - 100 * i / 14) for i in range(15)]
    prism([(-.135, -.235), (.135, -.235)] + [(.149 * math.cos(q), .149 * math.sin(q)) for q in ar], .13, mat("wood", (.30, .15, .06), .6), b, bevel=.004)
    box((.29, .14, .045), (0, 0, -.255), STEEL(), b, .012); bolts([(-.10, -.255), (.10, -.255)], -.08, .015, b)
    cyl(.026, .50, (0, 0, -.51), STEEL(), b, n=18); cyl(.135, .045, (0, 0, -.755), DARK(), b, n=36); cyl(.045, .04, (0, 0, -.795), BRASS(), b, n=6)
    s = spring(.088, .2, 4, BRASS(), .012, b, (0, 0, -.732)); bake(s, scale=lambda t: (1, 1, (.112 + .09 * (1 - grip(t))) / .2))
    zc = MZ - .51
    box((.46, .62, .028), (MX, .77, zc + .108), DARK(), R, .008)
    for z in (-.09, .09): cyl(.152, .022, (MX, .47, zc + z), BRASS(), R, n=40)
    lathe([(.120 + .016 * abs(math.sin(math.pi * i / 4)), -.078 + .156 * i / 32) for i in range(33)], copper(), R, (MX, .47, zc), n=36)
    g = lathe([(.126 + .016 * abs(math.sin(math.pi * i / 4)), -.076 + .152 * i / 32) for i in range(33)], mat("emit", GLOW, emit=3.2), R, (MX, .47, zc), n=36)
    bake(g, scale=lambda t: (1, 1, 1) if glow(t) > .5 else (0, 0, 0))
    tube([(MX + .13, .52, zc), (1.17, .56, zc), (1.19, .60, -.10), (1.19, .62, .50)], .022, mat("vinyl", (.02, .025, .03), .5), R, 10)
    if light:
        l = point((MX, .12, zc + .02), 0, GLOW, .06, R); bake_energy(l, lambda t: 7 * glow(t) * (1 + .12 * math.sin(t * 19)))
        l2 = point((MX + .28, .55, zc + .05), 0, GLOW, .05, R); bake_energy(l2, lambda t: 4 * glow(t))


def gate(a, grip=always(0.), glow=always(0.), loc=(0, 0, 0), s=1., cut=True, lamp=None, yaw=0, light=True):
    """Whole crossing gate. a(t) = elevation of the arm in radians, 0 = across the road, pi/2 = upright. Returns root, arm pivot, slabs."""
    R = empty(loc, None, (0, 0, yaw)); R.scale = (s, s, s); T = teal()
    box((1.55, .85, .42), (.37, .70, -1.80), mat("concrete", (.36, .33, .29), .85), R, .03); box((1.85, .95, .06), (.37, .70, -1.60), DARK(), R, .012)
    for x in (-.45, 1.19): cyl(.04, .07, (x, .30, -1.55), BRASS(), R, n=6)
    box((2.12, .96, .07), (.37, .70, .655), DARK(), R, .025)
    lathe([(.13, 0), (.13, .04), (.09, .06), (.09, .10)], BRASS(), R, (-.30, .62, .69), n=28)
    dome = [(.085, 0), (.085, .10), (.06, .16), (.001, .185)]
    lathe(dome, own("beacon", (.75, .36, .06), .9, .05, .1), R, (-.30, .62, .79), n=28)
    if lamp:
        g = lathe([(r * 1.04, z * 1.03) for r, z in dome], mat("emit", GLOW, emit=5.), R, (-.30, .62, .79), n=28); bake(g, scale=lambda t: (1, 1, 1) if lamp(t) > .5 else (0, 0, 0))
    if cut:
        plate(rrect(1.98, 2.22, .16), rrect(1.80, 2.04, .10), .80, T, R, (.37, .70, -.49), .012)
        plate(rrect(1.975, 2.215, .16), rrect(1.81, 2.05, .10), .018, BRASS(), R, (.37, .292, -.49), .003)
        prism(rrect(1.88, 2.12, .12), .05, mat("paint", (.055, .23, .25), .5), R, (.37, 1.08, -.49))
        for z in (.36, -1.38): box((1.70, .06, .05), (.37, 1.03, z), T, R, .01)
        bolts([(x, z) for x in (-.44, 1.18) for z in (.44, -.45, -1.44)], 1.04, .032, R)
        for x, z, r in ((0, 0, .15), (P1[0], P1[1], .11), (MX, MZ, .12)): disc(r, .06, STEEL(), R, (x, 1.035, z))
        th1 = lambda t: mate(F1, a(t), 36, 9)
        th2 = lambda t: mate(F2, th1(t), 28, 14)
        wheel(R, 0, .74, 0, .46, 36, .10, a, BRASS()); wheel(R, P1[0], .74, P1[1], .115, 9, .12, th1, STEEL())
        wheel(R, P1[0], .93, P1[1], .34, 28, .09, th1, BRASS()); wheel(R, MX, .93, MZ, .17, 14, .10, th2, STEEL())
        cyl(.04, .52, (P1[0], .82, P1[1]), STEEL(), R, AXY, 18); motor(R, th2); brake(R, grip, glow, light)
    else:
        prism(rrect(1.98, 2.22, .16), .80, T, R, (.37, .70, -.49), bevel=.02); prism(rrect(1.55, 1.70, .10), .025, mat("paint", (.055, .23, .25), .5), R, (.37, .287, -.49))
        for z in (-1.0, .05): box((.05, .03, .16), (-.43, .285, z), BRASS(), R, .008)
        disc(.05, .03, BRASS(), R, (1.05, .27, -.5))
    cyl(.07, 1.14, (0, .52, 0), STEEL(), R, AXY, 24)
    A = empty((0, 0, 0), R); S = arm_set(A); bake(A, rot=lambda t: (0, -a(t), 0)); return R, A, S


# ---------------------------------------------------------------- scenery
def pine(x, y, z=GZ, s=1., col=(.03, .14, .11)):
    cyl(.09 * s, .5 * s, (x, y, z + .25 * s), mat("wood", (.16, .08, .035), .7), n=10); m = mat("vinyl", col, .8)
    for i in range(3): lathe([(.62 * s * (1 - .24 * i), 0), (.58 * s * (1 - .24 * i), .05 * s), (.03, .85 * s)], m, None, (x, y, z + (.4 + .48 * i) * s), n=14)


def bush(x, y, z=GZ, s=1., col=(.07, .20, .10)):
    for i in range(4): ball(.28 * s, (x + .24 * s * math.cos(i * 1.7), y + .18 * s * math.sin(i * 1.7), z + .16 * s + .05 * s * (i % 2)), mat("vinyl", col, .85), n=14)


def cloud(x, y, z, s=1.):
    for i, (dx, r) in enumerate(((-.9, .5), (-.3, .75), (.45, .65), (1.0, .42))): ball(r * s, (x + dx * s, y, z + .12 * s * (i % 2)), own("cloud", (.85, .86, .88), 1, .35, .9), scale=(1, .5, .6), n=18)


def telegraph(x, y, z=GZ, h=4.5):
    w = mat("wood", (.20, .10, .045), .7); cyl(.075, h, (x, y, z + h / 2), w, n=12)
    for k in (.35, .75):
        box((1.1, .08, .09), (x, y, z + h - k), w, None, .01)
        for dx in (-.45, -.18, .18, .45): lathe([(.03, 0), (.055, .03), (.045, .11), (.001, .13)], cream(), None, (x + dx, y, z + h - k + .045), n=10)


def house(x, y, z, s, wall, roof=(.10, .17, .19), lit=True):
    """Small gabled house; returns the empty that carries its glowing panes, so they can be switched off."""
    h = empty((x, y, z)); h.scale = (s, s, s); g = empty((0, 0, 0), h); T = mat("vinyl", (.75, .68, .55), .6)
    box((1.7, 1.3, 1.5), (0, 0, .75), mat("paint", wall, .6), h, .03); prism([(-1.02, 0), (1.02, 0), (0, .85)], 1.55, mat("paint", roof, .6), h, (0, 0, 1.48)); box((.22, .22, .6), (.5, .1, 2.1), mat("concrete", (.32, .22, .15), .8), h, .01)
    box((.36, .05, .72), (0, -.66, .37), mat("wood", (.24, .11, .045), .5), h, .015); disc(.025, .04, BRASS(), h, (.12, -.70, .37), 12)
    for wx, wz in ((-.52, .62), (.52, .62), (-.45, 1.17), (.45, 1.17)):
        box((.40, .05, .40), (wx, -.655, wz), T, h, .012); box((.32, .03, .32), (wx, -.675, wz), mat("vinyl", (.03, .06, .08), .3), h, 0)
        if lit: box((.31, .012, .31), (wx, -.695, wz), mat("emit", (1, .58, .20), emit=2.2), g, 0)
        box((.025, .02, .32), (wx, -.71, wz), T, h, 0); box((.32, .02, .025), (wx, -.71, wz), T, h, 0)
    return g


def rails_x(y, z=GZ, x0=-6., x1=8.):
    n = int((x1 - x0) / .55)
    box((x1 - x0, 1.7, .06), ((x0 + x1) / 2, y, z + .03), mat("concrete", (.30, .27, .23), .9, scale=14), None, .02)
    for i in range(n): box((.20, 1.35, .08), (x0 + .3 + i * .55, y, z + .08), mat("wood", (.20, .10, .045), .7), None, .012)
    for dy in (-.42, .42): box((x1 - x0, .05, .08), ((x0 + x1) / 2, y + dy, z + .16), STEEL(), None, .01); box((x1 - x0, .12, .02), ((x0 + x1) / 2, y + dy, z + .125), DARK(), None, 0)


def site(grass, hill, far, track=-2.9, road=(.17, .17, .17)):
    """Ground, road under the arm, railway in front, two rows of hills."""
    box((70, 70, .2), (0, 24, GZ - .1), mat("concrete", grass, .95, scale=3), None, 0)
    box((2.2, 60, .03), (2.55, 20, GZ + .012), mat("concrete", road, .9, scale=10), None, 0)
    for x in (1.52, 3.58): box((.06, 60, .02), (x, 20, GZ + .025), cream(), None, 0)
    for i in range(8): box((.07, .7, .02), (2.55, -1.2 + i * 1.7, GZ + .025), cream(), None, 0)
    if track: rails_x(track)
    for i in range(6): ball(1, (-14 + i * 5.6, 26 + 2 * (i % 2), GZ - .3), mat("vinyl", hill, .9), scale=(5.2, 3, 2.3 + .8 * (i % 3)), n=30)
    for i in range(4): ball(1, (-17 + i * 11, 42, GZ - .4), mat("vinyl", far, .95), scale=(9, 3, 6 + 1.4 * (i % 2)), n=30)


def car(loc, driver=True, roll=None, yaw=0, s=1.):
    """Small cream car facing -Y, open at the windows; returns root and driver."""
    c = empty(loc, None, (0, 0, yaw)); c.scale = (s, s, s); C, T, S = cream(), teal(), STEEL()
    box((1.26, 2.46, .40), (0, 0, .50), C, c, .15); box((1.04, .86, .30), (0, -.76, .78), C, c, .13); box((1.12, .56, .32), (0, .92, .78), C, c, .13)
    for sg in (-1, 1):
        box((.07, 1.20, .32), (sg * .585, .12, .82), C, c, .03); box((.02, .15, .03), (sg * .63, .35, .88), BRASS(), c, .008)
        tube([(sg * .54, -.44, .94), (sg * .47, -.20, 1.86)], .035, C, c, 12); tube([(sg * .54, .74, .94), (sg * .47, .54, 1.86)], .045, C, c, 12)
        ball(.14, (sg * .73, -.36, 1.06), T, c, (.55, .4, .75), n=16)
        cyl(.14, .10, (sg * .40, -1.18, .80), BRASS(), c, AXY, 28); cyl(.112, .03, (sg * .40, -1.235, .80), mat("emit", (1, .84, .55), emit=1.6), c, AXY, 28)
        for y in (-.78, .80):
            ball(.38, (sg * .56, y, .36), T, c, (.42, 1, .82), n=24); w = empty((sg * .66, y, .27), c)
            cyl(.27, .19, (0, 0, 0), mat("vinyl", (.02, .02, .024), .6), w, AXX, 32); cyl(.15, .21, (0, 0, 0), S, w, AXX, 24); cyl(.05, .24, (0, 0, 0), BRASS(), w, AXX, 12)
            for k in range(4): cyl(.02, .23, (0, .095 * math.cos(k * 1.5708), .095 * math.sin(k * 1.5708)), DARK(), w, AXX, 8)
            if roll: bake(w, rot=lambda t: (roll(t) / .27, 0, 0))
    box((1.08, 1.0, .09), (0, .17, 1.90), C, c, .04); box((.96, .012, .88), (0, -.32, 1.40), glassy((.70, .88, .95), .09), c, 0, (-.25, 0, 0))
    box((.46, .05, .22), (0, -1.21, .68), DARK(), c, .02)
    for i in range(6): box((.022, .03, .20), (-.18 + i * .072, -1.245, .68), S, c, .006)
    tube([(-.62, -1.20, .42), (-.52, -1.32, .42), (.52, -1.32, .42), (.62, -1.20, .42)], .045, S, c, 12)
    box((.96, .52, .14), (0, .22, .51), T, c, .05); box((.96, .14, .72), (0, .54, .88), T, c, .05); box((1.0, .16, .12), (0, -.50, .94), mat("wood", (.26, .12, .05), .4), c, .04)
    st = empty((0, -.30, 1.0), c, (.5, 0, 0)); tube([(.19 * math.cos(q), 0, .19 * math.sin(q)) for q in [2 * math.pi * i / 24 for i in range(25)]], .021, mat("vinyl", (.03, .02, .015), .35), st, 10)
    disc(.05, .04, BRASS(), st, n=20); box((.36, .02, .03), (0, 0, 0), S, st, .006); box((.03, .02, .19), (0, 0, -.095), S, st, .006)
    f = None
    if driver: f = sit(person((0, .10, .20), parent=c, **HERO)); f.pose((-1.35, .05), (-1.35, .05))
    return c, f


# ---------------------------------------------------------------- hook and close share this
def dusk_place():
    world((.95, .56, .28), .85, (.16, .30, .46)); site((.30, .24, .11), (.20, .17, .12), (.34, .22, .17))
    for x, y, s in ((-3.4, 7, 1.3), (-2.2, 10, 1.6), (-4.6, 11, 1.8), (.2, 12, 1.5), (5.4, 9, 1.5), (6.4, 6, 1.2)): pine(x, y, GZ, s, (.07, .15, .10))
    telegraph(-1.9, 6.0, GZ, 5.2); telegraph(4.6, 8.5, GZ, 5.2); house(-3.2, 14, GZ, 1.5, (.60, .47, .32)); house(5.6, 15, GZ, 1.6, (.42, .46, .42))
    bush(-1.4, 2.6, GZ, 1.3, (.16, .20, .07)); bush(1.0, 3.0, GZ, 1., (.16, .20, .07)); bush(-2.3, .8, GZ, .9, (.18, .20, .07))
    rig((-.4, 0, -.35), 1.15, 1.0, (1, .84, .64), (.55, .74, 1), (1, .62, .30)); area((-.7, -4.4, -1.5), (-.4, 0, -.5), 60, (1, .80, .60), 1.6)


def hook_angle(t):
    if t < 1.25: return rad(66 - 47 * t - 4.64 * t * t)
    u = t - 1.25; return rad(6 * math.exp(-3.2 * u) * abs(math.sin(2 * math.pi * 1.25 * u)))


def slab_centre(a): return (-.78 * math.cos(a), -.22, -.78 * math.sin(a))
def hook_target(t): c = slab_centre(hook_angle(t)); return (c[0] * .92, 0, c[2] * .9 - .09)
def hook_eye(t): return route([(0, (-.58, -2.45, -.50)), (1.5, (-1.02, -2.72, .10)), (4.2, (-.42, -2.92, .30))], t)


def shot_hook(D, E):
    dusk_place(); f, p = E["flicker"], E["tap"]
    amp = lambda t: 26 + (62 * max(0, math.sin((t - f) * 21)) * math.exp(-1.0 * (t - f)) + 22 * smooth(f, f + .2, t) if t > f else 0)
    ang = lambda t: hook_angle(t) + (abs(ring(t - p, rad(2.6), 4.5, 6.)) + abs(ring(t - p - .5, rad(1.6), 4.5, 7.)))
    gate(ang, lamp=lambda t: 1. if t > f and math.sin((t - f) * 21) > -.2 else 0.)
    l = point((-1.75, -1.35, .75), 0, (1, .52, .16), .12); bake_energy(l, amp)
    l2 = point((.1, -1.1, -1.2), 0, (1, .60, .28), .15); bake_energy(l2, lambda t: 9 + .25 * (amp(t) - 26))
    # a hand with a small brass hammer comes in and taps the stack twice
    def swing(t): return -1.0 * smooth(p - .55, p - .22, t) * (1 - smooth(p - .13, p, t)) - .55 * smooth(p + .05, p + .30, t) * (1 - smooth(p + .40, p + .50, t)) - .45 * smooth(p + .56, p + .85, t)
    h = empty((0, 0, 0)); bake(h, loc=lambda t: (-1.27 - 1.1 * (1 - smooth(p - 1.0, p - .40, t)), -.10, .425 + .30 * (1 - smooth(p - .8, p - .1, t))), rot=lambda t: (0, swing(t), 0))
    skin = mat("vinyl", (.78, .45, .30), .42); ball(.085, (0, 0, 0), skin, h, (1.1, .9, 1), n=24)
    for i in range(4): ball(.032, (-.05 + .036 * i, -.072, .012), skin, h, (.75, .8, 1.5), n=14)
    capsule(.036, .030, .07, (.03, -.05, .06), skin, h, (0, -1.2, 0), 14)
    capsule(.115, .13, .85, (-.13, 0, .01), mat("vinyl", HERO["coat"], .5), h, (0, math.pi / 2 - .12, 0), 28); cyl(.122, .07, (-.12, 0, .01), mat("vinyl", HERO["shirt"], .5), h, AXX, 28)
    cyl(.021, .60, (.17, 0, 0), mat("wood", (.34, .17, .07), .5), h, AXX, 16)
    cyl(.052, .13, (.44, 0, -.018), BRASS(), h, n=24); cyl(.062, .035, (.44, 0, -.092), BRASS(), h, n=24); ball(.05, (.44, 0, .06), BRASS(), h, n=18)
    sparks((-.83, -.10, .33), p, p + .06, 14, (1, .62, .22), (0, -.6, .7), 1.2, .5, 4, size=.006)
    dust((-.5, -.6, -.2), (.9, .5, .9), 26, 3, (1, .78, .5), .006)
    camera(hook_eye, hook_target, 45, 4.0, lambda t: slab_centre(hook_angle(t)), shake=.003, seed=4, kick=lambda t: (.010 * math.exp(-7 * (t - 1.25)) if t > 1.25 else 0) + (.006 * math.exp(-9 * (t - p)) if t > p else 0))


# ---------------------------------------------------------------- balance
def shot_balance(D, E):
    """Seen from the road side: the long striped arm comes towards the camera, the slabs sit behind the pivot, the figure stands front left below them."""
    world((.50, .70, .84), .85, (.08, .29, .62)); g, p = E["level"], E["tip"]; land = D - .20; yaw = .60
    B, S, K = teal(), STEEL(), DARK(); WD = mat("wood", (.32, .17, .07), .6); PK = mat("paint", (.78, .74, .64), .6)
    def at(u, w, q=yaw): return (u * math.cos(q) - w * math.sin(q), u * math.sin(q) + w * math.cos(q))    # u = right, w = away from the camera
    fallen = lambda t: clamp((t - p + .12) / (land - p + .12)) ** 1.7
    a = lambda t: rad(lerp(-19, 0, smooth(g, g + .75, t)) + 4.5 * math.sin(2.6 * (t - g - .75)) * math.exp(-.75 * max(0, t - g - .75)) * smooth(g + .7, g + 1.0, t) * (1 - smooth(p - .5, p - .1, t)) - 19 * fallen(t) + 1.3 * abs(ring(t - land, 1., 2.6, 8.)))
    A = empty((0, 0, 0)); sl = arm_set(A); bake(A, rot=lambda t: (0, -a(t), 0))
    away = lambda t: 1 - smooth(-.40, g + .16, t)
    off = lambda t: (-1.9 * away(t), 0, .95 * away(t) ** 3); bake(sl, loc=off, rot=lambda t: (0, .35 * away(t) ** 2, 0))
    # open seesaw stand: two A-frames, bearings, braces, base
    for y in (-.36, .36):
        for sg in (-1, 1): tube([(sg * .05, y, -.02), (sg * .62, y * 1.25, GZ + .12)], .065, B, None, 14); cyl(.12, .05, (sg * .62, y * 1.25, GZ + .13), K, n=24)
        tube([(-.36, y * 1.12, -1.15), (.36, y * 1.12, -1.15)], .04, S, None, 12); disc(.17, .12, K, None, (0, y, 0)); disc(.11, .15, BRASS(), None, (0, y, 0)); bolts([(.14 * math.cos(q), .14 * math.sin(q)) for q in (0, 1.57, 3.14, 4.71)], y - .07, .018, None)
    cyl(.07, .95, (0, 0, 0), S, None, AXY, 24); box((1.7, 1.25, .12), (0, 0, GZ + .06), mat("wood", (.30, .15, .06), .6), None, .02)
    for x in (-.75, .75):
        for y in (-.5, .5): cyl(.04, .04, (x, y, GZ + .14), BRASS(), n=6)
    # hoist line that brings the slabs, then leaves
    c = empty((0, 0, 0))
    def hang(t): o, q = off(t), a(t); x, z = o[0] - .80, o[2]; return (x * math.cos(q) - z * math.sin(q), 0, x * math.sin(q) + z * math.cos(q) + .33 + 5 * smooth(g + .55, g + 1.7, t))
    bake(c, loc=hang); rope([line((0, 0, .34), (0, 0, 7), .08)], S, .035, c); lathe([(.03, .16), (.10, .20), (.10, .34), (.04, .40)], BRASS(), c, n=24); tube([(0, 0, .18), (.09, 0, .12), (.07, 0, .02), (-.05, 0, .01), (-.08, 0, .07)], .024, S, c, 10)
    # rest post on the far side of the road: its tilted pad meets the underside of the arm at 19 degrees
    box((.17, .30, .83), (3.0, 0, GZ + .415), WD, None, .02); box((.30, .36, .07), (3.0, 0, -1.152), mat("vinyl", (.03, .03, .035), .6), None, .02, (0, rad(19), 0))
    box((.42, .52, .08), (3.0, 0, GZ + .04), K, None, .015)
    for z in (-1.35, -1.75): box((.19, .32, .05), (3.0, 0, z), S, None, .01)
    for y in (-.2, .2): cyl(.03, .04, (3.15, y, GZ + .10), BRASS(), n=6)
    # ground and the road that the arm closes
    box((90, 90, .2), (-12, 20, GZ - .1), mat("concrete", (.19, .33, .11), .95, scale=3), None, 0); box((1.5, 60, .03), (2.1, 18, GZ + .012), mat("concrete", (.25, .25, .25), .9, scale=10), None, 0)
    for x in (1.42, 2.78): box((.06, 60, .02), (x, 18, GZ + .025), cream(), None, 0)
    for i in range(12): box((.07, .6, .02), (2.1, -6.4 + i * 1.3, GZ + .025), cream(), None, 0)
    # the figure: front left, head below the slabs and well clear of the arm
    f = person((1.10, -1.92, GZ), yaw=.75, **HERO); f.root.scale = (1.1, 1.1, 1.1); sup = lambda t: smooth(p, p + .35, t)
    bake(f.head, rot=lambda t: (-.20 + .06 * math.sin(t * 2.6) + .16 * sup(t), 0, lerp(-.55, .60, smooth(p - .25, p + .30, t)) + .10 * wob(t, 3, .8)))
    bake(f.body, rot=lambda t: (.04 * math.sin(t * 2.4) - .08 * sup(t), .05 * math.sin(t * 1.9), 0)); f.blink([.9, 2.2, 3.05], lambda t: 1 + .22 * sup(t)); f.brow(lambda t: (.015 + .035 * sup(t), .12 * sup(t)))
    f.arms(lambda t: {"L": (-.40 - .5 * sup(t), .30 + .25 * sup(t) + .10 * math.sin(t * 2.6)), "R": (-.55 + .20 * math.sin(t * 2.6) - .75 * sup(t), .30 + .20 * sup(t))})
    # house, fence, trees, poles, hills and clouds, laid out along the line of sight
    hx, hy = at(2.9, 9.0); pane = house(hx, hy, GZ, 1.5, (.20, .40, .47), (.30, .17, .09), False); pane.parent.rotation_euler = (0, 0, yaw)
    for i in range(23): x, y = at(-3.2 + i * .33, 4.5); box((.12, .05, .75), (x, y, GZ + .37), PK, None, .015, (0, 0, yaw))
    fx_, fy_ = at(.43, 4.56)
    for z in (.22, .55): box((7.6, .05, .08), (fx_, fy_, GZ + z), PK, None, .01, (0, 0, yaw))
    for u, w, s in ((-3.0, 9, 1.6), (-1.5, 11, 1.9), (.1, 9.5, 1.4), (.9, 13, 1.9), (5.6, 12, 2.0), (-4.2, 13, 2.0), (4.9, 7.5, 1.2)): x, y = at(u, w); pine(x, y, GZ, s, (.045, .23, .12))
    x, y = at(-1.95, 6.5); telegraph(x, y, GZ, 5.4)
    for u, w, s in ((-1.7, 3.5, 1.1), (.9, 3.7, 1.), (2.6, 3.4, 1.1), (3.05, -3.7, .8)): x, y = at(u, w); bush(x, y, GZ, s, (.12, .30, .08))
    for i, (u, w, h) in enumerate(((-11, 28, 4.6), (-3, 31, 5.6), (5, 29, 4.4), (13, 31, 5.8), (20, 28, 4.6))): x, y = at(u, w); ball(1, (x, y, GZ - .4), mat("vinyl", (.13, .31, .15) if i % 2 else (.10, .27, .20), .9), scale=(6.5, 4, h), rot=(0, 0, yaw), n=30)
    for u, w, z, s in ((-4, 38, 8.2, 1.6), (7.5, 39, 7.2, 1.5), (2.2, 40, 10.4, 1.8)): x, y = at(u, w); cloud(x, y, z, s)
    rnd = random.Random(12)
    for i in range(16):
        x, y = rnd.uniform(3.25, 4.9), rnd.uniform(-4.4, -.7); h = rnd.uniform(.10, .20)
        cyl(.010, h, (x, y, GZ + h / 2), mat("vinyl", (.10, .28, .08), .8), n=6); ball(.040, (x, y, GZ + h), mat("vinyl", (.90, .84, .66) if i % 3 else (.92, .62, .12), .6), scale=(1, 1, .6), n=10)
    rig((.6, 0, -.5), 1.7, .95, (1, .92, .80), (.62, .80, 1), (1, .88, .68)); area((5.0, -4.2, 2.6), (2.5, 0, -.6), 170, (1, .92, .80), 1.6); dust((.8, -1.0, -.4), (2, .8, 1.3), 18, 2, (1, .95, .8), .008)
    # slow orbit on the road side; slabs, whole arm and end cap stay inside the frame
    k = lambda t: smooth(0, D, t)
    def eye(t): x, y = at(1.12, -lerp(11.0, 10.2, k(t)), lerp(.52, .66, k(t))); return (x, y, lerp(.75, 1.05, k(t)))
    def aim(t): x, y = at(1.12, 0, lerp(.52, .66, k(t))); return (x, y, lerp(-.91, -.49, k(t)))
    camera(eye, aim, 45, 5.6, lambda t: (.8, -.5, -.3), shake=.004, seed=2, kick=lambda t: .005 * math.exp(-8 * (t - land)) if t > land else 0)


# ---------------------------------------------------------------- hold
def shot_hold(D, E):
    world((.30, .24, .17), .7, (.45, .38, .28)); g, p = E["glow"], E["grip"]
    stage((.26, .13, .06), (.52, .40, .25), 3.0, GZ); [box((.10, .08, 7), (x, 2.86, 1), mat("wood", (.30, .15, .06), .6), None, .01) for x in (-2, -.6, .8, 2.2, 3.6)]
    tug = lambda t: rad(1.3) * (ring(t - p, 1., 3.2, 5.) + .55 * smooth(p + .75, p + .95, t) * (1 - smooth(p + .95, p + 1.15, t)))
    a = lambda t: rad(curve([(0, 36, 34), (.55, 60, 48), (p, 90, 12), (p + .06, 90, 0)], t)) - abs(tug(t))
    grip = lambda t: .45 * smooth(g, g + .45, t) + .55 * smooth(p - .22, p, t)
    on = lambda t: smooth(g - .04, g + .06, t) * (.72 + .28 * smooth(p - .1, p + .1, t))
    gate(a, grip, on)
    flow([(1.19, .56, .48), (1.19, .54, -.10), (1.17, .50, MZ - .51), (MX + .15, .46, MZ - .51)], on, mat("emit", (1, .62, .18), emit=5.), 12, .75, .021)
    # rubbing dust and a few sparks as the shoe bites
    sparks((MX + .06, .39, MZ - .145), p - .10, p + .22, 34, (1, .55, .15), (.6, -.6, -.1), 1.1, .35, 5, size=.005)
    pulse = [plate(circ(1, 36), circ(.94, 36), .006, mat("emit", (1, .60, .20), emit=1.8), None, (MX, .30, MZ - .51), 0) for i in range(3)]
    for i, o in enumerate(pulse):
        def grow(t, i=i): u = (t * .8 + i / 3) % 1; r = lerp(.26, .16, u); v = 1 if on(t) > .5 and .06 < u < .94 else 0; return (r * v, v * (1 - .7 * u), r * v)
        bake(o, scale=grow)
    rig((.75, .4, -.75), .72, 1.0, (1, .88, .70), (.55, .78, 1), (1, .72, .42)); area((1.0, -2.6, .7), (.7, .6, -.7), 42, (1, .94, .84), .9)
    dust((.7, -.2, -.7), (.7, .3, .9), 22, 8, (1, .8, .5), .004); k = lambda t: smooth(.1, D + .1, t)
    camera(lambda t: vlerp((1.42, -2.42, -.20), (.98, -1.62, -1.02), k(t)), lambda t: vlerp((.66, .5, -.72), (MX, .47, MZ - .42), k(t)), 45, 4.5, lambda t: (MX, .42, MZ - .15), shake=.003, seed=6, kick=lambda t: .008 * math.exp(-8 * (t - p)) if t > p else 0)


# ---------------------------------------------------------------- release
def cabinet(t0, t1):
    """Side cabinet with four cream batteries whose charge marks go out one by one between t0 and t1."""
    r = empty((-1.33, .52, 1.10)); T = teal(); W, H = .96, 1.20
    plate(rrect(W, H, .08), rrect(W - .12, H - .12, .04), .42, T, r, bevel=.01); plate(rrect(W - .005, H - .005, .08), rrect(W - .11, H - .11, .04), .015, BRASS(), r, (0, -.215, 0), .003)
    prism(rrect(W - .08, H - .08, .05), .03, mat("wood", (.34, .18, .075), .55), r, (0, .19, 0)); box((W + .12, .56, .06), (0, 0, H / 2 + .03), DARK(), r, .02); box((W - .1, .36, .035), (0, 0, .0), STEEL(), r, .008)
    box((.03, .60, H - .06), (-W / 2 - .06, -.42, 0), T, r, .01, (0, 0, .35))
    n = 0
    for row in (1, 0):
        for col in (0, 1):
            x, z = -.205 + .41 * col, -.52 + .54 * row
            box((.35, .28, .37), (x, -.02, z + .185), cream(), r, .035); box((.36, .29, .05), (x, -.02, z + .335), DARK(), r, .012)
            for sg in (-1, 1): cyl(.032, .06, (x + sg * .10, -.02, z + .39), BRASS(), r, n=16)
            box((.25, .02, .22), (x, -.165, z + .17), mat("vinyl", (.03, .045, .05), .4), r, .012)
            for i in range(3):
                at = lerp(t0, t1, n / 11); n += 1
                o = box((.20, .02, .050), (x, -.182, z + .235 - .065 * i), mat("emit", GLOW, emit=3.5), r, .008); bake(o, scale=lambda t, at=at: (max(.001, 1 - smooth(at - .05, at + .05, t)),) * 3)
            tube([(x + .10, -.02, z + .41), (x + .13, .06, z + .45), (x + .20, .12, z + .43)], .014, mat("vinyl", (.02, .025, .03), .5), r, 8)
    l = point((0, -.55, .05), 0, GLOW, .1, r); bake_energy(l, lambda t: 11 * (1 - .92 * smooth(t0, t1, t)))
    cyl(.065, 3.75, (-1.60, .84, GZ + 1.87), DARK(), n=18); tube([(-1.15, .60, .50), (-1.08, .62, .30), (-.80, .64, .22), (-.60, .66, .22)], .032, mat("vinyl", (.02, .025, .03), .5), None, 12)


def shot_release(D, E):
    world((.035, .13, .16), .9, (.015, .06, .10)); site((.055, .13, .12), (.035, .11, .12), (.05, .15, .17)); e, g, p = E["empty"], E["letgo"], E["tipover"]
    s0 = g + .10
    a = lambda t: rad(90 - 82 * max(0, (t - s0) / (D - s0)) ** 2.1)
    alive = lambda t: 1. if t < g - .42 else (1. if t < g and math.sin((t - g) * 44) > -.1 else 0.)
    gate(a, lambda t: 1 - smooth(g, g + .24, t), alive); cabinet(e, g - .14)
    # night street: lamp post with a cold moon-like glow, lit homes, trees
    for x, y, s in ((-3.6, 6, 1.5), (-1.6, 8.5, 1.8), (.6, 10, 1.6), (4.6, 7, 1.7), (6.4, 10, 2.0)): pine(x, y, GZ, s, (.03, .13, .12))
    house(-2.7, 11.5, GZ, 1.6, (.16, .28, .28)); house(1.9, 13, GZ, 1.7, (.30, .27, .20)); house(5.6, 13, GZ, 1.5, (.14, .24, .26)); telegraph(-2.1, 4.6, GZ, 6)
    tube([(1.35, 3.4, GZ), (1.35, 3.4, 1.7), (1.55, 3.3, 2.0), (1.95, 3.2, 2.0)], .05, DARK(), None, 12); lathe([(.20, 0), (.16, .10), (.05, .17)], DARK(), None, (2.0, 3.2, 1.88), n=24); ball(.12, (2.0, 3.2, 1.86), mat("emit", (1, .70, .36), emit=4.), n=18); point((2.0, 2.9, 1.6), 130, (1, .66, .34), .2)
    bush(-2.4, 1.8, GZ, 1.2, (.04, .16, .13)); bush(.6, 2.3, GZ, 1., (.04, .16, .13))
    rig((0, 0, 0), 1.55, 1.15, (1, .84, .64), (.32, .68, .90), (.60, .85, 1)); area((-1.4, -3.2, 2.6), (-1.2, .3, 1.0), 70, (1, .85, .66), .9); area((.9, -3.6, -.2), (.6, .6, -.6), 70, (.85, .95, 1), 1.2)
    sparks((MX, .38, MZ - .15), g, g + .08, 16, (1, .55, .2), (.2, -.6, -.4), .9, .4, 3, size=.007); dust((-.2, -.8, .2), (1.6, .6, 1.8), 24, 5, (.8, .9, 1), .007)
    camera(lambda t: route([(-.3, (-1.35, -4.55, 1.15)), (g - .1, (-.60, -6.7, .35)), (D + .2, (.55, -7.2, -.05))], t), lambda t: route([(-.3, (-.88, .2, .62)), (g - .1, (-.20, .1, -.20)), (D + .2, (.12, .1, -.08))], t), 45, 5, lambda t: (-.3, .2, .2), shake=.005, seed=9, kick=lambda t: .006 * smooth(p, D, t))


# ---------------------------------------------------------------- slow
def shot_slow(D, E):
    world((.86, .66, .56), .85, (.22, .42, .62)); site((.27, .30, .20), (.22, .32, .31), (.42, .42, .46)); s, d, z = E["spin"], E["drag"], E["settle"]
    a = lambda t: rad(max(0, curve([(0, 83, -7), (s, 74, -24), (d, 20, -34), (z, 0, 0)], t))) + (rad(.7) * abs(ring(t - z, 1., 1.1, 2.4)))
    gate(a)
    # curved drag marks pushing against the clockwise spin
    show = lambda t: smooth(d - .22, d + .12, t) * (1 - smooth(z + .05, z + .45, t)); m = own("dragmark", (.72, .92, 1), 1, 1.1, .5)
    g = empty((MX, .505, MZ)); bake(g, rot=lambda t: (0, -.42 * ((t * 1.7) % 1), 0), scale=lambda t: (lambda q: (q, q, q))(max(.001, show(t) * (1 - .35 * ((t * 1.7) % 1)) * 1.12)))
    for c in (-8, 58, 124):
        ar = [rad(c + 40 * i / 12) for i in range(13)]; tube([(.262 * math.cos(q), 0, .262 * math.sin(q)) for q in ar], .017, m, g, 10)
        q = ar[-1]; prism([(-.01, -.048), (.085, 0), (-.01, .048)], .03, m, g, (.262 * math.cos(q), 0, .262 * math.sin(q)), (0, -(q + math.pi / 2), 0), .004)
    # water tower, trees and morning haze
    for x, y in ((-3.6, 9.6), (-2.2, 9.6), (-3.6, 11), (-2.2, 11)): tube([(x, y, GZ), (lerp(x, -2.9, .15), lerp(y, 10.3, .15), 2.0)], .07, mat("wood", (.28, .15, .07), .7), None, 10)
    lathe([(1.15, 0), (1.15, 1.5), (1.22, 1.52), (.05, 2.2)], mat("wood", (.42, .23, .10), .6), None, (-2.9, 10.3, 2.0), n=30); [lathe([(1.16, 0), (1.19, .03), (1.16, .06)], STEEL(), None, (-2.9, 10.3, 2.2 + i * .5), n=30) for i in range(3)]
    for x, y, q in ((-1.0, 9, 1.4), (.7, 12, 2.0), (3.9, 9, 1.6), (5.4, 12, 2.2), (-5, 8, 1.5)): pine(x, y, GZ, q, (.08, .22, .17))
    telegraph(4.3, 5.5, GZ, 5.4); bush(-1.4, 2.4, GZ, 1.1, (.17, .27, .11)); bush(1.0, 2.7, GZ, 1.2, (.17, .27, .11)); cloud(-9, 38, 10, 1.8); cloud(3, 38, 13, 2.2)
    rig((.6, 0, -.3), 1.3, 1.0, (1, .90, .76), (.62, .80, 1), (1, .78, .55)); area((1.9, -3.4, .5), (.7, .6, -.5), 70, (1, .96, .88), 1.); dust((.6, -.6, -.2), (1.2, .5, 1.2), 22, 7, (1, .92, .8), .006)
    camera(lambda t: route([(-.3, (2.9, -5.3, .75)), (d, (1.75, -3.55, -.10)), (D + .3, (2.35, -5.0, .42))], t), lambda t: route([(-.3, (.62, .2, -.02)), (d, (.68, .4, -.62)), (D + .3, (.62, .2, -.52))], t), 45, 5, lambda t: (MX, .45, MZ), shake=.004, seed=12, kick=lambda t: .004 * math.exp(-6 * (t - z)) if t > z else 0)


# ---------------------------------------------------------------- stakes
def bend(y): return -1.9 * math.sin(.2 * y)
def bend_yaw(y): return math.atan(.38 * math.cos(.2 * y))


def wagon(kind):
    """One toy railway vehicle, 1.9 long, running towards -Y, wheels on z = 0."""
    w = empty((0, 0, 0)); T, C, K = mat("paint", (.03, .30, .32), .35), cream(), DARK(); win = mat("emit", (1, .58, .18), emit=3.2)
    box((.74, 1.84, .12), (0, 0, .30), K, w, .02)
    for sg in (-1, 1):
        for y in (-.68, -.38, .38, .68): cyl(.15, .07, (sg * .31, y, .15), STEEL(), w, AXX, 20); cyl(.06, .10, (sg * .32, y, .15), BRASS(), w, AXX, 10)
        for y in (-.53, .53): box((.05, .52, .08), (sg * .38, y, .20), K, w, .01)
    cyl(.05, .28, (0, 1.0, .28), STEEL(), w, AXY, 10)
    if kind == "loco":
        box((.80, 1.45, .62), (0, .16, .68), T, w, .06); box((.70, .52, .40), (0, -.66, .56), T, w, .09); box((.84, .66, .30), (0, .02, 1.10), T, w, .05); box((.90, .76, .06), (0, .02, 1.28), C, w, .025); box((.82, 1.4, .07), (0, .17, .52), C, w, .01)
        for x in (-.19, .19): box((.29, .02, .20), (x, -.315, 1.11), win, w, .01); ball(.065, (x * 1.3, -.92, .62), mat("emit", (1, .80, .45), emit=9.), w, n=14)
        for sg in (-1, 1): [box((.02, .22, .18), (sg * .42, y, 1.11), win, w, .01) for y in (-.14, .16)]; [box((.02, .13, .13), (sg * .405, .42 + i * .19, .80), win, w, .01) for i in range(3)]
        prism([(-.40, 0), (.40, 0), (.30, .20), (-.30, .20)], .10, STEEL(), w, (0, -.95, .10)); cyl(.07, .16, (0, .55, 1.06), K, w, n=16)
        l = point((0, -1.5, .7), 45, (1, .74, .38), .1, w)
    elif kind == "tank":
        cyl(.36, 1.70, (0, 0, .72), T, w, AXY, 32); [cyl(.368, .05, (0, y, .72), BRASS(), w, AXY, 32) for y in (-.6, 0, .6)]; cyl(.13, .14, (0, 0, 1.12), STEEL(), w, n=20)
    elif kind == "box":
        box((.78, 1.74, .74), (0, 0, .74), T, w, .03); box((.84, 1.80, .06), (0, 0, 1.13), C, w, .02)
        for sg in (-1, 1): [box((.03, .04, .68), (sg * .40, -.75 + i * .30, .74), STEEL(), w, .006) for i in range(6)]; [box((.02, .20, .15), (sg * .405, y, .90), win, w, .01) for y in (-.45, .45)]
    else:
        box((.78, 1.76, .40), (0, 0, .55), C, w, .03); [ball(.24, (.12 * (-1) ** i, -.62 + i * .25, .78), mat("concrete", (.26, .17, .09), .9), w, (1.1, 1, .6), n=12) for i in range(6)]
    return w


def shot_stakes(D, E):
    """Seen from the far side of the track: the lowered arm lies level across the road, the cream car waits behind it, the train comes round the long bend."""
    world((.09, .29, .33), 1.05, (.02, .11, .17)); b, s = E["brakes"], E["slide"]; TS = 1.4; RX = .31
    box((90, 90, .2), (0, 30, -.1), mat("concrete", (.07, .20, .16), .95, scale=2), None, 0)
    # the line as a table of points: skewed over the road in the foreground, round to the right, then winding into the distance
    turns = [(-8, 12), (-2, 26), (0, 30), (5.2, 90), (10, 115), (15, 115), (24, 78), (50, 70)]
    def heading(q):
        for (u, p), (v, r) in zip(turns, turns[1:]):
            if q <= v: return rad(lerp(p, r, clamp((q - u) / (v - u))))
        return rad(turns[-1][1])
    table = [(0., 0.)]
    for i in range(560):
        h = heading(-8 + (i + .5) * .1); table.append((table[-1][0] + .1 * math.cos(h), table[-1][1] + .1 * math.sin(h)))
    ox, oy = RX + .04 - table[80][0], -2.4 - table[80][1]
    def at(q, side=0.):
        u = clamp((q + 8) / .1, 0, 558.99); i = int(u); h = heading(q)
        return (ox + lerp(table[i][0], table[i + 1][0], u - i) + side * math.sin(h), oy + lerp(table[i][1], table[i + 1][1], u - i) - side * math.cos(h))
    BAL, SLP = mat("concrete", (.33, .31, .27), .9, scale=12), mat("wood", (.32, .17, .08), .7)
    for i in range(38): q = -7 + i * 1.35; x, y = at(q); box((1.75, 1.55, .05), (x, y, .02 + .0004 * (i % 2)), BAL, None, 0, (0, 0, heading(q) - math.pi / 2))
    for i in range(74): q = -7 + i * .68; x, y = at(q); box((1.36, .22, .06), (x, y, .065), SLP, None, .008, (0, 0, heading(q) - math.pi / 2))
    for sg in (-1, 1): rope([[(*at(-7 + i * .3, sg * .434), .115) for i in range(174)]], STEEL(), .065, None, strands=1, sides=8)
    for i in range(16):
        x, y = at(6.4 + i * 1.6, 1.25); box((.13, .13, .70), (x, y, .35), cream(), None, .015); ball(.09, (x, y, .75), mat("emit", (1, .60, .20), emit=3.), n=12)
    # road towards the camera, bending away to the left behind the car
    RD = mat("concrete", (.24, .25, .26), .9, scale=8); box((1.30, 13.2, .03), (RX, -2.6, .014), RD, None, 0)
    px, py = RX, 3.9
    for i in range(20):
        q = rad(90 + min(75, i * 7.5)); ln = .5 if i < 11 else 1.
        box((1.30, ln + .22, .03), (px + math.cos(q) * ln / 2, py + math.sin(q) * ln / 2, .0145 + .0003 * i), RD, None, 0, (0, 0, q - math.pi / 2)); px += ln * math.cos(q); py += ln * math.sin(q)
    for x in (-.60, .60): box((.05, 4.6, .02), (RX + x, 1.7, .026), cream(), None, 0)
    box((1.10, .16, .02), (RX, .52, .027), cream(), None, 0)
    dk = empty((*at(0), 0), None, (0, 0, heading(0) - math.pi / 2))
    for x, w in ((0, .74), (-.70, .40), (.70, .40)): [box((w, .30, .07), (x, -.80 + .32 * j, .09), mat("wood", (.40, .22, .10), .7), dk, .01) for j in range(6)]
    # freight train, larger than the car, braking all the way round the bend
    gone = lambda t: 3.4 * t - (.45 * (t - b) ** 2 if t > b else 0)
    shudder = lambda t: .010 * math.sin(t * 60) * smooth(b, b + .1, t); units = []
    for i, k in enumerate(("loco", "box", "tank", "hopper", "box")):
        w = wagon(k); w.scale = (TS, TS, TS); units.append(w); pos = lambda t, i=i: 20.0 - gone(t) + i * 2.02 * TS
        bake(w, loc=lambda t, pos=pos: (*at(pos(t)), .13 + shudder(t)), rot=lambda t, pos=pos: (.020 * smooth(b, b + .25, t), 0, heading(pos(t)) - math.pi / 2))
    for i, n in ((0, 40), (1, 22)):
        for sg in (-1, 1): sparks((sg * .38, -.60, .06), b, D, n, (1, .55, .14), (sg * .75, -.8, .45), 1.8, .30, 10 * i + sg + 1, units[i], .020)
    fl = point((0, -1.0, .25), 0, (1, .50, .14), .15, units[0]); bake_energy(fl, lambda t: smooth(b, b + .1, t) * (60 + 34 * math.sin(t * 47) * math.sin(t * 31)))
    # the shut gate: arm level from the post to its rest on the far kerb
    gx = -1.35; buzz = lambda t: rad(1.0) * abs(ring(t - s, 1., 2.4, 3.))
    gate(buzz, loc=(gx, 0, 1.4), s=.7, cut=False, lamp=lambda t: 1. if math.sin(t * 9) > 0 else 0.)
    fl2 = point((gx - .21, -.05, 2.45), 0, GLOW, .1); bake_energy(fl2, lambda t: 24 if math.sin(t * 9) > 0 else 4)
    box((.10, .11, 1.33), (1.02, 0, .67), STEEL(), None, .012); box((.26, .30, .06), (1.02, 0, .04), DARK(), None, .01); box((.13, .20, .03), (1.02, 0, 1.333), DARK(), None, .008)
    for y in (-.085, .085): box((.11, .03, .20), (1.02, y, 1.41), STEEL(), None, .008)
    for z in (.45, .90): box((.115, .125, .10), (1.02, 0, z), cream(), None, .006)
    # the car and its driver, whole and safe behind the arm
    c, f = car((RX, 2.05, .03), True, None, 0, .8); bake(c, loc=lambda t: (RX, 2.05 + .10 * smooth(b, b + .5, t), .03 + .005 * math.sin(t * 22)))
    bake(f.head, rot=lambda t: (-.04 - .08 * smooth(b, b + .3, t), 0, .25 + .55 * smooth(b - .2, b + .25, t) - .45 * smooth(s + .5, s + 1., t))); f.blink([.7, 2.3, 3.5], lambda t: 1 + .2 * smooth(b, b + .2, t)); f.brow(lambda t: (.03 * smooth(b, b + .25, t), .12 * smooth(b, b + .25, t)))
    # scenery, kept clear of the line and of the road
    for x, y, q in ((-3.7, 3.2, 1.), (-5.2, 5.8, 1.2), (-7.8, 13, 1.4), (-3.9, 17.5, 1.3), (-5.6, 21, 1.5), (-8.5, 19, 1.5), (4.7, 8.6, 1.1), (2.7, 11.8, 1.), (4.4, 16.5, 1.3), (2.0, 17, 1.2), (6.9, 18, 1.5), (3.4, 22, 1.4), (7.2, 25, 1.6), (5.0, 28, 1.6)): pine(x, y, 0, q, (.05, .24, .19))
    for x, y, h in ((-5.8, 11.4, 1.1), (-3.7, 13.6, 1.), (4.7, 12.8, 1.1)): house(x, y, 0, h, (.46, .44, .34))
    bush(-2.7, 1.4, 0, .8, (.08, .26, .15)); bush(-2.5, -.9, 0, .6, (.08, .26, .15)); bush(1.9, -3.9, 0, .7, (.08, .26, .15))
    for i in range(6): ball(1, (-19 + i * 7.5, 42, -.4), mat("vinyl", (.07, .25, .27), .95), scale=(6.5, 3, 5.2 + 1.1 * (i % 3)), n=28)
    area((-6, -7, 9), (-.4, 1, .8), 1500, (1, .82, .60), 3); area((7, -2, 9), (.3, 6, 0), 1200, (.50, .80, 1), 3.5); area((-3, 20, 11), (0, 9, 0), 1300, (.60, .86, 1), 3)
    area((1.6, -5.2, 4.6), (.1, .8, 1.), 280, (1, .88, .70), 1.5); area((4.6, -1.5, 7), (1.4, 8.5, .8), 750, (1, .86, .66), 2); area((0, 24, 14), (0, 42, 3), 1500, (.45, .80, .95), 5)
    dust((0, -2, 2.2), (2, 1.5, 1.2), 14, 5, (1, .85, .6), .008)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.42, -12.0, 6.5), (.12, -11.0, 5.75), k(t)), lambda t: vlerp((.24, 4, 1.2), (.14, 4, .88), k(t)), 45, 9, lambda t: (.2, 1.0, 1.2), shake=.004, seed=15, kick=lambda t: .004 * smooth(b, b + .1, t))


# ---------------------------------------------------------------- story
def transformer(x, y, lit):
    """Pole transformer: ribbed can, lid, insulators, brackets and two amber inspection windows."""
    w = mat("wood", (.26, .13, .055), .7); cyl(.10, 4.5, (x, y, 2.25), w, n=16); T = mat("paint", (.05, .27, .29), .4); cx, cy, cz = x, y - .46, 2.95
    for z in (4.0, 4.3): box((1.7, .10, .11), (x, y, z), w, None, .012)
    for dx in (-.7, -.35, .35, .7): lathe([(.03, 0), (.075, .03), (.05, .07), (.075, .10), (.04, .17), (.001, .18)], cream(), None, (x + dx, y, 4.355), n=16)
    lathe([(.28, -.44), (.33, -.40), (.33, .36), (.36, .38), (.36, .43), (.20, .50), (.001, .52)], T, None, (cx, cy, cz), n=40)
    for i in range(16): q = 2 * math.pi * i / 16; box((.10, .025, .60), (cx + .36 * math.cos(q), cy + .36 * math.sin(q), cz - .04), T, None, .006, (0, 0, q)) if not 4.2 < q < 5.2 else None
    for dx in (-.18, 0, .18): lathe([(.05, 0), (.08, .03), (.045, .07), (.08, .10), (.045, .14), (.075, .17), (.02, .24)], cream(), None, (cx + dx, cy, cz + .46), n=18); tube([(cx + dx, cy, cz + .70), (cx + dx * 1.6, cy + .1, cz + .95), (x + dx * 3.6, y, 4.42)], .014, DARK(), None, 8)
    for z in (-.28, .26): box((.12, .30, .07), (x, y - .14, cz + z), DARK(), None, .01); lathe([(.332, 0), (.345, .02), (.332, .04)], BRASS(), None, (cx, cy, cz + z), n=40)
    for z in (-.10, .10):
        cyl(.085, .05, (cx, cy - .335, cz + z), BRASS(), None, AXY, 28); cyl(.066, .03, (cx, cy - .352, cz + z), mat("vinyl", (.05, .05, .05), .3), None, AXY, 28)
        g = cyl(.064, .03, (cx, cy - .362, cz + z), mat("emit", GLOW, emit=5.), None, AXY, 28); bake(g, scale=lambda t: (1, 1, 1) if lit(t) > .5 else (0, 0, 0))
    l = point((cx, cy - .75, cz), 0, GLOW, .1); bake_energy(l, lambda t: 22 * lit(t)); return (cx, cy, cz)


def shot_story(D, E):
    world((.50, .50, .52), .8, (.10, .24, .40)); fa, lo, wa, ck = E["fault"], E["lower"], E["wait"], E["clock"]
    lit = lambda t: (.85 + .15 * math.sin(t * 9)) if t < fa - .5 else ((1. if math.sin((t - fa) * 40) > -.2 else .2) if t < fa else 0.)
    box((60, 60, .2), (0, 22, -.1), mat("concrete", (.24, .27, .17), .95, scale=3), None, 0); box((1.75, 14, .03), (0, -2.0, .012), mat("concrete", (.19, .20, .21), .9, scale=9), None, 0)
    for x in (-.84, .84): box((.05, 14, .02), (x, -2, .03), cream(), None, 0)
    rails_x(-3.6, 0, -7, 7); W, S = mat("wood", (.28, .15, .065), .6), STEEL()
    # terraces that lift the back of the town
    box((5.2, 6, .55), (3.9, 6.2, .27), mat("concrete", (.40, .35, .27), .9), None, .04); box((5.2, 7, 1.0), (-3.9, 8.0, .5), mat("concrete", (.40, .35, .27), .9), None, .04)
    tx = transformer(-1.7, 2.8, lit); sparks((tx[0] + .1, tx[1] - .2, tx[2] + .55), fa - .08, fa + .30, 46, (1, .62, .22), (.1, -.5, .5), 1.7, .7, 3, size=.010); plume((tx[0], tx[1], tx[2] + .5), .45, 1.2, 10, lambda t: .7 * smooth(fa, fa + .5, t) * (1 - smooth(fa + 1.4, fa + 2.6, t)), "smoke", .6, 6)
    # clock tower
    cx, cy, cz = .78, 4.72, 3.35
    box((1.95, 1.7, 4.5), (cx, cy + .95, 2.25), mat("paint", (.60, .42, .25), .6), None, .04); prism([(-1.15, 0), (1.15, 0), (0, 1.3)], 1.9, mat("paint", (.05, .22, .24), .5), None, (cx, cy + .95, 4.5)); box((2.12, 1.8, .10), (cx, cy + .95, 2.30), cream(), None, .02); box((2.12, 1.8, .10), (cx, cy + .95, 4.42), cream(), None, .02)
    disc(.88, .12, BRASS(), None, (cx, cy + .02, cz)); disc(.79, .14, mat("vinyl", (.86, .80, .66), .5), None, (cx, cy, cz))
    for i in range(12): q = i * math.pi / 6; box((.14 if i % 3 == 0 else .08, .03, .04), (cx + .68 * math.cos(q), cy - .08, cz + .68 * math.sin(q)), DARK(), None, .006, (0, -q, 0))
    turn = lambda t: rad(10 + 2.5 * t + 34 * smooth(wa - .3, ck, t) + 120 * smooth(ck - .15, D + .5, t)); K = mat("vinyl", (.015, .05, .06), .4)
    for ln, wd, y, k in ((.62, .07, -.13, 1.), (.40, .10, -.105, 1 / 12)):
        h = empty((cx, cy + y, cz)); prism([(-wd / 2, -.12), (wd / 2, -.12), (wd * .7, ln * .7), (0, ln), (-wd * .7, ln * .7)], .02, K, h, bevel=.004); bake(h, rot=lambda t, k=k: (0, turn(t) * k + (2.1 if k < 1 else 0), 0))
    disc(.06, .06, BRASS(), None, (cx, cy - .16, cz), 24)
    # homes whose windows go dark with the transformer
    for x, y, z, s, w in ((-3.6, 7.2, 1.0, 1.05, (.32, .44, .42)), (-1.5, 9.4, 1.0, 1.15, (.62, .48, .30)), (3.2, 6.4, .55, 1.05, (.36, .46, .42)), (4.4, 10.5, .5, 1.5, (.62, .50, .34)), (-4.6, 11.5, 1.0, 1.5, (.55, .40, .26))):
        g = house(x, y, z, s, w); bake(g, scale=lambda t, x=x: (1, 1, 1) if lit(t - .03 * abs(x)) > .5 else (0, 0, 0))
    for x, y, z, s in ((-2.9, 2.2, 0, .9), (2.7, 1.9, 0, .8), (-5, 6, 1, 1.1), (5.2, 4.6, .55, 1.), (1.9, 12, 0, 2.2)): pine(x, y, z, s, (.06, .20, .14))
    for x, y in ((-1.5, .9), (1.45, 1.0), (1.7, -.6)): bush(x, y, 0, .8, (.12, .24, .10))
    # control box: the lever trips, then the amber signal runs to every crossing
    bx = empty((1.32, -1.75, 0)); box((.12, .12, .75), (0, .05, .37), DARK(), bx, .01); box((.58, .34, .68), (0, 0, 1.05), cream(), bx, .05); box((.66, .42, .06), (0, 0, 1.42), teal(), bx, .02); box((.26, .03, .44), (-.10, -.175, 1.05), DARK(), bx, .015); disc(.05, .05, BRASS(), bx, (.18, -.18, .90), 6)
    lv = empty((-.10, -.21, 1.05), bx); disc(.055, .06, S, lv); box((.05, .05, .22), (0, 0, .11), BRASS(), lv, .012); ball(.05, (0, 0, .23), K, lv, n=16); bake(lv, rot=lambda t: (0, math.pi * smooth(fa + .12, lo, t) + ring(t - lo, .25, 4, 6), 0))
    pl = cyl(.05, .04, (.18, -.18, 1.18), mat("emit", GLOW, emit=5.), bx, AXY, 20); bake(pl, scale=lambda t: (1, 1, 1) if t > lo else (0, 0, 0)); point((1.2, -2.4, 1.3), 6, AMBER, .1)
    wires = [[(1.32, -1.75, 1.44), (1.32, -1.6, 2.9), (2.45, 3.25, 2.55)], [(1.32, -1.75, 1.44), (1.32, -1.6, 2.9), (-1.7, 2.7, 4.0), (-2.5, 5.3, 3.35)], [(1.32, -1.75, 1.44), (1.32, -1.75, .10), (-.9, -1.45, .06), (-1.5, -1.40, .10)]]
    cyl(.035, 1.5, (1.32, -1.6, 2.17), DARK(), n=12)
    for i, w in enumerate(wires): tube(w, .016, DARK(), None, 8); flow(w, lambda t: smooth(lo - .05, lo + .1, t) * (1 - smooth(lo + 1.9, lo + 2.3, t)), mat("emit", (1, .60, .16), emit=6.), 9, .55, .042, seed=i)
    fall = lambda t, a: rad(90 * (1 - smooth(a, a + 1.25, t)) + 3 * abs(ring(t - a - 1.2, 1., 1.6, 4.)))
    gate(lambda t: fall(t, lo), loc=(-1.65, -1.9, 1.36), s=.68, cut=False); gate(lambda t: fall(t, lo + .55), loc=(2.55, 3.4, 1.75), s=.6, cut=False, yaw=math.pi); gate(lambda t: fall(t, lo + .95), loc=(-2.6, 5.4, 2.2), s=.6, cut=False)
    # the waiting driver
    yy = lambda t: 2.35 - 1.75 * smooth(lo - .2, lo + 1.5, t); c, f = car((0, 2.35, .03), True, lambda t: 2.35 - yy(t)); bake(c, loc=lambda t: (0, yy(t), .03 + .004 * math.sin(t * 25)))
    sag = lambda t: smooth(wa - .55, wa + .15, t); sigh = lambda t: .03 * math.sin(2.4 * (t - wa)) * sag(t)
    bake(f.body, rot=lambda t: (.05 + .33 * sag(t) + sigh(t), 0, 0)); bake(f.head, rot=lambda t: (-.05 - .20 * sag(t), .16 * sag(t) * math.sin(1.7 * (t - wa)), .35 * smooth(lo + .9, lo + 1.5, t) * (1 - sag(t)) - .18 * sag(t) * smooth(ck - .1, ck + .3, t)))
    f.arms(lambda t: (-1.32 - .20 * sag(t), .06)); f.blink([3.9, 5.0, 5.95, 6.45, 7.1], lambda t: 1 - .22 * sag(t)); f.brow(lambda t: (-.012 * sag(t), .22 * sag(t)))
    area((-3.6, -6.5, 5.5), (0, .5, 1.2), 620, (1, .84, .62), 2.2); area((4.2, -5.0, 3.6), (0, .6, 1.2), 330, (.55, .76, 1), 2.4); area((-2.8, -1.2, 5.2), (-1.7, 2.4, 3.0), 150, (1, .86, .68), 1.2); area((.4, -1.2, 6.4), (cx, cy, cz), 260, (1, .88, .70), 1.5); area((0, -4.6, 2.9), (0, .3, 1.4), 90, (1, .90, .78), 1.); area((.5, 9, 9), (0, 3, 1), 600, (1, .66, .40), 3)
    dust((0, -1.5, 2), (2, 1.5, 1.5), 16, 4, (1, .85, .6), .008)
    camera(lambda t: route([(-.4, (-.75, -1.25, 3.35)), (fa + .05, (-1.05, -2.35, 3.15)), (lo + 1.15, (-.25, -9.3, 3.55)), (wa - .6, (.0, -8.0, 3.0)), (wa + .6, (.15, -6.2, 2.5)), (D + .4, (-.12, -5.75, 2.42))], t),
           lambda t: route([(-.4, (-1.62, 2.5, 2.95)), (fa + .05, (-1.58, 2.5, 2.72)), (lo + 1.15, (-.22, .4, 1.45)), (wa - .6, (-.05, .4, 1.30)), (wa + .6, (.10, .4, 1.22)), (D + .4, (.14, .4, 1.34))], t), 45, 6.5,
           lambda t: route([(0, (tx[0], tx[1] - .3, tx[2])), (fa + .1, (tx[0], tx[1] - .3, tx[2])), (lo + 1., (0, -.6, 1.2)), (D, (0, .3, 1.4))], t), shake=.005, seed=21, kick=lambda t: .010 * math.exp(-6 * (t - fa)) if t > fa else 0)


# ---------------------------------------------------------------- close: ends on the first frame of the hook
def shot_close(D, E):
    dusk_place(); g, r = E["glow"], E["rise"]
    a = lambda t: rad(90 - 24 * max(0, (t - r) / (D - r)) ** 3) if t < D else hook_angle(t - D)
    on = lambda t: (.70 + .30 * smooth(g - .1, g + .25, t)) if t < r - .30 else (.9 if t < r and math.sin((t - r) * 38) > -.1 else 0.)
    gate(a, lambda t: 1 - smooth(r, r + .20, t), on)
    l = point((-1.75, -1.35, .75), 26, (1, .52, .16), .12); l2 = point((.1, -1.1, -1.2), 9, (1, .60, .28), .15)
    gl = point((.55, .15, -.45), 0, GLOW, .2); bake_energy(gl, lambda t: 24 * on(t))
    # the car rolls through under the raised arm and passes the camera on the right
    yy = lambda t: 4.6 - 5.4 * t - .35 * t * t; c, f = car((2.45, 4.6, GZ + .04), True, lambda t: 4.6 - yy(t)); bump = lambda t: .05 * math.exp(-((yy(t) + 2.9) / .5) ** 2)
    bake(c, loc=lambda t: (2.45, yy(t), GZ + .04 + bump(t) + .006 * math.sin(t * 30)), rot=lambda t: (.03 * math.sin(yy(t) * 2.4) * bump(t) * 20, 0, 0))
    f.arms(lambda t: {"L": (-1.35, .05), "R": (-1.35, .05)}); f.blink([.35, 1.1]); bake(f.head, rot=lambda t: (0, .05 * math.sin(t * 5), -.30 * smooth(.1, .6, t)))
    plume((2.45, 3.4, GZ + .10), .8, .7, 8, lambda t: .45 * (1 - smooth(.8, 1.8, t)), "steam", .7, 9)
    area((3.4, -5.2, 1.2), (2.4, .5, -1.0), 200, (1, .84, .62), 1.4); dust((-.3, -.8, -.4), (1.4, .6, 1.2), 26, 3, (1, .78, .5), .006)
    k = lambda t: smooth(.15, D, t)
    camera(lambda t: vlerp((-.75, -7.3, -1.45), hook_eye(0), k(t)), lambda t: vlerp((1.02, 0, -.42), hook_target(0), smooth(.05, D - .35, t)), 45, 4.0, lambda t: vlerp((.5, -.1, -.5), slab_centre(rad(66)), k(t)), shake=.003, seed=4)
