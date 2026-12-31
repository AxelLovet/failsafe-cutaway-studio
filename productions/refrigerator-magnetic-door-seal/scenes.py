"""Scenes of refrigerator-magnetic-door-seal, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
W, H, C, G, T = .66, 1.5, .62, .10, .12          # fridge: width, height, depth, gasket depth, door thickness
ZC = .08 + H / 2                                 # height of the middle of the door
QUARTER = math.pi / 2
AX = (QUARTER, 0, 0)                             # turns a cylinder so that its axis runs along Y
SKY = (.30, .55, .85)

EN = lambda: mat("paint", (.80, .69, .50), .35)
LIN = lambda: mat("paint", (.84, .82, .74), .4)
FOAM = lambda: mat("concrete", (.78, .52, .20), .9, scale=14)
CHROME = lambda: mat("metal", (.74, .77, .80), .14)
RUBBER = lambda: mat("vinyl", (.60, .57, .50), .6)
PLUNGE = lambda: mat("vinyl", (.88, .80, .62), .45)
PET = lambda: mat("paint", (.03, .15, .18), .4)
MINT = lambda: mat("paint", (.30, .56, .47), .3)
WOOD = lambda: mat("wood", (.42, .21, .085), .5, scale=4)
WOOD2 = lambda: mat("wood", (.24, .11, .045), .55, scale=4)


# --- small helpers -----------------------------------------------------------
def tents(o, times):
    """Cross-fade the shape keys of o so that key i is fully on at times[i]."""
    n = len(times)
    def tent(i):
        def f(t):
            if t <= times[i - 1]: return 0.
            if t <= times[i]: return (t - times[i - 1]) / (times[i] - times[i - 1])
            if i == n - 1: return 1.
            return max(0., 1 - (t - times[i]) / (times[i + 1] - times[i]))
        return f
    bake_keys(o, [tent(i) for i in range(1, n)])

def cshape(x0, x1, z0, z1, r, w, n=6):
    """Frame open on its left side: section of a cabinet sliced on the camera side."""
    def side(xa, za, zb, q):
        lo = [(xa - q + q * math.cos(math.radians(-90 + 90 * i / n)), za + q + q * math.sin(math.radians(-90 + 90 * i / n))) for i in range(n + 1)]
        hi = [(xa - q + q * math.cos(math.radians(90 * i / n)), zb - q + q * math.sin(math.radians(90 * i / n))) for i in range(n + 1)]
        return lo + hi
    outer = [(x0, z0)] + side(x1, z0, z1, r) + [(x0, z1)]
    inner = [(x0, z0 + w)] + side(x1 - w, z0 + w, z1 - w, max(r - w, .006)) + [(x0, z1 - w)]
    return outer + inner[::-1]

def window(x, y, z, w, h, sky=SKY, glow=1.1, frame=None):
    F = frame or EN()
    box((w + .04, .02, h + .04), (x, y - .01, z), mat("emit", sky, emit=glow), None, 0)
    plate(rrect(w + .18, h + .18, .03), rrect(w, h, .02), .10, F, None, (x, y - .05, z), .01)
    box((.035, .05, h), (x, y - .05, z), F, None, .006); box((w, .05, .035), (x, y - .05, z + h * .12), F, None, .006)
    box((w + .26, .18, .04), (x, y - .10, z - h / 2 - .10), F, None, .01)

def jar(x, y, z, col, s=1.):
    lathe([(.05 * s, 0), (.065 * s, .015 * s), (.065 * s, .13 * s), (.045 * s, .16 * s)], mat("vinyl", col, .3), None, (x, y, z), n=20)
    lathe([(.05 * s, 0), (.05 * s, .03 * s), (.015 * s, .035 * s), (.015 * s, .055 * s)], BRASS(), None, (x, y, z + .155 * s), n=20)

def pendant(x, y, z, top=3.6, energy=40, s=1.):
    cyl(.010, top - z, (x, y, (top + z) / 2), DARK(), n=8)
    lathe([(.03 * s, .20 * s), (.06 * s, .17 * s), (.21 * s, .02 * s), (.22 * s, 0), (.20 * s, .01 * s), (.03 * s, .16 * s)], PET(), None, (x, y, z), n=28)
    ball(.055 * s, (x, y, z + .03 * s), mat("emit", (1, .62, .28), emit=9), n=14)
    point((x, y, z - .10 * s), energy, (1, .66, .34), .08)


# --- the new cream fridge, facing -Y, origin on the floor, free edge at x=-W/2 ----
def cabinet(root, cut=False, shelves=0):
    x0, x1, h2 = -W / 2, W / 2, H / 2
    if cut:
        prism(cshape(x0, x1, -h2, h2, .07, .022), C - .012, EN(), root, (0, C / 2 + .006, ZC), bevel=.004)
        prism(cshape(x0 + .003, x1 - .021, -h2 + .021, h2 - .021, .05, .042), C - .012, FOAM(), root, (0, C / 2 + .006, ZC), bevel=0)
        prism(cshape(x0, x1 - .062, -h2 + .062, h2 - .062, .03, .016), C - .012, LIN(), root, (0, C / 2 + .006, ZC), bevel=.003)
        prism(cshape(x0, x1 - .002, -h2 + .002, h2 - .002, .068, .076), .014, STEEL(), root, (0, .007, ZC), bevel=.002)
    else:
        plate(rrect(W, H, .07), rrect(W - .04, H - .04, .05), C - .012, EN(), root, (0, C / 2 + .006, ZC), .008)
        plate(rrect(W - .042, H - .042, .05), rrect(W - .156, H - .156, .03), C - .014, LIN(), root, (0, C / 2 + .007, ZC), .004)
        plate(rrect(W - .004, H - .004, .068), rrect(W - .15, H - .15, .035), .014, STEEL(), root, (0, .007, ZC), .002)
    prism(rrect(W - .01, H - .01, .065), .03, EN(), root, (0, C + .014, ZC), bevel=.006)
    prism(rrect(W - .16, H - .16, .03), .012, LIN(), root, (0, C - .012, ZC), bevel=.003)
    for x in (-.25, .25):
        for y in (.09, .53): cyl(.032, .08, (x, y, .04), DARK(), root, n=14)
    box((W - .10, .02, .05), (0, .05, .05), DARK(), root, .004)
    top = .08 + H
    box((.10, .30, .016), (W / 2 - .055, -.05, top + .010), STEEL(), root, .005); cyl(.020, .06, (W / 2 - .02, 0, top + .03), BRASS(), root, n=16)
    for y in (.04, .08): cyl(.010, .02, (W / 2 - .07, y, top + .022), BRASS(), root, n=6)
    for z in (.30, .83, 1.36): cyl(.020, .15, (W / 2 + .014, 0, z), STEEL(), root, n=16); cyl(.013, .19, (W / 2 + .014, 0, z), BRASS(), root, n=12)
    for i in range(shelves):
        z = .50 + i * .42
        for y in (.10, .50): cyl(.007, W - .17, (0, y, z), CHROME(), root, (0, QUARTER, 0), 8)
        for j in range(9): cyl(.004, .42, (-.22 + j * .055, .30, z + .006), CHROME(), root, AX, 6)

def hinge(root, af):
    e = empty((W / 2, 0, ZC), root); bake(e, rot=lambda t: (0, 0, af(t))); return e

def door(root, af, glow=False):
    """Door leaf turning on its hinge axis. af(t): opening angle."""
    e = hinge(root, af); f = -G - T
    prism(rrect(W, H, .07), T, EN(), e, (-W / 2, -G - T / 2, 0), bevel=.012)
    prism(rrect(W - .09, H - .09, .05), .02, EN(), e, (-W / 2, f - .006, 0), bevel=.008)
    plate(rrect(W - .008, H - .008, .066), rrect(W - .17, H - .17, .03), .010, STEEL(), e, (-W / 2, -G + .001, 0), .002)
    prism(rrect(W - .19, H - .19, .05), G + .03, LIN(), e, (-W / 2, .012 - (G + .03) / 2, 0), bevel=.012)
    for z in (.44, .47, .50): box((W - .22, .012, .012), (-W / 2, f - .018, z), CHROME(), e, .004)
    hx = -W + .075
    tube([(hx, f, .24), (hx, f - .055, .23), (hx, f - .072, .17), (hx, f - .072, -.03), (hx, f - .055, -.09), (hx, f, -.10)], .017, CHROME(), e, 14)
    for z in (.24, -.10): cyl(.030, .014, (hx, f - .020, z), BRASS(), e, AX, 18)
    for z in (-.62, -.36, .36, .62): cyl(.011, .008, (-W - .001, -G - T / 2, z), BRASS(), e, (0, QUARTER, 0), 12)
    if glow: box((.004, .10, H - .28), (-W + .092, -.045, 0), mat("emit", (1, .55, .20), emit=3.2), e, 0)
    return e

# (share of the door movement, y centre, thickness, inset, band width)
PLEATS = [(1., -.093, .017, .006, .080), (.75, -.085, .017, .018, .052), (.5, -.077, .017, .006, .080), (.25, -.069, .017, .018, .052), (0., -.061, .017, .006, .078)]
RED = (0., -.0275, .055, .015, .056)

def seal_part(e, part, near=True):
    f, y, th, ins, b = part; m = SAFE() if part is RED else RUBBER(); w, h = W - 2 * ins, H - 2 * ins
    if near: return plate(rrect(w, h, .058), rrect(w - 2 * b, h - 2 * b, .012), th, m, e, (-W / 2, y, 0), .004)
    return prism(cshape(-w / 2 + b * .9, w / 2, -h / 2, h / 2, .058, b), th, m, e, (-W / 2, y, 0), bevel=.003)

def seal(root, af, rf, near=True):
    """Bellows gasket with the rigid vermilion magnet frame; the frame turns by rf, the door by af."""
    for p in PLEATS + [RED]: seal_part(hinge(root, lambda t, p=p: lerp(rf(t), af(t), p[0])), p, near)

def near_strip(root, af, stuck, times):
    """Flexible free-edge run of the gasket. stuck(z, t) 0..1: how much this height still holds on to the cabinet."""
    e = hinge(root, af); zs = [-H / 2 + .02 + i * (H - .04) / 20 for i in range(21)]
    for p in PLEATS + [RED]:
        f, y, th, ins, b = p; x = -W + ins + b / 2
        paths = [[(x, y + (1 - f) * .62 * math.tan(af(tt)) * stuck(z, tt), z) for z in zs] for tt in times]
        tents(strap(paths, b, SAFE() if p is RED else RUBBER(), e, th, (1, 0, 0)), times)

def plunger(root, yf, z, x=0.):
    """Cream push rod on the cabinet's back wall. yf(t): position of its face, door side is negative."""
    e = empty((x, 0, z), root); bake(e, loc=lambda t: (x, yf(t), z)); P = PLUNGE()
    cyl(.075, .036, (0, .018, 0), P, e, AX, 30); cyl(.050, .022, (0, .046, 0), P, e, AX, 24); cyl(.022, .49, (0, .30, 0), P, e, AX, 18)
    cyl(.052, .15, (x, C - .10, z), BRASS(), root, AX, 26); cyl(.085, .022, (x, C - .030, z), STEEL(), root, AX, 28); cyl(.060, .020, (x, C - .175, z), STEEL(), root, AX, 26)
    for i in range(4): cyl(.011, .016, (x + .066 * math.cos(.785 + i * QUARTER), C - .046, z + .066 * math.sin(.785 + i * QUARTER)), BRASS(), root, AX, 6)
    s = spring(.038, .36, 8, STEEL(), .006, root, (x, C - .185, z), AX); bake(s, scale=lambda t: (1, 1, max(.1, (C - .185 - yf(t) - .056) / .36)))


