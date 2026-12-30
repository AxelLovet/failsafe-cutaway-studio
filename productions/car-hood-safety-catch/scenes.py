"""Scenes of car-hood-safety-catch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
TEAL, SKIN, PI = (.025, .26, .30), (.78, .45, .30), math.pi
HX, HZ, CAUGHT, REST = -2.2, .60, .35, .17          # hood hinge, bar lift when caught, bar lift when the hood just rests
HOOD = [(-2.2, 1.30), (-1.2, 1.26), (-.3, 1.18), (.40, 1.08), (.80, .86), (.95, .45), (.96, .05), (.94, -.34)]
RIB = [(-2.1, 1.17), (-1.2, 1.13), (-.3, 1.06), (.35, .96), (.66, .77), (.80, .45), (.83, .10)]
SHELL = [(.06, 2.0), (-.25, 2.07), (-.80, 2.0), (-1.15, 1.52), (-1.5, 1.32), (-1.66, .95), (-1.6, .42), (-1.2, .34), (.2, .34), (1.1, .34), (1.55, .34), (1.72, .42)]
CAM0, AIM0 = (-.02, -3.6, .22), (-.02, 0, -.12)      # first frame of the film, last frame of the film
COLS = [(.70, .55, .30), (.10, .32, .34), (.75, .68, .52), (.22, .30, .42), (.45, .28, .12), (.30, .42, .30)]
CREAMP = lambda: mat("paint", (.78, .66, .48), .45)
WOOD = lambda: mat("wood", (.34, .17, .07), .5, scale=3)
RUBBER = lambda: mat("vinyl", (.045, .05, .055), .65)

# ---------------------------------------------------------------- drawing helpers
def chaikin(p, k=2):
    for i in range(k):
        q = [p[0]]
        for a, b in zip(p, p[1:]): q += [vlerp(a, b, .25), vlerp(a, b, .75)]
        p = q + [p[-1]]
    return p

def outline(pts, w, w1=None):
    """Closed outline of a thick line in XZ, counter-clockwise."""
    n, up, lo = len(pts), [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1.
        h = lerp(w, w1 or w, i / (n - 1)) / 2; up.append((x - dz / l * h, z + dx / l * h)); lo.append((x + dz / l * h, z - dx / l * h))
    return lo + up[::-1]

def band(pts, w, depth, m, parent=None, loc=(0, 0, 0), k=2, w1=None, bevel=.006):
    return prism(outline(chaikin(pts, k), w, w1), depth, m, parent, loc, bevel=bevel)

def hoop(r, w, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=36):
    o = tube([(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), 0) for i in range(n + 1)], w, m, parent, 10)
    o.location, o.rotation_euler = loc, rot
    return o

def bolt(r, p, parent=None, m=None, h=.05): return cyl(r, h, p, m or BRASS(), parent, (PI / 2, 0, 0), 6)

def track(ks):
    """Piecewise smooth path through [(time, point), ...]."""
    def f(t):
        p = ks[0][1]
        for (a, u), (b, v) in zip(ks, ks[1:]):
            if t >= a: p = vlerp(u, v, smooth(a, b, t))
        return p
    return f

def rig(c, s=1., e=1.):
    x, y, z = c; k = e * s * s
    area((x - 2.6 * s, y - 3.6 * s, z + 2.4 * s), c, 235 * k, (1, .88, .74), 1.3 * s)
    area((x + 3.0 * s, y - 2.8 * s, z + .5 * s), c, 105 * k, (.55, .78, 1), 1.6 * s)
    area((x + .5 * s, y + 1.9 * s, z + 2.4 * s), c, 120 * k, (1, .70, .42), 1.1 * s)

def reach(f, side, target, base, yaw=0., k=1., lean=0.):
    """Aim an arm of a figure (root at base, scale k) at target(t), stretching it slightly like a toy."""
    sx = -.225 if side == "L" else .225
    def v(t):
        p = target(t); dx, dy, dz = [(a - b) / k for a, b in zip(p, base)]
        x, y, z = dx * math.cos(yaw) + dy * math.sin(yaw), -dx * math.sin(yaw) + dy * math.cos(yaw), dz - .5
        y, z = y * math.cos(lean) + z * math.sin(lean), -y * math.sin(lean) + z * math.cos(lean)
        x, z = x - sx, z - .4; l = max(1e-4, math.sqrt(x * x + y * y + z * z))
        return math.asin(clamp(y / l, -1, 1)), math.atan2(-x, -z), clamp(l / .335, .7, 1.95)
    bake(f.arm[side], rot=lambda t: (v(t)[0], v(t)[1], 0), scale=lambda t: (1, 1, v(t)[2]))

# ---------------------------------------------------------------- settings
def window(x, y, z, w, h, sky=(.30, .55, .85), e=1.1):
    box((w, .04, h), (x, y, z), mat("emit", sky, emit=e), None, 0)
    plate(rrect(w + .24, h + .24, .05), rrect(w, h, .03), .16, CREAMP(), None, (x, y - .06, z))
    box((.05, .10, h), (x, y - .05, z), CREAMP(), None, .01); box((w, .10, .05), (x, y - .05, z), CREAMP(), None, .01)
    box((w + .4, .3, .07), (x, y - .14, z - h / 2 - .15), WOOD(), None, .015)

def shelf(x, y, z, w, seed=0, s=1.):
    box((w, .36 * s, .06 * s), (x, y, z), WOOD(), None, .01); rnd = random.Random(seed); a = x - w / 2 + .14 * s
    for sg in (-1, 1): box((.05 * s, .30 * s, .22 * s), (x + sg * w * .4, y + .02, z - .13 * s), DARK(), None, .01)
    while_free = int(w / (.27 * s))
    for i in range(while_free):
        h, c = rnd.uniform(.20, .42) * s, rnd.choice(COLS); p = (a + i * .27 * s, y, z + .03 * s + h / 2)
        if rnd.random() < .5: cyl(.095 * s, h, p, mat("paint", c, .4), n=20); cyl(.10 * s, .03 * s, (p[0], y, z + .04 * s + h), STEEL(), n=20)
        else: box((.17 * s, .24 * s, h), p, mat("paint", c, .5), None, .015); box((.12 * s, .01, h * .4), (p[0], y - .125 * s, p[2]), CREAMP(), None, 0)

def pendant(x, y, z, e=60, top=1.6):
    lathe([(.30, 0), (.27, .06), (.12, .20), (.05, .28)], mat("paint", (.05, .16, .18), .35), None, (x, y, z), n=32)
    cyl(.24, .02, (x, y, z - .012), mat("emit", (1, .72, .38), emit=3.), n=28); cyl(.012, top, (x, y, z + .28 + top / 2), DARK(), n=8); point((x, y, z - .15), e, AMBER, .15)

# ---------------------------------------------------------------- the latch: always the same shapes and colours
def redpath():
    return chaikin([(0, 0), (.12, .14), (.25, .36), (.25, .58)], 2) + [(.055 + .195 * math.cos(math.radians(a)), .70 + .195 * math.sin(math.radians(a))) for a in range(0, 196, 15)]

def redhook(parent, red, loc=(0, -.04, 0)):
    h = empty(loc, parent); S = SAFE(); bake(h, rot=lambda t: (0, red(t), 0))
    prism(outline(redpath(), .13, .10), .12, S, h, bevel=.008); disc(.125, .14, S, h)
    band([(0, 0), (.12, -.17), (.30, -.34)], .085, .10, S, h); disc(.075, .17, S, h, (.30, 0, -.34), 28)
    return h

def latch(r, red, grey=None):
    """Bracket, axle, vermilion second hook with lever and spring; grey main latch behind it. Pivot at the origin of r."""
    prism([(-.42, -.40), (.12, -.40), (.14, .10), (.0, .16), (-.16, .12), (-.34, -.12)], .04, DARK(), r, (0, .30, 0))
    for p in ((-.30, -.30), (.02, -.30)): bolt(.04, (p[0], .26, p[1]), r)
    h = redhook(r, red); cyl(.055, .56, (0, .08, 0), BRASS(), r, (PI / 2, 0, 0), 24); bolt(.085, (0, -.135, 0), r, STEEL()); cyl(.03, .03, (0, -.175, 0), BRASS(), r, (PI / 2, 0, 0), 16)
    box((.72, .04, .08), (.38, .30, .08), STEEL(), r, .01); box((.05, .04, .50), (.725, .30, .30), STEEL(), r, .01); box((.035, .50, .27), (.725, .08, .42), STEEL(), r, .012)
    cyl(.05, .10, (.67, -.04, .42), DARK(), r, (0, PI / 2, 0), 16)
    c = spring(.10, .39, 6, mat("metal", (.62, .65, .68), .22), .019, r, (.705, -.04, .42), (0, -PI / 2, 0))
    bake(c, scale=lambda t: (1, 1, (.70 - .31 * math.cos(red(t)) - .42 * math.sin(red(t))) / .39))
    if grey:
        g = empty((0, .15, 0), r); G = mat("metal", (.58, .60, .62), .3); bake(g, rot=lambda t: (0, grey(t), 0))
        p = chaikin([(0, 0), (-.11, .10), (-.17, .26), (-.17, .38)], 2) + [(-.02 + .15 * math.cos(math.radians(a)), .40 + .15 * math.sin(math.radians(a))) for a in range(180, 30, -15)]
        prism(outline(p, .11, .09), .10, G, g, bevel=.008); disc(.115, .11, G, g); bolt(.035, (-.17, -.06, .28), g)
    return h

def striker(g):
    """Dark bar with its leg, hanging from the hood. Section view: the front leg is cut away."""
    box((.36, .30, .04), (0, .36, 1.03), STEEL(), g, .01); box((.10, .06, .62), (0, .42, .72), DARK(), g, .012)
    cyl(.05, .64, (0, .11, .42), DARK(), g, (PI / 2, 0, 0), 24); cyl(.034, .012, (0, -.212, .42), BRASS(), g, (PI / 2, 0, 0), 20)
    for x in (-.13, .13): cyl(.03, .05, (x, .28, 1.0), BRASS(), g, n=6)

def hood(r, lift, y1=1.6, col=TEAL):
    h = empty((HX, 0, HZ), r); bake(h, rot=lambda t: (0, -lift(t) / 2.2, 0)); g = empty((-HX, 0, -HZ), h); yc, dy = (y1 - .35) / 2, y1 + .35
    band(HOOD, .075, dy, mat("paint", col, .3), g, (0, yc, 0)); band(HOOD, .045, .02, BRASS(), g, (0, -.357, 0)); band(RIB, .03, dy * .86, mat("metal", (.45, .48, .50), .4), g, (0, yc, 0)); striker(g)
    band([(-2.2, .60), (-2.14, .95), (-2.05, 1.2)], .10, .10, STEEL(), g, (0, .1, 0))
    for x in (-.62, -1.0): box((.24, .34, .40), (x, -.08, .93), DARK(), g, .02); bolt(.035, (x, -.26, .98), g)
    for x, z in ((-1.6, 1.13), (-.3, 1.03), (.5, .86)): bolt(.028, (x, -.24, z), g)
    return g

def nose(r, lift, red, grey, y1=1.6, full=True, col=TEAL):
    """Front end of the car in section, nose to the right, pivot of the hooks at the origin of r."""
    yc, dy = (y1 - .35) / 2, y1 + .35; h = latch(r, red, grey); g = hood(r, lift, y1, col)
    plate(rrect(.44, .50, .07), rrect(.32, .38, .05), dy * .97, STEEL(), r, (-.25, yc, -.62), .008); plate(rrect(.42, .48, .07), rrect(.34, .40, .05), .02, BRASS(), r, (-.25, -.36, -.62), .004)
    box((.80, .70, .06), (-.82, .05, .31), STEEL(), r, .015); band([(-1.16, .30), (-1.14, -.35), (-1.0, -.60), (-.44, -.62)], .07, .60, DARK(), r, (0, .05, 0))
    for x, q in ((-.62, .718), (-1.0, .545)):
        b = lathe([(.12, 0), (.15, .03), (.15, .08), (.115, .12), (.115, .16), (.145, .20), (.145, .26), (.105, .30), (.105, .35), (.13, .39), (.13, .50), (.09, .56)], RUBBER(), r, (x, -.08, .34), n=28)
        def sq(t, q=q): return min(1., (.39 + q * lift(t)) / .56)
        bake(b, scale=lambda t, sq=sq: (sq(t) ** -.8, sq(t) ** -.8, sq(t))); cyl(.17, .025, (x, -.08, .35), BRASS(), r, n=28); bolt(.03, (x, -.31, .31), r)
    band([(.93, -.46), (1.01, -.58), (1.03, -.80), (.97, -1.02)], .075, dy, mat("paint", col, .3), r, (0, yc, 0)); band([(.93, -.46), (1.01, -.58), (1.03, -.80), (.97, -1.02)], .045, .02, BRASS(), r, (0, -.357, 0))
    cyl(.03, dy, (.93, yc, -.45), STEEL(), r, (PI / 2, 0, 0), 14)
    if full:
        box((.30, 1.7, 1.0), (.24, .70, -1.42), DARK(), r, .02)
        for i in range(11): box((.32, .03, .025), (.24, -.16, -.98 - i * .088), BRASS(), r, .004)
        for sg in (0, 1): box((.36, 1.75, .07), (.24, .70, -.90 - sg * 1.02), STEEL(), r, .015)
        box((3.6, .08, 3.2), (-1.0, 1.72, -.55), mat("paint", (.10, .27, .29), .5), r, 0)
        for x in (-2.0, -1.3, -.6, .1): box((.09, .06, 2.4), (x, 1.66, -.4), mat("paint", (.07, .20, .22), .5), r, .02)
        box((1.0, .7, 1.1), (-1.75, 1.0, -.55), mat("metal", (.36, .38, .40), .4), r, .05)
        for i in range(5): box((1.04, .74, .035), (-1.75, 1.0, -.90 + i * .18), DARK(), r, .01)
        cyl(.13, .12, (-1.75, .9, .06), BRASS(), r, n=24); lathe([(.22, 0), (.24, .05), (.24, .38), (.10, .46), (.10, .52)], mat("vinyl", (.72, .74, .66), .4), r, (-.62, 1.2, -.42), n=28); cyl(.13, .09, (-.62, 1.2, .14), DARK(), r, n=20)
        tube([(-1.3, .8, -.2), (-.9, .75, -.15), (-.6, .8, -.8), (.1, .7, -.95)], .075, RUBBER(), r); tube([(-1.9, .75, -1.1), (-1.0, .6, -1.25), (.1, .6, -1.7)], .085, RUBBER(), r)
        tube([(-2.3, .20, .10), (-1.3, .20, .12), (-.6, .20, .22), (-.19, .16, .28)], .028, mat("metal", (.5, .52, .54), .35), r)
    return h, g

# ---------------------------------------------------------------- the toy car and its driver
def wheel(parent, x, y, z=.32, r=.32, spin=None):
    e = empty((x, y, z), parent); a = (PI / 2, 0, 0)
    lathe([(r * .55, -.09), (r * .92, -.09), (r, -.05), (r, .05), (r * .92, .09), (r * .55, .09)], RUBBER(), e, rot=a, n=40)
    lathe([(r * .30, .10), (r * .62, .10), (r * .66, .085), (r * .62, .07)], CREAMP(), e, rot=a, n=36); lathe([(.001, .13), (r * .20, .12), (r * .24, .09)], BRASS(), e, rot=a, n=24)
    for i in range(6): q = i * PI / 3; cyl(r * .055, .03, (r * .44 * math.cos(q), -.11, r * .44 * math.sin(q)), STEEL(), e, a, 8)
    if spin: bake(e, rot=lambda t: (0, spin(t), 0))
    return e

def car(c, lift, red, grey, spin=None):
    """Hero car cut open along its length, nose to +X. Driver sits at (-.25, .45, .30)."""
    P, B, I = mat("paint", TEAL, .3), BRASS(), mat("vinyl", (.66, .52, .36), .55); r = empty((1.35, .12, .72), c); r.scale = (.42, .42, .42); h, g = nose(r, lift, red, grey, 2.0, False)
    band(SHELL, .075, .96, P, c, (0, .48, 0)); band(SHELL, .04, .02, B, c, (0, -.008, 0))
    prism([(-1.6, .42), (.42, .38), (.42, 1.24), (-1.48, 1.28)], .05, I, c, (0, .94, 0)); box((1.5, .05, .06), (-.4, .90, 1.20), WOOD(), c, .01); box((.55, .10, .07), (-.35, .87, .98), P, c, .02); cyl(.035, .05, (.12, .89, 1.02), B, c, (PI / 2, 0, 0), 16)
    for a, b in (((.42, 1.24), (.07, 1.99)), ((-.72, 1.24), (-.66, 2.0))): band([a, b], .06, .06, P, c, (0, .93, 0), 0)
    band([(.42, 1.27), (.08, 1.99)], .025, .90, glassy((.65, .86, .92), .16), c, (0, .48, 0), 0); band([(.42, 1.27), (.08, 1.99)], .04, .03, B, c, (0, 0, 0), 0)
    band([(.42, 1.25), (.47, .85), (.42, .37)], .05, .92, DARK(), c, (0, .48, 0)); box((1.95, .9, .04), (-.55, .47, .40), mat("vinyl", (.16, .10, .06), .9), c, .01)
    prism([(.14, 1.09), (.42, 1.02), (.42, 1.29), (.18, 1.27)], .64, WOOD(), c, (0, .62, 0), bevel=.02)
    for x in (.24, .33): cyl(.035, .02, (x, .295, 1.17), CREAMP(), c, (PI / 2, 0, 0), 20); hoop(.036, .007, B, c, (x, .285, 1.17), (PI / 2, 0, 0), 20)
    hoop(.16, .02, DARK(), c, (.06, .56, 1.16), (0, -1.1, 0)); tube([(.06, .56, 1.16), (.24, .56, 1.08)], .022, STEEL(), c); ball(.04, (.06, .56, 1.16), B, c, n=14)
    L = mat("vinyl", (.46, .22, .09), .5); box((.64, .62, .17), (-.28, .46, .595), L, c, .05); box((.16, .62, .78), (-.62, .46, 1.02), L, c, .06, (0, -.12, 0)); box((.12, .34, .22), (-.71, .46, 1.52), L, c, .05, (0, -.12, 0)); box((.5, .5, .12), (-.3, .46, .47), DARK(), c, .02)
    for i in range(3): box((.02, .60, .012), (-.42 + i * .16, .46, .684), mat("vinyl", (.30, .13, .05), .6), c, .003)
    box((.42, .46, .30), (.76, .66, .60), mat("metal", (.36, .38, .40), .4), c, .03); [box((.44, .48, .02), (.76, .66, .52 + i * .07), DARK(), c, .005) for i in range(4)]; cyl(.05, .06, (.76, .55, .78), B, c, n=20)
    tube([(.90, .5, .72), (1.02, .45, .80), (1.10, .5, .55)], .035, RUBBER(), c)
    for x in (.80, -1.05):
        wheel(c, x, -.12, spin=spin); arc = [(x + .385 * math.cos(math.radians(a)), .32 + .385 * math.sin(math.radians(a))) for a in range(5, 178, 12)]; prism(outline(arc, .055), .24, P, c, (0, -.07, 0), bevel=.006)
    ball(.10, (1.77, .74, .50), mat("emit", (1, .78, .45), emit=2.), c, (.5, 1, 1), n=20); hoop(.105, .018, B, c, (1.78, .74, .50), (0, PI / 2, 0), 24); tube([(1.80, .0, .33), (1.83, .5, .33), (1.80, .95, .33)], .04, STEEL(), c)
    f = sit(person((-.25, .45, .30), parent=c, yaw=PI / 2, **HERO)); strap([[(.16, -.05, .95), (.02, -.265, .75), (-.17, -.24, .50)]], .06, mat("vinyl", (.16, .18, .20), .7), f.root, across=(1, 0, 0)); ball(.035, (-.17, -.25, .51), B, f.root, n=12)
    return f, r

# ---------------------------------------------------------------- front view, used by the hook and the closing shot
def tug_hand(gap):
    """Two big fingers under the hood's edge, palm, cuff and sleeve of the hero."""
    h = empty((0, 0, 0)); K = mat("vinyl", SKIN, .42); bake(h, loc=lambda t: (0, 0, gap(t) - .28))
    for x in (-.50, -.20):
        tube([(x, .16, .148), (x, -.12, .145), (x, -.34, .03), (x * .95, -.46, -.32), (x * .92, -.48, -.80)], .125, K, h, 24); ball(.125, (x, .16, .148), K, h, n=24)
    ball(.34, (-.33, -.50, -.97), K, h, (1.05, .72, .98)); tube([(-.10, -.52, -1.0), (.10, -.58, -.74), (.13, -.52, -.46)], .105, K, h, 20); ball(.105, (.13, -.52, -.46), K, h, n=20)
    C = mat("vinyl", HERO["coat"], .5); tube([(-.37, -.5, -1.12), (-.50, -.52, -1.25)], .285, mat("vinyl", HERO["shirt"], .6), h, 28)
    tube([(-.46, -.52, -1.22), (-.80, -.60, -1.46), (-1.25, -.55, -.95), (-1.33, -.48, .30)], .27, C, h, 28); ball(.27, (-1.33, -.48, .30), C, h)

