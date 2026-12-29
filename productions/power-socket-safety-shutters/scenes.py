"""Scenes of power-socket-safety-shutters, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
# FAILSAFE - tamper-resistant outlet
# Outlet space: X across the two slots, Y into the wall (face front at y = 0), Z up. Section shots cut it at z = 0.
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
PI = math.pi
X0 = .26            # slot centres at +-X0
YC = .2315          # depth at which a blade tip meets its ramp
SMAX = .17          # sideways travel that clears both slots
SEAT = .93          # tip depth of a fully seated plug
TIP0 = -.16         # tip of the lone blade on the first frame of the film
HOOKP, HOOKT = (.65, -2.72, 1.14), (.06, .05, -.12)
WARM = (1, .62, .28)

CR = lambda: mat("paint", (.80, .66, .44), .38)
CUT = lambda: mat("paint", (.66, .38, .13), .55)
PET = lambda: mat("paint", (.03, .17, .19), .45)
WOOD = lambda: mat("wood", (.36, .18, .07), .5, scale=3)
HOT = lambda: mat("emit", (1, .42, .08), emit=3.2)
INK = lambda: mat("vinyl", (.012, .014, .018), .5)


# ---------------------------------------------------------------- small helpers
def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def plan(poly, z0, z1, m, parent=None, bevel=.008):
    """Extrude an XY outline from z0 to z1."""
    return prism(poly, z1 - z0, m, parent, (0, 0, (z0 + z1) / 2), (-PI / 2, 0, 0), bevel)


def circle(r, n=40):
    return [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)]


def slide(tip):
    """Sideways travel of the shutter that a pair of blades at depth tip imposes through the 42 degree ramps."""
    return clamp((tip - YC) / .9, 0, SMAX)


def screw(loc, r=.05, parent=None, m=None, rot=(PI / 2, 0, 0)):
    e = empty(loc, parent, rot)
    lathe([(.001, 0), (r, 0), (r, r * .35), (r * .7, r * .6), (.001, r * .62)], m or STEEL(), e, n=20)
    box((r * 1.5, r * .22, r * .12), (0, 0, r * .62), INK(), e, 0, (0, 0, .6))
    return e


# ---------------------------------------------------------------- the outlet
def side_poly(sg, full):
    arc = lambda cz, a0: [(.46 + .24 * math.cos(math.radians(a0 + 9 * i)), cz + .24 * math.sin(math.radians(a0 + 9 * i))) for i in range(11)]
    p = [(.305, -.55)] + arc(-.31, -90) + (arc(.31, 0) + [(.305, .55)] if full else [(.70, 0), (.305, 0)])
    return p if sg > 0 else [(-x, z) for x, z in reversed(p)]


def faces(m, cut="none", parent=None, solid=True):
    """Cream face with two slots and a ground hole. cut: none, quarter (upper right removed), half (top removed)."""
    out = []
    def put(poly):
        out.append(prism(poly, .16, m, parent, (0, .08, 0), (0, 0, 0), .0012))
    left, right = cut != "half", cut == "none"
    for sg, full in ((-1, left), (1, right)):
        x = sg * X0
        put(side_poly(sg, full))
        put(rect(x - .045, x + .045, -.55, -.18))
        if full:
            put(rect(x - .045, x + .045, .18, .55))
            out.append(plate(rrect(.135, .405, .03), rrect(.092, .362, .02), .03, m, parent, (x, -.004, 0), .005))
        else:
            for a in (-.0565, .0565):
                out.append(box((.021, .03, .19), (x + a, -.004, -.095), m, parent, .004))
            out.append(box((.134, .03, .021), (x, -.004, -.19), m, parent, .004))
            if solid:
                out.append(box((.395, .162, .012), (sg * .5025, .08, .001), CUT(), parent, .003))
    put(rect(-.215, .215, -.55, .55 if left else 0))
    if solid and not left:
        out.append(box((.43, .162, .012), (0, .08, .001), CUT(), parent, .003))
    if solid and left and not right:
        out.append(box((.006, .162, .55), (.216, .08, .276), CUT(), parent, .002))
    out.append(plate(circle(.118), circle(.088), .03, m, parent, (0, -.004, -.38), .006))
    out.append(disc(.09, .004, INK(), parent, (0, -.001, -.38), 32))
    return out


def letters(m, parent=None, y=-.008, d=.026):
    """Small raised T and R molded between the slots."""
    box((.105, d, .026), (-.075, y, .165), m, parent, .005)
    box((.028, d, .15), (-.075, y, .10), m, parent, .005)
    box((.026, d, .15), (.035, y, .10), m, parent, .005)
    plate(rrect(.088, .088, .032), rrect(.040, .040, .016), d, m, parent, (.068, y, .134), .004)
    prism([(.050, .098), (.090, .025), (.121, .025), (.082, .104)], d, m, parent, (0, y, 0), (0, 0, 0), .004)


def wallplate(half=False, parent=None):
    if half:
        for sg in (-1, 1):
            box((.25, .06, .56), (sg * .85, .05, -.285), BRASS(), parent, .012)
            box((.25, .062, .012), (sg * .85, .05, .001), CUT(), parent, .003)
        return
    plate(rrect(1.96, 1.72, .12), rrect(1.44, 1.14, .25), .06, BRASS(), parent, (0, .05, 0), .018)
    for z in (-.70, .70):
        screw((0, .02, z), .055, parent)


def housing(parent=None, full=False):
    """Box behind the face: floor, walls with thickness, guide rails, bosses, barrier and the locking step."""
    top, H = (.56 if full else 0), PET()
    walls = [rect(-.80, -.72, .16, 1.26), rect(.72, .80, .16, 1.26), rect(-.72, .72, 1.18, 1.26)]
    for w in walls:
        plan(w, -.56, top, H, parent, .004)
        if not full:
            plan(w, -.002, .010, CUT(), parent, .003)
    plan(rect(-.72, .72, .16, 1.18), -.36, -.26, H, parent, .003)
    if full:
        plan(rect(-.80, .80, .16, 1.26), .56, .62, H, parent, .004)
    for y in (.24, .42):
        box((1.36, .022, .015), (0, y, -.2525), BRASS(), parent, .004)
    plan(rect(.235, .335, .575, .655), -.30, -.172, CR(), parent, .006)          # step that catches the tooth
    plan(rect(.235, .335, .575, .655), -.174, -.165, CUT(), parent, .003)
    plan(rect(.335, .60, .70, .735), -.30, -.16, CR(), parent, .006)
    plan(rect(-.022, .022, .68, 1.18), -.27, -.03, CR(), parent, .006)          # insulating barrier
    for x in (-.61, .61):
        for y in (.64, 1.07):
            cyl(.060, .20, (x, y, -.17), H, parent, n=24)
            cyl(.034, .03, (x, y, -.06), BRASS(), parent, n=6)
    for sg in (-1, 1):
        for y in (.84, .92):
            box((.10, .02, .16), (sg * .67, y, -.18), H, parent, .004)
    cyl(.115, .03, (-.705, .32, 0), BRASS(), parent, (0, PI / 2, 0), 28)
    cyl(.045, .10, (-.67, .32, 0), BRASS(), parent, (0, PI / 2, 0), 20)


def shutter(s, th, parent=None):
    """The vermilion door: two ramps on one rail, a tooth at the right end. Slides by -s, tips by th."""
    px, py = -.30, .32
    g, R = empty((px, py, 0), parent), SAFE()
    loc = lambda pts: [(x - px, y - py) for x, y in pts]
    for x in (-X0, X0):
        plan(loc([(x - .13, .20), (x - .07, .20), (x + .13, .38), (x + .13, .44), (x - .13, .44)]), -.125, .14, R, g, .010)
        cyl(.022, .02, (x - .085 - px, .385 - py, .145), BRASS(), g, n=16)
    plan(loc(rect(-.39, .47, .22, .44)), -.24, -.12, R, g, .010)
    plan(loc([(.39, .40), (.47, .40), (.47, .52), (.45, .54), (.405, .54), (.39, .52)]), -.245, -.03, R, g, .008)
    plan(loc(rect(-.13, .13, .39, .44)), -.13, .02, R, g, .008)
    bake(g, loc=lambda t: (px - s(t), py, 0), rot=lambda t: (0, 0, th(t)))
    sp = spring(.088, .315, 5, mat("metal", (.66, .69, .72), .22), .0145, parent, (-.705, .32, 0), (0, PI / 2, 0))
    bake(sp, scale=lambda t: (1, 1, (.315 - s(t)) / .315))
    return g


def contacts(amt, spread=None, parent=None, watts=4.):
    """Two brass clips with glowing edges and tiny arcs; the leaves open when the blades arrive."""
    for x in (-X0, X0):
        for sg in (-1, 1):
            def leaf(g, z, x=x, sg=sg):
                return [(x + sg * .10, .67, z), (x + sg * g, .80, z), (x + sg * (g + .006), .95, z), (x + sg * .07, 1.09, z)]
            for m, z, w, th in ((BRASS(), -.03, .26, .012), (HOT(), .106, .014, .016)):
                o = strap([leaf(.020, z), leaf(.043, z)] if spread else [leaf(.020, z)], w, m, parent, th, (0, 0, 1))
                if spread:
                    bake_keys(o, [spread])
        box((.22, .035, .27), (x, 1.105, -.03), BRASS(), parent, .008)
        box((.10, .012, .20), (x, 1.082, -.02), HOT(), parent, .003)
        cyl(.05, .03, (x, 1.14, .02), STEEL(), parent, (PI / 2, 0, 0), 20)
        for j in range(3):
            e = empty((x, .74 + .09 * j, .10 - .05 * j), parent)
            tube([(-.045, 0, 0), (-.015, .02, .025), (.012, -.018, -.01), (.045, .01, .012)], .0045, mat("emit", (1, .72, .38), emit=14.), e, 6)
            k = j + (5 if x > 0 else 0)
            bake(e, scale=lambda t, k=k: (1, 1, 1) if amt(t) > .3 and wob(t, k + 2, 9) > .12 else (.001, .001, .001), rot=lambda t, k=k: (3 * wob(t, k, 7), 0, .3))
    l = point((0, .90, .20), 0, (1, .48, .12), .06, parent)
    bake_energy(l, lambda t: watts * amt(t) * (1 + .5 * wob(t, 4, 8)))


def mech(s, th=None, amt=None, spread=None, parent=None, full=False, watts=4.):
    housing(parent, full)
    contacts(amt or (lambda t: .8), spread, parent, watts)
    return shutter(s, th or (lambda t: 0.), parent)


def blade(L=2.2, parent=None, m=None):
    """Blunt metal blade; origin at the middle of its tip, body towards -Y."""
    e = empty((0, 0, 0), parent)
    M = m or mat("metal", (.68, .70, .72), .24)
    prism([(-L, -.10), (-.05, -.10), (-.015, -.085), (0, -.05), (0, .09), (-.015, .125), (-.05, .14), (-L, .14)], .07, M, e, (0, 0, 0), (0, 0, PI / 2), .010)
    cyl(.036, .073, (0, -.20, .02), INK(), e, (0, PI / 2, 0), 24)
    cyl(.045, .0715, (0, -.20, .02), BRASS(), e, (0, PI / 2, 0), 24)
    return e


def plug():
    """Chunky two-blade plug; origin between the blade tips, plug front at y = -.95."""
    e = empty((0, 0, 0))
    B, G = mat("vinyl", (.03, .20, .23), .38), mat("vinyl", (.012, .07, .085), .5)
    for x in (-X0, X0):
        b = blade(1.0, e)
        b.location = (x, 0, 0)
        box((.13, .03, .30), (x, -.945, .02), BRASS(), e, .008)
    prism(rrect(.90, .54, .16), .10, G, e, (0, -1.01, 0), (0, 0, 0), .02)
    prism(rrect(.84, .50, .16), .36, B, e, (0, -1.23, 0), (0, 0, 0), .03)
    prism(rrect(.66, .44, .14), .20, B, e, (0, -1.48, 0), (0, 0, 0), .03)
    for i in range(4):
        box((.50, .035, .03), (0, -1.12 - i * .075, .25), G, e, .010)
    for i in range(5):
        cyl(.15 - i * .014, .045, (0, -1.61 - i * .065, 0), G, e, (PI / 2, 0, 0), 24)
    tube([(0, -1.55, 0), (0, -2.2, 0), (.10, -3.0, -.10), (.25, -4.2, -.25)], .065, G, e, 14)
    return e


def bighand(coat, skin=(.78, .45, .30), parent=None):
    """Large vinyl hand: palm at the origin, fingers towards +Y, sleeve towards -Y."""
    e = empty((0, 0, 0), parent)
    K, C, S = mat("vinyl", skin, .42), mat("vinyl", coat, .5), mat("vinyl", HERO["shirt"], .5)
    ball(.30, (0, 0, 0), K, e, (1.05, .95, .55))
    for i, x in enumerate((-.225, -.075, .075, .225)):
        h = (.20, .24, .24, .18)[i]
        capsule(.082, .076, h, (x, .20, .03), K, e, (1.30, 0, 0), 20)
        capsule(.076, .068, .15, (x, .20 + h * math.sin(1.3), .03 - h * math.cos(1.3)), K, e, (.62, 0, 0), 20)
    capsule(.095, .085, .22, (-.24, -.04, -.05), K, e, (1.25, 0, .75), 20)
    capsule(.085, .072, .15, (-.385, .115, -.12), K, e, (1.15, 0, -.35), 20)
    cyl(.245, .13, (0, -.33, 0), S, e, (PI / 2, 0, 0), 32)
    capsule(.285, .34, 2.6, (0, -.52, 0), C, e, (-PI / 2, 0, 0), 32)
    cyl(.30, .05, (0, -.42, 0), C, e, (PI / 2, 0, 0), 32)
    ball(.032, (.10, -.50, .28), BRASS(), e, n=12)
    return e


# ---------------------------------------------------------------- settings
def bench(m, seed=0, gap=(.06, .03, .015)):
    """Workbench of thick planks under the sectioned model, with loose fixings and a far wall with lamps."""
    box((14, 16, .08), (0, 2, -.67), mat("wood", gap, .7, scale=3), None, 0)
    for i in range(17):
        box((14, .565, .07), (0, -3.6 + i * .58, -.615), m, None, .010)
    box((14, .2, 7), (0, 6.6, 2.4), PET(), None, 0)
    for i in range(6):
        ball(.13, (-2.4 + i * .95, 5.6, .15 + .5 * (i % 2)), mat("emit", (1, .60, .25), emit=5.), n=14)
        cyl(.03, 1.0, (-2.4 + i * .95, 5.6, -.30 + .5 * (i % 2)), BRASS(), n=10)
    rnd = random.Random(seed)
    for i in range(7):
        sg = -1 if i % 2 else 1
        p, a = (sg * rnd.uniform(.62, 1.15), rnd.uniform(-1.15, -.30), -.545), rnd.uniform(0, 6.28)
        e = empty(p, None, (PI / 2, 0, a))
        cyl(.022, .20, (0, 0, 0), BRASS(), e, n=12)
        cyl(.048, .03, (0, 0, .11), BRASS(), e, n=6)
    for i in range(4):
        lathe([(.035, 0), (.075, 0), (.075, .014), (.035, .014)], STEEL(), None, (rnd.uniform(-1.1, 1.1), rnd.uniform(-1.3, -.4), -.578), n=24)


def wall_section():
    """The wall the outlet sits in, cut at the same height: plasterboard, studs, cables."""
    for sg in (-1, 1):
        x0, x1 = sorted((sg * .82, sg * 3.2))
        plan(rect(x0, x1, .085, .26), -.58, 0, mat("concrete", (.62, .56, .46), .9, scale=9), None, .004)
        plan(rect(x0, x1, .070, .088), -.58, .002, PET(), None, .002)
        a0, a1 = sorted((sg * 1.02, sg * 1.42))
        plan(rect(a0, a1, .262, 1.45), -.58, -.02, WOOD(), None, .012)
        for y in (.5, 1.1):
            cyl(.035, .02, (sg * 1.22, y, -.012), STEEL(), n=16)
        box((.10, .20, .16), (sg * .86, .44, -.20), BRASS(), None, .01)


def outlet_section(s, th=None, amt=None, spread=None):
    faces(CR(), "half")
    wallplate(True)
    wall_section()
    for x, m in ((-X0, mat("vinyl", (.75, .66, .48), .45)), (X0, mat("vinyl", (.02, .03, .04), .4))):
        tube([(x, 1.13, -.10), (x, 1.45, -.12), (x * 1.6, 1.75, -.42), (x * 1.9, 2.4, -.53), (x * 1.2, 3.6, -.53)], .036, m)
    return mech(s, th, amt, spread)


def top_lights(target, e=1.):
    three_lights(target, e, 1.2)
    area((-1.3, -.9, 3.3), target, 78 * e, (1, .87, .70), 1.4)
    area((1.9, 2.0, 1.7), target, 50 * e, WARM, .7)


def front_room():
    """Boarded petrol wall around the outlet with shelf, sconce, baseboard and floor. Used by the hook and by the ending."""
    world((.05, .12, .13), .6, (.16, .24, .26))
    W = mat("paint", (.045, .22, .24), .5)
    for i in range(24):
        x = -3.45 + .3 * i
        if abs(x) < .9:
            box((.292, .10, 2.9), (x, .135, 2.07), W, None, .014)
            box((.292, .10, .90), (x, .135, -1.07), W, None, .014)
        else:
            box((.292, .10, 5.0), (x, .135, 1.0), W, None, .014)
    box((7.2, .05, .30), (0, .07, -1.37), WOOD(), None, .015)
    box((7.2, .03, .05), (0, .06, -1.20), BRASS(), None, .01)
    for i in range(7):
        box((7.2, .43, .08), (0, -.15 - i * .44, -1.56), WOOD(), None, .010)
    box((2.0, .42, .06), (.55, -.12, 1.42), WOOD(), None, .012)
    for x in (-.25, 1.35):
        prism([(0, 0), (.05, 0), (.05, .22), (0, .22)], .30, BRASS(), None, (x, -.07, 1.17))
    lathe([(.09, 0), (.12, .02), (.13, .20), (.12, .21)], mat("vinyl", (.80, .74, .60), .4), None, (.05, -.14, 1.45), n=28)
    tube([(.17, -.14, 1.62), (.25, -.14, 1.60), (.25, -.14, 1.52), (.17, -.14, 1.50)], .016, mat("vinyl", (.80, .74, .60), .4), None, 10)
    for i, c in enumerate(((.62, .36, .10), (.10, .30, .32), (.75, .66, .46), (.30, .20, .10))):
        box((.075, .25, .36 + .04 * (i % 2)), (.50 + i * .085, -.12, 1.63 + .02 * (i % 2)), mat("paint", c, .6), None, .008)
    lathe([(.09, 0), (.13, .18), (.14, .20)], BRASS(), None, (1.15, -.12, 1.45), n=24)
    for i in range(9):
        a = i * 2.4
        ball(.10, (1.15 + .11 * math.cos(a), -.12 + .10 * math.sin(a), 1.74 + .035 * i), mat("vinyl", (.10, .32, .14), .5), None, (.55, .35, 1.2), (.4 * math.sin(a), .6 * math.cos(a), a), 14)
    cyl(.10, .04, (-1.02, .07, 1.30), BRASS(), None, (PI / 2, 0, 0), 28)          # sconce
    tube([(-1.02, .06, 1.30), (-1.02, -.18, 1.24), (-1.02, -.26, 1.34), (-1.02, -.26, 1.42)], .020, BRASS(), None, 12)
    lathe([(.20, 0), (.11, .26), (.10, .26), (.19, 0)], mat("vinyl", (.85, .62, .32), .6), None, (-1.02, -.26, 1.40), n=32)
    ball(.075, (-1.02, -.26, 1.46), mat("emit", (1, .70, .35), emit=9.))
    point((-1.02, -.36, 1.34), 16, (1, .60, .26), .10)
    three_lights((0, 0, 0), 1.0, 1.3)
    area((2.0, -1.0, 1.3), (.1, 0, 0), 34, WARM, .6)
    area((-1.8, -.8, -.6), (0, 0, 0), 14, (1, .58, .25), .5)
    point((.52, .62, .42), 3.4, (1, .66, .34), .10)                              # light inside the open quarter
    point((-.45, .70, .42), 1.6, (1, .60, .28), .10)
    dust((0, -.9, .2), (1.0, .6, .9), 22, col=(1, .8, .55), size=.005)


# ---------------------------------------------------------------- 1 hook
def shot_hook(D, E):
    front_room()
    p, b = E["poke"], E["block"]
    faces(CR(), "quarter")
    wallplate()
    letters(mat("paint", (.60, .38, .15), .35))
    START, HIT = -.62, YC + .018                                                 # 1.7 slot heights in front of the face; depth of the blow
    hits = (p + .34, b - .92, b)
    backs = (.20, .23, .15)                                                      # rebound after each blow
    def tip(t):
        if t < hits[0]:
            u = t / hits[0]
            return lerp(START, HIT, .75 * u + .25 * u * u)
        i = 2 if t >= hits[2] else (1 if t >= hits[1] else 0)
        x = t - hits[i]
        rest = HIT - backs[i] * (1 - math.exp(-11 * x))
        if i < 2:
            return lerp(rest, HIT, clamp((t - hits[i + 1] + .36) / .36) ** 2)
        return rest + ring(x, .022, 3, 5) + .045 * smooth(b + .45, D + .3, t)
    shake_th = lambda t: sum(ring(t - h, a, 5, 4) for h, a in zip(hits, (.045, .050, .075)))
    shake_s = lambda t: sum(abs(ring(t - h, a, 5, 4)) for h, a in zip(hits, (.018, .020, .032)))
    th = lambda t: clamp((tip(t) - YC) / .5, 0, .2) + shake_th(t)
    mech(lambda t: .006 * (1 + math.sin(4 * t)) + shake_s(t), th, lambda t: .75 + .2 * math.sin(5 * t), full=True)
    e = blade(2.2)
    bake(e, loc=lambda t: (X0 + .004 * wob(t, 3, 2), tip(t), 0), rot=lambda t: (.010 * math.sin(6 * t), 0, .02 * wob(t, 5, 1.5)))
    for i, h in enumerate(hits):
        sparks((X0 - .03, YC, .13), h, h + .06, (6, 7, 16)[i], (1, .55, .18), (0, -.8, .8), (.8, .8, 1.2)[i], .4, 4 + i, size=.004)
    l = point((X0, .05, .32), 0, (1, .60, .25), .05)
    bake_energy(l, lambda t: 1.0 + sum(a * math.exp(-6 * (t - h)) for h, a in zip(hits, (3.5, 3.5, 8)) if t >= h))
    k = lambda t: .10 * smooth(-.4, 1.6, t) + .90 * smooth(1.4, b - .1, t)
    k0 = k(0)
    q = lambda t: (k(t) - k0) / (1 - k0) + .04 * smooth(b - .3, D + .5, t)
    camera(lambda t: vlerp(HOOKP, (.74, -1.30, 1.02), q(t)), lambda t: vlerp(HOOKT, (.20, .15, -.07), q(t)), 45, 5.0,
           lambda t: vlerp((.10, 0, 0), (.24, .16, .08), q(t)), shake=.002,
           kick=lambda t: sum(a * math.exp(-8 * (t - h)) for h, a in zip(hits, (.006, .008, .020)) if t >= h))


# ---------------------------------------------------------------- 2 one-sided push
def shot_shutter(D, E):
    world((.09, .13, .14), .75, (.30, .30, .25))
    r, tp, j = E["reveal"], E["tip"], E["jam"]
    bench(mat("paint", (.05, .23, .26), .5), 2, (.01, .05, .06))
    FULL = .22                                                                   # 12.6 degrees: tooth seated in the catch
    hits = (j, j + .52, j + .95)
    def press(t):
        """Two trial pushes: the door tips a little and the spring brings it back."""
        return .025 + .050 * smooth(0, .6, t) - .045 * smooth(.8, 1.2, t) + .050 * smooth(1.45, 1.95, t) - .040 * smooth(2.05, 2.45, t)
    def th(t):
        a = lerp(press(t), FULL, smooth(tp, j - .08, t) ** 1.3)
        return a - sum(abs(ring(t - h, .022, 4, 7)) for h in hits)
    dy = lambda t: .05 * th(t) / FULL
    def s(t):
        """The push now tries to slide the door: after 2 hundredths the tooth hits the step."""
        return .020 * smooth(j - .10, j, t) - sum(abs(ring(t - h, .009, 4, 7)) for h in hits)
    def back(t):
        return sum(.085 * math.sin(PI * clamp((t - h + .40) / .40)) ** 2 for h in hits[1:])
    amt = lambda t: .45 + .55 * smooth(r - .4, r + .3, t) + .18 * math.sin(7 * t)
    # the sectioned outlet in its wall
    faces(CR(), "half")
    wallplate(True)
    wall_section()
    for x, m in ((-X0, mat("vinyl", (.75, .66, .48), .45)), (X0, mat("vinyl", (.02, .03, .04), .4))):
        tube([(x, 1.13, -.10), (x, 1.45, -.12), (x * 1.6, 1.75, -.42), (x * 1.9, 2.4, -.53), (x * 1.2, 3.6, -.53)], .036, m)
    housing_jam()
    far = empty((0, .36, 0))                                                     # contacts stay well behind the catch
    far.scale = (1, .7, 1)
    contacts(amt, None, far, 7.)
    shutter_jam(s, th, dy)
    e = blade(2.6)
    bake(e, loc=lambda t: (X0, ramp_depth(s(t), th(t), dy(t)) - back(t), 0))
    # tooth against step: amber flash and a few sparks at every blow
    hit = lambda t: sum(k * math.exp(-((t - h - .02) / .09) ** 2) for h, k in zip(hits, (1., .6, .6)))
    f = ball(.042, (.300, .672, .050), mat("emit", (1, .58, .16), emit=10.), n=16)
    bake(f, scale=lambda t: (max(.001, hit(t)),) * 3)
    fl = point((.36, .62, .24), 0, (1, .58, .20), .05)
    bake_energy(fl, lambda t: 7 * hit(t))
    for i, h in enumerate(hits):
        sparks((.300, .672, .06), h, h + .06, 12 if i == 0 else 7, (1, .60, .22), (.2, -.3, 1), .9, .35, 10 + i, size=.004)
    top_lights((.05, .4, 0), .95)
    l = point((.74, .50, .46), 0, (1, .82, .58), .06)                            # picks out the tooth and the catch
    bake_energy(l, lambda t: 1.0 + 3.6 * smooth(tp - .5, tp + .1, t))
    dust((.1, .3, .25), (.8, .8, .2), 14, col=(1, .75, .45), size=.003)
    # wide enough for the whole door first; the camera is already settled on the catch when the tooth starts to drop
    a = lambda t: smooth(-.3, r + .3, t)
    b = lambda t: smooth(r + .55, tp + .05, t)
    c = lambda t: clamp((t - tp + .3) / (D - tp + .3))
    pos = lambda t: vlerp(vlerp(vlerp((.79, -.62, 1.27), (.85, -.77, 1.80), a(t)), (.88, .00, 1.17), b(t)), (.80, .06, 1.08), c(t))
    tar = lambda t: vlerp(vlerp(vlerp((.12, .34, -.03), (.02, .42, -.05), a(t)), (.31, .59, -.02), b(t)), (.32, .61, -.02), c(t))
    camera(pos, tar, 45, 5.6, lambda t: vlerp((.15, .32, .08), (.34, .66, .04), b(t)), shake=.002,
           kick=lambda t: .012 * math.exp(-9 * (t - j)) if t >= j else 0)


# ---------------------------------------------------------------- 3 both blades
def lamp_small(on):
    x, y = .52, 1.66
    lathe([(.001, 0), (.20, 0), (.21, .03), (.17, .07), (.06, .10), (.035, .16), (.035, .34), (.075, .37), (.085, .44), (.001, .45)], BRASS(), None, (x, y, -.58), n=36)
    ball(.17, (x, y, .03), glassy((.85, .78, .62), .35))
    b = ball(.172, (x, y, .03), mat("emit", (1, .66, .28), emit=6.))
    bake(b, scale=lambda t: (max(.001, on(t)),) * 3)
    for i in range(3):
        a = i * PI / 3
        tube([(x + .19 * math.cos(q) * math.cos(a), y + .19 * math.cos(q) * math.sin(a), .03 + .19 * math.sin(q)) for q in [-1.3 + .26 * n for n in range(18)]], .009, BRASS(), None, 8)
    l = point((x, y - .10, .28), 0, (1, .64, .28), .15)
    bake_energy(l, lambda t: 26 * on(t))


def shot_plug(D, E):
    world((.10, .07, .04), .7, (.30, .22, .14))
    c, g = E["touch"], E["glide"]
    bench(mat("wood", (.48, .25, .10), .5, scale=3), 5)
    def tip(t):
        if t < c:
            return lerp(-.50, YC, 1 - (1 - t / c) ** 1.6)
        return YC + .048 * smooth(c + .10, g - .55, t) + .112 * smooth(g - .60, g + .08, t) + (SEAT - YC - .16) * smooth(g + .05, g + .58, t)
    s = lambda t: slide(tip(t)) + abs(ring(t - c, .006, 6, 6))
    lit = lambda t: smooth(g + .54, g + .64, t) * (1 + .10 * math.sin(30 * t) * (1 - smooth(g + .6, g + 1.0, t)))
    outlet_section(s, None, lambda t: .7 + .15 * math.sin(6 * t) + .3 * lit(t), lambda t: smooth(.74, .84, tip(t)))
    lamp_small(lit)
    p = plug()
    bake(p, loc=lambda t: (0, tip(t), 0), rot=lambda t: (0, 0, .025 * math.sin(4 * t) * (1 - smooth(c - .7, c - .1, t))))
    for i, x in enumerate((-X0, X0)):
        f = ball(.060, (x - .035, YC - .01, .15), mat("emit", (1, .58, .16), emit=10.), n=16)
        bake(f, scale=lambda t: (max(.001, math.exp(-((t - c - .02) / .10) ** 2)),) * 3)
        sparks((x - .035, YC, .15), c, c + .07, 9, (1, .60, .22), (0, -.5, 1), .8, .35, 20 + i, size=.004)
        sparks((x, .78, .12), g + .50, g + .60, 7, (1, .60, .22), (0, 0, 1), .7, .3, 30 + i, size=.004)
    l = point((0, .02, .40), 0, (1, .58, .22), .08)
    bake_energy(l, lambda t: .8 + 9 * math.exp(-((t - c - .03) / .14) ** 2))
    top_lights((0, .4, 0), 1.0)
    dust((0, .2, .6), (1, 1, .3), 18, col=(1, .8, .5), size=.004)
    k = lambda t: .25 * smooth(-.3, c + .4, t) + .75 * smooth(c - .1, D + .1, t)
    camera(lambda t: vlerp((.16, -1.65, 3.75), (-.12, -.55, 2.98), k(t)), lambda t: vlerp((0, .12, 0), (-.03, .52, 0), k(t)), 45, 5.0,
           lambda t: (-.05, .3, .05), shake=.003, kick=lambda t: .012 * math.exp(-9 * (t - g - .55)) if t >= g + .55 else 0)


# ---------------------------------------------------------------- 4 pull and snap
def shot_snap(D, E):
    world((.22, .18, .12), .7, (.46, .40, .30))
    p, c = E["pull"], E["shut"]
    bench(mat("paint", (.66, .54, .36), .5), 9, (.20, .13, .06))
    def tip(t):
        hard = SEAT - .36 * smooth(p, c - .20, t) - .012 * math.sin(26 * t) * smooth(p, p + .2, t) * (1 - smooth(c - .5, c - .2, t))
        return hard - 1.75 * clamp((t - c + .22) / .75) ** 1.25 - .25 * smooth(c + .4, D + .2, t)
    # the spring may only push the door as far as the withdrawing blades allow
    s = lambda t: max(slide(tip(t)), SMAX * (1 - smooth(c - .02, c + .06, t))) + abs(ring(t - c - .06, .030, 5, 5))
    outlet_section(s, lambda t: ring(t - c - .06, .022, 6, 5), lambda t: .75 + .15 * math.sin(6 * t), lambda t: smooth(.74, .84, tip(t)))
    e = plug()
    h = bighand(HERO["coat"], parent=e)
    h.location = (0, -1.62, .43)
    bake(h, rot=lambda t: (.05 * math.sin(9 * t) * (1 - smooth(c, c + .2, t)), .03 * math.sin(7 * t), 0))
    bake(e, loc=lambda t: (0, tip(t), .10 * smooth(c, D, t)), rot=lambda t: (0, 0, .018 * math.sin(11 * t) * (1 - smooth(c - .4, c - .2, t))))
    sparks((-.40, .30, .10), c + .03, c + .09, 12, (1, .66, .30), (0, -.3, 1), .9, .4, 41, size=.004)
    l = point((-.1, -.05, .50), 0, (1, .72, .40), .08)
    bake_energy(l, lambda t: 1.0 + (6 * math.exp(-4 * (t - c)) + 1.5 if t >= c else 0))
    top_lights((0, .3, 0), .85)
    dust((0, .1, .5), (.9, .8, .3), 18, col=(1, .85, .6), size=.004)
    k = lambda t: .22 * smooth(-.3, c, t) + .78 * smooth(c - .25, D + .15, t)
    camera(lambda t: vlerp((-1.25, -1.95, 2.25), (-.52, -1.02, 1.46), k(t)), lambda t: vlerp((-.02, .06, -.05), (-.06, .22, -.03), k(t)), 45, 5.0,
           lambda t: vlerp((0, 0, .15), (0, .25, .10), k(t)), shake=.003, kick=lambda t: .022 * math.exp(-8 * (t - c - .05)) if t >= c + .05 else 0)


# ---------------------------------------------------------------- 5 waiting room
def walk_and_sit(x, ts, coat, hair, skin, style, size=.70):
    """A small figure walks in from the right along the bench, turns and hops onto its seat at time ts."""
    f = person((0, 0, 0), coat, skin=skin, hair=hair, pants=(.05, .09, .13), style=style, simple=True)
    f.root.scale = (size,) * 3
    k = lambda t: smooth(ts - .38, ts, t)
    u = lambda t: clamp((t - ts + 1.75) / 1.40)
    go = lambda t: (1 - k(t)) * (1 if u(t) > 0 else 0)
    step = lambda t: math.sin(13 * (t - ts))
    bake(f.root, loc=lambda t: (lerp(2.75, x, u(t)), lerp(-.62, 0, k(t)), .035 * abs(step(t)) * go(t) + .054 * k(t) + .16 * math.sin(PI * k(t))),
         rot=lambda t: (0, 0, lerp(-1.40, -.35, k(t))))
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            a, sg = o.location[0], (1 if o.location[0] > 0 else -1)
            if o.location[2] > .4:
                bake(o, rot=lambda t, sg=sg: (.45 * sg * step(t) * go(t) - 1.45 * k(t), 0, 0))
            else:
                bake(o, loc=lambda t, a=a, sg=sg: (a, lerp(-.05 + .17 * sg * step(t) * go(t), -.47, k(t)), lerp(.07, .46, k(t))), rot=lambda t: (-.2 * k(t), 0, 0))
    f.arms(lambda t: {"L": (.5 * step(t) * go(t) - .75 * k(t), .15), "R": (-.5 * step(t) * go(t) - .75 * k(t), .15)})
    bake(f.head, rot=lambda t: (.10 * k(t) + .03 * math.sin(2 * t + x), 0, .16 * math.sin(1.3 * t + 3 * x) * k(t)))
    return f


def shot_story(D, E):
    world((.05, .13, .15), .75, (.16, .28, .30))
    first, last = E["ask"], E["seven"]
    box((13, 11, .1), (-2, -3, -.05), mat("paint", (.05, .20, .22), .5), None, 0)
    for i in range(30):
        cx, cy = i % 6, i // 6
        box((.86, .86, .012), (-3.9 + cx * 1.76 + (.88 if cy % 2 else 0), .35 - cy * .88, .004), mat("paint", (.60, .52, .38), .45), None, .004)
    box((10.4, .16, 4.6), (-1.8, 1.03, 2.3), mat("concrete", (.13, .30, .31), .85, scale=2), None, 0)
    box((10.4, .06, .95), (-1.8, .93, .50), mat("paint", (.56, .47, .32), .5), None, .01)
    box((10.4, .09, .06), (-1.8, .91, 1.00), WOOD(), None, .012)
    box((.16, 10, 4.6), (3.45, -4.0, 2.3), mat("concrete", (.10, .25, .27), .85, scale=2), None, 0)
    box((.05, 1.25, 2.1), (3.36, -.62, 1.05), mat("emit", (1, .66, .36), emit=.9), None, 0)      # lit doorway
    for y in (-1.30, .06):
        box((.12, .10, 2.2), (3.33, y, 1.10), WOOD(), None, .015)
    box((.12, 1.46, .10), (3.33, -.62, 2.20), WOOD(), None, .015)
    for x in (-.95, 1.55):                                                           # evening windows
        box((1.10, .03, 1.05), (x, .94, 2.42), mat("emit", (.20, .42, .66), emit=1.), None, 0)
        for a in (-.56, 0, .56):
            box((.06, .08, 1.15), (x + a, .91, 2.42), CR(), None, .01)
        for z in (1.87, 2.42, 2.97):
            box((1.20, .08, .06), (x, .91, z), CR(), None, .01)
    disc(.24, .05, CR(), None, (.32, .92, 2.55))                                     # clock without numerals
    disc(.27, .03, BRASS(), None, (.32, .94, 2.55))
    for L, a in ((.17, .5), (.12, 2.2)):
        e = empty((.32, .88, 2.55))
        box((.022, .015, L), (0, 0, L / 2), INK(), e, .003)
        bake(e, rot=lambda t, a=a: (0, a + .25 * t * (1 if a < 1 else .1), 0))
    box((.40, .04, .13), (2.65, .92, 2.45), mat("paint", (.20, .55, .42), .5), None, .02)   # green cross
    box((.13, .045, .40), (2.65, .92, 2.45), mat("paint", (.20, .55, .42), .5), None, .02)
    for y in (-.14, .02, .18):                                                       # slatted bench
        box((3.6, .14, .05), (0, y, .295), WOOD(), None, .012)
    for x in (-1.6, -.55, .55, 1.6):
        box((.07, .42, .27), (x, .02, .135), BRASS(), None, .012)
    lathe([(.17, 0), (.23, .34), (.25, .36)], BRASS(), None, (2.25, .45, 0), n=28)
    for i in range(10):
        a = i * 2.4
        ball(.17, (2.25 + .15 * math.cos(a), .45 + .13 * math.sin(a), .50 + .07 * i), mat("vinyl", (.10, .34, .18), .5), None, (.5, .3, 1.3), (.5 * math.sin(a), .5 * math.cos(a), a), 14)
    box((1.0, .60, .05), (-1.35, -1.55, .30), WOOD(), None, .02)                     # low table in the foreground
    for x in (-1.75, -.95):
        box((.05, .45, .28), (x, -1.55, .14), BRASS(), None, .01)
    for i, c in enumerate(((.75, .62, .38), (.15, .38, .42), (.70, .42, .12))):
        box((.26, .19, .018), (-1.60 + i * .24, -1.56 + .05 * (i % 2), .336), mat("paint", c, .5), None, .004, (0, 0, .3 * i - .2))
    coats = ((.86, .62, .14), (.14, .42, .48), (.74, .66, .50), (.24, .46, .26), (.62, .38, .14), (.26, .32, .54), (.80, .72, .34))
    hairs = ((.05, .025, .015), (.22, .10, .03), (.02, .015, .015), (.45, .26, .08))
    skins = ((.78, .45, .30), (.42, .22, .13), (.84, .56, .40), (.60, .34, .20))
    for i in range(7):
        x, ts = -1.38 + .46 * i, lerp(first + .05, last, i / 6)
        walk_and_sit(x, ts, coats[i], hairs[i % 4], skins[(i * 3) % 4], "bun" if i in (1, 5) else "short")
        on = lambda t, ts=ts: smooth(ts - .02, ts + .30, t)
        cyl(.009, 2.2, (x, 0, 2.82), INK(), n=8)
        lathe([(.15, 0), (.10, .10), (.035, .15), (.03, .19)], BRASS(), None, (x, 0, 1.62), n=24)
        b = ball(.062, (x, 0, 1.625), mat("emit", (1, .66, .30), emit=9.), n=14)
        bake(b, scale=lambda t, on=on: (max(.001, on(t)),) * 3)
        l = point((x, -.10, 1.50), 0, (1, .60, .26), .07)
        bake_energy(l, lambda t, on=on: 9 * on(t))
    for x, ts, c, st in ((-.70, 1.75, (.18, .34, .40), "short"), (.75, 3.35, (.52, .44, .30), "bun")):
        g = person((0, 0, 0), c, hair=(.10, .05, .02), style=st, simple=True)
        u = lambda t, ts=ts: clamp((t - ts + 1.9) / 1.9)
        walk = lambda t, u=u: 1 if 0 < u(t) < 1 else 0
        bake(g.root, loc=lambda t, x=x, u=u, walk=walk: (lerp(2.85, x, u(t)), .58, .03 * abs(math.sin(9 * t)) * walk(t)), rot=lambda t, ts=ts: (0, 0, lerp(-1.4, -.45, smooth(ts - .25, ts + .15, t))))
        g.arms(lambda t, walk=walk: {"L": (.4 * math.sin(9 * t) * walk(t), .15), "R": (-.4 * math.sin(9 * t) * walk(t), .15)})
        bake(g.head, rot=lambda t, ts=ts: (.20 * smooth(ts, ts + .5, t), 0, .10 * math.sin(1.2 * t)))
    three_lights((-.2, 0, .8), 2.0, 2.0)
    area((-1.5, -3.6, 3.6), (0, .3, .8), 190, (1, .84, .66), 2.4)
    dust((-.5, -.8, 1.3), (1.8, .8, .8), 18, col=(1, .8, .5), size=.007)
    k = lambda t: .85 * smooth(-.5, last + .4, t) + .15 * clamp(t / D)
    camera(lambda t: vlerp((-3.45, -2.60, 1.55), (-4.50, -4.45, 2.25), k(t)), lambda t: vlerp((-.92, 0, .72), (.02, 0, .78), k(t)), 45, 5.6,
           lambda t: vlerp((-1.3, 0, .8), (-.4, 0, .8), k(t)), shake=.004)


# ---------------------------------------------------------------- 6 caps
def plastic_cap():
    """Small cream push-in cap that just covers the two slots: lip, grip ridge and two short prongs, in outlet units."""
    e, M = empty((0, 0, 0)), mat("vinyl", (.92, .85, .68), .35)
    prism(rrect(.63, .45, .13), .030, mat("vinyl", (.70, .52, .28), .45), e, (0, .035, 0), (0, 0, 0), .008)
    prism(rrect(.60, .42, .12), .085, M, e, (0, -.015, 0), (0, 0, 0), .022)
    prism(rrect(.44, .27, .09), .05, M, e, (0, -.070, 0), (0, 0, 0), .015)
    box((.24, .10, .070), (0, -.125, 0), M, e, .025)
    for x in (-X0, X0):
        box((.055, .30, .24), (x, .19, 0), M, e, .015)
    return e


def shot_caps(D, E):
    world((.20, .16, .11), .75, (.42, .36, .27))
    g, n = E["tug"], E["inside"]
    ox, oz, take, sc = .36, .56, g + 1.45, .27
    for i in range(9):
        box((8, .43, .08), (0, .05 - i * .44, -.04), mat("paint", (.035, .19, .22), .45), None, .008)
    box((8, .2, 4.5), (0, .10, 2.0), mat("concrete", (.62, .47, .29), .85, scale=2), None, 0)
    box((8, .035, .17), (0, -.012, .085), WOOD(), None, .012)
    for i in range(14):
        box((.045, .012, 3.6), (-2.1 + i * .32, -.002, 1.97), mat("paint", (.72, .57, .36), .6), None, .003)
    box((.62, .02, .72), (-.48, -.006, 1.62), mat("emit", (.30, .56, .82), emit=1.1), None, 0)  # window
    for x in (-.80, -.48, -.16):
        box((.045, .06, .80), (x, -.03, 1.62), WOOD(), None, .008)
    for z in (1.25, 1.62, 1.99):
        box((.70, .06, .045), (-.48, -.03, z), WOOD(), None, .008)
    lathe([(.001, 0), (.95, 0), (.95, .012), (.001, .014)], mat("vinyl", (.60, .42, .18), .9), None, (-.1, -.95, .001), n=48)
    lathe([(.001, 0), (.72, 0), (.72, .006), (.001, .007)], mat("vinyl", (.12, .34, .36), .9), None, (-.1, -.95, .014), n=48)
    for i, (x, y, z, a) in enumerate(((.42, -1.02, .10, .3), (.50, -.90, .26, .8), (.30, -.84, .10, -.4))):
        box((.16, .16, .16), (x, y, z), mat("paint", ((.75, .46, .10), (.10, .36, .40), (.76, .66, .44))[i], .45), None, .02, (0, 0, a))
    for i in range(4):
        lathe([(.035, 0), (.115 - i * .02, 0), (.125 - i * .02, .025), (.115 - i * .02, .05), (.035, .05)], mat("vinyl", ((.12, .38, .42), (.80, .56, .14), (.78, .68, .46), (.24, .46, .26))[i], .4), None, (-.46, -1.05, .02 + i * .052), n=28)
    cyl(.028, .30, (-.46, -1.05, .17), WOOD(), n=16)
    o = empty((ox, -.05, oz))
    o.scale = (sc,) * 3
    faces(CR(), "none", o)
    wallplate(False, o)
    letters(mat("paint", (.60, .38, .15), .35), o)
    box((1.36, .02, 1.06), (0, .17, 0), INK(), o, 0)
    # toddler on the floor, thumb and finger closed around the left end of the cap
    fx0, fy0, fz0, yaw = -.21, -.44, -.36, 1.22
    f = sit(person((fx0, fy0, fz0), (.24, .50, .40), hair=(.22, .10, .03), pants=(.62, .46, .22), yaw=yaw))
    release = take + .22
    pull = lambda t: smooth(g - .50, g, t)
    free = lambda t: smooth(g, g + .30, t)
    given = lambda t: smooth(release, release + .35, t)
    P0, Q0 = -1.6918, .7143                                                      # arm angles that put the pinch exactly on the seated cap
    lean = lambda t: .10 - .22 * free(t) + .10 * given(t) + ring(t - g, .05, 1.8, 4)
    twist = lambda t: .03 * math.sin(2 * t) * free(t)
    pitch = lambda t: P0 + .022 * math.sin(20 * t) * pull(t) * (1 - free(t)) - .26 * free(t) + .03 * math.sin(4 * t) * free(t) + 1.10 * given(t)
    swing = lambda t: Q0 - .07 * pull(t) - .58 * free(t)
    def reach(t, L):
        """World position of the point at distance L from the right shoulder along the arm."""
        p, q, b, a = pitch(t), swing(t), lean(t), twist(t) + yaw
        x, y, z = .225 - math.sin(q) * math.sin(p) * L, math.cos(q) * math.sin(p) * L, .4 - math.cos(p) * L
        y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)
        return (fx0 + x * math.cos(a) - y * math.sin(a), fy0 + x * math.sin(a) + y * math.cos(a), fz0 + .5 + z)
    bake(f.body, rot=lambda t: (lean(t), 0, twist(t)))
    bake(f.arm["L"], rot=lambda t: (-1.0 - .12 * math.sin(16 * t) * pull(t) * (1 - free(t)) - .35 * math.sin(3 * t) * free(t), .15, 0))
    bake(f.arm["R"], rot=lambda t: (pitch(t), 0, swing(t)))
    skin = mat("vinyl", (.78, .45, .30), .42)
    for sg in (-1, 1):
        capsule(.019, .014, .062, (0, sg * .046, -.375), skin, f.arm["R"], (sg * .42, 0, 0), 16)
    bake(f.head, rot=lambda t: (.10 - .28 * given(t) + .10 * smooth(n, n + .4, t), 0, .10 - .32 * free(t) * (1 - given(t)) + .32 * smooth(n - .1, n + .3, t)))
    f.blink((.35, 1.7, 2.9, 4.4), lambda t: 1 + .10 * free(t))
    f.brow(lambda t: (.025 * free(t), .05))
    # small cap: seated in the slots, pulled free by the toddler's pinch, taken away by the adult
    c = plastic_cap()
    c.scale = (sc,) * 3
    seat, away, GRIP = (ox, -.072, oz), (1.25, -.75, 1.42), .487
    start = reach(0, GRIP)
    fix = tuple(a - b for a, b in zip(seat, start))
    def cap_loc(t):
        h = tuple(a + b for a, b in zip(reach(min(t, release), GRIP), fix))
        return vlerp(h, away, smooth(release, release + .75, t))
    def cap_rot(t):
        u = min(t, release)
        return (0, (pitch(u) - P0) + (lean(u) - .10), swing(u) - Q0 + twist(u))
    bake(c, loc=cap_loc, rot=cap_rot)
    h = bighand(HERO["coat"])
    h.scale = (.44,) * 3
    grip = lambda t: tuple(a + b for a, b in zip(cap_loc(t), (.24, -.03, .13)))
    bake(h, loc=lambda t: vlerp((1.45, -.80, 1.50), grip(t), smooth(take - .80, take, t)), rot=lambda t: (-.62 + .05 * math.sin(3 * t), -.25, PI / 2 - .12))
    # round window into the outlet: same section as in the macro shots, cut face towards the camera
    w = empty((.13, -.32, 1.34), None, (PI / 2, 0, 0))
    op = lambda t: .455 * smooth(n - .18, n + .28, t) + ring(t - n - .28, .02, 2.5, 5)
    bake(w, scale=lambda t: (max(.001, op(t)),) * 3)
    q = empty((0, -.60, 0), w)
    cyl(1.10, .04, (0, 0, -.42), mat("paint", (.05, .24, .27), .5), w, n=64)
    tube([(1.09 * math.cos(2 * PI * i / 48), 1.09 * math.sin(2 * PI * i / 48), -.36) for i in range(49)], .050, BRASS(), w, 14)
    for i in range(8):
        a = 2 * PI * (i + .5) / 8
        cyl(.030, .03, (1.09 * math.cos(a), 1.09 * math.sin(a), -.305), STEEL(), w, n=12)
    faces(CR(), "half", q)
    flex = lambda t: .040 * (1 - math.cos(5.2 * (t - n))) * smooth(n + .2, n + .5, t)
    mech(flex, None, lambda t: .7 * smooth(n, n + .3, t), None, q, False, 1.0)
    l = point((-.05, -1.15, 1.62), 0, (1, .84, .62), .12)
    bake_energy(l, lambda t: 11 * smooth(n - .1, n + .3, t))
    three_lights((.05, -.3, .7), 1.0, 1.4)
    area((-1.4, -2.4, 2.4), (0, -.2, .8), 60, (1, .86, .68), 1.3)
    dust((0, -.8, 1.0), (.7, .3, .7), 16, col=(1, .85, .6), size=.004)
    # close on the pinch first, then back for the round window
    k, z = (lambda t: smooth(g + .1, take + .3, t)), (lambda t: smooth(n - .75, n + .35, t) + .05 * smooth(n, D, t))
    drift = lambda t: .10 * smooth(-.4, g + .4, t)
    camera(lambda t: vlerp(vlerp((.48, -2.42 + drift(t), .95), (.32, -2.62 + drift(t), 1.00), k(t)), (.10, -3.42, 1.10), z(t)),
           lambda t: vlerp(vlerp((.14, -.25, .52), (.11, -.25, .56), k(t)), (.05, -.25, .80), z(t)), 45, 5.0,
           lambda t: vlerp(vlerp((.28, -.18, .56), (.20, -.36, .72), k(t)), (.10, -.38, 1.1), z(t)), shake=.003)


# ---------------------------------------------------------------- 7 close, loops into the hook
def shot_close(D, E):
    front_room()
    m, w = E["mark"], E["wait"]
    wallplate()
    letters(mat("paint", (.60, .38, .15), .35))
    glow = empty((0, 0, 0))                                                          # amber gleam rising out of the letters
    letters(mat("emit", (1, .50, .12), emit=1.5), glow)
    gl = lambda t: smooth(m, m + .5, t) * (1 - smooth(D - 1.7, D - 1.1, t))
    bake(glow, scale=lambda t: (1, .5 + .72 * gl(t) + .05 * math.sin(6 * t) * gl(t), 1))
    # the face turns to glass, then settles as the open doll's-house version of the first frame
    a, b = w - .45, D - 1.45
    steps = [(1., "none", 0, a), (.75, "none", a, a + .13), (.50, "none", a + .13, a + .26), (.20, "none", a + .26, b), (.45, "quarter", b, b + .13), (.75, "quarter", b + .13, b + .26), (1., "quarter", b + .26, 1e9)]
    for al, cut, t0, t1 in steps:
        solid = al == 1.
        M = CR() if solid else own("seethrough" + str(al), (.80, .70, .50), al, .04, .25)
        for o in faces(M, cut, None, solid):
            show_from(o, t0, t1)
    flex = lambda t: .006 * (1 + math.sin(4 * (t - D))) + .038 * (1 - math.cos(4.6 * (t - w))) * smooth(w, w + .3, t) * (1 - smooth(D - 1.3, D - .5, t))
    mech(flex, None, lambda t: .75 + .2 * math.sin(5 * (t - D)), full=True)
    l = point((0, .02, .44), 0, (1, .72, .42), .10)
    bake_energy(l, lambda t: 4.5 * smooth(a, a + .4, t) * (1 - smooth(b, D - .2, t)))
    sweep = point((-1, -.45, .3), 0, (1, .56, .20), .05)
    bake(sweep, loc=lambda t: (lerp(-.9, .5, smooth(m - .3, m + 1.5, t)), -.42, .34))
    bake_energy(sweep, lambda t: 5.5 * smooth(m - .4, m + .1, t) * (1 - smooth(m + 1.3, m + 2.0, t)))
    e = blade(2.2)
    u = lambda t: clamp((t - (D - 1.35)) / 1.35)
    bake(e, loc=lambda t: (X0 + .004 * wob(t - D, 3, 2), lerp(-2.9, TIP0, 1 - (1 - u(t)) ** 1.7 * (1 - .12 * u(t))), 0), rot=lambda t: (.010 * math.sin(6 * (t - D)), 0, .02 * wob(t - D, 5, 1.5)))
    k1, k2, k3 = (lambda t: smooth(-.5, 2.0, t)), (lambda t: smooth(w - 1.0, w + .5, t)), (lambda t: .97 * smooth(D - 1.75, D - .10, t) + .03 * smooth(D - 1.0, D + .02, t))
    pos = lambda t: vlerp(vlerp(vlerp((-1.10, -5.10, .75), (-.32, -1.85, .34), k1(t)), (-.55, -2.75, .55), k2(t)), HOOKP, k3(t))
    tar = lambda t: vlerp(vlerp(vlerp((-.10, 0, .12), (0, 0, .02), k1(t)), (-.05, .08, -.10), k2(t)), HOOKT, k3(t))
    camera(pos, tar, 45, 5.0, lambda t: vlerp((0, 0, .1), (.10, 0, 0), k3(t)), shake=.002)

def housing_jam(parent=None):
    """The same open box as housing(), with a chunky cream catch whose pocket takes the tooth of the tilted shutter."""
    H = PET()
    for w in (rect(-.80, -.72, .16, 1.26), rect(.72, .80, .16, 1.26), rect(-.72, .72, 1.18, 1.26)):
        plan(w, -.56, 0, H, parent, .004)
        plan(w, -.002, .010, CUT(), parent, .003)
    plan(rect(-.72, .72, .16, 1.18), -.36, -.26, H, parent, .003)
    for y in (.24, .42):
        box((1.36, .022, .015), (0, y, -.2525), BRASS(), parent, .004)
    # left jaw = the step that blocks the sideways glide; its flank and the pocket floor are parallel to the tilted tooth
    plan([(.13, .64), (.3069, .64), (.2846, .7396), (.435, .773), (.49, .64), (.545, .64), (.545, .815), (.13, .815)], -.30, .02, CR(), parent, .005)
    screw((.19, .735, .02), .026, parent, BRASS(), (0, 0, 0))
    screw((.500, .740, .02), .022, parent, BRASS(), (0, 0, 0))
    plan(rect(-.022, .022, .68, 1.18), -.27, -.03, CR(), parent, .006)          # insulating barrier
    for x in (-.61, .61):
        for y in (.64, 1.07):
            cyl(.060, .20, (x, y, -.17), H, parent, n=24)
            cyl(.034, .03, (x, y, -.06), BRASS(), parent, n=6)
    for sg in (-1, 1):
        for y in (.84, .92):
            box((.10, .02, .16), (sg * .67, y, -.18), H, parent, .004)
    cyl(.115, .03, (-.705, .32, 0), BRASS(), parent, (0, PI / 2, 0), 28)
    cyl(.045, .10, (-.67, .32, 0), BRASS(), parent, (0, PI / 2, 0), 20)

def shutter_jam(s, th, dy, parent=None):
    """The vermilion door tipping around its middle: slides by -s, tips by th, is pressed back by dy. Same ramps and rail as shutter()."""
    px, py = -.12, .32
    g, R = empty((px, py, 0), parent), SAFE()
    loc = lambda pts: [(x - px, y - py) for x, y in pts]
    for x in (-X0, X0):
        plan(loc([(x - .13, .20), (x - .07, .20), (x + .13, .38), (x + .13, .44), (x - .13, .44)]), -.125, .14, R, g, .010)
        cyl(.022, .02, (x - .085 - px, .385 - py, .145), BRASS(), g, n=16)
    plan(loc(rect(-.39, .485, .22, .44)), -.24, -.12, R, g, .010)
    plan(loc([(.375, .40), (.485, .40), (.485, .565), (.465, .585), (.390, .585), (.375, .570)]), -.243, .055, R, g, .006)
    plan(loc(rect(-.13, .13, .39, .44)), -.13, .02, R, g, .008)
    bake(g, loc=lambda t: (px - s(t), py + dy(t), 0), rot=lambda t: (0, 0, th(t)))
    # the coil always reaches exactly to the left end of the door
    sp = spring(.088, .315, 5, mat("metal", (.66, .69, .72), .22), .0145, parent, (-.705, .32, 0), (0, PI / 2, 0))
    bake(sp, scale=lambda t: (1, 1, (px - s(t) - .27 * math.cos(th(t)) + .705) / .315))
    return g

def ramp_depth(s, th, dy):
    """Depth at which the lone right-hand blade touches the ramp of the tipped shutter_jam()."""
    c, n = math.cos(th), math.sin(th)
    ax, ay = -.12 - s + .31 * c + .12 * n, .32 + dy + .31 * n - .12 * c
    bx, by = -.12 - s + .51 * c - .06 * n, .32 + dy + .51 * n + .06 * c
    return ay + (X0 - .035 - ax) * (by - ay) / (bx - ax)
