"""Scenes of car-collapsible-steering-column, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
P = math.pi
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
CRM = lambda: mat("vinyl", (.84, .68, .43), .42)
TAN = lambda: mat("vinyl", (.40, .20, .075), .5)
PET = lambda: mat("paint", (.025, .135, .16), .42)
WOOD = lambda: mat("wood", (.38, .18, .065), .45, scale=3)
DWOOD = lambda: mat("wood", (.17, .08, .03), .5, scale=3)
INK = lambda: mat("vinyl", (.012, .03, .036), .35)
CARPET = lambda: mat("concrete", (.13, .085, .05), .95)
CUT = 150


# ---------------------------------------------------------------- shared helpers
def circ(r, n=48, c=(0, 0)):
    return [(c[0] + r * math.cos(2 * P * i / n), c[1] + r * math.sin(2 * P * i / n)) for i in range(n)]


def path_at(keys, t):
    """Piecewise smooth path through [(time, point), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            return vlerp(p, q, smooth(a, b, t))
    return keys[-1][1]


def bolt(p, r=.05, parent=None, m=None):
    """Washer and hexagonal head pointing at the camera."""
    lathe([(r * 1.45, 0), (r * 1.45, r * .3)], STEEL(), parent, p, (P / 2, 0, 0), n=20, sharp=True)
    lathe([(r, r * .3), (r, r * .95), (r * .8, r * 1.1)], m or BRASS(), parent, p, (P / 2, 0, 0), n=6, sharp=True)


def hoop(r, z, w, m, parent, th=.03):
    """Raised band around a solid shaft standing on Z."""
    return lathe([(r, z - w / 2), (r + th, z - w / 2 + .01), (r + th, z + w / 2 - .01), (r, z + w / 2)], m, parent, n=44)


def shaft(parent, r, z0, z1):
    """The vermilion shaft: same splined rod in every shot, along local Z."""
    lathe([(r * .88, z0), (r, z0 + .03), (r, z1 - .03), (r * .88, z1)], SAFE(), parent, n=44)
    for i in range(10):
        q = 2 * P * i / 10
        box((r * .16, r * .20, z1 - z0 - .14), (r * math.cos(q), r * math.sin(q), (z0 + z1) / 2), SAFE(), parent, .01, (0, 0, q))


def gauge(p, r, parent, needle=None):
    """Round instrument with a brass bezel, ticks and a needle; no figures on it."""
    g = empty(p, parent)
    lathe([(r * 1.10, -.04), (r * 1.13, .03), (r * 1.02, .07), (r * .95, .03)], BRASS(), g, (0, 0, 0), (P / 2, 0, 0), n=40)
    lathe([(r * .94, .028), (r * .94, .036)], CRM(), g, (0, 0, 0), (P / 2, 0, 0), n=40)
    for i in range(9):
        a = -2.1 + 4.2 * i / 8
        box((r * .05, .012, r * (.22 if i % 2 == 0 else .13)), (r * .76 * math.sin(a), -.04, r * .76 * math.cos(a)), INK(), g, 0, (0, a, 0))
    n = empty((0, -.055, 0), g)
    box((r * .07, .014, r * .74), (0, 0, r * .28), INK(), n, .004)
    lathe([(r * .13, 0), (r * .11, .03)], BRASS(), g, (0, -.05, 0), (P / 2, 0, 0), n=20)
    bake(n, rot=needle or (lambda t, p=p: (0, -.8 + .25 * wob(t, p[0] + 3, 1.2), 0)))
    return g


def wheel(parent=None, loc=(0, 0, 0), s=1., rot=(0, 0, 0), safe=True):
    """Chunky toy steering wheel, rim radius 1, facing -Y. Returns the root and the empty that turns about Y."""
    root = empty(loc, parent, rot)
    root.scale = (s, s, s)
    w = empty((0, 0, 0), root)
    arc = lambda a, b, n: [(math.sin(lerp(a, b, i / n)), 0, -math.cos(lerp(a, b, i / n))) for i in range(n + 1)]
    tube(arc(0, 2 * P * 1.01, 240), .115, CRM(), w, 22)
    for c in (P / 2, 3 * P / 2):
        tube(arc(c - .50, c + .50, 44), .130, INK(), w, 22)
        for e in (-.52, .52):
            tube(arc(c + e - .03, c + e + .03, 4), .139, BRASS(), w, 22)
        for i in range(7):
            a = c - .36 + .12 * i
            ball(.017, (math.sin(a) * .99, -.128, -math.cos(a) * .99), BRASS(), w, n=8)
    for ang in (0, P, P / 2):
        e = empty((0, .02, 0), w, (0, ang, 0))
        plate(rrect(.68, .25, .08), rrect(.36, .085, .04), .06, STEEL(), e, (.64, 0, 0), .012)
        plate(rrect(.42, .14, .06), rrect(.35, .075, .035), .075, BRASS(), e, (.64, 0, 0), .005)
        for x in (.415, .875):
            bolt((x, -.03, 0), .026, e)
    lathe([(.36, -.13), (.40, -.09), (.40, .05), (.36, .10)], DARK(), w, (0, 0, 0), (P / 2, 0, 0), n=56)
    lathe([(.35, .085), (.372, .11), (.345, .145)], BRASS(), w, (0, 0, 0), (P / 2, 0, 0), n=56)
    lathe([(.33, .10), (.328, .165), (.28, .215), (.16, .243), (.001, .25)], CRM(), w, (0, 0, 0), (P / 2, 0, 0), n=56)
    lathe([(.125, .225), (.135, .25), (.11, .268), (.001, .27)], BRASS(), w, (0, 0, 0), (P / 2, 0, 0), n=40)
    gear(.085, .03, 10, PET(), w, (0, -.272, 0))
    ball(.03, (0, -.285, 0), BRASS(), w, n=14)
    for i in range(6):
        q = P / 6 + P / 3 * i
        ball(.016, (.235 * math.cos(q), -.232, .235 * math.sin(q)), BRASS(), w, n=10)
    lathe([(.40, -.42), (.46, -.38), (.46, -.16), (.40, -.12)], SAFE() if safe else STEEL(), w, (0, 0, 0), (P / 2, 0, 0), n=56)
    return root, w


def reach(f, side, target, at, yaw=0., hi=1.9):
    """Point an arm of a figure (root scale 1, body still) at a moving world position so that the hand lands on it."""
    sx = -.225 if side == "L" else .225
    def sol(t):
        x, y, z = target(t)
        dx, dy = x - at[0], y - at[1]
        lx, ly, lz = dx * math.cos(yaw) + dy * math.sin(yaw) - sx, -dx * math.sin(yaw) + dy * math.cos(yaw), z - at[2] - .9
        L = max(.05, math.sqrt(lx * lx + ly * ly + lz * lz))
        return math.asin(clamp(ly / L, -1, 1)), math.atan2(-lx, -lz), L
    bake(f.arm[side], rot=lambda t: (sol(t)[0], sol(t)[1], 0), scale=lambda t: (1, 1, clamp(sol(t)[2] / .335, .7, hi)))


def pedal(p, h=1.1, s=1.):
    """Hanging foot pedal, pad at p."""
    x, y, z = p
    tube([(x, y + .5 * s, z + h), (x, y + .42 * s, z + h * .5), (x, y + .05, z)], .035 * s, STEEL(), None, 12)
    box((.34 * s, .07, .24 * s), (x, y, z), INK(), None, .03, (-.35, 0, 0))
    for i in range(4):
        box((.28 * s, .03, .018 * s), (x, y - .045 + .02 * (i - 1.5) * .6, z + (i - 1.5) * .05 * s), STEEL(), None, .004, (-.35, 0, 0))


def sky_panel(p, w, h, col=(.24, .50, .82), clouds=5, seed=1, drift=.05):
    """Bright sky with slow toy clouds behind a window."""
    x, y, z = p
    box((w, .06, h), p, mat("emit", col, emit=1.1), None, 0)
    rnd, m = random.Random(seed), mat("emit", (.80, .88, .95), emit=1.1)
    for i in range(clouds):
        c = (x + rnd.uniform(-.42, .42) * w, y - .12, z + rnd.uniform(-.05, .38) * h)
        g = empty(c)
        k = h * rnd.uniform(.05, .08)
        for j, (a, b) in enumerate(((0, 1), (-1.1, .7), (1.15, .75), (.4, 1.15))):
            ball(k * b, (a * k, 0, .25 * k * (j == 3)), m, g, (1.3, .2, .8), n=14)
        bake(g, loc=lambda t, c=c, i=i: (c[0] + drift * (1 + .2 * i) * t, c[1], c[2]))


# ---------------------------------------------------------------- cockpit shared by hook and close
def cockpit(glide, turn, door=None):
    """Petrol car interior with the big wheel (rim radius 1) at the origin. door(t): 1 = dashboard doors open."""
    world((.03, .09, .11), .8, (.08, .20, .23))
    dusk = mat("emit", (.026, .115, .14), emit=1.)
    box((26, .1, 18), (0, 6.8, 1), dusk, None, 0)
    rnd = random.Random(4)
    for i in range(11):
        ball(rnd.uniform(.07, .15), (-4.4 + i * .88, 6.5, rnd.uniform(1.9, 4.2)), mat("emit", (1, .58, .22), emit=1.8), n=14)
    box((7, 14, .2), (0, -3, -3.1), CARPET(), None, 0)
    for sg in (-1, 1):
        box((.1, 22, 16), (sg * 7, -3, 1), dusk, None, 0)
        box((.2, 11, 2.9), (sg * 3.4, -3.2, -1.6), PET(), None, .04)
        box((.10, 8.6, .9), (sg * 3.27, -3.0, -1.0), CRM(), None, .05)
        box((.34, 3.2, .24), (sg * 3.15, -2.2, -.85), TAN(), None, .09)
        box((.26, 11, .08), (sg * 3.38, -3.2, -.10), BRASS(), None, .02)
        box((.25, 11, .22), (sg * 3.4, -3.2, 3.35), PET(), None, .06)
        tube([(sg * 3.3, 2.5, -.1), (sg * 3.26, 2.7, 1.6), (sg * 3.2, 2.5, 3.35)], .14, PET(), None, 16)
        for i in range(7):
            ball(.045, (sg * 3.2, -6.2 + i * 1.1, -1.0), BRASS(), None, n=12)
        box((.72, .34, 3.3), (sg * 3.0, 2.44, -.35), WOOD(), None, .05)
        for z in (-1.5, -.1, .95):
            bolt((sg * 2.82, 2.26, z), .05)
    box((7, .3, .28), (0, 2.6, 3.42), PET(), None, .08)
    box((6.6, 1.1, .42), (0, 2.72, 1.44), TAN(), None, .16)
    box((6.5, .05, .05), (0, 2.18, 1.25), BRASS(), None, .015)
    box((6.6, .3, 1.05), (0, 2.6, -2.5), PET(), None, .05)
    box((6.5, .07, .07), (0, 2.4, -1.94), BRASS(), None, .02)
    # machine space behind the doors
    box((5.4, .1, 3.4), (0, 4.75, -.35), mat("paint", (.42, .25, .11), .5), None, 0)
    box((5.3, .24, .30), (0, 4.3, .78), STEEL(), None, .03)
    box((5.3, .18, .20), (0, 4.3, -1.25), DARK(), None, .03)
    for i in range(6):
        bolt((-2.2 + i * .88, 4.17, .78), .055)
    tube([(-2.4, 3.6, .95), (-1.3, 3.5, .9), (-1.1, 3.6, .2), (-2.4, 3.7, -.1)], .17, CRM(), None, 18)
    for j, c in enumerate((BRASS, INK, CRM)):
        tube([(1.0, 3.9, .85), (1.25 + .1 * j, 3.6, .1), (1.9, 3.6, -.2 - .12 * j), (2.5, 3.8, -.9)], .035, c(), None, 10)
    for x, r, n, d in ((1.35, .36, 18, 1), (1.88, .22, 11, -1.64)):
        g = gear(r, .12, n, BRASS(), None, (x, 3.6, -.95))
        bake(g, rot=lambda t, d=d: (0, d * .7 * t, 0))
    # fixed vermilion sleeve, its brass window and its straps
    sl = empty((0, 0, 0), None, (-P / 2, 0, 0))
    lathe([(.40, 2.36), (.42, 2.40), (.42, 4.6)], SAFE(), sl, n=48)
    for y in (2.9, 3.5, 4.1):
        hoop(.42, y, .12, BRASS(), sl, .035)
    plate(circ(.487), circ(.37), .12, BRASS(), None, (0, 2.30, 0), .012)
    for sg in (-1, 1):
        box((.10, .16, .80), (sg * .44, 3.5, .40), STEEL(), None, .02)
        box((.10, .16, .95), (sg * .40, 4.1, -.72), STEEL(), None, .02)
    # two dashboard doors with a round notch in the middle
    W, z0, z1, r = 2.6, -1.9, 1.2, .5
    half = [(.008, z0), (W, z0), (W, z1), (.008, z1)] + [(r * math.cos(P / 2 - P * i / 20) + .008, r * math.sin(P / 2 - P * i / 20)) for i in range(21)]
    for sg in (-1, 1):
        h = empty((sg * W, 2.3, 0))
        poly = [(x - W, z) for x, z in half] if sg > 0 else [(W - x, z) for x, z in half[::-1]]
        prism(poly, .12, PET(), h, bevel=.012)
        X = lambda x, sg=sg: sg * (x - W)
        box((2.4, .05, .22), (X(1.36), -.075, 1.02), WOOD(), h, .02)
        box((2.4, .03, .025), (X(1.36), -.085, .88), BRASS(), h, .006)
        gauge((X(.93), -.08, .43), .32, h)
        for x in (1.62, 2.02):
            lathe([(.10, 0), (.115, .03), (.085, .06), (.075, .17), (.001, .18)], CRM(), h, (X(x), -.06, .32), (P / 2, 0, 0), n=24)
        plate(rrect(1.0, .50, .09), rrect(.90, .40, .06), .07, BRASS(), h, (X(.98), -.07, -.92), .01)
        box((.9, .03, .40), (X(.98), -.055, -.92), INK(), h, 0)
        for i in range(5):
            box((.88, .06, .03), (X(.98), -.085, -1.08 + .08 * i), STEEL(), h, .008, (.5, 0, 0))
        for z in (-1.7, -.45, .75):
            cyl(.05, .28, (0, -.07, z), BRASS(), h, n=16)
            bolt((X(.14), -.06, z if z > -1 else -1.72), .035, h)
        if door:
            bake(h, rot=lambda t, sg=sg: (0, 0, sg * 1.4 * door(t)))
    mv = empty()
    bake(mv, loc=lambda t: (0, glide(t), 0))
    root, w = wheel(mv)
    bake(w, rot=lambda t: (0, turn(t), 0))
    ax = empty((0, 0, 0), mv, (-P / 2, 0, 0))
    shaft(ax, .26, .30, 2.85)
    hoop(.26, .55, .08, BRASS(), ax, .03)
    # light, identical in both shots
    area((-3.0, -4.3, 5.2), (0, 0, 0), 620, (1, .82, .60), 2.2)
    area((4.6, -4.0, 1.4), (0, .4, 0), 300, (.50, .76, 1), 2.4)
    area((1.4, 1.5, 3.4), (0, 0, .5), 170, (1, .66, .36), 1.2)
    area((0, -1.0, 4.4), (0, 2.4, -.2), 210, (1, .80, .58), 2.6)
    point((.9, 3.2, .55), 50, AMBER, .15)
    point((-.9, 3.2, -.55), 35, AMBER, .15)


HOOK_CAM, HOOK_AIM = (.55, -5.0, .35), (0, 0, -.45)


def shot_hook(D, E):
    g = E["give"]
    wm = E["wheel_moves"]
    cockpit(lambda t: .28 * t + .10 * smooth(wm - .12, wm + .5, t) + .62 * smooth(g - .05, g + .6, t), lambda t: .12 * math.sin(1.1 * t) + ring(t - g, .05, 3, 5))
    gl = point((1.0, -1.0, 1.0), 0, (1, .72, .38), .12)
    bake_energy(gl, lambda t: 45 * math.exp(-((t - .9) / .35) ** 2) + 60 * smooth(g - .3, g + .3, t))
    rd = point((1.0, 1.5, .8), 0, (1, .70, .45), .1)
    bake_energy(rd, lambda t: 40 * smooth(1.4, 2.2, t))
    dust((0, -1.2, .1), (1.3, .8, 1.5), 26, 3, (1, .78, .5), .007)
    k = lambda t: smooth(1.3, D, t)
    camera(lambda t: vlerp((HOOK_CAM[0] + .05 * t, HOOK_CAM[1] + .10 * t, HOOK_CAM[2]), (2.75, -3.8, 1.2), k(t)),
           lambda t: vlerp(HOOK_AIM, (.10, 1.0, -.42), k(t)), 45, 2.0, lambda t: (0, glide_focus(t, g), 0), shake=.003,
           kick=lambda t: .012 * math.exp(-5 * (t - g)) if t >= g else 0)


def glide_focus(t, g):
    return -.15 + .30 * t + .6 * smooth(g, g + .6, t)


# ---------------------------------------------------------------- slide: dashboard opened from the side
def shot_slide(D, E):
    to, ts = E["open"], E["telescope"]
    world((.34, .28, .20), .6, (.50, .56, .60))
    stage((.24, .13, .065), (.56, .43, .27), 1.75, -2.2)
    sky_panel((.3, 1.60, 2.0), 3.6, 1.35, seed=3)
    plate(rrect(3.9, 1.62, .25), rrect(3.45, 1.20, .2), .16, CRM(), None, (.3, 1.52, 2.0), .03)
    for i in range(6):
        box((.07, .08, 3.3), (-1.9 + i * .78, 1.62, -.6), mat("paint", (.66, .50, .31), .5), None, .02)
    # shell of the dashboard seen in section, open where the column goes through
    up = [(-2.2, 1.15), (-.75, 1.15), (-.35, .85), (-.02, .52)]
    lo = [(.62, -.12), (.95, -.55), (.80, -1.2), (.20, -1.75), (-2.2, -1.75)]
    for part in (up, lo):
        strap([[(x, .32, z) for x, z in part]], 1.96, TAN(), thick=.10)
        tube([(x, -.67, z) for x, z in part], .035, BRASS(), None, 12)
    outline = [(-2.2, -1.72), (.18, -1.72), (.77, -1.2), (.92, -.55), (.28, .2), (-.37, .83), (-.76, 1.12), (-2.2, 1.12)]
    prism(outline, .06, PET(), None, (0, 1.32, 0))
    # column
    a = .78
    rig = empty((0, 0, -.05), None, (0, a, 0))
    cutaway([(.36, -1.75), (.36, .25)], SAFE(), rig, wall=.06, open_=CUT)
    for z in (-1.62, -.75, .17):
        cutaway([(.43, z - .07), (.43, z + .07)], BRASS(), rig, wall=.072, open_=CUT, rim=STEEL())
    for z in (-1.35, -.35):
        box((.16, .95, .22), (0, .80, z), STEEL(), rig, .03)
        box((.60, .10, .40), (0, 1.22, z), DARK(), rig, .03)
        for x in (-.2, .2):
            bolt((x, 1.17, z), .045, rig)
    for sg in (-1, 1):
        box((.09, .26, .42), (sg * .17, 0, -1.94), STEEL(), rig, .03)
        box((.26, .09, .42), (0, sg * .17, -2.22), STEEL(), rig, .03)
    cyl(.05, .46, (0, 0, -2.08), BRASS(), rig, (0, P / 2, 0), 18)
    cyl(.05, .46, (0, 0, -2.08), BRASS(), rig, (P / 2, 0, 0), 18)
    cyl(.14, .6, (0, 0, -2.55), STEEL(), rig, n=28)
    mv = empty((0, 0, 0), rig)
    sl = lambda t: smooth(ts, ts + .95, t)
    bake(mv, loc=lambda t: (0, 0, -.95 * sl(t) + .035 * smooth(ts - .35, ts - .05, t) * (1 - sl(t))))
    th = lambda t: .55 * (smooth(1.55, 2.15, t) - smooth(2.35, 3.1, t))
    sp = empty((0, 0, 0), mv)
    bake(sp, rot=lambda t: (0, 0, -th(t)))
    shaft(sp, .235, -.35, 1.38)
    hoop(.235, -.27, .10, BRASS(), sp, .045)
    hoop(.235, 1.10, .08, BRASS(), sp, .04)
    root, w = wheel(mv, (0, 0, 1.62), .85, (-P / 2, 0, P / 2))
    bake(w, rot=lambda t: (0, th(t), 0))
    # ducts, wires and pedals around it
    tube([(-1.7, .85, .75), (-.9, .85, .72), (-.55, .9, .35), (-.6, 1.1, -.2)], .17, CRM(), None, 18)
    for j, c in enumerate((BRASS, INK, STEEL)):
        tube([(-1.5, .9, .30 - j * .1), (-1.0, .75, .1 - j * .12), (-.9, .8, -.5), (-1.6, .95, -.9 - j * .1)], .03, c(), None, 10)
    for x, z, r, n, d in ((.34, -1.05, .27, 14, 1), (.02, -1.38, .17, 9, -1.55)):
        g = gear(r, .12, n, BRASS(), None, (x, .75, z))
        cyl(.05, .7, (x, .95, z), STEEL(), None, (P / 2, 0, 0), 16)
        bake(g, rot=lambda t, d=d: (0, d * 2 * th(t), 0))
    pedal((1.15, .9, -1.55), .9)
    # the cover: wooden dashboard front on a hinge
    hx = -1.75
    dr = empty((hx, -.78, 0))
    bake(dr, rot=lambda t: (0, 0, -(.07 * smooth(.02, .35, t) + 1.75 * smooth(to - .05, to + 1.0, t))))
    face = [(.0, -1.75), (.2 - hx, -1.75), (.8 - hx, -1.2), (.95 - hx, -.55), (.3 - hx, .2), (-.35 - hx, .85), (-.75 - hx, 1.15), (0, 1.15)]
    prism(face, .09, WOOD(), dr, bevel=.02)
    tube([(x, -.05, z) for x, z in face[1:7]], .035, BRASS(), dr, 12)
    gauge((.95, -.06, .42), .33, dr)
    gauge((1.70, -.06, -.10), .27, dr)
    box((1.3, .05, .42), (1.55, -.06, -1.05), PET(), dr, .04)
    for i in range(5):
        box((1.15, .06, .03), (1.55, -.10, -1.20 + .075 * i), BRASS(), dr, .008)
    for x in (.75, 1.05, 2.25):
        lathe([(.07, 0), (.085, .03), (.06, .13), (.001, .14)], CRM(), dr, (x, -.045, -.52), (P / 2, 0, 0), n=22)
    for z in (-1.4, .9):
        cyl(.05, .3, (0, -.05, z), BRASS(), dr, n=16)
    three_lights((.1, 0, .1), 2.1, 1.6)
    area((-1.2, -3.6, 2.8), (-.1, 0, -.3), 190, (1, .90, .76), 1.4)
    area((1.5, -1.5, 2.8), (0, 1.7, .4), 130, (1, .86, .66), 2)
    l = point((-.25, -.75, .25), 0, AMBER, .1)
    bake_energy(l, lambda t: 26 * smooth(to + .2, to + 1.0, t) + 22 * sl(t))
    dust((0, -.9, .1), (1.2, .5, 1.5), 22, 5)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((1.35, -6.1, .75), (-.55, -5.45, .35), k(t)), lambda t: vlerp((.20, 0, -.28), (.0, 0, -.38), k(t)), 45, 3.5, lambda t: (0, -.2, 0), shake=.004)