def front(gap, glow):
    """Nose of the hero car seen from the front: hood edge, gap, grille, lamps, windshield, house behind."""
    world((.32, .42, .50), .65, (.50, .68, .85)); P, S, B = mat("paint", TEAL, .3), STEEL(), BRASS()
    r = empty((0, .985, 0), None, (0, 0, -PI / 2)); g = empty((0, 0, .62), r); bake(g, loc=lambda t: (0, 0, gap(t) + .34))
    band(HOOD, .075, 5.2, P, g); box((.05, 5.2, .05), (.968, 0, -.31), S, g, .015)
    for y in (-1.15, 1.15): band(HOOD, .12, .07, P, g, (0, y, 0))
    b = empty((.985, .36, .20), g, (0, 0, PI / 2)); disc(.135, .05, B, b); disc(.105, .07, CREAMP(), b); prism([(0, .08), (-.07, -.05), (0, -.02), (.07, -.05)], .09, B, b, bevel=.004)
    box((5.2, .20, .16), (0, .11, -.08), P, None, .03); box((5.2, .06, .03), (0, .0, -.02), S, None, .01); box((5.2, .05, 1.3), (0, .40, -.80), DARK(), None, 0)
    for i in range(6): box((2.1, .07, .06), (0, .05, -.29 - i * .155), S, None, .02)
    for x in (-1.08, -.54, 0, .54, 1.08): box((.05, .06, .98), (x, .10, -.66), S, None, .015)
    for sg in (-1, 1):
        box((1.45, .36, 1.2), (sg * 1.85, .19, -.76), P, None, .08); o = (sg * 1.55, -.02, -.62)
        lathe([(.30, .0), (.40, .02), (.42, .08), (.36, .13), (.33, .12)], S, None, o, (PI / 2, 0, 0)); ball(.33, (o[0], -.10, o[2]), mat("emit", (1, .82, .52), emit=1.3), None, (1, .35, 1)); box((1.0, .8, .2), (sg * 1.3, .9, -2.0), DARK(), None, .05)
    tube([(-2.6, .0, -1.5), (-1.8, -.2, -1.5), (1.8, -.2, -1.5), (2.6, .0, -1.5)], .13, S); box((5.0, .3, .3), (0, .3, -1.6), P, None, .05)
    for x in (-2.0, 2.0): cyl(.65, .5, (x, 1.3, -1.45), RUBBER(), None, (0, PI / 2, 0))
    box((5.0, .08, 1.9), (0, 1.75, .30), mat("paint", (.05, .16, .18), .5), None, 0); box((5.0, .4, .3), (0, 1.0, -.62), S, None, .04); tube([(-2.2, 1.45, .10), (-.6, 1.40, .22), (.8, 1.45, .08), (2.2, 1.4, .2)], .05, RUBBER())
    for x in (-1.1, -.75, .95, 1.3): bolt(.05, (x, 1.69, .22))
    plate(rrect(4.5, 1.7, .25), rrect(4.0, 1.3, .18), .16, P, None, (0, 3.5, 2.55)); box((4.0, .03, 1.3), (0, 3.5, 2.55), glassy((.62, .84, .92), .30), None, 0); box((4.6, 2.6, .18), (0, 4.7, 3.42), P, None, .08); box((4.4, .1, 1.6), (0, 5.9, 2.5), P, None, 0)
    lr = empty((.36, .48, -.47)); lr.scale = (.85, .85, .85); hit = lambda t: smooth(.395, .42, gap(t)); latch(lr, lambda t: .035 * (1 - hit(t)))
    s = empty((0, 0, 0), lr); bake(s, loc=lambda t: (0, 0, CAUGHT - (.42 - gap(t)) / .85)); striker(s)
    box((16, 18, .2), (0, 3, -2.2), mat("concrete", (.34, .32, .29), .85, scale=3), None, 0); box((16, .2, 5.4), (0, 8.0, .5), mat("concrete", (.72, .58, .38), .85, scale=2), None, 0); window(2.2, 7.85, 1.6, 1.5, 1.6); box((3.0, .1, 3.8), (-2.2, 7.86, -.2), WOOD(), None, .02)
    area((-2.4, -3.8, 2.6), (0, 0, .1), 290, (1, .91, .80), 1.5); area((3.0, -3.2, .4), (0, 0, 0), 120, (.62, .82, 1), 1.6); area((.5, -2.4, .12), (.36, .48, .14), 11, (1, .85, .65), .3); area((0, 3.2, 6.5), (0, 7.9, 1.5), 420, (1, .92, .8), 2.5)
    l = point((.80, .26, .15), 0, AMBER, .06); bake_energy(l, lambda t: 4 + 9 * glow(t)); q = point((-.05, 1.05, .22), 0, AMBER, .1); bake_energy(q, lambda t: 7 + 10 * glow(t))
    tug_hand(gap)

