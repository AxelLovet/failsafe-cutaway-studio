"""Scenes of microwave-door-latch-switches, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
HALF = math.pi / 2
GREY, SAGE, INSIDE = (.66, .61, .51), (.27, .45, .42), (.07, .21, .23)
AMB = (1., .42, .07)
GRIP = (.331, -.098, -.692)            # figure root relative to the hand on the door handle
YAW = -1.15
CAM0, AIM0 = (.16, -2.50, .36), (-.18, .10, -.06)   # first frame of the film and last frame of the loop
HOOK_SHAPE = [(.20, -.11), (.20, .20), (-.50, .20), (-.66, .10), (-.68, -.05), (-.46, -.22), (-.38, -.22), (-.38, -.05), (.06, -.05), (.10, -.11)]
WIRE_A = [(-.37, .04, .0365), (-.50, .04, .0365), (-.50, .04, -.28), (-.55, .04, -.28)]
WIRE_B = [(-.75, .04, -.28), (-.80, .04, -.28), (-.80, .04, .10), (-.80, .08, .22)]
WIRE = WIRE_A[:3] + WIRE_B[1:]
THEMES = {
    "cream": dict(wall=(.72, .57, .36), tile=(.80, .69, .50), top=(.36, .17, .07), cab=(.20, .36, .35), sky=(.55, .78, 1.), glow=1.5),
    "blue": dict(wall=(.22, .45, .62), tile=(.50, .68, .76), top=(.48, .27, .12), cab=(.74, .64, .46), sky=(.42, .70, 1.), glow=1.9),
    "wood": dict(wall=(.40, .21, .09), tile=(.52, .30, .13), top=(.22, .10, .04), cab=(.30, .15, .06), sky=(1., .66, .34), glow=1.5),
    "petrol": dict(wall=(.035, .14, .17), tile=(.05, .20, .24), top=(.20, .11, .06), cab=(.04, .15, .18), sky=(.06, .15, .32), glow=1.2),
}
LIT = lambda: mat("emit", AMB, emit=5.)
HOT = lambda: mat("emit", (1., .72, .34), emit=11.)
BRONZE = lambda: mat("metal", (.50, .34, .16), .34)
SHELL = lambda: mat("paint", SAGE, .38)
CREAMY = lambda: mat("paint", GREY, .42)
LINER = lambda: mat("vinyl", (.045, .10, .12), .6)


# ------------------------------------------------------------------ small tools
def along(path, u):
    d = [math.dist(a, b) for a, b in zip(path, path[1:])]
    s = clamp(u) * sum(d)
    for a, b, l in zip(path, path[1:], d):
        if s <= l:
            return vlerp(a, b, s / max(l, 1e-6))
        s -= l
    return tuple(path[-1])


def gate(a, b=1e6):
    return lambda t: smooth(a, a + .06, t) * (1 - smooth(b, b + .06, t))


def glide(keys):
    """keys [(time, point), ...] -> smooth path through the points."""
    def at(t):
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                return vlerp(a[1], b[1], smooth(a[0], b[0], t))
        return tuple(keys[-1][1])
    return at


def circ(r, n=44):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def circuit(path, par, r=.014, on=None, off=None, dur=.35, n=24):
    """Bronze conductor; the amber skin runs along it from the first point, and leaves it the same way."""
    tube(path, r, BRONZE(), par, 12)
    if on is None:
        return
    for i in range(n):
        o = tube([along(path, i / n), along(path, (i + 1) / n)], r * 1.4, LIT(), par, 10)
        show_from(o, max(0, on + dur * i / n), 1e9 if off is None else off + dur * i / n)


def room_lights(k=1., e=1., key=(1, .90, .77), fill=(.60, .80, 1)):
    q = k * k * e
    area((-.6 * k, -3.9 * k, 2.3 * k), (0, .2 * k, 0), 190 * q, key, 1.5 * k)
    area((2.6 * k, -2.7 * k, 1.4 * k), (.1 * k, .2 * k, .1 * k), 85 * q, fill, 1.6 * k)
    area((.4 * k, 1.8 * k, 2.1 * k), (.1 * k, .2 * k, .4 * k), 75 * q, (1, .74, .46), .9 * k)
    area((-.2 * k, .8 * k, 2.0 * k), (0, 2.2 * k, .9 * k), 60 * q, key, 1.4 * k)


# ------------------------------------------------------------------ the micro switch
def switch(par, loc, k, p, backup=False, lit=None, turn=0., weld=None, flip=False):
    """Switch in section, plunger up. p(t)=1 pressed. Power type closes when pressed, backup type closes when released."""
    r = empty(loc, par, (0, turn, 0))
    r.scale = (-k if flip else k, k, k)
    H, B, S = SAFE() if backup else CREAMY(), BRASS(), STEEL()
    box((1.06, .40, .08), (0, .20, -.38), H, r, .025)
    for sg in (-1, 1):
        box((.08, .40, .82), (sg * .49, .20, 0), H, r, .025)
        box((.10, .30, .12), (sg * .56, .24, -.30), H, r, .02)
        cyl(.03, .32, (sg * .57, .22, -.30), S, r, (HALF, 0, 0), 14)
    box((.42, .40, .08), (-.32, .20, .38), H, r, .025)
    box((.46, .40, .08), (.30, .20, .38), H, r, .025)
    box((1.04, .05, .82), (0, .42, 0), LINER(), r, .01)
    for x in (-.105, .065):
        box((.03, .30, .14), (x, .19, .37), B, r, .006)
    for x, z in ((-.41, .29), (.41, -.29)):
        cyl(.05, .30, (x, .24, z), H, r, (HALF, 0, 0), 18)
        cyl(.034, .32, (x, .22, z), B, r, (HALF, 0, 0), 14)
        box((.05, .012, .010), (x, .057, z), DARK(), r, 0)
    for x in (-.22, .10):
        box((.025, .03, .62), (x, .385, 0), H, r, .005)
    pb = p if weld is None else (lambda t: 1. if t >= weld else p(t))
    phi = lambda t: lerp(-.15, .15, pb(t))
    rise = lambda t: -.34 * math.sin(phi(t))
    # moving blade on its pivot
    box((.07, .10, .50), (-.36, .24, -.30), B, r, .008)
    cyl(.052, .30, (-.36, .18, 0), DARK(), r, (HALF, 0, 0), 20)
    cyl(.026, .33, (-.36, .17, 0), B, r, (HALF, 0, 0), 14)
    piv = empty((-.36, .14, 0), r)
    bake(piv, rot=lambda t: (0, phi(t), 0))
    box((.70, .13, .032), (.34, 0, 0), B, piv, .006)
    cyl(.062, .09, (.64, 0, 0), S, piv, n=24)
    # fixed contact: below the blade (power) or above it (backup)
    if backup:
        cyl(.07, .05, (.28, .14, .166), S, r, n=24)
        post, size, place = box((.44, .11, .05), (.46, .14, .215), B, r, .006), (.45, .12, .06), (.46, .14, .215)
    else:
        cyl(.07, .05, (.28, .14, -.166), S, r, n=24)
        post, size, place = box((.07, .11, .37), (.28, .14, -.375), B, r, .006), (.08, .12, .37), (.28, .14, -.375)
    if lit:
        g = box((.56, .142, .044), (.31, 0, 0), LIT(), piv, 0)
        bake(g, scale=lambda t: (1, max(.01, lit(t)), max(.01, lit(t))))
        h = box(size, place, LIT(), r, 0)
        bake(h, scale=lambda t: (max(.01, lit(t)),) * 3)
    if weld is not None:
        bead = ball(.088, (.28, .14, -.142), S, r, n=20)
        halo = ball(.094, (.28, .14, -.142), HOT(), r, n=20)
        if weld > 0:
            bake(bead, scale=lambda t: (lambda v: (v, v, v * .85))(max(.01, smooth(weld, weld + .30, t))))
            bake(halo, scale=lambda t: (lambda v: (v, v, v * .85))(max(.01, smooth(weld - .02, weld + .12, t) * (1 - smooth(weld + .5, weld + 1.7, t)))))
        else:
            halo.scale = (.01, .01, .01)
    # return spring, plunger, outer lever with roller
    sp = spring(.07, .324, 5, S, .014, r, (-.02, .14, -.34))
    bake(sp, scale=lambda t: (1, 1, (rise(t) + .324) / .324))
    pl = box((.12, .16, .46), (-.02, .14, .25), H, r, .02)
    bake(pl, loc=lambda t: (-.02, .14, rise(t) + .246))
    box((.10, .22, .07), (-.44, .14, .43), H, r, .01)
    lv = empty((-.44, .14, .455), r)
    bake(lv, rot=lambda t: (0, -.238 * (1 - p(t)), 0))
    cyl(.04, .24, (0, 0, 0), B, lv, (HALF, 0, 0), 18)
    box((.86, .16, .036), (.43, 0, 0), H, lv, .008)
    for y in (-.075, .075):
        box((.12, .02, .09), (.86, y, .0), H, lv, .005)
    cyl(.055, .13, (.88, 0, 0), H, lv, (HALF, 0, 0), 24)
    cyl(.02, .20, (.88, 0, 0), B, lv, (HALF, 0, 0), 12)
    return r


# ------------------------------------------------------------------ the fuse
def fuse(par, loc, k, blow=None, hot=None):
    """Glass fuse, one unit long along X. blow: None = whole, 0 = already parted, else the moment it parts."""
    r = empty(loc, par)
    r.scale = (k, k, k)
    box((1.16, .06, .44), (0, .22, 0), SAFE(), r, .025)
    for sg in (-1, 1):
        cyl(.15, .24, (sg * .39, 0, 0), SAFE(), r, (0, HALF, 0), 32)
        cyl(.162, .05, (sg * .30, 0, 0), BRASS(), r, (0, HALF, 0), 32)
        cyl(.162, .04, (sg * .46, 0, 0), BRASS(), r, (0, HALF, 0), 32)
        cyl(.05, .05, (sg * .53, 0, 0), BRASS(), r, (0, HALF, 0), 18)
        box((.10, .16, .20), (sg * .39, .14, 0), BRASS(), r, .01)
        cyl(.03, .05, (sg * .52, .185, .16), STEEL(), r, (HALF, 0, 0), 12)
        cyl(.03, .05, (sg * .52, .185, -.16), STEEL(), r, (HALF, 0, 0), 12)
    cyl(.125, .58, (0, 0, 0), glassy((.80, .92, .95), .20), r, (0, HALF, 0), 32)
    thread = [(-.30, 0, 0), (-.12, 0, .05), (.12, 0, -.05), (.30, 0, 0)]
    if blow is None or blow > 0:
        w = tube(thread, .020, BRASS(), r, 10)
        if blow:
            show_from(w, 0, blow)
        if hot is not None:
            show_from(tube(thread, .030, HOT(), r, 10), hot, 1e9 if blow is None else blow)
    if blow is not None:
        for sg in (-1, 1):
            parts = [tube([(sg * .30, 0, 0), (sg * .19, 0, .035), (sg * .115, -.01, -.055)], .020, DARK(), r, 10), ball(.036, (sg * .11, -.01, -.06), DARK(), r, n=14)]
            for o in parts:
                if blow > 0:
                    show_from(o, blow)
    return r


# ------------------------------------------------------------------ the oven (room units, hook slot at the origin)
def pull(th):
    """Travel of the door hook, in macro units, for a door angle."""
    return 3.82 * math.sin(th)


def pressed(th):
    return lambda t: clamp(1 - pull(th(t)) / .166)


def door(par, th):
    d = empty((0, 1, 0), par)
    bake(d, rot=lambda t: (0, 0, th(t)))
    box((.05, 1.0, 1.01), (.065, -.50, -.105), SHELL(), d, .012)
    box((.056, .64, .62), (.065, -.46, -.10), mat("vinyl", (.02, .05, .06), .2), d, .01)
    for z in (-.43, .23):
        box((.062, .70, .03), (.065, -.46, z), BRASS(), d, .006)
    for y in (-.80, -.12):
        box((.062, .03, .68), (.065, y, -.10), BRASS(), d, .006)
    box((.030, .008, .95), (.065, -1.002, -.105), CREAMY(), d, .003)
    for z in (-.55, -.24, .16, .34):
        cyl(.010, .012, (.065, -1.006, z), BRASS(), d, (HALF, 0, 0), 12)
    cyl(.017, .46, (.14, -.98, 0), STEEL(), d, n=24)
    for z in (-.19, .19):
        box((.055, .03, .03), (.114, -.98, z), BRASS(), d, .006)
        ball(.021, (.14, -.98, z * 1.22), BRASS(), d, n=14)
    lift = lambda t: (lambda s: .115 * smooth(.16, .34, s) * (1 - smooth(.80, .95, s)))(pull(th(t)))
    for z in (0, -.42):
        j = empty((0, -1, z), d)
        j.scale = (.25, .25, .25)
        box((.04, .36, .58), (.145, .20, .04), STEEL(), j, .012)
        for q in (-.18, .27):
            cyl(.035, .05, (.12, .10, q), BRASS(), j, (0, HALF, 0), 16)
        h = empty((0, .18, 0), j)
        bake(h, loc=lambda t: (0, .18, lift(t)))
        prism(HOOK_SHAPE, .22, SAFE(), h, bevel=.028)
        box((.46, .03, .045), (-.14, -.112, .115), SAFE(), h, .012)
        for x, q in ((-.47, .02), (.04, .06)):
            cyl(.048, .235, (x, 0, q), BRASS(), h, (HALF, 0, 0), 22)
            cyl(.022, .245, (x, 0, q), DARK(), h, (HALF, 0, 0), 14)
    return d


def source(par, loc, on):
    """Blocky microwave source: finned body, two magnets, brass antenna."""
    r = empty(loc, par)
    box((.32, .24, .28), (0, 0, 0), STEEL(), r, .012)
    for i in range(6):
        box((.42, .27, .012), (0, 0, -.12 + i * .048), STEEL(), r, .003)
        if i < 5:
            g = box((.36, .262, .024), (0, 0, -.096 + i * .048), LIT(), r, 0)
            bake(g, scale=lambda t, i=i: (lambda v: (max(.01, v), max(.01, v), 1))(on(t) * (1 + .02 * math.sin(t * 17 + i))))
    for z in (-.165, .165):
        cyl(.12, .05, (0, 0, z), DARK(), r, n=32)
        box((.40, .22, .016), (0, 0, z * 1.16), BRASS(), r, .004)
    lathe([(.05, 0), (.05, .05), (.036, .06), (.036, .11), (.02, .13), (.001, .135)], BRASS(), r, (0, 0, .195), n=24)
    for sx in (-1, 1):
        cyl(.012, .40, (sx * .185, -.10, 0), BRASS(), r, n=10)
    return r


def oven(par, th, lit=lambda t: 0., src=lambda t: 0., on=None, off=None, flap=None, blown=False, backup=False, weld=None, stop=0., dur=.42):
    S, T, B = SHELL(), mat("paint", INSIDE, .5), BRASS()
    for z in (-.625, .705):
        box((1.08, 1.0, .03), (-.515, .50, z), S, par, .006)
        box((1.07, .012, .022), (-.515, -.004, z), B, par, .003)
    box((.03, 1.0, 1.36), (-1.04, .50, .04), S, par, .006)
    box((.022, .012, 1.34), (-1.04, -.004, .04), B, par, .003)
    box((1.02, .03, 1.31), (-.515, .42, .04), T, par, 0)
    for x in (-.98, -.60, -.13):
        box((.022, .03, 1.28), (x, .395, .04), T, par, .006)
    for i in range(8):
        ball(.011, (-.93 + i * .115, .402, .655), B, par, n=10)
        ball(.011, (-.93 + i * .115, .402, -.585), B, par, n=10)
    for x in (-.95, -.12):
        for y in (.1, .9):
            cyl(.045, .05, (x, y, -.665), DARK(), par, n=20)
    # front frame, cut at the two hook slots
    for a, b in ((-.64, -.4525), (-.335, -.0325), (.085, .72)):
        box((.025, 1.0, b - a), (.0125, .50, (a + b) / 2), S, par, .004)
        box((.022, .012, b - a - .006), (.0125, -.004, (a + b) / 2), B, par, .003)
    for z in (.0262, -.3938):
        box((.025, .88, .12), (.0125, .56, z), S, par, 0)
    # control strip above the door
    box((.045, 1.0, .26), (.047, .50, .55), CREAMY(), par, .012)
    knob = cyl(.055, .05, (.09, .25, .50), CREAMY(), par, (0, HALF, 0), 28)
    cyl(.066, .012, (.074, .25, .50), B, par, (0, HALF, 0), 28)
    cyl(.07, .06, (.09, .72, .54), B, par, (0, HALF, 0), 28)
    box((.012, .20, .09), (.072, .47, .58), mat("vinyl", (.02, .05, .06), .15), par, .003)
    door(par, th)
    p = pressed(th)
    switch(par, (-.272, .01, .0925), .2, p, lit=lit, turn=HALF, weld=weld)
    box((.03, .10, .30), (-.36, .36, .0925), STEEL(), par, .004)
    if backup:
        switch(par, (-.272, .01, -.3275), .2, p, backup=True, turn=HALF)
    source(par, (-.80, .20, .36), src)
    tube([(-.37, .05, .1645), (-.43, .05, .1645), (-.43, .05, .60), (-1.03, .05, .60)], .011, BRONZE(), par, 10)
    if blown:
        circuit(WIRE_A, par, .014, on, off, dur, 12)
        circuit(WIRE_B, par, .014)
        fuse(par, (-.65, .04, -.28), .2, 0)
    else:
        circuit(WIRE, par, .014, on, off, dur, 30)
    for x, z in ((-.50, -.12), (-.80, -.10), (-.43, .40)):
        box((.05, .36, .02), (x, .23, z), CREAMY(), par, .004)
    # transformer, capacitor, control board, fan
    for i in range(7):
        box((.034, .20, .22), (-.92 + i * .040, .24, -.49), DARK() if i % 2 else STEEL(), par, .003)
    for z in (-.55, -.43):
        cyl(.075, .10, (-.80, .12, z), BRONZE(), par, n=28)
    cyl(.065, .22, (-.40, .29, -.545), STEEL(), par, (0, HALF, 0), 28)
    for z in (-.02, .02):
        cyl(.010, .05, (-.525, .29, -.545 + z), B, par, (0, HALF, 0), 10)
    box((.24, .02, .22), (-.20, .37, .52), mat("paint", (.10, .32, .22), .5), par, .004)
    for i in range(6):
        cyl(.014, .05, (-.29 + (i % 3) * .085, .345, .47 + (i // 3) * .09), (B, STEEL())[i % 2], par, (HALF, 0, 0), 12)
    plate(circ(.15), circ(.125), .05, STEEL(), par, (-.53, .36, .36), .004)
    fan = empty((-.53, .355, .36), par)
    bake(fan, rot=lambda t: (0, 10 * min(t, stop) + 3 * (1 - math.exp(-2.5 * max(0, t - stop))), 0))
    cyl(.03, .04, (0, 0, 0), B, fan, (HALF, 0, 0), 18)
    for i in range(5):
        a = i * 2 * math.pi / 5
        box((.085, .010, .05), (.07 * math.cos(a), 0, -.07 * math.sin(a)), CREAMY(), fan, .003, (.35, a, 0))
    if flap:                                     # the outer wall, hinged like the front of a doll's house
        f = empty((-1.055, -.012, .04), par)
        bake(f, rot=lambda t: (0, 0, flap(t)))
        box((1.06, .025, 1.36), (.53, -.014, 0), S, f, .008)
        box((.98, .012, 1.28), (.53, .003, 0), CREAMY(), f, .004)
        for i in range(7):
            box((.34, .014, .022), (.40, -.030, .10 + i * .055), DARK(), f, .003)
        for x in (.05, 1.01):
            for z in (-.62, .62):
                cyl(.018, .02, (x, -.030, z), B, f, (HALF, 0, 0), 14)
        for z in (-.45, .45):
            cyl(.020, .16, (0, 0, z), B, f, n=16)
    return knob


# ------------------------------------------------------------------ kitchen (room units)
def kitchen(par, theme):
    c = THEMES[theme]
    top, cab, wall = mat("wood", c["top"], .5, scale=3), mat("paint", c["cab"], .5), mat("concrete", c["wall"], .85, scale=2)
    tile, wood = mat("paint", c["tile"], .45), mat("wood", (.40, .20, .08), .5, scale=4)
    box((8, 3.5, .10), (0, .60, -.742), top, par, .02)
    box((8, .06, 2.6), (0, -1.06, -2.08), cab, par, 0)
    for i in range(5):
        x = -1.9 + i * .92
        box((.84, .05, .40), (x, -1.10, -1.06), cab, par, .02)
        box((.84, .05, 1.3), (x, -1.10, -1.96), cab, par, .02)
        ball(.035, (x, -1.16, -1.06), BRASS(), par, n=16)
        cyl(.014, .22, (x + .30, -1.16, -1.55), BRASS(), par, n=12)
    box((9, .10, 6.4), (0, 2.30, 1.5), wall, par, 0)
    for j in range(5):
        for i in range(10):
            box((.40, .03, .27), (-1.98 + i * .43 + (j % 2) * .2, 2.235, -.52 + j * .30), tile, par, .012)
    # window with sky or street light
    box((1.26, .02, 1.14), (.92, 2.235, 1.62), mat("emit", c["sky"], emit=c["glow"]), par, 0)
    for z in (1.02, 2.22):
        box((1.44, .12, .09), (.92, 2.20, z), wood, par, .01)
    for x in (.25, .92, 1.59):
        box((.08 if x != .92 else .045, .11, 1.2), (x, 2.20, 1.62), wood, par, .01)
    box((1.3, .08, .04), (.92, 2.20, 1.66), wood, par, .006)
    if theme == "petrol":
        ball(.10, (1.24, 2.19, 1.92), mat("emit", (1, .66, .28), emit=7.), par, n=18)
        box((.03, .02, .85), (1.24, 2.215, 1.45), DARK(), par, 0)
        for x, h in ((.42, .5), (.62, .72), (.80, .42)):
            box((.19, .012, h), (x, 2.218, 1.06 + h / 2), mat("emit", (.02, .05, .09), emit=1.), par, 0)
    else:
        for x, z, r in ((.52, 1.95, .10), (.64, 1.98, .13), (.78, 1.94, .09), (1.25, 1.42, .09), (1.36, 1.45, .12)):
            ball(r, (x, 2.215, z), mat("emit", (1, .94, .86), emit=1.6), par, (1.3, .06, .7), n=16)
    lathe([(.001, 0), (.08, 0), (.11, .15), (.095, .15), (.001, .14)], CREAMY(), par, (.52, 2.05, 1.065), n=24)
    for i in range(7):
        a = i * .9
        ball(.06, (.52 + .09 * math.cos(a), 2.05 + .05 * math.sin(a), 1.28 + .035 * (i % 3)), mat("vinyl", (.12, .34, .14), .5), par, (.6, .5, 1.5), (0, .5 * math.cos(a), 0), 12)
    # shelf, jars, rail with pans
    box((1.42, .30, .05), (-.80, 2.08, 1.55), wood, par, .01)
    for x in (-1.36, -.24):
        box((.04, .22, .16), (x, 2.12, 1.45), BRASS(), par, .006)
    fills = ((.78, .55, .22), (.85, .76, .58), (.30, .18, .09), (.52, .60, .32))
    for i in range(4):
        x = -1.34 + i * .27
        lathe([(.001, .02), (.085, .02), (.085, .13 + .03 * (i % 2)), (.001, .14 + .03 * (i % 2))], mat("vinyl", fills[i], .8), par, (x, 2.06, 1.575), n=20)
        lathe([(.095, 0), (.10, .02), (.10, .22), (.075, .25)], glassy((.75, .90, .92), .22), par, (x, 2.06, 1.575), n=20)
        cyl(.08, .04, (x, 2.06, 1.845), wood, par, n=20)
    for x in (-.30, -.17):
        lathe([(.05, 0), (.065, .02), (.07, .15), (.06, .15), (.05, .03)], CREAMY(), par, (x, 2.05, 1.575), n=20)
    cyl(.012, 1.3, (-.80, 2.02, 1.32), BRASS(), par, (0, HALF, 0), 12)
    for x, r in ((-1.22, .17), (-.80, .13), (-.44, .15)):
        disc(r, .05, BRONZE(), par, (x, 2.03, .98), 32)
        box((.035, .02, .34), (x, 2.03, 1.17 + .01), DARK(), par, .005)
    # upper cupboards
    box((8, .5, .9), (0, 2.02, 2.86), cab, par, .02)
    for i in range(5):
        box((.80, .04, .74), (-1.8 + i * .88, 1.76, 2.86), cab, par, .02)
        ball(.028, (-1.5 + i * .88, 1.72, 2.58), BRASS(), par, n=12)
    # things standing on the worktop behind the oven
    lathe([(.001, 0), (.15, 0), (.17, .03), (.14, .30), (.10, .36), (.001, .38)], CREAMY(), par, (1.38, 1.55, -.692), n=28)
    ball(.03, (1.38, 1.55, -.29), BRASS(), par, n=12)
    box((.34, .05, .52), (-1.42, 1.75, -.43), wood, par, .03, (-.12, 0, 0))


def hero(par, th, right=lambda t: (-.10, .22), brow=lambda t: (0, 0), look=lambda t: (0, 0, 0), blinks=(1.3, 3.1)):
    """The hero with the left hand on the door handle, stepping back as the door swings."""
    def place(t):
        a = th(t)
        return (.14 * math.cos(a) + .98 * math.sin(a) + GRIP[0], 1 + .14 * math.sin(a) - .98 * math.cos(a) + GRIP[1], GRIP[2])
    f = person(place(0), parent=par, yaw=YAW, **HERO)
    bake(f.root, loc=place)
    f.arms(lambda t: {"L": (-.90, 0), "R": right(t)})
    bake(f.head, rot=look)
    f.brow(brow)
    f.blink(list(blinks))
    return f


def big_room(theme, th, **k):
    """Kitchen and oven enlarged four times, so that the door hook at the origin is about one unit long."""
    r = empty((0, 0, 0))
    r.scale = (4, 4, 4)
    kitchen(r, theme)
    oven(r, th, **k)
    room_lights(4.)
    three_lights((-.2, .1, 0), .28, .9)
    return r


# ------------------------------------------------------------------ bench demonstration: one door, one bar, two switches
def pair(par, s, lit1, lit2, weld=None, dock=lambda t: 0.):
    """s(t) = travel of the door bar to the left; dock(t) = distance of the backup switch from its place."""
    p1 = lambda t: 1 - smooth(.08, .30, s(t))
    p2 = lambda t: p1(t) * (1 - smooth(.08, .30, dock(t)))
    switch(par, (-.55, 0, 0), 1., p1, lit=lit1, weld=weld, flip=True)
    b = switch(par, (.78, 0, 0), 1., p2, backup=True, lit=lit2, flip=True)
    bake(b, loc=lambda t: (.78 + dock(t), 0, 0))
    bar = empty((0, 0, 0), par)
    bake(bar, loc=lambda t: (-s(t), 0, 0))
    box((2.14, .16, .17), (-.35, .14, .84), SAFE(), bar, .03)
    box((1.9, .03, .04), (-.35, .055, .86), SAFE(), bar, .01)
    for x in (-.99, .34):
        prism([(-.09, .515), (.09, .515), (.20, .77), (-.20, .77)], .16, SAFE(), bar, (x, .14, 0), bevel=.02)
        cyl(.045, .19, (x, .14, .84), BRASS(), bar, (HALF, 0, 0), 20)
    for x in (-.55, .06):
        cyl(.055, .22, (x, .16, .985), STEEL(), par, (HALF, 0, 0), 24)
        cyl(.024, .40, (x, .28, .985), BRASS(), par, (HALF, 0, 0), 14)
        box((.10, .05, .20), (x, .43, 1.02), BRASS(), par, .01)
    # oven front with its slot, and the toy door
    for a, c in ((-1.30, .46), (.96, 1.42)):
        box((.08, .90, c - a), (-1.24, .45, (a + c) / 2), CREAMY(), par, .01)
        box((.072, .012, c - a - .02), (-1.24, -.004, (a + c) / 2), BRASS(), par, .003)
    box((.08, .55, .52), (-1.24, .64, .71), CREAMY(), par, 0)
    d = empty((-1.30, 1.6, 0), par)
    bake(d, rot=lambda t: (0, 0, -math.asin(clamp(s(t) / 1.6))))
    box((.12, 1.6, 2.72), (-.08, -.80, .06), SHELL(), d, .03)
    box((.13, 1.0, 1.5), (-.08, -.75, .06), mat("vinyl", (.02, .05, .06), .2), d, .02)
    for z in (-.72, .84):
        box((.14, 1.1, .05), (-.08, -.75, z), BRASS(), d, .01)
    for z in (-1.1, -.4, .3, 1.2):
        cyl(.028, .03, (-.08, -1.605, z), BRASS(), d, (HALF, 0, 0), 14)
    cyl(.045, 1.0, (-.27, -1.52, .05), STEEL(), d, n=24)
    for z in (-.36, .46):
        box((.16, .07, .07), (-.20, -1.52, z), BRASS(), d, .01)


def bulb(par, loc, r, on):
    """Hanging demonstration lamp."""
    x, y, z = loc
    cyl(r * .52, r * .5, (x, y, z), BRASS(), par, n=28)
    for i in range(3):
        cyl(r * .58, r * .07, (x, y, z - r * .14 + i * r * .15), BRASS(), par, n=28)
    cyl(r * .62, r * .14, (x, y, z + r * .30), mat("vinyl", (.05, .10, .11), .4), par, n=28)
    lathe([(r * .42, 0), (r * .50, -r * .25), (r * .95, -r * .9), (r, -r * 1.3), (r * .85, -r * 1.8), (r * .45, -r * 2.15), (.001, -r * 2.25)], glassy((1, .90, .72), .24), par, (x, y, z - r * .2), n=36)
    c = (x, y, z - r * 1.35)
    tube([(x - r * .2, y, z - r * .2), (x - r * .3, y, c[2]), (x, y, c[2] + r * .3), (x + r * .3, y, c[2]), (x + r * .2, y, z - r * .2)], r * .045, BRONZE(), par, 8)
    g = ball(r * .55, c, mat("emit", AMB, emit=6.), par, n=24)
    bake(g, scale=lambda t: (max(.01, on(t)) * (1 + .03 * math.sin(t * 15)),) * 3)
    l = point((x, y - r * 1.6, c[2]), 0, (1, .55, .18), .15, par)
    bake_energy(l, lambda t: 26 * on(t))


# ================================================================== SHOTS
def shot_hook(D, E):
    a, b = E["release"], E["dark"]
    world((.30, .24, .17), .7, (.42, .50, .54))
    # the hook travels during the whole shot: off the lever at 'release', nose completely out of the slot near the end
    s = lambda t: .17 * clamp(t / a) + .36 * smooth(a - .12, b + .25, t) + .40 * smooth(b - .20, D - .42, t) + .06 * smooth(D - .7, D + .2, t)
    th = lambda t: math.asin(clamp(s(t) / 3.82))

    def glow(t):
        # full light while the lever is held, cut as the hook leaves it, a faint afterglow gone at 'dark'
        if t < a:
            return 1.
        return .22 * (1 - smooth(a, b, t)) + .78 * (1 - smooth(a, a + .10, t))
    r = big_room("cream", th, lit=lambda t: 1. if t < a else 0., on=-1., off=a, dur=.12, blown=True, backup=True)
    mesh_window(r, th)
    handle_hand(r, th)
    l = point((-.92, -.22, -.12), 0, (1, .46, .10), .16)
    bake_energy(l, lambda t: 30 * glow(t))
    m = point((-1.25, .95, .2), 0, (1, .42, .08), .25)
    bake_energy(m, lambda t: 62 * glow(t))
    # light on the outside of the door, the handle and the hand
    area((1.9, -3.2, 1.9), (.5, .7, -.1), 34, (1, .92, .82), .9)
    sparks((-1.12, -.02, .14), a, a + .34, 34, (1, .55, .16), (1., -.5, .5), 1.7, .5, 3, size=.008)
    sparks((-.02, .05, -.12), a + .12, a + .40, 14, (1, .62, .25), (.7, -.7, .7), 1.2, .4, 8, size=.006)
    dust((-.2, -.5, .1), (.9, .4, .9), 26, 2, size=.005)
    # seen from the door side: lever and switch at the left, hook in the middle, handle, hand and window at the right
    camera(glide([(0, (1.20, -2.45, .42)), (b + .10, (1.16, -3.25, .44)), (D + .1, (.98, -3.65, .48))]),
           glide([(0, (.04, .10, -.22)), (b + .10, (.16, .10, -.22)), (D + .1, (.64, .10, -.22))]), 36, 8.0,
           glide([(0, (-.1, .06, .02)), (b + .10, (.20, .08, .04)), (D, (.75, .12, .04))]), shake=.003,
           kick=lambda t: .012 * math.exp(-7 * (t - a)) if t >= a else 0.)


def shot_hooks(D, E):
    a, c = E["press"], E["cut"]
    world((.22, .32, .40), .8, (.45, .62, .75))
    r = empty((0, 0, 0))
    kitchen(r, "blue")
    th = lambda t: .15 * (1 - smooth(.35, a, t)) + .37 * smooth(c - .28, D - .02, t)
    live, src = gate(a, c), gate(a + .42, c + .36)
    oven(r, th, lit=live, src=src, on=a, off=c, dur=.42, stop=c, flap=lambda t: -.22 - 1.72 * smooth(-.15, .85, t))
    hero(r, th, right=lambda t: (-.15 - .55 * smooth(c - .3, c + .2, t), .25 + .35 * smooth(c - .3, c + .3, t) + .04 * math.sin(t * 4)),
         brow=lambda t: (.03 * smooth(a, a + .3, t) * (1 - smooth(c - .1, c + .1, t)) + .045 * smooth(c, c + .2, t), 0),
         look=lambda t: (.05, 0, .10 * math.sin(t * 1.4) - .30 * smooth(a + .4, a + .9, t) * (1 - smooth(c - .5, c, t))), blinks=(.7, 2.3, 3.9))
    flow(WIRE, live, HOT(), 9, .62, .027, seed=2, parent=r)
    l = point((-.80, -.22, .34), 0, (1, .48, .12), .12)
    bake_energy(l, lambda t: 9 * src(t) * (1 + .12 * math.sin(t * 11)))
    m = point((-.52, -.16, -.16), 0, (1, .48, .12), .10)
    bake_energy(m, lambda t: 4.5 * live(t))
    # foreground: wooden spoon jar and a folded cloth at the edge of the worktop
    lathe([(.001, 0), (.10, 0), (.12, .04), (.12, .22), (.105, .22), (.10, .05)], CREAMY(), None, (.98, -.92, -.692), n=28)
    for x, k in ((-.03, -.12), (.03, .10), (.0, .02)):
        capsule(.035, .010, .30, (.98 + x + k, -.92, -.27), mat("wood", (.50, .28, .12), .5), None, (0, k * 2, 0), 12)
    box((.34, .24, .035), (-.82, -.88, -.674), mat("vinyl", (.82, .74, .58), .9), None, .015)
    box((.33, .23, .035), (-.81, -.88, -.640), mat("vinyl", (.20, .42, .50), .9), None, .015)
    room_lights(1., 1.05)
    area((1.0, 1.9, 1.9), (.4, -.2, -.4), 45, (.55, .78, 1), .9)
    dust((0, -.8, .4), (1.2, .7, 1.), 30, 4, size=.006)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.50, -5.10, .62), (.38, -4.85, .40), k(t)), lambda t: vlerp((.02, .10, -.02), (.08, .10, .04), k(t)), 45, 5.6,
           lambda t: (-.2, 0, .1), shake=.004)


def shot_stuck(D, E):
    w, q = E["weld"], E["leak"]
    world((.30, .18, .09), .7, (.50, .32, .18))
    o0 = w + .72
    # the door closes, opens a hand's width, then swings wide while the contacts stay joined
    s = lambda t: .16 * (1 - smooth(.12, w, t)) + .92 * smooth(o0, q - .30, t) + 1.95 * smooth(q - .35, D - .35, t) + .12 * smooth(q, D + .4, t)
    th = lambda t: s(t) / 3.82
    src = gate(w + .4)
    r = big_room("wood", th, lit=gate(w), src=src, on=w, dur=.40, weld=w, stop=99.)
    cooking_space(r)
    mesh_window(r, th)
    hero(r, th, brow=lambda t: (.03 * smooth(o0, q, t), -.35 * smooth(o0, q, t)), look=lambda t: (.12, 0, -.1))
    flow([tuple(4 * v for v in p) for p in WIRE], gate(w + .1), HOT(), 9, .55, .085, seed=5)
    c = (-1.205, .02, .146)
    sparks(c, w - .05, w + .34, 46, (1, .60, .20), (.15, -.8, .5), 1.3, .55, 5, size=.0055)
    # once the flash has cooled the fused bead keeps glowing amber
    bead = ball(.084, (-1.202, .150, .146), mat("emit", (1., .36, .04), emit=2.6), None, n=24)
    bake(bead, scale=lambda t: (max(.001, smooth(w + .45, w + .95, t)) * (1 + .05 * math.sin(t * 9)),) * 3)
    l = point((-1.18, -.24, .14), 0, (1, .54, .18), .05)
    bake_energy(l, lambda t: 2.2 * smooth(w - .05, w, t) + 3.5 * smooth(w + .4, w + 1., t) * (1 + .15 * math.sin(t * 9)) + 26 * math.exp(-6 * abs(t - w)))
    back = point((-1.5, .9, -.1), 0, (1, .44, .10), .3)
    bake_energy(back, lambda t: 6 + 20 * smooth(w, w + .3, t))
    # the source glows and hums as long as the welded switch feeds it
    sl = point((-3.2, -.75, 1.4), 0, (1, .48, .12), .3)
    bake_energy(sl, lambda t: 48 * src(t) * (1 + .12 * math.sin(t * 11)))
    # the microwaves: from the source, across the cooking space, out of the open doorway
    front = leak_waves(q)
    leak = point((-3., -.45, 1.), 0, (1, .46, .10), .3)
    bake(leak, loc=front)
    bake_energy(leak, lambda t: 26 * smooth(q - 1., q + .1, t) * (1 + .18 * math.sin(t * 13)))
    dust((-.4, -.6, .1), (1.2, .4, .9), 24, 6, size=.005)
    dust((-1., -3.5, .2), (2.6, 1.5, 3.), 22, 16, size=.018)
    # macro on the contacts, then back until source (left), switch and doorway (right) are in one picture
    camera(glide([(0, (-1.42, -1.32, .40)), (o0, (-1.24, -1.18, .22)), (o0 + 1.20, (-.35, -12.30, 1.30)), (D + .1, (.10, -12.70, .85))]),
           glide([(0, (-1.13, .15, .10)), (o0, (-1.17, .15, .08)), (o0 + 1.20, (-1.12, .20, -.42)), (D + .1, (-1.02, .20, -.46))]), 45, 6.3,
           glide([(0, (-1.15, .08, .12)), (o0, (-1.18, .08, .12)), (o0 + 1.20, (-1.1, .20, .10)), (D, (-1.0, .30, .0))]), shake=.004,
           kick=lambda t: .010 * math.exp(-8 * (t - w)) if t >= w else 0.)


def shot_backwards(D, E):
    v, f = E["reveal"], E["flip"]
    world((.34, .28, .18), .75, (.55, .50, .40))
    stage((.34, .17, .07), (.70, .56, .34), 2.6, -1.75, "wood", 14, 11)
    WD, SH = mat("wood", (.30, .145, .055), .5, scale=4), mat("wood", (.46, .25, .10), .5, scale=4)
    # ajar at the start, shut while the backup is fitted, a small tug, then wide open on the flip
    th = lambda t: .50 * (1 - smooth(.05, .75, t)) + .05 * smooth(f - .95, f - .75, t) * (1 - smooth(f - .70, f - .50, t)) + .96 * smooth(f - .30, f + .42, t)
    on1, on2 = gate(.68, f + .02), gate(f + .14)
    # 'adds a backup switch': a hand pushes the red switch from the foreground into the empty place beside the cream one
    t0, t1 = v - 1.70, v - .85
    dock = lambda t: 1 - smooth(t0, t1, t) + .05 * math.sin(t * 3.) * (1 - smooth(t0 - .3, t0, t))
    away = (.10, -1.35, -.15)
    swing_pair(None, th, on1, on2, dock=dock, away=away)
    go = lambda t: smooth(t1 + .12, t1 + .95, t)
    K = 3.2
    holder = empty((0, 0, 0))
    holder.scale = (K, K, K)
    bake(holder, loc=lambda t: (.78 + .72 + .327 * K + away[0] * dock(t) + 2.8 * go(t),
                                .20 + .225 * K + away[1] * dock(t) - .25 * go(t),
                                -.05 - .8266 * K + away[2] * dock(t)))
    helper = person((0, 0, 0), parent=holder, yaw=-HALF, **HERO)
    helper.arms(lambda t: {"L": (-.10, .20), "R": (-1.35, 0)})
    helper.blink([.6, 1.7])
    # a small lamp shows the gaping red contacts on 'backwards'
    gap = point((.50, -.35, .12), 0, (1, .86, .66), .08)
    bake_energy(gap, lambda t: 9 * smooth(t1, v, t) * (1 - smooth(v + .9, v + 1.6, t)))
    # mounting board on its feet
    box((2.72, .07, 2.45), (.24, .50, .08), mat("paint", (.24, .40, .40), .5), None, .03)
    for x in (-.95, 1.42):
        box((.14, .60, .16), (x, .62, -1.66), WD, None, .02)
        box((.12, .10, .62), (x, .56, -1.38), WD, None, .02)
        for z in (-1.0, 1.16):
            cyl(.045, .05, (x, .45, z), BRASS(), None, (HALF, 0, 0), 20)
    for z in (-.44, -.50):
        cyl(.016, 2.5, (.24, .44, z - .01), STEEL(), None, (0, HALF, 0), 12)
    # lamps and leads
    for x in (-.55, .78):
        box((.30, .22, .10), (x, .36, -.70), BRASS(), None, .015)
    bulb(None, (-.55, .20, -.78), .23, on1)
    bulb(None, (.78, .20, -.78), .23, on2)
    p1 = [(-.83, .14, -.50), (-.83, .14, -.64), (-.60, .16, -.64), (-.60, .18, -.72)]
    p2 = [(-.19, .22, -.50), (-.19, .22, -.64), (-.50, .20, -.64), (-.50, .20, -.72)]
    p3 = [(.10, .14, .215), (.10, .14, -.64), (.73, .16, -.64), (.73, .18, -.72)]
    p4 = [(1.14, .24, -.50), (1.14, .24, -.64), (.83, .22, -.64), (.83, .20, -.72)]
    for p in (p1, p2):
        circuit(p, None, .024, .70, f + .02, .12, 10)
    for p in (p3, p4):
        circuit(p, None, .024, f + .12, None, .20, 14)
    flow(p1[::-1], on1, HOT(), 4, 1.1, .042, seed=1)
    flow(p2, on1, HOT(), 4, 1.1, .042, seed=2)
    flow(p3, on2, HOT(), 7, 1.0, .042, seed=3)
    sparks((-.83, .05, -.12), f + .0, f + .16, 16, (1, .6, .2), (0, -1, .4), 1.1, .5, 4, size=.007)
    sparks((.50, .05, .15), f + .12, f + .26, 16, (1, .6, .2), (0, -1, .4), 1.1, .5, 9, size=.007)
    # patent workshop: blank blueprints, shelves with paper rolls, jars and boxes, window
    for x, z, w, h, a in ((-1.05, 1.95, .95, .68, .03), (.10, 2.10, .80, .95, -.04)):
        box((w, .02, h), (x, 2.48, z), mat("paint", (.10, .28, .52), .7), None, 0, (0, a, 0))
        plate(rrect(w * .55, h * .5, .06), rrect(w * .55 - .035, h * .5 - .035, .045), .01, mat("vinyl", (.75, .85, .92), .8), None, (x, 2.46, z), 0)
        disc(.09, .012, mat("vinyl", (.75, .85, .92), .8), None, (x + w * .12, 2.455, z), 28)
        for sx in (-1, 1):
            ball(.028, (x + sx * w * .44, 2.455, z + h * .43), BRASS(), None, n=12)
    box((1.05, .03, 1.5), (1.45, 2.485, 1.95), mat("emit", (.52, .76, 1.), emit=1.7), None, 0)
    for x in (.90, 1.45, 2.0):
        box((.07, .10, 1.6), (x, 2.45, 1.95), WD, None, .01)
    for z in (1.18, 1.95, 2.74):
        box((1.18, .10, .07), (1.45, 2.45, z), WD, None, .01)
    box((5.6, .42, .07), (-.5, 2.28, 1.08), SH, None, .012)
    for i in range(7):
        cyl(.055, .50, (-1.9 + i * .125, 2.22, 1.17 + .09 * (i % 2)), mat("vinyl", (.86, .78, .60), .8), None, (HALF, 0, 0), 18)
    for i in range(3):
        lathe([(.10, 0), (.115, .03), (.115, .25), (.08, .30)], glassy((.72, .90, .88), .25), None, (-.35 + i * .33, 2.22, 1.115), n=22)
        cyl(.095, .12, (-.35 + i * .33, 2.22, 1.19), (BRASS(), STEEL(), BRONZE())[i], None, n=20)
    # tool board at the left, seen above the door
    box((1.15, .05, 1.05), (-2.40, 2.47, 2.05), SH, None, .02)
    for i in range(4):
        x = -2.80 + i * .27
        cyl(.020, .10, (x, 2.41, 2.42), BRASS(), None, (HALF, 0, 0), 12)
        capsule(.045, .035, .22, (x, 2.40, 2.36), (CREAMY(), WD)[i % 2], None, n=16)
        cyl(.017, .40, (x, 2.40, 1.94), STEEL(), None, n=12)
    # high shelf with boxes and tins under the top of the picture
    box((6.4, .46, .08), (-.4, 2.26, 3.02), SH, None, .012)
    for x in (-2.9, -1.6, .5, 2.2):
        box((.06, .36, .22), (x, 2.30, 2.88), BRASS(), None, .01)
    for i, (x, w, h) in enumerate(((-2.6, .50, .34), (-1.95, .42, .50), (-.95, .60, .30), (.55, .46, .44), (1.25, .56, .32))):
        box((w, .34, h), (x, 2.24, 3.06 + h / 2), mat("paint", ((.20, .42, .46), (.78, .66, .45), (.36, .42, .32))[i % 3], .5), None, .02)
        box((w * .45, .02, .09), (x, 2.062, 3.06 + h * .55), BRASS(), None, .005)
    for x in (-.35, -.10):
        cyl(.10, .26, (x, 2.22, 3.19), STEEL(), None, n=24)
    # tools and a tray of screws on the bench, in front
    for x, a in ((-1.0, .5), (1.0, -.4)):
        capsule(.05, .06, .24, (x, -.75, -1.68), SH, None, (HALF, 0, a), 18)
        cyl(.018, .42, (x + .21 * math.sin(a), -.75 - .22 * math.cos(a), -1.68), STEEL(), None, (HALF, 0, a), 12)
    lathe([(.001, 0), (.22, 0), (.24, .10), (.22, .10), (.205, .02)], STEEL(), None, (.15, -.95, -1.75), n=32)
    rnd = random.Random(8)
    for i in range(9):
        g, k = rnd.uniform(0, 6.28), rnd.uniform(0, .14)
        cyl(.030, .045, (.15 + k * math.cos(g), -.95 + k * math.sin(g), -1.70 + .02 * (i % 3)), BRASS(), None, (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), 0), 6)
    three_lights((0, .1, 0), 1.55, 1.4)
    area((-.4, -4.6, 3.0), (0, .3, 0), 190, (1, .92, .80), 1.8)
    area((-1.0, -4.2, 1.6), (-1.95, .3, .1), 85, (1, .92, .80), 1.3)
    area((0, .9, 3.1), (0, 2.6, 1.2), 85, (1, .86, .66), 1.6)
    dust((-.4, -.8, .2), (1.9, .6, 1.3), 28, 7, size=.007)
    # both switches from the first frame, push in on the red one as it is fitted, then wide enough for the door to swing
    camera(glide([(0, (-.05, -8.60, .75)), (t0 + .10, (.10, -8.10, .62)), (t1 + .25, (.72, -5.70, .28)), (v + .35, (.62, -5.95, .34)), (f - .35, (-.15, -8.60, .60)), (D + .3, (-.32, -8.85, .36))]),
           glide([(0, (.02, .15, -.20)), (t0 + .10, (.10, .15, -.20)), (t1 + .25, (.42, .15, -.16)), (v + .35, (.38, .15, -.16)), (f - .35, (-.40, .15, -.20)), (D + .3, (-.43, .15, -.22))]), 45, 7.0,
           lambda t: (.2, .10 - .65 * clamp(dock(t)), 0), shake=.004, kick=lambda t: .008 * math.exp(-7 * (t - f)) if t >= f else (.006 * math.exp(-9 * (t - t1)) if t >= t1 else 0.))


def shot_blow(D, E):
    c, b = E["short"], E["blow"]
    world((.32, .24, .16), .7, (.50, .45, .38))
    stage((.42, .22, .09), (.26, .42, .42), 4.6, -1.42, "wood", 14, 10)
    r = empty((0, 0, 0), None, (-HALF, 0, 0))                     # local XZ picture plane laid flat, facing up
    q = empty((.05, 0, .75), r)
    q.scale = (.78, .78, .78)
    s = lambda t: .45 * smooth(.12, c + .10, t)
    on1, on2 = gate(-1., b), gate(c, b)
    pair(q, s, on1, on2, weld=0)
    Y = .20
    box((2.24, .07, 2.75), (.24, .42, .36), mat("paint", (.62, .70, .56), .5), r, .03)
    box((2.12, .02, 2.63), (.24, .385, .36), mat("paint", (.44, .58, .50), .5), r, .02)
    for x in (-.76, 1.24):
        for z in (-.90, 1.62):
            cyl(.05, 1.0, (x, .93, z), BRASS(), r, (HALF, 0, 0), 20)
            cyl(.065, .05, (x, .36, z), BRASS(), r, (HALF, 0, 0), 6)
    # supply block and load
    box((.22, .24, .26), (-.76, .27, -.04), CREAMY(), r, .03)
    for z in (-.10, .02):
        cyl(.035, .05, (-.76, .14, z), BRASS(), r, (HALF, 0, 0), 18)
    box((.34, .24, .22), (.50, .27, -.02), STEEL(), r, .015)
    for i in range(6):
        box((.014, .27, .27), (.37 + i * .052, .25, -.02), STEEL(), r, .003)
    load = box((.30, .255, .12), (.50, .245, -.02), LIT(), r, 0)
    bake(load, scale=lambda t: (max(.01, on1(t) * (1 - smooth(c, c + .3, t))),) * 3)
    # the wiring track
    feed = [(-.76, Y, .06), (-.76, Y, .20), (-.597, Y, .20), (-.597, .13, .33)]
    out = [(-.098, .18, .35), (-.098, Y, -.02), (.34, Y, -.02)]
    ret = [(.66, Y, -.02), (.939, Y, -.02), (.939, Y, -.46), (.55, .06, -.46)]
    new = [(.128, Y, -.02), (.128, Y, .60), (.128, .12, .918)]
    down = [(.939, .19, .35), (.939, Y, -.02)]
    home = [(-.55, .06, -.46), (-.76, Y, -.46), (-.76, Y, -.14)]
    for path, t0, d0, n in ((feed, -1., .10, 10), (out, -1., .16, 14), (ret, -1., .20, 16), (home, -1., .16, 10), (new, c, .22, 16), (down, c + .3, .12, 8)):
        circuit(path, r, .030, t0, b + .05, d0, n)
    for x, z, w, h in ((-.098, .12, .14, .05), (.128, .30, .14, .05), (.939, .14, .14, .05), (.939, -.24, .14, .05), (-.76, -.32, .14, .05), (.20, -.02, .05, .14)):
        box((w, .14, h), (x, .31, z), BRASS(), r, .008)
    fuse(r, (0, .05, -.46), 1.0, b, hot=c + .55)
    # the surge
    race = [(-.55, .02, .75), (-.098, .06, .75), (-.098, .06, -.02), (.128, .06, -.02), (.128, .02, .918), (.44, .0, .87), (.939, .0, .75), (.939, .06, -.46), (.50, .0, -.46), (.12, -.04, -.46)]
    run = lambda t, i: clamp((t - c - i * .035) / (b - c - .16)) ** 1.25
    for i in range(9):
        o = ball(.085 - .0065 * i, race[0], HOT(), r, n=16)
        o.visible_shadow = False
        bake(o, loc=lambda t, i=i: along(race, run(t, i)), scale=lambda t, i=i: (max(.001, smooth(c - .04, c + .05, t) * (1 - smooth(b - .02, b + .04, t))),) * 3)
    l = point(race[0], 0, (1, .52, .14), .10, r)
    bake(l, loc=lambda t: (lambda p: (p[0], p[1] - .30, p[2]))(along(race, run(t, 0))))
    bake_energy(l, lambda t: 15 * smooth(c - .05, c + .08, t) * (1 - smooth(b, b + .06, t)))
    fl = point((0, -.46, .42), 0, (1, .80, .50), .10)
    bake_energy(fl, lambda t: 95 * math.exp(-9 * (t - b)) if t >= b else 7 * smooth(c + .5, b, t))
    glowlamp = point((.1, .1, .9), 0, (1, .50, .14), .3)
    bake_energy(glowlamp, lambda t: 16 * (1 - smooth(b, b + .22, t)))
    sparks((0, -.46, .02), b, b + .16, 34, (1, .65, .25), (0, -.1, 1), 1.9, .8, 6, size=.008)
    plume((0, -.44, .06), .30, .75, 12, lambda t: .75 * smooth(b + .04, b + .4, t), "smoke", .55, 5)
    # tools around the board on the bench
    H = mat("wood", (.62, .38, .16), .45, scale=4)
    for x, y, a in ((1.62, -.75, .25), (1.72, .55, -.15)):
        capsule(.08, .10, .40, (x, y, -1.31), H, None, (HALF, 0, a), 20)
        cyl(.026, .70, (x + .36 * math.sin(a), y - .38 * math.cos(a), -1.31), STEEL(), None, (HALF, 0, a), 14)
    for i in range(5):
        tube([((.30 + .012 * i) * math.cos(g * .3142) - 1.45, (.30 + .012 * i) * math.sin(g * .3142) - 1.25, -1.38 + .045 * i) for g in range(21)], .022, BRONZE(), None, 8)
    lathe([(.001, 0), (.26, 0), (.27, .12), (.25, .12), (.24, .02)], STEEL(), None, (1.35, 1.95, -1.42), n=32)
    rnd = random.Random(4)
    for i in range(12):
        g, d = rnd.uniform(0, 6.28), rnd.uniform(0, .17)
        cyl(.035, .05, (1.35 + d * math.cos(g), 1.95 + d * math.sin(g), -1.36 + .02 * (i % 3)), BRASS(), None, (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), 0), 6)
    box((1.5, .9, .03), (-1.2, 2.1, -1.405), mat("paint", (.10, .28, .52), .7), None, 0, (0, 0, .2))
    three_lights((0, .2, 0), 1.0, 1.4)
    area((-1.8, -1.6, 4.8), (0, .3, 0), 250, (1, .92, .80), 1.6)
    area((2.4, 1.6, 3.6), (0, .2, 0), 110, (.62, .82, 1), 1.6)
    k = lambda t: smooth(0, D, t)
    camera(glide([(0, (-.55, -2.55, 4.55)), (b, (.30, -2.15, 4.35)), (D + .1, (.10, -2.35, 3.45))]),
           glide([(0, (-.05, .22, 0)), (b, (.04, .10, 0)), (D + .1, (.03, -.20, 0))]), 45, 5.6,
           lambda t: (0, lerp(.4, -.4, k(t)), 0), shake=.004, kick=lambda t: .022 * math.exp(-7 * (t - b)) if t >= b else 0.)


def shot_dead(D, E):
    p = E["press"]
    world((.05, .13, .17), 1.0, (.12, .28, .36))
    r = empty((0, 0, 0))
    kitchen(r, "petrol")
    knob = oven(r, lambda t: 0., blown=True, backup=True)
    # three tries on the button: each time it goes in, and nothing happens
    tries = (p, p + .85, p + 1.30)
    push_in = lambda t: max(smooth(q - .22, q, t) * (1 - smooth(q + .12, q + .32, t)) for q in tries)
    bake(knob, loc=lambda t: (.09 - .026 * push_in(t), .25, .50))
    f = person((.55, .157, -.49), parent=r, yaw=-1.2, **HERO)
    bake(f.root, loc=lambda t: (.555 - .055 * push_in(t), .157, -.49))
    late = lambda t: smooth(p + 1.75, p + 2.25, t)
    f.arms(lambda t: {"L": (lerp(-1.85, -.55, late(t)), .30 * late(t)), "R": (-.10 - .75 * late(t), .22 + .55 * late(t))})
    f.brow(lambda t: (.04 * smooth(p, p + .3, t), -.30 * smooth(p + .1, p + .5, t)))
    bake(f.head, rot=lambda t: (-.10 + .16 * late(t), .12 * math.sin(t * 5) * smooth(p + .2, p + .5, t) * (1 - late(t)), .10 + .55 * late(t)))
    f.blink([.25, p + .55, p + 2.1])
    box((.62, .52, .05), (.56, .157, -.515), mat("wood", (.52, .30, .13), .5), r, .015)
    for x in (.32, .80):
        for y in (-.04, .355):
            box((.06, .06, .16), (x, y, -.61), mat("wood", (.40, .21, .09), .5), r, .01)
    # magnifying lens standing on the oven: the parted fuse, enlarged
    g = empty((-.44, .30, .72), r, (0, 0, .48))
    bake(g, scale=lambda t: (max(.001, smooth(.75, 1.15, t) + ring(t - 1.12, .10, 2.4, 5)),) * 3)
    disc(.42, .03, mat("vinyl", (.84, .77, .62), .7), g, (0, .20, .56))
    plate(circ(.47), circ(.405), .14, BRASS(), g, (0, .14, .56), .015)
    lathe([(.001, 0), (.17, 0), (.18, .02), (.05, .05), (.035, .10)], BRASS(), g, (0, .14, .0), n=28)
    fuse(g, (0, .02, .56), .66, 0)
    for i in range(8):
        a = i * math.pi / 4
        cyl(.018, .03, (.437 * math.cos(a), .065, .56 + .437 * math.sin(a)), STEEL(), g, (HALF, 0, 0), 12)
    pl = point((-.1, -.55, 1.45), 0, (1, .82, .60), .12)
    bake_energy(pl, lambda t: 13 * smooth(.8, 1.2, t))
    # repair toolbox
    x0 = lambda t: lerp(-2.4, -.50, smooth(1.35, 2.45, t))
    tb = empty((-2.4, -.62, -.692), r, (0, 0, .22))
    bake(tb, loc=lambda t: (x0(t), -.62, -.692 + .012 * abs(math.sin(t * 16)) * (1 - smooth(2.2, 2.45, t))))
    bake(tb, rot=lambda t: (0, -.10 * ring(t - 2.38, 1., 2.6, 5), .22))
    L, G = mat("paint", (.80, .71, .54), .42), mat("paint", (.36, .39, .40), .45)
    box((.70, .32, .24), (0, 0, .15), L, tb, .03)
    box((.72, .34, .05), (0, 0, .055), G, tb, .015)
    box((.72, .34, .035), (0, 0, .27), G, tb, .012)
    for sg in (-1, 1):
        box((.70, .16, .035), (0, sg * .235, .33), L, tb, .012, (sg * .75, 0, 0))
        box((.07, .03, .10), (sg * .22, -.170, .235), BRASS(), tb, .008)
        box((.035, .05, .26), (sg * .30, 0, .39), G, tb, .008)
    cyl(.024, .62, (0, 0, .50), mat("wood", (.52, .30, .13), .5), tb, (0, HALF, 0), 18)
    for x, a in ((-.17, .25), (.02, -.15), (.17, .3)):
        capsule(.032, .026, .15, (x, -.05, .42), CREAMY(), tb, (0, a, 0), 14)
        cyl(.010, .16, (x, -.05, .27), STEEL(), tb, n=10)
    prism([(-.03, 0), (.03, 0), (.03, .20), (.075, .25), (.06, .31), (.025, .27), (-.025, .27), (-.06, .31), (-.075, .25), (-.03, .20)], .022, STEEL(), tb, (.10, .06, .25), (0, .2, 0), .005)
    room_lights(1., 1.15, (.92, .95, 1), (.40, .72, 1))
    area((1.9, -1.9, 1.7), (.45, .1, .1), 75, (1, .80, .56), .8)
    area((1.0, 1.9, 1.8), (.3, .1, -.2), 55, (1, .62, .28), .7)
    dust((.2, -.8, .5), (1.2, .7, 1.), 28, 11, col=(.7, .85, 1), size=.006)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((2.75, -3.75, .55), (1.95, -4.45, .95), k(t)), lambda t: vlerp((.16, .15, .10), (-.02, .10, .10), k(t)), 45, 5.0,
           lambda t: (.3, 0, .3), shake=.004)


def shot_close(D, E):
    u, v = E["fuse"], E["push"]
    world((.30, .24, .17), .7, (.42, .50, .54))
    tug = lambda t: .020 * sum(smooth(q - .16, q, t) * (1 - smooth(q + .05, q + .26, t)) for q in (.35, .85))
    wake = lambda t: smooth(D - .75, D - .06, t)
    r = big_room("cream", tug, lit=lambda t: float(wake(t) > .5), blown=True, backup=True, flap=lambda t: -1.94 - .03 * math.sin(t))
    kind = lambda t: smooth(u - .1, u + .6, t)
    hero(r, tug, right=lambda t: (-.12 - .85 * kind(t) + .10 * kind(t) * math.sin(t * 7), .24 + .25 * kind(t)),
         brow=lambda t: (.045 * kind(t), .22 * (1 - kind(t)) - .16 * kind(t)),
         look=lambda t: (.10 * kind(t), .10 * kind(t), .16 * math.sin(t * 1.7) * (1 - kind(t)) - .15 * kind(t)), blinks=(.6, 1.7, 2.6))
    # a light finds the parted fuse, one last wisp rises from it
    l = point((-2.6, -.85, -.75), 0, (1, .84, .62), .15)
    bake_energy(l, lambda t: 46 * smooth(u - .45, u + .1, t) * (1 - smooth(v + .3, v + 1., t)))
    plume((-2.6, .05, -1.0), .32, 1.1, 10, lambda t: .7 * smooth(u - .8, u - .1, t) * (1 - smooth(v, v + .7, t)), "smoke", .5, 12)
    # the warm light of the first frame returns for the loop
    a = point((-.92, -.22, -.12), 0, (1, .46, .10), .16)
    bake_energy(a, lambda t: 30 * wake(t))
    b = point((-1.25, .95, .2), 0, (1, .42, .08), .25)
    bake_energy(b, lambda t: 62 * wake(t))
    dust((-.2, -.5, .1), (.9, .4, .9), 26, 2, size=.005)
    dust((0, -4, 1), (4, 2.5, 3.5), 26, 9, size=.022)
    camera(glide([(0, (-5.6, -14.2, 1.3)), (u, (-4.3, -11.2, .5)), (v, (-3.2, -8.6, .1)), (D, CAM0)]),
           glide([(0, (.10, .3, -.25)), (u, (-.55, .2, -.45)), (v, (-1.05, .1, -.55)), (D, AIM0)]), 45, 5.0,
           glide([(0, (.6, 0, .5)), (u, (-1.2, 0, -.4)), (v, (-1.6, 0, -.6)), (D, (-.2, .06, .02))]), shake=.003)

def leak_waves(q):
    """Microwaves escaping: amber wave fronts spread in a wedge from the glowing source, cross the cooking space behind the switch
    and leave through the open doorway, reached at time q. World units of big_room. Returns the position of the first front."""
    S, R0, V, T0 = (-3.0, .55, 1.2), .45, 2.9, q - 1.05
    G0, G1 = -44, -20
    mid = (G0 + G1) / 2
    reach = lambda t: clamp(R0 + V * (t - T0), .001, 6.6)
    veil = own("ovenveil", (.45, .15, .02), .12, 1.2, .6, (1., .34, .04))
    wave = own("ovenwave", (.50, .16, .02), .90, 2.0, .6, (1., .33, .035))
    for j, f in enumerate((1., .72, .42)):
        h = (G1 - G0) / 2 * f
        pts = [(0, 0)] + [(math.cos(math.radians(mid - h + 2 * h * i / 12)), math.sin(math.radians(mid - h + 2 * h * i / 12))) for i in range(13)]
        o = prism(pts, .004, veil, None, (S[0], S[1] + .05 - .012 * j, S[2]), bevel=0)
        o.visible_shadow = False
        bake(o, scale=lambda t: (lambda k: (k, 1, k))(reach(t) if t > T0 else .001))
    arc = [(math.cos(math.radians(G0 + 2 * i)), 0, math.sin(math.radians(G0 + 2 * i))) for i in range((G1 - G0) // 2 + 1)]
    for i in range(11):
        o = tube(arc, .013, wave, None, 10)
        o.visible_shadow = False
        te = T0 + i * .27
        rad = lambda t, te=te: R0 + V * (t - te)
        bake(o, loc=lambda t, i=i: (S[0], S[1], S[2] + .014 * math.sin(t * 21 + i)),
             scale=lambda t, te=te, rad=rad: (lambda v: (v, v, v))(rad(t) if t > te and rad(t) < 7.5 else .001))
    c, n = math.cos(math.radians(mid)), math.sin(math.radians(mid))
    return lambda t: (S[0] + c * min(reach(t), 5.2), -.45, S[2] + n * min(reach(t), 5.2))

def swing_pair(par, th, lit1, lit2, dock=lambda t: 0., away=(.10, -1.35, -.15)):
    """Bench demonstration with a door that swings wide. th(t) = door angle; a pin on the door pulls the red bar to the left.
    dock(t) = 1 while the backup switch is held at `away` from its place, 0 when it is fitted."""
    HX, HY, A, R = -1.50, .70, .11, .54
    s = lambda t: A + R * math.sin(th(t)) - A * math.cos(th(t))
    p1 = lambda t: 1 - smooth(.08, .30, s(t))
    p2 = lambda t: p1(t) * (1 - smooth(.02, .14, dock(t)))
    switch(par, (-.55, 0, 0), 1., p1, lit=lit1, flip=True)
    b = switch(par, (.78, 0, 0), 1., p2, backup=True, lit=lit2, flip=True)
    bake(b, loc=lambda t: (.78 + away[0] * dock(t), away[1] * dock(t), away[2] * dock(t)))
    # red bar with its two cams and the yoke that holds the door pin
    bar = empty((0, 0, 0), par)
    bake(bar, loc=lambda t: (-s(t), 0, 0))
    box((2.10, .16, .17), (-.33, .14, .84), SAFE(), bar, .03)
    box((1.86, .03, .04), (-.33, .055, .86), SAFE(), bar, .01)
    box((.15, .32, .17), (HX + A, .22, .84), SAFE(), bar, .03)
    for x in (-.99, .34):
        prism([(-.09, .515), (.09, .515), (.20, .77), (-.20, .77)], .16, SAFE(), bar, (x, .14, 0), bevel=.02)
        cyl(.045, .19, (x, .14, .84), BRASS(), bar, (HALF, 0, 0), 20)
    for x in (-.55, .06):
        cyl(.055, .22, (x, .16, .985), STEEL(), par, (HALF, 0, 0), 24)
        cyl(.024, .40, (x, .28, .985), BRASS(), par, (HALF, 0, 0), 14)
        box((.10, .05, .20), (x, .43, 1.02), BRASS(), par, .01)
    # oven front in section, with the slot for the bar, standing on a wooden foot
    for a, c in ((-1.30, .46), (.96, 1.42)):
        box((.08, .90, c - a), (-1.24, .45, (a + c) / 2), CREAMY(), par, .01)
        box((.072, .012, c - a - .02), (-1.24, -.004, (a + c) / 2), BRASS(), par, .003)
    box((.08, .52, .52), (-1.24, .64, .71), CREAMY(), par, 0)
    box((.16, .84, .45), (-1.24, .45, -1.525), mat("wood", (.30, .145, .055), .5, scale=4), par, .02)
    # hinges
    for z in (-1.0, 1.22):
        cyl(.045, .24, (HX, HY + .02, z), BRASS(), par, n=20)
        box((.24, .05, .14), (HX + .12, HY + .04, z), BRASS(), par, .008)
    # the door leaf
    d = empty((HX, HY, 0), par)
    bake(d, rot=lambda t: (0, 0, -th(t)))
    box((.10, .95, 2.72), (0, -.475, .06), SHELL(), d, .03)
    box((.108, .84, 2.60), (0, -.475, .06), CREAMY(), d, .02)
    box((.116, .77, 2.52), (0, -.475, .06), SHELL(), d, .02)
    box((.124, .58, 1.34), (0, -.475, -.16), mat("vinyl", (.02, .05, .06), .2), d, .02)
    for z in (-.85, .53):
        box((.14, .68, .05), (0, -.475, z), BRASS(), d, .01)
    for y in (-.79, -.16):
        box((.14, .05, 1.42), (0, y, -.16), BRASS(), d, .01)
    for i in range(4):
        box((.13, .50, .022), (0, -.475, -1.09 + i * .055), DARK(), d, .004)
    for y in (-.13, -.82):
        for z in (-1.13, 1.25):
            cyl(.030, .14, (0, y, z), BRASS(), d, (0, HALF, 0), 16)
    # bracket and pin that take the bar along
    for z in (.715, .965):
        box((.15, .11, .03), (.095, -R, z), BRASS(), d, .008)
    box((.03, .16, .34), (.065, -R, .84), BRASS(), d, .008)
    cyl(.030, .40, (A, -R, .84), STEEL(), d, n=18)
    ball(.045, (A, -R, 1.04), BRASS(), d, n=16)
    # handle on the outside
    cyl(.045, 1.1, (-.20, -.86, .05), STEEL(), d, n=24)
    for z in (-.40, .50):
        box((.17, .07, .07), (-.125, -.86, z), BRASS(), d, .01)
    return s

def mesh_window(par, th):
    """Perforated screen in the door window: the detail that says 'microwave oven'. Follows the door angle th(t)."""
    d = empty((0, 1, 0), par)
    bake(d, rot=lambda t: (0, 0, th(t)))
    m = mat("vinyl", (.20, .34, .35), .45)
    for i in range(12):
        box((.060, .008, .60), (.065, -.735 + i * .050, -.10), m, d, 0)
    for i in range(12):
        box((.060, .62, .008), (.065, -.46, -.375 + i * .050), m, d, 0)
    return d

def handle_hand(par, th):
    """The hero stands behind the door edge and pulls the handle with a straight arm: hand and forearm enter a close-up, the window stays free."""
    yaw = -.5
    gx, gy, gz = .354, .179, -.8266        # figure root relative to the hand for an arm pitch of -1.35

    def place(t):
        a = th(t)
        return (.14 * math.cos(a) + .98 * math.sin(a) + gx, 1 + .14 * math.sin(a) - .98 * math.cos(a) + gy, gz)
    f = person(place(0), parent=par, yaw=yaw, **HERO)
    bake(f.root, loc=place)
    f.arms(lambda t: {"L": (-1.35, 0), "R": (-.10, .22)})
    f.blink([1.3])
    return f

def cooking_space(r):
    """Opens the front frame between the two hooks into a real doorway and puts a turntable with a mug behind it (parent r = room units)."""
    for o in list(r.children):
        x, y, z = o.location
        if abs(x - .0125) < .001 and min(abs(z + .18375), abs(z - .0262), abs(z + .3938)) < .001:
            if y > .1:
                o.scale = (1, .55, 1)
                o.location = (x, .72, z)
            else:
                o.location = (x, .43, z)
    c = (-.33, .25)
    cyl(.045, .05, (c[0], c[1], -.460), CREAMY(), r, n=24)
    cyl(.018, .11, (c[0], c[1], -.390), BRASS(), r, n=16)
    tt = empty((c[0], c[1], -.335), r)
    bake(tt, rot=lambda t: (0, 0, .9 * t))
    lathe([(.001, 0), (.12, 0), (.135, .012), (.13, .018), (.115, .008), (.001, .008)], glassy((.72, .90, .92), .45), tt, n=40)
    M = mat("vinyl", (.30, .52, .66), .35)
    lathe([(.001, .010), (.050, .010), (.060, .022), (.062, .150), (.054, .152), (.052, .130), (.001, .128)], M, tt, n=32)
    lathe([(.001, .131), (.051, .131), (.001, .134)], mat("vinyl", (.22, .10, .04), .4), tt, n=28)
    tube([(.058, 0, .125), (.095, 0, .120), (.100, 0, .080), (.090, 0, .045), (.056, 0, .040)], .010, M, tt, 10)