# --- kitchen of the hook and of the ending ---------------------------------------
HOOK_C, HOOK_T = (-.33, -.82, 1.03), (.070, .04, .925)

def gap_hook(t): return .035 + .035 * smooth(-.4, .9, t) + .030 * smooth(.9, 1.4, t) + .135 * smooth(1.25, 2.5, t)

def kitchen_room():
    world((.10, .09, .07), .6, (.20, .19, .16)); w = 2.9
    box((9, 8, .1), (.5, -.4, -.05), WOOD(), None, 0)
    for i in range(16): box((.012, 8, .004), (-3 + i * .42, -.4, .001), WOOD2(), None, 0)
    box((9, .2, 5), (.5, w + .1, 2), mat("concrete", (.62, .46, .28), .85, scale=2), None, 0)
    box((.2, 8, 5), (-2.4, -.4, 2), mat("concrete", (.50, .36, .22), .85, scale=2), None, 0)
    for i in range(16):
        for j in range(4): box((.285, .03, .245), (-1.5 + i * .30, w - .012, 1.09 + j * .26), PET() if (i + j) % 3 else mat("paint", (.05, .21, .24), .35), None, .01)
    box((5.4, .05, .05), (.9, w - .03, 2.12), WOOD2(), None, .01)
    box((5.4, .58, .84), (1.0, w - .32, .46), PET(), None, .01); box((5.5, .66, .06), (1.0, w - .34, .91), WOOD(), None, .015)
    for i in range(8):
        x = -1.35 + i * .66; box((.58, .03, .66), (x, w - .62, .48), mat("paint", (.04, .18, .21), .4), None, .02); ball(.024, (x + .21, w - .655, .70), BRASS(), n=14)
    window(1.05, w - .03, 1.72, .80, .82)
    box((1.2, .24, .04), (2.35, w - .16, 1.78), WOOD(), None, .01)
    for i, c in enumerate([(.75, .52, .16), (.12, .38, .42), (.80, .72, .55), (.35, .48, .25)]): jar(1.95 + i * .22, w - .17, 1.80, c)
    lathe([(.11, 0), (.15, .02), (.14, .12), (.07, .20), (.02, .21), (.025, .24)], CHROME(), None, (.62, w - .36, .94), n=30)      # kettle
    tube([(.74, w - .36, 1.02), (.82, w - .36, 1.07), (.86, w - .36, 1.13)], .018, CHROME()); tube([(.52, w - .36, 1.10), (.54, w - .36, 1.23), (.70, w - .36, 1.23), (.72, w - .36, 1.10)], .013, WOOD2())
    lathe([(.07, 0), (.15, .08), (.16, .09), (.14, .09), (.06, .02)], EN(), None, (1.45, w - .36, .94), n=28)
    for i in range(3): ball(.05, (1.41 + i * .045, w - .38 + .03 * (i % 2), 1.045), mat("vinyl", (.80, .52, .10), .4), n=16)
    pendant(1.45, 1.55, 2.25, 4, 45)
    lathe([(.62, 0), (.64, .008), (.62, .016)], mat("vinyl", (.05, .20, .23), .9), None, (.95, .15, 0), n=48); lathe([(.46, .012), (.47, .02), (.44, .02)], mat("vinyl", (.70, .58, .38), .9), None, (.95, .15, 0), n=48)

def kitchen_scene(gap, stuck, times):
    """Fridge seen from the side, its front towards +X, near door edge in the plane y=0, hero at the handle."""
    kitchen_room(); root = empty((0, W / 2, 0), None, (0, 0, QUARTER)); af = lambda t: math.asin(clamp(gap(t) / .62, 0, .95))
    cabinet(root); door(root, af, glow=True); seal(root, af, af, near=False); near_strip(root, af, stuck, times)
    for z in (.42, 1.22): cyl(.014, .008, (-.030, -.002, z), BRASS(), None, AX, 14)
    box((.012, .008, H - .30), (-.075, -.003, ZC), CHROME(), None, .003)
    for z in (.50, .92, 1.30):
        l = point((-W / 2 + .105, -.02, z), 0, (1, .55, .20), .02, root); bake(l, loc=lambda t, z=z: (-W / 2 + .105, -.55 * gap(t) - .004, z)); bake_energy(l, lambda t: .50 * smooth(.0, .06, gap(t)) + .9 * smooth(.08, .22, gap(t)))
    l = point((-.22, W / 2, 1.05), 7, (1, .62, .28), .06); three_lights((.1, .1, .9), 1.5)
    area((1.05, 2.6, 1.8), (.6, 0, .8), 40, (.6, .8, 1), .8)
    h = person((.58, .36, 0), yaw=-1.2, **HERO); bake(h.root, loc=lambda t: (.58 + gap(t) * 1.06, .36, .012 * abs(math.sin(gap(t) * 22))))
    h.arms(lambda t: {"R": (-1.50 - .05 * smooth(0, .1, gap(t)), .05), "L": (-.25 - .5 * smooth(.05, .3, gap(t)), .28)})
    return h

