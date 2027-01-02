"""Scenes of blender-lid-safety-switch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
CRM = (.86, .76, .58)
TEAL = (.05, .24, .26)
RIM = 1.35            # height of the jug rim above the base
PX = 1.20             # axis of the hollow post
TR = .38              # travel of the red plunger
ARM = 2.18            # lid hinge edge to tab peg
SH = (2.85, .45, 1.20)   # shoulder of the hero, right of the frame in close-ups
BTN = (-.25, -1.40, -.35)
SQ = .7071
HOOKP, HOOKT = (2.19, -2.545, 1.50), (.80, 0, .85)


# ---------------------------------------------------------------- small tools
def circ(r, n=56):
    return [(r * math.cos(6.28319 * i / n), r * math.sin(6.28319 * i / n)) for i in range(n)]


def annulus(ro, ri, h, m, parent=None, loc=(0, 0, 0), bevel=.01):
    """Flat ring lying horizontally, centred on loc."""
    o = plate(circ(ro), circ(ri), h, m, parent, loc, bevel)
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def aim(d):
    """Rotation that turns local +Z towards d."""
    n = math.sqrt(sum(c * c for c in d))
    return (-math.asin(clamp(d[1] / n, -1, 1)), math.atan2(d[0], d[2]), 0)


def unit(d):
    n = math.sqrt(sum(c * c for c in d))
    return tuple(c / n for c in d)


def limb(a, b, r0, r1, m):
    """Sleeve that always joins the moving points a(t) and b(t)."""
    def geo(t):
        p, q = a(t), b(t)
        d = [y - x for x, y in zip(p, q)]
        return d, math.sqrt(sum(c * c for c in d))
    first = geo(0)[1]
    o = capsule(r0, r1, first, a(0), m)

    def rot(t):
        d, n = geo(t)
        return (math.asin(clamp(d[1] / n, -1, 1)), math.atan2(-d[0], -d[2]), 0)
    bake(o, loc=a, rot=rot, scale=lambda t: (1, 1, geo(t)[1] / first))
    return o


def spinup(w, t0, T):
    def f(t):
        x = max(0, t - t0)
        return w * x * x / (2 * T) if x < T else w * (x - T / 2)
    return f


def spindown(w, t0, T):
    def f(t):
        x = clamp(t - t0, 0, T)
        return w * (min(t, t0) + x - x * x / (2 * T))
    return f


def cream(): return mat("paint", CRM, .4)
def teal(): return mat("paint", TEAL, .38)
def rubber(): return mat("vinyl", (.02, .025, .03), .6)
def clear(): return glassy((.72, .90, .95), .17)
def clear_edge(): return glassy((.80, .94, .98), .42)
def smoothie(): return mat("vinyl", (.42, .62, .14), .25)


def lamp(loc, on, r=.09, parent=None, energy=5.):
    """Small amber lamp: dark glass with filament, a glowing core while on(t) > 0."""
    x, y, z = loc
    lathe([(r * .75, -r * 1.9), (r * .8, -r * 1.2), (r * .62, -r * .8)], BRASS(), parent, loc, n=24, sharp=True)
    for i in range(3):
        annulus(r * .86, r * .6, r * .14, BRASS(), parent, (x, y, z - r * (1.75 - i * .3)), 0)
    ball(r, loc, own("lampglass", (.34, .19, .07), .45, 0, .05), parent, (1, 1, 1.15), n=24)
    tube([(x - r * .4, y, z - r * .8), (x - r * .35, y, z + r * .2), (x, y, z + r * .5), (x + r * .35, y, z + r * .2), (x + r * .4, y, z - r * .8)], r * .07, DARK(), parent, 8)
    core = ball(r * 1.03, loc, mat("emit", (1, .52, .10), emit=7.), parent, (1, 1, 1.15), n=24)
    bake(core, scale=lambda t: (max(.001, on(t)),) * 2 + (max(.001, 1.15 * on(t)),))
    l = point((x, y - r * 2.6, z), 0, (1, .55, .16), .05, parent)
    bake_energy(l, lambda t: energy * on(t))


# ---------------------------------------------------------------- the blender
def blades(ang, loc=(0, 0, .45), s=1.):
    """Four steel blades on a brass hub."""
    r = empty(loc)
    r.scale = (s, s, s)
    bake(r, rot=lambda t: (0, 0, ang(t)))
    poly = [(.04, -.075), (.34, -.105), (.60, -.03), (.68, .07), (.34, .085), (.04, .075)]
    for i in range(4):
        tilt = .30 if i % 2 == 0 else -.08
        e = empty((0, 0, .02 * (i % 2)), r, (0, -tilt, i * math.pi / 2 + .3))
        prism(poly, .024, STEEL(), e, (0, 0, 0), (math.pi / 2, 0, 0), .006)
        box((.44, .018, .03), (.36, -.085, .0), BRASS(), e, .004, (0, 0, .05))
    lathe([(.001, -.07), (.13, -.07), (.14, -.03), (.12, .05), (.07, .10), (.001, .115)], BRASS(), r, n=28)
    lathe([(.05, .09), (.05, .15), (.035, .165), (.001, .168)], STEEL(), r, n=6, sharp=True)
    return r


def jug():
    """Round clear jug with handle, collar, measuring ticks and a little smoothie."""
    lathe([(.74, .0), (.80, .03), (.87, .5), (.95, RIM), (.90, RIM), (.82, .5), (.75, .09), (.001, .09)], clear(), None, n=64)
    annulus(.965, .885, .045, clear_edge(), None, (0, 0, RIM - .025))
    annulus(.93, .72, .10, BRASS(), None, (0, 0, .05))
    for i in range(10):
        a = 6.283 * i / 10 + .2
        box((.10, .05, .12), (.93 * math.cos(a), .93 * math.sin(a), .07), STEEL(), None, .012, (0, 0, a + math.pi / 2))
    lathe([(.001, .092), (.755, .092), (.775, .19), (.001, .19)], smoothie(), None, n=48)
    cyl(.07, .32, (0, 0, .25), STEEL(), n=24)
    lathe([(.17, .09), (.16, .22), (.08, .30)], BRASS(), None, n=28)
    tube([(-.90, 0, 1.18), (-1.20, 0, 1.22), (-1.46, 0, 1.08), (-1.46, 0, .48), (-1.18, 0, .28), (-.84, 0, .30)], .075, teal())
    for z in (1.18, .30):
        ball(.10, (-.90 if z > 1 else -.85, 0, z), teal(), None, (.6, 1.2, 1), n=18)
    for i in range(6):
        z = .35 + i * .15
        rr, a = .845 + .095 * (z - .35), -2.25
        box((.13 if i % 2 else .20, .008, .018), (rr * math.cos(a), rr * math.sin(a), z), cream(), None, 0, (0, 0, a + math.pi / 2))


def swirl(ang, amt, n=26, seed=4):
    """Drops of smoothie flung round by the blades while amt(t) > 0."""
    rnd = random.Random(seed)
    for i in range(n):
        ph, r0, z0, s = rnd.uniform(0, 6.283), rnd.uniform(.34, .74), rnd.uniform(.12, .72), rnd.uniform(.018, .045)
        o = ball(s, (0, 0, .2), smoothie(), None, n=10)

        def loc(t, ph=ph, r0=r0, z0=z0, i=i):
            a, k = ph + .55 * ang(t), amt(t)
            r = r0 * (.45 + .55 * k)
            return (r * math.cos(a), r * math.sin(a), .19 + z0 * k * (.85 + .3 * wob(t, i, 2.)))
        bake(o, loc=loc, rot=lambda t, ph=ph: (0, 0, ph + .55 * ang(t) + math.pi / 2), scale=lambda t: (1 + 1.3 * amt(t), 1, 1))


def start_button(press):
    """Large cream button on the sloping front panel."""
    b = empty(BTN, None, (math.pi / 4, 0, 0))
    lathe([(.001, -.02), (.39, -.02), (.40, .02), (.37, .05), (.001, .05)], BRASS(), b, n=48)
    lathe([(.001, .05), (.32, .05), (.32, .06), (.001, .06)], rubber(), b, n=40)
    c = empty((0, 0, 0), b)
    bake(c, loc=lambda t: (0, 0, -.08 * press(t)))
    lathe([(.001, .03), (.285, .03), (.29, .12), (.265, .155), (.20, .162), (.19, .150), (.001, .148)], cream(), c, n=48)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        cyl(.028, .03, (.50 * math.cos(a), .40 * math.sin(a), .01), BRASS(), b, n=12)


def base_block(cover, on, press):
    """Motor base. Without cover the front right corner is cut off to show the switch chamber."""
    poly = [(-1.75, -.96), (1.10, -.96), (1.10, 0), (-1.05, 0), (-1.75, -.70)]
    prism(poly, 2.05, teal(), None, (-.225, 0, 0), (0, 0, math.pi / 2), .035)
    box((2.0, .03, .045), (-.225, -1.755, -.86), BRASS(), None, .008)
    for i in range(7):
        box((.03, .9, .05), (-1.262, .45 - .9 + .9, -.25 - i * .09), DARK(), None, .006)
    for x in (-1.1, .68):
        cyl(.035, .03, (x, -1.12, -.05), BRASS(), None, (math.pi / 4, 0, 0), 12)
    start_button(press)
    l = empty((.50, -1.40, -.35), None, (math.pi / 4, 0, 0))
    lathe([(.001, -.02), (.13, -.02), (.13, .02), (.10, .04), (.001, .04)], BRASS(), l, n=28)
    lamp((0, 0, .15), on, .075, l, 4.)
    if cover:
        front = [(-1.75, -.96), (-.07, -.96), (-.07, 0), (-1.05, 0), (-1.75, -.70)]
        prism(front, .94, teal(), None, (1.28, 0, 0), (0, 0, math.pi / 2), .035)
        box((.9, .03, .045), (1.28, -1.755, -.86), BRASS(), None, .008)
        k = empty((1.28, -1.40, -.35), None, (math.pi / 4, 0, 0))
        lathe([(.001, 0), (.24, 0), (.25, .03), (.001, .03)], BRASS(), k, n=36)
        lathe([(.001, .03), (.18, .03), (.16, .17), (.13, .19), (.001, .19)], cream(), k, n=14, sharp=True)
        box((.03, .15, .02), (0, .08, .20), DARK(), k, .004)
    else:
        for z in (-.25, -.5, -.75):
            box((.03, 1.25, .05), (.81, -.75, z - .05), STEEL(), None, .008)


def leaf_k(u): return clamp((.25 - u) / .11)


def post(u, cover=True, on=None, k=None):
    """Hollow post in section: red plunger, return spring and, when open, the switch chamber under it.
    u(t) is the height of the plunger above its pressed position, 0..TR."""
    k = k or (lambda t: leaf_k(u(t)))
    c = cream()
    cutaway([(.20, 0), (.20, 1.24), (.215, 1.25), (.215, 1.28)], c, None, (PX, 0, 0), wall=.045, open_=170, n=48)
    cutaway([(.29, 0), (.29, .05), (.23, .09)], BRASS(), None, (PX, 0, 0), wall=.07, open_=170, n=40)
    for z in (.45, 1.08):
        box((.13, .16, .06), (.965, .06, z), BRASS(), None, .012)
    annulus(.158, .062, .045, BRASS(), None, (PX, 0, .277), .005)
    for z in (.20, .12):
        cutaway([(.158, z), (.158, z + .03)], STEEL(), None, (PX, 0, 0), wall=.06, open_=190, n=30)
    # plunger, all vermilion
    p = empty((PX, 0, 0))
    bake(p, loc=lambda t: (PX, 0, u(t)))
    R = SAFE()
    lathe([(.001, .78), (.115, .78), (.138, .80), (.138, .84), (.12, .86), (.001, .86)], R, p, n=40)
    lathe([(.075, .70), (.08, .78)], R, p, n=28)
    lathe([(.001, -.72), (.014, -.715), (.05, -.61), (.05, .72)], R, p, n=28)
    lathe([(.05, -.49), (.085, -.48), (.085, -.465), (.05, -.455)], R, p, n=28)
    s = spring(.112, .67, 8, STEEL(), .018, None, (PX, 0, .30))
    bake(s, scale=lambda t: (1, 1, (.48 + u(t)) / .67))
    if cover: return p
    # switch chamber
    plate(rrect(.95, .97, .05), rrect(.83, .84, .06), .50, teal(), None, (1.275, .27, -.485), .012)
    box((.90, .04, .92), (1.275, .50, -.485), mat("paint", (.10, .30, .34), .5), None, 0)
    box((.95, .56, .96), (1.275, .81, -.48), teal(), None, .03)
    cutaway([(.10, -.10), (.10, .0)], BRASS(), None, (PX, 0, 0), wall=.045, open_=180, n=30)
    for x in (.83, 1.72):
        for z in (-.05, -.33, -.64, -.92):
            cyl(.022, .03, (x, .015, z), BRASS(), None, (math.pi / 2, 0, 0), 6)
    for i in range(4):
        box((.76, .03, .02), (1.275, .47, -.2 - i * .18), DARK(), None, .004)
    box((.30, .30, .10), (1.32, .12, -.875), rubber(), None, .012)
    box((.16, .18, .05), (1.33, .0, -.81), BRASS(), None, .008)
    cyl(.032, .03, (1.38, -.10, -.81), STEEL(), None, (math.pi / 2, 0, 0), 6)
    free = [(1.28, 0, -.90), (1.25, 0, -.72), (1.165, 0, -.58), (1.27, 0, -.43), (1.36, 0, -.20)]
    bent = [(1.28, 0, -.90), (1.29, 0, -.72), (1.275, 0, -.58), (1.42, 0, -.43), (1.52, 0, -.20)]
    leaf = strap([free, bent], .15, BRASS(), None, .020)
    bake_keys(leaf, [k])
    mv = empty((1.385, 0, -.25))
    bake(mv, loc=lambda t: (lerp(1.352, 1.502, clamp(k(t))), 0, -.25), rot=lambda t: (0, lerp(.20, .28, clamp(k(t))) * .4, 0))
    cyl(.060, .045, (.040, 0, 0), mat("metal", (.95, .66, .30), .2), mv, (0, math.pi / 2, 0), 24)
    cyl(.028, .03, (-.022, 0, 0), STEEL(), mv, (0, math.pi / 2, 0), 12)
    cyl(.060, .045, (1.588, 0, -.25), mat("metal", (.95, .66, .30), .2), None, (0, math.pi / 2, 0), 24)
    box((.03, .15, .36), (1.625, .02, -.27), BRASS(), None, .006)
    box((.13, .26, .09), (1.60, .14, -.115), rubber(), None, .01)
    cyl(.026, .03, (1.60, -.0, -.115), STEEL(), None, (math.pi / 2, 0, 0), 6)
    # circuit: lamp and two insulated wires
    box((.17, .24, .09), (.98, .10, -.67), rubber(), None, .012)
    lamp((.98, .05, -.46), on or (lambda t: 0.), .085, None, 3.2)
    w1, w2 = mat("vinyl", (.80, .66, .40), .45), mat("vinyl", (.03, .12, .30), .45)
    tube([(1.62, .22, -.13), (1.48, .30, -.15), (1.10, .32, -.17), (.92, .32, -.22), (.90, .28, -.50), (.93, .18, -.66)], .018, w1, sides=10)
    tube([(1.03, .10, -.70), (1.06, .10, -.82), (1.12, .10, -.87), (1.20, .10, -.87)], .018, w2, sides=10)
    return p


def machine(u, ang, cover=True, on=None, press=None, body=True, k=None):
    box((3.06, 2.90, .05), (.25, -.325, -.975), rubber(), None, .02)
    if body:
        base_block(cover, on or (lambda t: 0.), press or (lambda t: 0.))
        jug()
        blades(ang)
    return post(u, cover, on, k)


def lid(loc=None, rot=None, caught=None, at=(-.98, 0, RIM), drops=True):
    """Clear lid with cream rim and tab; origin on the rim edge opposite the tab."""
    r = empty(at)
    if loc or rot: bake(r, loc=loc, rot=rot)
    c = .98
    lathe([(.001, .0), (.90, .0), (.90, .035), (.001, .035)], clear(), r, (c, 0, 0), n=56)
    annulus(1.03, .885, .095, cream(), r, (c, 0, .05), .018)
    annulus(.865, .825, .12, clear_edge(), r, (c, 0, -.06), .006)
    for i in range(8):
        a = i * math.pi / 4 + .2
        box((.56, .03, .03), (c + .56 * math.cos(a), .56 * math.sin(a), .05), clear_edge(), r, .008, (0, 0, a))
    lathe([(.001, .03), (.23, .03), (.25, .06), (.22, .11), (.16, .12), (.001, .12)], cream(), r, (c, 0, 0), n=40)
    annulus(.255, .225, .025, BRASS(), r, (c, 0, .06), .004)
    box((.62, .34, .075), (2.25, 0, .04), cream(), r, .03)
    for y in (-.11, .11):
        box((.30, .035, .05), (2.08, y, .09), cream(), r, .012)
    cyl(.045, .03, (ARM, 0, .085), BRASS(), r, n=6)
    lathe([(.001, -.49), (.055, -.49), (.07, -.47), (.07, -.06), (.10, .01)], cream(), r, (ARM, 0, 0), n=28)
    if drops:
        rnd = random.Random(8)
        for i in range(20):
            a, q, s = rnd.uniform(0, 6.283), .78 * math.sqrt(rnd.random()), rnd.uniform(.022, .05)
            x, y = c + q * math.cos(a), q * math.sin(a)
            o = ball(s, (x, y, -.008), smoothie(), r, (1.3, 1.3, .55), n=12)
            if caught is not None:
                hit = caught + rnd.uniform(-.05, .30)

                def fly(t, x=x, y=y, hit=hit):
                    j = clamp((t - hit + .26) / .26)
                    return (lerp(c + (x - c) * .7, x, j), y * lerp(.7, 1, j), lerp(-1.15, -.008, 1 - (1 - j) ** 2))

                def squash(t, hit=hit):
                    if t < hit - .26: return (.001, .001, .001)
                    j = smooth(hit - .03, hit + .05, t)
                    return (lerp(.8, 1.3, j), lerp(.8, 1.3, j), lerp(1.5, .55, j))
                bake(o, loc=fly, scale=squash)
    return r


def pinch(r, palm):
    """Hero's hand holding the tab between thumb and fingers; palm(t) is its centre in the world."""
    K = mat("vinyl", SKIN, .42)
    ball(.19, (2.86, 0, .05), K, r, (1, 1.05, .95), n=26)
    for y in (-.12, 0, .12):
        capsule(.07, .062, .28, (2.76, y, .145), K, r, (0, math.pi / 2, 0), 18)
    capsule(.075, .062, .22, (2.76, -.03, -.062), K, r, (0, math.pi / 2, 0), 18)
    limb(lambda t: SH, lambda t: tuple(a + b for a, b in zip(palm(t), (.10, .03, -.01))), .22, .165, mat("vinyl", HERO["coat"], .5))