# ---------------------------------------------------------------- danger: driver in a cut-open cabin
def shot_danger(D, E):
    gr, st = E["ghost_rod"], E["stop_short"]
    world((.25, .38, .50), .7, (.40, .58, .75))
    sky_panel((0, 3.2, 1.6), 9, 6, clouds=8, seed=8, drift=.10)
    box((6, 5.4, .12), (0, -.6, -.06), CARPET(), None, 0)
    # far door, pillars, roof
    box((5, .10, .92), (0, .92, .46), CRM(), None, .03)
    box((1.25, .07, .34), (.12, .86, .56), TAN(), None, .06)
    box((.62, .13, .08), (.15, .82, .76), TAN(), None, .035)
    box((.17, .03, .035), (-.33, .83, .80), BRASS(), None, .012)
    box((5, .14, .05), (0, .92, .94), BRASS(), None, .015)
    for i in range(5):
        box((.02, .09, .32), (-.33 + i * .225, .85, .56), DWOOD(), None, .006)
    tube([(-1.25, .92, .95), (-.95, .92, 1.45), (-.62, .9, 1.93)], .06, CRM(), None, 14)
    box((.14, .12, 1.1), (1.02, .92, 1.45), CRM(), None, .04)
    box((3.0, 1.5, .10), (.75, .35, 2.02), CRM(), None, .05)
    box((3.0, .04, .05), (.75, -.41, 2.02), BRASS(), None, .012)
    # dashboard in section
    dash = [(-1.7, .34), (-.84, .34), (-.68, .58), (-.60, .96), (-.72, 1.08), (-1.7, 1.12)]
    prism(dash, .80, PET(), None, (0, .50, 0), bevel=.02)
    tube([(x, .09, z) for x, z in dash[1:]], .022, BRASS(), None, 10)
    strap([[(-1.7, .48, 1.14), (-.74, .48, 1.11), (-.58, .48, .97)]], .86, TAN(), thick=.06)
    gauge((-.82, .09, .95), .085, None)
    for x, z, r in ((-.80, .50, .075), (-.92, .60, .06)):
        g = gear(r, .04, 10, BRASS(), None, (x, .07, z))
        bake(g, rot=lambda t, x=x: (0, (1 if x > -.9 else -1.2) * .5 * t, 0))
    pedal((-.72, .10, .22), .35, .5)
    # seat
    box((.72, .70, .22), (.38, 0, .27), TAN(), None, .07)
    box((.66, .62, .16), (.40, 0, .08), DARK(), None, .03)
    box((.17, .70, .92), (.75, 0, .78), TAN(), None, .07, (0, .12, 0))
    for i in range(4):
        box((.03, .58, .20), (.13 + i * .13, 0, .292), mat("vinyl", (.52, .28, .11), .5), None, .012)
    for z in (.55, .72, .89, 1.06):
        box((.20, .60, .025), (.745 + (z - .78) * .12, 0, z), mat("vinyl", (.52, .28, .11), .5), None, .01, (0, .12, 0))
    for y in (-.13, .13):
        cyl(.016, .16, (.82, y, 1.28), STEEL(), None, n=12)
    box((.14, .44, .22), (.84, 0, 1.43), TAN(), None, .065, (0, .1, 0))
    # driver, both hands resting on the lap so that the space in front of the chest stays open
    at, yaw = (.35, 0, 0), -P / 2 + .10
    f = sit(person(at, yaw=yaw, **HERO))
    near = smooth
    f.blink((.75, 1.75, 2.9), lambda t: 1 + .14 * near(1.0, 1.6, t))
    f.brow(lambda t: (.026 * smooth(.9, 1.5, t), -.16 * smooth(.9, 1.6, t)))
    bake(f.head, rot=lambda t: (.13 * smooth(.25, .9, t) - .20 * smooth(1.3, st + .1, t), .025 * math.sin(1.5 * t), .30 - .20 * smooth(.25, .9, t)))
    reach(f, "R", lambda t: (.12, -.145, .622 + .003 * math.sin(2 * t)), at, yaw)
    reach(f, "L", lambda t: (.12, .145, .622 + .003 * math.sin(2 * t)), at, yaw)
    # the real wheel on its column: it stays where it is
    hub, tilt, s = (-.42, 0, .84), .25, .24
    rig = empty(hub, None, (0, -tilt, 0))
    root, w = wheel(rig, (0, 0, 0), s, (0, 0, P / 2), safe=False)
    bake(w, rot=lambda t: (0, .10 * math.sin(2.2 * t) * (1 - smooth(gr - .15, gr, t)), 0))
    zx = empty((0, 0, 0), rig, (0, P / 2, 0))
    cyl(.036, 1.1, (0, 0, -.64), STEEL(), zx, n=24)
    for z in (-.17, -.28, -.52):
        hoop(.036, z, .04, DARK(), zx, .014)
    # bearing block that carries the column on the cut dashboard
    box((.09, .16, .15), (-.40, .075, 0), DARK(), rig, .02)
    for z in (-.055, .055):
        bolt((-.40, -.005, z), .014, rig)
    # the rigid assembly as a ghost: leaves the real wheel and slides in one piece along the column axis
    gh = empty((0, 0, 0), rig)
    travel = lambda t: .33 * (.65 * smooth(gr, st, t) + .35 * clamp((t - gr) / (st - gr)))
    bake(gh, loc=lambda t: (travel(t), 0, 0))
    for o in ghost_column(gh, s, 1.5):
        show_from(o, gr)
    # foreground: gear lever and a swinging charm
    tube([(-.34, -.50, 0), (-.34, -.50, .22), (-.28, -.52, .40)], .017, STEEL(), None, 12)
    ball(.055, (-.27, -.52, .43), CRM(), None, n=22)
    lathe([(.13, 0), (.10, .05), (.05, .12), (.02, .15)], INK(), None, (-.34, -.50, 0), n=26)
    ch = empty((-.42, .25, 1.97))
    bake(ch, rot=lambda t: (0, .16 * math.sin(2.6 * t), 0))
    cyl(.005, .26, (0, 0, -.13), BRASS(), ch, n=8)
    gear(.05, .02, 10, BRASS(), ch, (0, 0, -.30))
    three_lights((.1, 0, .95), 1.15, 1.2)
    area((-1.4, -2.6, 2.3), (.1, 0, .95), 55, (1, .92, .8), 1)
    area((0, -.4, 1.9), (0, .9, .6), 22, (1, .9, .75), 1)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.98, -3.35, 1.28), (-.72, -3.02, 1.12), k(t)), lambda t: vlerp((-.03, 0, .80), (.0, 0, .79), k(t)), 45, 3.5, lambda t: (0, -.10, .9), shake=.003)