def shot_hook(D, E):
    r = E["peel"] + .35; kitchen_room(); root = empty((0, W / 2, 0), None, (0, 0, QUARTER))
    af = lambda t: math.asin(clamp(hook_gap(t) / .62, 0, .95))
    def stuck(z, t):
        # the contact shrinks from above and from below until one last stretch lets go
        hi, lo = lerp(.40, .32, smooth(0, .9, t)), lerp(-1.2, .24, smooth(.05, 1.1, t))
        amp = 1 - smooth(r, r + .08, t) + ring(t - r - .08, -.06, 5, 6)
        return amp * smooth(lo - .17, lo, z) * (1 - smooth(hi, hi + .17, z))
    times = [0, .15, .3, .45, .6, .75, .9, 1.05, r - .05, r, r + .04, r + .08, r + .13, r + .18, r + .23, r + .30, r + .40, r + .6]
    cabinet(root); door(root, af); seal(root, af, af, near=False); hook_strip(root, af, stuck, times); hook_food()
    # hand of the hero stays on the chrome handle while the door turns
    grip = lambda t: (.585 * math.sin(af(t)) + .292 * math.cos(af(t)), W - .585 * math.cos(af(t)) + .292 * math.sin(af(t)))
    h = person((.66, .46, 0), yaw=-1.2, **HERO)
    bake(h.root, loc=lambda t: (grip(t)[0] + .275, grip(t)[1] + .331, .008 * abs(math.sin(hook_gap(t) * 22))))
    h.arms(lambda t: {"R": (-1.50, .05), "L": (-.25, .28)}); h.blink([1.2])
    # amber light inside the fridge, growing as the gap widens
    for x, y, z, e0 in ((-.33, .36, 1.44, 3.2), (-.36, .33, 1.06, 3.2), (-.33, .33, .60, 2.5)):
        l = point((x, y, z), 0, (1, .62, .27), .05); bake_energy(l, lambda t, e0=e0: e0 * (1 + .6 * smooth(r, r + .5, t)))
    l = area((-.46, .36, 1.22), (.30, .02, 1.16), 0, (1, .58, .22), .30); bake_energy(l, lambda t: 7 + 9 * smooth(r, r + .5, t))
    # daylight-bright kitchen light on the cabinet side, the strip and the door face
    area((-1.3, -2.7, 2.3), (.05, 0, 1.15), 120, (1, .90, .76), 1.1); area((2.7, -1.5, 2.1), (.25, .2, 1.15), 62, (1, .92, .82), 1.2)
    area((.9, 2.3, 2.6), (.1, .3, 1.5), 45, (.65, .82, 1), .9); area((-.6, .6, 3.2), (-1.4, 2.8, 1.8), 60, (1, .82, .58), 1.2)
    dust((.12, -.16, 1.2), (.22, .08, .35), 20, 3, (1, .75, .4), .0022, .02); k = lambda t: smooth(-.3, D + .1, t)
    camera(lambda t: vlerp((.84, -1.23, 1.40), (1.20, -1.52, 1.44), k(t)), lambda t: vlerp((.160, .03, 1.11), (.31, .05, 1.10), k(t)), 45, 5.6,
           lambda t: (.05 + .5 * (hook_gap(t) - .1), .02, 1.18), shake=.0012, kick=lambda t: .004 * math.exp(-9 * (t - r)) if t > r else 0)

def shot_close(D, E):
    g0 = E["tug"]; g1 = gap_hook(0)
    gap = lambda t: .40 * (smooth(g0, g0 + .75, t) - smooth(1.70, 2.55, t)) + g1 * smooth(2.95, D, t)
    def stuck(z, t):
        if t < 2.8: return 1 - smooth(.035, .065, gap(t))
        hi = lerp(1.0, .18, smooth(2.9, D, t)); return 1 - smooth(hi, hi + .14, z)
    times = [0, g0, g0 + .08, g0 + .12, g0 + .16, g0 + .20, g0 + .25, g0 + .35, 2.28, 2.33, 2.38, 2.43, 2.48, 2.56, 2.9, 3.1, 3.3, 3.5, 3.65, 3.8, 3.95, 4.08, D]
    h = kitchen_scene(gap, stuck, times); h.blink([.45, 1.9, 3.1], lambda t: 1 + .12 * smooth(g0, g0 + .2, t)); h.brow(lambda t: (.03 * smooth(g0, g0 + .3, t), -.08))
    bake(h.head, rot=lambda t: (.06 - .10 * smooth(g0, g0 + .3, t), 0, .32 * smooth(1.2, 1.6, t) * (1 - smooth(2.4, 2.8, t))))
    bake(h.body, rot=lambda t: (.05 * (smooth(g0 - .3, g0, t) - smooth(g0, g0 + .3, t)), 0, 0))
    dust((.6, -.6, 1.1), (.9, .5, .7), 20, 4, size=.004); k = lambda t: smooth(1.9, D, t); d = lambda t: smooth(0, 2.4, t)
    camera(lambda t: vlerp(vlerp((.75, -3.25, 1.22), (.50, -3.0, 1.15), d(t)), HOOK_C, k(t)), lambda t: vlerp(vlerp((.30, .2, .74), (.36, .2, .74), d(t)), HOOK_T, k(t)), 45, 4,
           lambda t: vlerp((.40, .1, 1.0), (.03 + .3 * g1, .02, .95), k(t)), shake=.0006)


# --- push from inside: workshop --------------------------------------------------
def workshop():
    world((.14, .10, .06), .65, (.24, .19, .13)); w = 2.6
    box((10, 8, .1), (0, -.6, -.05), WOOD2(), None, 0); box((10, .2, 5), (0, w + .1, 2), mat("concrete", (.50, .33, .17), .85, scale=2), None, 0)
    for i in range(15): box((.36, .04, 1.15), (-2.7 + i * .385, w - .02, .60), WOOD(), None, .012)
    box((6, .08, .06), (0, w - .04, 1.20), WOOD2(), None, .012); box((1.15, .04, .95), (.98, w - .02, 1.85), mat("wood", (.60, .40, .20), .6, scale=5), None, .01)
    for i in range(4):                                                             # spanners
        x = .60 + i * .16; L = .38 - i * .05; box((.035, .02, L), (x, w - .06, 1.98), CHROME(), None, .006)
        plate(rrect(.09, .09, .044), rrect(.05, .05, .024), .022, CHROME(), None, (x, w - .06, 1.98 + L / 2 + .03), .003); cyl(.008, .06, (x, w - .05, 1.98 + L / 2 + .055), BRASS(), None, AX, 8)
    box((.035, .035, .42), (1.32, w - .07, 1.86), WOOD(), None, .012); box((.17, .06, .07), (1.32, w - .07, 2.08), DARK(), None, .015)
    window(-.95, w - .02, 1.92, .85, .85, (.95, .70, .38), 1.0, WOOD2())
    box((1.6, .30, .04), (.95, w - .18, 1.32), WOOD(), None, .01)
    for i, c in enumerate([(.10, .34, .36), (.78, .66, .46), (.70, .44, .10), (.08, .25, .32), (.60, .52, .40)]): jar(.38 + i * .25, w - .2, 1.34, c, 1.15)
    box((.9, .60, .06), (1.75, 1.7, .72), WOOD(), None, .012)
    for x in (1.38, 2.12): box((.07, .5, .70), (x, 1.7, .35), WOOD2(), None, .01)
    for i in range(3): plate(rrect(.55, .40, .03), rrect(.53, .38, .025), .02, CHROME(), None, (-1.25 + i * .06, 1.9 - i * .10, .24), .002)
    pendant(.15, 1.7, 2.35, 4.4, 40)