def tilt_lid(h, **kw):
    """Lid rocking on its far edge, h(t) = lift of the tab."""
    an = lambda t: math.asin(clamp(h(t) / ARM, -1, 1))
    r = lid(rot=lambda t: (0, -an(t), 0), **kw)
    pinch(r, lambda t: (-.98 + 2.86 * math.cos(an(t)), 0, RIM + .05 + 2.86 * math.sin(an(t))))
    return r


def drop_lid(h, **kw):
    """Lid lowered straight down, h(t) = height above its seat."""
    r = lid(loc=lambda t: (-.98, 0, RIM + h(t)), **kw)
    pinch(r, lambda t: (1.88, 0, RIM + .05 + h(t)))
    return r


def sleeve(H, z, coat):
    lathe([(.19, z - .06), (.215, z - .04), (.215, z + .05), (.19, z + .07)], mat("vinyl", (.80, .75, .65), .5), H, n=28)
    capsule(.26, .19, 2.2, (0, 0, z + 2.28), mat("vinyl", coat, .5), H, n=26)


def pointer(tip, d, coat, s=1., skin=SKIN, gone=None):
    """Toy hand with a pointing finger; its tip follows tip(t), the arm leaves along d."""
    H = empty(tip(0), None, aim(d))
    K = mat("vinyl", skin, .42)
    bake(H, loc=tip, scale=lambda t: (.001,) * 3 if gone is not None and t > gone else (s, s, s))
    capsule(.095, .08, .46, (0, 0, .54), K, H, n=24)
    ball(.22, (0, 0, .74), K, H, (1, .88, 1.05), n=28)
    for i in range(3):
        ball(.088, (-.02 + .105 * (i - .5), -.14, .60 + .02 * i), K, H, (1, 1, 1.25), n=18)
    capsule(.082, .07, .17, (-.15, -.06, .74), K, H, (0, .55, 0), 18)
    sleeve(H, .98, coat)
    return H