# ---------------------------------------------------------------- bracket: slots that let go
def shot_bracket(D, E):
    seen, rel = E["bracket_seen"], E["release"]
    world((.30, .19, .10), .6, (.45, .33, .20))
    stage((.15, .085, .05), (.50, .30, .135), 1.7, -2.15)
    for i in range(7):
        box((.06, .07, 5.5), (-2.4 + i * .8, 1.57, .3), DWOOD(), None, .02)
    box((7, .12, .16), (0, 1.52, -1.0), BRASS(), None, .03)
    box((7, 2.0, .22), (0, .6, 2.15), WOOD(), None, .05)
    box((7, .06, .07), (0, -.42, 2.05), BRASS(), None, .02)
    for x in (-1.15, -.45, .30):
        pedal((x, .95, -1.45), 1.3, 1.15)
    tube([(-2.4, 1.1, .75), (-1.2, 1.1, .85), (.2, 1.15, -.15), (1.9, 1.15, -.35)], .20, CRM(), None, 20)
    for j, c in enumerate((PET, INK, BRASS)):
        tube([(-2.2, .95, -.55 - .1 * j), (-.8, .9, -.75 - .1 * j), (.7, .9, -.55 - .09 * j), (2.0, 1.0, -1.1)], .035, c(), None, 10)
    rig = empty((0, 0, -.05), None, (0, -.42, 0))
    # fixed beam and the two E-shaped hanger plates with open slots
    box((3.9, .95, .15), (-.55, .05, 1.34), PET(), rig, .03)
    box((3.9, .06, .30), (-.55, -.42, 1.40), PET(), rig, .02)
    for i in range(7):
        bolt((-2.2 + i * .52, -.45, 1.42), .042, rig)
    comb = [(.45, .40), (.45, 1.27), (-.30, 1.27), (-.30, .915), (.02, .915), (.02, .805), (-.30, .805), (-.30, .635), (.02, .635), (.02, .525), (-.30, .525), (-.30, .40)]
    for y in (-.55, .55):
        prism(comb, .07, STEEL(), rig, (0, y, 0), bevel=.012)
    for z in (.50, .72, .95):
        bolt((.30, -.585, z), .035, rig, DARK())
    box((.72, .05, .10), (.08, -.60, 1.19), BRASS(), rig, .02)
    # fixed lower sleeve with its hanger
    zx = empty((0, 0, 0), rig, (0, P / 2, 0))
    cutaway([(.41, -3.0), (.41, -.82)], DARK(), zx, wall=.05, open_=CUT)
    for z in (-.90, -1.75):
        cutaway([(.47, z - .07), (.47, z + .07)], BRASS(), zx, wall=.062, open_=CUT, rim=STEEL())
    for x in (-1.75, -.92):
        box((.13, .16, .95), (x, .40, .85), STEEL(), rig, .025)
    # moving half: jacket, shaft, U bracket, wheel
    go = lambda t: smooth(rel, rel + 1.15, t)
    jig = lambda t: .012 * math.sin(26 * t) * smooth(seen - .1, seen + .3, t) * (1 - smooth(rel, rel + .2, t))
    mv = empty((0, 0, 0), rig)
    bake(mv, loc=lambda t: (-1.0 * go(t) + jig(t) + .035 * smooth(rel - .3, rel - .05, t) * (1 - go(t)) + ring(t - rel - 1.1, .03, 2.5, 4), 0, -.05 * smooth(rel + .35, rel + .9, t)))
    mz = empty((0, 0, 0), mv, (0, P / 2, 0))
    cutaway([(.32, -1.15), (.32, 1.42)], STEEL(), mz, wall=.045, open_=CUT)
    for z in (-1.02, 1.32):
        cutaway([(.27, z - .06), (.27, z + .06)], BRASS(), mz, wall=.085, open_=CUT)
    sp = empty((0, 0, 0), mz)
    turn = lambda t: .45 * math.sin(1.5 * t) * (1 - smooth(1.6, 2.4, t))
    bake(sp, rot=lambda t: (0, 0, -turn(t)))
    shaft(sp, .17, -1.55, 1.72)
    for z in (-.60, .62):
        hoop(.17, z, .07, BRASS(), sp, .03)
    root, w = wheel(mv, (1.98, 0, 0), .78, (0, 0, P / 2))
    bake(w, rot=lambda t: (0, turn(t), 0))
    u = [(-.06, -.45, 1.0), (-.06, -.45, .45), (-.06, -.45, .0)] + [(-.06, -.45 * math.cos(P * i / 8), -.45 * math.sin(P * i / 8)) for i in range(1, 8)] + [(-.06, .45, .0), (-.06, .45, .45), (-.06, .45, 1.0)]
    strap([u], .30, mat("metal", (.66, .68, .70), .28), mv, thick=.045, across=(1, 0, 0))
    for sg in (-1, 1):
        box((.035, .08, 1.0), (-.06 + sg * .155, -.47, .48), BRASS(), mv, .01)
    for z in (.58, .86):
        for s in (-1, 1):
            cyl(.046, .26, (-.05, s * .54, z), BRASS(), mv, (P / 2, 0, 0), 24)
        bolt((-.05, -.60, z), .062, mv)
    lathe([(.07, 0), (.07, .06)], BRASS(), mv, (-.06, -.46, .12), (P / 2, 0, 0), n=6, sharp=True)
    sparks((-.28, -.62, .62), rel, rel + .22, 14, (1, .62, .22), (-.8, -.5, .4), 1.3, .35, 4, None, .006)
    three_lights((0, 0, .2), 1.9, 1.5)
    area((-1.8, -3.4, -.6), (0, 0, .3), 110, (1, .82, .58), 1.2)
    area((1.2, -.6, 1.95), (0, 1.7, -.6), 85, (1, .78, .5), 1.4)
    l = point((-.45, -1.15, 1.0), 0, AMBER, .1)
    bake_energy(l, lambda t: 8 + 34 * smooth(seen - .5, seen, t) * (1 - .5 * smooth(rel + .8, rel + 1.6, t)))
    dust((0, -.9, .1), (1.1, .4, 1.5), 22, 6)
    cam = [(0., (1.75, -4.1, .25)), (seen, (-.55, -3.35, .15)), (rel + .25, (-.60, -3.5, .10)), (D + .2, (-.15, -5.0, .25))]
    aim = [(0., (.95, 0, .18)), (seen, (-.12, 0, .30)), (rel + .25, (-.12, 0, .25)), (D + .2, (-.12, 0, -.15))]
    camera(lambda t: path_at(cam, t), lambda t: path_at(aim, t), 45, 3.2, lambda t: (-.1, -.45, .3), shake=.004, kick=lambda t: .012 * math.exp(-7 * (t - rel)) if t >= rel else 0)