def tray(x, y):
    """Foreground bench corner with screws and a coil of gasket."""
    box((.9, .34, .05), (x, y, .20), WOOD(), None, .015)
    for a in (-.35, .35): box((.05, .28, .19), (x + a, y, .09), WOOD2(), None, .01)
    for i in range(7): cyl(.016, .05, (x - .30 + i * .075, y + .06 * math.sin(i * 2.1), .25), BRASS(), None, n=6)
    for i in range(3): tube([(x + .28 + .09 * math.cos(q * .524), y + .09 * math.sin(q * .524), .24 + i * .03) for q in range(13)], .014, RUBBER())

def shot_push(D, E):
    workshop(); s, r = E["shove"] + .16, E["release"]; root = empty((0, W / 2, 0), None, (0, 0, QUARTER))
    small = lambda t: .030 * smooth(s, s + .25, t) + .022 * smooth(1.05, 1.3, t) + .030 * smooth(1.65, r, t) + .0022 * wob(t, 3, 14) * smooth(s, s + .3, t) * (1 - smooth(r, r + .1, t))
    af = lambda t: max(0, small(t)) + 1.20 * smooth(r - .02, r + .85, t); rf = lambda t: 0. if t < r else af(t) * smooth(r, r + .07, t)
    cabinet(root, cut=True); door(root, af); seal(root, af, rf)
    yf = lambda t: lerp(.085, .013, smooth(.0, s, t) ** 2) if t < s else max(-.10, .013 - .33 * math.tan(min(1.2, af(t)))) + .10 * smooth(r + .45, D, t)
    plunger(root, yf, .95)
    for z in (.42, 1.30):
        for x in (-.50, -.14): cyl(.012, .03, (x, .565, z), CHROME(), None, AX, 10)                                                # empty shelf supports
    lathe([(.02, 0), (.05, -.015), (.045, -.05), (.001, -.065)], mat("emit", (1, .68, .35), emit=5), None, (-.32, .33, 1.49), n=20)
    point((-.30, .20, 1.36), 9, (1, .70, .38), .06); three_lights((0, 0, .85), 1.55); tray(.62, -.72)
    dust((.1, -.4, 1), (.7, .4, .6), 22, 2, size=.004); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.75, -2.55, 1.35), (.25, -3.25, 1.18), k(t)), lambda t: vlerp((-.17, .2, .80), (.09, .2, .74), k(t)), 45, 4, lambda t: (0, .05, .95), shake=.003, kick=lambda t: .010 * math.exp(-7 * (t - r)) if t > r else 0)


# --- the old latch ----------------------------------------------------------------
def shot_old(D, E):
    world((.18, .16, .11), .7, (.30, .30, .26)); s, q = E["snapshut"] - .05, E["locked"]
    box((12, .2, 9), (0, 3.2, 1), mat("concrete", (.72, .52, .22), .85, scale=2), None, 0); box((12, 9, .1), (0, 0, -3.0), WOOD(), None, 0)
    for i in range(9):
        for j in range(7): box((.38, .04, .38), (-2.6 + i * .40, 3.08, -2.6 + j * .40), mat("paint", (.80, .72, .54), .35) if (i + j) % 2 else mat("paint", (.32, .52, .56), .35), None, .015)
    window(-1.35, 3.08, 1.35, 1.3, 1.6); box((2.4, .5, .08), (-1.9, 2.85, .30), WOOD(), None, .02); jar(-1.15, 2.75, .34, (.10, .34, .36), 2.4); jar(-.72, 2.75, .34, (.78, .45, .10), 2.0)
    M, S, K = MINT(), STEEL(), CHROME()
    prism([(x + 1.0, z) for x, z in rrect(3.24, 5.6, .30)], 1.9, M, None, (0, .95, 0), bevel=.09)                                  # rounded cabinet, front in y=0
    prism([(x + 1.08, z) for x, z in rrect(2.62, 5.0, .2)], .03, mat("vinyl", (.10, .11, .11), .7), None, (0, -.012, 0), bevel=.008)   # dull old rubber
    for z in (-1.15, 1.10): cyl(.035, .02, (-.42, -.012, z), S, None, AX, 16)
    dr = lambda t: (.44 * (1 - clamp(t / s) ** 2.0) if t < s else 0) + max(0, ring(t - s, .012, 6, 9)) + .004 * smooth(q, q + .03, t) * math.exp(-7 * max(0, t - q)) * (1 + math.sin(t * 90))
    e = empty((2.3, 0, 0)); bake(e, rot=lambda t: (0, 0, dr(t))); X = -2.3
    prism([(x + 1.09 + X, z) for x, z in rrect(2.42, 5.2, .28)], .30, M, e, (0, -.19, 0), bevel=.085); prism([(x + 1.25 + X, z) for x, z in rrect(2.0, 4.7, .24)], .05, M, e, (0, -.345, 0), bevel=.022)
    for i in range(3): box((1.4, .035, .035), (X + 1.28, -.375, .98 + i * .085), K, e, .012)
    # catch on the cabinet: plate, stem and mushroom head
    cx, cz, px = -.34, .33, .28
    prism(rrect(.30, .56, .07), .05, S, None, (cx, -.03, cz), bevel=.012)
    for z in (-.21, .21): cyl(.035, .03, (cx, -.065, cz + z), BRASS(), None, AX, 16); box((.045, .012, .009), (cx, -.083, cz + z), DARK(), None, 0)
    cyl(.085, .10, (cx, -.10, cz), S, None, AX, 28); cyl(.050, .46, (cx, -.28, cz), S, None, AX, 24); cyl(.10, .045, (cx, -.525, cz), S, None, AX, 32); cyl(.05, .02, (cx, -.553, cz), BRASS(), None, AX, 20)
    # escutcheon, bracket and spring on the door
    prism(rrect(.42, .84, .16), .05, K, e, (X + px, -.375, cz + .04), bevel=.016); prism(rrect(.30, .70, .12), .03, S, e, (X + px, -.402, cz + .04), bevel=.008)
    for z in (-.29, .37): cyl(.032, .03, (X + px, -.425, cz + z), BRASS(), e, AX, 6)
    th = lambda t: (.46 if t < s else .46 * (1 - smooth(s, s + .07, t))) + max(0, ring(t - s - .07, .10, 5, 8)) + max(0, ring(t - q, .085, 7, 6)) + (.02 * wob(t, 5, 6) if t < s else 0)
    box((.24, .13, .05), (X + .02, -.43, cz + .66), S, e, .012); box((.06, .08, .22), (X + .10, -.37, cz + .58), S, e, .012); cyl(.028, .05, (X + .02, -.43, cz + .70), BRASS(), e, None or (0, 0, 0), 6)
    zb = lambda t: cz + .125 + (px - .02) * math.sin(th(t)); sp = spring(.058, .50, 7, S, .013, e, (X + .02, -.44, cz + .13)); bake(sp, loc=lambda t: (X + .02, -.44, zb(t)), scale=lambda t: (1, 1, max(.2, (cz + .64 - zb(t)) / .50)))
    lv = empty((X + px, -.44, cz), e); bake(lv, rot=lambda t: (0, th(t), 0))
    prism([(.13, -.11), (.13, .12), (-.68, .15), (-.79, .06), (-.79, -.20), (-.70, -.20), (-.69, .062), (-.55, .062), (-.55, -.09)], .066, S, lv, bevel=.014)
    cyl(.155, .13, (0, -.06, 0), K, lv, AX, 40); cyl(.105, .05, (0, -.14, 0), K, lv, AX, 36); cyl(.045, .03, (0, -.175, 0), BRASS(), lv, AX, 6)
    capsule(.092, .070, .92, (0, -.17, -.06), K, lv, (-.05, 0, 0), 30); ball(.105, (0, -.225, -.99), K, lv, (1, .8, 1.15), n=30)
    for i in range(3): lathe([(.090, -.012), (.098, 0), (.090, .012)], S, lv, (0, -.195 - i * .003, -.44 - i * .06), n=28)
    sparks((cx, -.46, cz + .06), s + .03, s + .09, 10, (1, .75, .4), (0, -1, .5), .9, .4, 2, size=.005)
    three_lights((-.1, -.4, 0), 1.7); gl = point((-1.2, -1.5, .9), 22, (1, .85, .65), .15); bake(gl, loc=lambda t: (lerp(-1.3, 1.1, smooth(.7, D, t)), -1.55, lerp(1.0, -.2, smooth(.7, D, t)))); area((-2.2, 2.0, 1.6), (-.4, 0, 0), 90, SKY, 1.2)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-1.0, -3.95, .55), (-.62, -3.05, .22), k(t)), lambda t: vlerp((-.02, -.2, -.08), (-.06, -.3, .03), k(t)), 45, 4.5, lambda t: (-.05, -.5, cz), shake=.004, kick=lambda t: .022 * math.exp(-8 * (t - s)) if t > s else (.006 * math.exp(-8 * (t - q)) if t > q else 0))