def spoon_hand(tip, d, coat, s=1.):
    """Toy fist holding a steel spoon; the spoon tip follows tip(t)."""
    H = empty(tip(0), None, aim(d))
    H.scale = (s, s, s)
    K = mat("vinyl", SKIN, .42)
    bake(H, loc=tip)
    ball(.15, (0, 0, .18), STEEL(), H, (.85, .28, 1.25), n=26)
    capsule(.030, .022, .85, (0, 0, 1.18), STEEL(), H, n=14)
    ball(.21, (.03, .05, .98), K, H, (1, .9, 1.1), n=28)
    for i in range(4):
        ball(.075, (-.03, -.10, .83 + i * .095), K, H, (1.7, .95, .8), n=18)
    capsule(.075, .065, .17, (.10, -.08, .98), K, H, (0, .4, 0), 18)
    sleeve(H, 1.24, coat)
    return H


# ---------------------------------------------------------------- settings
def jar(x, y, z, r, h, fill):
    lathe([(.001, 0), (r * .95, 0), (r, .03), (r, h * .84), (r * .8, h * .9), (.001, h * .9)], mat("vinyl", fill, .3), None, (x, y, z), n=28)
    lathe([(.001, h * .9), (r * .9, h * .9), (r * .9, h), (.001, h * 1.01)], BRASS(), None, (x, y, z), n=28)
    ball(r * .17, (x, y, z + h * 1.06), BRASS(), n=14)


