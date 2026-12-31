"""Scenes of washing-machine-door-lock, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
S = .25                                   # size of the lock inside the washer
LO = (0, 0, .565)                         # where the lock sits in the world
GEO = (.20, -.20, .52, .36, .42)          # strip: pivot x, pivot z, length, lever angle, curl angle
BIG = (.75, -.45, 1.25, .08, 1.0)         # the same strip in the huge macro
START = (-.17, 0, .148)                   # door hook in the very first frame
C0, T0 = (.30, -2.25, 1.0), (-.05, 0, .02)  # first framing, in lock coordinates
CABLE = [(.53, -.02, -.73), (.53, -.02, -1.05), (.95, -.10, -1.12), (1.5, -.10, -1.30), (2.0, .1, -1.42), (2.4, .3, -1.46)]
FEED = [(-.40, -.04, -1.7), (-.40, -.04, -.60), (-.37, -.04, -.47), (-.22, -.04, -.46)]
AMB = (1, .50, .12)


# ---------------------------------------------------------------- materials
def enamel(): return mat("paint", (.78, .69, .53), .38)
def petrol(): return mat("paint", (.035, .15, .18), .45)
def silver(): return mat("metal", (.74, .77, .80), .24)
def dull_brass(): return mat("metal", (.72, .43, .13), .34)
def rubber(): return mat("vinyl", (.035, .045, .05), .6)
def ceramic(): return mat("vinyl", (.70, .60, .46), .55)
def hot(): return mat("emit", AMB, emit=7)
def warm(): return mat("emit", (1, .24, .03), emit=1.6)


# ---------------------------------------------------------------- small tools
def circ(r, n=40, cx=0., cz=0.):
    return [(cx + r * math.cos(2 * math.pi * (i + .5) / n), cz + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]

def W(p):
    """Lock coordinates to world coordinates."""
    return (LO[0] + S * p[0], LO[1] + S * p[1], LO[2] + S * p[2])

def along(path, u):
    L = [math.sqrt(sum((q - p) ** 2 for p, q in zip(a, b))) for a, b in zip(path, path[1:])]
    s = clamp(u) * sum(L)
    for a, b, l in zip(path, path[1:], L):
        if s <= l: return vlerp(a, b, s / max(l, 1e-6))
        s -= l
    return tuple(path[-1])

def pulse(path, t0, dur, parent, size=.05, n=9):
    """A short train of amber light running once along a cable."""
    for i in range(n):
        def u(t, i=i): return (t - t0) / dur - i * .035
        o = ball(size * (1 - .06 * i), path[0], hot(), parent, n=10)
        bake(o, loc=lambda t, u=u: along(path, u(t)), scale=lambda t, u=u: (1, 1, 1) if 0 < u(t) < 1 else (0, 0, 0))

def at(g, k, off, u):
    """Point of the bent strip at u (0 hinge, 1 tip), offset towards its upper side; also returns the slope."""
    px, pz, L, phi, th = g
    f, q = phi * k, th * k
    a = f + q * u
    if q < 1e-4: x, z = L * u * math.cos(f), L * u * math.sin(f)
    else: x, z = L * (math.sin(a) - math.sin(f)) / q, L * (math.cos(f) - math.cos(a)) / q
    return (px - x + off * math.sin(a), pz + z + off * math.cos(a), a)

def atl(g, k, off, u):
    """Same, interpolated between the quarter poses exactly like the shape keys."""
    k = clamp(k) * 4
    i = min(3, int(k))
    return vlerp(at(g, i / 4, off, u), at(g, (i + 1) / 4, off, u), k - i)

def lift(g, k, half): return atl(g, k, half, 1)[1] - at(g, 0, half, 1)[1]


# ---------------------------------------------------------------- parts of the lock
def bimetal(parent, g, bend, width, layer):
    """Two bonded layers: silver on top, brass (swells more) below, so heat curls it upwards."""
    for off, m in ((layer / 2, silver()), (-layer / 2, dull_brass())):
        ps = []
        for j in range(5): ps.append([(lambda q: (q[0], 0, q[1]))(at(g, j / 4, off, i / 10)) for i in range(11)])
        o = strap(ps, width, m, parent, layer * .94)
        bake_keys(o, [lambda t, j=j: max(0, 1 - abs(clamp(bend(t)) * 4 - j)) for j in (1, 2, 3, 4)])

def bolt(parent, up):
    """The vermilion bolt with its foot, return spring and guide bushing. up(t) = travel."""
    b = empty((0, 0, 0), parent)
    bake(b, loc=lambda t: (0, 0, up(t)))
    lathe([(.001, -.165), (.10, -.165), (.112, -.152), (.112, -.137), (.10, -.125), (.080, -.115), (.075, -.095), (.075, .45), (.064, .50), (.038, .528), (.001, .53)], SAFE(), b, (-.28, 0, 0), n=40)
    sp = spring(.100, .515, 6, STEEL(), .013, parent, (-.28, 0, -.125))
    bake(sp, loc=lambda t: (-.28, 0, -.125 + up(t)), scale=lambda t: (1, 1, max(.1, (.515 - up(t)) / .515)))
    cutaway([(.135, 0), (.135, .11)], BRASS(), parent, (-.28, 0, .39), wall=.05, open_=165)
    cutaway([(.165, 0), (.165, .025)], BRASS(), parent, (-.28, 0, .49), wall=.08, open_=165)
    return b

def hook_piece(parent, length=.36):
    """Door hook: a thick steel tongue with a round eye and a turned-down nose."""
    e = empty((-.28, 0, .62), parent, (math.pi / 2, 0, 0))
    plate(rrect(.36, .36, .10), circ(.10), .09, silver(), e, bevel=.012)
    box((length + .05, .20, .09), (-.44 - length / 2, 0, .62), silver(), parent, .015)
    box((length, .035, .05), (-.46 - length / 2, 0, .685), silver(), parent, .012)
    prism([(-.12, .575), (-.06, .505), (-.03, .54), (-.03, .64), (-.06, .665), (-.12, .665)], .24, silver(), parent)

def heater(parent, loc, scale, heat, power):
    """Tiny ribbed heater cylinder lying along X. The glowing core swells out of the ceramic as it warms."""
    r = empty(loc, parent)
    r.scale = (scale,) * 3
    h = empty((0, 0, 0), r, (0, math.pi / 2, 0))
    cyl(.066, .34, (0, 0, 0), ceramic(), h, n=28)
    for i in range(8): lathe([(.05, -.009), (.086, -.009), (.092, 0), (.086, .009), (.05, .009)], ceramic(), h, (0, 0, -.14 + i * .04), n=28)
    for sg in (-1, 1):
        cyl(.078, .045, (0, 0, sg * .185), BRASS(), h, n=28)
        cyl(.03, .05, (0, 0, sg * .225), STEEL(), h, n=6)
    for m, c in ((warm(), .02), (hot(), .48)):
        o = cyl(.066, .325, (0, 0, 0), m, h, n=28)
        bake(o, scale=lambda t, c=c: (lambda q: (q, q, 1))(.90 + .27 * smooth(c, c + .30, heat(t)) + (.012 if c > .3 else 0)))
    g = ball(.24, (0, -.02, .03), puff_mat((1, .48, .10), 1.1, .34, 4), r, (1.2, .8, .8))
    g.visible_shadow = False
    bake(g, scale=lambda t: (lambda q: (1.25 * q, .8 * q, .85 * q))(max(.001, heat(t) * (1 + .05 * math.sin(t * 7)))))
    l = point((0, -.17, .15), 0, (1, .48, .12), .05, r)
    bake_energy(l, lambda t: power * heat(t) * (1 + .12 * wob(t, 3, 5)))
    return r

def heat_rings(parent, loc, on, r0=.12, r1=.34, n=4, wire=.007):
    """Soft amber waves leaving the heater upwards."""
    m = own("heatwave", (1, .52, .14), .55, 2.2, .4)
    for i in range(n):
        path = [(math.cos(math.radians(a)), 0, math.sin(math.radians(a))) for a in range(35, 146, 5)]
        o = tube([(x * r0, y, z * r0) for x, y, z in path], wire, m, parent, 8)
        o.visible_shadow = False
        def sc(t, i=i):
            u = (t * 1.3 + i / n) % 1
            e = clamp(on(t)) * min(1, u * 6, (1 - u) * 4)
            q = lerp(1, r1 / r0, u)
            return (q * (.4 + .6 * e), max(.001, e), q * e)
        bake(o, loc=lambda t: loc, scale=sc)

def door(root, pos, swing):
    """Round porthole door seen from the side, carrying the hook. pos(t): offset, swing(t): opening angle."""
    h = empty((-.64, 2.9, 0), root)
    bake(h, loc=lambda t: (-.64 + pos(t)[0], 2.9 + pos(t)[1], pos(t)[2]), rot=lambda t: (0, 0, -swing(t)))
    g = empty((.64, -2.9, 0), h)
    hook_piece(g)
    box((.15, .20, .34), (-.80, .03, .62), STEEL(), g, .02)
    for z in (.50, .74): cyl(.028, .04, (-.80, -.08, z), BRASS(), g, (math.pi / 2, 0, 0), 6)
    r = empty((-.80, 1.5, .62), g, (0, 0, math.pi / 2))
    plate(circ(1.42, 72), circ(1.16, 72), .16, STEEL(), r, bevel=.035)
    plate(circ(1.20, 72), circ(1.06, 72), .20, petrol(), r, bevel=.03)
    plate(circ(1.34, 72), circ(1.10, 72), .05, rubber(), r, (0, -.095, 0), .01)
    ball(1.10, (0, 0, 0), glassy((.62, .84, .92), .20), r, (1, .11, 1), n=40)
    tube([(-.86, .22, .28), (-1.08, .20, .30), (-1.10, .20, .62), (-1.08, .20, .94), (-.86, .22, .96)], .045, BRASS(), g, 14)
    for z in (.28, .96): cyl(.07, .05, (-.89, .22, z), BRASS(), g, (0, math.pi / 2, 0), 20)
    return h

def lock_core(root, heat, bend, power):
    """Strip, bolt, spring and the lever with its contact."""
    up = lambda t: lift(GEO, bend(t), .035)
    bimetal(root, GEO, bend, .26, .035)
    bolt(root, up)
    v = empty((GEO[0], 0, GEO[1]), root)
    bake(v, rot=lambda t: (0, GEO[3] * clamp(bend(t)), 0))
    cyl(.072, .30, (0, 0, 0), STEEL(), v, (math.pi / 2, 0, 0), 28)
    box((.09, .24, .10), (-.05, 0, 0), DARK(), v, .015)
    cyl(.045, .60, (GEO[0], .10, GEO[1]), BRASS(), root, (math.pi / 2, 0, 0), 24)
    cyl(.060, .035, (GEO[0], -.18, GEO[1]), BRASS(), root, (math.pi / 2, 0, 0), 6)
    return v

def lock(root, s, heat, bend, pos=lambda t: (0, 0, 0), swing=lambda t: 0., feed=None, rings=None):
    """The complete door lock, housing cut open towards the camera. s = its size, used to scale lamp power."""
    P, B, ST = petrol(), BRASS(), STEEL()
    # housing with thickness, brass on every cut face
    box((1.42, .03, 1.98), (.11, .42, .125), P, root, 0)
    walls = [((1.42, .56, .10), (.11, .14, -.80)), ((1.42, .56, .07), (.11, .14, 1.08)), ((.06, .56, 1.80), (.79, .14, .15)),
             ((.06, .56, 1.28), (-.57, .14, -.11)), ((.06, .56, .08), (-.57, .14, 1.01)),
             ((.14, .26, .09), (-.47, 0, .445)), ((.26, .26, .09), (-.03, 0, .445))]
    for size, c in walls:
        box(size, c, P, root, .008)
        box((size[0] * .96, .012, size[2] * .96), (c[0], c[1] - size[1] / 2 - .003, c[2]), B, root, .003)
    box((.64, .30, .09), (-.22, .27, .445), P, root, .008)
    for x in (.30, .46, .62): box((.035, .05, 1.05), (x, .385, .45), P, root, .01)
    for z in (.02, -.58): box((1.30, .04, .035), (.11, .39, z), P, root, .01)
    for x, z in ((-.46, 1.0), (.70, 1.0), (-.46, -.66), (.70, -.66), (-.46, .22), (.70, .10)):
        cyl(.040, .03, (x, .39, z), B, root, (math.pi / 2, 0, 0), 20)
        box((.055, .01, .010), (x, .372, z), DARK(), root, 0, (0, .6, 0))
    v = lock_core(root, heat, bend, s)
    prism([(.05, -.75), (.35, -.75), (.27, -.13), (.13, -.13)], .05, ST, root, (0, .25, 0))
    # the other end of the lever: moving contact and fixed contact
    box((.35, .16, .05), (.215, 0, 0), ST, v, .012)
    box((.22, .05, .03), (.20, 0, .035), ST, v, .01)
    cyl(.03, .10, (.36, 0, .01), B, v, n=16)
    lathe([(.001, -.040), (.028, -.036), (.048, -.018), (.052, 0), (.001, .001)], silver(), v, (.36, 0, -.025), n=24)
    lathe([(.070, 0), (.070, .018), (.055, .032), (.001, .034)], silver(), root, (.53, 0, -.424), n=28)
    cyl(.036, .30, (.53, 0, -.57), B, root, n=20)
    for z, r in ((-.735, .085), (-.69, .062), (-.45, .055)): cyl(r, .035, (.53, 0, z), B, root, n=6)
    # heater, clips, wires, terminals
    heater(root, (-.05, -.04, -.46), 1, heat, 5.5 * s * s)
    for x in (-.235, .135):
        box((.03, .12, .24), (x, .0, -.64), B, root, .006)
        box((.09, .16, .03), (x, .0, -.745), B, root, .006)
    wire = mat("vinyl", (.80, .55, .20), .45)
    tube(FEED, .021, wire, root, 10)
    tube([(.13, -.04, -.46), (.25, -.05, -.47), (.29, -.06, -.60), (.29, -.06, -1.7)], .021, mat("vinyl", (.08, .30, .34), .45), root, 10)
    tube(CABLE, .034, mat("vinyl", (.80, .55, .20), .45), root, 12)
    for x, y in ((-.40, -.04), (.29, -.06)):
        cyl(.055, .05, (x, y, -.73), B, root, n=6)
        cyl(.038, .06, (x, y, -.88), rubber(), root, n=16)
    if feed: flow(FEED, feed, hot(), 12, 1.5, .034, parent=root)
    if rings: heat_rings(root, (-.05, -.10, -.40), rings)
    door(root, pos, swing)
    # studio lamps that travel with the lock
    q = s * s
    area((-1.7, -2.7, 2.1), (-.1, 0, .2), 95 * q, (1, .88, .74), .9, root)
    area((2.0, -2.2, .9), (.1, 0, 0), 48 * q, (.50, .76, 1), 1.1, root)
    area((.1, -1.3, -1.5), (0, 0, -.2), 16 * q, (1, .66, .36), .7, root)
    return v


# ---------------------------------------------------------------- the washer around the lock and the room
def washer(spin=lambda t: 0., power=None):
    """Side view of the washer, the wall facing the camera taken away. Front panel and porthole look towards -X."""
    E_, ST, DK = enamel(), STEEL(), DARK()
    half = math.pi / 2
    r = empty((-.16, .4725, .66), None, (0, 0, half))
    plate(rrect(.805, 1.24, .02), circ(.262, 40, -.0975, .06), .015, E_, r, bevel=.003)
    box((.015, .12, .6575), (-.16, .01, .36875), E_, None, .003)
    box((.015, .12, .4725), (-.16, .01, 1.04375), E_, None, .003)
    box((1.24, .95, .035), (.45, .41, 1.30), E_, None, .012)
    box((1.24, .95, .05), (.45, .41, .055), DK, None, .012)
    box((.02, .93, 1.24), (1.06, .41, .67), E_, None, .005)
    box((1.22, .02, 1.24), (.45, .875, .67), mat("paint", (.30, .36, .36), .5), None, .005)
    for x in (-.08, .98):
        for y in (.02, .80): cyl(.035, .06, (x, y, .02), rubber(), None, n=16)
        box((.035, .035, 1.2), (x + .03, .84, .67), ST, None, .005)
    # rubber bellows, drum, laundry
    b = empty((.06, .375, .72), None, (0, 0, half))
    plate(circ(.255, 48), circ(.238, 48), .42, rubber(), b)
    for y in (-.10, .0, .10): plate(circ(.262, 48), circ(.25, 48), .03, rubber(), b, (0, y, 0), .006)
    d = empty((.57, .375, .72), None, (0, 0, half))
    bake(d, rot=lambda t: (0, spin(t), half))
    plate(circ(.345, 56), circ(.330, 56), .56, ST, d, bevel=.004)
    disc(.34, .02, ST, d, (0, -.28, 0))
    for y in (-.26, -.02, .26): plate(circ(.358, 56), circ(.340, 56), .03, silver(), d, (0, y, 0), .005)
    for i in range(14):
        a = 2 * math.pi * i / 14
        for y in (-.18, -.10, .08, .16): ball(.013, (.344 * math.cos(a), y, .344 * math.sin(a)), DK, d, n=8)
    for i in range(3):
        a = 2 * math.pi * i / 3 + .4
        box((.07, .50, .05), (.30 * math.cos(a), 0, .30 * math.sin(a)), silver(), d, .015, (0, -a, 0))
    cols = [(.80, .74, .62), (.10, .36, .42), (.85, .55, .16), (.55, .62, .66), (.24, .30, .46)]
    rnd = random.Random(4)
    for i in range(12):
        a = -half + rnd.uniform(-1.0, 1.0)
        ball(rnd.uniform(.08, .12), (.21 * math.cos(a), rnd.uniform(-.18, .22), .21 * math.sin(a)), mat("vinyl", cols[i % 5], .9), d, (1.2, .9, .7), (i, i * 2, i), 14)
    # pulley, belt, motor, springs, counterweight, pipes
    cyl(.045, .16, (.93, .375, .72), BRASS(), None, (0, half, 0), 20)
    cyl(.26, .03, (.95, .375, .72), DK, None, (0, half, 0), 44)
    cyl(.10, .30, (.66, .12, .20), petrol(), None, (0, half, 0), 32)
    for x in (.55, .62, .69, .76): cyl(.107, .012, (x, .12, .20), ST, None, (0, half, 0), 32)
    cyl(.05, .05, (.95, .12, .20), BRASS(), None, (0, half, 0), 24)
    cyl(.02, .20, (.87, .12, .20), ST, None, (0, half, 0), 12)
    tube([(.95, .10, .15), (.95, .118, .72)], .010, rubber(), None, 8)
    tube([(.95, .16, .16), (.95, .55, .53)], .010, rubber(), None, 8)
    box((.50, .12, .03), (.66, .12, .085), ST, None, .005)
    box((.42, .50, .11), (.57, .42, 1.13), mat("concrete", (.42, .40, .36), .9), None, .02)
    for x in (.33, .81):
        spring(.026, .20, 7, BRASS(), .006, None, (x, .08, 1.075))
        cyl(.012, .06, (x, .08, 1.06), ST, None, n=10)
    tube([(1.03, .10, 1.10), (.92, .05, 1.10), (.89, .05, .98), (.89, .08, .60), (.98, .08, .42), (1.03, .08, .42)], .018, BRASS(), None, 12)
    tube([(.30, .05, .38), (.30, .02, .26), (.38, .02, .15), (.52, .02, .12)], .026, rubber(), None, 12)
    cyl(.055, .10, (.36, .06, .13), ST, None, n=24)
    # control panel on the front
    box((.012, .74, .15), (-.172, .43, 1.17), petrol(), None, .004)
    cyl(.052, .035, (-.19, .20, 1.17), BRASS(), None, (0, half, 0), 28)
    box((.012, .012, .045), (-.21, .20, 1.18), DK, None, 0)
    box((.010, .22, .08), (-.180, .46, 1.17), DK, None, .004)
    for i in range(4): cyl(.017, .012, (-.181, .64 + i * .05, 1.17), DK, None, (0, half, 0), 16)
    box((.02, .26, .10), (-.170, .71, 1.02), E_, None, .008)
    if power:
        s_ = box((.012, .20, .065), (-.187, .46, 1.17), mat("emit", (1, .62, .24), emit=3), None, .003)
        bake(s_, scale=lambda t: (1, max(.001, power(t)), 1))
        for i in range(4):
            o = cyl(.014, .014, (-.188, .64 + i * .05, 1.17), mat("emit", (.55, .90, 1), emit=4), None, (0, half, 0), 16)
            bake(o, scale=lambda t, i=i: (max(.001, smooth(.2 * i, .2 * i + .3, power(t))),) * 3)
        l = point((.40, .375, .86), 0, (1, .70, .38), .06)
        bake_energy(l, lambda t: 20 * power(t))
        l = point((-.02, .375, .80), 0, (1, .66, .34), .05)
        bake_energy(l, lambda t: 5 * power(t))

def bay():
    """Warm utility room around the washer: tiles, window, shelf with bottles and towels, basket."""
    world((.20, .17, .13), .65, (.42, .40, .36))
    stage((.34, .19, .10), (.52, .36, .19), 1.75, 0, "wood")
    WD = mat("wood", (.38, .20, .09), .5, scale=3)
    TL = mat("paint", (.16, .36, .37), .4)
    box((9, .05, 1.0), (0, 1.63, .50), TL, None, 0)
    for i in range(6): box((9, .012, .012), (0, 1.60, .02 + i * .19), enamel(), None, 0)
    for i in range(24): box((.012, .012, 1.0), (-2.9 + i * .25, 1.60, .50), enamel(), None, 0)
    box((9, .09, .05), (0, 1.60, 1.02), WD, None, .01)
    for i in range(12): box((.012, 6, .006), (-2.6 + i * .45, -1, .002), mat("wood", (.14, .07, .035), .6), None, 0)
    # window
    box((1.0, .04, 1.0), (-1.05, 1.63, 1.75), mat("emit", (.40, .64, .95), emit=1.5), None, 0)
    for x in (-1.57, -1.05, -.53): box((.06, .09, 1.08), (x, 1.59, 1.75), enamel(), None, .01)
    for z in (1.23, 1.75, 2.27): box((1.10, .09, .06), (-1.05, 1.59, z), enamel(), None, .01)
    box((1.24, .24, .05), (-1.05, 1.54, 1.18), WD, None, .01)
    lathe([(.06, 0), (.09, .13), (.10, .14)], BRASS(), None, (-1.32, 1.50, 1.205), n=20)
    for i in range(7): ball(.07, (-1.32 + .08 * math.cos(i * 2.4), 1.50 + .05 * math.sin(i * 2.4), 1.40 + .03 * i), mat("vinyl", (.10, .34, .14), .6), None, (.55, .55, 1.5), (0, .5 * math.cos(i * 2.4), 0), 12)
    # shelf
    box((1.5, .30, .045), (.75, 1.52, 1.58), WD, None, .01)
    for x in (.15, 1.35): box((.04, .24, .18), (x, 1.54, 1.47), BRASS(), None, .01)
    for i, (x, c) in enumerate(((.12, (.10, .38, .44)), (.32, (.85, .56, .16)), (.50, (.80, .74, .62)))):
        lathe([(.07, 0), (.075, .02), (.075, .20), (.035, .27), (.035, .30)], mat("vinyl", c, .35), None, (x, 1.50, 1.603), n=20)
        cyl(.042, .05, (x, 1.50, 1.92), DARK(), None, n=16)
    for i, c in enumerate(((.80, .74, .62), (.16, .42, .46), (.86, .60, .24), (.62, .68, .70))): box((.38, .24, .07), (.98, 1.50, 1.64 + i * .072), mat("vinyl", c, .9), None, .03)
    # basket behind the figure
    lathe([(.20, 0), (.24, .30), (.26, .32), (.23, .32)], mat("wood", (.52, .32, .14), .7), None, (-1.35, 1.10, 0), n=28)
    for i in range(6): ball(.11, (-1.35 + .12 * math.cos(i), 1.10 + .10 * math.sin(i), .33), mat("vinyl", ((.80, .74, .62), (.16, .42, .46), (.86, .60, .24))[i % 3], .9), None, (1.2, 1, .7), (i, i, 0), 12)
    tube([(1.45, 1.55, 0), (1.45, 1.55, 1.10), (1.20, 1.50, 1.12), (1.06, .80, 1.10)], .03, BRASS(), None, 14)
    area((-2.2, -2.8, 2.7), (0, .3, .7), 190, (1, .88, .74), 1.4)
    area((2.5, -2.2, 1.8), (.1, .3, .7), 90, (.55, .78, 1), 1.6)
    area((.2, .6, 2.9), (0, .9, .8), 70, (1, .74, .46), 1.2)
    area((-1.0, 1.35, 1.8), (-.4, 0, .9), 26, (.55, .78, 1), .9)

def lock_root():
    r = empty(LO)
    r.scale = (S, S, S)
    return r

def hero(back, arm=lambda t: 0., look=lambda t: 0.):
    """The hero in front of the porthole, near hand on the handle. back(t) = how far from the closed position."""
    f = person((-.60, .275, 0), yaw=math.pi / 2, **HERO)
    bake(f.root, loc=lambda t: (-.60 - back(t), .275, 0))
    f.arms(lambda t: {"L": (-1.0 + arm(t), .02), "R": (-.55 + arm(t), .15)})
    bake(f.head, rot=lambda t: (.10, 0, -.55 + look(t)))
    return f


# ---------------------------------------------------------------- 1 hook
def shot_hook(D, E):
    g = E["glow"]
    bay()
    washer()
    r = lock_root()
    k = lambda t: smooth(-.25, .30, t)
    pos = lambda t: (START[0] * (1 - k(t)) / (1 - k(0)), 0, START[2] * (1 - k(t)) / (1 - k(0)) + abs(ring(t - .30, .035, 4, 9)))
    heat = lambda t: .45 + .55 * smooth(g - .30, g + .22, t)
    bend = lambda t: .10 * smooth(.25, .9, t) + .62 * smooth(.75, D + .15, t)
    lock(r, S, heat, bend, pos, feed=lambda t: smooth(0, .2, t), rings=lambda t: smooth(g - .1, g + .3, t))
    sparks(W((-.42, -.12, .55)), .28, .34, 10, (1, .62, .25), (0, -.4, .5), .35, .16, 2, size=.0012)
    dust(W((0, -.6, .1)), (.16, .08, .25), 22, 3, size=.0011, rise=.012)
    m = lambda t: smooth(.35, D, t)
    camera(lambda t: W(vlerp(C0, (-.38, -1.95, .98), m(t))), lambda t: W(vlerp(T0, (-.13, 0, .10), m(t))), 45, 4 / S,
           lambda t: W((-.15, -.05, .2)), shake=.0009, kick=lambda t: .006 * math.exp(-9 * (t - .28)) if t > .28 else 0)


# ---------------------------------------------------------------- 2 bolt
def shot_bolt(D, E):
    sh, be, lo = E["shut"], E["bend"], E["lock"]
    bay()
    washer()
    r = lock_root()
    swing = lambda t: .40 * (1 - smooth(-.06, sh, t)) + abs(ring(t - sh, .03, 5, 11))
    heat = lambda t: smooth(1.15, 1.9, t)
    # anticipation, tip reaches the mouth of the eye, long drive through it, last snap home
    en = lerp(be, lo, .42)
    bend = lambda t: .04 * smooth(1.7, be, t) + .15 * smooth(be, en, t) + .59 * smooth(en - .08, lo - .16, t) + .22 * smooth(lo - .18, lo, t)
    # the hook rattles on the bolt once it is caught, inside the clearance of the eye
    pos = lambda t: (ring(t - lo, .018, 4, 4), 0, 0)
    lock(r, S, heat, bend, pos, swing=swing, feed=lambda t: smooth(.70, .85, t),
         rings=lambda t: smooth(1.45, 1.8, t) * (1 - smooth(be + .25, be + .85, t)))
    f = hero(lambda t: .675 * math.sin(swing(t)) + .16 * smooth(sh + .30, sh + 1.0, t), lambda t: .75 * smooth(sh + .28, sh + .8, t), lambda t: .15 * smooth(0, .5, t))
    f.blink([.42])
    f.brow(lambda t: (.012 * smooth(sh, sh + .2, t), 0))
    bake(f.body, rot=lambda t: (.16 * (1 - smooth(sh, sh + .5, t)), 0, 0))
    sparks(W((-.42, -.12, .55)), sh, sh + .05, 10, (1, .62, .25), (0, -.4, .5), .4, .2, 5, size=.0014)
    sparks(W((-.28, -.10, .69)), lo, lo + .05, 16, (1, .55, .18), (0, -.4, .6), .35, .18, 6, size=.0012)
    dust(W((0, -.6, .1)), (.18, .08, .26), 18, 8, size=.0011, rise=.012)
    # small lamp on the eye and the bolt tip, from the side the camera ends on
    tip = area((1.0, -1.5, 1.35), (-.28, 0, .62), 0, (1, .90, .76), .5, r)
    bake_energy(tip, lambda t: 10 * S * S * smooth(be - .4, en, t))
    # door, whole lock, strip from the right-hand side, then side-on and close at the eye, riding up with the bolt
    A, TA = (-.80, -1.72, 1.12), (-.33, .10, .87)
    B, TB = W((.05, -2.95, .55)), W((.05, 0, -.04))
    M, TM = W((.46, -1.92, .06)), W((-.07, 0, -.06))
    C, TC = W((.50, -1.42, .46)), W((-.16, 0, .38))
    C2, TC2 = W((.32, -1.34, .38)), W((-.19, 0, .43))
    p, q = lambda t: smooth(.38, 1.30, t), lambda t: smooth(1.35, be + .35, t)
    c, e = lambda t: smooth(be + .15, lo - .10, t), lambda t: smooth(lo - .15, D + .25, t)
    camera(lambda t: vlerp(vlerp(vlerp(vlerp(A, B, p(t)), M, q(t)), C, c(t)), C2, e(t)),
           lambda t: vlerp(vlerp(vlerp(vlerp(TA, TB, p(t)), TM, q(t)), TC, c(t)), TC2, e(t)), 45, 4.5 / S, shake=.0009,
           kick=lambda t: (.007 * math.exp(-9 * (t - sh)) if t > sh else 0) + (.004 * math.exp(-9 * (t - lo)) if t > lo else 0))


# ---------------------------------------------------------------- 3 metals
def shot_metals(D, E):
    sp, cu = E["split"], E["curl"]
    world((.22, .18, .13), .7, (.46, .42, .34))
    CR, ST, B = enamel(), STEEL(), BRASS()
    # cream enamel interior of the machine behind the strip
    box((6, .10, 7), (0, 1.10, 0), CR, None, 0)
    for i in range(9): box((.09, .10, 7), (-1.8 + i * .45, 1.02, 0), CR, None, .035)
    for z in (-1.35, .22, 1.62):
        box((6, .14, .10), (0, .98, z), petrol(), None, .02)
        for i in range(8): cyl(.045, .05, (-1.58 + i * .45, .89, z), B, None, (math.pi / 2, 0, 0), 6)
    heat = lambda t: .15 + .85 * smooth(.10, 1.5, t)
    bend = lambda t: .04 * smooth(0, sp, t) + .20 * smooth(sp - .1, sp + 1.0, t) + .61 * smooth(cu - .40, cu + .75, t)
    bimetal(None, BIG, bend, .50, .09)
    # tick marks on the edge facing us: brass swells more, its marks move farther apart
    for off, ex, m in ((.045, .04, petrol()), (-.045, .20, mat("vinyl", (.05, .03, .02), .5))):
        for i in range(9):
            u0 = .06 + .092 * i
            o = box((.016, .024, .066), (0, -.252, 0), m, None, .003)
            def pt(t, u0=u0, ex=ex, off=off): return atl(BIG, bend(t), off, min(.985, u0 * (1 + ex * smooth(sp - .15, sp + 1.1, t))))
            bake(o, loc=lambda t, pt=pt: (pt(t)[0], -.252, pt(t)[1]), rot=lambda t, pt=pt: (0, pt(t)[2], 0))
    # clamp and hinge at the right-hand end
    box((.34, .72, .16), (.90, .02, -.27), ST, None, .025)
    box((.34, .72, .16), (.90, .02, -.63), ST, None, .025)
    for y in (-.20, .20):
        cyl(.07, .06, (.86, y, -.17), B, None, n=6)
        cyl(.10, .02, (.86, y, -.19), ST, None, n=24)
    prism([(.72, -1.7), (1.12, -1.7), (1.08, -.70), (.76, -.70)], .5, petrol(), None, (0, .10, 0), bevel=.02)
    # the bolt waiting on the tip, same part as in the lock, larger
    r = empty((.172, 0, -.0465))
    r.scale = (1.9,) * 3
    bolt(r, lambda t: lift(BIG, bend(t), .09) / 1.9)
    for size, c in (((.36, .26, .09), (-.60, 0, .445)), ((.80, .26, .09), (.255, 0, .445)), ((1.40, .30, .09), (0, .27, .445))):
        box(size, c, petrol(), r, .01)
        if size[1] < .3: box((size[0] * .97, .012, .080), (c[0], -.135, c[2]), B, r, .003)
    for x in (.02, .26): cyl(.035, .04, (x, -.03, .505), B, r, n=6)
    # heater below
    heater(None, (.16, -.05, -1.02), 2.1, heat, 15)
    heat_rings(None, (.16, -.20, -.92), lambda t: smooth(.4, 1.0, t), .24, .62, 4, .011)
    for x in (-.24, .56): box((.06, .24, .60), (x, 0, -1.36), B, None, .012)
    tube([(.62, -.05, -1.02), (.80, -.08, -1.06), (.86, -.12, -1.30), (.86, -.12, -2.4)], .040, mat("vinyl", (.08, .30, .34), .45), None, 12)
    tube([(-.30, -.05, -1.02), (-.48, -.08, -1.06), (-.54, -.10, -1.30), (-.54, -.10, -2.4)], .040, mat("vinyl", (.80, .55, .20), .45), None, 12)
    box((3.4, 1.2, .14), (0, .3, -1.72), petrol(), None, .02)
    # loose cable loom in the background
    for i in range(3): tube([(.42 + i * .09, .80, 2.4), (.42 + i * .09, .78, .6), (.62 + i * .09, .76, .0), (1.6, .76, -.2 - i * .1)], .030, mat("vinyl", ((.08, .30, .34), (.80, .55, .20), (.55, .50, .42))[i], .45), None, 10)
    three_lights((0, 0, -.1), 1.25, 1.1)
    area((-.9, -2.0, -.9), (-.1, 0, -.4), 24, (1, .80, .56), .7)
    l = point((-.15, -.65, -.72), 0, (1, .46, .12), .12)
    bake_energy(l, lambda t: 9 * heat(t) + 3 * smooth(cu - .3, cu + .4, t))
    dust((0, -.5, .1), (.7, .3, 1.), 30, 12, size=.005, rise=.09)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.85, -2.45, -.52), (-.62, -2.95, .12), k(t)), lambda t: vlerp((.13, 0, -.40), (-.02, 0, -.10), smooth(.4, cu + .5, t)), 45, 4.5,
           lambda t: (-.05, -.25, -.35), shake=.004)


# ---------------------------------------------------------------- 4 power
def shot_power(D, E):
    c = E["contact"]
    arrive = c + 1.02
    bay()
    def spin(t):
        u = max(0, t - arrive - .08)
        return 2.6 * u * u
    washer(spin)
    washer_wakes(arrive, spin)
    r = lock_root()
    bend = lambda t: .52 + .10 * smooth(0, .8, t) + .38 * smooth(.55, c, t)
    lock(r, S, lambda t: .85 + .15 * math.sin(t * 5), bend, rings=lambda t: 1 - smooth(c - .5, c - .1, t))
    # second branch of the cable: up beside the lock box and over to the control panel
    RUN = [(.95, -.12, -1.12), (.99, -.14, -.95), (.99, -.14, 1.95), (.92, -.12, 2.08), (.75, -.10, 2.12), (-.50, -.02, 2.38)]
    tube(RUN, .036, mat("vinyl", (.80, .55, .20), .45), r, 12)
    ball(.075, RUN[0], BRASS(), r, n=18)
    for z in (-.3, .6, 1.5): box((.16, .10, .05), (.92, -.12, z), BRASS(), r, .01)
    # current: contact post, then motor and panel at the same time, in full view of the camera
    live_wire([(.53, -.02, -.73), (.53, -.02, -1.05), (.95, -.10, -1.12)], c + .04, .34, r, .046, 6)
    live_wire([(.95, -.10, -1.12), (1.5, -.10, -1.30), (2.0, .1, -1.42), (2.4, .3, -1.46)], c + .40, arrive - c - .40, r, .046, 9)
    live_wire(RUN, c + .40, arrive - c - .40, r, .046, 20)
    # the contact itself: a small warm flash and sparks
    l = point((.53, -.16, -.36), 0, (1, .60, .24), .03, r)
    bake_energy(l, lambda t: (1.6 * math.exp(-5 * (t - c)) + .15) if t >= c else 0)
    sparks(W((.52, -.05, -.38)), c, c + .06, 18, (1, .60, .22), (0, -.5, .5), .40, .16, 3, size=.0011)
    o = ball(.15, (.53, -.06, -.40), puff_mat((1, .46, .08), 1.3, .55, 9), r)
    o.visible_shadow = False
    bake(o, scale=lambda t: (max(.001, (.35 + .65 * math.exp(-4 * (t - c))) if t >= c else 0),) * 3)
    dust((-.6, -.6, .9), (.9, .5, .6), 14, 5, size=.004)
    A, B = W((1.02, -1.42, .06)), W((.82, -1.70, .12))
    F, F2 = (-1.80, -2.42, 1.26), (-1.58, -2.26, 1.16)
    k, p = lambda t: smooth(0, c + .3, t), lambda t: smooth(c + .14, c + .98, t)
    e = lambda t: smooth(c + .80, D + .2, t)
    camera(lambda t: vlerp(vlerp(A, B, k(t)), vlerp(F, F2, e(t)), p(t)),
           lambda t: vlerp(vlerp(W((.44, 0, -.36)), W((.36, 0, -.32)), k(t)), (.13, .30, .59), p(t)), 45, 4 / S, shake=.0010,
           kick=lambda t: .004 * math.exp(-9 * (t - c)) if t > c else 0)


# ---------------------------------------------------------------- 5 danger
def big_washer(x, z=0.):
    """Laundromat front-loader looking at the camera, standing still."""
    M, ST, B = mat("paint", (.50, .62, .62), .42), STEEL(), BRASS()
    h = math.pi / 2
    e = empty((x, .35, z))
    box((1.06, .80, 1.62), (0, .40, .84), M, e, .03)
    box((1.00, .03, .20), (0, -.01, 1.50), petrol(), e, .012)
    box((1.04, .72, .06), (0, .40, .03), DARK(), e, .01)
    disc(.34, .02, mat("vinyl", (.03, .05, .06), .6), e, (0, -.012, .80))
    plate(circ(.335, 48), circ(.30, 48), .05, silver(), e, (0, -.03, .80), .01)
    for i in range(5): ball(.10, (-.18 + i * .09, -.03, .62 + .03 * (i % 2)), mat("vinyl", ((.80, .74, .62), (.16, .42, .46), (.86, .60, .24))[i % 3], .9), e, (1.1, .35, .8), (0, i, 0), 12)
    plate(circ(.44, 56), circ(.32, 56), .09, ST, e, (0, -.06, .80), .02)
    plate(circ(.34, 56), circ(.30, 56), .11, petrol(), e, (0, -.06, .80), .01)
    ball(.33, (0, -.055, .80), glassy((.62, .84, .92), .22), e, (1, .20, 1), n=32)
    tube([(.37, -.10, .68), (.40, -.17, .70), (.40, -.17, .90), (.37, -.10, .92)], .018, B, e, 10)
    for dz in (-.13, .13): box((.09, .06, .07), (-.44, -.06, .80 + dz), ST, e, .012)
    cyl(.055, .05, (.34, -.04, 1.50), B, e, (h, 0, 0), 24)
    box((.22, .02, .09), (-.02, -.03, 1.50), mat("emit", (.35, .62, .70), emit=.8), e, .005)
    for i in range(3): cyl(.020, .03, (-.40 + i * .07, -.03, 1.50), B, e, (h, 0, 0), 14)
    box((.34, .03, .11), (-.30, -.01, 1.32), M, e, .015)
    box((.16, .03, .20), (.36, -.01, .16), DARK(), e, .01)

def kneel(f):
    """One knee on the floor, the other foot in front. The root belongs .22 below the floor."""
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            front = o.location[0] < 0
            if o.location[2] > .4: o.rotation_euler = (-1.25 if front else .85, 0, 0)
            else: o.location = (o.location[0], -.40, .285) if front else (o.location[0], .44, .30)
    capsule(.088, .080, .10, (-.12, -.35, .42), mat("vinyl", (.10, .09, .14), .5), f.root)
    return f

def shot_danger(D, E):
    h = E["hold"]
    world((.13, .20, .26), .75, (.30, .42, .50))
    stage((.24, .29, .31), (.26, .42, .47), 1.30, 0, "paint")
    for i in range(16): box((.012, 7, .006), (-3.0 + i * .40, -2.0, .002), mat("vinyl", (.08, .12, .14), .7), None, 0)
    for i in range(12): box((8, .012, .006), (0, .30 - i * .40, .002), mat("vinyl", (.08, .12, .14), .7), None, 0)
    for x in (-1.72, -.60, .52, 1.64): big_washer(x)
    # wall above the machines: shelf, pipes, lamp, street window
    box((8, .36, .06), (0, .95, 1.72), mat("wood", (.34, .19, .09), .5, scale=3), None, .01)
    for i in range(3): tube([(-3, 1.12, 2.02 + i * .11), (3, 1.12, 2.02 + i * .11)], .030, (BRASS(), STEEL(), petrol())[i], None, 12)
    for x in (-1.9, -.4, 1.1): box((.05, .10, .42), (x, 1.15, 2.13), DARK(), None, .01)
    for i, x in enumerate((-.98, -.78, .02, .20, .95)):
        lathe([(.06, 0), (.065, .02), (.065, .18), (.03, .24), (.03, .27)], mat("vinyl", ((.86, .60, .24), (.80, .74, .62), (.12, .40, .46))[i % 3], .35), None, (x, .92, 1.75), n=18)
    box((1.5, .08, .06), (.1, .2, 3.0), mat("emit", (1, .84, .62), emit=4), None, .01)
    # wheeled basket and folded towels in the foreground
    lathe([(.17, .12), (.22, .42), (.235, .44), (.21, .44)], mat("wood", (.52, .32, .14), .7), None, (.80, -1.10, 0), n=28)
    for i in range(3): ball(.035, (.80 + .13 * math.cos(i * 2.1), -1.10 + .13 * math.sin(i * 2.1), .07), rubber(), None, n=12)
    cyl(.16, .03, (.80, -1.10, .11), DARK(), None, n=24)
    for i in range(7): ball(.10, (.80 + .11 * math.cos(i * 1.1), -1.10 + .11 * math.sin(i * 1.1), .45), mat("vinyl", ((.80, .74, .62), (.16, .42, .46), (.86, .60, .24))[i % 3], .9), None, (1.2, 1, .7), (i, i, 0), 14)
    # the grown-up kneels, the child turns from the porthole and takes the offered hand
    go = lambda t: -.17 * smooth(h + .12, D + .25, t)
    a = kneel(person((-.44, -.50, -.22), (.13, .36, .42), hair=(.10, .05, .025), pants=(.10, .09, .14), style="bun" if False else "short", yaw=1.25, shirt=(.80, .74, .62)))
    a.arm["L"].scale = (1, 1, 1.28)
    bake(a.root, loc=lambda t: (-.44 + go(t), -.50, -.22 + .008 * math.sin(t * 2.4)))
    bake(a.body, rot=lambda t: (lerp(.02, .15, smooth(.5, h, t)) - .05 * smooth(h + .2, D, t), 0, 0))
    a.arms(lambda t: {"L": (lerp(-.35, -1.45, smooth(.35, h - .25, t)), 0.), "R": (-.45, .12)})
    bake(a.head, rot=lambda t: (.14 + .05 * math.sin(t * 2), 0, -.30 + .12 * smooth(1, h, t)))
    a.brow(lambda t: (.012, .16))
    a.blink([.8, 2.7])
    c = person((.46, -.32, 0), (.80, .62, .30), hair=(.16, .08, .03), pants=(.12, .20, .34), yaw=3.4, simple=False)
    c.root.scale = (.62,) * 3
    c.arm["R"].scale = (1, 1, 1.25)
    w = lambda t: smooth(.65, h - .15, t)
    step = lambda t: .020 * abs(math.sin(t * 8)) * (smooth(.65, .9, t) * (1 - smooth(h - .4, h - .1, t)) + smooth(h + .15, h + .35, t))
    bake(c.root, loc=lambda t: (lerp(.46, .16, w(t)) + go(t), lerp(-.32, -.675, w(t)), step(t)), rot=lambda t: (0, 0, lerp(3.55, 4.95, smooth(.55, h - .35, t))))
    c.arms(lambda t: {"R": (lerp(-.15, -1.90, smooth(1.15, h, t)), 0.), "L": (-.10, .18)})
    bake(c.head, rot=lambda t: (lerp(.05, -.22, smooth(.9, h, t)), 0, .45 * smooth(.25, .9, t) * (1 - smooth(1.2, h, t)) + .12 * smooth(1.2, h, t)))
    c.blink([1.5, 2.9])
    area((-2.4, -3.2, 2.7), (-.1, -.4, .7), 175, (1, .86, .68), 1.5)
    area((2.6, -2.2, 2.0), (0, -.2, .7), 100, (.45, .70, 1), 1.6)
    area((.3, .10, 2.8), (0, -.6, .6), 60, (1, .80, .56), 1.0)
    l = point((0, -3.0, 2.0), 0, (1, .72, .42), .25)                 # a car passing outside
    bake_energy(l, lambda t: 40 * math.exp(-((t - 1.2) / .55) ** 2))
    bake(l, loc=lambda t: (-3 + 2.4 * t, -3.0, 1.7))
    dust((0, -.9, 1.1), (1.0, .5, .8), 26, 9, size=.005, rise=.02)
    k = lambda t: smooth(-.3, D + .2, t)
    camera(lambda t: vlerp((.95, -4.55, 1.35), (.22, -3.55, .98), k(t)), lambda t: vlerp((.02, 0, .70), (-.16, -.4, .60), k(t)), 45, 4, lambda t: (-.1, -.6, .8), shake=.003)


# ---------------------------------------------------------------- 6 spin
def shot_spin(D, E):
    wa, se = E["wait"], E["seat"]
    world((.22, .22, .20), .7, (.45, .46, .44))
    CR, ST, B, h = enamel(), STEEL(), BRASS(), math.pi / 2
    zc = .12
    stage((.34, .19, .10), (.16, .34, .36), 1.6, -1.55, "wood")
    plate(rrect(2.6, 3.6, .10), circ(.50, 40, 0, zc - .30), .06, CR, None, (0, .10, .30), .012)
    for sg in (-1, 1): box((.05, 1.1, 3.5), (sg * 1.26, .65, .30), CR, None, .01)
    # drum, seen through the closed door
    def ang(t):
        u = max(0, t - se)
        return 21 * (u * u / 1.0 if u < .5 else .25 + (u - .5))
    d = empty((0, .42, zc))
    bake(d, rot=lambda t: (0, ang(t), 0))
    plate(circ(.50, 64), circ(.48, 64), .50, ST, d, bevel=.005)
    disc(.49, .03, ST, d, (0, .25, 0))
    for i in range(3):
        a = 2 * math.pi * i / 3 + .5
        box((.13, .46, .06), (.42 * math.cos(a), 0, .42 * math.sin(a)), silver(), d, .02, (0, -a, 0))
        box((.36, .03, .055), (.22 * math.cos(a), .225, .22 * math.sin(a)), silver(), d, .012, (0, -a, 0))
    for q, n in ((.16, 8), (.28, 14), (.40, 20)):
        for i in range(n): disc(.014, .02, DARK(), d, (q * math.cos(2 * math.pi * i / n), .232, q * math.sin(2 * math.pi * i / n)), 10)
    cyl(.07, .05, (0, .215, 0), B, d, (h, 0, 0), 28)
    cols = [(.82, .76, .64), (.08, .34, .42), (.88, .56, .14), (.52, .62, .68), (.22, .30, .50)]
    rnd = random.Random(7)
    for i in range(17):
        a0, r0 = -h + (i / 16 - .5) * 1.9, rnd.uniform(.24, .37)
        a1, y = -h + (i / 17 - .5) * 6.283, rnd.uniform(-.14, .12)
        o = ball(rnd.uniform(.10, .135), (0, 0, 0), mat("vinyl", cols[i % 5], .92), d, (1.25, .95, .72), (i, i * 1.7, i * .6), 16)
        bake(o, loc=lambda t, a0=a0, r0=r0, a1=a1, y=y: (lambda k: (lerp(r0, .385, k) * math.cos(lerp(a0, a1, k)), y, lerp(r0, .385, k) * math.sin(lerp(a0, a1, k))))(smooth(se + .05, se + .55, t)))
    wm = own("drop", (.42, .70, .95), .72, .16, .04)
    for i, x in enumerate((-.20, .06, .24)): flow([(x, .12, zc - .10), (x, .11, zc - .30), (x, .10, zc - .44)], lambda t: 1 - smooth(se, se + .1, t), wm, 3, .9, .015, seed=i)
    # closed door
    plate(circ(.60, 72), circ(.485, 72), .11, ST, None, (0, .02, zc), .028)
    plate(circ(.505, 72), circ(.462, 72), .13, petrol(), None, (0, .02, zc), .012)
    ball(.47, (0, .0, zc), glassy((.62, .84, .92), .13), None, (1, .14, 1), n=44)
    for i in range(8): cyl(.018, .02, (.545 * math.cos(i * .785 + .39), -.04, zc + .545 * math.sin(i * .785 + .39)), B, None, (h, 0, 0), 6)
    for z in (-.12, .12): box((.12, .09, .09), (-.62, .01, zc + z), ST, None, .015)
    tube([(.54, -.03, zc - .16), (.57, -.13, zc - .13), (.57, -.13, zc + .13), (.54, -.03, zc + .16)], .026, B, None, 14)
    # large round window showing the lock
    X, Z, q = .20, 1.23, .60
    disc(.44, .03, petrol(), None, (X, .055, Z), 64)
    plate(circ(.475, 72), circ(.420, 72), .24, B, None, (X, -.06, Z), .014)
    plate(circ(.500, 72), circ(.465, 72), .06, ST, None, (X, .04, Z), .01)
    for i in range(10): cyl(.014, .02, (X + .448 * math.cos(i * .628), -.185, Z + .448 * math.sin(i * .628)), ST, None, (h, 0, 0), 6)
    r = empty((X + .28 * q, -.10, Z - .22 * q))
    r.scale = (q,) * 3
    bend = lambda t: .07 * smooth(.2, wa, t) + .75 * smooth(wa - .05, se - .10, t) + .18 * smooth(se - .10, se, t)
    lock_core(r, None, bend, q)
    g = empty((0, 0, 0), r)
    bake(g, loc=lambda t: (-.10 * (1 - smooth(.10, .50, t)), 0, .10 * (1 - smooth(.10, .55, t)) + abs(ring(t - .55, .02, 5, 9))))
    hook_piece(g, .40)
    for sg in (-1, 1): box((.15, .24, .07), (-.28 + sg * .215, .02, .445), ST, r, .01)
    prism([(.09, -.40), (.29, -.40), (.25, -.14), (.15, -.14)], .05, ST, r, (0, .20, 0))
    tube([(.56, -.01, Z - .33), (.70, -.01, .70), (.70, -.01, .30), (.60, -.02, zc + .05)], .014, B, None, 10)
    ball(.028, (.60, -.03, zc + .05), B, None, n=16)
    # controls beside the round window
    cyl(.13, .06, (-.56, .04, 1.34), ST, None, (h, 0, 0), 36)
    cyl(.10, .10, (-.56, .01, 1.34), B, None, (h, 0, 0), 28)
    box((.018, .03, .08), (-.56, -.05, 1.38), DARK(), None, .004)
    box((.30, .03, .13), (-.56, .06, 1.05), petrol(), None, .015)
    for i in range(3):
        cyl(.026, .03, (-.65 + i * .09, .04, 1.05), DARK(), None, (h, 0, 0), 16)
        o = cyl(.022, .02, (-.65 + i * .09, .02, 1.05), mat("emit", (1, .62, .22), emit=4), None, (h, 0, 0), 16)
        bake(o, scale=lambda t, i=i: (max(.001, smooth(se - .5 + i * .22, se - .4 + i * .22, t)),) * 3)
    box((.62, .04, .20), (-.55, .05, -.78), CR, None, .02)
    box((.24, .03, .035), (-.55, .02, -.76), ST, None, .01)
    three_lights((0, 0, .5), 2.1, 1.5)
    area((.2, -1.5, 2.2), (X, 0, Z), 26, (1, .92, .80), .6)
    l = point((0, .22, zc + .28), 0, (1, .78, .50), .06)
    bake_energy(l, lambda t: 5 + 9 * smooth(se - .05, se + .3, t))
    l = point((X, -.42, Z - .20), 0, (1, .48, .12), .05)
    bake_energy(l, lambda t: 1 + 3.2 * smooth(wa - .5, se, t) + (5 * math.exp(-6 * (t - se)) if t > se else 0))
    dust((0, -.7, .6), (.8, .3, 1.), 22, 4, size=.004)
    k, p = lambda t: smooth(0, se, t), lambda t: smooth(se - .05, D + .1, t)
    camera(lambda t: vlerp(vlerp((-.75, -3.75, .95), (.42, -3.45, .82), k(t)), (.10, -3.10, .35), p(t)),
           lambda t: vlerp(vlerp((.03, 0, .32), (.06, 0, .42), k(t)), (.03, 0, .22), p(t)), 45, 5, lambda t: (.05, -.08, .6), shake=.003,
           kick=lambda t: .006 * smooth(se, se + .5, t))


# ---------------------------------------------------------------- 7 close
def shot_close(D, E):
    tu, pk = E["tug"], E["peek"]
    bay()
    washer()
    r = lock_root()
    def pull(t):                                                      # two gentle tugs, the bolt holds
        return sum(smooth(a, a + .16, t) * (1 - smooth(a + .26, a + .54, t)) for a in (tu, tu + .72))
    rel = lambda t: smooth(D - .36, D - .02, t)
    # the door rattles inside the clearance of the eye, never through the bolt
    pos = lambda t: (-.021 * pull(t) + START[0] * rel(t), .010 * math.sin(t * 50) * pull(t), START[2] * rel(t))
    bend = lambda t: 1 - .13 * smooth(1.8, D - 1.0, t) - .87 * smooth(D - 1.0, D - .33, t)
    heat = lambda t: .72 - .27 * smooth(1.6, D - .3, t) + .05 * math.sin(t * 3) * (1 - smooth(D - 1, D - .3, t))
    lock(r, S, heat, bend, pos, feed=lambda t: smooth(D - .5, D - .1, t))
    f = tugger(pull, lambda t: smooth(1.62, 2.1, t))
    f.brow(lambda t: (.022 * smooth(tu + .1, tu + .4, t), .22 * smooth(tu, tu + .5, t)))
    f.blink([.12, 1.45])
    dust(W((0, -.6, .1)), (.16, .08, .25), 22, 3, size=.0011, rise=.012)
    # warm fill on the front of the washer, gone before the lock close-up so that the loop light matches the hook
    l = area((-2.3, -1.2, 1.7), (-.3, .3, .8), 0, (1, .90, .78), 1.0)
    bake_energy(l, lambda t: 45 * (1 - smooth(1.5, pk - .2, t)))
    # opening from about 35 degrees round to the front: door ring, glass and handle in view, then in to the lock
    A, A2, TA, TA2 = (-2.03, -2.33, 1.17), (-1.84, -2.14, 1.10), (-.33, .10, .74), (-.31, .10, .75)
    B, TB = W((-.30, -1.75, 1.05)), W((-.18, 0, .20))
    a, p, q = lambda t: smooth(-.2, 1.7, t), lambda t: smooth(1.35, pk, t), lambda t: smooth(pk - .1, D - .08, t)
    camera(lambda t: vlerp(vlerp(vlerp(A, A2, a(t)), B, p(t)), W(C0), q(t)), lambda t: vlerp(vlerp(vlerp(TA, TA2, a(t)), TB, p(t)), W(T0), q(t)), 45, 4 / S,
           lambda t: vlerp((-.36, .10, .85), W((-.15, -.05, .2)), p(t)), shake=.0009, kick=lambda t: .0028 * pull(t))

def live_amber():
    """Saturated amber that stays amber on screen (hot() burns out to cream)."""
    return mat("emit", (1, .40, .04), emit=1.9)

def live_wire(path, t0, dur, parent, r, n):
    """Current running along a cable: a big bright bead, and the cable behind it stays lit."""
    m = live_amber()
    b = ball(r * 2.3, path[0], m, parent, n=16)
    b.visible_shadow = False
    bake(b, loc=lambda t: along(path, (t - t0) / dur), scale=lambda t: (1, 1, 1) if t0 <= t <= t0 + dur else (0, 0, 0))
    for i in range(n):
        o = tube([along(path, (i + j / 3) / n) for j in range(4)], r, m, parent, 10)
        o.visible_shadow = False
        show_from(o, t0 + dur * (i + 1) / n)

def washer_wakes(t0, spin):
    """Everything that switches on when the current arrives at t0: display, lamps, dial, motor, porthole, turning laundry."""
    half = math.pi / 2
    m = live_amber()
    on = lambda t: smooth(t0, t0 + .22, t)
    # display sweeps on, lamps follow one after the other, ring round the dial
    s_ = box((.010, .205, .068), (-.190, .46, 1.17), m, None, .003)
    bake(s_, scale=lambda t: (max(.001, on(t)), max(.001, on(t)), max(.001, on(t))))
    for i in range(4):
        o = cyl(.021, .016, (-.191, .64 + i * .05, 1.17), m, None, (0, half, 0), 18)
        bake(o, scale=lambda t, i=i: (max(.001, smooth(t0 + .08 + .08 * i, t0 + .18 + .08 * i, t)),) * 3)
    e = empty((-.183, .20, 1.17), None, (0, 0, half))
    o = plate(circ(.070), circ(.056), .012, m, e, bevel=0)
    bake(o, scale=lambda t: (max(.001, on(t)),) * 3)
    # glowing bands round the motor
    for x in (.585, .725):
        o = cyl(.110, .022, (x, .12, .20), m, None, (0, half, 0), 32)
        bake(o, scale=lambda t: (max(.001, on(t)), max(.001, on(t)), 1))
    # porthole: a ring of light runs round inside the glass and the inside turns amber
    live_wire([(-.140, .375 + .220 * math.cos(2 * math.pi * i / 36 + half), .72 + .220 * math.sin(2 * math.pi * i / 36 + half)) for i in range(37)], t0, .30, None, .013, 12)
    g = empty((-.10, .375, .72), None, (0, 0, half))
    h = disc(.205, .004, own("portglow", (1, .50, .12), .30, 1.3, .5, (1, .44, .07)), g)
    h.visible_shadow = False
    bake(h, scale=lambda t: (max(.001, on(t)), 1, max(.001, on(t))))
    # laundry just behind the glass and the brass seams of the drum ribs make the turning readable
    d = empty((.57, .375, .72), None, (0, 0, half))
    bake(d, rot=lambda t: (0, spin(t), half))
    cols = [(.82, .76, .64), (.08, .34, .42), (.88, .60, .16), (.52, .62, .68), (.22, .30, .50)]
    for i in range(5):
        a = 2 * math.pi * i / 5
        ball(.074, (.140 * math.cos(a), .53 - .03 * (i % 2), .140 * math.sin(a)), mat("vinyl", cols[i], .9), d, (1.05, .9, .8), (i, i * 2, i), 16)
    for i in range(3):
        a = 2 * math.pi * i / 3 + .4
        box((.016, .50, .045), (.352 * math.cos(a), 0, .352 * math.sin(a)), BRASS(), d, .005, (0, -a, 0))
    for loc, e_ in (((-.06, .375, .80), 7), ((.40, .375, .86), 16), ((-.46, .40, .74), 4), ((-.36, .50, 1.17), 1.6), ((.66, -.12, .30), 2.5)):
        l = point(loc, 0, (1, .56, .20), .06)
        bake_energy(l, lambda t, e_=e_: e_ * on(t))

def tugger(pull, let_go):
    """The hero beside the porthole, clear of the glass, near hand really on the brass handle. pull(t), let_go(t) in 0..1."""
    X, Y, YAW = -.575, .42, 1.15
    f = person((X, Y, 0), yaw=YAW, **HERO)
    lean = lambda t: .09 - .15 * pull(t) - .05 * let_go(t)
    back = lambda t: .10 * let_go(t)
    bake(f.root, loc=lambda t: (X - back(t), Y, 0))
    bake(f.body, rot=lambda t: (lean(t), 0, 0))
    def reach(t):
        """Pitch, outward angle and length that bring the hand onto the handle."""
        dx, dy, dz = -.274 - .006 * pull(t) - X, .050 - Y, .755 - .5
        x, y = dx * math.cos(YAW) + dy * math.sin(YAW), -dx * math.sin(YAW) + dy * math.cos(YAW)
        a = lean(t)
        y, z = y * math.cos(a) + dz * math.sin(a), -y * math.sin(a) + dz * math.cos(a)
        x, z = x + .225, z - .4
        n = math.sqrt(x * x + y * y + z * z)
        return math.asin(clamp(y / n, -1, 1)), math.atan2(-x, -z), n / .335
    def near(t):
        p, o, n = reach(t)
        g = let_go(t)
        return (lerp(p, -.35, g), lerp(o, .22, g))
    f.arms(lambda t: {"L": near(t), "R": (-.30 + .25 * pull(t), .30)})
    bake(f.arm["L"], scale=lambda t: (1, 1, lerp(reach(t)[2], 1.05, let_go(t))))
    bake(f.head, rot=lambda t: (.12 - .16 * pull(t), .05 * pull(t), -.60 - .15 * smooth(1.15, 1.6, t)))
    return f