# ---------------------------------------------------------------- strips: the metal lantern
def shot_strips(D, E):
    show, bk, fo = E["strips_show"], E["buckle"], E["fold"]
    world((.03, .10, .12), .8, (.10, .24, .27))
    stage((.05, .12, .13), (.055, .20, .225), 2.3, -2.7, "paint")
    for i, x in enumerate((-1.75, -1.3, 1.45)):
        tube([(x, 1.9, -2.7), (x, 1.9, .9 - .3 * i), (x + .5, 1.9, 1.5 - .3 * i), (x + .5, 1.9, 4)], .11, (BRASS, STEEL, BRASS)[i](), None, 16)
        for z in (-1.6, -.4):
            cyl(.155, .14, (x, 1.9, z), DARK(), None, n=8)
    for x, z, r in ((1.0, .95, .42), (-.95, -1.25, .34)):
        gauge((x, 2.1, z), r, None)
    for z in (-1.9, 1.95):
        box((7, .14, .20), (0, 2.12, z), PET(), None, .03)
        for i in range(8):
            bolt((-1.9 + i * .55, 2.03, z), .05)
    box((.50, .08, .9), (-.15, 2.14, 1.0), mat("emit", (1, .60, .26), emit=1.3), None, .03)
    for z in (.72, 1.0, 1.28):
        box((.56, .05, .035), (-.15, 2.06, z), DARK(), None, .01)
    # floor flange that carries the lower jacket
    lathe([(.86, 0), (.86, .07), (.70, .10), (.64, .20)], DARK(), None, (-.265, 0, -2.7), n=48)
    for i in range(8):
        q = P / 8 + P / 4 * i
        ball(.04, (-.265 + .78 * math.cos(q), .78 * math.sin(q), -2.61), BRASS(), None, n=12)
    rig = empty((0, 0, -.50), None, (0, .12, 0))
    # L: half strip, R: radius of the hinge pins. Each strip only moves in its own radial plane.
    L, R = .66, .61
    # the fold stops at about 52 degrees per half: 75 degrees between the two halves
    phi = lambda t: .12 + .24 * smooth(bk, bk + .55, t) + .08 * smooth(bk + .9, fo - .2, t) + .48 * smooth(fo, fo + 1.9, t) + ring(t - bk - .5, .04, 2.6, 3.5) + ring(t - fo - 1.8, .012, 2.2, 4)
    height = lambda t: 2 * L * math.cos(phi(t))
    top = empty((0, 0, 1.3), rig)
    bake(top, loc=lambda t: (0, 0, height(t)))
    S2 = mat("metal", (.88, .89, .90), .48)
    LUG = mat("metal", (.60, .63, .66), .36)
    angles = [-18 + 43.2 * i for i in range(6)]            # all of them stand on the uncut part of the collars
    for par, sg in ((rig, -1), (top, 1)):
        a, b = sorted((sg * .07, sg * 3.0))
        cutaway([(.53, a), (.53, b)], STEEL(), par, wall=.055, open_=115)
        for z, r in ((.14, .66), (.66, .59)):
            cutaway([(r, sg * z - .07), (r, sg * z + .07)], BRASS(), par, wall=.11, open_=115, rim=STEEL())
        for i in range(5):
            q = math.radians(3.6 + 43.2 * i)
            ball(.032, (.662 * math.cos(q), .662 * math.sin(q), sg * .14), DARK(), par, n=12)
        cutaway([(.475, sg * .36 - .05), (.475, sg * .36 + .05)], BRASS(), par, wall=.15, open_=115)
    cutaway([(.315, -3.0), (.315, .12)], SAFE(), rig, wall=.055, open_=125)
    shaft(top, .225, -1.42, 3.0)
    for z in (-1.30, .36, 1.1):
        hoop(.225, z, .09, BRASS(), top, .03)
    amb = mat("emit", (1, .40, .06), emit=3.)
    heat = lambda t: smooth(bk - .05, bk + .4, t) * (1 - smooth(bk + 1.3, bk + 2.4, t)) + smooth(fo, fo + .5, t) * (1 - smooth(fo + 1.7, fo + 2.6, t))
    for i, dg in enumerate(angles):
        q = math.radians(dg)
        p = (R * math.cos(q), R * math.sin(q), 0)
        for par, s in ((rig, 1), (top, -1)):
            foot = empty(p, par, (0, 0, q))
            # hinge block: base seated in the collar, two lugs and the pin through the strip end
            box((.15, .29, .075), (.005, 0, -s * .105), LUG, foot, .012)
            for y in (-.125, .125):
                box((.12, .036, .19), (.005, y, -s * .05), LUG, foot, .016)
            cyl(.026, .31, (0, 0, 0), BRASS(), foot, (P / 2, 0, 0), 16)
            h = empty((0, 0, 0), foot)
            bake(h, rot=lambda t, s=s: (0, s * phi(t), 0))
            box((.034, .195, L), (0, 0, s * L / 2), S2, h, .007)
            cyl(.040, .195, (0, 0, 0), S2, h, (P / 2, 0, 0), 16)
            be = ball(.030, (.02, 0, 0), amb, h, (.5, 1, 1.9), n=10)
            bake(be, loc=lambda t, s=s, i=i: (.018, 0, s * L * (.08 + .90 * ((t * 1.0 + .05 * i) % 1))),
                 scale=lambda t, i=i: (lambda e: (.5 * e, e, 1.9 * e))(max(.001, heat(t) * math.sin(P * ((t * 1.0 + .05 * i) % 1)))))
            if s > 0:
                cyl(.030, .205, (0, 0, L), S2, h, (P / 2, 0, 0), 16)
                gl = cyl(.037, .165, (.004, 0, L), amb, h, (P / 2, 0, 0), 16)
                bake(gl, scale=lambda t: (lambda e: (e, e, min(1, e * 1.4)))(max(.001, min(1, heat(t)))))
    # cream cover that lifts to show the strips
    cv = empty((0, 0, 0), top)
    bake(cv, loc=lambda t: (0, 0, -1.28 + 2.80 * smooth(show - .34, show + .66, t)))
    lathe([(.785, 0), (.80, .03), (.80, 1.17), (.785, 1.20)], CRM(), cv, n=56)
    for z in (.08, 1.12):
        hoop(.80, z, .07, BRASS(), cv, .02)
    three_lights((0, 0, 0), 1.9, 1.4)
    area((1.2, -3.8, 2.6), (0, 0, 0), 120, (1, .88, .70), 1.1)
    area((-3.0, -2.6, -.4), (-.6, 0, -.1), 75, (1, .90, .78), 1.4)
    area((3.0, -2.6, -.4), (.6, 0, -.1), 75, (.85, .93, 1), 1.4)
    area((-1.5, .0, 2.9), (0, 2.3, 0), 130, (.60, .88, 1), 2)
    area((1.5, .4, -1.6), (.4, 2.3, .2), 70, (1, .68, .36), 1.2)
    for x in (-1.0, 1.0):
        l = point((x, -.85, .05), 0, (1, .48, .12), .12)
        bake_energy(l, lambda t: 22 * heat(t))
    dust((0, -1.0, 0), (1.1, .4, 1.5), 24, 7)
    # almost level with the strips: the folded halves stay nested and never cross in the picture
    cam = [(0., (-1.15, -3.95, .35)), (bk, (-.60, -4.0, .25)), (fo, (.65, -4.45, .25)), (fo + 2.0, (1.35, -5.35, .36)), (D + .3, (1.55, -5.25, .40))]
    aim = [(0., (.05, 0, -.10)), (fo, (.05, 0, -.20)), (fo + 2.0, (.05, 0, -.44)), (D + .3, (.05, 0, -.42))]
    camera(lambda t: path_at(cam, t), lambda t: path_at(aim, t), 45, 3.2, lambda t: (0, -.35, .0), shake=.004, kick=lambda t: .008 * math.exp(-5 * (t - bk)) if t >= bk else 0)