def lemon(x, y, z, r=.15, col=(.92, .70, .10), a=0.):
    ball(r, (x, y, z + r * .9), mat("vinyl", col, .5), None, (1.25, .95, .95), (0, 0, a), 24)
    ball(r * .25, (x + 1.2 * r * math.cos(a), y + 1.2 * r * math.sin(a), z + r * .9), mat("vinyl", col, .5), None, n=12)


def kitchen(tile=(.80, .69, .50), grout=(.50, .40, .28), wood=(.42, .22, .09), win=False):
    """Tiled kitchen; the worktop has a notch on the right where the hero stands."""
    W, T, G = mat("wood", wood, .45, scale=3), mat("paint", tile, .35), mat("concrete", grout, .8)
    box((8.75, 5.9, .16), (-2.625, .55, -1.08), W, None, .03)
    box((4.5, 2.3, .16), (4.0, -1.25, -1.08), W, None, .03)
    for y in (-1.6, -.4, .8, 2.0, 3.0):
        box((8.7, .012, .006), (-2.63, y, -.999), mat("wood", (.16, .075, .03), .6), None, 0)
    box((16, 3.8, .1), (3, 1.6, -1.55), mat("wood", (.20, .10, .05), .6), None, 0)
    box((16, .2, 9), (0, 3.6, 2.2), G, None, 0)
    for i in range(9):
        for j in range(5):
            x, z = -4.8 + i * 1.2 + (.6 if j % 2 else 0), -.53 + j * .9
            if win and abs(x - .2) < 1.5 and z > 1.0: continue
            box((1.14, .08, .84), (x, 3.47, z), T, None, .03)
    if win:
        box((3.2, .05, 3.5), (.2, 3.44, 2.55), mat("emit", (.30, .58, .95), emit=1.5), None, 0)
        for i in range(4):
            ball(.42, (-.7 + i * .42, 3.43, 2.0 + .12 * (i % 2)), mat("emit", (.85, .92, 1), emit=1.6), None, (1.2, .03, .55), n=20)
        for x in (-1.45, .2, 1.85): box((.14, .2, 3.6), (x, 3.36, 2.55), cream(), None, .02)
        for z in (.82, 2.5, 4.3): box((3.44, .2, .14), (.2, 3.35, z), cream(), None, .02)
        box((3.7, .5, .09), (.2, 3.22, .74), cream(), None, .02)
    else:
        box((7.6, .62, .10), (-.4, 3.12, 2.45), W, None, .02)
        for x in (-3.4, -1.2, 1.0, 2.9):
            box((.07, .5, .07), (x, 3.18, 2.36), BRASS(), None, .01)
            box((.07, .06, .42), (x, 3.40, 2.20), BRASS(), None, .01)
        for i, col in enumerate([(.55, .32, .12), (.16, .36, .34), (.84, .74, .55), (.40, .48, .16), (.62, .42, .14), (.12, .30, .36)]):
            jar(-3.2 + i * .92, 3.1, 2.50, .24 + .03 * (i % 2), .62 + .16 * (i % 3), col)
    for x, r, h, col in ((-2.75, .34, 1.15, (.10, .32, .34)), (-1.95, .29, .92, (.72, .48, .18)), (-1.28, .24, .72, (.16, .38, .36))):
        jar(x, 2.75, -1.0, r, h, col)
    lathe([(.001, 0), (.22, 0), (.26, .05), (.52, .34), (.48, .35), (.22, .09), (.001, .08)], mat("vinyl", (.14, .34, .38), .3), None, (.75, 2.7, -1.0), n=36)
    for x, y, z in ((.6, 2.6, -.82), (.92, 2.62, -.82), (.76, 2.85, -.80), (.77, 2.7, -.60)): lemon(x, y, z, .15, a=x * 9)
    lemon(.15, -2.10, -1.0, .13, (.45, .62, .12), .5)
    lemon(-.62, -2.15, -1.0, .15, a=2.2)