def shot_hook(D, E):
    j, rv = E["jerk"], E["reveal"]
    def gap(t):
        if t < j: return .28 + .045 * abs(math.sin(5.2 * t)) * (1 - smooth(j - .18, j - .04, t))
        return .28 + .14 * smooth(j, j + .09, t) - abs(ring(t - j - .09, .06, 3.2, 5)) - .022 * abs(math.sin(4.2 * (t - j))) * smooth(j + .6, j + .9, t)
    front(gap, lambda t: smooth(j, rv + .25, t)); dust((.2, -.5, .3), (.8, .3, .7), 14, col=(1, .8, .5), size=.005)
    camera(track([(0, CAM0), (j + .1, (.0, -3.42, .20)), (D, (.42, -2.25, .24))]), track([(0, AIM0), (j + .1, (.02, 0, -.09)), (D, (.27, .1, .03))]), 45, 5., lambda t: (0, lerp(-.05, .42, smooth(j, rv, t)), .1), shake=.003, kick=lambda t: .03 * math.exp(-8 * (t - j - .06)) if t > j + .06 else 0)

# ---------------------------------------------------------------- cable
def shot_cable(D, E):
    # one picture for cause and effect: hand on the handle at the left, cable, big grey latch closed over the striker at the right
    world((.05, .14, .16), .8, (.12, .30, .34)); p, rl = E["pull"], E["release"]
    stage((.30, .17, .08), (.07, .24, .27), 3.2, -1.55); window(-2.35, 3.05, 1.75, 1.5, 1.5, (.95, .62, .30), 1.0); shelf(.35, 2.9, 1.75, 2.6, 3, 1.25); shelf(.35, 2.9, 2.75, 2.6, 8, 1.25); pendant(-.75, 2.0, 2.95, 45)
    for x in (-3.6, -1.25, 1.95): box((.14, .1, 8), (x, 3.06, 1.5), mat("paint", (.05, .17, .19), .5), None, .01)
    # hood pressed fully down until the claw is clear, then a small rise that stays far below the curl of the second hook
    up = rl + .30; shut = -.08; lift = lambda t: shut + .08 * smooth(up, up + .16, t) + ring(t - up - .16, .014, 2.6, 4)
    strain = lambda t: smooth(p + .45, rl - .15, t) * (1 - smooth(rl, rl + .05, t))
    turn = lambda t: -.010 * strain(t) * (1 + math.sin(38 * t)) - .74 * smooth(rl, rl + .32, t) + ring(t - rl - .32, .05, 3, 5)
    r = short_nose(lift, lambda t: .008 * wob(t, 3, 2)); pin = big_latch(r, turn, (-.007, .42 + shut)); f, base, k = short_cabin()
    # the pull: most of it at once, the last bit when the latch gives way
    pl = lambda t: .78 * smooth(p - .02, p + .28, t) + .22 * smooth(rl, rl + .30, t) - .05 * math.exp(-((t - p + .12) / .07) ** 2)
    hp = lambda t: vlerp((-1.50, -.04, .94), (-1.83, -.04, .81), pl(t))
    reach(f, "L", hp, base, PI / 2, k); reach(f, "R", lambda t: (-1.63, .62, 1.13 + .01 * wob(t, 5, 2)), base, PI / 2, k)
    h = empty((0, 0, 0)); bake(h, loc=hp); cyl(.036, .27, (.045, -.01, .015), CREAMP(), h, (PI / 2, 0, 0), 18); [ball(.040, (.045, y, .015), BRASS(), h, n=14) for y in (-.15, .13)]
    G = mat("metal", (.66, .68, .70), .3); mouth = (-1.30, -.05, 1.0)
    stretch(lambda t: (hp(t)[0] + .045, hp(t)[1] - .01, hp(t)[2] + .015), lambda t: mouth, .017, G)
    box((.13, .13, .13), (-1.27, -.05, 1.0), DARK(), None, .02); hoop(.040, .012, BRASS(), None, (-1.342, -.05, .99), (0, PI / 2, 0), 18)
    # clear sleeve with the grey cable inside, swinging out in front of the section and down to its bracket beside the latch
    path = [tuple(q) for q in chaikin([(-1.27, -.05, 1.0), (-1.08, -.10, .98), (-.97, -.44, .84), (-.98, -.50, .56), (-.92, -.50, .30), (-.72, -.50, .215)], 3)]
    tube(path, .018, G); tube(path, .046, glassy((.70, .82, .85), .26))
    ln = [0.]
    for a, b in zip(path, path[1:]): ln.append(ln[-1] + math.dist(a, b))
    def at(u):
        s = clamp(u) * ln[-1]; i = max(j for j in range(len(ln) - 1) if ln[j] <= s + 1e-9); return vlerp(path[i], path[i + 1], clamp((s - ln[i]) / max(1e-6, ln[i + 1] - ln[i])))
    for i in range(8): o = ball(.031, (0, 0, 0), BRASS(), n=12); bake(o, loc=lambda t, i=i: at(.20 + i * .108 - .16 * pl(t)))
    for u in (.30, .55, .80): ball(.058, at(u), DARK(), None, (1, 1, .6), n=16)
    box((.045, .27, .17), (-.735, -.41, .225), STEEL(), None, .010); hoop(.050, .012, BRASS(), None, (-.708, -.50, .213), (0, PI / 2, 0), 18)
    stretch(lambda t: (-.72, -.50, .213), pin, .017, mat("metal", (.74, .76, .78), .3)); o = ball(.034, (0, 0, 0), BRASS(), n=14); bake(o, loc=lambda t: vlerp((-.72, -.50, .213), pin(t), .82))
    # a warm glint runs down the cable and reaches the latch exactly at the release
    on = lambda t: smooth(p + .02, p + .12, t) * (1 - smooth(rl, rl + .12, t)); go = lambda t: clamp((t - p - .04) / (rl - p - .04))
    e = empty((0, 0, 0)); bake(e, loc=lambda t: at(go(t) / .8) if go(t) < .8 else vlerp(path[-1], pin(t), (go(t) - .8) / .2))
    o = ball(.050, (0, 0, 0), mat("emit", (1, .62, .22), emit=5.), e, n=16); bake(o, scale=lambda t: (max(.001, on(t)),) * 3); l = point((0, -.16, 0), 0, AMBER, .05, e); bake_energy(l, lambda t: 6 * on(t))
    bake(f.head, rot=lambda t: (.14 * smooth(.05, p, t) - .08 * smooth(rl, rl + .3, t), 0, -.22 + .10 * smooth(p, p + .3, t))); f.blink([.22, 1.25]); f.brow(lambda t: (.02 * smooth(p, p + .2, t), .1)); bake(f.body, rot=lambda t: (.05 - .13 * smooth(p, p + .28, t), 0, 0))
    rig((-.4, 0, .4), 1.35, 1.08); point((-1.55, -.75, 1.95), 16, AMBER, .15); point((-.10, -1.15, .75), 12, (1, .88, .70), .15); point((.30, .55, .20), 9, AMBER, .12); dust((-.4, -.9, .7), (1.3, .3, .9), 16)
    a0, a1 = p + .02, 1.04                                                       # the camera is on the closed latch well before the release
    camera(track([(0, (-1.02, -6.9, 1.20)), (a0, (-.95, -6.45, 1.10)), (a1, (-.24, -4.25, .52)), (rl, (-.17, -4.10, .48)), (D, (.02, -3.72, .40))]),
           track([(0, (-.90, 0, .40)), (a0, (-.86, 0, .40)), (a1, (-.08, 0, -.08)), (rl, (-.07, 0, -.07)), (D, (-.10, 0, -.02))]), 45, 5., lambda t: (lerp(-.9, 0, smooth(a0, a1, t)), -.35, .3), shake=.004,
           kick=lambda t: .012 * math.exp(-9 * (t - up - .1)) if t > up + .1 else 0)