# ---------------------------------------------------------------- story: the engineer's workshop
def toy_car(p, m, s=1.):
    e = empty(p)
    e.scale = (s, s, s)
    prism([(-.20, .035), (.20, .035), (.21, .075), (.19, .10), (.10, .11), (.055, .165), (-.06, .17), (-.11, .11), (-.20, .10)], .13, m, e, bevel=.012)
    prism([(-.09, .112), (.085, .112), (.05, .152), (-.055, .156)], .136, mat("vinyl", (.55, .72, .80), .2), e, bevel=.003)
    for x in (-.12, .12):
        cyl(.042, .15, (x, 0, .04), INK(), e, (P / 2, 0, 0), 22)
        cyl(.018, .16, (x, 0, .04), BRASS(), e, (P / 2, 0, 0), 14)


def shot_story(D, E):
    dw, sp, lg = E["draw"], E["stamp"], E["lamp_glow"]
    world((.28, .18, .10), .55, (.40, .30, .20))
    stage((.26, .13, .055), (.34, .19, .085), 1.7)
    for i in range(12):
        box((.30, .05, 3.6), (-1.75 + i * .32, 1.57, 1.5), WOOD() if i % 2 else mat("wood", (.31, .145, .052), .5, scale=3), None, .012)
    sky_panel((-.62, 1.52, 1.50), .74, .92, (.34, .56, .78), 3, 4, .03)
    plate(rrect(.90, 1.08, .05), rrect(.74, .92, .03), .09, CRM(), None, (-.62, 1.48, 1.50), .012)
    box((.035, .05, .92), (-.62, 1.46, 1.50), CRM(), None, .006)
    box((.74, .05, .035), (-.62, 1.46, 1.55), CRM(), None, .006)
    box((1.25, .26, .05), (.55, 1.42, 1.72), DWOOD(), None, .012)
    box((1.25, .26, .05), (.55, 1.42, 1.22), DWOOD(), None, .012)
    toy_car((.30, 1.38, 1.745), PET(), 1.1)
    toy_car((.84, 1.38, 1.745), CRM(), 1.0)
    for i in range(6):
        cyl(.035, .24, (.06 + i * .075, 1.42, 1.282 + .05 * (i % 2)), CRM(), None, (P / 2, 0, 0), 16)
    for i, c in enumerate((PET, TAN, CRM, PET, WOOD)):
        box((.055, .18, .24 + .03 * (i % 3)), (.66 + i * .062, 1.40, 1.37 + .015 * (i % 3)), c(), None, .008)
    box((1.3, .42, .06), (.75, 1.30, .72), DWOOD(), None, .015)
    for x in (.18, 1.3):
        box((.07, .36, .70), (x, 1.30, .35), DWOOD(), None, .012)
    lathe([(.08, 0), (.09, .02), (.075, .15), (.08, .17)], BRASS(), None, (.35, 1.28, .75), n=24)
    for i in range(4):
        cyl(.008, .24, (.32 + i * .02, 1.28, .95), (WOOD, CRM, PET, BRASS)[i](), None, (.1 * (i - 1.5), .12 * (i - 1.5), 0), 8)
    # drawing board on its stand; board coordinates are u right, v up, o out of the sheet
    bc, tl, ya = (.32, -.02, .95), -.35, -.50
    bd = empty(bc, None, (tl, 0, ya))
    def onboard(q):
        u, v, o = q
        y1, z1 = -o * math.cos(tl) - v * math.sin(tl) * 1., -o * math.sin(tl) + v * math.cos(tl)
        return (bc[0] + u * math.cos(ya) - y1 * math.sin(ya), bc[1] + u * math.sin(ya) + y1 * math.cos(ya), bc[2] + z1)
    box((.84, .035, .66), (0, .025, 0), WOOD(), bd, .01)
    box((.74, .006, .56), (0, .003, 0), mat("paint", (.055, .20, .33), .7), bd, 0)
    box((.84, .11, .02), (0, -.045, -.337), DWOOD(), bd, .006)
    for u in (-.35, .35):
        for v in (-.26, .26):
            ball(.011, (u, -.003, v), BRASS(), bd, n=10)
    chalk = mat("emit", (.84, .78, .62), emit=.8)
    def stroke(u0, v0, u1, v1, w=.006):
        box((math.hypot(u1 - u0, v1 - v0), .004, w), ((u0 + u1) / 2, -.002, (v0 + v1) / 2), chalk, bd, 0, (0, -math.atan2(v1 - v0, u1 - u0), 0))
    for s in ((-.29, .17, .09, .17), (.09, .09, .09, .19), (.09, .19, .24, .19), (.24, .19, .24, .09), (.24, .09, .09, .09), (-.29, .05, -.29, .23), (-.31, .05, -.31, .23), (-.31, .05, -.29, .05), (-.31, .23, -.29, .23), (-.33, .14, .32, .14), (.24, .12, .33, .05), (.24, .16, .33, .09)):
        stroke(*s, w=.003 if s[1] == .14 else .006)
    plate(circ(.085, 40, (.20, -.10)), circ(.078, 40, (.20, -.10)), .004, chalk, bd, (0, -.002, 0), 0)
    plate(circ(.030, 40, (.20, -.10)), circ(.024, 40, (.20, -.10)), .004, chalk, bd, (0, -.002, 0), 0)
    for i in range(3):
        q = P / 2 + i * 2 * P / 3
        stroke(.20 + .03 * math.cos(q), -.10 + .03 * math.sin(q), .20 + .078 * math.cos(q), -.10 + .078 * math.sin(q), .005)
    ln = empty((-.29, -.004, .11), bd)
    box((1, .005, .010), (.5, 0, 0), mat("emit", (1, .90, .66), emit=1.5), ln, 0)
    draw = lambda t: smooth(dw, dw + 1.2, t)
    bake(ln, scale=lambda t: (max(.001, .38 * draw(t)), 1, 1))
    for sg in (-1, 1):
        tube([(.34 + sg * .24, .12 - sg * .13, .95), (.38 + sg * .27, .16 - sg * .14, .45), (.40 + sg * .30, .16 - sg * .16, .0)], .024, DWOOD(), None, 12)
    tube([(.13, .28, .32), (.66, -.02, .32)], .018, BRASS(), None, 12)
    # the engineer
    at, yaw = (-.42, -.10, 0), .90
    f = person(at, (.86, .77, .58), hair=(.13, .085, .05), pants=(.10, .065, .04), shirt=(.10, .25, .28), yaw=yaw)
    for z in (.02, .30):
        ball(.015, (0, -.205, z), BRASS(), f.body, n=10)
    for x in (-.105, .105):
        gx = empty((x, -.300, .265), f.head, (0, 0, x * 1.1))
        plate(circ(.072, 32), circ(.060, 32), .012, BRASS(), gx, (0, 0, 0), .003)
    cyl(.006, .07, (0, -.312, .275), BRASS(), f.head, (0, P / 2, 0), 8)
    f.pose((-.25, .22), (-1.2, .1))
    f.blink((1.0, 2.35, 3.7, 5.2))
    f.brow(lambda t: (.03 * smooth(sp, sp + .4, t), .08 - .22 * smooth(sp, sp + .5, t)))
    bake(f.head, rot=lambda t: (.10 * (1 - smooth(3.3, 3.9, t)) + .09 * smooth(sp - .15, sp, t) * (1 - smooth(sp + .2, sp + .6, t)), 0, .18 * draw(t) * (1 - smooth(1.9, 2.2, t)) - .55 * smooth(3.3, 4.0, t)))
    keys = [(0., (-.28, .10, .17)), (dw - .05, (-.36, .06, .075)), (dw, (-.36, .06, .075)), (dw + 1.2, (.02, .06, .075)), (1.85, (.0, .06, .16)), (2.05, (-.26, -.25, .085)),
            (2.22, (-.12, -.255, .09)), (sp - .17, (-.15, -.07, .25)), (sp, (-.15, -.09, .076)), (sp + .25, (-.15, -.09, .076)), (sp + .55, (-.15, -.07, .24)), (sp + .95, (-.12, -.255, .09)), (4.1, (-.18, -.14, .30)), (D + .1, (-.24, -.04, .32))]
    hand = lambda t: path_at(keys, t)
    reach(f, "R", lambda t: onboard(hand(t)), at, yaw)
    loc_of = lambda q: (q[0], -q[2], q[1])
    pc = empty((0, 0, 0), bd)
    bake(pc, loc=lambda t: loc_of(hand(min(t, 2.05))))
    tube([(-.055, -.060, -.040), (.056, .060, .040)], .012, mat("vinyl", (.86, .56, .10), .4), pc, 8)
    ball(.012, (.066, .070, .047), INK(), pc, n=8)
    se = empty((0, 0, 0), bd)
    bake(se, loc=lambda t: loc_of(hand(clamp(t, 2.22, sp + .95))))
    lathe([(.001, -.105), (.030, -.095), (.036, -.07), (.020, -.035), (.018, .015), (.034, .03)], WOOD(), se, (0, 0, 0), (-P / 2, 0, 0), n=26)
    lathe([(.060, .028), (.068, .036), (.068, .064), (.064, .070)], BRASS(), se, (0, 0, 0), (-P / 2, 0, 0), n=36)
    seal = CRM()
    for o in (gear(.073, .007, 22, seal, bd, (-.15, -.003, -.09), tooth=.10), plate(circ(.054, 40), circ(.046, 40), .005, PET(), bd, (-.15, -.008, -.09), 0), gear(.032, .005, 8, PET(), bd, (-.15, -.008, -.09), tooth=.25), disc(.013, .006, seal, bd, (-.15, -.011, -.09), 20)):
        show_from(o, sp)
    # vermilion model on its stand
    stand = (.34, -.66, 0)
    lathe([(.17, 0), (.17, .03), (.06, .07), (.045, .20), (.065, .30), (.045, .42), (.07, .47), (.20, .485), (.20, .515)], DWOOD(), None, stand, n=36)
    md = empty((.34, -.66, .665), None, (0, P / 2 - .22, 0))
    for x in (-.09, .10):
        cyl(.011, .15 + x * .2, (.34 + x, -.66, .580 + x * .1), BRASS(), None, n=12)
    cutaway([(.048, -.20), (.048, .035)], SAFE(), md, wall=.011, open_=CUT, n=40)
    hoop(.026, -.20, .03, BRASS(), md, .030)
    mm = empty((0, 0, 0), md)
    sl = lambda t: smooth(3.55, 4.35, t) - .85 * smooth(4.75, 5.6, t)
    bake(mm, loc=lambda t: (0, 0, -.085 * sl(t)))
    shaft(mm, .030, -.06, .19)
    wheel(mm, (0, 0, .215), .095, (-P / 2, 0, P / 2))
    # desk lamp
    tube([(.66, .02, 1.22), (.74, .06, 1.62), (.56, -.02, 1.86), (.34, -.16, 1.78)], .016, BRASS(), None, 12)
    ball(.030, (.66, .02, 1.24), BRASS(), None, n=16)
    lathe([(.145, 0), (.150, .01), (.085, .12), (.035, .17), (.03, .20)], PET(), None, (.34, -.18, 1.58), (.22, .12, 0), n=36)
    lathe([(.152, -.006), (.156, .004), (.150, .014)], BRASS(), None, (.34, -.18, 1.58), (.22, .12, 0), n=36)
    ball(.055, (.335, -.19, 1.565), mat("emit", (1, .74, .38), emit=9.), None, n=18)
    glow = lambda t: 1 + .08 * wob(t, 3, 2) + 1.1 * smooth(lg - .25, lg + .35, t)
    l = point((.33, -.24, 1.47), 0, (1, .62, .28), .06)
    bake_energy(l, lambda t: 15 * glow(t))
    l2 = point((.05, -.75, 1.35), 0, (1, .66, .34), .15)
    bake_energy(l2, lambda t: 7 * glow(t))
    three_lights((-.05, 0, .95), 1.0, 1.2)
    area((-.9, .5, 2.4), (.2, 1.6, 1.2), 42, (1, .78, .52), 1.2)
    area((.9, -.2, 2.6), (.3, 1.6, 1.2), 32, (1, .74, .46), 1.2)
    dust((.15, -.5, 1.2), (.6, .3, .6), 26, 9, (1, .78, .45), .004)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.50, -3.35, 1.38), (.14, -2.90, 1.16), k(t)), lambda t: vlerp((-.02, 0, .84), (.0, 0, .80), k(t)), 45, 2.8, lambda t: (0, -.2, 1.0), shake=.004, kick=lambda t: .006 * math.exp(-9 * (t - sp)) if t >= sp else 0)