def kitchen_light(e=1.5):
    """Same light in the hook and at the end, so the loop is invisible."""
    three_lights((.9, 0, .75), e, 1.3)
    area((-2.5, -.6, 4.4), (-.4, 3.5, .9), 260, (1, .86, .66), 1.6)
    area((3.4, .2, 4.2), (1.2, 3.5, 1.2), 170, (1, .80, .56), 1.4)
    point((-.35, .55, 1.15), 14, (1, .74, .42), .15)


def warm_world(): world((.34, .27, .20), .55, (.62, .54, .44))


# ---------------------------------------------------------------- shots
def shot_hook(D, E):
    warm_world()
    kitchen()
    kitchen_light()
    tl, tr = E["tablift"], E["redrise"]

    def h(t):
        rock = .085 * smooth(tl, tl + .30, t) + .028 * math.sin(6.5 * (t - tl)) * smooth(tl + .25, tl + .6, t) * (1 - smooth(tr - .3, tr - .05, t))
        return rock + .33 * smooth(tr - .03, tr + .34, t) + .03 * smooth(tr + .4, D, t)
    u = lambda t: min(TR, h(t))
    ang = spindown(17, tr + .08, 1.45)
    amt = lambda t: 1 - .93 * smooth(tr + .15, tr + 1.3, t)
    machine(u, ang, True, lambda t: 1 - smooth(tr + .02, tr + .10, t))
    swirl(ang, amt)
    tilt_lid(h)
    dust((.6, -.6, 1.0), (1.2, .6, .9), 22, col=(1, .85, .6), size=.005)
    k = lambda t: smooth(0, tr, t)
    q = lambda t: smooth(tr - .5, D, t)

    def loc(t):
        a = vlerp(HOOKP, (1.98, -2.20, 1.62), k(t))
        return vlerp(a, (1.50, -2.72, 1.50), q(t))

    def tgt(t):
        a = vlerp(HOOKT, (.90, 0, .93), k(t))
        return vlerp(a, (.80, 0, .83), q(t))
    camera(loc, tgt, 45, 3.6, lambda t: (1.15, -.08, 1.05), shake=.003, kick=lambda t: .004 * amt(t))


def shot_lift(D, E):
    world((.20, .12, .06), .6, (.46, .32, .20))
    W = mat("wood", (.46, .23, .085), .5, scale=3)
    for i in range(13):
        box((.62, .14, 6), (-3.1 + i * .66, 2.3, 1.2), W, None, .03)
    box((9, .2, 6), (1, 2.45, 1.2), mat("wood", (.14, .07, .03), .6), None, 0)
    box((9, 5.4, .16), (1, -.1, -1.08), mat("wood", (.30, .15, .06), .5, scale=3), None, .02)
    box((9, .18, .16), (1, 2.15, .95), BRASS(), None, .02)
    for i in range(6):
        cyl(.05, .05, (-.8 + i * .7, 2.04, .95), STEEL(), None, (math.pi / 2, 0, 0), 6)
    r0, pu, pc = E["release"], E["popup"], E["powercut"]

    def u(t):
        shiver = .006 * math.sin(46 * t) * smooth(r0, r0 + .1, t) * (1 - smooth(pc - .05, pc, t))
        v = .035 * smooth(r0, r0 + .18, t) + .09 * smooth(pu - .08, pu + .10, t) + .255 * smooth(pc - .05, pc + .15, t)
        return max(0, min(TR, v + shiver - .5 * abs(ring(t - pc - .15, .05, 3.5, 7))))
    k = lambda t: clamp(leaf_k(u(t)) + abs(ring(t - pc - .08, .32, 5, 6))) if t > pc - .02 else 1.
    on = lambda t: 1 - smooth(pc - .01, pc + .07, t)
    machine(u, lambda t: 0., False, on, body=False, k=k)
    # loose brass screws and a spare spring on the bench
    for i in range(5):
        cyl(.05, .04, (.30 + .17 * i, -.95 - .12 * (i % 2), -.98), BRASS(), None, n=6)
    spring(.09, .4, 6, STEEL(), .016, None, (2.0, .2, -.90), (0, math.pi / 2, .4))
    sparks((1.55, -.05, -.25), pc, pc + .12, 14, (1, .62, .20), (0, -.5, .5), .8, .35, 3, size=.005)
    three_lights((1.2, 0, .1), 1.45, .9)
    area((-1.6, -.4, 3.2), (1, 2.3, .6), 210, (1, .78, .48), 1.2)
    area((1.1, -2.6, 1.3), (1.25, 0, -.4), 34, (1, .93, .84), .7)
    dust((1.2, -.5, .2), (.7, .4, .9), 20, size=.004)
    c = lambda t: smooth(pu + .08, pc - .05, t)
    s = lambda t: smooth(0, D, t)

    def loc(t):
        return vlerp(vlerp((.66, -1.36, .92), (.84, -1.28, .70), smooth(0, pu + .3, t)), vlerp((.62, -2.52, .10), (.90, -2.38, -.10), s(t)), c(t))
    camera(loc, lambda t: vlerp((1.20, 0, .52), (1.275, 0, -.56), c(t)), 45, 5.6, lambda t: vlerp((1.2, -.08, .6), (1.35, -.04, -.35), c(t)), shake=.003,
           kick=lambda t: .012 * math.exp(-9 * (t - pu)) * (t >= pu) + .016 * math.exp(-9 * (t - pc)) * (t >= pc))