# ---------------------------------------------------------------- pop
def shot_pop(D, E):
    world((.30, .22, .14), .6, (.45, .36, .26)); p, c = E["popup"], E["caught"]
    stage((.30, .16, .07), (.55, .38, .20), 4.2, -2.1); window(1.75, 4.0, 1.5, 1.5, 1.9, (.95, .80, .52), 1.1); shelf(-1.6, 3.8, 1.9, 2.8, 5, 1.4); shelf(-1.6, 3.8, 3.0, 2.8, 6, 1.4)
    for i in range(12): box((.04, .03, 7), (-4 + i * .75, 4.08, 1), WOOD(), None, 0)
    def lift(t):
        if t < p: return .008 * abs(math.sin(16 * t)) * smooth(0, p, t)
        if t < c: return .15 * smooth(p, p + .16, t) + ring(t - p - .16, .035, 2.6, 4) * (1 - smooth(1.2, 1.6, t)) + (CAUGHT - .15) * clamp((t - p - .3) / (c - p - .3)) ** 2.4
        return CAUGHT - .13 * abs(math.sin((t - c) * 9.5)) * math.exp(-4.2 * (t - c))
    hit = lambda t: math.exp(-7 * (t - c)) if t >= c else 0
    r = empty((0, 0, 0)); nose(r, lift, lambda t: -.05 * hit(t) * math.cos(30 * (t - c)) + .012 * wob(t, 2, 2), lambda t: -.62 * smooth(p - .28, p + .02, t))
    sparks((0, -.18, .80), c, c + .05, 18, (1, .62, .25), (0, -.5, .5), 1.3, .6, 4, size=.006); dust((-.3, -.7, .6), (1.2, .25, .8), 24, col=(1, .8, .5), size=.006)
    rig((-.1, 0, .4), 1.05, 1.05); point((-.2, -.7, .55), 9, (1, .85, .65), .15); l = point((.45, -.45, .85), 0, AMBER, .08); bake_energy(l, lambda t: 5 + 5 * smooth(1.4, c, t) + 22 * hit(t)); point((-.9, 1.2, .7), 18, AMBER, .2)
    camera(track([(0, (-1.25, -3.5, .75)), (p + .5, (-.95, -3.7, .80)), (c - .1, (-.10, -3.05, .62)), (D, (.20, -3.35, .55))]), track([(0, (-.62, 0, .42)), (p + .5, (-.45, 0, .42)), (c - .1, (.08, 0, .50)), (D, (.14, 0, .42))]), 45, 5., shake=.004, kick=lambda t: .035 * hit(t) + (.02 * math.exp(-8 * (t - p)) if p <= t < c else 0))

# ---------------------------------------------------------------- wind
def fan(x, y, z, yaw, s=1.):
    r = empty((x, y, z), None, (0, 0, yaw)); r.scale = (s, s, s); b = empty((0, 0, 0), r); bake(b, rot=lambda t: (0, 17 * t, 0)); C, B = CREAMP(), BRASS()
    for i in range(4): q = i * PI / 2; e = empty((0, 0, 0), b, (0, q, 0)); prism([(.06, -.05), (.34, -.20), (.58, -.12), (.60, .10), (.36, .17), (.06, .05)], .025, mat("paint", (.30, .52, .54), .35), e, rot=(.25, 0, 0))
    cyl(.12, .20, (0, 0, 0), B, b, (PI / 2, 0, 0)); cyl(.17, .34, (0, .30, 0), C, r, (PI / 2, 0, 0))
    for k, y0 in ((.70, .0), (.70, .14), (.52, -.12), (.32, -.16), (.14, -.18)): hoop(k, .016, STEEL(), r, (0, y0, 0), (PI / 2, 0, 0))
    for i in range(16): q = i * PI / 8; tube([(.10 * math.cos(q), -.18, .10 * math.sin(q)), (.45 * math.cos(q), -.15, .45 * math.sin(q)), (.70 * math.cos(q), 0, .70 * math.sin(q))], .009, STEEL(), r, 6)
    tube([(0, .30, -.12), (0, .30, -.9), (0, .30, -z / s + .06)], .06, B, r); lathe([(.42, 0), (.42, .05), (.30, .11), (.08, .16)], C, r, (0, .30, -z / s))