# --- inside the closed box ----------------------------------------------------------
def shot_trap(D, E):
    s, q = E["shut"], E["dim"]; world((.02, .07, .09), .55, (.03, .11, .14)); w, h, y1 = .80, 2.7, 1.5
    L, R = mat("paint", (.20, .36, .39), .4), mat("paint", (.26, .43, .45), .35); ym = (y1 - 3.0) / 2; ln = y1 + 3.0
    for sg in (-1, 1):
        box((.10, ln, h + .2), (sg * (w + .05), ym, h / 2), L, None, .01)
        for z in (.62, 1.15, 1.68, 2.21):                                          # rails that used to carry the wire shelves
            box((.035, ln - .5, .035), (sg * (w - .015), ym, z), R, None, .012)
            for i in range(4): ball(.024, (sg * (w - .035), .95 - i * .62, z + .035), CHROME(), n=12)
        for y in (1.20, -.2): box((.012, .035, h - .3), (sg * (w - .004), y, h / 2), R, None, .004)
    box((2 * w + .2, ln, .10), (0, ym, -.05), L, None, .01); box((2 * w + .2, ln, .10), (0, ym, h + .05), L, None, .01)
    for i in range(7): box((.025, ln - .7, .012), (-.54 + i * .18, ym, .004), R, None, .004)
    cyl(.07, .012, (.0, .95, .010), STEEL(), n=24); cyl(.045, .016, (0, .95, .012), DARK(), n=20)
    lathe([(.12, 0), (.12, -.03), (.08, -.07), (.001, -.08)], mat("vinyl", (.45, .58, .58), .3), None, (0, .7, h), n=28)           # dead interior lamp
    plate(rrect(2 * w + .02, h + .02, .10), rrect(2 * w - .07, h - .07, .10), .05, STEEL(), None, (0, y1 + .0, h / 2), .008)
    # opening angle: a quick swing, then the last thread of light slowly disappears
    a = lambda t: .80 * (1 - smooth(-.45, s, t)) + .050 * (1 - smooth(s + .1, q, t)) + max(0, ring(t - s, .012, 4, 6))
    e = empty((w, y1 + .03, h / 2)); bake(e, rot=lambda t: (0, 0, -a(t))); dw = 2 * w
    prism(rrect(dw, h, .10), .26, R, e, (-w, .16, 0), bevel=.02); plate(rrect(dw - .02, h - .02, .10), rrect(dw - .16, h - .16, .08), .035, mat("vinyl", (.12, .20, .21), .6), e, (-w, .018, 0), .008)
    prism(rrect(dw - .24, h - .24, .12), .05, R, e, (-w, .010, 0), bevel=.018); plate(rrect(dw - .46, h - .50, .12), rrect(dw - .52, h - .56, .10), .02, L, e, (-w, -.018, 0), .006)
    # the bright room outside
    box((14, .1, 10), (0, 6.5, 2), mat("emit", (1, .58, .22), emit=1.7), None, 0); box((14, 5, .1), (0, 4.4, -.10), WOOD(), None, 0)
    beam = lambda t: smooth(0, .09, a(t)) * .85 + .15 * smooth(0, .02, a(t))
    l = area((-2.0, 4.6, 2.0), (.2, -.2, .9), 0, (1, .62, .28), 1.); bake_energy(l, lambda t: 620 * beam(t)); l = area((-.9, 3.2, 1.3), (-.5, 0, 1.2), 0, (1, .60, .25), .5, None, 2.2); bake_energy(l, lambda t: 200 * beam(t))
    l = area((.1, -2.7, 2.2), (0, 1.2, 1.1), 0, (.35, .78, .90), 1.3); bake_energy(l, lambda t: lerp(62, 34, smooth(s, q + .4, t)))
    l = area((-.55, .3, 2.55), (.3, 1.3, .6), 0, (.30, .70, .85), .5); bake_energy(l, lambda t: lerp(15, 9, smooth(s, q + .4, t)))
    dust((-.25, .1, 1.3), (.5, 1.2, 1.0), 45, 6, (1, .72, .42), .0055, .02); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.42, -1.75, 1.10), (.20, -2.35, 1.35), k(t)), lambda t: vlerp((-.22, 1.5, 1.22), (-.04, 1.5, 1.18), k(t)), 42, 4.5, lambda t: (-.4, 1.4, 1.2), shake=.004, kick=lambda t: .010 * math.exp(-7 * (t - s)) if t > s else 0)


# --- thirty-nine lamps ---------------------------------------------------------------
def shot_count(D, E):
    world((.02, .07, .09), .7, (.04, .13, .16)); t0, q = E["lamps"], E["hush"]
    box((40, 40, .2), (0, 6, -.1), mat("concrete", (.035, .125, .145), .55, scale=1.5), None, 0); box((40, .2, 12), (0, 20, 5), PET(), None, 0)
    seam = mat("paint", (.012, .05, .06), .6)
    for i in range(9): box((.018, 26, .006), (-5.1 + i * 1.275, 4, .001), seam, None, 0)
    for i in range(17): box((14, .018, .006), (0, -4.6 + i * 1.02, .001), seam, None, 0)
    glass, core, flame = own("lampglass", (1, .72, .42), .20, .25, .06, (1, .50, .18)), mat("emit", (1, .36, .08), emit=.9), mat("emit", (1, .62, .26), emit=11)
    n = 0
    for j in range(13):
        for i in range(3):
            x, y = (i - 1) * .82, -2.55 + j * .47; start = t0 + .15 + n * (D - t0 - .85) / 38
            lit = lambda t, start=start, n=n: (1 + .05 * wob(t, n, 2.5)) * (1 - .86 * smooth(start, start + .65, t))
            lathe([(.125, 0), (.13, .015), (.12, .035), (.065, .055), (.055, .085), (.085, .10), (.085, .125), (.07, .13)], BRASS(), None, (x, y, 0), n=22)
            lathe([(.066, .125), (.098, .19), (.100, .25), (.070, .33), (.045, .36), (.045, .37)], glass, None, (x, y, 0), n=20)
            lathe([(.05, .365), (.055, .38), (.02, .40), (.018, .42), (.001, .43)], BRASS(), None, (x, y, 0), n=16)
            ball(.026, (x, y, .185), core, n=12); f = ball(.044, (x, y, .225), flame, None, (1, 1, 1.5), n=12)
            bake(f, scale=lambda t, lit=lit: (lambda v: (v, v, v * 1.55))(max(.02, lit(t)) ** .5))
            l = point((x, y, .30), 0, (1, .52, .18), .05); l.data.use_shadow = False; bake_energy(l, lambda t, lit=lit: 3.4 * lit(t)); n += 1
    l = area((-3.5, -3, 6), (0, .3, 0), 0, (.42, .78, .92), 3); bake_energy(l, lambda t: lerp(330, 210, smooth(q, D, t))); area((3.5, 5, 4), (0, .5, 0), 150, (.35, .65, .85), 2.5)
    k = lambda t: smooth(-.5, D + .3, t)
    camera(lambda t: vlerp((.75, -4.35, 1.75), (0, -4.75, 5.6), k(t)), lambda t: vlerp((.05, -2.25, .10), (0, -.20, 0), k(t)), 45, 5, lambda t: vlerp((0, -2.2, .2), (0, .1, .2), k(t)), shake=.003)