def shot_why(D, E):
    world((.34, .26, .18), .6, (.66, .58, .48))
    tf, tr = E["finger"], E["reach"]
    for i in range(11):
        box((.78, 9, .16), (-3.9 + i * .80, .2, -1.08), mat("wood", (.50, .27, .11) if i % 2 else (.43, .22, .085), .5, scale=3), None, .012)
    box((12, 12, .1), (0, 0, -1.2), mat("wood", (.12, .06, .03), .6), None, 0)
    machine(lambda t: TR, lambda t: .35)
    o = lid(at=(.15, 2.18, -.87), drops=True)
    o.rotation_euler = (math.pi, 0, -.25)
    # chopping board, fruit, folded cloth
    box((1.25, 1.5, .09), (-1.15, 2.35, -.955), mat("wood", (.66, .42, .20), .5, scale=4), None, .04)
    for x, y, a in ((-1.35, 2.15, .4), (-.95, 2.35, 2.), (-1.3, 2.62, 1.2)): lemon(x, y, -.91, .17, a=a)
    lemon(-.72, 1.85, -.91, .13, (.45, .62, .12), .9)
    for i in range(7):
        ball(.06, (-1.55 + .11 * (i % 4), 1.78 + .1 * (i // 4), -.86), mat("vinyl", (.06, .09, .28), .4), n=14)
    box((.9, .9, .05), (1.55, -2.35, -.975), mat("vinyl", (.14, .36, .40), .9), None, .02, (0, 0, .3))
    for i in range(4):
        box((.06, .9, .01), (1.25 + .2 * i, -2.44 + .062 * i, -.945), cream(), None, 0, (0, 0, .3))
    d1, d2 = (-.60, .34, .72), unit((-.78, -.28, .45))

    def tip1(t):
        a = vlerp((-1.15, .75, 2.05), (-.34, .20, 1.32), smooth(0, tf + .15, t))
        p = vlerp(a, (-.10, .04, .82), smooth(tf + .1, tr + .1, t))
        return (p[0] + .035 * math.sin(4.2 * t), p[1] + .025 * math.cos(3.6 * t), p[2] - .05 * smooth(tr + .2, D, t))

    def tip2(t):
        g = lerp(1.35, .52, smooth(.1, tr - .2, t)) - .36 * smooth(tr - .15, tr + .55, t) - .05 * smooth(tr + .6, D, t)
        b = (BTN[0], BTN[1] - .16 * SQ, BTN[2] + .16 * SQ)
        return tuple(x + y * g for x, y in zip(b, d2))
    spoon_hand(tip1, d1, HERO["coat"], .92)
    pointer(tip2, d2, HERO["coat"], .92)
    three_lights((.2, -.2, .5), 1.7, 1.2)
    area((-1.8, -1.5, 5.6), (.3, .2, 0), 300, (1, .90, .76), 1.5)
    point((.5, .5, 1.1), 11, (.75, .9, 1), .12)
    dust((.2, -.3, 1.6), (1.3, 1.5, .6), 18, size=.005)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.62, -2.15, 7.05), (.14, -1.75, 6.55), k(t)), lambda t: vlerp((.32, -.55, .1), (.27, -.50, .1), k(t)), 45, 4.5, lambda t: (.2, -.1, .9), shake=.005)


def shot_dead(D, E):
    world((.20, .30, .27), .6, (.50, .62, .56))
    kitchen((.36, .56, .47), (.62, .64, .54), (.62, .40, .20))
    p1, p2 = E["press"], E["still"]

    def press(t):
        a = smooth(p1 - .10, p1 + .03, t) - smooth(p1 + .22, p1 + .34, t)
        b = smooth(p2 - .08, p2 + .05, t) - smooth(p2 + .42, p2 + .58, t)
        return clamp(a + b)
    machine(lambda t: TR, lambda t: .55, True, lambda t: 0., press)
    d = unit((-.74, -.30, .60))

    def tip(t):
        gap = .95 * (1 - smooth(0, p1 - .08, t)) + .13 * smooth(p1 + .25, p1 + .38, t) * (1 - smooth(p2 - .16, p2 - .04, t)) + .30 * smooth(p2 + .48, D + .1, t)
        q = .150 - .08 * press(t)
        b = (BTN[0], BTN[1] - q * SQ, BTN[2] + q * SQ)
        return tuple(x + y * gap for x, y in zip(b, d))
    pointer(tip, d, HERO["coat"], .85)
    three_lights((.3, -.3, .3), 1.5, 1.2)
    area((-2.8, -.4, 4.2), (0, 3.5, .8), 260, (.94, 1, .88), 1.6)
    area((3.2, .4, 3.8), (1.6, 3.5, 1.0), 150, (1, .82, .55), 1.3)
    area((-.4, -4.6, .3), (.1, -1.2, -.2), 40, (1, .92, .80), 1.)
    point((-.3, .5, 1.1), 11, (1, .80, .5), .14)
    dust((.3, -1.2, .7), (1.1, .6, .9), 18, size=.005)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-1.05, -5.25, .62), (-.25, -4.72, 1.02), k(t)), lambda t: vlerp((.22, -.5, .02), (.36, -.5, .16), k(t)), 45, 5.0,
           lambda t: vlerp((-.25, -1.3, -.2), (.1, -.7, .2), smooth(p2, D, t)), shake=.004, kick=lambda t: .006 * press(t))


def shot_press(D, E):
    world((.16, .25, .34), .65, (.44, .60, .78))
    kitchen((.30, .50, .62), (.56, .64, .68), (.52, .31, .14), win=True)
    t0, t1, tc = E["liddown"], E["pushdown"], E["contact"]

    def h(t):
        if t < t1: return lerp(.95, TR, smooth(t0 - .1, t1, t))
        return TR - .24 * smooth(t1, tc + .05, t) - .14 * smooth(tc + .02, tc + .75, t)
    u = lambda t: min(TR, h(t))
    k = lambda t: leaf_k(u(t)) if t < tc else 1.
    on = lambda t: smooth(tc - .02, tc + .10, t)
    ang = spinup(16, tc + .05, .9)
    machine(u, ang, False, on, k=k)
    drop_lid(h)
    sparks((1.55, -.05, -.25), tc - .02, tc + .06, 8, (1, .70, .28), (0, -.5, .4), .6, .25, 5, size=.004)
    three_lights((1.1, 0, 1.0), 1.25, 1.1)
    area((.2, 2.9, 3.2), (1.0, 0, .8), 90, (.62, .82, 1), 1.6)
    area((-2.6, -.2, 3.9), (-.2, 3.5, .8), 200, (.86, .94, 1), 1.5)
    area((2.1, -2.9, .5), (1.25, 0, -.45), 62, (1, .88, .72), .8)
    dust((1.2, -.6, .4), (.8, .4, 1.2), 24, col=(.9, .92, 1), size=.005)
    c = lambda t: smooth(t1 - .35, tc - .95, t)
    a = lambda t: smooth(0, t1, t)
    z = lambda t: smooth(tc - 1.0, D, t)

    def loc(t):
        p = vlerp((1.80, -4.05, 2.15), (1.62, -3.35, 1.72), a(t))
        q = vlerp((1.72, -2.68, -.12), (1.50, -2.42, -.22), z(t))
        return vlerp(p, q, c(t))

    def tgt(t):
        p = vlerp((.92, 0, 1.22), (1.02, 0, 1.02), a(t))
        q = vlerp((1.26, 0, -.64), (1.29, 0, -.58), z(t))
        return vlerp(p, q, c(t))
    camera(loc, tgt, 45, 5.0, lambda t: vlerp((1.2, -.08, 1.2), (1.35, -.04, -.35), c(t)), shake=.003, kick=lambda t: .008 * math.exp(-8 * (t - tc)) if t >= tc else 0)