def shot_wind(D, E):
    world((.03, .10, .12), .75, (.08, .24, .28)); s, h, g = E["slip"], E["hold"], E["ghost"]
    box((14, 5.2, .24), (0, .9, -.125), WOOD(), None, .04); box((14, 2.0, .015), (0, .40, .002), mat("concrete", (.10, .125, .135), .8), None, 0); [box((.42, .07, .01), (-5 + i * .85, -.40, .015), CREAMP(), None, .003) for i in range(13)]; box((14, .05, .02), (0, 1.33, .012), CREAMP(), None, 0)
    box((16, .2, 12), (0, 5.2, 2), mat("concrete", (.06, .22, .26), .85, scale=2), None, 0); box((14, 5, .2), (0, 1, -2.6), WOOD(), None, 0)
    for i, (w, hh) in enumerate(((.20, 1.5), (.26, 1.7), (.18, 1.35), (.30, 1.6), (.22, 1.75))): box((w, .9, hh), (-2.35 + i * .31, 2.7, hh / 2), mat("paint", COLS[i], .5), None, .02); box((w + .01, .92, .06), (-2.35 + i * .31, 2.7, hh * .8), BRASS(), None, .005)
    for x, y in ((-.55, 1.95), (.35, 2.2), (-3.0, 1.8)): cyl(.05, .4, (x, y, .2), WOOD(), n=12); [lathe([(.36 - k * .09, 0), (.001, .5)], mat("vinyl", (.16, .36, .24), .6), None, (x, y, .32 + k * .27), n=20) for k in range(3)]
    fan(2.35, 2.05, 1.45, -1.05, 1.15); pendant(-1.2, 3.2, 3.5, 90)
    cx = lambda t: -1.55 + 1.10 * (1 - (1 - clamp(t / D)) ** 2); c = empty((0, 0, 0)); bake(c, loc=lambda t: (cx(t), 0, .008 * abs(wob(t, 4, 5))))
    def lift(t):
        fl = .022 * math.sin(23 * t) * smooth(s + .2, s + .5, t) * (1 - .75 * smooth(h, h + .3, t))
        return min(CAUGHT, .19 * smooth(s + .10, s + .26, t) + .17 * smooth(h - .30, h, t) + fl - abs(ring(t - h, .07, 3, 5)))
    f, r = car(c, lift, lambda t: ring(t - h, .05, 5, 6), lambda t: -.64 * smooth(s - .06, s + .14, t) + .03 * math.sin(30 * t) * (1 - smooth(s - .1, s, t)), lambda t: cx(t) / .32)
    base = (-.25, .45, .30); [reach(f, k, lambda t, y=y: (.05, y, 1.14 + .012 * wob(t, y, 3)), base, PI / 2) for k, y in (("L", .43), ("R", .69))]
    bake(f.head, rot=lambda t: (.05 + .06 * smooth(s, s + .3, t), 0, -.30 * smooth(h, h + .4, t))); f.blink([.4, 1.9, 3.7], lambda t: 1 + .22 * smooth(s, s + .2, t) * (1 - smooth(h + .4, h + .8, t))); f.brow(lambda t: (.03 * smooth(s, s + .2, t), .15))
    # full-size ghost of the hood, hinged at the base of the windshield: swings up in front of the glass, holds, fades in steps
    gz = HOOD[0][1]; gh = empty((HX, 0, gz), r); bake(gh, rot=lambda t: (0, -.14 - 1.74 * smooth(g, g + .38, t) + ring(t - g - .38, .06, 2.5, 5), 0))
    top = [(x - HX, z - gz) for x, z in chaikin(HOOD, 2)]; skirt = [(x - HX, z - gz) for x, z in chaikin([(.70, -.30), (.62, .25), (.25, .70), (-.40, .84), (-1.2, .92), (-2.2, .95)], 2)]; shape = top + skirt
    gf, gl = own("ghostfill", (.62, .88, 1.), .14, .9, .4), own("ghostline", (.78, .95, 1.), .42, 1.5, .4); ghost = []
    for k in range(3):
        off = D - .26 + k * .075
        for y in (-.42 - k * .004, 1.98 + k * .004): ghost.append((tube([(x, y, z) for x, z in shape + [shape[0]]], .034 + .002 * k, gl, gh, 8), off))
        for x, z in (top[0], top[len(top) * 3 // 5], top[-1]): ghost.append((tube([(x, -.42, z), (x, 1.98, z)], .026 + .002 * k, gl, gh, 8), off))
        if k < 2: ghost.append((prism(shape[::-1], .02, gf, gh, (0, -.42 + .03 * k, 0), bevel=0), off)); ghost.append((prism(outline(top, .03 + .01 * k), 2.36, gf, gh, (0, .78, 0), bevel=0), off))
    for o, off in ghost: o.visible_shadow = False; show_from(o, g - .04, off)
    rnd = random.Random(7); wm = own("windribbon", (.80, .92, .95), .42, .45, .5)
    for i in range(13):
        y, z, ph = (-.32 if i % 2 else 1.25) + rnd.uniform(-.05, .15), rnd.uniform(1.0, 1.75), i / 13; o = strap([[(-.55 + k * .18, 0, .055 * math.sin(k * 1.25 + i)) for k in range(7)]], .055, wm, None, .008)
        def u(t, ph=ph): return (t * .72 + ph) % 1
        def loc(t, y=y, z=z, u=u, i=i): x = lerp(2.5, -2.7, u(t)); return (x, y, z + .75 * smooth(cx(t) + 1.7, cx(t) + .1, x) + .06 * math.sin(5 * t + i))
        bake(o, loc=loc, rot=lambda t, u=u: (0, .45 * math.sin(PI * clamp(u(t) * 1.6 - .1)), 0), scale=lambda t, u=u: (max(.001, min(1, u(t) * 7, (1 - u(t)) * 6) * (1 - .45 * smooth(g - .2, g + .1, t))),) * 3)
    rig((.2, 0, 1.0), 1.35, 1.1); area((-1, 1.8, 5.5), (0, 5.1, 2.0), 330, (.55, .85, .95), 2.5); q = point((0, 0, 0), 12, (1, .82, .60), .12); bake(q, loc=lambda t: (cx(t) + 1.35, -.75, 1.10)); w = point((0, 0, 0), 9, AMBER, .15); bake(w, loc=lambda t: (cx(t) - .1, -.1, 1.78))
    ofs = track([(0, (1.05, -5.7, 1.95)), (s, (1.25, -4.5, 1.55)), (h, (1.30, -3.35, 1.25)), (g + .25, (.95, -5.2, 1.85)), (D, (.85, -5.5, 1.95))]); aim = track([(0, (.75, .2, 1.05)), (s, (.95, .1, .92)), (h, (1.12, .1, .86)), (g + .25, (.58, .2, 1.34)), (D, (.55, .2, 1.36))])
    camera(lambda t: (ofs(t)[0] + cx(t), ofs(t)[1], ofs(t)[2]), lambda t: (aim(t)[0] + cx(t), aim(t)[1], aim(t)[2]), 45, 4.5, shake=.004, kick=lambda t: .015 * math.exp(-8 * (t - h)) if t > h else 0)

# ---------------------------------------------------------------- spring
def shot_spring(D, E):
    world((.30, .48, .68), .75, (.45, .68, .95)); a, b, m = E["press"], E["reach"], E["move"]
    box((26, .2, 16), (0, 11, 3), mat("emit", (.26, .52, .82), emit=.9), None, 0); box((24, 18, .2), (0, 4, -2.2), mat("concrete", (.30, .31, .32), .85), None, 0); box((24, 1.2, .25), (0, 5.2, -2.0), mat("concrete", (.58, .54, .47), .85), None, .03)
    for x, w, hh, c in ((1.9, 2.0, 4.0, (.80, .62, .38)), (4.0, 2.0, 3.2, (.62, .70, .66)), (-.4, 2.2, 4.8, (.74, .70, .60)), (-2.8, 2.3, 3.8, (.70, .50, .30))):
        box((w, 1.5, hh), (x, 7.4, -2 + hh / 2), mat("paint", c, .6), None, .03); prism([(-w * .58, 0), (w * .58, 0), (0, .8)], 1.7, mat("paint", (.16, .20, .24), .6), None, (x, 7.4, hh - 2)); [box((.42, .06, .62), (x + q * w * .25, 6.62, z), mat("emit", (1, .78, .46), emit=1.1), None, .01) for q in (-1, 1) for z in (hh - 2.8, hh - 4.0) if z > -1.6]
    cyl(.05, 4.4, (2.05, 4.8, .1), DARK(), n=14); ball(.22, (2.05, 4.8, 2.4), mat("emit", (1, .85, .55), emit=2.), n=20); lathe([(.26, 0), (.10, .14)], DARK(), None, (2.05, 4.8, 2.52), n=24)
    push_ = lambda t: smooth(m, m + .24, t); red = lambda t: (.30 + .05 * math.sin(9 * t)) * (1 - smooth(a, a + .08, t)) + abs(ring(t - a - .08, .10, 3.5, 6)) + .47 * push_(t) + .05 * smooth(m - .45, m - .30, t) * (1 - smooth(m - .22, m - .05, t))
    lift = lambda t: REST - .03 * smooth(m - .2, m, t) + .85 * smooth(m + .22, D + .12, t) + .006 * wob(t, 6, 3)
    r = empty((0, 0, 0)); nose(r, lift, red, lambda t: -.62)
    K, C = mat("vinyl", SKIN, .42), mat("vinyl", HERO["coat"], .5); h = empty((2.4, 0, 0)); con = b + .85
    def tip(t):
        an = red(t); px, pz = .30 * math.cos(an) - .34 * math.sin(an), -.30 * math.sin(an) - .34 * math.cos(an)
        touch = (px + .155, -.05, pz + .025); return vlerp((2.1, -.30, -.20), touch, smooth(b - .25, con, t))
    bake(h, loc=tip, rot=lambda t: (0, -.10 + .04 * math.sin(7 * t) * (1 - smooth(con - .3, con, t)), 0)); tube([(0, 0, 0), (.35, 0, .012), (.80, 0, 0)], .085, K, h, 22); ball(.085, (0, 0, 0), K, h, n=22); ball(.25, (.96, .02, -.02), K, h, (1.0, .92, .92))
    for i in range(3): ball(.095, (.80 + i * .015, .02 + .02 * i, -.09 - i * .055), K, h, (1.1, 1.5, .8), n=18)
    tube([(1.02, -.20, .06), (.86, -.27, .07), (.72, -.24, .05)], .07, K, h); ball(.07, (.72, -.24, .05), K, h, n=16); tube([(1.12, .02, -.01), (1.26, .02, .0)], .235, mat("vinyl", HERO["shirt"], .6), h, 26); tube([(1.22, .02, 0), (1.9, .02, .06), (3.6, .02, .2)], .22, C, h, 26)
    rig((.2, 0, .3), 1.0, 1.15); point((.10, -.75, .55), 7, (1, .86, .68), .12); point((.45, .55, .55), 10, AMBER, .12); l = point((.55, -.5, .25), 0, AMBER, .07); bake_energy(l, lambda t: 2 + 7 * math.exp(-((t - a - .1) / .25) ** 2) + 7 * smooth(m, m + .3, t)); dust((.2, -.7, .4), (.8, .2, .7), 14, col=(1, .9, .7), size=.005)
    camera(track([(0, (.75, -2.55, .75)), (b, (1.0, -2.75, .42)), (m, (1.15, -3.0, .12)), (D, (1.0, -3.6, .22))]), track([(0, (.26, 0, .46)), (b, (.32, 0, .28)), (m, (.33, 0, .16)), (D, (.28, 0, .26))]), 45, 5., lambda t: (.2, -.05, .3), shake=.004, kick=lambda t: .012 * math.exp(-9 * (t - a - .06)) if t > a + .06 else 0)

# ---------------------------------------------------------------- rule
def shot_rule(D, E):
    world((.42, .34, .24), .6, (.60, .52, .40)); lw, bl = E["law"], E["block"]; th = -.95; O = (0, -.30, .66)
    stage((.32, .17, .08), (.74, .60, .40), 3.0); window(1.25, 2.86, 2.75, 1.1, 1.5); shelf(-1.1, 2.7, 2.35, 1.9, 12, 1.1); shelf(-1.1, 2.7, 3.15, 1.9, 15, 1.1); box((10, .06, 1.2), (0, 2.88, .6), WOOD(), None, .01)
    for i in range(12): box((.05, .05, 1.1), (-2.75 + i * .5, 2.83, .6), mat("wood", (.22, .10, .04), .5, scale=3), None, .01)
    box((2.9, 1.7, .10), (0, .10, .58), WOOD(), None, .03); [box((.80, 1.4, .52), (sg * .95, .15, .27), mat("wood", (.24, .11, .045), .5, scale=3), None, .02) for sg in (-1, 1)]; [ball(.035, (sg * .95, -.58, z), BRASS(), n=14) for sg in (-1, 1) for z in (.17, .40)]; [box((.70, .03, .20), (sg * .95, -.56, z), WOOD(), None, .015) for sg in (-1, 1) for z in (.15, .40)]
    B = empty(O, None, (th, 0, 0)); box((2.08, .05, 1.32), (0, .04, .62), mat("wood", (.42, .24, .10), .5, scale=3), B, .015); box((2.08, .12, .05), (0, -.03, -.04), BRASS(), B, .01); box((1.6, .06, .70), (0, .62, .90), DARK(), None, .02)
    def bw(p): return (O[0] + p[0], O[1] + p[1] * math.cos(th) - p[2] * math.sin(th), O[2] + p[1] * math.sin(th) + p[2] * math.cos(th))
    rx = lambda t: lerp(-.88, .97, smooth(-.16, .52, t)); PA, IN = mat("vinyl", (.90, .84, .70), .85), mat("vinyl", (.03, .13, .17), .7)
    e = empty((-.98, 0, .61), B); box((1.96, .012, 1.22), (.98, 0, 0), PA, e, 0); bake(e, scale=lambda t: ((rx(t) + .98) / 1.96, 1, 1)); ro = empty((0, -.05, .61), B); bake(ro, loc=lambda t: (rx(t), -.055, .61), rot=lambda t: (0, 0, rx(t) / .055)); cyl(.055, 1.24, (0, 0, 0), PA, ro, n=24); [cyl(.03, .05, (0, 0, z), WOOD(), ro, n=14) for z in (-.64, .64)]
    def seen(x): return min([k / 48 for k in range(48) if rx(k / 48) >= x - .02] + [.62])
    def q(p): return (p[0] * .5 - .02, p[1] * .5 + .10)
    def ink(pts, w=.022, m=None): o = prism(outline(pts, w), .008, m or IN, B, (0, -.012, 0), bevel=0); show_from(o, seen(max(p[0] for p in pts))); return o
    sh = [q(p) for p in chaikin(SHELL, 2)]; [ink(sh[i:i + 4]) for i in range(0, len(sh) - 1, 3)]; ink([q((.42, 1.27)), q((1.0, 1.24))]); ink([q((1.0, 1.24)), q((1.5, 1.14)), q((1.72, .9)), q((1.76, .55))]); ink([q((.42, 1.27)), q((.44, .36))], .014); ink([q((-.70, 2.0)), q((-.70, .4))], .014); ink([q((-1.5, 1.27)), q((.42, 1.27))], .014)
    ink([q((.40, 1.30)), q((.09, 1.96))], .04, mat("vinyl", (.35, .66, .80), .4))
    for x in (.80, -1.05):
        a = q((x, .32)); o = disc(.165, .012, IN, B, (a[0], -.016, a[1])); show_from(o, seen(a[0] + .1)); o = disc(.10, .012, PA, B, (a[0], -.024, a[1])); show_from(o, seen(a[0] + .1)); o = disc(.035, .012, IN, B, (a[0], -.032, a[1])); show_from(o, seen(a[0] + .1))
    a = q((-.25, 1.62)); parts = [disc(.13, .010, mat("vinyl", SKIN, .7), B, (a[0], -.014, a[1])), prism([(-.10, -.30), (.10, -.30), (.07, -.11), (-.07, -.11)], .010, mat("vinyl", HERO["coat"], .7), B, (a[0], -.012, a[1]), bevel=0), prism(outline([(.135 * math.cos(k * .3), .135 * math.sin(k * .3)) for k in range(2, 11)], .05), .010, mat("vinyl", (.09, .045, .02), .7), B, (a[0], -.02, a[1]), bevel=0)] + [disc(.020, .010, IN, B, (a[0] + x, -.022, a[1] + .01), 20) for x in (.03, .092)]
    [show_from(o, seen(a[0] + .1)) for o in parts]
    # paper hood: flips right over the windshield and the driver's eyes, stays there, folds back, later tries again and is stopped by the red cut-out
    OP, f0, f1, b0, b1 = 3.0, lw - .20, lw + .16, 1.90, 2.24
    fa = lambda t: OP * smooth(f0, f1, t) - abs(ring(t - f1, .10, 2.5, 7)) * (t < b0) - OP * smooth(b0, b1, t) + .13 * smooth(bl + .32, bl + .42, t) + ring(t - bl - .42, .045, 4, 4)
    pv = q((.42, 1.28)); F = empty((pv[0], -.04, pv[1]), B); bake(F, loc=lambda t: (pv[0], -.038 - .10 * math.sin(PI * clamp(fa(t) / OP)), pv[1]), rot=lambda t: (0, -fa(t), 0)); hp = [(0, 0), (0, -.36), (.62, -.36), (.67, -.20), (.60, -.05), (.35, 0)]; o = prism(hp, .010, mat("vinyl", (.05, .36, .40), .7), F, bevel=0); show_from(o, .42)
    for ln in ([(.04, -.05), (.34, -.045), (.57, -.09), (.62, -.20)], [(.05, -.31), (.58, -.31)]): o = prism(outline(ln, .014), .006, PA, F, (0, -.009, 0), bevel=0); show_from(o, .42)
    o = cyl(.022, .03, (0, -.01, 0), BRASS(), F, (PI / 2, 0, 0), 16); show_from(o, .42)
    rc = lambda t: (lerp(1.16, .765, smooth(2.22, 2.58, t)), -.055 - .03 * smooth(2.18, 2.28, t) * (1 - smooth(2.5, 2.6, t)), .43); R = empty(rc(0), B); bake(R, loc=rc, rot=lambda t: (0, ring(t - bl - .42, .05, 4, 5), 0)); rp = [(x * .40, z * .40) for x, z in redpath()]
    prism(outline(rp, .055, .042), .014, SAFE(), R, bevel=.002); disc(.052, .016, SAFE(), R); prism(outline([(0, 0), (.05, -.07), (.12, -.135)], .036), .014, SAFE(), R, bevel=.002); disc(.018, .03, BRASS(), R)
    sp = track([(0, (.80, -.010, 1.10)), (bl - .42, (.80, -.010, 1.10)), (bl - .16, (.58, -.40, 1.04)), (bl, (.56, -.014, 1.02)), (bl + .16, (.56, -.014, 1.02)), (bl + .50, (.74, -.34, 1.10)), (D, (.78, -.30, 1.12))]); s = empty(sp(0), B, (PI / 2, 0, 0)); bake(s, loc=sp)
    cyl(.105, .04, (0, 0, .02), RUBBER(), s); cyl(.115, .06, (0, 0, .07), WOOD(), s); lathe([(.05, .10), (.035, .16), (.045, .21), (.075, .27), (.06, .33), (.001, .35)], WOOD(), s); hoop(.112, .010, BRASS(), s, (0, 0, .10))
    for o in (hoop(.09, .008, IN, B, (.56, -.012, 1.02), (PI / 2, 0, 0)), prism(outline([(-.045, .005), (-.012, -.035), (.055, .045)], .022), .008, IN, B, (.56, -.012, 1.02), bevel=0)): show_from(o, bl + .02)
    base, k, lean = (0, 1.18, .30), 1.3, .32; rt = empty(base); rt.scale = (k, k, k); f = person((0, 0, 0), (.10, .26, .42), hair=(.30, .28, .26), style="bun", parent=rt, shirt=(.82, .76, .64)); f.body.rotation_euler = (lean, 0, 0); box((1.2, .8, .30), (0, 1.2, .15), WOOD(), None, .02)
    [hoop(.066, .008, BRASS(), f.head, (x, -.305, .262), (PI / 2, 0, 0), 24) for x in (-.105, .105)]; tube([(-.04, -.31, .27), (.04, -.31, .27)], .007, BRASS(), f.head)
    def flap(t):
        x = fa(t); u = clamp(x / OP); px, pz = lerp(.40, .58, u), lerp(-.02, -.35, u)      # slides along the edge to the far top corner, so the arm never hides the covered eyes
        return bw((pv[0] + px * math.cos(x) - pz * math.sin(x), -.10, pv[1] + px * math.sin(x) + pz * math.cos(x)))
    lh = lambda t: vlerp(vlerp(bw((-.80, -.05, 1.15)), flap(t), smooth(f0 - .24, f0, t)), bw((-.62, -.05, 1.12)), smooth(b1, b1 + .28, t))
    def rh(t): roll = bw((rx(t), -.10, 1.18)); c = rc(t); cut = bw((c[0] + .05, -.12, c[2] + .10)); z = sp(t); st = bw((z[0], z[1] - .30, z[2])); return vlerp(vlerp(roll, cut, smooth(1.88, 2.20, t)), st, smooth(bl - .56, bl - .40, t))
    reach(f, "L", lh, base, 0, k, lean); reach(f, "R", rh, base, 0, k, lean)
    bake(f.head, rot=lambda t: (.10 + .28 * smooth(bl - .10, bl + .05, t) * (1 - smooth(bl + .25, bl + .5, t)) + .03 * math.sin(3 * t) - .12 * smooth(lw, lw + .3, t) * (1 - smooth(1.8, 2.1, t)), .06 * math.sin(1.7 * t), .22 * smooth(2.0, 2.45, t) - .15 * smooth(lw, lw + .3, t) * (1 - smooth(1.8, 2.1, t)))); f.blink([.40, 2.05, 3.6], lambda t: 1 + .2 * smooth(lw + .1, lw + .3, t) * (1 - smooth(1.7, 2.0, t))); f.brow(lambda t: (.03 * smooth(lw + .1, lw + .3, t) * (1 - smooth(1.7, 2.0, t)), -.12 * smooth(2.5, 3, t)))
    lathe([(.16, 0), (.16, .03), (.04, .06)], BRASS(), None, (-1.24, .35, .63)); tube([(-1.24, .35, .66), (-1.28, .40, 1.3), (-1.10, .32, 1.72)], .02, BRASS()); lathe([(.22, 0), (.10, .17), (.05, .20)], mat("paint", (.08, .30, .30), .35), None, (-1.06, .30, 1.58), (0, .3, 0)); ball(.07, (-1.05, .30, 1.57), mat("emit", (1, .78, .45), emit=4.), n=16); point((-1.0, .22, 1.45), 22, AMBER, .1)
    cyl(.09, .22, (1.25, .25, .74), mat("paint", (.08, .30, .30), .35)); [cyl(.014, .38, (1.25 + .04 * math.cos(i * 1.6), .25 + .04 * math.sin(i * 1.6), .95), mat("paint", COLS[i], .5), None, (.12 * math.sin(i), .14 * math.cos(i * 2), 0), 8) for i in range(4)]
    rig((0, 0, 1.2), 1.15, .95); area((0, .2, 4.2), (0, 2.9, 2.2), 130, (1, .9, .75), 1.6); dust((0, -.8, 1.6), (1, .3, .8), 12)
    camera(track([(0, (-.45, -4.05, 2.95)), (lw + .3, (-.18, -3.65, 2.85)), (2.3, (.22, -3.45, 2.75)), (D, (.42, -3.75, 2.60))]), track([(0, (0, .3, 1.18)), (lw + .3, (-.03, .3, 1.18)), (2.3, (.10, .25, 1.16)), (D, (.08, .3, 1.22))]), 45, 6., shake=.004, kick=lambda t: .02 * math.exp(-9 * (t - bl)) if t > bl else 0)

# ---------------------------------------------------------------- recall
def sedan(parent, loc, s, col, lift=None):
    """Closed four-door toy sedan, nose to +X, with a hinged hood over its engine."""
    r = empty(loc, parent); r.scale = (s, s, s); P, S, G = mat("paint", col, .28), STEEL(), own("sedanglass", (.12, .27, .33), 1, .04, .08)
    prism([(-1.72, .34), (1.66, .34), (1.74, .58), (1.66, .76), (.68, .80), (.62, .98), (-1.2, .98), (-1.66, .90)], 1.4, P, r, bevel=.035); prism([(-1.12, .97), (.62, .97), (.18, 1.43), (-.72, 1.43)], 1.18, G, r, bevel=.02)
    band([(-1.24, .97), (-.76, 1.46), (.20, 1.46), (.68, .97)], .075, 1.26, P, r, k=1); box((.07, 1.24, .48), (-.28, 0, 1.2), P, r, .01); box((.80, 1.0, .10), (1.14, 0, .81), DARK(), r, .02); [box((.12, .5, .08), (.92 + i * .2, 0, .88), S, r, .02) for i in range(3)]
    h = empty((.66, 0, .92), r); band([(0, .03), (.45, .02), (.85, -.03), (1.05, -.15)], .06, 1.36, P, h); band([(.02, .0), (.45, -.02), (.82, -.07)], .03, 1.1, DARK(), h)
    if lift: bake(h, rot=lambda t: (0, -lift(t), 0))
    for y in (-.71, .71):
        for x in (-.28, .55, -1.1): box((.014, .012, .52), (x, y, .70), DARK(), r, 0)
        for x in (-.12, -.92): box((.16, .035, .035), (x, y, .86), S, r, .01)
        box((3.3, .03, .04), (0, y, .52), S, r, .01); wheel(r, 1.08, y * .97, .30, .30); wheel(r, -1.08, y * .97, .30, .30); ball(.10, (1.67, y * .74, .66), mat("emit", (1, .88, .62), emit=1.6), r, (.6, 1.3, .7), n=16); box((.05, .24, .10), (-1.69, y * .74, .76), mat("vinyl", (.75, .42, .10), .3), r, .02)
    [box((.04, .62, .025), (1.725, 0, .50 + i * .055), S, r, .005) for i in range(4)]; box((.10, 1.42, .10), (1.70, 0, .40), S, r, .03); box((.10, 1.42, .10), (-1.72, 0, .42), S, r, .03)
    return r

def shot_recall(D, E):
    world((.26, .24, .20), .65, (.42, .40, .34)); ru, lf = E["rust"], E["lift"]; SV = (.56, .59, .60)
    stage((.34, .32, .29), (.62, .52, .36), 5.4, 0, "concrete"); [box((1.0, .05, .42), (-4.5 + i * 1.04, 5.27, .25 + j * .46), mat("paint", (.12, .34, .36) if (i + j) % 2 else (.16, .40, .41), .35), None, .02) for i in range(10) for j in range(3)]
    window(-1.9, 5.25, 3.5, 1.6, 1.5); shelf(2.2, 5.0, 2.1, 2.2, 21, 1.3)
    for x in (-1.75, 2.35): box((.26, .30, 4.6), (x, 3.7, 2.3), mat("paint", (.72, .52, .14), .4), None, .03); box((.5, .8, .08), (x, 3.7, .04), DARK(), None, .02)
    up = empty((.3, 3.7, 1.75)); bake(up, loc=lambda t: (.3, 3.7, 1.70 + .55 * smooth(-.2, 1.9, t))); sedan(up, (0, 0, 0), .92, SV); box((4.1, .16, .12), (0, -.35, .20), DARK(), up, .02); box((4.1, .16, .12), (0, .35, .20), DARK(), up, .02); [box((.34, .9, .30), (x, 0, .22), STEEL(), up, .03) for x in (-2.05, 2.05)]
    box((3.6, 1.5, .10), (0, .02, .65), WOOD(), None, .02); [box((.14, .14, .62), (x, y, .31), WOOD(), None, .02) for x in (-1.4, 1.4) for y in (-.5, .55)]; box((3.2, .06, .22), (0, -.66, .50), WOOD(), None, .01); [ball(.03, (x, -.70, .50), BRASS(), n=12) for x in (-.8, .0, .8)]
    # enlarged latch on a wooden stand, its striker sliding on two brass rods
    L = empty((.42, -.05, 1.12)); L.scale = (.78, .78, .78); box((1.30, .80, .13), (.16, .10, -.47), mat("wood", (.20, .09, .035), .45, scale=3), L, .03); [cyl(.03, 2.35, (x, .52, .74), BRASS(), L, n=16) for x in (-.26, .26)]; box((.70, .12, .10), (0, .52, 1.93), WOOD(), L, .02); [bolt(.035, (x, -.32, -.47), L) for x in (-.4, .7)]
    red = lambda t: .015 * wob(t, 3, 2) + ring(t - 1.55, .06, 5, 6) + .50 * smooth(ru - .10, ru + .45, t) + .020 * math.sin(40 * t) * smooth(ru - .1, ru, t) * (1 - smooth(ru + .4, ru + .5, t)); t0 = lf - .62
    def bl(t): return .02 + (CAUGHT - .02) * smooth(1.10, 1.55, t) - abs(ring(t - 1.55, .08, 3, 5)) * (t < 2.3) - .33 * smooth(2.15, 2.6, t) + .98 * smooth(t0, lf, t)
    h = latch(L, red); s = empty((0, 0, 0), L); bake(s, loc=lambda t: (0, 0, bl(t))); striker(s); box((.66, .10, .14), (0, .52, 1.03), STEEL(), s, .02)
    # rust: a thin ragged skin that follows the hook, thickest round the pivot, spreading outwards; vermilion stays visible between the patches
    rnd = random.Random(9); RU = [mat("concrete", c, .95, scale=sc) for c, sc in (((.23, .092, .030), 16.), ((.15, .062, .026), 22.), ((.30, .125, .036), 19.))]; PIT = mat("concrete", (.055, .026, .016), .98, scale=20.)
    P = chaikin(redpath(), 1); n = len(P); hub = [(.105 * math.cos(math.radians(a)), .105 * math.sin(math.radians(a))) for a in range(130, 415, 9)]; lev = chaikin([(0, 0), (.12, -.17), (.30, -.34)], 3)
    def spread(o, st, d=.55): bake(o, scale=lambda t: (lambda g: (g, 1, g))(max(.001, smooth(st, st + d, t))))
    spread(crust(hub, 0, len(hub) - 1, -1.10, 1., .026, .026, .150, RU[1], h, rnd), ru - 1.05); spread(crust(hub, 6, 19, -1.0, .5, .026, .026, .156, RU[0], h, rnd), ru - .85)
    spread(crust(lev, 5, 13, -1.06, 1.06, .0425, .0425, .108, RU[0], h, rnd), ru - .80); spread(crust(lev, 13, 18, -1.06, .2, .0425, .0425, .107, RU[2], h, rnd), ru - .55)
    for i0, i1, lo, hi, dp, k in ((5, 19, -1.07, 1.07, .130, 0), (8, 16, -.6, .75, .137, 1), (17, 27, -.05, 1.07, .129, 2), (20, 31, -1.07, -.15, .131, 0), (29, 37, .05, 1.07, .130, 1), (35, 45, -1.07, .10, .129, 2), (39, 44, -.9, -.2, .135, 1), (47, 54, -.1, 1.07, .130, 0), (52, 58, -1.07, .15, .129, 2)):
        spread(crust(P, i0, min(i1, n - 2), lo, hi, .065, .050, dp, RU[k], h, rnd), ru - .95 + .85 * i0 / n)
    for i in range(46):                                                          # small flakes and dark pits lying in the surface
        j = int((rnd.random() ** 1.6) * (n - 8)) + 4; x, z = P[j]; near = math.hypot(x, z) < .15; x, z = x + rnd.uniform(-.042, .042), z + rnd.uniform(-.03, .03); w = rnd.uniform(.007, .013) if i % 2 else rnd.uniform(.012, .022); ph = rnd.uniform(0, 6)
        poly = [(w * rnd.uniform(.6, 1.2) * math.cos(ph + 6.2832 * q / 7), w * rnd.uniform(.6, 1.2) * math.sin(ph + 6.2832 * q / 7)) for q in range(7)]
        o = prism(poly, .006, PIT if i % 2 else RU[i % 3], h, (x, -.079 if near else -.069, z), (0, 0, 0) if i % 2 else (rnd.uniform(-.25, .25), 0, rnd.uniform(-.25, .25)), bevel=0); spread(o, ru - .65 + .70 * j / n, .35)
    for i in range(16): x, v = rnd.uniform(-.1, .35), rnd.uniform(0, .9); o = ball(.008, (0, 0, 0), RU[2], L, n=6); bake(o, loc=lambda t, x=x, v=v: (x, -.13, max(-.40, .75 - 2.2 * max(0, t - ru - v * .8) ** 2)), scale=lambda t, v=v: (1, 1, 1) if t > ru + v * .8 else (.001, .001, .001))
    ho = lambda t: .62 * smooth(lf, lf + .85, t) + ring(t - lf - .8, .04, 2, 3) + .015 * math.sin(20 * t) * smooth(lf - .35, lf, t) * (1 - smooth(lf, lf + .2, t)); sedan(None, (-.50, -.32, .715), .29, SV, ho); box((1.15, .55, .025), (-.50, -.32, .71), mat("paint", (.10, .30, .32), .5), None, .01)
    base, k, lean = (-.38, .92, .28), 1.2, .20; rt = empty(base); rt.scale = (k, k, k); f = person((0, 0, 0), (.12, .36, .40), skin=(.55, .30, .18), hair=(.03, .018, .012), pants=(.10, .16, .22), parent=rt, shirt=(.75, .68, .52)); box((1.1, .7, .28), (-.38, .95, .14), DARK(), None, .02)
    lk = lambda t: smooth(lf - .05, lf + .35, t); bake(f.body, rot=lambda t: (lean + .02 * math.sin(2 * t), 0, 0)); bake(f.head, rot=lambda t: (.14 + .10 * smooth(ru - .6, ru, t) + .10 * lk(t), .08 * math.sin(1.4 * t), lerp(.55, -.12, lk(t)) - .25 * (1 - smooth(.1, .8, t))))
    f.blink([.7, 2.3, 4.0], lambda t: 1 + .16 * smooth(ru, ru + .3, t) + .32 * smooth(lf + .1, lf + .3, t)); f.brow(lambda t: (.015 * smooth(ru, ru + .3, t) + .045 * smooth(lf + .1, lf + .3, t), .12 + .16 * lk(t))); bake(f.mouth, scale=lambda t: (1.2, .4, .35 + .85 * smooth(lf + .1, lf + .35, t)))
    tr = lambda t: vlerp((.02, .30, 1.50 + .05 * math.sin(2.4 * t)), (-.05, .42, 1.42), lk(t)); reach(f, "R", tr, base, 0, k, lean); reach(f, "L", lambda t: vlerp((-.82, .30, 1.0), (-.78, .22, 1.36), lk(t)), base, 0, k, lean)
    tc = empty((0, 0, 0), None, (0, 0, .9)); bake(tc, loc=lambda t: (tr(t)[0] + .03, tr(t)[1] - .06, tr(t)[2])); cyl(.028, .20, (0, -.05, 0), DARK(), tc, (PI / 2, 0, 0), 16); lathe([(.028, 0), (.05, .06)], BRASS(), tc, (0, -.15, 0), (PI / 2, 0, 0), n=20); cyl(.044, .01, (0, -.215, 0), mat("emit", (1, .85, .55), emit=6.), tc, (PI / 2, 0, 0), 18)
    for i in range(3): e = empty((1.02 + i * .13, -.42, .715), None, (PI / 2, 0, .2 * i)); band([(0, -.16), (0, .14)], .035, .02, STEEL(), e, k=0); hoop(.035, .012, STEEL(), e, (0, 0, .17), (PI / 2, 0, 0), 16)
    rig((.1, 0, 1.4), 1.1, 1.0); area((.3, 1.2, 4.6), (.3, 4.6, 2.2), 330, (1, .90, .74), 2.2); l = point((.30, -.62, 1.75), 0, AMBER, .1); bake_energy(l, lambda t: 6 + 5 * smooth(2.2, ru, t)); pendant(-.95, 1.7, 3.0, 45, 2.4); dust((.1, -.6, 1.5), (1, .3, .8), 14)
    camera(track([(0, (-.25, -5.0, 2.15)), (1.5, (.30, -4.55, 1.95)), (ru - .1, (.80, -2.75, 1.72)), (lf - .10, (.62, -2.65, 1.78)), (lf + .65, (-.55, -3.35, 1.72)), (D, (-.38, -3.0, 1.66))]), track([(0, (.08, .4, 1.48)), (1.5, (.10, .3, 1.38)), (ru - .1, (.45, 0, 1.40)), (lf - .10, (.44, 0, 1.52)), (lf + .65, (-.32, .1, 1.34)), (D, (-.36, .1, 1.36))]), 45, 5., shake=.004)

# ---------------------------------------------------------------- close, looping into the hook
def shot_close(D, E):
    rf, th = E["refuse"], E["thank"]; back = D - 1.0
    def gap(t):
        if t < rf: return .28 + .045 * abs(math.sin(5.2 * t)) * (1 - smooth(rf - .18, rf - .04, t))
        held = .42 * smooth(rf, rf + .09, t) + .28 * (1 - smooth(rf, rf + .09, t)) - abs(ring(t - rf - .09, .06, 3.2, 5)) - .015 * abs(math.sin(4 * (t - rf))) * smooth(rf + .6, rf + .9, t)
        return lerp(held, .28, smooth(back - .05, back + .35, t)) + .045 * abs(math.sin(5.2 * (t - D))) * smooth(back + .3, back + .45, t)
    front(gap, lambda t: smooth(rf, th + .8, t) * (1 - smooth(back, D - .1, t))); dust((.2, -.5, .3), (.8, .3, .7), 14, col=(1, .8, .5), size=.005)
    rt = empty((-1.6, -.9, -2.1)); rt.scale = (3, 3, 3); f = person((0, 0, 0), parent=rt, yaw=1.05, **HERO); f.arm["R"].scale = (.001, .001, .001); f.pose((.25, .15), (0, .2))
    nod = lambda t: smooth(th - .02, th + .22, t) * (1 - smooth(th + .36, th + .62, t)); away = lambda t: smooth(th + .55, th + 1.2, t)
    bake(f.body, rot=lambda t: (lerp(.40, -.06, away(t)) + .03 * math.sin(5.2 * t) * (1 - smooth(rf, rf + .2, t)), 0, 0)); bake(rt, loc=lambda t: (-1.6 - .75 * away(t), -.9, -2.1))
    bake(f.head, rot=lambda t: (-.22 + .42 * nod(t) - .10 * smooth(rf, rf + .12, t) * (1 - smooth(th - .15, th, t)), .10 * nod(t), -.42)); f.blink([.45, th + .30], lambda t: 1 + .18 * smooth(rf, rf + .1, t) * (1 - smooth(th - .1, th, t))); f.brow(lambda t: (.04 * smooth(rf, rf + .1, t), .08))
    area((-.2, -4.6, 2.6), (-.75, -1.3, 1.5), 45, (1, .88, .74), .8)
    camera(track([(0, (.42, -6.9, 1.05)), (th + .45, (.22, -6.3, .95)), (back - .28, (.42, -2.35, .24)), (back - .02, (.40, -2.28, .24)), (D, CAM0)]), track([(0, (-.18, 0, .42)), (th + .45, (-.16, 0, .40)), (back - .28, (.28, .1, .05)), (back - .02, (.28, .1, .05)), (D, AIM0)]), 45, 5., lambda t: (0, lerp(-.05, .42, smooth(th + .5, back - .3, t)) - .47 * smooth(back, D, t), .1), shake=.003, kick=lambda t: .025 * math.exp(-8 * (t - rf - .06)) if t > rf + .06 else 0)

def main_latch(r, lift, turn):
    """Large pale main latch in front of the second hook, pivoting on its own axle, closed over a lengthened striker bar. r = nose rig of the car.
    Returns pin(t): where the cable is hooked on, in the coordinates of r."""
    px, pz = -.22, -.12; tilt, far = math.atan2(-px, .42 - pz), math.hypot(px, .42 - pz)
    G = mat("metal", (.80, .82, .84), .26); g = empty((px, -.37, pz), r); bake(g, rot=lambda t: (0, tilt + turn(t), 0))
    pts = chaikin([(0, 0), (-.09, .14), (-.135, .32), (-.135, .50)], 2) + [(.135 * math.cos(math.radians(a)), far + .135 * math.sin(math.radians(a))) for a in range(180, 45, -13)]
    prism(outline(pts, .14, .10), .10, G, g, bevel=.010); disc(.15, .11, G, g); hoop(.115, .010, BRASS(), g, (0, -.056, 0), (PI / 2, 0, 0), 28)
    bolt(.07, (0, -.075, 0), g, STEEL()); cyl(.03, .03, (0, -.11, 0), BRASS(), g, (PI / 2, 0, 0), 16); bolt(.045, (-.135, -.065, .30), g)
    cyl(.045, .70, (px, -.03, pz), BRASS(), r, (PI / 2, 0, 0), 20); cyl(.085, .05, (px, .24, pz), STEEL(), r, (PI / 2, 0, 0), 24)
    # the striker bar reaches forward into the claw and moves with the hood
    he = empty((HX, 0, HZ), r); bake(he, rot=lambda t: (0, -lift(t) / 2.2, 0)); ge = empty((-HX, 0, -HZ), he)
    cyl(.05, .26, (0, -.33, .42), DARK(), ge, (PI / 2, 0, 0), 24); cyl(.034, .012, (0, -.466, .42), BRASS(), ge, (PI / 2, 0, 0), 20)
    def pin(t):
        a = tilt + turn(t); return (px - .135 * math.cos(a) + .30 * math.sin(a), -.37, pz + .135 * math.sin(a) + .30 * math.cos(a))
    return pin

def crust(path, i0, i1, lo, hi, h0, h1, depth, m, parent, rnd):
    """Thin ragged skin of rust lying on a flat bar that follows path (XZ points). lo..hi = side to side in half widths (-1..1), h0..h1 = half width of the bar.
    A depth just above that of the bar makes it a film on the surface. Its origin is its own centre, so it can spread by scaling."""
    n, right, left, mid = len(path), [], [], (lo + hi) / 2
    for i in range(i0, i1 + 1):
        (x, z), a, b = path[i], path[max(i - 1, 0)], path[min(i + 1, n - 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1.
        h = lerp(h0, h1, i / (n - 1)); e = min(1., (i - i0 + .5) / 2.5, (i1 - i + .5) / 2.5)
        u, v = [(mid + (s - mid) * e * rnd.uniform(.74, 1.)) * h for s in (lo, hi)]
        right.append((x - dz / l * u, z + dx / l * u)); left.append((x - dz / l * v, z + dx / l * v))
    p = right + left[::-1]; cx, cz = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    return prism([(x - cx, z - cz) for x, z in p], depth, m, parent, (cx, 0, cz), bevel=.002)

def stretch(a, b, r, m, parent=None):
    """Straight rod or bare cable between two moving points a(t) and b(t)."""
    def ln(t): return max(1e-4, math.dist(a(t), b(t)))
    def turn(t):
        p, q = a(t), b(t); return (0, math.acos(clamp((q[2] - p[2]) / ln(t), -1, 1)), math.atan2(q[1] - p[1], q[0] - p[0]))
    o = cyl(r, 1., (0, 0, 0), m, parent, n=16)
    bake(o, loc=lambda t: vlerp(a(t), b(t), .5), rot=turn, scale=lambda t: (1, 1, ln(t)))
    return o

def big_latch(r, turn, bar):
    """Oversized pale main latch in front of the second hook, its claw closed snugly over the striker bar at bar (x, z).
    Returns pin(t): where the cable is hooked on."""
    px, pz, y = -.26, -.22, -.42; tilt, far = math.atan2(bar[0] - px, bar[1] - pz), math.hypot(bar[0] - px, bar[1] - pz)
    G = mat("metal", (.80, .82, .84), .26); g = empty((px, y, pz), r); bake(g, rot=lambda t: (0, tilt + turn(t), 0))
    pts = chaikin([(0, 0), (-.09, .15), (-.115, .32), (-.115, far - .06)], 2) + [(.115 * math.cos(math.radians(a)), far + .115 * math.sin(math.radians(a))) for a in range(180, 60, -10)]
    prism(outline(pts, .16, .10), .10, G, g, bevel=.010); disc(.16, .11, G, g); hoop(.122, .010, BRASS(), g, (0, -.057, 0), (PI / 2, 0, 0), 28)
    bolt(.075, (0, -.075, 0), g, STEEL()); cyl(.032, .03, (0, -.11, 0), BRASS(), g, (PI / 2, 0, 0), 16)
    cyl(.042, .07, (-.115, -.075, .32), BRASS(), g, (PI / 2, 0, 0), 20); cyl(.024, .02, (-.115, -.115, .32), DARK(), g, (PI / 2, 0, 0), 14)
    cyl(.045, .74, (px, -.05, pz), BRASS(), r, (PI / 2, 0, 0), 20); cyl(.09, .05, (px, .24, pz), STEEL(), r, (PI / 2, 0, 0), 24)
    def pin(t):
        a = tilt + turn(t); return (px - .115 * math.cos(a) + .32 * math.sin(a), -.50, pz + .115 * math.sin(a) + .32 * math.cos(a))
    return pin

def short_nose(lift, red):
    """Compact front end in section, second hook pivot at the origin, hood shortened so that the driver sits right behind it."""
    P, B, S = mat("paint", TEAL, .3), BRASS(), STEEL(); r = empty((0, 0, 0)); y1 = 1.2; yc, dy = (y1 - .35) / 2, y1 + .35
    latch(r, red)
    # hood with striker, same front curve and same motion as in the other shots
    top = [(-1.1, 1.265)] + HOOD[2:]; rib = [(-1.04, 1.13)] + RIB[2:]
    h = empty((HX, 0, HZ), r); bake(h, rot=lambda t: (0, -lift(t) / 2.2, 0)); g = empty((-HX, 0, -HZ), h)
    band(top, .075, dy, P, g, (0, yc, 0)); band(top, .045, .02, B, g, (0, -.357, 0)); band(rib, .03, dy * .86, mat("metal", (.45, .48, .50), .4), g, (0, yc, 0)); striker(g)
    cyl(.05, .30, (0, -.35, .42), DARK(), g, (PI / 2, 0, 0), 24); cyl(.036, .014, (0, -.504, .42), B, g, (PI / 2, 0, 0), 20)
    box((.24, .34, .40), (-.62, -.08, .93), DARK(), g, .02); bolt(.035, (-.62, -.26, .98), g); [bolt(.028, (x, -.24, z), g) for x, z in ((-.3, 1.03), (.5, .86))]
    # squashed rubber bumper on its shelf
    b = lathe([(.12, 0), (.15, .03), (.15, .08), (.115, .12), (.115, .16), (.145, .20), (.145, .26), (.105, .30), (.105, .35), (.13, .39), (.13, .50), (.09, .56)], RUBBER(), r, (-.62, -.08, .34), n=28)
    def sq(t): return min(1., (.39 + .718 * lift(t)) / .56)
    bake(b, scale=lambda t: (sq(t) ** -.8, sq(t) ** -.8, sq(t))); cyl(.17, .025, (-.62, -.08, .35), B, r, n=28); box((.68, .70, .06), (-.78, .05, .31), S, r, .015); bolt(.03, (-.56, -.31, .31), r)
    # crossmember, front panel, floor and bumper
    plate(rrect(.44, .50, .07), rrect(.32, .38, .05), dy * .97, S, r, (-.25, yc, -.66), .008); plate(rrect(.42, .48, .07), rrect(.34, .40, .05), .02, B, r, (-.25, -.36, -.66), .004)
    low = [(.93, -.50), (1.01, -.60), (1.03, -.80), (.95, -1.0), (.55, -1.05), (-.4, -1.05), (-1.15, -1.0)]
    band(low, .075, dy, P, r, (0, yc, 0)); band(low, .045, .02, B, r, (0, -.357, 0)); tube([(1.12, -.40, -.82), (1.16, .40, -.82), (1.12, 1.2, -.82)], .07, S, r)
    # painted inner wing, ribs, engine, hoses and horn
    prism([(-1.12, -1.03), (.92, -1.03), (.86, .36), (.68, .72), (.34, .92), (-.3, 1.02), (-1.12, 1.10)], .06, mat("paint", (.12, .32, .34), .5), r, (0, 1.22, 0))
    for x in (-.30, .12, .54): box((.07, .05, 1.55), (x, 1.17, -.22), mat("paint", (.08, .23, .25), .5), r, .02)
    box((.52, .55, .85), (-.80, .72, -.30), mat("metal", (.36, .38, .40), .4), r, .05); [box((.56, .59, .03), (-.80, .72, -.62 + i * .15), DARK(), r, .01) for i in range(5)]; cyl(.10, .10, (-.80, .62, .17), B, r, n=24)
    tube([(-.55, .70, -.45), (-.20, .72, -.32), (.20, .75, -.62), (.70, .85, -.72)], .065, RUBBER(), r); tube([(-.55, .80, -.10), (-.1, .95, .05), (.45, .98, -.10), (.80, .98, -.05)], .03, B, r)
    lathe([(.05, 0), (.06, .10), (.11, .20), (.19, .27), (.20, .29), (.17, .28)], B, r, (.62, .95, -.36), (PI / 2, 0, 0), n=32); disc(.05, .04, DARK(), r, (.62, .72, -.36), 24)
    # front wheel and wing
    e = empty((-1.0, -.50, -1.0), r); e.scale = (1.7, 1.7, 1.7); wheel(e, 0, 0, 0, .32)
    arc = [(-1.0 + .63 * math.cos(math.radians(a)), -1.0 + .63 * math.sin(math.radians(a))) for a in range(4, 180, 11)]; prism(outline(arc, .08), .34, P, r, (0, -.42, 0), bevel=.01)
    return r

def short_cabin():
    """Open cabin right behind the compact nose, with the hero belted in. Returns the figure, its base point and its scale."""
    P, B, L = mat("paint", TEAL, .3), BRASS(), mat("vinyl", (.46, .22, .09), .5); yc, dy = .425, 1.55; k = 1.15; base = (-2.05, .35, .10)
    band([(-1.16, 1.20), (-1.18, .60), (-1.16, -.10)], .07, dy, DARK(), None, (0, yc, 0)); box((.13, dy, .10), (-1.18, yc, 1.225), P, None, .02); bolt(.03, (-1.18, -.36, 1.225))
    box((2.3, dy, .07), (-2.32, yc, -.07), mat("vinyl", (.16, .10, .06), .9), None, .01); box((2.3, .10, .78), (-2.32, -.31, -.50), P, None, .03); box((2.3, .02, .04), (-2.32, -.37, -.18), B, None, .005)
    box((2.3, .06, 1.30), (-2.32, 1.18, .60), mat("vinyl", (.66, .52, .36), .55), None, .02); box((2.0, .06, .07), (-2.30, 1.13, 1.18), WOOD(), None, .01); box((.8, .12, .09), (-2.1, 1.10, .84), P, None, .02)
    # windshield, pillars and roof
    band([(-1.18, 1.27), (-1.62, 2.38)], .03, 1.46, glassy((.65, .86, .92), .16), None, (0, yc, 0), 0); band([(-1.18, 1.27), (-1.62, 2.38)], .05, .04, B, None, (0, -.34, 0), 0); band([(-1.18, 1.27), (-1.62, 2.38)], .08, .08, P, None, (0, 1.16, 0), 0)
    roof = [(-1.60, 2.36), (-1.80, 2.50), (-2.5, 2.56), (-3.4, 2.44)]; band(roof, .09, dy, P, None, (0, yc, 0)); band(roof, .05, .02, B, None, (0, -.357, 0))
    # wooden dashboard, dials, steering wheel
    prism([(-1.50, 1.09), (-1.21, 1.04), (-1.21, 1.29), (-1.46, 1.28)], 1.25, WOOD(), None, (0, .48, 0), bevel=.02)
    for x in (-1.41, -1.29): cyl(.043, .02, (x, -.150, 1.175), CREAMP(), None, (PI / 2, 0, 0), 20); hoop(.045, .008, B, None, (x, -.162, 1.175), (PI / 2, 0, 0), 20)
    hoop(.19, .024, DARK(), None, (-1.60, .45, 1.14), (0, -1.1, 0)); tube([(-1.60, .45, 1.14), (-1.38, .45, 1.10)], .026, STEEL()); ball(.045, (-1.60, .45, 1.14), B, n=14)
    # seat
    box((.76, .72, .20), (-2.06, .35, .44), L, None, .06); box((.18, .72, .95), (-2.47, .35, 1.0), L, None, .07, (0, -.12, 0)); box((.13, .38, .25), (-2.60, .35, 1.64), L, None, .05, (0, -.12, 0)); box((.56, .56, .40), (-2.06, .35, .15), DARK(), None, .02)
    for i in range(3): box((.02, .70, .012), (-2.22 + i * .18, .35, .543), mat("vinyl", (.30, .13, .05), .6), None, .003)
    rt = empty(base); rt.scale = (k, k, k); f = sit(person((0, 0, 0), parent=rt, yaw=PI / 2, **HERO))
    strap([[(.16, -.05, .95), (.02, -.265, .75), (-.17, -.24, .50)]], .06, mat("vinyl", (.16, .18, .20), .7), f.root, across=(1, 0, 0)); ball(.035, (-.17, -.25, .51), B, f.root, n=12)
    return f, base, k