# --- the production line ----------------------------------------------------------------
def shot_law(D, E):
    world((.18, .14, .09), .7, (.26, .26, .26)); ln, sw = E["line"], E["swing"]; z0 = .42; ux, uy = .573, .819
    off = lambda t: 1.75 - .22 * min(t, ln) - (1.61 * smooth(ln - .25, sw + .05, t)) - .045 * max(0, t - sw)
    box((24, 26, .1), (2, 5, -.05), mat("concrete", (.34, .27, .19), .7, scale=2), None, 0); box((24, .2, 10), (3, 9.6, 3), mat("concrete", (.58, .36, .20), .85, scale=2), None, 0)
    for i in range(5): window(.6 + i * 1.75, 9.48, 2.75, 1.25, 2.3); box((.24, .24, 7), (1.47 + i * 1.75 - 1.75, 9.35, 3), PET(), None, .02)
    box((20, .10, .9), (3, 9.42, .45), PET(), None, .02)
    for y in (3.0, 5.6, 8.2):                                                         # roof trusses
        for z in (3.75, 4.25): box((16, .10, .09), (3, y, z), PET(), None, .01)
        for i in range(14): box((.05, .06, .66), (-2.5 + i * .8, y, 4.0), PET(), None, .008, (0, .7 if i % 2 else -.7, 0))
    for i, z in enumerate((3.05, 3.25)): tube([(-3, 9.1 - i * .1, z), (9, 9.1 - i * .1, z)], .06, BRASS() if i else STEEL())
    # conveyor, built along its own Y axis
    b = empty((-.2, 0, 0), None, (0, 0, -math.atan2(ux, uy)))
    for sg in (-1, 1):
        box((.09, 15, .16), (sg * .56, 4.6, z0 - .11), PET(), b, .02); box((.05, 15, .025), (sg * .56, 4.6, z0 - .02), BRASS(), b, .006)
        for i in range(8): box((.08, .10, z0 - .16), (sg * .54, -2.4 + i * 1.8, (z0 - .16) / 2), DARK(), b, .01); cyl(.03, .02, (sg * .612, -2.0 + i * 1.8, z0 - .11), BRASS(), b, (0, QUARTER, 0), 6)
    belt = empty((0, 0, 0), b); bake(belt, loc=lambda t: (0, (off(t) * 1.0) % .20 - .20, 0))
    for i in range(66): box((1.02, .165, .045), (0, -2.4 + i * .20, z0 - .024), mat("metal", (.30, .33, .35), .4), belt, .008)
    for i in range(12): cyl(.055, 1.02, (0, -2.3 + i * 1.1, z0 - .11), STEEL(), b, (0, QUARTER, 0), 16)
    for i in range(5):
        r = empty((0, 0, 0), None, (0, 0, -.42)); bx, by = -.2 + i * 1.05, i * 1.5; op = sw + i * .55
        bake(r, loc=lambda t, bx=bx, by=by: (bx + ux * off(t), by + uy * off(t), z0))
        af = lambda t, op=op: 1.32 * smooth(op, op + .85, t) + ring(t - op - .85, .05, 1.6, 4)
        cabinet(r, shelves=1); e = door(r, af); seal_part(e, PLEATS[2]); seal_part(e, RED)
        plunger(r, lambda t, op=op: lerp(.075, .013, smooth(op - .25, op, t)) - .11 * smooth(op, op + .22, t) + .03 * smooth(op + .9, op + 1.5, t), .98)
        l = point((0, .16, 1.38), 0, (1, .74, .42), .05, r); bake_energy(l, lambda t, op=op: 12 * smooth(op, op + .3, t))
        if i: pendant(bx - .15, by - .1, 2.72, 4.2, 55, 1.5)
    # foreground: control post with brass button and lever
    box((.16, .16, .95), (-.72, -1.35, .47), PET(), None, .02); box((.26, .20, .20), (-.72, -1.35, 1.02), PET(), None, .03); cyl(.05, .03, (-.72, -1.46, 1.04), BRASS(), None, AX, 24)
    three_lights((-.1, -.2, 1.2), 2.0); area((-3, -3, 4.2), (.6, 1.5, 1), 420, (1, .72, .42), 2); area((5.5, 1, 4.2), (2, 4, 1), 360, (1, .74, .46), 2); area((3.5, 8.8, 3), (1.5, 3, 1), 220, (.55, .75, 1), 2)
    dust((.4, .5, 1.9), (1.4, 2, .8), 30, 8, size=.007); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.55, -4.1, 1.95), (-1.05, -3.25, 1.60), k(t)), lambda t: vlerp((.72, .3, 1.22), (.34, .4, 1.10), k(t)), 42, 5, lambda t: vlerp((.4, .6, 1.2), (-.2, -.2, 1.2), smooth(0, sw, t)), shake=.004)