# ---------------------------------------------------------------- close: over the shoulder, back to the hook
def shot_close(D, E):
    pu, rd = E["push_in"], E["ready"]
    idle = .28 * (rd - D)
    cockpit(lambda t: 1.0 * (smooth(.10, .85, t) - smooth(1.10, 1.80, t)) + max(idle, .28 * (t - D)),
            lambda t: .12 * math.sin(1.1 * (t - D)) * smooth(rd - .6, rd, t) + .10 * math.sin(2.2 * t) * (1 - smooth(1.6, 2.4, t)),
            lambda t: 1 - smooth(pu - .5, rd - .03, t))
    s, at = 2.8, (-1.55, -3.3, -2.1)
    f = sit(person(at, yaw=P, **HERO))
    f.root.scale = (s, s, s)
    f.arms(lambda t: {"L": (-.75 - .12 * smooth(.2, .9, t), .14), "R": (-.75, .14)})
    bake(f.head, rot=lambda t: (.10 * smooth(.1, .8, t) - .10 * smooth(1.1, 1.8, t), .05 * math.sin(1.7 * t), .30 * smooth(.2, .9, t) - .12 * smooth(1.3, 2.1, t)))
    # seat with upholstery seen from behind
    box((2.2, 2.4, .46), (-1.55, -3.1, -1.27), TAN(), None, .16)
    box((1.9, 2.0, 1.45), (-1.55, -3.1, -2.25), DARK(), None, .05)
    box((2.2, .42, 1.55), (-1.55, -4.22, -.60), TAN(), None, .16)
    for i in range(6):
        box((.24, .10, 1.20), (-2.35 + i * .32, -4.43, -.62), mat("vinyl", (.52, .28, .11), .5), None, .045)
    for z in (-1.27, .03):
        box((1.95, .05, .045), (-1.55, -4.45, z), BRASS(), None, .015)
    for i in range(5):
        ball(.04, (-2.19 + i * .32, -4.48, -.62), BRASS(), None, n=12)
    l = area((2.6, -9.4, 5.2), (-1.0, -3.3, .8), 0, (1, .86, .66), 2.2)
    bake_energy(l, lambda t: 620 * (1 - smooth(pu, rd + .4, t)))
    l2 = point((-.1, 2.9, .95), 0, AMBER, .2)
    bake_energy(l2, lambda t: 130 * (1 - smooth(pu - .2, rd - .1, t)))
    dust((0, -1.2, .1), (1.3, .8, 1.5), 26, 3, (1, .78, .5), .007)
    k = lambda t: smooth(pu - .75, rd + .50, t)
    end = lambda t: (HOOK_CAM[0] + .05 * (t - D), HOOK_CAM[1] + .10 * (t - D), HOOK_CAM[2])
    camera(lambda t: vlerp((1.55 - .10 * t, -11.4 + .30 * t, 2.35), end(t), k(t)), lambda t: vlerp((-.62, 0, -.10), HOOK_AIM, k(t)),
           45, 2.0, lambda t: vlerp((0, -1.2, 0), (0, -.15, 0), k(t)), shake=.003)

