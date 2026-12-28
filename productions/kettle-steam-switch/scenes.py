"""Scenes of kettle-steam-switch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# ---------------------------------------------------------------- constants
FS, FLOOR, FLIP = 2.2, -1.35, .54            # figure scale in kettle units, kitchen floor, moment the switch snaps
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SAGE = lambda: mat("paint", (.33, .55, .52), .35)
PET = lambda: mat("paint", (.018, .085, .11), .38)
PETL = lambda: mat("paint", (.05, .19, .23), .5)
CRM = lambda: mat("paint", (.88, .76, .56), .35)
OAK = lambda: mat("wood", (.44, .23, .09), .5, scale=3)
WALNUT = lambda: mat("wood", (.20, .10, .045), .55, scale=3)
BEAD = lambda: own("steambead", (.90, .95, 1), .85, .55, .3)
STILL = lambda t: -1.
HP = [(.34, 0, 1.0), (.58, 0, 1.11), (.82, 0, 1.07), (.93, 0, .88), (.90, 0, .66), (.77, 0, .53), (.66, 0, .42), (.645, 0, .34)]
BP = [(.46, .12), (.50, .17), (.505, .30), (.48, .65), (.44, 1.0), (.42, 1.06)]
LID = [(.425, 1.06), (.435, 1.085), (.37, 1.14), (.16, 1.18), (.04, 1.185)]
PIV, FOOT = (1.04, 0, .32), (.76, 0, .31)    # switch pivot, centre of the housing at the foot of the handle
H0, H1, T0 = (1.26, -.93, .42), (1.17, -.86, .40), (1.115, 0, .29)   # opening framing, shared by hook and close


# ---------------------------------------------------------------- small helpers
def curve(P, n=5):
    """Dense smooth path through the points P."""
    Q, out = [P[0]] + list(P) + [P[-1]], []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for j in range(n):
            u = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in range(3)))
    return out + [tuple(P[-1])]


def offset(path, d, y=0.):
    """Path shifted sideways by d in the picture plane and by y in depth."""
    out, n = [], len(path)
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        tx, tz = b[0] - a[0], b[2] - a[2]
        q = math.sqrt(tx * tx + tz * tz) + 1e-6
        out.append((p[0] - tz / q * d, p[1] + y, p[2] + tx / q * d))
    return out


def arc(r, z, a0=0., a1=6.2, n=44, cx=0., cy=0.):
    return [(cx + r * math.cos(lerp(a0, a1, i / n)), cy + r * math.sin(lerp(a0, a1, i / n)), z) for i in range(n + 1)]


def glide(K):
    """Continuous move through keys [(time, point), ...] without stopping at them."""
    n = len(K)
    def slope(i, k):
        a, b = K[max(0, i - 1)], K[min(n - 1, i + 1)]
        return (b[1][k] - a[1][k]) / (b[0] - a[0])
    def at(t):
        i = max([0] + [j for j in range(n - 1) if K[j][0] <= t])
        a, b = K[i], K[i + 1]
        h = b[0] - a[0]
        u = clamp((t - a[0]) / h)
        return tuple((2 * u ** 3 - 3 * u * u + 1) * a[1][k] + (u ** 3 - 2 * u * u + u) * h * slope(i, k) + (3 * u * u - 2 * u ** 3) * b[1][k] + (u ** 3 - u * u) * h * slope(i + 1, k) for k in range(3))
    return at


def glow(build, level, D, n=7, hi=4.5):
    """Amber glow that rises and falls: nested shells build(material, extra radius) switched on step by step."""
    for k in range(n):
        q = (k + .5) / n
        ts = [i / 48 for i in range(int(D * 48) + 2) if level(i / 48) >= q]
        if ts:
            o = build(mat("emit", vlerp((1, .30, .04), (1, .46, .11), k / (n - 1)), emit=lerp(.25, hi, q * q)), .0012 * (k + 1))
            show_from(o, ts[0], ts[-1] + .02 if ts[-1] < D - .06 else 1e9)


def bolt(parent, loc, r=.03, m=None):
    lathe([(r * 1.35, -r * .3), (r * 1.35, 0)], STEEL(), parent, loc, (math.pi / 2, 0, 0), n=18, sharp=True)
    lathe([(r, 0), (r, r * .8)], m or BRASS(), parent, loc, (math.pi / 2, 0, 0), n=6, sharp=True)


def dome(parent, loc, r, sn, rot=(0, math.pi / 2, 0), open_=150, h=.34):
    """The hero part: vermilion snap disc in its brass clip ring. sn(t) = -1 bulges against the axis, +1 along it."""
    e = empty(loc, parent, rot)
    hh, th = r * h, r * .05
    K = [i / 12 for i in range(13)]
    prof = [(max(.001, r * q), hh * (1 - q * q) - th) for q in K] + [(max(.001, r * q), hh * (1 - q * q)) for q in reversed(K)]
    o = lathe(prof, SAFE(), e, n=52)
    bake(o, scale=lambda t: (1, 1, (lambda s: s if abs(s) > .05 else .05)(sn(t))))
    cutaway([(r * 1.16, -r * .10), (r * 1.16, r * .10)], BRASS(), e, wall=r * .13, open_=open_, rim=STEEL())
    return e


def paddle(parent, loc, ang, s=1.):
    """Chunky cream switch. ang(t): positive = pressed down, negative = up."""
    r = empty(loc, parent)
    r.scale = (s, s, s)
    q = empty((0, 0, 0), r)
    prism([(-.035, -.04), (.10, -.055), (.22, -.06), (.275, -.04), (.29, 0), (.275, .045), (.22, .06), (.10, .04), (-.035, .04)], .19, CRM(), q, bevel=.016)
    for i in range(4):
        x = .125 + i * .032
        cyl(.0085, .15, (x, 0, .041 + (x - .1) * .167), mat("paint", (.72, .56, .36), .4), q, (math.pi / 2, 0, 0), 14)
    prism(rrect(.13, .035, .016), .012, mat("paint", (.72, .56, .36), .4), q, (.165, -.094, -.002), bevel=.003)
    for sg in (-1, 1):
        disc(.056, .032, PET(), r, (0, sg * .118, 0), 32)
        bolt(r, (0, sg * .118 - .017, 0), .022)
    bake(q, rot=lambda t: (0, ang(t), 0))
    return q


def mug(loc, col=(.75, .62, .42), s=1., parent=None, side=1):
    r = empty(loc, parent)
    r.scale = (s, s, s)
    M = mat("paint", col, .3)
    lathe([(.001, 0), (.13, 0), (.155, .03), (.165, .33), (.158, .345), (.145, .33), (.135, .05), (.001, .045)], M, r, n=30)
    lathe([(.160, .235), (.167, .245), (.168, .275), (.163, .285)], CRM(), r, n=30)
    tube(curve([(side * .15, 0, .27), (side * .25, 0, .27), (side * .27, 0, .17), (side * .22, 0, .09), (side * .145, 0, .09)], 4), .022, M, r, 10)
    return r


# ---------------------------------------------------------------- figures
def actor(loc, yaw=0, **k):
    P = empty(loc, None, (0, 0, yaw))
    P.scale = (FS, FS, FS)
    return person((0, 0, 0), parent=P, **k), P


def reach(f, side, tgt, org, yaw=0., lean=lambda t: 0., w=lambda t: 1., rest=lambda t: (0., .2)):
    """Aim an arm at the world point tgt(t) with weight w(t); otherwise it follows rest(t) = (pitch, outward)."""
    sx, sg = (-.225, 1) if side == "L" else (.225, -1)
    def rot(t):
        X, Y, Z = tgt(t)
        dx, dy, c, n = (X - org[0]) / FS, (Y - org[1]) / FS, math.cos(-yaw), math.sin(-yaw)
        lx, ly, lz = dx * c - dy * n, dx * n + dy * c, (Z - org[2]) / FS - .5
        L = lean(t)
        y, z = ly * math.cos(L) + lz * math.sin(L), -ly * math.sin(L) + lz * math.cos(L) - .4
        x = lx - sx
        d = math.sqrt(x * x + y * y + z * z) + 1e-6
        p, o = rest(t)
        return (lerp(p, math.asin(clamp(y / d, -1, 1)), w(t)), lerp(sg * o, math.atan2(-x, -z), w(t)), 0)
    bake(f.arm[side], rot=rot)


# ---------------------------------------------------------------- the kettle
def kettle(D, sw, cut=False, water=False, sn=STILL, heat=None, shell=None):
    """The same kettle everywhere. Base centre at the origin, handle and switch to the right. cut = front half removed."""
    r = empty((0, 0, 0))
    lathe([(.55, 0), (.59, .02), (.58, .07), (.50, .10)], PET(), r, n=56, sharp=True)
    lathe([(.575, .040), (.597, .045), (.594, .056), (.575, .062)], BRASS(), r, n=56)
    lathe([(.30, .10), (.28, .125)], DARK(), r, n=40)
    tube(curve([(-.50, .28, .045), (-.9, .40, .024), (-1.7, .30, .024), (-2.6, .42, .024), (-3.5, .34, .024)]), .022, DARK(), r, 10)
    b = empty((0, 0, 0), r)
    if shell: bake(b, scale=shell)
    turn = (lambda p, m, w: cutaway(p, m, b, wall=w, open_=176, rim=CRM())) if cut else (lambda p, m, w: lathe(p, m, b, n=64))
    turn(BP, SAGE(), .035)
    turn(LID, PET(), .03)
    turn([(.497, .150), (.514, .160), (.516, .182), (.505, .192)], BRASS(), .02)
    turn([(.428, 1.030), (.440, 1.036), (.438, 1.052), (.424, 1.058)], BRASS(), .02)
    lathe([(.03, 1.17), (.035, 1.20), (.065, 1.215), (.07, 1.24), (.045, 1.262), (.001, 1.266)], CRM(), b, n=28)
    prism([(-.38, 1.04), (-.64, 1.06), (-.66, 1.02), (-.42, .70)], .2, SAGE(), b, (0, .10 if cut else 0, 0), bevel=.03)
    path = curve(HP)
    if cut:
        cyl(.455, .03, (0, 0, .235), STEEL(), r, n=56)
        tube(arc(.30, .262, -1.2, 4.3), .020, DARK(), r, 12)
        tube(arc(.16, .262, -1.2, 4.3, 30), .016, DARK(), r, 12)
        dome(r, (0, 0, .178), .10, lambda t: 1., (0, 0, 0))
        for x in (-.19, .19): cyl(.014, .09, (x, 0, .175), BRASS(), r, n=12)
        box((.44, .16, .02), (0, .02, .135), DARK(), r, .005)
        strap([offset(path, 0, .082)], .025, PETL(), r, .19)
        for sg in (-1, 1): strap([offset(path, sg * .087)], .18, PET(), r, .022)
        tube(path, .044, glassy((.75, .90, .95), .20), r, 14)
        plate(rrect(.50, .36, .07), rrect(.44, .30, .05), .26, PET(), r, FOOT, .008)
        box((.47, .02, .33), (FOOT[0], .118, FOOT[2]), PETL(), r, 0)
        for x in (-.17, 0, .17): box((.012, .03, .30), (FOOT[0] + x, .10, FOOT[2]), PET(), r, .003)
        for x in (-.19, .19):
            for z in (-.125, .125): bolt(r, (FOOT[0] + x, .095, FOOT[2] + z), .012)
        dome(r, (.76, 0, .30), .115, sn)
        cyl(.013, .15, (.875, 0, .30), BRASS(), r, (0, math.pi / 2, 0), 14)
        cyl(.032, .025, (.90, 0, .30), STEEL(), r, (0, math.pi / 2, 0), 18)
    else:
        tube(path, .095, PET(), r, 24)
        tube(offset(path[4:30], .0, -.088), .012, BRASS(), r, 10)
        prism(rrect(.50, .36, .07), .26, PET(), r, FOOT, bevel=.02)
        for x in (-.17, .03): bolt(r, (FOOT[0] + x, -.132, FOOT[2] - .115), .016)
        box((.07, .02, .52), (-.15, -.462, .60), CRM(), b, .008, (-.09, 0, 0))
        box((.036, .02, .46), (-.15, -.468, .60), own("gauge", (.30, .55, .72), 1, .25, .1), b, .006, (-.09, 0, 0))
    box((.02, .19, .20), (1.008, 0, .32), DARK(), r, .004)
    paddle(r, PIV, sw)
    if heat:
        glow(lambda m, e: tube(arc(.30, .262, -1.2, 4.3), .021 + e, m, r, 12), heat, D)
        glow(lambda m, e: tube(arc(.16, .262, -1.2, 4.3, 30), .017 + e, m, r, 12), heat, D)
        glow(lambda m, e: cyl(.445, .004, (0, 0, .2505 + e * .4), m, r, n=48), lambda t: heat(t) * .95, D, 6, .75)
    if water:
        lathe([(.44, .252), (.455, .30), (.435, .70), (.43, .715)], own("water", (.32, .62, .82), .36, .12, .05), r, n=48)
        rnd = random.Random(4)
        for i in range(46):
            a, q, ph, s, v = rnd.uniform(0, 6.28), .39 * math.sqrt(rnd.random()), rnd.random(), rnd.uniform(.010, .030), rnd.uniform(1.0, 1.9)
            o = ball(s, (0, 0, .3), own("bubble", (.85, .95, 1), .6, .35, .05), r, n=12)
            bake(o, loc=lambda t, a=a, q=q, ph=ph, v=v, i=i: (q * math.cos(a) + .03 * wob(t, i, 2.5), q * math.sin(a), .28 + .43 * ((t * v + ph) % 1)), scale=lambda t, ph=ph, v=v: (lambda u: (u, u, u))(min(1, .35 + ((t * v + ph) % 1), (1 - (t * v + ph) % 1) * 12)))
    return dict(root=r, body=b)


def lamp_on(D, level):
    """Little amber ready lamp on the switch housing."""
    lathe([(.034, 0), (.036, .006), (.030, .012)], BRASS(), None, (.945, -.130, .405), (math.pi / 2, 0, 0), n=26)
    disc(.024, .02, mat("paint", (.40, .22, .06), .3), None, (.945, -.136, .405), 26)
    glow(lambda m, e: disc(.024, .02, m, None, (.945, -.137 - e, .405), 26), level, D, 5, 3.)


# ---------------------------------------------------------------- the kitchen
def kitchen(night=False):
    if night: world((.012, .05, .065), .7, (.05, .15, .19))
    else: world((.30, .25, .19), .75, (.50, .48, .44))
    wall = mat("paint", (.035, .15, .175) if night else (.80, .67, .48), .6)
    box((14, 9, .1), (0, .5, FLOOR - .05), WALNUT(), None, 0)
    for i in range(12): box((.02, 9, .012), (-3.3 + i * .6, .5, FLOOR), DARK(), None, 0)
    box((14, .2, 7.4), (0, 3.32, 1.9), wall, None, 0)
    for x, w in ((-.24, 1.5),): box((7.4, w, .1), (0, x, -.05), OAK(), None, .02)          # island worktop
    box((7.0, 1.24, 1.22), (0, -.24, -.71), PET(), None, .01)
    for i in range(6):
        box((1.04, .04, .92), (-2.75 + i * 1.1, -.875, -.62), SAGE() if night else CRM(), None, .02)
        box((.80, .02, .68), (-2.75 + i * 1.1, -.898, -.62), PETL() if night else mat("paint", (.78, .64, .44), .45), None, .01)
        ball(.035, (-2.36 + i * 1.1, -.93, -.32), BRASS(), n=16)
    box((9, .76, .1), (0, 2.84, -.05), OAK(), None, .02)                                    # worktop along the wall
    box((9, .66, 1.22), (0, 2.88, -.71), SAGE(), None, .01)
    tones = [(.05, .21, .24), (.07, .26, .29), (.04, .17, .21)] if night else [(.86, .77, .62), (.80, .68, .50), (.62, .72, .66)]
    for i in range(15):
        for j in range(3): box((.455, .05, .455), (-3.36 + i * .48, 3.205, .25 + j * .48), mat("paint", tones[(i * 2 + j) % 3], .3), None, .014)
    box((3.1, .42, .07), (1.65, 3.0, 1.68), OAK(), None, .012)                              # shelf
    for x in (.35, 1.65, 2.95): prism([(-.02, -.22), (.02, -.22), (.02, 0), (-.02, 0)], .30, BRASS(), None, (x, 3.05, 1.64), bevel=.005)
    for x, c in ((.45, (.75, .45, .12)), (.92, (.20, .45, .50)), (2.75, (.80, .70, .52))): mug((x, 2.98, 1.715), c, 1.0)
    for x, c in ((1.45, (.62, .36, .14)), (1.86, (.75, .60, .34)), (2.27, (.28, .20, .10))):
        lathe([(.13, 0), (.15, .03), (.15, .36), (.11, .42)], mat("vinyl", c, .6), None, (x, 2.98, 1.715), n=24)
        lathe([(.12, .42), (.125, .50), (.03, .52), (.03, .56), (.001, .565)], BRASS(), None, (x, 2.98, 1.715), n=24)
    for x, h in ((.05, .62), (.48, .50), (.86, .40)):                                       # canisters on the back worktop
        lathe([(.17, 0), (.19, .02), (.19, h), (.17, h + .02)], CRM() if not night else PETL(), None, (x, 2.86, 0), n=30)
        lathe([(.195, h), (.195, h + .06), (.05, h + .08), (.045, h + .12), (.001, h + .13)], OAK(), None, (x, 2.86, 0), n=30)
    for x, c in ((1.55, (.75, .62, .42)), (2.0, (.22, .46, .50)), (2.45, (.75, .45, .12))): mug((x, 2.62, 0), c, 1.05)
    box((.62, .05, .85), (-2.6, 3.10, .42), WALNUT(), None, .03, (-.12, 0, 0))
    sky = mat("emit", (.015, .06, .10) if night else (.30, .58, .95), emit=1.1)            # window
    box((1.6, .04, 1.75), (-1.35, 3.20, 2.60), sky, None, 0)
    plate(rrect(1.85, 2.0, .06), rrect(1.55, 1.7, .04), .22, CRM() if not night else OAK(), None, (-1.35, 3.18, 2.60))
    box((.05, .10, 1.7), (-1.35, 3.14, 2.60), CRM() if not night else OAK(), None, .01)
    box((1.55, .10, .05), (-1.35, 3.14, 2.75), CRM() if not night else OAK(), None, .01)
    box((2.0, .36, .07), (-1.35, 3.08, 1.60), OAK(), None, .015)
    if night:
        ball(.13, (-1.75, 3.17, 2.98), mat("emit", (1, .60, .24), emit=5), None, (1, .15, 1))
        box((.035, .02, 1.1), (-1.75, 3.17, 2.35), DARK(), None, 0)
        for i in range(5): box((.12, .02, .10), (-1.2 + (i % 3) * .19, 3.17, 1.95 + (i // 3) * .22), mat("emit", (1, .55, .20), emit=1.2), None, 0)
    else:
        for x, z, s in ((-1.75, 2.35, .22), (-1.55, 2.30, .28), (-1.05, 3.05, .20), (-.88, 3.02, .15)): ball(s, (x, 3.17, z), mat("emit", (.85, .92, 1), emit=1.1), None, (1.3, .05, .6), n=20)
    lathe([(.09, 0), (.13, .20), (.16, .22)], mat("vinyl", (.60, .30, .14), .7), None, (-.75, 3.06, 1.635), n=22)
    for i in range(7): capsule(.05, .012, .34, (-.75, 3.06, 1.85), mat("vinyl", (.10, .32, .14), .5), None, (math.pi + .55 * math.cos(i * .9), .55 * math.sin(i * .9), 0), 12)
    cyl(.012, 2.2, (.35, 1.6, 4.45), DARK(), None, n=10)                                    # pendant lamp
    lathe([(.42, 3.02), (.40, 3.08), (.16, 3.30), (.06, 3.36), (.05, 3.42)], BRASS(), None, (.35, 1.6, 0), n=36)
    ball(.13, (.35, 1.6, 3.04), mat("emit", (1, .72, .40), emit=6), None, n=20)
    if night:
        area((-2.8, -3.8, 3.2), (.6, 0, .6), 330, (1, .76, .50), 1.4)
        area((4.0, -3.2, 2.4), (.9, .4, .7), 210, (.42, .70, 1), 1.8)
        area((2.6, 2.5, 2.9), (1.0, .4, .8), 150, (1, .66, .36), .8)
        area((0, .8, 4.4), (0, 3.2, 1.2), 260, (.55, .80, .95), 2.5)
    else:
        area((3.6, -4.0, 3.6), (.9, 0, .4), 400, (1, .87, .70), 1.3)
        area((-3.8, -3.2, 4.6), (.4, 0, .5), 230, (.72, .86, 1), 2.0)
        area((2.3, 2.3, 2.5), (1.0, 0, .4), 130, (1, .66, .34), .8)
        area((0, .8, 4.4), (0, 3.2, 1.2), 250, (1, .84, .62), 2.5)


def flip_ang(t):
    """Switch movement of the opening. Already creeping up at t = 0, snaps at FLIP, then rebounds."""
    a = lerp(.40, .14, smooth(-.22, FLIP - .10, t))
    a = lerp(a, -.34, smooth(FLIP - .10, FLIP, t))
    return a - ring(t - FLIP, .17, 3.0, 3.6)


def kitchen_steam():
    """Steam around the switch and from the spout, the same in the first and last shot."""
    plume((1.02, .26, .06), .22, .62, 9, lambda t: .8, "steam", .55, 3)
    plume((-.70, 0, 1.06), .26, .95, 11, lambda t: .9, "steam", .7, 8)
    rnd = random.Random(12)
    for i in range(16): ball(rnd.uniform(.004, .009), (rnd.uniform(.80, .99), -.131, rnd.uniform(.20, .34)), glassy((.85, .95, 1), .5), None, (1, .5, 1.2), n=10)


# ---------------------------------------------------------------- shots
def shot_hook(D, E):
    f = E["flip"]
    kitchen()
    kettle_v2(D, lambda t: flip_ang(t + FLIP - f))
    lamp_on(D, lambda t: 1 - smooth(f, f + .16, t))
    kitchen_steam()
    plume((1.20, .22, .10), .15, .60, 6, lambda t: smooth(f - .1, f + .4, t), "steam", .7, 21)
    dust((1.1, .1, .45), (.4, .25, .4), 18, 2, size=.0025)
    l = point((1.32, -.32, .62), 0, AMBER, .06)
    bake_energy(l, lambda t: 1.2 + 3.2 * math.exp(-((t - f) / .16) ** 2))
    w = lambda t: smooth(1.5, D + .25, t)
    # three-quarter close-up: switch large in front, handle curve and pale kettle_v2 wall behind it on the left
    A0, A1, B0 = (2.041, -.967, .42), (2.07, -1.01, .44), (1.122, -.047, .30)
    camera(lambda t: vlerp(vlerp(A0, A1, t / 1.5), (1.75, -2.85, .98), w(t)), lambda t: vlerp(B0, (.68, 0, .50), w(t)), 45, 7.,
           lambda t: vlerp((1.16, -.09, .32), (.85, -.2, .45), w(t)), shake=.0012, kick=lambda t: .006 * math.exp(-8 * (t - f)) if t >= f else 0)


def shot_steam(D, E):
    ru, ar = E["rush"], E["arrive"]
    kitchen()
    kettle_v2(D, lambda t: .40, cut=True, water=True, sn=lambda t: -1 + .10 * smooth(ar, D, t) + .03 * math.sin(t * 40) * smooth(ar, ar + .2, t), heat=lambda t: .75)
    path = curve(HP)
    fr = empty((0, 0, 0))                                                                   # front half swings away
    for p, m, w in ((BP, SAGE(), .035), (LID, PET(), .03)): cutaway(p, m, fr, rot=(0, 0, math.pi), wall=w, open_=184, rim=CRM())
    strap([offset(path, 0, -.107)], .024, PET(), fr, .19)
    prism(rrect(.50, .36, .07), .022, PET(), fr, (FOOT[0], -.145, FOOT[2]), bevel=.008)
    for x in (-.17, .17): bolt(fr, (FOOT[0] + x, -.158, FOOT[2] - .11), .016)
    op = lambda t: smooth(-.12, .85, t)
    bake(fr, loc=lambda t: (-2.7 * op(t), -.75 * math.sin(math.pi * .5 * op(t)), .05 * op(t)), rot=lambda t: (0, 0, -1.0 * op(t)))
    inn = [(-.12, 0, .76), (.08, 0, .90), (.24, 0, .97)]
    flow(inn + path + [(.68, 0, .305), (.745, 0, .30)], lambda t: smooth(.2, .7, t), BEAD(), 58, .42, .017, .009, 3)
    flow([(-.30, 0, .74), (-.18, 0, .92), (.05, 0, .99), (.30, 0, 1.0)], lambda t: 1., BEAD(), 14, .9, .017, .03, 5)
    for i, z in enumerate((.12, -.10, .02)): flow([(.742, 0, .30), (.71, -.02, .30 + z * .6), (.64, -.01, .30 + z)], lambda t: smooth(ar - .1, ar + .15, t), BEAD(), 6, 1.6, .010, .006, 9 + i)
    plume((0, 0, .72), .52, .30, 11, lambda t: .9, "steam", .9, 2)
    plume((.645, .02, .22), .09, .14, 5, lambda t: smooth(ar - .1, ar + .3, t), "steam", 1.1, 6)
    point((.60, -.34, .46), 5, (1, .80, .58), .06)
    point((.86, -.45, 1.16), 6, (1, .86, .68), .08)
    dust((.4, .35, .8), (.7, .2, .5), 20, 5, size=.003)
    camera(glide([(0, (-.15, -4.5, 1.05)), (ru - .12, (.12, -3.7, 1.08)), (ru + .38, (.52, -1.65, 1.14)), (ru + .82, (.80, -1.22, .86)), (ar, (.54, -.94, .42)), (D, (.47, -.76, .36))]),
           glide([(0, (.20, 0, .52)), (ru - .12, (.24, 0, .58)), (ru + .38, (.60, 0, .97)), (ru + .82, (.88, 0, .72)), (ar, (.77, 0, .29)), (D, (.775, 0, .27))]), 45, 5.6, shake=.002)


def shot_snap(D, E):
    p = E["pop"]
    r, H, Z = .62, .52, .15
    hh, th = r * H, r * .05
    world((.26, .22, .17), .7, (.44, .40, .34))
    # held bulging left towards the steam, trembles, then flips inside out within three frames
    sn = lambda t: lerp(-1 + .05 * smooth(p - .35, p - .02, t) + .025 * math.sin(t * 46) * smooth(p - .7, p, t), 1, smooth(p - .02, p + .08, t)) - ring(t - p - .08, .12, 7, 7)
    box((8, .1, 8), (0, .74, 0), SAGE(), None, 0)                                           # inside of the opened housing
    plate(rrect(2.65, 3.1, .25), rrect(2.38, 2.83, .18), 1.25, CRM(), None, (.12, .10, Z), .02)
    box((8, .1, 8), (0, 1.3, 0), CRM(), None, 0)
    for i in range(7): box((.045, .10, 2.9), (-.92 + i * .35, .67, Z), mat("paint", (.25, .44, .42), .45), None, .01)
    for z in (-1.0, 1.28): box((2.4, .12, .05), (.12, .66, z), mat("paint", (.25, .44, .42), .45), None, .01)
    for x in (-.92, 1.16):
        for z in (-1.08, 1.38):
            cyl(.11, .30, (x, .56, z), CRM(), None, (math.pi / 2, 0, 0), 28)
            bolt(None, (x, .40, z), .055)
    dome(None, (0, 0, Z), r, sn, h=H)
    for sg in (-1, 1):                                                                      # ring clamped top and bottom
        box((.17, .34, .20), (0, .12, Z + sg * .80), STEEL(), None, .02)
        box((.30, .50, .10), (0, .20, Z + sg * .93), PET(), None, .02)
        bolt(None, (0, -.06, Z + sg * .80), .035)
    warm = lambda t: smooth(.05, p, t) * (1 - .65 * smooth(p + .1, D, t))
    circ = [(.0, .655 * math.cos(a), Z + .655 * math.sin(a)) for a in [math.pi * 2 * i / 60 for i in range(60)]]
    glow(lambda m, e: tube(circ, .012 + e, m, None, 10), warm, D, 7, 1.7)
    bake_energy(point((-.52, -.62, Z - .25), 0, (1, .50, .16), .12), lambda t: 3 + 18 * warm(t))
    pipe = curve([(-.62, .05, 2.2), (-.65, .05, 1.55), (-.71, .03, 1.05), (-.69, 0, .74), (-.60, 0, .52)], 6)
    tube(pipe, .150, glassy((.75, .90, .95), .20), None, 22)
    for i in (5, 13): cutaway([(.195, -.05), (.195, .05)], BRASS(), None, pipe[i], (0, .05, 0), .05, 120, rim=STEEL())
    box((.40, .30, .07), (-.82, .45, 1.10), BRASS(), None, .015)
    flow(pipe + [(-.48, 0, .30), (-hh - .04, 0, Z)], lambda t: 1., BEAD(), 34, 1.15, .040, .028, 2)
    for i, (y, z) in enumerate(((-.12, .30), (-.25, -.55), (.18, -.30), (.10, -.62), (-.42, -.12))):
        flow([(-hh - .05, 0, Z), (-.41, y * .5, Z + z * .45), (-.45, y, Z + z), (-.60, y * 1.2, Z + z * 1.25)], lambda t: 1., BEAD(), 8, 1.5, .028, .015, 20 + i)
    plume((-.62, .1, -.35), .36, .8, 8, lambda t: .5, "steam", .8, 4)
    rod = empty((-hh, 0, Z))                                                                # push rod rides on the centre of the disc
    rx = lambda t: hh * sn(t) + th * (1 - sn(t)) / 2 + .008
    bake(rod, loc=lambda t: (rx(t), 0, Z))
    cyl(.050, 1.30, (.68, 0, 0), BRASS(), rod, (0, math.pi / 2, 0), 28)
    ball(.062, (.043, 0, 0), STEEL(), rod, (.7, 1, 1))
    ball(.062, (1.33, 0, 0), STEEL(), rod)
    cyl(.14, .05, (.36, 0, 0), STEEL(), rod, (0, math.pi / 2, 0), 32)
    for x in (.50, .60, .70, .80): cyl(.057, .022, (x, 0, 0), DARK(), rod, (0, math.pi / 2, 0), 24)
    sp = empty((.81, 0, Z), None, (0, -math.pi / 2, 0))                                     # return spring between collar and bearing
    spring(.10, 1., 5, STEEL(), .015, sp)
    bake(sp, scale=lambda t: (1, 1, max(.07, .81 - (rx(t) + .385))))
    cutaway([(.17, -.05), (.17, .05)], BRASS(), None, (.86, 0, Z), (0, math.pi / 2, 0), .105, 150, rim=STEEL())
    box((.10, .40, .62), (.86, .22, Z - .46), PET(), None, .02)
    box((.34, .46, .08), (.86, .22, Z - .80), PET(), None, .02)
    for x in (.75, .97): bolt(None, (x, -.02, Z - .79), .03)
    three_lights((0, 0, .15), 1.7)
    area((.8, -3.5, 2.6), (0, .7, .2), 90, (1, .92, .80), 1.6)
    dust((0, -.5, .2), (.9, .4, 1.1), 22, 6)
    # camera stays in the plane of the rim, only a slow push in: the bulge reads as a pure profile
    zc = lambda t: lerp(.05, -.01, smooth(0, D, t))
    camera(lambda t: (0, lerp(-4.3, -3.85, t / D), zc(t) + .02), lambda t: (0, 0, zc(t)), 45, 4.5, lambda t: (0, -.15, Z), shake=.0012, kick=lambda t: .018 * math.exp(-8 * (t - p)) if t >= p else 0)


def shot_lever(D, E):
    tr, fl, pa = E["trip"], E["fling"], E["part"]
    co = fl + .055                                                                          # the thrown lever hits the blade: contacts open, wire goes dark
    PX, PZ, DX, DZ, r = -.22, -.55, -.70, .25, .38
    BX, BZ, SX = .50, -.35, 1.41                                                            # blade hinge, pivot of the outer switch
    hh = r * .34
    world((.05, .08, .09), .7, (.20, .22, .22))
    sn = lambda t: -1 + 1.45 * smooth(tr - .02, tr + .06, t) + .55 * smooth(tr + .25, fl, t) - ring(t - tr - .06, .14, 7, 6) + .035 * math.sin(t * 44) * smooth(fl - .5, fl, t) * (1 - smooth(fl, fl + .05, t))
    tip = lambda t: DX + hh * sn(t) + .332
    def la(t):                                                                              # lever angle: pushed past the middle by the tip, then thrown by the spring in one stroke
        a = math.atan((tip(min(t, fl)) + .055 - PX) / .8)
        a = lerp(a, .84, smooth(fl, fl + .10, t))
        return a - abs(ring(t - fl - .10, .06, 3, 6))
    at = lambda t, d: (PX + d * math.sin(la(t)), PZ + d * math.cos(la(t)))
    def blade(t):                                                                           # blade rests against the round head of the lever
        x, z = at(t, 1.28)
        dx, dz = x - BX, z - BZ
        return max(0, math.atan(dx / dz) + math.asin(clamp(.082 / math.sqrt(dx * dx + dz * dz))))
    # housing in section, cream wall outside
    box((12, .1, 10), (0, 1.9, 0), mat("paint", (.62, .47, .30), .6), None, 0)
    for i in range(9): box((.05, .06, 10), (-3 + i * .75, 1.83, 0), WALNUT(), None, .01)
    plate(rrect(2.44, 2.95, .20), rrect(2.22, 2.73, .13), .95, PET(), None, (.07, .10, .08), .02)
    plate(rrect(2.45, 2.96, .20), rrect(2.31, 2.82, .16), .03, CRM(), None, (.07, -.385, .08), .006)
    box((2.32, .06, 2.85), (.07, .52, .08), PETL(), None, 0)
    for i in range(7): box((.03, .08, 2.7), (-.90 + i * .325, .47, .08), PET(), None, .006)
    for x in (-.93, 1.07):
        for z in (-1.17, 1.33): cyl(.08, .28, (x, .36, z), PETL(), None, (math.pi / 2, 0, 0), 24); bolt(None, (x, .21, z), .042)
    # steam pipe, disc and its tip
    pipe = curve([(-.86, .1, 2.0), (-.86, .1, 1.3), (-.89, .05, .85), (-.91, 0, .45), (-.88, 0, .27)], 5)
    tube(pipe, .075, glassy((.75, .90, .95), .22), None, 16)
    flow(pipe, lambda t: 1., BEAD(), 20, 1.0, .026, .015, 3)
    cutaway([(.11, -.04), (.11, .04)], BRASS(), None, (-.86, .1, 1.36), wall=.035, rim=STEEL())
    dome(None, (DX, 0, DZ), r, sn)
    for sg in (-1, 1): box((.12, .36, .10), (DX, .16, DZ + sg * .485), STEEL(), None, .015); box((.10, .20, .07), (DX, .38, DZ + sg * .485), BRASS(), None, .01)
    rod = empty((DX, 0, DZ))
    bake(rod, loc=lambda t: (DX + hh * sn(t), 0, DZ))
    cyl(.034, .29, (.16, 0, 0), BRASS(), rod, (0, math.pi / 2, 0), 22)
    ball(.048, (.284, 0, 0), STEEL(), rod)
    cyl(.07, .03, (.10, 0, 0), STEEL(), rod, (0, math.pi / 2, 0), 24)
    # vermilion lever
    lv = empty((PX, 0, PZ))
    bake(lv, rot=lambda t: (0, la(t), 0))
    prism([(-.10, -.09), (0, -.13), (.10, -.09), (.115, .02), (.07, .22), (.05, 1.18), (-.05, 1.18), (-.07, .22), (-.115, .02)], .15, SAFE(), lv, bevel=.018)
    cyl(.062, .17, (0, 0, 1.22), SAFE(), lv, (math.pi / 2, 0, 0), 28)
    cyl(.045, .62, (PX, .14, PZ), STEEL(), None, (math.pi / 2, 0, 0), 24)
    bolt(None, (PX, -.16, PZ), .055)
    box((.34, .20, .34), (PX, .36, PZ), PET(), None, .03)
    # over-centre spring in front of the lever
    AZ, SY = -1.04, -.14
    s0 = empty((PX, SY, AZ))
    spring(.062, 1., 11, STEEL(), .014, s0)
    def spr(t):
        x, z = at(t, .55)
        return (x - PX, z - AZ)
    bake(s0, rot=lambda t: (0, math.atan2(*spr(t)), 0), scale=lambda t: (1, 1, math.sqrt(spr(t)[0] ** 2 + spr(t)[1] ** 2)))
    cyl(.022, .16, (0, -.10, .55), BRASS(), lv, (math.pi / 2, 0, 0), 16)
    cyl(.025, .62, (PX, .14, AZ), BRASS(), None, (math.pi / 2, 0, 0), 16)
    # contacts: hinged blade on the right, fixed contact hanging from the top terminal
    bl = empty((BX, 0, BZ))
    bake(bl, rot=lambda t: (0, blade(t) + abs(ring(t - fl - .10, .045, 5, 4)), 0))
    box((.040, .22, 1.25), (0, 0, .625), BRASS(), bl, .008)
    cyl(.085, .06, (-.05, 0, 1.15), BRASS(), bl, (0, math.pi / 2, 0), 28)
    cyl(.03, .07, (.03, 0, 1.15), STEEL(), bl, (0, math.pi / 2, 0), 18)
    box((.20, .36, .16), (BX, .06, -.41), CRM(), None, .02)
    bolt(None, (BX, -.13, -.41), .035)
    cyl(.078, .06, (.39, 0, .80), BRASS(), None, (0, math.pi / 2, 0), 28)
    box((.05, .22, .67), (.335, 0, 1.055), BRASS(), None, .008)
    box((.26, .36, .14), (.32, .06, 1.33), CRM(), None, .02)
    bolt(None, (.32, -.13, 1.33), .035)
    # wire to the element, glowing until the contacts part
    w1 = curve([(.34, .10, 1.38), (.36, .10, 1.62), (.52, .10, 1.80), (.52, .10, 2.4)], 5)
    w2 = curve([(.50, .12, -.46), (.58, .14, -.62), (.62, .16, -.80), (.45, .18, -.95)] + [(.28 - i * .105, .20, -.95 + (.085 if i % 2 else -.085)) for i in range(11)], 4)
    on = lambda t: 1 - smooth(co, co + .08, t)
    for w, q in ((w1, .034), (w2, .034)):
        tube(w, q, DARK(), None, 12)
        glow(lambda m, e, w=w, q=q: tube(w, q + e * 1.6, m, None, 12), on, D, 5, 2.6)
        flow(w, on, mat("emit", (1, .60, .20), emit=5), 12, .9, .042, 0, 7)
    bake_energy(point((.2, -.35, -.80), 0, AMBER, .1), lambda t: 15 * on(t))
    sparks((.43, -.05, .80), co, co + .09, 26, direction=(.2, -.6, .5), speed=1.1, spread=.45, size=.006)
    bake_energy(point((.44, -.35, .85), 0, (1, .72, .40), .05), lambda t: 16 * math.exp(-11 * (t - co)) if t >= co else 0)
    # push rod through the side wall: the same stroke lifts the outer switch
    LL, EZ = 1.515, .07
    lk = empty((0, .17, 0))
    bake(lk, loc=lambda t: (at(t, .30)[0], .17, at(t, .30)[1]), rot=lambda t: (0, -math.asin((EZ - at(t, .30)[1]) / LL), 0))
    cyl(.026, LL, (LL / 2, 0, 0), STEEL(), lk, (0, math.pi / 2, 0), 18)
    cyl(.05, .12, (0, -.03, 0), BRASS(), lk, (math.pi / 2, 0, 0), 20)
    cyl(.085, .10, (1.17, .17, .03), BRASS(), None, (0, math.pi / 2, 0), 28)
    end = lambda t: at(t, .30)[0] + math.sqrt(LL * LL - (EZ - at(t, .30)[1]) ** 2)
    ps = lambda t: -math.asin(clamp((end(t) - SX) / .14, -.30, .36)) - ring(t - fl - .10, .16, 3.2, 3.2)
    q = paddle(None, (SX, 0, .21), ps, 1.6)
    box((.035, .04, .105), (0, .106, -.045), STEEL(), q, .006)
    box((.20, .07, .20), (1.37, .255, .21), PET(), None, .02)                               # bracket carrying the switch pivot
    three_lights((0, 0, .2), 1.9)
    area((.6, -3.6, 3.0), (.1, 0, .3), 120, (1, .90, .76), 1.4)
    area((-2.4, .9, 2.6), (0, 1.9, .5), 90, (1, .76, .48), 1.5)
    dust((0, -.6, .2), (1.0, .3, 1.2), 22, 8)
    kick = lambda t: .026 * (math.exp(-7 * (t - co)) if t >= co else 0) + .012 * (math.exp(-9 * (t - tr)) if tr <= t < fl else 0)
    # disc and lever first, blade and gap centred at the snap, then a slow drift that brings in the raised switch
    camera(glide([(0, (-1.0, -4.1, .60)), (tr + .4, (-.50, -4.5, .48)), (fl, (.20, -4.75, .36)), (pa, (.85, -5.2, .42)), (D, (1.15, -5.4, .48))]),
           glide([(0, (-.32, 0, -.12)), (tr + .4, (-.12, 0, -.18)), (fl, (.14, 0, -.20)), (pa, (.36, 0, -.21)), (D, (.44, 0, -.21))]), 45, 3.8, lambda t: (0, -.1, .1), shake=.004, kick=kick)


def shot_dry(D, E):
    pr, st, he = E["press"], E["still"], E["heat"]
    kitchen(True)
    heat = lambda t: .14 * smooth(pr + .2, st, t) + .40 * smooth(st, he, t) + .46 * smooth(he - .2, D, t)
    sag = lambda t: smooth(he - .55, D - .10, t)                                            # straight wall first, then it bows in and slumps
    kettle_v2(D, lambda t: lerp(-.34, .40, smooth(pr - .07, pr + .05, t)) + ring(t - pr - .05, .06, 5, 6), cut=True, heat=heat, soft=sag)
    bake_energy(point((0, -.25, .42), 0, (1, .47, .13), .15), lambda t: 11 * heat(t))
    bake_energy(point((-.2, .15, .55), 0, (1, .42, .10), .15), lambda t: 7 * heat(t))
    bake_energy(point((-.27, -.20, .40), 0, (1, .40, .08), .08), lambda t: 2.4 * sag(t))    # amber tint on the softened patch
    flow([(0, -.05, .30), (.02, -.05, .55), (-.03, -.05, .85)], lambda t: .8 * smooth(st, he, t), own("heatmote", (1, .62, .25), .5, 1.6, .4), 18, .35, .008, .16, 4)
    # the hero presses, then turns to the mugs on the back worktop
    org = (1.70, .95, FLOOR)
    f, P = actor(org, **HERO)
    go = lambda t: smooth(.75, 1.75, t)
    lean = lambda t: .22 * (1 - smooth(pr + .15, pr + .6, t)) + .10 * smooth(2.0, 2.6, t)
    bake(P, loc=lambda t: (1.70 + .10 * go(t), .95 + .92 * go(t), FLOOR + .05 * abs(math.sin(go(t) * math.pi * 3))), rot=lambda t: (0, 0, math.pi * .97 * go(t)))
    bake(f.body, rot=lambda t: (lean(t), 0, .04 * math.sin(t * 2.2)))
    bake(f.head, rot=lambda t: (.12 * (1 - go(t)), 0, lerp(-.42, .45, smooth(.5, .85, t)) * (1 - smooth(1.5, 2.1, t)) + .12 * math.sin(t * 1.7)))
    paddle_top = lambda t: (1.22, .08, lerp(.62, .33, smooth(pr - .12, pr + .05, t)))
    reach(f, "L", paddle_top, org, 0, lean, lambda t: 1 - smooth(pr + .18, pr + .6, t), lambda t: (-1.15 * smooth(1.8, 2.5, t), .2))
    reach(f, "R", lambda t: (0, 0, 0), org, w=lambda t: 0., rest=lambda t: (.25 * math.sin(t * 6) * go(t) * (1 - smooth(1.7, 2, t)) - .5 * smooth(2.1, 2.8, t), .22))
    f.blink([.62, 1.3])
    f.brow(lambda t: (.012, -.05))
    point((.52, -.55, .75), 7, (1, .82, .60), .1)
    dust((.6, -.8, .8), (1.2, .4, .8), 26, 3, size=.004)
    # last third: square on to the cut edge of the left wall, right beside the glowing plate
    camera(glide([(0, (.45, -5.7, 1.45)), (1.05, (.70, -5.0, 1.30)), (2.3, (.42, -2.45, .74)), (3.3, (.30, -2.30, .76)), (he + .15, (-.28, -2.15, .66)), (D, (-.36, -1.92, .58))]),
           glide([(0, (1.0, 0, .52)), (1.05, (.92, 0, .48)), (2.3, (.66, 0, .40)), (3.3, (.44, 0, .38)), (he + .15, (-.22, 0, .39)), (D, (-.28, 0, .39))]), 45, 5.0,
           glide([(0, (1.2, .1, .5)), (2.3, (.72, 0, .35)), (he + .15, (-.40, -.03, .40)), (D, (-.44, -.03, .42))]), shake=.003)


def shot_guard(D, E):
    wa, cu = E["watch"], E["cut"]
    r, hh, RZ = .42, .42 * .34, .82
    world((.05, .06, .06), .7, (.24, .20, .15))
    sn = lambda t: lerp(1 - .20 * smooth(wa + .6, cu - .05, t) + .04 * math.sin(t * 48) * smooth(cu - .7, cu, t), -1, smooth(cu - .02, cu + .055, t)) + ring(t - cu - .055, .20, 7, 6)
    heat = lambda t: (.45 + .55 * smooth(.2, cu, t)) * (1 - smooth(cu + .08, D - .15, t))
    apex = lambda t: RZ + hh * sn(t) - .02
    box((14, .1, 12), (0, 3.2, 0), mat("wood", (.40, .22, .10), .6, scale=2), None, 0)
    for i in range(9): box((.05, .06, 12), (-4 + i, 3.13, 0), WALNUT(), None, .01)
    cutaway([(1.14, -.50), (1.24, -.36), (1.26, .2), (1.25, 1.0), (1.18, 3.6)], SAGE(), None, wall=.09, open_=178, n=70, rim=CRM())
    cutaway([(1.28, -.62), (1.30, -.50), (1.24, -.44)], PET(), None, wall=.3, open_=178, rim=BRASS())
    cutaway([(1.265, -.30), (1.285, -.28), (1.285, -.20), (1.267, -.18)], BRASS(), None, wall=.03, open_=178)
    half = [(1.17 * math.cos(math.pi * i / 40), 1.17 * math.sin(math.pi * i / 40)) for i in range(41)]
    prism(half, .075, STEEL(), None, (0, -.12, 1.0), (-math.pi / 2, 0, 0), .008)            # hot plate in section
    prism([(x * .97, z * .97) for x, z in half], .05, PET(), None, (0, -.02, -.42), (-math.pi / 2, 0, 0), .006)
    box((2.2, .06, 1.35), (0, .78, .24), PETL(), None, 0)
    for i in range(8): box((.04, .10, 1.3), (-.95 + i * .27, .73, .24), PET(), None, .008)
    for sg in (-1, 1):
        prism([(-.06, -.62), (.06, -.62), (.06, .62), (-.06, .62)], .5, PET(), None, (sg * 1.08, .3, .26), bevel=.012)
        for z in (-.22, .70): bolt(None, (sg * 1.08, .04, z), .035)
    ringp = arc(.80, .905, -.10, math.pi + .10, 40)                                         # heater under the plate
    tube(ringp, .055, DARK(), None, 18)
    tube(arc(.62, .915, 0, math.pi, 34), .035, STEEL(), None, 14)
    glow(lambda m, e: tube(ringp, .056 + e * 1.8, m, None, 18), heat, D, 8, 4.5)
    glow(lambda m, e: prism([(x * .93, z * .93) for x, z in half], .003, m, None, (0, -.10, .9615 - e * .5), (-math.pi / 2, 0, 0), 0), lambda t: heat(t) * .9, D, 7, .55)
    bake_energy(point((0, -.35, .74), 0, (1, .46, .13), .2), lambda t: 22 * heat(t))
    bake_energy(point((0, .1, 1.5), 0, (1, .50, .16), .2), lambda t: 24 * heat(t))
    # second vermilion disc and its pin
    dome(None, (0, 0, RZ), r, sn, (0, 0, 0))
    for a in (0., .9, 2.24, math.pi): cyl(.030, .20, (.52 * math.cos(a), .52 * math.sin(a), .87), BRASS(), None, n=16); cyl(.055, .03, (.52 * math.cos(a), .52 * math.sin(a), .775), STEEL(), None, n=6)
    warm = lambda t: smooth(wa, cu, t) * (1 - smooth(cu + .2, D, t))
    glow(lambda m, e: tube(arc(.448, RZ - .012, -math.pi / 2 + .1, math.pi * 1.5 - .1, 50), .009 + e, m, None, 8), warm, D, 6, 2.6)
    for sg in (-1, 1): flow([(sg * .72, .10, .90), (sg * .48, 0, .93), (sg * .2, -.08, .92)], lambda t: smooth(wa - .3, wa + .2, t) * (1 - smooth(cu, cu + .3, t)), mat("emit", (1, .62, .24), emit=4), 8, .8, .013, .015, 5 + sg)
    pin = empty((0, 0, .9))
    bake(pin, loc=lambda t: (0, 0, apex(t)))
    cyl(.052, .54, (0, 0, -.28), SAFE(), pin, n=28)
    ball(.060, (0, 0, -.045), SAFE(), pin, (1, 1, .75))
    ball(.052, (0, 0, -.53), SAFE(), pin, (1, 1, .55))
    cutaway([(.13, -.06), (.13, .06)], BRASS(), None, (0, 0, .545), wall=.07, rim=STEEL())
    box((.40, .55, .07), (0, .42, .545), CRM(), None, .015)
    for x in (-.14, .14): bolt(None, (x, .14, .545), .024)
    # contact leaf pressed down by the pin
    top0 = RZ + hh - .02 - .56
    bz = top0 - .02
    bl = empty((-.85, 0, bz))
    drop = lambda t: math.atan(max(0, top0 - (apex(t) - .56)) / .85)
    bake(bl, rot=lambda t: (0, drop(t), 0))
    box((1.50, .24, .035), (.75, 0, 0), BRASS(), bl, .008)
    cyl(.085, .06, (1.42, 0, .045), BRASS(), bl, n=28)
    cyl(.032, .05, (1.42, 0, -.03), STEEL(), bl, n=18)
    box((.26, .40, .22), (-.93, .06, bz - .02), CRM(), None, .02)
    for z in (-.07, .05): bolt(None, (-.93, -.15, bz + z), .03)
    cyl(.085, .06, (.57, 0, bz + .105), BRASS(), None, n=28)
    box((.56, .24, .045), (.76, 0, bz + .155), BRASS(), None, .008)
    box((.24, .40, .24), (.95, .06, bz + .17), CRM(), None, .02)
    bolt(None, (.95, -.15, bz + .17), .035)
    spring(.075, bz + .36, 5, STEEL(), .014, None, (-.42, 0, -.40))
    on = lambda t: 1 - smooth(cu + .02, cu + .15, t)
    for w in (curve([(.98, .02, bz + .28), (.98, .10, .70), (.90, .06, .86), (.80, -.05, .905)], 5), curve([(-.95, .02, bz - .12), (-.95, .10, .0), (-.70, .2, -.18), (-.2, .3, -.24), (.5, .3, -.26), (1.1, .3, -.26)], 5)):
        tube(w, .030, DARK(), None, 12)
        glow(lambda m, e, w=w: tube(w, .031 + e * 1.5, m, None, 12), on, D, 5, 3.2)
    sparks((.57, -.08, bz + .07), cu + .02, cu + .12, 18, direction=(.1, -.6, .4), speed=1., spread=.4, size=.006)
    three_lights((0, 0, .4), 1.8)
    area((-.6, -3.8, -.6), (0, 0, .8), 95, (.80, .90, 1), 1.4)
    area((0, -2.8, 3.8), (0, .9, 1.9), 90, (1, .86, .66), 1.4)
    dust((0, -.6, .6), (1.0, .3, 1.0), 20, 9)
    camera(glide([(0, (-.9, -5.0, 3.1)), (wa, (-.55, -4.7, 1.10)), (wa + .9, (-.25, -4.2, .22)), (cu, (.35, -4.1, .12)), (D, (.80, -4.45, .20))]),
           glide([(0, (0, 0, 1.35)), (wa, (0, 0, .72)), (wa + .9, (0, 0, .50)), (cu, (.05, 0, .42)), (D, (.10, 0, .34))]), 45, 3.4, lambda t: (0, -.15, .7), shake=.004, kick=lambda t: .024 * math.exp(-7 * (t - cu)) if t >= cu else 0)


def unit(loc, w=.5):
    """One control unit: petrol housing, brass terminals and a vermilion disc facing the camera."""
    u = empty(loc)
    plate(rrect(w, .42, .06), rrect(.34, .34, .165), .32, PET(), u, (0, 0, 0), .012)
    plate(rrect(w * .97, .405, .055), rrect(.36, .36, .172), .012, CRM(), u, (0, -.164, 0), .003)
    box((w - .03, .04, .39), (0, .14, 0), PETL(), u, .008)
    dome(u, (0, -.06, 0), .135, lambda t: 1., (math.pi / 2, 0, 0), 14)
    for x in (-1, 1):
        for z in (-.165, .165): bolt(u, (x * (w / 2 - .045), -.172, z), .017)
    for x in (-.10, .10): box((.05, .09, .10), (x, .06, .235), BRASS(), u, .008)
    return u


def shot_story(D, E):
    le, jo = E["lean"], E["join"]
    world((.03, .06, .07), .7, (.10, .17, .19))
    box((14, 9, .1), (0, 1, FLOOR - .05), WALNUT(), None, 0)
    for i in range(14): box((.02, 9, .012), (-3.9 + i * .6, 1, FLOOR), DARK(), None, 0)
    box((14, .2, 8), (0, 2.9, 2.0), mat("paint", (.035, .15, .18), .6), None, 0)
    for i in range(12): box((.035, .05, 8), (-3.3 + i * .6, 2.79, 2.0), PET(), None, .008)
    box((6.4, 1.35, .13), (0, -.12, -.065), OAK(), None, .025)                              # bench
    for i in range(3): box((6.4, .012, .014), (0, -.55 + i * .42, .0), WALNUT(), None, 0)
    box((6.2, .10, .30), (0, -.70, -.30), WALNUT(), None, .02)
    for x in (-1.9, -.65, .65, 1.9): box((1.10, .05, .24), (x, -.76, -.30), OAK(), None, .015); ball(.035, (x, -.81, -.30), BRASS(), n=16)
    for x in (-2.9, 2.9): box((.22, 1.1, 1.2), (x, -.12, -.73), WALNUT(), None, .02)
    # closed front under the drawers: thick legs down to the floor, panels and a foot rail between them
    box((6.0, .06, .94), (0, -.60, -.88), PET(), None, .005)
    for x in (-1.275, 0, 1.275):
        box((.18, .18, .92), (x, -.69, -.89), OAK(), None, .02)
        box((.21, .21, .09), (x, -.69, FLOOR + .045), BRASS(), None, .012)
    for x in (-1.9, -.6375, .6375, 1.9):
        box((.94, .03, .56), (x, -.635, -.84), PETL(), None, .012)
        box((1.06, .08, .12), (x, -.655, -1.27), WALNUT(), None, .012)
        for sg in (-1, 1): bolt(None, (x + sg * .40, -.652, -.62), .016)
    box((2.3, .06, 1.35), (-1.0, 2.76, 1.75), OAK(), None, .02)                             # tool board
    for i in range(5):
        x = -1.85 + i * .42
        cyl(.018, .12, (x, 2.68, 2.18), BRASS(), None, (math.pi / 2, 0, 0), 10)
        capsule(.055, .045, .24, (x, 2.66, 2.10), mat("vinyl", ((.62, .34, .10), (.10, .30, .34))[i % 2], .5), None, n=14)
        box((.045 + .03 * (i % 3), .03, .42), (x, 2.66, 1.62), STEEL(), None, .008)
    gear(.24, .05, 14, BRASS(), None, (.02, 2.68, 1.40))
    for z in (1.15, 1.95):                                                                  # shelf with jars and boxes
        box((2.3, .42, .07), (1.75, 2.62, z), OAK(), None, .012)
        for i in range(5):
            if (i + int(z)) % 2: lathe([(.12, 0), (.14, .02), (.14, .30), (.10, .35)], glassy((.75, .88, .90), .35), None, (.85 + i * .44, 2.60, z + .035), n=22); lathe([(.11, .34), (.115, .42), (.10, .43)], BRASS(), None, (.85 + i * .44, 2.60, z + .035), n=22); lathe([(.11, .02), (.11, .16)], mat("vinyl", (.70, .45, .18), .6), None, (.85 + i * .44, 2.60, z + .035), n=18)
            else: box((.34, .28, .26), (.85 + i * .44, 2.60, z + .17), mat("paint", ((.70, .55, .34), (.22, .42, .42), (.60, .36, .14))[i % 3], .6), None, .015)
    # desk lamp on the left
    lathe([(.17, 0), (.18, .03), (.05, .07)], BRASS(), None, (-1.02, .28, 0), n=30)
    tube([(-1.02, .28, .05), (-1.14, .30, .75), (-1.02, .30, 1.45), (-.72, .18, 1.72)], .022, BRASS(), None, 12)
    ball(.045, (-1.14, .30, .75), STEEL(), n=16)
    sh = empty((-.68, .15, 1.72), None, (0, -.45, 0))
    lathe([(.24, -.24), (.23, -.20), (.10, .02), (.055, .08), (.05, .12)], PET(), sh, n=34)
    ball(.095, (0, 0, -.19), mat("emit", (1, .70, .36), emit=8), sh, n=18)
    area((-.62, .05, 1.40), (.10, -.05, .3), 26, (1, .70, .38), .25)
    # kettle_v2 base in section on wooden blocks, over the two units
    KX, KZ = -.12, .46
    cutaway([(.50, KZ), (.54, KZ + .05), (.545, KZ + .16), (.53, KZ + .44)], SAGE(), None, (KX, .06, 0), wall=.04, open_=176, rim=CRM())
    cutaway([(.538, KZ + .02), (.556, KZ + .03), (.556, KZ + .055), (.54, KZ + .065)], BRASS(), None, (KX, .06, 0), wall=.02, open_=176)
    cyl(.49, .035, (KX, .06, KZ + .12), STEEL(), None, n=48)
    tube([(KX + x, .06 + y, z) for x, y, z in arc(.32, KZ + .155, -1.2, 4.3)], .024, BRASS(), None, 12)
    for x, y in ((-.60, .10), (KX, .50)): box((.14, .16, KZ), (x, y, KZ / 2), WALNUT(), None, .015)
    box((1.75, .06, .025), (.30, -.19, .0125), STEEL(), None, .005)
    box((1.75, .06, .025), (.30, .15, .0125), STEEL(), None, .005)
    unit((-.27, 0, .24))
    ux = lambda t: lerp(lerp(1.12, .52, smooth(.05, le, t)), .24, smooth(jo - .50, jo, t)) + ring(t - jo, .012, 8, 9)
    u = unit((1.12, 0, .24), .50)
    bake(u, loc=lambda t: (ux(t), 0, .24))
    for z in (-.10, .10): cyl(.022, .14, (-.27, .02, z), BRASS(), u, (0, math.pi / 2, 0), 14)
    clip = empty((-.02, -.185, .47))                                                        # brass clip locks both housings
    bake(clip, rot=lambda t: (0, lerp(-1.25, 0, smooth(jo + .05, jo + .22, t)) + ring(t - jo - .22, .12, 6, 7), 0))
    box((.26, .03, .045), (.09, 0, -.03), BRASS(), clip, .01)
    bolt(clip, (0, -.017, -.03), .022)
    bake_energy(point((-.02, -.55, .45), 0, (1, .80, .52), .08), lambda t: 3 + (16 * math.exp(-4 * (t - jo)) if t >= jo else 0))
    for i in range(12): a = i * 2.4; lathe([(.014, 0), (.014, .02), (.028, .02), (.028, .035)], BRASS() if i % 2 else STEEL(), None, (-.95 + .16 * math.cos(a) * (i % 4) / 3, -.42 + .10 * math.sin(a), 0), n=6)
    box((.80, .42, .008), (.95, -.46, .006), mat("paint", (.62, .74, .76), .7), None, 0, (0, 0, .14))    # drawing sheet
    for i in range(3): tube([(.72 + i * .20 + p[0], -.47 + p[1], .014) for p in arc(.06, 0, 0, 6.2, 16)], .004, PET(), None, 6)
    cyl(.018, .42, (1.12, -.50, .035), mat("vinyl", (.85, .55, .12), .5), None, (math.pi / 2, 0, .9), 6)
    # the inventor
    org = (.76, .98, FLOOR)
    f, P = actor(org, coat=(.74, .68, .56), hair=(.16, .08, .035), pants=(.10, .12, .14), shirt=(.16, .36, .48))
    lean = lambda t: lerp(.20 + .05 * smooth(.2, le, t), -.10, smooth(le + .15, jo + .35, t)) + .10 * math.exp(-((t - jo + .12) / .16) ** 2)
    bake(f.body, rot=lambda t: (lean(t), 0, .05 * math.sin(t * 1.3)))
    bake(f.head, rot=lambda t: (lerp(.20, .02, smooth(jo, jo + .5, t)), .08 * math.sin(t * 1.6) + .10 * smooth(jo + .3, jo + .8, t), lerp(.10, -.30, smooth(.2, jo, t))))
    off = lambda t: 1 - smooth(jo + .12, jo + .6, t)
    reach(f, "R", lambda t: (ux(t) + .27, .14, .34), org, 0, lean, off, lambda t: (-.55, .55))
    reach(f, "L", lambda t: (-.05, .20, .50), org, 0, lean, lambda t: .95 * off(t), lambda t: (-.55, .50))
    f.blink([.9, 2.4, jo + .15, 4.9])
    f.brow(lambda t: (.010 + .030 * smooth(jo, jo + .25, t), .10 * (1 - smooth(jo - .2, jo + .1, t))))
    for x in (-.105, .105): tube([(x + .066 * math.cos(a), -.318 + .5 * abs(x + .066 * math.cos(a)) ** 2, .262 + .066 * math.sin(a)) for a in [6.2832 * i / 18 for i in range(19)]], .008, BRASS(), f.head, 8)
    box((.075, .012, .012), (0, -.318, .268), BRASS(), f.head, .003)
    area((-2.6, -3.6, 3.0), (.3, 0, .6), 270, (1, .80, .55), 1.3)
    area((3.4, -3.0, 2.2), (.4, .3, .7), 150, (.45, .72, 1), 1.6)
    area((1.9, 2.3, 2.8), (.7, .9, 1.2), 140, (1, .68, .38), .8)
    area((0, .8, 4.6), (0, 2.8, 1.5), 230, (1, .82, .60), 2.2)
    dust((.2, -.5, .9), (1.3, .5, .9), 34, 4, size=.005)
    camera(glide([(0, (1.55, -5.5, 1.75)), (le, (.85, -4.9, 1.35)), (jo, (.25, -4.3, 1.05)), (D, (-.25, -4.15, 1.0))]),
           glide([(0, (.42, 0, .50)), (le, (.36, 0, .48)), (jo, (.30, 0, .50)), (D, (.30, 0, .52))]), 45, 4.0, lambda t: (.2, .05, .5), shake=.004, kick=lambda t: .012 * math.exp(-8 * (t - jo)) if t >= jo else 0)


def shot_close(D, E):
    re, pu = E["reach"], E["push"]
    kitchen()
    kettle(D, lambda t: flip_ang(t - D))                                                    # last frame = first frame of the hook
    lamp_on(D, lambda t: 1.)
    kitchen_steam()
    dust((1.1, -.2, .45), (.4, .25, .4), 18, 2, size=.0025)
    point((1.32, -.32, .62), 1.2, AMBER, .06)
    org = (-.62, -1.62, FLOOR)
    f, P = actor(org, math.pi, **HERO)
    hop = lambda t: math.sin(math.pi * clamp((t - .10) / .30))
    bake(P, loc=lambda t: (org[0], org[1], FLOOR + .09 * hop(t)), rot=lambda t: (0, 0, math.pi + .10 * smooth(re, re + .5, t)))
    bake(f.body, rot=lambda t: (.10 * smooth(re, re + .4, t) - .05 * hop(t), 0, .03 * math.sin(t * 2)))
    bake(f.head, rot=lambda t: (-.10 * hop(t), 0, lerp(.25, -.95, smooth(.02, .30, t)) + 1.35 * smooth(re - .05, re + .40, t)))
    lift = lambda t: .16 * smooth(re + .50, re + 1.05, t)
    m = mug((-1.40, -.72, 0), (.20, .46, .50), 1.1, None, -1)
    bake(m, loc=lambda t: (-1.40, -.72 - .10 * smooth(re + .5, re + 1.0, t), lift(t)))
    reach(f, "R", lambda t: (-1.38, -.90, .24 + lift(t)), org, math.pi, w=lambda t: smooth(re - .05, re + .42, t), rest=lambda t: (-.25 * hop(t), .22 + .35 * hop(t)))
    reach(f, "L", lambda t: (0, 0, 0), org, w=lambda t: 0., rest=lambda t: (-.25 * hop(t) - .15 * smooth(re, re + .5, t), .22 + .35 * hop(t)))
    f.blink([.45, 1.1])
    near = (H0[0] + .05, H0[1] - .07, H0[2] + .012)
    camera(glide([(0, (.02, -7.0, 1.70)), (pu, (.28, -5.9, 1.45)), (pu + .55, (.95, -2.7, .80)), (pu + 1.0, (1.33, -1.18, .47)), (D - .35, near), (D, H0)]),
           glide([(0, (-.32, 0, .22)), (pu, (-.12, 0, .22)), (pu + .55, (.85, 0, .30)), (pu + 1.0, (1.105, 0, .295)), (D - .35, (1.113, 0, .291)), (D, T0)]), 45, 4.5,
           glide([(0, (-.6, -1.5, .8)), (pu, (-.3, -1.3, .7)), (pu + .55, (1.0, -.15, .35)), (pu + 1.0, (1.16, -.09, .32)), (D, (1.16, -.09, .32))]), shake=.0012)

def melt_shell(profile, m, parent, wall, soft):
    """Half shell in section whose left side softens: the wall bows inward above the hot plate, folds and lets the rim slump. soft(t) in 0..1."""
    dense = []
    for a, b in zip(profile, profile[1:]):
        k = max(1, int(math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) / .025))
        dense += [(lerp(a[0], b[0], i / k), lerp(a[1], b[1], i / k)) for i in range(k)]
    dense.append(tuple(profile[-1]))
    o = cutaway(dense, m, parent, wall=wall, open_=176, n=72, rim=CRM())
    def melt(p):
        x, y, z = p
        r = math.sqrt(x * x + y * y) + 1e-6
        a = math.acos(clamp(-x / r, -1, 1))                                                 # 0 at the left cut edge
        w = math.exp(-(a / .75) ** 2) * clamp(r / .42)
        dr = w * (-.105 * math.exp(-((z - .46) / .105) ** 2) + .022 * math.exp(-((z - .74) / .10) ** 2))
        return (x * (r + dr) / r, y * (r + dr) / r, z - .078 * w * smooth(.28, .52, z))
    flat = [c for q in o.data.vertices for c in melt(tuple(q.co))]
    o.shape_key_add(name="Basis")
    o.shape_key_add(name="k0").data.foreach_set("co", flat)
    bake_keys(o, [soft])
    return o

def kettle_v2(D, sw, cut=False, water=False, sn=STILL, heat=None, shell=None, soft=None):
    """The same kettle_v2 everywhere. Base centre at the origin, handle and switch to the right. cut = front half removed, soft(t) = left wall melts."""
    r = empty((0, 0, 0))
    lathe([(.55, 0), (.59, .02), (.58, .07), (.50, .10)], PET(), r, n=56, sharp=True)
    lathe([(.575, .040), (.597, .045), (.594, .056), (.575, .062)], BRASS(), r, n=56)
    lathe([(.30, .10), (.28, .125)], DARK(), r, n=40)
    tube(curve([(-.50, .28, .045), (-.9, .40, .024), (-1.7, .30, .024), (-2.6, .42, .024), (-3.5, .34, .024)]), .022, DARK(), r, 10)
    b = empty((0, 0, 0), r)
    if shell: bake(b, scale=shell)
    turn = (lambda p, m, w: cutaway(p, m, b, wall=w, open_=176, rim=CRM())) if cut else (lambda p, m, w: lathe(p, m, b, n=64))
    bend = (lambda p, m, w: melt_shell(p, m, b, w, soft)) if soft and cut else turn
    bend(BP, SAGE(), .035)
    bend(LID, PET(), .03)
    turn([(.497, .150), (.514, .160), (.516, .182), (.505, .192)], BRASS(), .02)
    bend([(.428, 1.030), (.440, 1.036), (.438, 1.052), (.424, 1.058)], BRASS(), .02)
    lathe([(.03, 1.17), (.035, 1.20), (.065, 1.215), (.07, 1.24), (.045, 1.262), (.001, 1.266)], CRM(), b, n=28)
    spout = prism([(-.38, 1.04), (-.64, 1.06), (-.66, 1.02), (-.42, .70)], .2, SAGE(), b, (0, .10 if cut else 0, 0), bevel=.03)
    if soft and cut: bake(spout, loc=lambda t: (0, .10, -.074 * soft(t)))
    path = curve(HP)
    if cut:
        cyl(.455, .03, (0, 0, .235), STEEL(), r, n=56)
        tube(arc(.30, .262, -1.2, 4.3), .020, DARK(), r, 12)
        tube(arc(.16, .262, -1.2, 4.3, 30), .016, DARK(), r, 12)
        dome(r, (0, 0, .178), .10, lambda t: 1., (0, 0, 0))
        for x in (-.19, .19): cyl(.014, .09, (x, 0, .175), BRASS(), r, n=12)
        box((.44, .16, .02), (0, .02, .135), DARK(), r, .005)
        above = lambda P: [q for q in P if q[2] > .472]                                     # the channel stops in the ceiling of the switch box
        strap([above(offset(path, 0, .082))], .025, PETL(), r, .19)
        for sg in (-1, 1): strap([above(offset(path, sg * .087))], .18, PET(), r, .022)
        tube(path, .044, glassy((.75, .90, .95), .20), r, 14)
        plate(rrect(.50, .36, .07), rrect(.44, .30, .05), .26, PET(), r, FOOT, .008)
        box((.47, .02, .33), (FOOT[0], .118, FOOT[2]), PETL(), r, 0)
        for x in (-.17, 0, .17): box((.012, .03, .30), (FOOT[0] + x, .10, FOOT[2]), PET(), r, .003)
        for x in (-.19, .19):
            for z in (-.125, .125): bolt(r, (FOOT[0] + x, .095, FOOT[2] + z), .012)
        dome(r, (.80, 0, .30), .115, sn)
        cyl(.013, .17, (.89, 0, .30), BRASS(), r, (0, math.pi / 2, 0), 14)
        cyl(.032, .025, (.93, 0, .30), STEEL(), r, (0, math.pi / 2, 0), 18)
    else:
        tube(path, .095, PET(), r, 24)
        tube(offset(path[4:30], .0, -.088), .012, BRASS(), r, 10)
        prism(rrect(.50, .36, .07), .26, PET(), r, FOOT, bevel=.02)
        for x in (-.17, .03): bolt(r, (FOOT[0] + x, -.132, FOOT[2] - .115), .016)
        box((.07, .02, .52), (-.15, -.462, .60), CRM(), b, .008, (-.09, 0, 0))
        box((.036, .02, .46), (-.15, -.468, .60), own("gauge", (.30, .55, .72), 1, .25, .1), b, .006, (-.09, 0, 0))
    box((.02, .19, .20), (1.008, 0, .32), DARK(), r, .004)
    paddle(r, PIV, sw)
    if heat:
        glow(lambda m, e: tube(arc(.30, .262, -1.2, 4.3), .021 + e, m, r, 12), heat, D)
        glow(lambda m, e: tube(arc(.16, .262, -1.2, 4.3, 30), .017 + e, m, r, 12), heat, D)
        glow(lambda m, e: cyl(.445, .004, (0, 0, .2505 + e * .4), m, r, n=48), lambda t: heat(t) * .95, D, 6, .75)
    if water:
        lathe([(.44, .252), (.455, .30), (.435, .70), (.43, .715)], own("water", (.32, .62, .82), .36, .12, .05), r, n=48)
        rnd = random.Random(4)
        for i in range(46):
            a, q, ph, s, v = rnd.uniform(0, 6.28), .39 * math.sqrt(rnd.random()), rnd.random(), rnd.uniform(.010, .030), rnd.uniform(1.0, 1.9)
            o = ball(s, (0, 0, .3), own("bubble", (.85, .95, 1), .6, .35, .05), r, n=12)
            bake(o, loc=lambda t, a=a, q=q, ph=ph, v=v, i=i: (q * math.cos(a) + .03 * wob(t, i, 2.5), q * math.sin(a), .28 + .43 * ((t * v + ph) % 1)), scale=lambda t, ph=ph, v=v: (lambda u: (u, u, u))(min(1, .35 + ((t * v + ph) % 1), (1 - (t * v + ph) % 1) * 12)))
    return dict(root=r, body=b)