# --- latch out, magnet in ------------------------------------------------------------------
def shot_magnet(D, E):
    world((.16, .13, .09), .7, (.26, .24, .20)); up, sn, se = E["lift"], E["swap"], E["sealed"]; tj = se - .07; dp = 1.5; ym = dp / 2; zg = .36
    tg, ts = se + .45, se + .82                                                     # "yet give way": the door is pulled, then the magnet snaps off
    # kitchen behind, and the pale inner side wall of the fridge below
    box((12, .2, 9), (0, 3.6, 1), mat("concrete", (.70, .50, .27), .85, scale=2), None, 0); box((12, 8, .1), (0, 1, -2.6), WOOD(), None, 0)
    box((4.5, .40, .07), (.2, 3.3, 1.02), WOOD(), None, .015)
    for i, c in enumerate([(.10, .34, .36), (.78, .66, .46), (.75, .46, .10), (.10, .30, .38), (.60, .52, .40), (.30, .45, .24)]): jar(-1.35 + i * .52, 3.25, 1.055, c, 2.2)
    for x in (-1.6, 1.7): box((.06, .3, .3), (x, 3.35, .85), BRASS(), None, .012)
    box((3.0, .08, 2.2), (-1.3, dp + .15, -.95), mat("paint", (.50, .68, .74), .5), None, .01)
    for z in (-.42, -.95): box((2.6, .04, .04), (-1.4, dp + .08, z), LIN(), None, .012)
    # cabinet wall in section: enamel, foam, liner, steel face
    box((1.9, dp, .06), (-1.22, ym, .62), EN(), None, .012); box((1.62, dp, .40), (-1.13, ym, .39), FOAM(), None, 0); box((1.9, dp, .065), (-1.22, ym, .158), LIN(), None, .012); box((.065, dp, .53), (-.2825, ym, .388), STEEL(), None, .010)
    for z in (.24, .53): cyl(.026, .20, (-.40, -.008, z), BRASS(), None, (0, QUARTER, 0), 14); cyl(.045, .03, (-.49, -.008, z), STEEL(), None, (0, QUARTER, 0), 6)
    for i in range(3): cyl(.03, .02, (-.50 - i * .4, .14, .655), CHROME(), None, n=16)
    # door in section: closes, rests sealed, then is pulled open again
    give = lambda t: .095 * smooth(tg, ts, t) + .045 * smooth(ts - .04, ts + .32, t) + .012 * smooth(ts + .25, D, t)
    dx = lambda t: .145 + .20 * (1 - smooth(sn + .05, tj, t)) + .085 * (1 - smooth(tj, tj + .13, t)) + ring(t - tj - .13, .012, 4, 8) + give(t); d = empty((0, 0, 0)); bake(d, loc=lambda t: (dx(t), 0, 0))
    box((.055, dp, 2.3), (.0275, ym, -.48), LIN(), d, .012); box((.34, dp, 2.26), (.225, ym, -.49), FOAM(), d, 0); box((.07, dp, 2.34), (.43, ym, -.46), EN(), d, .018); box((.46, dp, .06), (.23, ym, .70), EN(), d, .015)
    for z in (zg - .19, zg + .19): box((.03, dp, .06), (-.012, ym, z), STEEL(), d, .006)
    for z in (-.55, -1.1): cyl(.026, .16, (.10, -.008, z), BRASS(), d, (0, QUARTER, 0), 14)
    tube([(.46, .35, -.25), (.62, .35, -.28), (.66, .35, -.40), (.66, .35, -.95), (.62, .35, -1.05), (.46, .35, -1.08)], .045, CHROME(), d)
    # soft pocket, magnet and bellows: free, jumps to the steel, holds, snaps off and springs back to the door
    def px(t):
        if t < tj: return dx(t) - .40
        if t < ts: return lerp(dx(tj) - .40, -.25, smooth(tj, tj + .06, t))
        return lerp(-.25, dx(t) - .40, smooth(ts, ts + .07, t)) + ring(t - ts - .07, .024, 5, 7)
    p = empty((0, 0, zg)); bake(p, loc=lambda t: (px(t), 0, zg - .012 * math.exp(-10 * max(0, t - sn)) * (t > sn)))
    prism([(0, -.18), (.24, -.18), (.24, .16), (.205, .16), (.205, -.135), (.035, -.135), (.035, .16), (0, .16)], dp, RUBBER(), p, (0, ym, 0), bevel=.010)
    m = empty((.12, 0, 0), p); fall = lambda t: 1.45 * (1 - clamp((t - sn + .62) / .62) ** 2) + max(0, ring(t - sn, .05, 5, 9)); bake(m, loc=lambda t: (.12, 0, fall(t)), rot=lambda t: (0, .12 * clamp(fall(t)), 0))
    prism(rrect(.160, .270, .022), dp - .02, SAFE(), m, (0, ym - .012, .004), bevel=.008)
    times = [0, sn, sn + .05, sn + .17, sn + .29, sn + .41, sn + .53, tj, tj + .02, tj + .04, tj + .06, tj + .10, tj + .14, tj + .20, tj + .28, tj + .45]
    times += [tg + .01, tg + .10, tg + .19, tg + .28, ts, ts + .02, ts + .04, ts + .07, ts + .105, ts + .14, ts + .175, ts + .21, ts + .25, ts + .30, ts + .36, ts + .45, D]
    def fold(tt, sg):
        # the pleats flatten out as the bellows is drawn longer
        a, b = px(tt) + .235, dx(tt); k = 1 - .6 * smooth(.18, .28, b - a); zz = [.11, .155, .075, .155, .075, .155, .11]
        return [(lerp(a, b, i / 6), ym, zg - .01 + sg * (.115 + (z - .115) * k)) for i, z in enumerate(zz)]
    for sg in (-1, 1): tents(strap([fold(tt, sg) for tt in times], dp - .01, RUBBER(), None, .024, (0, 1, 0)), times)
    # chrome lever unit that leaves
    g = lambda t: max(0, t - up); u = empty((0, 0, 0)); bake(u, loc=lambda t: (.345 + .10 * g(t), .30, .74 + 1.9 * smooth(up, up + .85, t) + .025 * smooth(up - .25, up, t)), rot=lambda t: (0, -.10 * smooth(up - .3, up, t) + .55 * smooth(up, up + .9, t), 0))
    K = CHROME(); box((.40, .34, .07), (.20, 0, .025), K, u, .02); cyl(.095, .30, (.18, 0, .13), K, u, AX, 32); cyl(.05, .34, (.18, 0, .13), BRASS(), u, AX, 6)
    prism([(.20, .06), (.20, .19), (-.62, .17), (-.76, .10), (-.76, -.05), (-.69, -.05), (-.66, .07)], .09, STEEL(), u, bevel=.012); capsule(.07, .055, .50, (.20, -.10, .16), K, u, (0, -2.0, 0), 24)
    for x in (.05, .35): cyl(.024, .03, (x, -.12, .068), BRASS(), u, n=6)
    # cold air: leaks up through the gap, curls back at the closed seam, escapes again when the magnet lets go
    ms = [puff_mat(c, 1.0, .42, i) for i, c in enumerate([(.42, .74, 1), (.55, .82, 1), (.32, .62, .95)])]; rnd = random.Random(4)
    for i in range(22):
        ph, rr, y = i / 22, rnd.uniform(.55, 1.05), rnd.uniform(.10, .9); o = ball(1, (0, 0, -.5), ms[i % 3], n=16); o.visible_shadow = False
        ang = lambda t, ph=ph: -(ph * 6.283 + t * 1.5); bake(o, loc=lambda t, ang=ang, rr=rr, y=y: (-.50 + .50 * rr * math.cos(ang(t)), y, -.38 + .36 * rr * math.sin(ang(t))), scale=lambda t, i=i: (.12 + .03 * wob(t, i, 1),) * 3)
    leak = lambda t: 1 - smooth(tj - .05, tj + .10, t) + .65 * smooth(ts + .06, ts + .30, t)
    for i in range(9):
        ph = i / 9; o = ball(1, (0, 0, 0), ms[i % 3], n=14); o.visible_shadow = False; v = lambda t, ph=ph: (t * .9 + ph) % 1
        bake(o, loc=lambda t, v=v, i=i: (lerp(-.30, (px(t) - .25) / 2, smooth(0, .35, v(t))) + .03 * wob(t, i, 2), .10 + .08 * (i % 4), lerp(-.25, 1.05, v(t))), scale=lambda t, v=v: (max(.001, leak(t) * .085 * min(1, v(t) * 5, (1 - v(t)) * 3)),) * 3)
    area((-1.2, -.6, -1.5), (-.4, .6, -.2), 16, (.50, .80, 1), .6); three_lights((0, .2, .25), 1.6); pendant(1.0, 2.6, 1.95, 5, 40, 1.4); k = lambda t: smooth(0, D, t)
    def kick(t):
        if t > ts: return .010 * math.exp(-9 * (t - ts))
        if t > se: return .012 * math.exp(-9 * (t - se))
        return .008 * math.exp(-9 * (t - sn)) if t > sn else 0
    camera(lambda t: vlerp((-.75, -3.45, 1.20), (.12, -2.55, .62), k(t)), lambda t: vlerp((.04, .1, .33), (-.04, .1, .20), k(t)), 45, 4.5, lambda t: (-.05, .05, .36), shake=.003, kick=kick)


# --- fifteen pounds -----------------------------------------------------------------------
def lab():
    world((.13, .17, .20), .7, (.24, .32, .38)); w = 2.6; B = mat("paint", (.24, .42, .52), .45)
    box((10, 8, .1), (0, -.6, -.05), mat("concrete", (.36, .40, .40), .6, scale=3), None, 0); box((10, .2, 5), (0, w + .1, 2), mat("concrete", (.40, .56, .64), .85, scale=2), None, 0)
    window(.95, w - .02, 1.75, 1.05, 1.15, (.45, .70, .95), 1.25); box((10, .06, .10), (0, w - .03, .95), EN(), None, .01)
    box((1.5, .55, .75), (-1.05, w - .32, .38), B, None, .02); box((1.6, .62, .05), (-1.05, w - .34, .78), WOOD(), None, .012)
    for i in range(3): box((.44, .03, .28), (-1.53 + i * .48, w - .61, .52), B, None, .012); cyl(.015, .16, (-1.53 + i * .48, w - .65, .56), BRASS(), None, (0, QUARTER, 0), 10)
    box((1.4, .26, .04), (-1.0, w - .15, 1.62), WOOD(), None, .01)
    for i in range(4):                                                              # calibration weights, large to small
        s = 1.3 - i * .22; lathe([(.09 * s, 0), (.09 * s, .16 * s), (.04 * s, .19 * s), (.03 * s, .22 * s), (.045 * s, .25 * s), (.001, .27 * s)], BRASS(), None, (-1.48 + i * .28, w - .18, 1.64), n=24)
    for i in range(3): tube([(-2.4, w - .08, 2.25 + i * .10), (.1, w - .08, 2.25 + i * .10), (.15, w - .08, 3.4)], .022, BRASS() if i == 1 else STEEL())
    lathe([(.10, 0), (.12, .02), (.03, .05), (.025, .32)], PET(), None, (-.62, w - .35, .80), n=20); lathe([(.05, .16), (.13, 0), (.12, .0), (.04, .15)], PET(), None, (-.62, w - .40, 1.10), (.35, 0, 0), n=24); point((-.62, w - .50, 1.08), 10, (1, .72, .4), .05)