def ghost_column(parent, s, back):
    """Translucent copy of the whole rigid assembly (rod, hub, spokes, rim) around the wheel of scale s.
    The parent's local +X is the column axis towards the driver; nothing reaches beyond the hub cap. Returns its parts."""
    G, GL = own("ghostbody", (.40, .48, .54), .50, .22, .3), own("ghostedge", (.90, .95, 1.), .95, .85, .4)
    g = empty((0, 0, 0), parent, (0, 0, P / 2))
    g.scale = (s, s, s)
    hoop_at = lambda r, y, th, m, n=96: tube([(r * math.sin(2 * P * 1.01 * i / n), y, -r * math.cos(2 * P * 1.01 * i / n)) for i in range(n + 1)], th, m, g, 12)
    parts = [hoop_at(1., 0, .152, G, 160)]
    # pale outlines: outer, inner, front and back of the rim, then the edges of the hub
    for r, y in ((1.15, 0), (.85, 0), (1., -.152), (1., .152)):
        parts.append(hoop_at(r, y, .016, GL))
    for r, y in ((.475, .40), (.475, .15), (.415, -.09), (.30, -.235)):
        parts.append(hoop_at(r, y, .014, GL))
    parts.append(lathe([(.001, -.44), (.465, -.43), (.475, -.15), (.415, -.12), (.415, .09), (.385, .155), (.345, .18), (.29, .235), (.17, .275), (.001, .30)], G, g, (0, 0, 0), (P / 2, 0, 0), n=48))
    for ang in (0, P, P / 2):
        e = empty((0, .02, 0), g, (0, ang, 0))
        parts.append(plate(rrect(.56, .28, .08), rrect(.38, .07, .03), .10, G, e, (.64, 0, 0), .01))
        for z in (-.14, .14):
            parts.append(box((.46, .02, .02), (.64, -.055, z), GL, e, 0))
    # the rigid rod, fixed to the back of the hub
    a, b = -back, -.43 * s
    parts.append(cyl(.056, b - a, ((a + b) / 2, 0, 0), G, parent, (0, P / 2, 0), 32))
    for q in range(6):
        c = q * P / 3 + .3
        parts.append(box((b - a, .007, .007), ((a + b) / 2, .057 * math.cos(c), .057 * math.sin(c)), GL, parent, 0))
    for o in parts:
        o.visible_shadow = False
    return parts