def pack(x, y, z):
    """One printed carton of the bottle blender, blank label with a bottle silhouette."""
    box((.80, .76, 1.16), (x, y, z + .58), mat("paint", (.07, .27, .33), .5), None, .02)
    box((.815, .775, .30), (x, y, z + .24), cream(), None, .006)
    prism([(-.13, 0), (.13, 0), (.15, .30), (.08, .40), (.08, .50), (-.08, .50), (-.08, .40), (-.15, .30)], .012, mat("paint", (.82, .82, .76), .5), None, (x, y - .384, z + .50), bevel=.004)
    for w in (-.404, ):
        prism([(-.13, 0), (.13, 0), (.15, .30), (.08, .40), (.08, .50), (-.08, .50), (-.08, .40), (-.15, .30)], .012, mat("paint", (.82, .82, .76), .5), None, (x + w, y, z + .50), (0, 0, math.pi / 2), .004)
    box((.06, .77, .006), (x, y, z + 1.162), mat("paint", (.70, .55, .34), .6), None, 0)


def shop():
    """Petrol shop shelving with warm strip lights and a long row of identical cartons."""
    Wd, P = mat("wood", (.26, .135, .06), .5, scale=3), mat("paint", (.035, .15, .18), .5)
    box((24, .2, 12), (6, 1.65, 1), mat("concrete", (.045, .19, .23), .8, scale=2), None, 0)
    box((.2, 9, 12), (16, -2.5, 1), mat("concrete", (.06, .22, .26), .8, scale=2), None, 0)
    box((26, 12, .2), (6, -4, -3.6), mat("wood", (.16, .085, .045), .6), None, 0)
    for z in (-2.7, 0, 2.75):
        box((22, 2.85, .13), (5, .1, z - .065), Wd, None, .02)
        box((22, .05, .20), (5, -1.34, z - .09), BRASS() if z == 0 else P, None, .01)
    for x in (-4.4, 1.25 + 4.0, 10.8):
        for y in (1.45,):
            box((.12, .14, 9), (x, y, 1.2), STEEL(), None, .015)
    for i in range(20):
        cyl(.03, .02, (-3.9 + i * .9, 1.54, 1.9), BRASS(), None, (math.pi / 2, 0, 0), 10)
    for i in range(13): pack(1.78 + i * .95, .55, 0)
    for i in range(9): pack(.9 + i * 1.02, .45, 2.75)
    for i in range(8): pack(.6 + i * 1.02, .45, -2.7)
    for i in range(5):
        x = -1.2 + i * 3.2
        box((2.3, .09, .05), (x, -.95, 2.58), mat("emit", (1, .66, .30), emit=5.), None, .01)
        area((x, -.85, 2.52), (x + .1, .15, .2), 74, (1, .70, .38), .5, sy=.4)
    # blank cream price card in a brass holder
    box((.72, .03, .26), (.35, -1.39, -.09), cream(), None, .008)
    for x in (-.03, .73): box((.03, .045, .28), (x, -1.39, -.09), BRASS(), None, .005)


def bottle_base(ang):
    """A different product: small white round base with exposed blades."""
    Wh = mat("paint", (.86, .86, .82), .35)
    lathe([(.001, .03), (.44, .03), (.46, .07), (.45, .26), (.38, .44), (.35, .50), (.001, .50)], Wh, None, n=56)
    lathe([(.40, 0), (.42, .035)], rubber(), None, n=40)
    annulus(.463, .43, .025, STEEL(), None, (0, 0, .20), .004)
    annulus(.35, .29, .10, Wh, None, (0, 0, .54), .012)
    lathe([(.001, .50), (.29, .50), (.28, .515), (.001, .515)], STEEL(), None, n=40)
    for i in range(3):
        a = 6.283 * i / 3 + .5
        box((.10, .05, .05), (.335 * math.cos(a), .335 * math.sin(a), .575), DARK(), None, .01, (0, 0, a + math.pi / 2))
    cyl(.035, .14, (0, 0, .58), STEEL(), n=18)
    blades(ang, (0, 0, .70), .44)
    b = empty((-.12, -.455, .285), None, (math.pi / 2 - .12, 0, -.25))
    cyl(.085, .03, (0, 0, 0), BRASS(), b, n=28)
    cyl(.062, .05, (0, 0, .01), cream(), b, n=28)
    for i in range(5):
        box((.018, .02, .09), (.15 + .05 * i, -.445 + .018 * i + .010 * i * i / 2, .14), DARK(), None, .003, (0, 0, .15 + .1 * i))


def bottle(x, y):
    lathe([(.24, 0), (.30, .02), (.31, .08), (.31, .74), (.25, .92), (.19, .98), (.19, 1.04), (.16, 1.04), (.16, .97), (.22, .90), (.28, .73), (.28, .09), (.001, .07)], glassy((.66, .88, .95), .24), None, (x, y, 0), n=48)
    annulus(.318, .27, .05, clear_edge(), None, (x, y, .06), .008)
    lathe([(.001, 1.02), (.215, 1.02), (.225, 1.05), (.22, 1.19), (.19, 1.22), (.001, 1.22)], mat("paint", (.82, .82, .78), .4), None, (x, y, 0), n=36)
    for i in range(12):
        a = 6.283 * i / 12
        box((.02, .014, .12), (x + .224 * math.cos(a), y + .224 * math.sin(a), 1.12), mat("paint", (.70, .70, .66), .4), None, .003, (0, 0, a + math.pi / 2))
    tube([(x + .2, y, 1.20), (x + .30, y, 1.34), (x + .12, y, 1.42), (x - .05, y, 1.34), (x - .08, y, 1.21)], .022, teal(), sides=10)
    for i in range(5):
        a = -2.05
        box((.10 if i % 2 else .15, .008, .014), (x + .313 * math.cos(a), y + .313 * math.sin(a), .22 + i * .11), cream(), None, 0, (0, 0, a + math.pi / 2))