def shot_force(D, E):
    lab(); pr, pop = E["press"], E["pop"]; root = empty((0, W / 2, 0), None, (0, 0, QUARTER)); arm = .50; c0 = .30
    a0 = lambda t: .012 * smooth(c0, pr, t) + .080 * smooth(pr, pop, t) + .002 * wob(t, 2, 15) * smooth(pr, pop, t) * (t < pop)
    af = lambda t: max(0, a0(t)) + .98 * smooth(pop - .02, pop + .75, t) + ring(t - pop - .75, .04, 1.5, 4); rf = lambda t: 0. if t < pop else af(t) * smooth(pop, pop + .06, t)
    cabinet(root, cut=True); door(root, af); seal(root, af, rf)
    yf = lambda t: lerp(.075, .013, smooth(-.1, c0, t)) if t < c0 else max(-.11, .013 - arm * math.tan(min(1.2, af(t))))
    plunger(root, yf, .80, -W / 2 + .17)
    # round force dial on a stand, joined to the rod's housing
    cx, cy, cz, R = -.325, .02, 1.17, .205; circ = lambda r: [(r * math.cos(6.2832 * i / 48), r * math.sin(6.2832 * i / 48)) for i in range(48)]
    disc(R + .012, .05, PET(), None, (cx, cy + .035, cz)); disc(R, .02, mat("paint", (.90, .85, .72), .5), None, (cx, cy + .004, cz)); plate(circ(R + .028), circ(R - .004), .055, CHROME(), None, (cx, cy - .008, cz), .008)
    ang = lambda v: lerp(-2.15, 1.55, v)
    for i in range(16):
        q = ang(i / 15); L = .040 if i % 5 == 0 else .022; rr = R - .022 - L / 2; box((.008, .006, L), (cx + rr * math.sin(q), cy - .009, cz + rr * math.cos(q)), DARK(), None, 0, (0, q, 0))
    q = ang(.90); nt = empty((cx, cy - .014, cz), None, (0, q, 0)); prism([(-.026, R - .004), (0, R - .075), (.026, R - .004)], .014, BRASS(), nt, bevel=.003); box((.05, .06, .035), (0, .0, R + .030), BRASS(), nt, .008)   # the limit notch
    val = lambda t: .10 * smooth(c0 - .05, c0 + .25, t) + .14 * smooth(.55, pr, t) + .56 * smooth(pr - .05, pop, t) + .008 * wob(t, 8, 9)
    nv = lambda t: val(t) if t < pop else max(.0, val(pop) * (1 - smooth(pop, pop + .22, t)) + abs(ring(t - pop - .2, .10, 2.5, 5)))
    nd = empty((cx, cy - .024, cz)); bake(nd, rot=lambda t: (0, ang(nv(t)), 0)); prism([(-.012, -.055), (.012, -.055), (.005, R - .045), (-.005, R - .045)], .009, PET(), nd, bevel=.002); disc(.026, .024, BRASS(), nd, (0, -.004, 0), 24)
    cyl(.020, .15, (cx - .10, .15, .915), STEEL(), None, n=14); tube([(cx, cy + .06, cz - .15), (cx, .10, cz - .24), (cx - .10, .16, .90), (-.50, .17, .85)], .012, BRASS())
    box((.12, .10, .03), (cx - .10, .16, .845), STEEL(), None, .006); box((.05, .05, .58), (-.505, .17, .46), STEEL(), None, .008); box((.20, .16, .03), (-.47, .18, .175), STEEL(), None, .006)
    tube([(cx, cy + .06, cz + .17), (cx, .10, 1.42), (cx, .16, 1.49)], .014, STEEL())
    point((-.22, .10, 1.42), 5, (1, .76, .46), .05); three_lights((-.05, 0, .95), 1.6); area((.95, 2.4, 1.9), (.1, .2, 1), 60, (.6, .82, 1), .9)
    tray(-.62, -.62); dust((.1, -.3, 1), (.5, .3, .5), 16, 9, size=.003); k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.80, -1.95, .74), (-.35, -2.45, .84), k(t)), lambda t: vlerp((-.13, .1, .97), (.02, .1, .93), k(t)), 45, 4.5, lambda t: (-.15, .02, 1.05), shake=.002, kick=lambda t: .010 * math.exp(-7 * (t - pop)) if t > pop else 0)

def hook_gap(t):
    """Opening of the fridge door in the hook: already ajar and moving at t=0, runs free after the strip lets go."""
    return .100 + .030 * smooth(-.5, .9, t) + .020 * smooth(.85, 1.25, t) + .150 * smooth(1.20, 2.55, t)

def hook_strip(root, af, stuck, times):
    """Free-edge run of the gasket for the hook: a broad vermilion magnet strip in front of a set-back rubber bellows."""
    e = hinge(root, af); zs = [-H / 2 + .035 + i * (H - .07) / 26 for i in range(27)]
    parts = [(1., -.0965, .016, .026, .050), (.75, -.0945, .016, .036, .034), (.5, -.0925, .016, .026, .050), (.25, -.0905, .016, .036, .034), (0., -.0450, .088, .006, .062)]
    for i, p in enumerate(parts):
        f, y, th, ins, b = p; x = -W + ins + b / 2
        paths = [[(x, y + (1 - f) * .62 * math.tan(af(tt)) * stuck(z, tt), z) for z in zs] for tt in times]
        tents(strap(paths, b, SAFE() if i == 4 else RUBBER(), e, th, (1, 0, 0)), times)

def hook_food():
    """Two wire shelves with a milk bottle and groceries just behind the opening edge (world coordinates)."""
    K = CHROME(); milk = mat("vinyl", (.90, .88, .80), .25)
    for z in (.80, 1.17):
        box((.016, .49, .024), (-.045, W / 2, z), K, None, .005); box((.012, .49, .014), (-.54, W / 2, z), K, None, .004)
        for i in range(11): cyl(.0045, .50, (-.29, .10 + i * .046, z + .004), K, None, (0, QUARTER, 0), 8)
    # milk bottle, the first thing seen through the gap
    lathe([(.050, 0), (.058, .010), (.058, .150), (.050, .185), (.030, .220), (.027, .250), (.033, .256), (.033, .268)], milk, None, (-.115, .30, 1.182), n=32)
    lathe([(.036, 0), (.037, .006), (.034, .022), (.001, .026)], PET(), None, (-.115, .30, 1.446), n=28)
    lathe([(.0588, 0), (.0588, .060)], mat("vinyl", (.10, .36, .42), .4), None, (-.115, .30, 1.232), n=32)
    jar(-.17, .44, 1.182, (.80, .50, .10), 1.05); jar(-.30, .22, 1.182, (.30, .46, .22), 1.1); jar(-.36, .38, 1.182, (.78, .66, .42), 1.2)
    # cheese and eggs on the lower shelf
    prism([(-.09, 0), (.09, 0), (.09, .085), (-.09, .03)], .10, mat("vinyl", (.90, .62, .16), .5), None, (-.16, .29, .815), bevel=.008)
    for i in range(4): ball(.030, (-.10 - (i % 2) * .065, .42 + (i // 2) * .065, .845), mat("vinyl", (.84, .66, .46), .5), None, (1, 1, 1.25), n=18)
    jar(-.32, .20, .815, (.12, .38, .42), 1.2)
