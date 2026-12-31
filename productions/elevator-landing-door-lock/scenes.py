"""Scenes of elevator-landing-door-lock, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
RIDER = dict(coat=(.10, .34, .50), pants=(.10, .07, .05), shirt=(.8, .75, .65), hair=(.16, .07, .03))
S, LX, LZ, DH, LIFT = .55, .4125, 1.95, 1.62, .42        # lock scale, lock pivot in the room, door height, hook angle when lifted
HL, HT = (.10, -1.12, 1.44), (.01, 0, 1.56)              # first camera of the film, and the last one
HOOK = [(.50, -.07), (.50, .07), (.30, .11), (.10, .17), (-.10, .17), (-.35, .11), (-.86, .11), (-1.0, .02), (-1.02, -.24), (-.96, -.32), (-.80, -.32), (-.80, -.09), (-.35, -.09), (-.12, -.16), (.10, -.16), (.30, -.08)]
CRANK = [(.39, -.055), (.39, .055), (.07, .09), (-.08, .08), (-.07, -.51), (.07, -.51), (.08, -.09)]
TEAL = lambda: mat("metal", (.10, .46, .50), .42)
HANG = lambda: mat("paint", (.035, .17, .20), .45)
HEAD = lambda: mat("paint", (.62, .52, .37), .5)
GREY = lambda: mat("metal", (.62, .64, .66), .35)
RUBBER = lambda: mat("vinyl", (.02, .022, .025), .6)
PLAST = lambda: mat("vinyl", (.80, .74, .62), .4)
OAK = lambda: mat("wood", (.42, .20, .08), .5, scale=4)
WALNUT = lambda: mat("wood", (.20, .09, .035), .5, scale=4)
WALLC = lambda: mat("paint", (.78, .66, .47), .6)
BRICK = lambda: mat("concrete", (.52, .25, .14), .85, scale=6)
BLOCK = lambda: mat("concrete", (.07, .24, .27), .85, scale=3)
DEEP = lambda: mat("concrete", (.022, .085, .105), .9, scale=2)


# --- small tools --------------------------------------------------------------
def track(keys):
    """Smooth path through [(time, point), ...] for the camera."""
    def f(t):
        p = keys[0][1]
        for (a, u), (b, v) in zip(keys, keys[1:]):
            if t >= a: p = vlerp(u, v, smooth(a, b, t))
        return p
    return f


def pin(r, d, x, y, z, m, p=None, n=24):
    """Round part whose axis points at the camera."""
    return cyl(r, d, (x, y, z), m, p, (math.pi / 2, 0, 0), n)


def crank_of(a): return math.asin(clamp(1.3125 * math.sin(a), -1, 1))
def blade_of(a): return .245 - .45 * math.sin(crank_of(a))
def pulse(t, t0, hold=.32): return smooth(t0, t0 + .07, t) * (1 - smooth(t0 + hold, t0 + hold + .3, t)) + (.12 * math.exp(-9 * (t - t0 - .07)) * math.sin(48 * (t - t0 - .07)) * -1 if t > t0 + .07 else 0)
def jolt(t, t0, k): return k * math.exp(-9 * (t - t0)) if t >= t0 else 0


# --- the recurring lock ---------------------------------------------------------
def roller(p, x, z):
    lathe([(.05, -.095), (.105, -.09), (.13, -.065), (.13, -.02), (.118, 0), (.13, .02), (.13, .065), (.105, .09), (.05, .095)], PLAST(), p, (x, -.22, z), (math.pi / 2, 0, 0), n=36)
    pin(.055, .21, x, -.22, z, BRASS(), p); pin(.032, .04, x, -.335, z, DARK(), p, 6)


def hanger_wheel(p, x, slide):
    e = empty((x, 0, .80), p)
    lathe([(.10, -.07), (.20, -.07), (.20, -.05), (.18, -.04), (.18, .04), (.20, .05), (.20, .07), (.10, .07)], GREY(), e, (0, 0, 0), (math.pi / 2, 0, 0), n=40)
    pin(.06, .20, 0, 0, 0, BRASS(), e)
    for i in range(5): pin(.022, .16, .115 * math.cos(1.2566 * i), 0, .115 * math.sin(1.2566 * i), DARK(), e, 12)
    pin(.035, .16, x, .08, .80, DARK(), p, 12)
    if slide: bake(e, rot=lambda t: (0, slide(t) / .18, 0))


def lockset(root, lift, slide=None, low=True, left=-3.3, right=1.95, glow=1.6, top=1.1):
    """Landing door lock. Pivot of the hook at the origin, crack of the doors at x=-.75. lift(t) = hook angle, slide(t) = door travel."""
    mid, w = (left + right) / 2, right - left
    box((w, .08, top + .60), (mid, .30, (top - .60) / 2), HEAD(), root, .02)
    box((w, .16, .06), (mid, 0, .59), STEEL(), root, .012)
    for x in (left + .04, right - .04): box((.07, .32, .12), (x, .12, .59), DARK(), root)
    for i in range(int(w / .5)): pin(.03, .04, left + .25 + i * .5, .25, 1.0, BRASS(), root, 6)
    # fixed catch with the lower contact
    box((.155, .24, .50), (-.6775, 0, -.35), GREY(), root, .02); box((.50, .24, .10), (-.85, 0, -.56), GREY(), root, .02)
    box((.30, .30, .09), (-.76, .14, -.555), DARK(), root)
    for x, z in ((-.68, -.44), (-.68, -.26)): pin(.032, .05, x, -.125, z, BRASS(), root, 6)
    box((.12, .16, .14), (-.90, 0, -.44), PLAST(), root); box((.14, .18, .03), (-.90, 0, -.365), BRASS(), root, .006)
    tube([(-.95, -.04, -.44), (-1.08, -.08, -.46), (-1.22, -.05, -.32), (-1.25, .03, -.08)], .014, BRASS(), root, 8)
    # signal lamp
    lit = lambda t: 1. if lift(t) < .02 else 0.
    box((.11, .22, .11), (-1.25, .16, .02), DARK(), root); pin(.12, .08, -1.25, .04, .02, BRASS(), root, 32)
    ball(.092, (-1.25, -.01, .02), own("lampoff", (.17, .075, .02), 1, 0, .15), root)
    g = ball(.096, (-1.25, -.012, .02), mat("emit", (1, .50, .10), emit=5), root); g.visible_shadow = False
    bake(g, scale=lambda t: (lit(t),) * 3)
    bake_energy(point((-1.25, -.30, .02), 0, (1, .55, .18), .04, root), lambda t: glow * lit(t))
    # right door: everything that travels with it
    dr, dl, zb = empty((0, 0, 0), root), empty((0, 0, 0), root), -1.75 if low else -1.0
    if slide:
        bake(dr, loc=lambda t: (slide(t), 0, 0)); bake(dl, loc=lambda t: (-slide(t), 0, 0))
    box((1.27, .06, .98 - zb), (.115, .16, (.98 + zb) / 2), HANG(), dr, .02)
    for x in (-.15, .58): hanger_wheel(dr, x, slide)
    for x, z in ((-.44, .30), (.66, .30), (.66, -.55), (.66, -1.0)) + (((-.44, -1.05), (.66, -1.62), (-.05, -1.66)) if low else ()): pin(.034, .04, x, .12, z, BRASS(), dr, 6)
    pin(.13, .06, 0, .105, 0, GREY(), dr); pin(.085, .24, 0, 0, 0, BRASS(), dr, 32); pin(.05, .05, 0, -.14, 0, DARK(), dr, 6)
    hk = empty((0, 0, 0), dr); bake(hk, rot=lambda t: (0, lift(t), 0))
    prism(HOOK, .16, SAFE(), hk, bevel=.018); box((.13, .17, .03), (-.90, 0, -.335), BRASS(), hk, .006)
    pin(.038, .22, .42, -.06, 0, DARK(), hk, 16); ball(.03, (-.30, 0, -.09), GREY(), hk, n=12)
    # return spring, pulls the nose down
    pin(.032, .18, -.30, .06, -.70, BRASS(), dr, 16)
    sp = spring(.062, .62, 10, GREY(), .014, dr, (-.30, 0, -.70)); bake(sp, scale=lambda t: (1, 1, (.61 + .30 * math.sin(lift(t))) / .62))
    # pull rod
    rd = empty((.42, -.13, 0), dr); bake(rd, loc=lambda t: (.42 * math.cos(lift(t) * .6), -.13, -.42 * math.sin(lift(t))))
    cyl(.02, .95, (0, 0, -.475), GREY(), rd, n=14); cyl(.036, .17, (0, 0, -.46), BRASS(), rd, n=6)
    for z in (0, -.95): pin(.052, .045, 0, 0, z, GREY(), rd)
    if low:
        pin(.08, .13, .10, .07, -.95, GREY(), dr)
        ck = empty((.10, 0, -.95), dr); bake(ck, rot=lambda t: (0, crank_of(lift(t)), 0))
        prism(CRANK, .08, BRASS(), ck, (0, -.03, 0), bevel=.014); pin(.06, .05, 0, -.09, 0, DARK(), ck, 6); pin(.03, .12, .32, -.09, 0, DARK(), ck, 12)
        roller(ck, 0, -.45); pin(.035, .30, -.42, .0, -1.40, DARK(), dr, 16); roller(dr, -.42, -1.40)
    # left door hanger
    zl = -1.71 if low else -1.0
    box((1.0, .06, -.66 - zl), (-1.48, .16, (zl - .66) / 2), HANG(), dl, .02); box((.36, .06, 1.72), (-1.80, .16, .12), HANG(), dl, .02); hanger_wheel(dl, -1.80, None)
    for x, z in ((-1.8, .32), (-1.8, -.2), (-1.1, -.80), (-1.8, -.80)): pin(.034, .04, x, .12, z, BRASS(), dl, 6)
    return dict(hook=hk, right=dr, left=dl)


def blades(root, lift, opening, slide=None):
    """The two thin blades on the car door, in lock coordinates. opening 1 = clear of the rollers, 0 = touching them."""
    g = empty((0, 0, 0), root)
    if slide: bake(g, loc=lambda t: (slide(t), 0, 0))
    a, b = empty((-.565, 0, 0), g), empty((.245, 0, 0), g)
    bake(a, loc=lambda t: (-.565 - .10 * opening(t), 0, 0)); bake(b, loc=lambda t: (blade_of(lift(t)) + .10 * opening(t), 0, 0))
    for e, sg in ((a, -1), (b, 1)):
        box((.03, .44, 1.30), (0, -.34, -1.27), GREY(), e, .008); box((.028, .44, .12), (sg * .018, -.34, -1.96), GREY(), e, .008, (0, -sg * .35, 0))
        for z in (-1.80, -.74): pin(.045, .05, 0, -.60, z, BRASS(), e, 20)
    for z in (-1.80, -.74): box((1.2, .035, .06), (-.10, -.56, z), DARK(), g, .01)


def leaf(p, sg, h=DH, glass=False, w=.61):
    """One door panel with its leading edge at x=0. Teal on the floor side, brass and glass on the car."""
    if glass:
        box((w - .02, .012, h - .02), (sg * w / 2, 0, h / 2), glassy((.75, .86, .88), .09), p, 0)
        for x in (.02, w - .02): box((.034, .04, h), (sg * x, 0, h / 2), BRASS(), p, .008)
        for z in (.05, h - .025): box((w - .01, .038, .05), (sg * w / 2, 0, z), BRASS(), p, .008)
        box((w - .02, .03, .30), (sg * w / 2, 0, .20), WALNUT(), p, .006)
        return
    T = TEAL()
    box((w - .01, .05, h), (sg * (w / 2 + .005), 0, h / 2), T, p, .005); box((.012, .074, h), (sg * .006, 0, h / 2), RUBBER(), p, .004)
    for x in (.036, w - .025): box((.046, .068, h), (sg * x, 0, h / 2), T, p, .006)
    for z in (.05, h - .03): box((w - .02, .066, .06), (sg * (w / 2 + .01), 0, z), T, p, .006)
    for x in (.16, .20, .33, .46): box((.010, .060, h - .24), (sg * x, 0, h / 2), T, p, .004)
    for i in range(13): pin(.0075, .076, sg * .036, 0, .08 + i * .122, BRASS(), p, 12)


# --- the car ---------------------------------------------------------------------
def car(lift, sl, opening, move=None, roof="cut", walls="LR", flip=False, base=(0, -.32, 0), spin=None, grip=True, lamp=34):
    """Toy elevator car, origin at the floor of its door. roof: cut (right half sliced away), full or none."""
    r = empty(base, None, (0, 0, math.pi if flip else 0)); H = 1.66
    if move: bake(r, loc=move)
    box((1.70, 1.30, .10), (0, -.67, -.07), DARK(), r, .015); box((1.74, .05, .12), (0, -.02, -.07), BRASS(), r)
    for i in range(6):
        for j in range(4): box((.262, .285, .02), (-.67 + i * .268, -.18 - j * .30, -.012), PLAST() if (i + j) % 2 else HANG(), r, .004)
    for k, sg in (("L", -1), ("R", 1)):
        for y in (-.05, -1.29): box((.05, .05, H), (sg * .835, y, H / 2), BRASS(), r, .01)
        if k in walls:
            box((.04, 1.22, H), (sg * .835, -.67, H / 2), WALLC(), r, .008); box((.03, 1.20, .62), (sg * .812, -.67, .33), OAK(), r, .008)
            tube([(sg * .80, -.16, .82), (sg * .75, -.18, .82), (sg * .75, -1.16, .82), (sg * .80, -1.18, .82)], .016, BRASS(), r, 10)
    if "B" in walls:
        for i in range(5): box((.325, .04, H), (-.66 + i * .33, -1.30, H / 2), OAK(), r, .01)
        tube([(-.70, -1.27, .82), (-.70, -1.21, .82), (.70, -1.21, .82), (.70, -1.27, .82)], .018, BRASS(), r, 10)
    x0, x1 = -.86, (.86 if roof == "full" else -.12)
    if roof != "none":
        box((x1 - x0, 1.24, .05), ((x0 + x1) / 2, -.70, H + .02), HANG(), r, .01); box((x1 - x0, .03, .08), ((x0 + x1) / 2, -1.33, H + .02), BRASS(), r, .008)
        if roof == "cut": box((.02, 1.24, .056), (x1, -.70, H + .02), BRASS(), r, .004)
        box((.52, .60, .025), (-.46, -.70, H - .02), mat("emit", (1, .70, .36), emit=3.2), r, .01)
        box((.50, .14, .08), (-.40, -.78, H + .09), STEEL(), r, .012)
        for i in range(3): cyl(.012, 6.0, (-.32 - .08 * i, -.78, H + 3.1), GREY(), r, n=10); cyl(.024, .10, (-.32 - .08 * i, -.78, H + .17), BRASS(), r, n=6)
    for sg in (-1, 1): box((.14, .10, .14), (sg * .92, -.63, H - .05), DARK(), r, .015); box((.14, .10, .14), (sg * .92, -.63, .02), DARK(), r, .015)
    # door motor on the roof beam, with flywheel and belt
    xb = -.17 if roof == "cut" else .66
    box((xb + .86, .16, .05), ((xb - .86) / 2, -.13, H + .025), STEEL(), r, .01)
    pin(.095, .30, -.66, -.27, H + .15, TEAL(), r, 32)
    for i in range(5): pin(.104, .014, -.66, -.38 + i * .05, H + .15, DARK(), r, 32)
    box((.22, .24, .04), (-.66, -.27, H + .065), DARK(), r, .01); box((.07, .10, .06), (-.56, -.30, H + .20), BRASS(), r, .01)
    turn = spin or (lambda t: sl(t) / .055)
    for x, rr in ((-.66, .062), (xb, .045)):
        e = empty((x, -.07, H + .13), r); gear(rr, .05, 14, BRASS(), e); pin(.018, .09, 0, 0, 0, DARK(), e, 6); box((rr * 1.5, .054, .012), (0, 0, 0), DARK(), e, .003); bake(e, rot=lambda t, rr=rr: (0, turn(t) * .062 / rr, 0))
        if x == xb: box((.03, .04, .14), (x, -.11, H + .08), STEEL(), r, .006)
    for sg in (-1, 1): box((xb + .66, .035, .009), ((xb - .66) / 2, -.07, H + .13 + sg * .055), RUBBER(), r, .002)
    fw = empty((-.66, -.27, H + .275), r); cyl(.115, .025, (0, 0, 0), GREY(), fw); cyl(.028, .06, (0, 0, -.005), BRASS(), fw, n=6)
    for i in range(3): box((.20, .022, .012), (0, 0, .016), BRASS(), fw, .003, (0, 0, 1.0472 * i))
    bake(fw, rot=lambda t: (0, 0, turn(t)))
    for sg in (-1, 1):
        e = empty((sg * .003, 0, 0), r); leaf(e, sg, DH, True); bake(e, loc=lambda t, sg=sg: (sg * (.003 + sl(t)), 0, 0))
    if grip:
        m = empty((LX, .32, LZ), r); m.scale = (S, S, S); blades(m, lift, opening, lambda t: sl(t) / S)
    if lamp: point((-.35, -.72, 1.42), lamp, (1, .62, .28), .16, r); point((.35, -.62, .75), lamp * .35, (1, .62, .28), .16, r)
    return r


# --- the two sides of the wall ------------------------------------------------------
def shaft_set(lift, sl, cut=False):
    """Seen from inside the shaft: back of the floor doors with the complete lock. cut = everything above the doors sliced off."""
    world((.09, .15, .17), .75, (.30, .40, .42)); top, tz, K = (1.64 if cut else 4.6), (2.0 if cut else 4.7), BLOCK()
    for sg in (-1, 1):
        box((2.3, .16, top + 3.2), (sg * 1.75, .29, (top - 3.2) / 2), K, None, 0); box((.1, 6, 8), (sg * 2.95, -2.7, .7), K, None, 0)
        for i in range(int((top + 2.4) / .4)):
            z = -2.3 + i * .4; box((2.3, .02, .014), (sg * 1.75, .206, z), DARK(), None, 0)
            for j in range(3): box((.014, .02, .40), (sg * (.85 + j * .8 + .4 * (i % 2)), .206, z + .2), DARK(), None, 0)
        h = tz + 3.2; box((.05, .12, h), (sg * 1.05, -.96, (tz - 3.2) / 2), GREY(), None, .008); box((.17, .02, h), (sg * 1.05, -.89, (tz - 3.2) / 2), STEEL(), None, .004)
        for i in range(8 if not cut else 5):
            z = -2.6 + i * .95; box((.07, 1.09, .06), (sg * 1.05, -.34, z), DARK(), None, .008); pin(.022, .04, sg * 1.05 + .06, -.91, z, BRASS(), None, 6)
    if not cut: box((1.2, .16, 2.98), (0, .29, 3.11), K, None, 0)
    box((1.2, .16, 3.0), (0, .29, -1.7), K, None, 0); box((6, 7, .1), (0, -3, -3.2), DEEP(), None, 0)
    if not cut: box((6, .1, 8.2), (0, -6.6, .8), K, None, 0)
    box((1.36, .22, .05), (0, .16, -.025), BRASS(), None, .008); box((1.34, .016, .01), (0, .15, .002), DARK(), None, 0)
    box((5.8, 4, .2), (0, 2.37, -.1), OAK(), None, 0); [box((.012, 4, .004), (-2.6 + i * .4, 2.37, .001), WALNUT(), None, 0) for i in range(14)]
    box((5.8, .1, 3.4), (0, 4.2, 1.6), WALLC(), None, 0)
    for sg in (-1, 1): e = empty((sg * .003, .15, 0)); leaf(e, sg); bake(e, loc=lambda t, sg=sg: (sg * (.003 + sl(t)), .15, 0))
    root = empty((LX, 0, LZ)); root.scale = (S, S, S); lockset(root, lift, lambda t: sl(t) / S)
    return root


def shaft_lights(k=1., warm=(1, .88, .74)):
    area((-2.3, -3.6, 3.0), (0, 0, 1.5), 190 * k, warm, 1.3); area((2.4, -3.2, 2.2), (0, 0, 1.5), 110 * k, (.45, .72, 1), 1.6)
    area((.5, -1.2, 3.7), (.3, 0, 1.9), 65 * k, (1, .74, .48), .7)


def landing(lift, sl, press=None):
    """Floor side: cream hall, teal doors, header opened, wall sliced off on the right so the empty shaft shows. Used by hook, lock and close."""
    world((.22, .21, .19), .75, (.50, .49, .46)); C, W, D_ = WALLC(), OAK(), DEEP()
    box((7, 5, .2), (0, -2.58, -.1), W, None, 0); [box((.012, 5, .004), (-3.3 + i * .5, -2.58, .001), WALNUT(), None, 0) for i in range(14)]
    box((7, .04, .20), (0, -.07, -.101), BRICK(), None, 0); box((1.40, .15, .022), (0, -.09, .004), BRASS(), None, .005)
    box((2.6, .16, 3.6), (-2.02, 0, 1.8), C, None, 0); box((.1, 5, 3.6), (-3.3, -2.5, 1.8), C, None, 0)
    box((2.6, .05, .60), (-2.02, -.10, .30), WALNUT(), None, .008); box((2.6, .08, .05), (-2.02, -.11, .62), W, None, .012); box((2.6, .07, .10), (-2.02, -.12, .05), W, None, .012)
    for i in range(7): box((.05, .02, .50), (-.82 - i * .38, -.13, .34), W, None, .006)
    for sg in (-1, 1): box((.07, .22, 1.66), (sg * .667, -.02, .83), BRASS(), None, .012)
    # sliced end of the wall and of the lintel
    box((.055, .15, 1.66), (.73, 0, .83), BRICK(), None, 0); box((.055, .02, 1.66), (.73, -.09, .83), C, None, 0)
    box((1.68, .26, .13), (.11, .04, 2.625), BRICK(), None, .008); box((1.68, .16, .92), (.11, 0, 3.15), C, None, 0); box((1.68, .03, .05), (.11, -.10, 2.60), BRASS(), None, .008)
    # the shaft behind
    box((8, .1, 13), (0, 2.75, -2), D_, None, 0)
    for x in (-1.55, 3.2): box((.1, 2.8, 13), (x, 1.35, -2), D_, None, 0)
    box((8, .06, 8), (0, -.03, -4.21), D_, None, 0)
    for i in range(11): box((4.7, .03, .03), (.85, 2.69, 3.4 - i * .8), HANG(), None, 0)
    for x, y in ((1.05, 1.05), (-1.05, 1.05), (.25, 2.45), (1.75, 2.45)):
        box((.05, .12, 12), (x, y, -2), GREY(), None, .008); box((.16, .02, 12), (x, y + .07, -2), STEEL(), None, .004)
        for i in range(9): box((.22, .10, .08), (x, y + .13, 3.0 - i * 1.1), DARK(), None, .01)
        if y < 2: [box((.06, 1.6, .06), (x, 1.9, 3.0 - i * 1.1), DARK(), None, .008) for i in range(9)]
    # doors and lock
    for sg in (-1, 1): e = empty((sg * .003, -.07, .012)); leaf(e, sg, 1.592); bake(e, loc=lambda t, sg=sg: (sg * (.003 + sl(t)), -.07, .012))
    root = empty((LX, 0, LZ)); root.scale = (S, S, S); lockset(root, lift, lambda t: sl(t) / S, False, -2.05, .95, .5)
    # pair of rollers on the shaft side of the door, seen past the cut
    box((.52, .03, .07), (.55, .125, 1.22), STEEL(), None, .008)
    for x in (.60, .76): pin(.05, .10, x, .22, 1.22, PLAST(), None, 28); pin(.020, .17, x, .19, 1.22, BRASS(), None, 12)
    # call plate, sconce, picture, plant
    box((.17, .03, .40), (-1.135, -.095, .92), BRASS(), None, .012)
    for z in (.75, 1.09): pin(.010, .012, -1.135, -.113, z, DARK(), None, 6)
    for z in (.90, 1.02 - .235):
        lathe([(.047, -.012), (.064, -.012), (.064, .006), (.056, .014), (.047, .014)], GREY(), None, (-1.135, -.118, z), (math.pi / 2, 0, 0), n=40)
        b = empty((-1.135, -.125, z)); lathe([(.001, -.025), (.044, -.025), (.044, .018), (.036, .025), (.001, .027)], mat("emit", (1, .48, .08), emit=1.5 if z > .85 else .5), b, (0, 0, 0), (math.pi / 2, 0, 0), n=36)
        if press and z > .85: bake(b, loc=lambda t, z=z: (-1.135, -.125 + .03 * press(t), z))
    box((.10, .04, .22), (-1.75, -.10, 1.80), BRASS(), None, .015); lathe([(.05, 0), (.10, .20), (.095, .20), (.045, .01)], own("shade", (1, .72, .40), 1, 1.6, .5), None, (-1.75, -.20, 1.80), n=30); tube([(-1.75, -.11, 1.75), (-1.75, -.20, 1.74), (-1.75, -.20, 1.81)], .012, BRASS(), None, 8)
    point((-1.75, -.36, 2.08), 9, (1, .66, .34), .10)
    plate(rrect(.52, .66, .03), rrect(.42, .56, .02), .05, WALNUT(), None, (-2.45, -.10, 1.55), .008); box((.44, .02, .58), (-2.45, -.09, 1.55), mat("paint", (.16, .42, .52), .6), None, 0); ball(.09, (-2.38, -.10, 1.66), mat("vinyl", (.95, .70, .30), .6), None, (1, .15, 1))
    lathe([(.11, 0), (.17, .26), (.18, .30), (.15, .30)], mat("vinyl", (.75, .62, .42), .5), None, (-2.15, -.50, 0), n=30)
    for i in range(8): q = i * .785; ball(.14, (-2.15 + .15 * math.cos(q), -.50 + .15 * math.sin(q), .50 + .10 * (i % 3)), mat("vinyl", (.08, .30, .16), .5), None, (.35, .12, 1.7), (.35 * math.sin(q), .45 * math.cos(q), q), 14)
    area((-2.4, -3.4, 3.0), (0, 0, 1.4), 215, (1, .88, .74), 1.4); area((2.8, -2.7, 2.5), (0, 0, 1.3), 105, (.55, .77, 1), 1.6)
    area((.4, -1.5, 3.1), (0, 0, 1.8), 48, (1, .78, .52), .8); area((2.7, .9, 3.6), (1.2, 2.7, .3), 170, (.35, .72, .90), 1.5)
    return root


# --- shots --------------------------------------------------------------------------
def shot_hook(D, E):
    g, v = E["tug"], E["reveal"]; tugs = (0., .78, g, v); shut = g + 1.30
    wide = lambda t: smooth(g, g + .35, t) * (1 - smooth(shut, shut + .30, t))
    sl = lambda t: .004 + .0185 * clamp(sum(pulse(t, a, .36 if a != g else 1.30) for a in tugs) - .10 * wide(t) * abs(math.sin(7 * (t - g))), 0, 1.05)
    lift = lambda t: .012 * abs(sum(ring(t - a - .07, 1., 7, 7) for a in tugs))
    landing(lift, sl); shaft_drop()
    # amber rim on the upper ledges, only while the crack stands open
    rim = point((0, 1.20, 1.35), 0, (1, .58, .22), .10); bake_energy(rim, lambda t: 17 * wide(t))
    # a loose brass nut falls through the crack, past ledge after ledge, and lights them on its way down
    t0 = g + .42; u = lambda t: max(0, t - t0)
    fall = lambda t: (.004 * math.sin(5 * u(t)), .03 + 1.10 * u(t), 1.60 - 2.1 * u(t) ** 2)
    nut = cyl(.011, .012, (0, .03, 1.60), BRASS(), n=6); bake(nut, loc=fall, rot=lambda t: (9 * u(t), 5 * u(t), 0), scale=lambda t: (1, 1, 1) if t0 <= t < t0 + 1.5 else (0, 0, 0))
    nl = point((0, .03, 1.60), 0, (1, .66, .32), .05); bake(nl, loc=lambda t: (lambda p: (p[0], p[1] - .05, p[2] + .12))(fall(t))); bake_energy(nl, lambda t: 3.5 * smooth(t0 + .10, t0 + .30, t) * (1 - smooth(t0 + 1.0, t0 + 1.4, t)))
    # grit shaken loose from the header at every stop
    rnd, m = random.Random(4), mat("vinyl", (.55, .46, .34), .9)
    for i in range(36):
        a = tugs[i % 4] + .07 + rnd.uniform(0, .10); x, z, vx, vy = rnd.uniform(-.20, .22), rnd.uniform(1.62, 1.70), rnd.uniform(-.08, .08), rnd.uniform(-.25, -.10); o = ball(rnd.uniform(.0016, .0036), (x, -.11, z), m, n=8)
        bake(o, loc=lambda t, a=a, x=x, z=z, vx=vx, vy=vy: (lambda w: (x + vx * w, -.11 + vy * w, z + .10 * w - 1.6 * w * w))(max(0, t - a)), scale=lambda t, a=a: (1, 1, 1) if a <= t < a + .9 else (0, 0, 0))
    dust((0, -.22, 1.55), (.3, .08, .4), 20, size=.0016, rise=.02)
    # a warm glint runs down the edges, then up to the hook
    l = point((.16, -.35, 1.9), 0, (1, .74, .45), .05); bake(l, loc=track([(0, (.18, -.34, 1.85)), (1.6, (-.16, -.32, 1.30)), (shut, (-.14, -.32, 1.40)), (v + .3, (-.02, -.36, 2.0))])); bake_energy(l, lambda t: 1.6 * smooth(.0, .5, t))
    # close-up of the lock, then up to the crack and down into it, then back out to the hook
    camera(track([(0, HL), (1.25, (.03, -.92, 1.52)), (g + .50, (0, -.47, 1.73)), (shut, (0, -.44, 1.77)), (v + .1, (.24, -1.16, 1.66)), (D + .4, (.36, -1.26, 1.72))]),
           track([(0, HT), (1.25, (0, 0, 1.54)), (g + .50, (0, -.07, 1.43)), (shut, (0, -.07, 1.42)), (v + .1, (.06, 0, 1.77)), (D + .4, (.09, 0, 1.79))]), 45, 13.0,
           track([(0, (0, -.09, 1.6)), (1.25, (0, -.09, 1.6)), (g + .50, (0, .06, 1.33)), (shut, (0, .08, 1.31)), (v + .1, (0, -.09, 1.6)), (D + .4, (0, -.09, 1.6))]), shake=.0015, kick=lambda t: sum(jolt(t, a + .07, .0025) for a in tugs[1:]))


def shot_lock(D, E):
    c, v = E["catch"], E["void"]; c2 = c + 1.05
    sl = lambda t: .004 + .0185 * clamp(pulse(t, c, .50) + pulse(t, c2, .42), 0, 1.05)
    lift = lambda t: .016 * abs(ring(t - c - .07, 1., 7, 6) + ring(t - c2 - .07, 1., 7, 6)); landing(lift, sl); shaft_drop()
    # the figure faces the doors, both palms on the panels beside the seam; hips move back as the chest leans in, so the palms stay put
    f = person((0, -.61, .004), yaw=math.pi, **HERO); f.root.rotation_euler = (.05, 0, math.pi)
    push_ = lambda t: smooth(c - .24, c + .07, t) * (1 - .85 * smooth(c + .52, c + .80, t)) * (1 - smooth(c2 - .28, c2 - .24, t)) + (lerp(.15, 1., smooth(c2 - .24, c2 + .07, t)) * (1 - .7 * smooth(c2 + .45, c2 + .85, t)) if t > c2 - .28 else 0) * smooth(c2 - .28, c2 - .24, t)
    tot = lambda t: .11 + .14 * clamp(push_(t))
    bake(f.body, loc=lambda t: (0, .4 * math.sin(tot(t)) - .12, .5), rot=lambda t: (tot(t) - .05, 0, 0))
    f.arms(lambda t: (-1.2, -(1.571 + 2.6 * tot(t))))
    bake(f.head, rot=lambda t: (-tot(t) - .20 - .16 * smooth(c + .35, c + .75, t) + ring(t - c - .07, .05, 4, 6) + ring(t - c2 - .07, .05, 4, 6), 0, -.22 - .60 * smooth(v - .25, v + .25, t)))
    f.blink((c + .1, c2 + .1, 2.2)); f.brow(lambda t: (.03 * smooth(c, c + .12, t), .16 * smooth(c, c + .2, t)))
    # warm flash on hook and catch at each stop, with grit knocked out of the header
    hl = point((-.02, -.50, 2.05), 0, (1, .72, .42), .08); bake_energy(hl, lambda t: 3 + 7 * math.exp(-((t - c - .10) / .16) ** 2) + 7 * math.exp(-((t - c2 - .10) / .16) ** 2))
    rnd, m = random.Random(9), mat("vinyl", (.62, .52, .38), .9)
    for i in range(30):
        a = (c, c2)[i % 2] + .07 + rnd.uniform(0, .06); x, z, vx, vy = rnd.uniform(-.14, .16), rnd.uniform(1.64, 1.86), rnd.uniform(-.25, .25), rnd.uniform(-.55, -.15); o = ball(rnd.uniform(.004, .009), (x, -.10, z), m, n=8)
        bake(o, loc=lambda t, a=a, x=x, z=z, vx=vx, vy=vy: (lambda w: (x + vx * w, -.10 + vy * w, z + .25 * w - 2.4 * w * w))(max(0, t - a)), scale=lambda t, a=a: (1, 1, 1) if a <= t < a + .75 else (0, 0, 0))
    # a brass bead rolls over the edge: this is how deep it is
    o = ball(.05, (1.42, -1.05, .05), BRASS(), n=20); e0 = v + .05
    bake(o, loc=lambda t: vlerp((1.50, -1.30, .05), (1.10, -.05, .05), clamp(t / e0)) if t < e0 else (1.10 - .2 * (t - e0), -.05 + 1.0 * (t - e0), .05 - 2.4 * (t - e0) ** 2), rot=lambda t: (-9 * t, 0, 0))
    l = point((1.2, 1.1, 1.6), 0, (.55, .88, 1), .15); bake(l, loc=lambda t: (1.35, 1.1, lerp(1.5, -2.6, smooth(v - .1, D + .4, t)))); bake_energy(l, lambda t: 42)
    amber = point((1.7, 1.3, 1.45), 26, (1, .60, .26), .15)
    area((2.3, -2.7, 2.7), (0, -.3, 1.2), 85, (1, .86, .70), 1.0)
    dust((1.2, 1.0, .6), (.6, .7, 1.3), 24, col=(.6, .85, 1), size=.006, rise=-.05)
    # side view of hands, seam and hook for both pushes; then up and out over the open shaft
    camera(track([(0, (1.82, -1.42, 1.99)), (c2 + .42, (2.00, -1.56, 2.07)), (v + .32, (2.28, -2.48, 2.98)), (D + .5, (2.36, -2.40, 3.10))]),
           track([(0, (.06, -.20, 1.27)), (c2 + .42, (.08, -.21, 1.21)), (v + .32, (.32, 0, .92)), (D + .5, (.36, .05, .85))]), 45, 6.3, lambda t: (.02, -.22, 1.35), shake=.003, kick=lambda t: jolt(t, c + .07, .010) + jolt(t, c2 + .07, .010))


def shot_arrive(D, E):
    a, g = E["arrive"], E["grip"]; dz = lambda t: .42 + 2.6 * (1 - smooth(a - 1.1, a + .2, t)) - .42 * smooth(a + .2, g - .55, t) + ring(t - g + .55, .010, 4, 6)
    touch, tug = g + .36, g + 1.05                                               # both blades press on the rollers from touch to the end
    op = lambda t: 1.3 * (1 - smooth(g - .06, touch, t)); lift = lambda t: .012 * abs(ring(t - touch, 1., 6, 5)) + .008 * smooth(tug, tug + .1, t) * (1 - smooth(tug + .5, tug + .8, t)) * abs(math.sin(9 * t))
    # once gripped, a short test tug: blades, rollers and floor door move as one piece, and the latched hook stops them
    sl = lambda t: .017 * smooth(tug, tug + .14, t) * (1 - smooth(tug + .55, tug + .85, t)) + ring(t - tug - .14, .003, 7, 8)
    pos = lambda t: max(0, sl(t)); shaft_set(lift, pos)
    r = cabin(lift, pos, op, lambda t: (0, -.32, dz(t)), True, lambda t: -4.5 * smooth(g - .15, touch, t) + 60 * pos(t), 34, 1.0); blade_lining(r, lift, op, pos)
    p = person((-.50, -.72, 0), yaw=math.pi - .9, parent=r, **RIDER); p.pose((-.1, .22), (-.2, .25)); bake(p.head, rot=lambda t: (-.10 * smooth(a, a + .5, t), 0, -.35 * smooth(g - .3, g + .3, t))); p.blink((.9, 2.4, 3.9))
    shaft_lights(1.05)
    # warm accent on the grip, flaring at contact; a second small lamp keeps the waiting hook readable
    l = point((.325, -.80, 1.34), 0, (1, .72, .42), .08); bake_energy(l, lambda t: 6 * smooth(a, g - .4, t) + 8 * math.exp(-((t - touch) / .20) ** 2))
    hl = point((.10, -.70, 2.10), 0, (1, .76, .50), .08); bake_energy(hl, lambda t: 5 * smooth(touch + .3, tug + .2, t))
    # specks squeezed out where the blades meet the rims
    rnd = random.Random(12)
    for i in range(20):
        sg = -1 if i % 2 else 1; x, q, s = .3245 + sg * .212, rnd.uniform(.4, 2.7), rnd.uniform(.15, .45); o = ball(rnd.uniform(.002, .004), (x, -.20, 1.18), mat("emit", (1, .72, .40), emit=3), n=8)
        bake(o, loc=lambda t, x=x, q=q, s=s: (lambda u: (x + s * math.cos(q) * u, -.20 - .2 * s * u, 1.18 + s * math.sin(q) * u - 1.0 * u * u))(max(0, t - touch)), scale=lambda t: (1, 1, 1) if touch <= t < touch + .7 else (0, 0, 0))
    dust((-.1, -.6, 1.8), (.7, .3, .8), 20, size=.0035, rise=.06)
    # straight in front of the grip from before the contact until the end, so no parallax opens a false gap
    camera(track([(0, (.95, -4.75, 2.25)), (a + .25, (.85, -4.35, 2.05)), (g - .35, (.335, -1.80, 1.36)), (tug - .05, (.325, -1.64, 1.27)), (D + .2, (.330, -1.98, 1.46))]),
           track([(0, (0, -.4, 1.75)), (a + .25, (.05, -.3, 1.30)), (g - .35, (.325, 0, 1.17)), (tug - .05, (.325, 0, 1.12)), (D + .2, (.310, 0, 1.38))]), 45, 5.0, lambda t: (.3, -.18, 1.20), shake=.002, kick=lambda t: jolt(t, touch - .03, .006) + jolt(t, tug + .13, .004))


def shot_lift(D, E):
    p, u = E["pull"], E["lift"]
    lift = lambda t: max(0, .015 * smooth(.02, p, t) + .06 * smooth(p, u, t) + (LIFT - .075) * smooth(u - .02, u + .38, t) + ring(t - u - .38, .035, 4, 6))
    op = lambda t: .45 * (1 - smooth(-.15, p - .05, t)); sl = lambda t: .075 * smooth(u + .68, D + .15, t); shaft_set(lift, sl)
    # only the lower half of the car doors is kept, so the grip stays in full view
    for sg in (-1, 1): e = empty((sg * .003, -.33, 0)); leaf(e, sg, 1.0, True); bake(e, loc=lambda t, sg=sg: (sg * (.003 + sl(t)), -.33, 0))
    m = empty((LX, 0, LZ)); m.scale = (S, S, S); blades(m, lift, op, lambda t: sl(t) / S)
    shaft_lights(.85, (1, .80, .58)); point((-.35, -.85, 1.0), 13, (1, .58, .24), .12); point((.95, -.75, 1.25), 7, (1, .66, .34), .12)
    l = point((-.05, -.55, 2.2), 0, (1, .80, .60), .06); bake_energy(l, lambda t: 1.5 + 6 * smooth(u, u + .3, t))
    # specks thrown off the catch as the hook leaves it
    rnd = random.Random(8)
    for i in range(16):
        q, s = rnd.uniform(.3, 2.8), rnd.uniform(.25, .7); o = ball(rnd.uniform(.002, .0045), (-.01, -.08, 1.89), mat("emit", (1, .72, .40), emit=3), n=8)
        bake(o, loc=lambda t, q=q, s=s: (lambda w: (-.01 + s * math.cos(q) * w, -.08 - .25 * s * w, 1.89 + s * math.sin(q) * w - 1.1 * w * w))(max(0, t - u - .05)), scale=lambda t: (1, 1, 1) if u + .05 <= t < u + .9 else (0, 0, 0))
    dust((.3, -.5, 1.6), (.4, .3, .5), 18, size=.003)
    camera(track([(0, (-.42, -1.50, 1.00)), (D + .3, (-.62, -1.62, 1.22))]), track([(0, (.30, 0, 1.47)), (u + .45, (.27, 0, 1.64)), (D + .5, (.24, 0, 1.68))]), 45, 4.0, lambda t: (.25, -.10, lerp(1.25, 1.85, smooth(p, u + .3, t))), shake=.002, kick=lambda t: jolt(t, u + .36, .004))


def shot_drag(D, E):
    d, o = E["drag"], E["open"]; sl = lambda t: .022 * smooth(d - .62, d - .40, t) + .535 * smooth(d - .12, D - .12, t)
    lift = lambda t: LIFT + ring(t - d + .1, .02, 5, 5); shaft_set(lift, sl, True)
    r = cabin(lift, sl, lambda t: 0., None, False, lambda t: 5.5 * smooth(-.2, d, t) + 16.1 * sl(t), 30, 1.0); blade_lining(r, lift, lambda t: 0., sl)
    # both sills reach towards each other: one level passage with only a narrow slit left between car and landing
    box((1.36, .165, .05), (0, -.2355, -.029), BRASS(), None, .005)
    for y in (-.28, -.235, -.19): box((1.34, .008, .006), (0, y, -.003), DARK(), None, 0)
    box((1.36, .17, .05), (0, -.036, -.027), OAK(), None, .005); box((1.36, .02, .054), (0, -.112, -.026), BRASS(), None, .004)
    box((1.36, .115, .05), (0, .3255, -.027), OAK(), None, .004)
    # the hall that waits behind the doors
    box((1.9, 2.1, .02), (0, 1.75, .012), mat("vinyl", (.10, .36, .40), .9), None, .005); box((1.7, 1.9, .02), (0, 1.75, .016), mat("vinyl", (.78, .60, .36), .9), None, .005)
    lathe([(.11, 0), (.17, .26), (.18, .30), (.15, .30)], mat("vinyl", (.75, .62, .42), .5), None, (1.15, 2.45, 0), n=30)
    for i in range(8): q = i * .785; ball(.14, (1.15 + .16 * math.cos(q), 2.45 + .16 * math.sin(q), .50 + .10 * (i % 3)), mat("vinyl", (.08, .30, .16), .5), None, (.35, .12, 1.7), (.35 * math.sin(q), .45 * math.cos(q), q), 14)
    f = person((.10, 2.12, .03), yaw=.03, **HERO); up = lambda t: smooth(o - .15, o + .30, t)
    bake(f.root, loc=lambda t: (.10, 2.12 - .12 * smooth(o + .1, D + .2, t), .03 + .06 * abs(math.sin(9 * max(0, t - o))) * (1 - smooth(o + .3, o + .7, t))))
    bake(f.head, rot=lambda t: (-.26 - .22 * up(t), 0, .06 * math.sin(3 * t))); f.arms(lambda t: (-.2 - .9 * up(t), .22 + 1.0 * up(t))); f.blink((.5, o + .05)); f.brow(lambda t: (.03 * up(t), .05))
    beam = area((0, -.12, 1.52), (0, 1.6, .5), 0, (1, .60, .24), .7); bake_energy(beam, lambda t: 4 + 150 * smooth(0, .5, sl(t)))
    floor_glow = point((0, .85, .60), 0, (1, .58, .22), .25); bake_energy(floor_glow, lambda t: 18 * smooth(.02, .5, sl(t)))
    face = point((.10, 1.35, 1.45), 0, (1, .66, .32), .20); bake_energy(face, lambda t: 3 + 15 * smooth(.05, .5, sl(t)))
    # warm lamp that travels with the grip, and one that stays on the motor
    spot = point((.32, -.85, 1.50), 0, (1, .74, .42), .07); bake(spot, loc=lambda t: (.32 + sl(t), -.85, 1.50)); bake_energy(spot, lambda t: 9 + 6 * math.exp(-((t - d) / .25) ** 2))
    point((-.50, -1.10, 2.35), 11, (1, .80, .56), .10)
    area((-1.6, -1.6, 4.9), (0, 0, 1.4), 200, (1, .86, .70), 1.2); area((2.2, -1.0, 4.4), (0, .3, 1.2), 115, (.55, .77, 1), 1.5); area((.3, 3.0, 4.0), (0, 1.9, .3), 120, (1, .84, .64), 1.4)
    dust((0, .4, 2.0), (.7, .8, .8), 22, size=.005)
    # flatter and closer than a plan view: the look passes under the belt onto blades and rollers, with the whole motor on the left
    camera(track([(0, (.02, -2.78, 4.88)), (d, (.05, -2.80, 4.92)), (D + .3, (.20, -2.95, 5.08))]), track([(0, (.02, -.06, 1.32)), (d, (.05, -.06, 1.32)), (D + .3, (.14, -.05, 1.34))]), 45, 5.6, lambda t: (.3 + sl(t), -.18, 1.35), shake=.004, kick=lambda t: jolt(t, d - .42, .008))


def shot_switch(D, E):
    s, h, w = E["shut"], E["seat"], E["wait"]; r1, r2, r3 = h + 1.45, h + 1.80, h + 2.28        # replay: hook up, stone in, hook comes down on it
    bnc = lambda t, a, k: k * math.exp(-9 * (t - a)) * abs(math.sin(20 * (t - a))) if t > a else 0
    # .394 is the angle at which the underside of the hook rests on the stone
    lift = lambda t: max(0, LIFT - .18 * smooth(s, s + .28, t) - .24 * smooth(h - .03, h + .05, t) + .50 * smooth(r1, r2 - .02, t) - .106 * smooth(r3 - .12, r3, t) + bnc(t, h + .05, .03) + bnc(t, r3, .05) + .05 * smooth(r3 + .42, r3 + .56, t) * (1 - smooth(r3 + .60, r3 + .67, t)) + bnc(t, r3 + .67, .025))
    sl = lambda t: max(0, .30 * (1 - smooth(-.25, s, t)) + ring(t - s, .004, 6, 8) * (1 if t < s + 1 else 0))
    op = lambda t: clamp(smooth(s, s + .2, t) - smooth(r1 - .15, r1, t) + smooth(r3 - .2, r3 - .05, t))
    root = shaft_set(lift, sl); c = cabin(lift, sl, op, None, True, lambda t: 24 * sl(t), 38)
    # charcoal stone: rolls in from the left, stops on the catch and carries the hook
    size = (.19, .20, .125); q, dur = r2 - .30, .46
    peb = ball(1, (-.65, -.06, .025), mat("concrete", (.040, .042, .048), .85, scale=5), root, size, n=26); k = lambda t: clamp((t - q) / dur)
    hop = lambda t: .035 * abs(math.sin(math.pi * clamp((t - q - dur) / .16))) if t > q + dur else 0
    bake(peb, loc=lambda t: (lerp(-2.4, -.65, k(t)), -.70 + .64 * k(t) ** 3, .025 + .30 * (1 - k(t)) ** 2 + hop(t)), rot=lambda t: (0, -7 * (1 - k(t)), 2 * (1 - k(t))), scale=lambda t: (0, 0, 0) if t < q else size)
    p = person((-.36, -.74, 0), yaw=math.pi - .9, parent=c, **RIDER); bake(p.head, rot=lambda t: (-.42 * smooth(w - .5, w - .05, t), 0, .10 * math.sin(2.2 * t))); p.arms(lambda t: (-.15 - .35 * smooth(w - .1, w + .3, t), .22 + .5 * smooth(w - .1, w + .3, t))); p.blink((w - .2, w + .4))
    shaft_lights(1.05); point((-.10, -.75, 2.25), 6, (1, .86, .70), .10); point((.55, -.85, 1.95), 4.5, (.55, .80, 1), .12)
    dust((0, -.5, 1.8), (.4, .3, .4), 20, size=.003)
    # one macro framing for the good latch and for the failed one; the pull back only comes after the hold
    camera(track([(0, (.72, -2.10, 2.75)), (h - .08, (.34, -1.42, 2.08)), (r1, (.24, -1.38, 2.05)), (r3 + .2, (.12, -1.33, 2.02)), (w - .62, (.06, -1.30, 2.00)), (w + .10, (.70, -3.70, 2.20)), (D + .3, (.62, -3.50, 2.14))]),
           track([(0, (.05, 0, 1.66)), (h - .08, (-.04, 0, 1.76)), (r1, (-.06, 0, 1.79)), (r3 + .2, (-.075, 0, 1.81)), (w - .62, (-.08, 0, 1.81)), (w + .10, (-.10, -.3, 1.32)), (D + .3, (-.08, -.3, 1.36))]), 45, 4.0, lambda t: (-.03, -.07, 1.90), shake=.002,
           kick=lambda t: jolt(t, s, .005) + jolt(t, h + .05, .006) + jolt(t, r3, .005) + jolt(t, r3 + .67, .003))


def shot_close(D, E):
    p, g = E["press"], E["ride"]; down = lambda t: smooth(p - .06, p + .05, t) * (1 - smooth(p + .32, p + .50, t)); end = D - .10
    lift = lambda t: 0.; sl = lambda t: .004; landing(lift, sl, down)
    f = person((-1.36, -.74, .0), yaw=math.pi, **HERO); capsule(.029, .025, .10, (0, 0, -.36), mat("vinyl", (.78, .45, .30), .42), f.arm["L"])
    ry = lambda t: -.70 + .095 * smooth(-.1, p + .05, t) - .11 * smooth(p + .32, p + .60, t); bake(f.root, loc=lambda t: (-1.36, ry(t), 0))
    f.arms(lambda t: {"L": (-1.571 + .9 * smooth(p + .65, p + 1.2, t), .0), "R": (-.10, .22)}); bake(f.head, rot=lambda t: (0, 0, -.7 * smooth(p + .5, p + 1.1, t))); f.blink((p + .4, 2.2))
    halo = point((-1.10, -.27, .97), 0, (1, .52, .14), .04); bake_energy(halo, lambda t: 1.4 * smooth(p, p + .08, t) * (1 - .8 * smooth(1.6, 2.4, t)))
    near = point((-.62, -.72, 1.35), 0, (1, .86, .70), .12); bake_energy(near, lambda t: 7 * (1 - smooth(1.0, 1.8, t)))
    # the called car climbs behind the doors, motor and blades first; it stays below the framing of the first image
    dz = lambda t: lerp(-2.75, -.72, smooth(g - 1.0, end - .2, t))
    c = car(lift, lambda t: 0., lambda t: 1., lambda t: (0, .42, dz(t)), "full", "RB", True, (0, .42, -2.75), lambda t: 7 * t, False, 40)
    for x in (.525, .835): box((.016, .19, .74), (-x, .13, 1.26), GREY(), c, .004); [pin(.018, .03, -x, .045, z, BRASS(), c, 16) for z in (.98, 1.52)]
    for z in (.98, 1.52): box((.40, .02, .035), (-.68, .035, z), DARK(), c, .006)
    dust((.9, .9, .8), (.5, .7, 1.0), 22, size=.005, rise=.10); dust((0, -.45, 1.55), (.3, .25, .4), 22, size=.0022, rise=.02)
    camera(track([(0, (-.64, -.94, 1.15)), (p + .42, (-.72, -.82, 1.09)), (g - .10, (2.28, -2.80, 2.32)), (end - .88, (2.12, -2.62, 2.18)), (end, HL)]),
           track([(0, (-1.09, -.17, .90)), (p + .42, (-1.12, -.15, .89)), (g - .25, (.36, .1, 1.12)), (end - .88, (.36, .1, 1.18)), (end, HT)]), 45, 4.0,
           lambda t: vlerp(vlerp((-1.135, -.16, .90), (.35, 0, 1.3), smooth(p + .5, g - .3, t)), (0, -.09, 1.6), smooth(end - .8, end, t)), shake=.0015, kick=lambda t: jolt(t, p + .04, .002))

def grip_blades(root, lift, opening, slide=None, gap=.18):
    """Broad mid-grey blades of the car door, in lock coordinates. Their front is level with the rollers, so contact reads from the car side.
    opening 1 = well clear of the rollers, 0 = pressed on both outer rims."""
    M = mat("metal", (.30, .33, .37), .42); g = empty((0, 0, 0), root)
    if slide: bake(g, loc=lambda t: (slide(t), 0, 0))
    a, b = empty((-.597, 0, 0), g), empty((.277, 0, 0), g)
    bake(a, loc=lambda t: (-.597 - gap * opening(t), 0, 0)); bake(b, loc=lambda t: (blade_of(lift(t)) + .032 + gap * opening(t), 0, 0))
    for e, sg in ((a, -1), (b, 1)):
        box((.10, .165, 1.30), (0, -.2525, -1.27), M, e, .012)
        box((.022, .03, 1.10), (sg * .030, -.340, -1.27), DARK(), e, .005)
        for z in (-1.76, -.74):
            box((.10, .24, .10), (0, -.44, z), M, e, .012); pin(.042, .05, 0, -.58, z, BRASS(), e, 20); pin(.020, .03, 0, -.612, z, DARK(), e, 6)
        for z in (-1.12, -1.62): pin(.020, .03, -sg * .012, -.340, z, BRASS(), e, 6)
    for z in (-1.76, -.74): box((1.33, .035, .055), (-.135, -.555, z), DARK(), g, .01)
    return g

def cabin(lift, sl, opening, move=None, roof=True, spin=None, lamp=34, h=DH):
    """The toy car seen from inside the shaft, with unglazed door frames and broad blades, so that the grip is in plain view.
    roof=True: left half of the roof with ropes. roof=False: roof lifted off, only a slim header with the door motor. h = height at which the door panels are cut."""
    r = empty((0, -.32, 0)); H = 1.66
    if move: bake(r, loc=move)
    box((1.70, 1.30, .10), (0, -.67, -.07), DARK(), r, .015); box((1.74, .05, .12), (0, -.02, -.07), BRASS(), r)
    for i in range(6):
        for j in range(4): box((.262, .285, .02), (-.67 + i * .268, -.18 - j * .30, -.012), PLAST() if (i + j) % 2 else HANG(), r, .004)
    for sg in (-1, 1):
        for y in (-.05, -1.29): box((.05, .05, H), (sg * .835, y, H / 2), BRASS(), r, .01)
        box((.04, 1.22, H), (sg * .835, -.67, H / 2), WALLC(), r, .008); box((.03, 1.20, .62), (sg * .812, -.67, .33), OAK(), r, .008)
        tube([(sg * .80, -.16, .82), (sg * .75, -.18, .82), (sg * .75, -1.16, .82), (sg * .80, -1.18, .82)], .016, BRASS(), r, 10)
        for z in (H - .05, .02): box((.14, .10, .14), (sg * .92, -.63, z), DARK(), r, .015)
    if roof:
        box((.74, 1.24, .05), (-.49, -.70, H + .02), HANG(), r, .01); box((.74, .03, .08), (-.49, -1.33, H + .02), BRASS(), r, .008)
        box((.02, 1.24, .056), (-.12, -.70, H + .02), BRASS(), r, .004)
        box((.52, .60, .025), (-.46, -.70, H - .02), mat("emit", (1, .70, .36), emit=3.2), r, .01)
        box((.50, .14, .08), (-.40, -.78, H + .09), STEEL(), r, .012)
        for i in range(3): cyl(.012, 6.0, (-.32 - .08 * i, -.78, H + 3.1), GREY(), r, n=10); cyl(.024, .10, (-.32 - .08 * i, -.78, H + .17), BRASS(), r, n=6)
    # door motor, belt and flywheel
    xb = -.17 if roof else .66
    if roof: box((xb + .86, .16, .05), ((xb - .86) / 2, -.13, H + .025), STEEL(), r, .01)
    else: box((1.72, .045, .05), (0, -.07, H + .025), STEEL(), r, .008); box((.12, .14, .04), (-.66, -.13, H + .03), DARK(), r, .008)
    pin(.095, .30, -.66, -.27, H + .15, TEAL(), r, 32)
    for i in range(5): pin(.104, .014, -.66, -.38 + i * .05, H + .15, DARK(), r, 32)
    box((.22, .24, .04), (-.66, -.27, H + .065), DARK(), r, .01); box((.07, .10, .06), (-.56, -.30, H + .20), BRASS(), r, .01)
    turn = spin or (lambda t: sl(t) / .062)
    for x, rr in ((-.66, .062), (xb, .045)):
        e = empty((x, -.07, H + .13), r); gear(rr, .05, 14, BRASS(), e); pin(.018, .09, 0, 0, 0, DARK(), e, 6); box((rr * 1.5, .054, .012), (0, 0, 0), DARK(), e, .003); bake(e, rot=lambda t, rr=rr: (0, turn(t) * .062 / rr, 0))
        if x == xb: box((.03, .04, .14), (x, -.11, H + .08), STEEL(), r, .006)
    for sg in (-1, 1): box((xb + .66, .030, .009), ((xb - .66) / 2, -.07, H + .13 + sg * .055), RUBBER(), r, .002)
    fw = empty((-.66, -.27, H + .275), r); cyl(.115, .025, (0, 0, 0), GREY(), fw); cyl(.028, .06, (0, 0, -.005), BRASS(), fw, n=6)
    for i in range(3): box((.20, .022, .012), (0, 0, .016), BRASS(), fw, .003, (0, 0, 1.0472 * i))
    bake(fw, rot=lambda t: (0, 0, turn(t)))
    # door panels: brass frame and walnut foot, no pane
    w = .61
    for sg in (-1, 1):
        e = empty((sg * .003, 0, 0), r); bake(e, loc=lambda t, sg=sg: (sg * (.003 + sl(t)), 0, 0))
        for x in (.02, w - .02): box((.034, .04, h), (sg * x, 0, h / 2), BRASS(), e, .008)
        for z in (.05, h - .025): box((w - .01, .038, .05), (sg * w / 2, 0, z), BRASS(), e, .008)
        box((w - .02, .03, .30), (sg * w / 2, 0, .20), WALNUT(), e, .006)
        for x in (.05, w - .05): pin(.011, .05, sg * x, 0, h - .025, DARK(), e, 6)
        if not roof:                                                             # drive arm from the belt down to the panel: right on the upper run, left on the lower
            zt = H + .13 + sg * .055; box((.026, .016, zt - h + .05), (sg * .05, -.030, (zt + h - .05) / 2), GREY(), e, .004); box((.05, .06, .03), (sg * .05, -.055, zt), BRASS(), e, .005)
    m = empty((LX, .32, LZ), r); m.scale = (S, S, S); grip_blades(m, lift, opening, lambda t: sl(t) / S)
    point((-.35, -.72, 1.42), lamp, (1, .62, .28), .16, r); point((.35, -.62, .75), lamp * .35, (1, .62, .28), .16, r)
    return r

def shaft_drop(y=2.20, top=.80, step=.55, n=12):
    """Far shaft wall with concrete ledges that repeat downwards and sink into darkness: makes the depth readable. Hides the rails behind it."""
    box((4.6, .10, 3.4), (.825, y, top + 1.7), DEEP(), None, 0)
    for i in range(n):
        k, z = math.exp(-.42 * i), top - i * step
        box((4.6, .10, step), (.825, y, z - step / 2), mat("concrete", vlerp((.004, .012, .017), (.10, .27, .30), k), .9, scale=3), None, 0)
        box((4.6, .30, .11), (.825, y - .18, z), mat("paint", vlerp((.006, .016, .020), (.38, .43, .40), k), .6), None, .012)
        if i < 5:
            for x in (-.07, .07, .90, 1.50, 2.10): pin(.024, .03, x, y - .335, z, BRASS(), None, 6)

def blade_lining(r, lift, opening, sl):
    """Bright linings on the inner faces of the cabin's two blades. At opening 0 they press slightly into the roller rims, so the contact is visible.
    r = the cabin root; same law of motion as grip_blades."""
    m = empty((LX, .32, LZ), r); m.scale = (S, S, S); g = empty((0, 0, 0), m); bake(g, loc=lambda t: (sl(t) / S, 0, 0))
    L = mat("paint", (.82, .86, .88), .4); a, b = empty((-.544, 0, 0), g), empty((.224, 0, 0), g)
    bake(a, loc=lambda t: (-.544 - .18 * opening(t), 0, 0)); bake(b, loc=lambda t: (blade_of(lift(t)) - .021 + .18 * opening(t), 0, 0))
    for e, sg in ((a, -1), (b, 1)):
        box((.030, .17, 1.28), (0, -.268, -1.27), L, e, .006)
        box((.075, .012, .030), (sg * .040, -.346, -.655), L, e, .004); box((.075, .012, .030), (sg * .040, -.346, -1.885), L, e, .004)
    # longer guide bars, so that the blades stay carried when they stand wide open
    for z in (-1.76, -.74): box((1.82, .028, .045), (-.135, -.555, z), DARK(), g, .006)
    return m