def shot_story(D, E):
    world((.03, .09, .11), .7, (.10, .24, .28))
    shop()
    ts, tb, tr = E["spin"], E["scale"], E["recall"]
    s1 = spinup(13, ts - .1, .6)
    bottle_base(lambda t: 3.5 * t + s1(t))
    bottle(.86, -.12)
    d = unit((-.78, -.34, .52))

    def tip(t):
        a = vlerp((-1.75, -.55, 1.55), (-.52, -.16, .98), smooth(.55, ts + .75, t))
        a = vlerp(a, (-.62, -.20, 1.08), smooth(ts + .85, ts + 1.15, t))
        p = vlerp(a, (-1.5, .1, 3.3), smooth(tb - .15, tb + .70, t))
        return (p[0], p[1], p[2] + .012 * math.sin(5 * t))
    pointer(tip, d, (.20, .42, .46), .72, (.55, .30, .18), gone=tb + .85)
    # cream return crate, already holding two cartons
    c = empty((7.5, -.74, 0))
    bake(c, loc=lambda t: (lerp(7.2, 2.05, 1 - (1 - clamp((t - tr + .75) / 1.05)) ** 2.2) , -.74, 0), rot=lambda t: (0, ring(t - tr - .28, .02, 3, 6), 0))
    Cr = mat("wood", (.84, .72, .52), .6, scale=4)
    for z in (.13, .35, .57):
        for y in (-.40, .40): box((1.10, .045, .17), (0, y, z), Cr, c, .012)
        for x in (-.55, .55): box((.045, .80, .17), (x, 0, z), Cr, c, .012)
    for x in (-.50, .50):
        for y in (-.355, .355):
            box((.08, .06, .68), (x, y, .35), Cr, c, .01)
            for z in (.13, .35, .57): cyl(.014, .02, (x, y * 1.2, z), BRASS(), c, (math.pi / 2, 0, 0), 8)
    box((1.06, .78, .04), (0, 0, .03), Cr, c, .005)
    for x in (-.24, .24):
        box((.42, .62, .62), (x, 0, .40), mat("paint", (.07, .27, .33), .5), c, .02)
        box((.43, .63, .16), (x, 0, .58), cream(), c, .005)
    arc = [(.20 * math.cos(a), -.43, .36 + .17 * math.sin(a)) for a in [math.radians(-60 + 24 * i) for i in range(11)]]
    tube(arc, .024, teal(), c, 10)
    prism([(-.07, 0), (.07, 0), (0, -.13)], .04, teal(), c, (-.20, -.43, .36), (0, -.1, 0), .006)
    three_lights((.35, 0, .55), 1.15, .9)
    area((-2.6, -3.6, 2.3), (1.6, .2, .5), 130, (1, .80, .55), 1.4)
    area((3.5, -4.5, 1.8), (5.0, .5, .6), 190, (.50, .76, 1), 1.8)
    area((11, -3.5, 2.2), (11, 1, .6), 210, (1, .74, .44), 1.8)
    dust((.6, -1.2, 1.1), (1.6, .7, .9), 30, size=.006)
    k = lambda t: smooth(tb - .1, D - .2, t)
    a = lambda t: smooth(0, tb + .4, t)
    camera(lambda t: vlerp(vlerp((-.10, -3.95, 1.25), (-.62, -3.30, 1.62), a(t)), (-3.75, -2.95, 1.92), k(t)),
           lambda t: vlerp(vlerp((.40, 0, .42), (.30, 0, .46), a(t)), (2.35, .45, .28), k(t)), 45, 4.0,
           lambda t: vlerp((.1, -.2, .6), (1.4, 0, .6), k(t)), shake=.005)


def shot_close(D, E):
    warm_world()
    kitchen()
    kitchen_light()
    ts, tc, tu = E["seat"], E["caught"], E["spinup"]

    def h(t):
        return lerp(.82, TR, smooth(-.15, ts - .38, t)) if t < ts - .38 else TR * (1 - smooth(ts - .38, ts + .04, t))
    u = lambda t: min(TR, h(t))
    s1, s2 = spinup(4, tc - .42, .25), spinup(13, tu, .85)
    ang = lambda t: s1(t) + s2(t)
    machine(u, ang, True, lambda t: smooth(ts, ts + .12, t))
    swirl(ang, lambda t: .12 * smooth(tc - .4, tc, t) + .88 * smooth(tu, tu + .9, t))
    drop_lid(h, caught=tc)
    # the hero, standing in the notch of the worktop
    e = empty((2.35, .90, -1.50))
    e.scale = (3, 3, 3)
    f = person((0, 0, 0), parent=e, yaw=-.65, **HERO)
    f.pose(L=(-.25, .22), R=(-1.2, .1))
    f.arm["R"].scale = (.001, .001, .001)
    bake(f.head, rot=lambda t: (.10 + .16 * smooth(.1, ts, t) + .02 * math.sin(3 * t), .05 * math.sin(1.7 * t), -.16 + .06 * smooth(ts, tc, t)))
    f.blink([.55, 1.62])
    f.brow(lambda t: (.022 * smooth(ts, ts + .25, t), -.06))
    dust((.6, -.6, 1.0), (1.2, .6, .9), 22, col=(1, .85, .6), size=.005)
    # the dive lands exactly on the first framing of the hook
    k = lambda t: smooth(.25, D, t)
    camera(lambda t: vlerp((.45, -7.75, 2.05), HOOKP, k(t)), lambda t: vlerp((1.18, .25, .72), HOOKT, k(t)), 45, 3.6,
           lambda t: vlerp((1.6, .1, 1.4), (1.15, -.08, 1.05), k(t)), shake=.003,
           kick=lambda t: (.008 * math.exp(-8 * (t - ts)) if t >= ts else 0) + .004 * smooth(tu, tu + .9, t))
