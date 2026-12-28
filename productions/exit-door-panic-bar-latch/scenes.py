"""Scenes of exit-door-panic-bar-latch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
PI = math.pi
BARZ, LATZ = .75, 1.04          # height of the crossbar and of the latch on every full-size door

WOODL = lambda: mat("wood", (.46, .24, .10), .5, scale=3)
WOODD = lambda: mat("wood", (.20, .10, .045), .55, scale=3)
CREM = lambda: mat("paint", (.72, .62, .46), .5)
PET = lambda: mat("paint", (.025, .135, .165), .4)
PETL = lambda: mat("paint", (.07, .25, .29), .45)
STONE = lambda: mat("concrete", (.46, .43, .38), .85, scale=4)
SNOW = lambda: mat("vinyl", (.78, .85, .92), .8)
LAMP = lambda: mat("emit", (1, .70, .36), emit=7.)


# ---------------------------------------------------------------- small helpers
def circ(r, n=48):
    return [(r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n)) for i in range(n)]


def hexbolt(loc, r, parent=None, m=None):
    prism([(r * math.cos(PI * i / 3), r * math.sin(PI * i / 3)) for i in range(6)], r * .8, m or BRASS(), parent, loc, bevel=.003)


def seg_slope(keys, i, k):
    return (keys[i + 1][1][k] - keys[i][1][k]) / (keys[i + 1][0] - keys[i][0])


def key_slope(keys, i, k):
    if i == 0: return seg_slope(keys, 0, k) * .6
    if i == len(keys) - 1: return seg_slope(keys, i - 1, k) * .4
    a, b = seg_slope(keys, i - 1, k), seg_slope(keys, i, k)
    return 0. if a * b <= 0 else 2 * a * b / (a + b)


def track(keys):
    """Continuous camera path through [(time, (x, y, z)), ...] without stops or overshoot."""
    def fn(t):
        if t <= keys[0][0]: return keys[0][1]
        for i in range(len(keys) - 1):
            a, b = keys[i], keys[i + 1]
            if t <= b[0]:
                h = b[0] - a[0]; u = (t - a[0]) / h
                return tuple((2 * u ** 3 - 3 * u * u + 1) * a[1][k] + (u ** 3 - 2 * u * u + u) * h * key_slope(keys, i, k)
                             + (3 * u * u - 2 * u ** 3) * b[1][k] + (u ** 3 - u * u) * h * key_slope(keys, i + 1, k) for k in range(3))
        return keys[-1][1]
    return fn


def rel(l, yaw, x, y, z):
    """World point of a position given in the own space of something standing at l and turned by yaw."""
    c, s = math.cos(yaw), math.sin(yaw)
    return (l[0] + x * c - y * s, l[1] + x * s + y * c, l[2] + z)


def rest_hand(l, yaw, side):
    return rel(l, yaw, -.29 if side == "L" else .29, -.05, .57)


def hand_to(f, side, loc, yaw, goal, hi=1.6):
    """Aim an arm so the hand centre follows goal(t) in world space; the soft toy arm stretches a little."""
    sx = -.225 if side == "L" else .225
    def sol(t):
        l, g = loc(t), goal(t); dx, dy = g[0] - l[0], g[1] - l[1]; c, s = math.cos(yaw), math.sin(yaw)
        x, y, z = dx * c + dy * s - sx, -dx * s + dy * c, g[2] - l[2] - .9
        d = max(1e-4, math.sqrt(x * x + y * y + z * z))
        return math.asin(clamp(y / d, -1, 1)), math.atan2(-x, -z), clamp(d / .335, .8, hi)
    bake(f.arm[side], rot=lambda t: (sol(t)[0], sol(t)[1], 0), scale=lambda t: (1, 1, sol(t)[2]))


def gait(f, on, freq=9.):
    """Swing legs and shoes while on(t) > 0."""
    for o in list(f.root.children):
        if o.type == "MESH" and abs(o.location[0]) > .1:
            x, y, z = tuple(o.location); sg = 1 if x > 0 else -1
            th = lambda t, sg=sg: .5 * sg * math.sin(freq * t) * on(t)
            if z > .4: bake(o, rot=lambda t, th=th: (th(t), 0, 0))
            else: bake(o, loc=lambda t, th=th, x=x, y=y, z=z, sg=sg: (x, y + .42 * math.sin(th(t)), z + .05 * on(t) * max(0, -sg * math.cos(freq * t))))


def tiles(nx, ny, s, x0, y0, m, z=0.):
    for i in range(nx):
        for j in range(ny):
            if (i + j) % 2: box((s * .985, s * .985, .012), (x0 + (i + .5) * s, y0 + (j + .5) * s, z + .004), m, None, 0)


def picture_frame(loc, w, h, col):
    x, y, z = loc
    plate(rrect(w, h, .03), rrect(w - .09, h - .09, .02), .05, BRASS(), None, loc)
    box((w - .06, .02, h - .06), (x, y + .01, z), mat("paint", col, .6), None, 0)
    prism([(-w * .4, -h * .38), (w * .4, -h * .38), (w * .12, h * .15), (-.02, -h * .08), (-w * .18, h * .24)], .012, PETL(), None, (x, y - .008, z), bevel=0)


def street_lamp(loc, h=2.2, e=60):
    x, y, z = loc
    lathe([(.11, 0), (.12, .06), (.06, .14), (.035, .3), (.03, h - .1), (.07, h - .06), (.03, h)], DARK(), None, loc, n=18)
    lathe([(.07, 0), (.12, .24), (.001, .25)], LAMP(), None, (x, y, z + h), n=6)
    lathe([(.16, 0), (.13, .05), (.03, .14), (.02, .2), (.001, .22)], DARK(), None, (x, y, z + h + .25), n=6)
    return point((x, y - .25, z + h + .1), e, AMBER, .12)


# ---------------------------------------------------------------- the door, the same in every shot
def leaf(hinge, w=1.1, h=2.1):
    """Petrol exit door. Hinge line on the local Z axis, width along +X, inside face at y=0 looking to -Y."""
    box((w, .08, h), (w / 2, .04, h / 2), PET(), hinge, .012)
    box((w - .14, .012, .24), (w / 2, -.005, .18), STEEL(), hinge, .004)
    for x in (.11, w / 2, w - .11):
        for z in (.09, .27): ball(.012, (x, -.012, z), BRASS(), hinge, n=8)
    zw = h * .765
    plate(rrect(.42, .50, .07), rrect(.32, .40, .05), .115, STEEL(), hinge, (w / 2, .04, zw), .008)
    box((.34, .088, .42), (w / 2, .04, zw), own("doorpane", (.95, .60, .28), 1., .9, .15, (1, .55, .2)), hinge, 0)
    for d in (-.08, 0, .08): box((.006, .096, .40), (w / 2 + d, .04, zw), DARK(), hinge, 0)
    for d in (-.10, 0, .10): box((.32, .096, .006), (w / 2, .04, zw + d), DARK(), hinge, 0)
    for z in (.28, h * .5, h - .24):
        cyl(.022, .15, (0, -.016, z), BRASS(), hinge, n=16); box((.09, .012, .13), (.05, -.004, z), BRASS(), hinge, .003)
    cyl(.045, .03, (w - .12, .09, LATZ * h / 2.1), BRASS(), hinge, (PI / 2, 0, 0), 24)


def bar_at(z, p):
    """Position (y, z) of the crossbar when pressed by p, seen in the space of the door."""
    a = .55 * p
    return -.06 - .13 * math.cos(a) + .06 * math.sin(a), z + .06 - .13 * math.sin(a) - .06 * math.cos(a)


def on_bar(H, yaw, x, z, p, dy=-.075, dz=.035):
    y, zz = bar_at(z, p)
    return rel(H, yaw, x, y + dy, zz + dz)


def panic(par, press, x0=.12, x1=.98, z=BARZ):
    """Vermilion crossbar on two swinging arms, with steel end cases."""
    for x in (x0, x1):
        box((.10, .055, .24), (x, -.0275, z + .06), STEEL(), par, .014)
        for dz in (-.08, .09): hexbolt((x, -.058, z + .06 + dz), .016, par)
        cyl(.030, .125, (x, -.06, z + .06), BRASS(), par, (0, PI / 2, 0), 20)
    pv = empty((0, -.06, z + .06), par); bake(pv, rot=lambda t: (.55 * press(t), 0, 0))
    for x in (x0, x1): tube([(x, 0, 0), (x, -.08, .005), (x, -.13, -.06)], .024, SAFE(), pv, 12)
    cyl(.036, x1 - x0 + .10, ((x0 + x1) / 2, -.13, -.06), SAFE(), pv, (0, PI / 2, 0), 24)
    for x in (x0 - .05, x1 + .05): ball(.038, (x, -.13, -.06), SAFE(), pv, n=16)
    return pv


def rimlatch(par, back, w=1.1, z=LATZ):
    """Vermilion latch bolt in the free edge of the door; back(t) 0..1 draws it in."""
    box((.13, .06, .15), (w - .075, -.03, z), STEEL(), par, .014)
    for dx in (-.04, .04): hexbolt((w - .075 + dx, -.063, z), .014, par)
    box((.012, .07, .16), (w + .003, .04, z), BRASS(), par, .003)
    b = box((.17, .046, .075), (w + .04, .04, z), SAFE(), par, .012)
    bake(b, loc=lambda t: (w + .04 - .125 * back(t), .04, z))


def toyhand(par, lx, coat):
    """Round toy hand resting on top of a bar; origin is the contact point on the bar, sleeve leaves upwards towards lx."""
    K = mat("vinyl", SKIN, .42); C = mat("vinyl", coat, .5)
    ball(.17, (0, 0, .12), K, par, (1.05, .9, .74))
    for i in range(4): capsule(.050, .043, .12, (-.108 + .072 * i, -.125, .09), K, par, (.32, 0, 0), 14)
    capsule(.05, .045, .10, (.17 if lx < 0 else -.17, -.05, .12), K, par, (.2, -.5 if lx < 0 else .5, 0), 14)
    ball(.155, (lx * .10, .01, .27), mat("vinyl", (.8, .75, .65), .5), par, (1, 1, .45), (0, .3 * lx, 0))
    tube([(lx * .10, .01, .28), (lx * .35, .04, .62), (lx, .10, 1.6)], .135, C, par, 20)
    ball(.018, (lx * .16 - .02, -.135, .38), BRASS(), par, n=10)


# ---------------------------------------------------------------- 1 hook: hallway, bump, open
def shot_hook(D, E):
    b, o = E["bump"], E["open"]; c = b - .05
    exit_set()
    # locked: the first knock only rattles door and bolt. The slam draws the bolt, a slit of light appears, then the door bursts open
    swing = lambda t: max(0, ring(t - .08, .010, 8, 6)) + .055 * smooth(c + .17, c + .34, t) + .50 * smooth(o - .12, o + .50, t) + .05 * smooth(o + .30, D + .25, t)
    press = lambda t: knock_press(t, c)
    back = lambda t: clamp(.16 * abs(ring(t - .08, 1, 6, 4)) + smooth(c + .04, c + .17, t))
    hd = exit_door(swing, press, back)
    knock_hip(hd, lambda t: t, c, o)
    exit_lights(swing)
    dust((1.0, .75, .95), (.30, .35, .45), 28, 3, size=.005)
    # the hip keeps to the left third; bar, right arm, bolt and keeper fill the rest of the picture
    p0, q0, f0 = hook_view()
    camera(track([(0, p0), (.45, (1.02, -1.22, .96)), (1.20, (1.10, -1.55, 1.00)), (b + .20, (1.18, -2.00, 1.03)), (D, (1.30, -1.95, 1.02))]),
           track([(0, q0), (.45, (.74, -.18, .73)), (1.20, (.745, -.15, .80)), (b + .20, (.79, -.15, .86)), (D, (.82, -.10, .86))]), 45, 5,
           track([(0, f0), (1.20, (.90, -.20, .82)), (b + .20, (.95, -.14, .85)), (D, (.92, .15, .85))]), .0012, 2,
           lambda t: .010 * math.exp(-9 * (t - c)) if t >= c else (.007 * math.exp(-10 * (t - .07)) if t >= .07 else 0))


# ---------------------------------------------------------------- 2 fire: silent theatre front, then the odd latch
def theatre_front(open_doors):
    S, S2, G = STONE(), mat("concrete", (.33, .33, .33), .85, scale=4), own("nightglass", (.07, .16, .24), 1., .12, .12, (.2, .45, .7))
    for sg in (-1, 1): box((2.0, .4, 4.4), (sg * 1.8, 0, 2.2), S, None, 0)
    box((1.6, .4, 2.1), (0, 0, 3.35), S, None, 0)
    box((6.1, .8, .24), (0, -.35, -.12), S2, None, .02)
    for i in range(3): box((2.8 + .3 * i, .34, .08), (0, -.90 - .32 * i, -.06 - .07 * i), S2, None, .015)
    for x in (-2.35, -1.12, 1.12, 2.35):
        lathe([(.21, 0), (.21, .08), (.16, .14), (.15, .2), (.125, 2.85), (.15, 2.92), (.21, 3.02), (.21, 3.12)], S, None, (x, -.45, 0), n=24)
    box((6.0, .75, .30), (0, -.25, 3.27), S, None, .02); box((6.2, .85, .06), (0, -.27, 3.45), SNOW(), None, .025)
    for i in range(22): box((.11, .10, .10), (-2.8 + i * .267, -.66, 3.10), S2, None, 0)
    prism([(-2.95, 0), (2.95, 0), (0, 1.0)], .55, S, None, (0, -.12, 4.4), bevel=.02); prism([(-2.3, .1), (2.3, .1), (0, .82)], .02, S2, None, (0, -.40, 4.42), bevel=0)
    for sg in (-1, 1): box((3.15, .62, .07), (sg * 1.48, -.12, 4.95), SNOW(), None, .025, (0, sg * .327, 0))
    for sg in (-1, 1):                                                            # brass theatre masks
        ball(.19, (sg * .24, -.42, 4.72), BRASS(), None, (.85, .4, 1.1), (0, sg * .15, 0), 20)
        for e in (-.06, .06): ball(.032, (sg * .24 + e, -.49, 4.77), DARK(), None, (1.3, .5, .8), n=10)
        tube([(sg * .24 - .08, -.485, 4.65), (sg * .24, -.50, 4.65 - sg * .045), (sg * .24 + .08, -.485, 4.65)], .013, DARK(), None, 8)
    for x in (-1.72, 0, 1.72):
        a = [(-.28, 0), (.28, 0)] + [(.28 * math.cos(PI * i / 12), .48 + .28 * math.sin(PI * i / 12)) for i in range(13)]
        prism([(u * 1.22, v * 1.07 - .04) for u, v in a], .06, S2, None, (x, -.22, 3.55)); prism(a, .04, G, None, (x, -.25, 3.56), bevel=0)
        box((.025, .03, .76), (x, -.275, 3.94), WOODD(), None, 0); box((.56, .03, .025), (x, -.275, 4.0), WOODD(), None, 0)
    fan = [(.60 * math.cos(PI * i / 20), .60 * math.sin(PI * i / 20)) for i in range(21)]
    prism([(u * 1.15, v * 1.12) for u, v in fan], .08, S2, None, (0, -.21, 2.37)); prism(fan, .05, G, None, (0, -.24, 2.39), bevel=0)
    for i in range(1, 6): a = PI * i / 6; tube([(0, -.27, 2.40), (.58 * math.cos(a), -.27, 2.40 + .58 * math.sin(a))], .012, BRASS(), None, 8)
    for sg in (-1, 1):
        box((.10, .5, 2.32), (sg * .82, 0, 1.16), WOODD(), None, .02)
        plate(rrect(.56, .9, .03), rrect(.46, .8, .02), .05, BRASS(), None, (sg * 1.72, -.22, 1.45)); box((.50, .03, .84), (sg * 1.72, -.205, 1.45), PETL(), None, 0)
        disc(.13, .02, CREM(), None, (sg * 1.72, -.23, 1.58)); prism([(-.16, 0), (.16, 0), (.08, .22), (-.08, .22)], .02, WOODL(), None, (sg * 1.72, -.23, 1.12), bevel=0)
        h = empty((sg * .77, .06, 0)); bake(h, rot=lambda t, sg=sg: (0, 0, -sg * 1.5 * open_doors(t)))
        box((.76, .06, 2.24), (-sg * .38, 0, 1.13), WOODL(), h, .012)
        for z, hh in ((.45, .55), (1.55, 1.1)): plate(rrect(.56, hh, .03), rrect(.46, hh - .1, .02), .09, WOODD(), h, (-sg * .38, 0, z))
        tube([(-sg * .68, -.05, .85), (-sg * .68, -.10, .90), (-sg * .68, -.10, 1.15), (-sg * .68, -.05, 1.20)], .015, BRASS(), h, 8)
    for sg in (-1, 1):
        box((2.4, 1.6, 5.0), (sg * 4.25, .5, 2.2), mat("concrete", (.12, .20, .24), .9, scale=4), None, 0); box((2.5, 1.7, .08), (sg * 4.25, .5, 4.74), SNOW(), None, .03)
        for z in (1.2, 2.5, 3.7): box((.5, .04, .75), (sg * 3.6, -.32, z), G, None, .01)


def shot_fire(D, E):
    th, la = E["theatre"], E["latch"]
    world((.13, .20, .29), .9, (.05, .11, .20))
    theatre_front(lambda t: smooth(th + .45, th + 1.75, t))
    box((18, 14, .1), (0, -7.4, -.31), mat("concrete", (.30, .34, .38), .9, scale=5), None, 0)
    for i in range(14): ball(.5, (-2.9 + (i * 1.37) % 5.8, -1.9 - (i * .83) % 4.2, -.27), SNOW(), None, (.7 + .1 * (i % 4), .35, .07), n=14)
    lp = street_lamp((1.28, -1.95, -.26), 2.25, 0); bake_energy(lp, lambda t: 170 * (1 - .55 * smooth(th + .1, th + 1.3, t)) * (1 + .06 * wob(t, 4, 5)))
    dust((0, -4.0, 2.3), (2.2, 2.6, 2.2), 55, 5, (.75, .88, 1), .015, -.30)
    # foyer: mustard walls, teal curtains, one plain door
    Y = 6.0; WL, TE = mat("concrete", (.46, .35, .16), .85, scale=2), mat("vinyl", (.03, .22, .23), .8)
    box((5.4, 6.0, .1), (0, 3.15, -.05), WOODL(), None, 0)
    for i in range(12): box((.012, 6, .006), (-2.4 + i * .43, 3.15, .002), WOODD(), None, 0)
    box((1.3, 5.0, .02), (0, 3.0, .008), TE, None, .005)
    box((5.4, .2, 3.8), (0, Y + .1, 1.9), WL, None, 0); box((5.4, 6, .1), (0, 3.15, 3.75), CREM(), None, 0)
    for sg in (-1, 1): box((.2, 6, 3.8), (sg * 2.65, 3.15, 1.9), WL, None, 0)
    for y in (1.6, 3.2, 4.8): box((5.2, .16, .16), (0, y, 3.62), WOODD(), None, .02)
    for x, w in ((-1.72, 1.80), (1.50, 2.10)):
        box((w, .04, .86), (x, Y - .02, .43), WOODD(), None, .01); box((w, .08, .05), (x, Y - .03, .88), BRASS(), None, .01)
        for i in range(3): plate(rrect(.42, .56, .03), rrect(.34, .48, .02), .03, WOODL(), None, (x - .55 + .55 * i, Y - .045, .46))
    dx = -.22
    box((1.10, .10, 2.10), (dx, Y - .05, 1.05), WOODL(), None, .012)
    for x in (dx - .27, dx + .19):
        for z, h in ((.48, .62), (1.56, .78)): plate(rrect(.38, h, .03), rrect(.29, h - .09, .02), .03, WOODD(), None, (x, Y - .105, z))
    for sg in (-1, 1): box((.12, .18, 2.24), (dx + sg * .62, Y - .05, 1.12), WOODD(), None, .02)
    box((1.44, .2, .15), (dx, Y - .05, 2.24), WOODD(), None, .02); box((1.56, .24, .05), (dx, Y - .05, 2.34), BRASS(), None, .015)
    for z in (.35, 1.75): cyl(.022, .16, (dx - .55, Y - .12, z), BRASS(), None, n=14)
    for x0 in (-1.36, 1.02):
        for i in range(5): capsule(.075, .09, 2.75, (x0 + .10 * i, Y - .13 + .03 * (i % 2), 2.85), TE, n=14)
        box((.62, .10, .10), (x0 + .2, Y - .13, 2.92), BRASS(), None, .03); box((.56, .20, .06), (x0 + .2, Y - .14, 1.25), BRASS(), None, .02)
    # the unfamiliar latch: plate, bent lever, pawl, hook and keeper. Three tries: it tilts, springs back, the door stays shut
    tries = (la - 2.0, la - 1.0, la)
    pull = lambda t: sum(smooth(q - .24, q, t) * (1 - smooth(q + .28, q + .40, t)) for q in tries)
    tilt = lambda t: -.35 * pull(t) + sum(ring(t - q - .40, .05, 6, 8) for q in tries)
    lx, lz, ly = .20, 1.02, Y - .11
    plate(rrect(.17, .34, .05), rrect(.05, .20, .02), .03, BRASS(), None, (lx, ly, lz)); box((.13, .02, .30), (lx, ly + .005, lz), DARK(), None, .005)
    lv = empty((lx, ly - .045, lz - .03)); prism([(-.13, -.02), (.02, -.03), (.03, .11), (-.005, .12), (-.02, .02), (-.13, .015)], .025, STEEL(), lv, bevel=.005)
    ball(.034, (-.15, -.01, 0), BRASS(), lv, n=16); hexbolt((0, -.02, 0), .022, lv); ball(.022, (.012, -.01, .125), BRASS(), lv, n=12)
    bake(lv, rot=lambda t: (0, tilt(t), 0))
    pw = empty((lx + .02, ly - .03, lz + .13)); prism([(-.03, -.01), (.10, -.03), (.12, .01), (.10, .02), (-.03, .025)], .02, BRASS(), pw, bevel=.004); hexbolt((-.01, -.02, .007), .014, pw)
    bake(pw, rot=lambda t: (0, -.10 * pull(t), 0))
    box((.07, .07, .10), (lx + .145, ly - .01, lz + .13), STEEL(), None, .01); tube([(lx - .05, ly - .02, lz - .13), (lx - .05, ly - .06, lz - .17), (lx, ly - .06, lz - .20), (lx + .05, ly - .03, lz - .17)], .010, STEEL(), None, 8)
    for a, c in ((-.06, .14), (.06, .14), (-.06, -.14), (.06, -.14)): ball(.010, (lx + a, ly - .018, lz + c), STEEL(), None, n=8)
    for x in (-.98, .78):
        lathe([(.02, 0), (.07, .02), (.085, .10), (.05, .17), (.001, .18)], LAMP(), None, (x, Y - .22, 1.98), n=18); tube([(x, Y - .02, 1.84), (x, Y - .18, 1.84), (x, Y - .22, 1.98)], .014, BRASS(), None, 8); point((x, Y - .5, 2.05), 13, AMBER, .1)
    # the puzzled visitor stands in front of the door, far hand on the brass knob, near hand hanging down
    P, py = (-.42, 5.42, 0), 1.20; f = person(P, (.10, .24, .34), hair=(.10, .05, .02), hat="bowler", yaw=py, shirt=(.8, .75, .65))
    def knob(t):
        a = tilt(t); return (lx - .15 * math.cos(a) - .02, ly - .11, lz - .03 + .15 * math.sin(a) + .052)
    hand_to(f, "R", lambda t: P, py, lambda t: vlerp(rest_hand(P, py, "R"), knob(t), smooth(la - 2.75, la - 2.3, t)))
    bake(f.arm["L"], rot=lambda t: (-.06 + .05 * math.sin(1.6 * t), .20 + .10 * smooth(la + .35, la + .7, t), 0))
    bake(f.head, rot=lambda t: (.08 + .10 * pull(t), .20 * smooth(la - 1.75, la - 1.3, t) - .40 * smooth(la - .75, la - .35, t) + .42 * smooth(la + .35, la + .75, t), .32 * smooth(4.5, 5.0, t) - .55 * smooth(la + .40, la + .80, t)))
    f.blink([5.2, 6.15, 7.1, 8.3]); f.brow(lambda t: (.015 * smooth(5.8, 6.2, t), .28 * smooth(4.8, 5.4, t)))
    for i, (x, y, yw, c, st, ht) in enumerate(((.95, 5.28, -.95, (.34, .38, .16), "bun", None), (-1.42, 4.55, .7, (.55, .42, .28), "short", "top"), (1.50, 4.62, -.75, (.36, .28, .46), "skirt", "bonnet"))):
        g = person((x, y, 0), c, hair=(.16, .08, .03), style=st, hat=ht, yaw=yw, simple=True); g.pose((-.25, .15), (-.25, .15)); g.blink([4.9 + i * .6, 7.2 + i * .3])
        bake(g.head, rot=lambda t, i=i: (.03 * math.sin(1.4 * t + i), .05 * math.sin(1.1 * t + 2 * i), .35 * math.sin(.9 * t + i * 1.7)))
    area((-5, -9, 7), (0, 0, 2.2), 1700, (.55, .73, 1), 3); area((4.5, -7, 2.5), (0, 0, 2), 480, (.60, .70, .95), 2)
    area((-1.3, 2.5, 3.1), (0, 5.8, 1.0), 200, (1, .80, .56), 1.3); area((1.9, 3.0, 1.7), (.0, 5.8, 1.0), 95, (.55, .74, 1), 1.)
    gl = point((.28, 5.15, 1.35), 0, (1, .8, .5), .06); bake_energy(gl, lambda t: 2 + 8 * math.exp(-((t - la) / .35) ** 2))
    dust((0, 4.3, 1.5), (1.0, .8, .9), 22, 8)
    camera(track([(0, (.95, -7.7, 1.25)), (th + .3, (.60, -6.2, 1.30)), (3.75, (.02, -1.3, 1.30)), (4.75, (.14, 2.15, 1.42)), (la, (.24, 3.20, 1.26)), (D, (.27, 3.42, 1.20))]),
           track([(0, (.05, 0, 2.05)), (th + .3, (0, 0, 1.85)), (3.75, (0, 4.2, 1.35)), (4.75, (-.04, 5.8, 1.12)), (la, (-.14, 5.7, 1.05)), (D, (-.13, 5.7, 1.03))]), 35, 4.5,
           track([(0, (0, 0, 1.6)), (th + .5, (0, 0, 1.5)), (3.75, (.1, 4.0, 1.2)), (4.75, (0, 5.5, 1.1)), (D, (0, 5.62, 1.05))]), .004, 4)


# ---------------------------------------------------------------- 3 inventors: warm workshop
def workshop():
    rnd = random.Random(4); BW = 1.55
    for i in range(16): box((.31, .1, 4.4), (-2.4 + i * .32, BW + .05, 2.0), mat("wood", ((.44, .25, .11), (.38, .21, .09), (.50, .29, .13))[i % 3], .6, scale=3), None, .01)
    box((8, 6, .1), (0, -1, -.05), WOODD(), None, 0)
    for z in (3.15,): box((6, .22, .22), (0, BW - .3, z), WOODD(), None, .02)
    # window with a blue morning behind
    wx, wz = -.68, 2.22
    box((.92, .04, 1.1), (wx, BW - .02, wz), mat("emit", (.42, .66, .95), emit=1.4), None, 0); plate(rrect(1.08, 1.26, .03), rrect(.92, 1.10, .02), .12, CREM(), None, (wx, BW - .05, wz))
    for d in (-.15, .15): box((.035, .06, 1.1), (wx + d, BW - .06, wz), CREM(), None, 0)
    for d in (-.18, .18): box((.92, .06, .035), (wx, BW - .06, wz + d), CREM(), None, 0)
    box((1.2, .22, .05), (wx, BW - .12, wz - .65), WOODL(), None, .01)
    # shelves with jars and boxes
    for z in (1.72, 2.22):
        box((1.35, .28, .045), (.72, BW - .15, z), WOODD(), None, .01)
        for x in (.18, 1.26): prism([(-.02, 0), (.02, 0), (.02, .16), (-.02, .16)], .22, BRASS(), None, (x, BW - .13, z - .17), bevel=0)
        for i in range(7):
            x, h = .16 + i * .185, rnd.uniform(.14, .30); c = rnd.choice([(.08, .30, .32), (.75, .60, .34), (.30, .40, .22), (.80, .72, .56)])
            if i % 3 == 1: box((.14, .16, h), (x, BW - .16, z + .022 + h / 2), mat("paint", c, .5), None, .012); ball(.014, (x, BW - .25, z + h / 2), BRASS(), None, n=8)
            else: lathe([(.055, 0), (.06, .02), (.058, h * .7), (.03, h * .82), (.03, h), (.001, h)], mat("vinyl", c, .25), None, (x, BW - .16, z + .022), n=16)
    # tools hanging above
    for i in range(3):
        x = .30 + .34 * i; hexbolt((x, BW - .04, 2.98), .018)
        box((.035, .035, .30), (x, BW - .07, 2.80), WOODL(), None, .01)
        if i == 0: box((.16, .055, .06), (x, BW - .07, 2.64), STEEL(), None, .012)
        if i == 1: prism([(-.05, 0), (.05, 0), (.03, -.30), (-.03, -.30)], .02, STEEL(), None, (x, BW - .07, 2.68))
        if i == 2: plate(circ(.075, 24), circ(.045, 24), .03, STEEL(), None, (x, BW - .07, 2.62), .004)
    # bench
    box((2.1, .56, .07), (0, -.45, .465), WOODL(), None, .015); box((2.0, .05, .16), (0, -.70, .36), WOODD(), None, .01)
    for x in (-.88, .88):
        for y in (-.66, -.25): box((.09, .09, .43), (x, y, .215), WOODD(), None, .01)
    box((1.8, .36, .04), (0, -.45, .14), WOODD(), None, .01); cyl(.12, .16, (-.45, -.48, .24), BRASS(), n=24); box((.34, .26, .18), (.36, -.46, .25), PETL(), None, .02)
    for i in range(3): gear(.05 + .012 * i, .02, 12, BRASS(), None, (.42 + .13 * i, -.68, .53), (PI / 2, 0, 0))
    cyl(.022, .15, (-.50, -.64, .525), WOODD(), None, (0, PI / 2, .3), 12); cyl(.008, .16, (-.36, -.60, .525), STEEL(), None, (0, PI / 2, .3), 8)
    spring(.026, .12, 7, STEEL(), .005, None, (-.68, -.56, .53), (0, PI / 2, .4))
    for i in range(12): ball(.028, (rnd.uniform(-.8, .8), rnd.uniform(-.70, -.58), .505), mat("vinyl", (.72, .52, .28), .9), None, (1.3, .5, .25), (0, 0, rnd.uniform(0, 3)), 8)
    lathe([(.05, .22), (.07, .20), (.22, .03), (.23, 0), (.215, 0), (.04, .19)], PETL(), None, (.10, -.05, 2.06), n=32); ball(.055, (.10, -.05, 2.09), LAMP(), n=14); tube([(.10, -.05, 2.27), (.10, -.05, 3.6)], .010, DARK(), None, 8)
    point((.10, -.15, 1.95), 24, AMBER, .1)


def shot_inventors(D, E):
    be, fi, ta = E["bench"], E["fit"], E["tap"]
    world((.22, .15, .09), .7, (.30, .22, .14)); workshop()
    # smaller model door on the bench, inventors on a low step behind it: both faces stand clear above the lintel
    S, UP = .38, .16; M = (-.55 * S, -.36, .54); top = M[2] + 1.45 * S
    box((1.7, .50, UP), (0, .09, UP / 2), WOODL(), None, .012)
    box((.80, .30, .04), (0, -.36, .52), WOODD(), None, .01)
    for sg in (-1, 1): box((.05, .09, top - .535), (sg * .242, -.34, (top + .545) / 2), CREM(), None, .008); prism([(0, 0), (sg * .10, 0), (0, .14)][::sg], .03, BRASS(), None, (sg * .267, -.34, .54), bevel=.003)
    box((.58, .10, .05), (0, -.34, top + .031), CREM(), None, .008); box((.62, .12, .02), (0, -.34, top + .063), BRASS(), None, .005)
    mo = empty(M); mo.scale = (S, S, S); hd = empty((0, 0, 0), mo); leaf(hd, 1.1, 1.45)
    ang = lambda t: 1.10 * smooth(ta + .04, ta + .42, t) + ring(t - ta - .42, .10, 3, 5); bake(hd, rot=lambda t: (0, 0, ang(t)))
    p = lambda t: smooth(ta - .04, ta + .08, t) * (1 - .8 * smooth(ta + .35, ta + .7, t))
    k = lambda t: (1.0 + .3 * (1 - smooth(0, be, t))) * (1 - smooth(be + .15, fi, t)); off = lambda t: (0, -.12 * k(t), .32 * k(t) + .03 * math.sin(4 * t) * min(1, k(t))); lean = lambda t: .12 * k(t)
    asm = empty((0, 0, 0), hd); bake(asm, loc=off, rot=lambda t: (lean(t), 0, 0)); Z = .68; panic(asm, p, z=Z)
    for i, x in enumerate((.12, .98)):                                            # thumb screws spin home one after the other
        t0 = fi + .15 + .45 * i; o = cyl(.035, .09, (x, -.10, Z + .10), BRASS(), hd, (PI / 2, 0, 0), 8)
        bake(o, loc=lambda t, x=x, t0=t0: (x, -.10 - .20 * (1 - smooth(t0, t0 + .8, t)), Z + .10), rot=lambda t, t0=t0: (PI / 2, 14 * smooth(t0, t0 + .8, t), 0), scale=lambda t, t0=t0: (smooth(t0 - .12, t0, t) + .001,) * 3)
    def end(t, sg):
        y, z = bar_at(Z, p(t)); o = off(t); a = lean(t); c, s = math.cos(a), math.sin(a)
        return (sg * .222, M[1] + S * (y * c - z * s + o[1]) - .01, M[2] + S * (y * s + z * c + o[2]))
    # Carl on the left with beard, Henry on the right with a bowler
    ya, yb = 1.0, -1.0
    A = person((-.47, .03, UP), (.10, .30, .33), hair=(.16, .07, .025), beard=True, yaw=ya, shirt=(.8, .75, .65)); B = person((.47, .03, UP), (.42, .33, .16), hair=(.03, .02, .015), hat="bowler", yaw=yb, shirt=(.8, .8, .75))
    la = lambda t: (-.47 + .015 * math.sin(1.3 * t) - .04 * smooth(ta, ta + .3, t), .03, UP); lb = lambda t: (.47 - .015 * math.sin(1.1 * t) - .02 * smooth(ta - .4, ta, t) + .05 * smooth(ta + .3, ta + .8, t), .03, UP)
    bake(A.root, loc=la); bake(B.root, loc=lb)
    scr = lambda t: (-.18 + .02 * math.sin(16 * t), -.49, .85 + .02 * math.cos(16 * t)); show = lambda t: (-.52, -.40, .64)
    hand_to(A, "L", la, ya, lambda t: vlerp(vlerp(end(t, -1), scr(t), smooth(fi, fi + .3, t)), show(t), smooth(fi + 1.1, fi + 1.6, t)), 1.75)
    side = lambda t: (.47, -.40, .67 + .02 * math.sin(3 * t))
    def tapper(t):
        y, z = bar_at(Z, p(t)); hit = (.150, M[1] + S * y - .068, M[2] + S * z + .025); up = (.24, -.54, 1.00)
        q = vlerp(vlerp(end(t, 1), side(t), smooth(fi + .1, fi + .6, t)), up, smooth(ta - 1.1, ta - .45, t)); q = vlerp(q, hit, smooth(ta - .22, ta, t))
        return vlerp(q, (.36, -.50, .95), smooth(ta + .14, ta + .5, t))
    hand_to(B, "R", lb, yb, tapper, 1.75)
    bake(A.arm["R"], rot=lambda t: (-.35 - .9 * smooth(ta + .15, ta + .45, t), -.25 - .3 * smooth(ta + .15, ta + .45, t), 0)); bake(B.arm["L"], rot=lambda t: (-.35 - .5 * smooth(ta + .2, ta + .5, t), .25, 0))
    for f, sg in ((A, 1), (B, -1)):
        bake(f.head, rot=lambda t, sg=sg: (.14 - .18 * smooth(ta + .1, ta + .4, t) + .03 * math.sin(2.3 * t + sg), .06 * math.sin(1.6 * t + sg), sg * (-.20 - .25 * smooth(fi + 1.4, fi + 1.8, t) * (1 - smooth(ta - .7, ta - .4, t)))))
        f.brow(lambda t: (.035 * smooth(ta + .05, ta + .25, t), .06)); f.blink([1.4 + .3 * sg, 3.9 + .2 * sg, 6.1])
    gl = point((-.02, -.12, .82), 0, AMBER, .06); bake_energy(gl, lambda t: 8 * smooth(ta + .04, ta + .4, t))
    three_lights((0, -.2, 1.05), .95); area((-1.6, .9, 2.9), (0, -.2, .95), 70, (.6, .8, 1), .8); area((0, -2.6, 3.3), (0, 1.4, 2.0), 130, (1, .82, .58), 1.6)
    dust((0, -.4, 1.4), (.9, .5, .7), 30, 6)
    camera(track([(0, (.65, -4.15, 1.85)), (fi, (.22, -3.95, 1.68)), (ta, (-.20, -3.72, 1.52)), (D, (-.28, -3.80, 1.54))]), track([(0, (0, -.1, 1.03)), (fi, (0, -.2, 1.00)), (D, (0, -.25, .98))]), 45, 4, lambda t: (0, -.25, 1.0), .004, 6)


# ---------------------------------------------------------------- 4 press: open case, bent levers, bolt and spring
def shot_press(D, E):
    p0, tu, re_ = E["press"], E["turn"], E["retract"]
    world((.20, .18, .15), .7, (.30, .27, .22))
    a = lambda t: .25 * smooth(tu - .12, tu + .55, t) + .45 * smooth(re_ - .22, re_ + .28, t)
    up, slot, L, M, A0 = .22, .52 * (math.sin(.35) - math.sin(.10)), .52, .36, .35
    back = lambda t: max(0., L * (math.sin(A0) - math.sin(A0 - a(t))) - slot)
    barz = lambda t: .003 - .05 * smooth(p0, tu - .15, t) - M * (math.sin(A0) - math.sin(A0 - a(t)))
    # door around the case, cut open
    box((3.1, .08, 6), (-1.07, .24, 0), WOODL(), None, 0)
    box((3.1, .28, 2.5), (-1.07, .09, 1.76), PETL(), None, .012); box((3.1, .28, 2.5), (-1.07, .09, -1.92), PETL(), None, .012); box((1.94, .16, 1.2), (-1.65, .13, -.08), PET(), None, .012)
    for z in (.535, -.695): box((3.1, .29, .035), (-1.07, .08, z), WOODL(), None, .004)
    plate(rrect(1.3, 1.3, .12), rrect(1.12, 1.12, .08), .10, STEEL(), None, (-.62, -.07, 1.62)); box((1.16, .04, 1.16), (-.62, -.05, 1.62), own("doorpane", (.95, .60, .28), 1., .9, .15, (1, .55, .2)), None, 0)
    for i in range(5): box((.012, .02, 1.12), (-1.02 + i * .2, -.08, 1.62), DARK(), None, 0); box((1.12, .02, .012), (-.62, -.08, 1.22 + i * .2), DARK(), None, 0)
    box((1.9, .02, .5), (-.65, -.06, -1.40), STEEL(), None, .006)
    for x in (-1.4, -.9, -.4, .1): hexbolt((x, -.08, -1.22), .03); hexbolt((x, -.08, -1.58), .03)
    box((.022, .30, 6), (.475, .08, 0), STEEL(), None, 0)
    # frame with the socket, wall behind it
    for z, h in ((-1.44, 3.12), (1.66, 2.68)): box((.27, .32, h), (.645, .07, z), CREM(), None, .01); box((.028, .34, min(h, .30)), (.515, .06, .12 - .15 if z < 0 else .32 + .15), BRASS(), None, .004)
    box((.27, .06, .22), (.645, .20, .22), DARK(), None, 0); box((.05, .30, .20), (.755, .06, .22), STEEL(), None, 0)
    for z in (.0, .44): hexbolt((.56, -.10, z), .022)
    for i in range(28): box((.42, .3, .15), (1.02 + (.1 if i % 2 else 0), .10, -2.25 + i * .165), mat("concrete", (.50, .33, .20), .9, scale=5), None, .015)
    # case: four walls with thickness, back plate, screws
    K = STEEL(); box((1.12, .02, 1.14), (-.10, .165, -.08), mat("paint", (.66, .60, .48), .5), None, 0)
    box((1.16, .32, .05), (-.10, .0, .485), K, None, .008); box((1.16, .32, .05), (-.10, 0, -.645), K, None, .008)
    for x, z0, z1 in ((.44, -.65, .12), (.44, .32, .49), (-.66, .12, .49), (-.66, -.65, -.42)): box((.045, .32, z1 - z0), (x, 0, (z0 + z1) / 2), K, None, .006)
    for x in (-.57, .37):
        for z in (-.56, .40): cyl(.045, .28, (x, .02, z), BRASS(), None, (PI / 2, 0, 0), 24); hexbolt((x, -.135, z), .028, m=K)
    for z in (-.50, -.40): box((.66, .03, .022), (-.10, .145, z), K, None, .004)
    for z in (.115, .325): box((.16, .20, .045), (.32, .02, z), BRASS(), None, .008)
    cyl(.055, .10, (-.62, 0, up), BRASS(), None, (0, PI / 2, 0), 24)
    # vermilion bolt, tail rod and spring
    bo = empty((0, 0, up)); bake(bo, loc=lambda t: (-back(t), 0, up))
    prism([(-.18, -.07), (.50, -.07), (.62, .055), (.62, .07), (-.18, .07)], .12, SAFE(), bo, bevel=.010); box((.215, .126, .085), (.112, 0, 0), DARK(), bo, .01)
    cyl(.024, .62, (-.48, 0, 0), K, bo, (0, PI / 2, 0), 16); cyl(.078, .025, (-.19, 0, 0), BRASS(), bo, (0, PI / 2, 0), 28); hexbolt((.38, -.065, 0), .022, bo)
    s = spring(.060, .44, 7, STEEL(), .011, None, (-.635, 0, up), (0, PI / 2, 0)); bake(s, scale=lambda t: (1, 1, (.435 - back(t)) / .44))
    # pair of bent levers on one shaft
    lv = empty((0, 0, -.28)); bake(lv, rot=lambda t: (0, A0 - a(t), 0))
    for y in (-.086, .086):
        prism([(-M, -.042), (-.03, -.075), (.055, -.055), (.042, L), (-.042, L), (-.065, .06), (-M, .042)], .034, SAFE(), lv, (0, y, 0), bevel=.008)
        disc(.058, .036, SAFE(), lv, (0, y, L), 28); disc(.055, .036, SAFE(), lv, (-M, y, 0), 28); disc(.095, .040, SAFE(), lv, (0, y, 0), 36)
    cyl(.024, .25, (0, 0, L), K, lv, (PI / 2, 0, 0), 18); hexbolt((0, -.128, L), .026, lv); cyl(.050, .13, (-M, 0, 0), BRASS(), lv, (PI / 2, 0, 0), 28); cyl(.018, .25, (-M, 0, 0), K, lv, (PI / 2, 0, 0), 14)
    cyl(.040, .32, (0, 0, -.28), BRASS(), None, (PI / 2, 0, 0), 24); hexbolt((0, -.165, -.28), .045, m=K)
    # vermilion bar and the hand
    br = empty((0, 0, 0)); bake(br, loc=lambda t: (0, 0, barz(t))); cyl(.060, 1.55, (-1.0, 0, 0), SAFE(), br, (0, PI / 2, 0), 32); ball(.060, (-.225, 0, 0), SAFE(), br, n=22); cyl(.068, .04, (-.50, 0, 0), BRASS(), br, (0, PI / 2, 0), 28)
    h = empty((-.87, 0, .06), br); bake(h, loc=lambda t: (-.87, 0, .058 + .16 * (1 - smooth(-.25, p0 + .03, t)))); toyhand(h, -.55, HERO["coat"])
    three_lights((-.05, 0, .1), 1.2); area((.2, -2.4, 2.2), (0, 0, -.1), 65, (1, .9, .76), .7); point((.62, -.35, .5), 2.2, AMBER, .06); dust((-.1, -.5, .1), (.9, .25, .9), 20, 9, size=.004)
    # hand, lever, bolt tip and frame socket stay together in the picture for the whole stroke
    camera(track([(0, (-.42, -4.40, .62)), (tu, (-.28, -4.32, .46)), (re_, (-.08, -4.22, .34)), (D, (.04, -4.15, .28))]), track([(0, (-.135, 0, -.05)), (re_, (-.125, 0, -.06)), (D, (-.12, 0, -.06))]), 45, 5, lambda t: (0, -.08, .1), .004, 8, lambda t: .015 * math.exp(-10 * (t - re_ - .2)) if t >= re_ + .2 else 0)


# ---------------------------------------------------------------- 5 rods: full height section, camera rides the motion
def shot_rods(D, E):
    pu, tr, rl = E["push"], E["trace"], E["release"]; T = .34
    world((.16, .23, .28), .75, (.26, .33, .38))
    q = lambda t: .22 * smooth(pu, pu + .5, t) + .38 * smooth(rl - .25, rl + .42, t) + .40 * smooth(D - .80, D - .28, t)
    BL, K = mat("paint", (.30, .44, .50), .5), STEEL()
    box((3.4, .06, 4.0), (0, .20, 0), BL, None, 0)
    for x in (-1.35, 1.45): box((.14, .34, 4.04), (x, .06, 0), PET(), None, .01)
    for z in (-1.62, -1.0, .78, 1.42): box((2.7, .07, .05), (0, .15, z), mat("paint", (.18, .31, .37), .5), None, .006)
    for x in (-.78, 0, .80):
        for z in (-1.3, 1.1): plate(rrect(.42, .46, .09), rrect(.30, .34, .06), .05, mat("paint", (.20, .34, .40), .5), None, (x, .16, z)); hexbolt((x, .14, z + .29), .022)
    # rails of the door, frame above and floor below, each with a hole for its bolt
    def holed(cx, z, h, d, m, w=3.4, gap=.095):
        for sg in (-1, 1): ww = (w / 2 - sg * cx) - gap; box((ww, d, h), (cx + sg * (gap + ww / 2), .06, z), m, None, .008)
    holed(.30, 1.96, .12, .34, PET()); holed(-.30, -1.96, .12, .34, PET())
    holed(.30, 2.27, .34, .36, CREM()); box((3.4, .36, .28), (0, .06, 2.58), CREM(), None, .008); holed(.30, 2.115, .035, .40, BRASS(), 1.5); box((.20, .05, .34), (.30, .21, 2.27), DARK(), None, 0)
    holed(-.30, -2.135, .07, .40, mat("paint", (.60, .52, .38), .35)); holed(-.30, -2.31, .28, .38, mat("concrete", (.42, .38, .32), .9, scale=5)); holed(-.30, -2.115, .036, .44, BRASS(), .75); box((.20, .05, .36), (-.30, .21, -2.28), DARK(), None, 0)
    box((3.4, .38, 1.5), (0, .06, -3.20), mat("concrete", (.36, .32, .27), .9, scale=5), None, 0); box((3.4, .40, .05), (0, .05, -2.62), WOODL(), None, .006)
    rnd = random.Random(8)
    for i in range(26): ball(rnd.uniform(.03, .065), (rnd.uniform(-1.1, .7), -.125, rnd.uniform(-3.3, -2.72)), mat("concrete", rnd.choice([(.55, .50, .42), (.26, .30, .32), (.48, .36, .24)]), .8), None, (1.2, .35, .85), (0, rnd.uniform(0, 3), 0), 10)
    for x, z in ((-.52, -2.115), (-.08, -2.115), (.08, 2.115), (.52, 2.115)): hexbolt((x, -.165, z), .014)
    for x in (.12, .48): hexbolt((x, -.125, 2.36), .020)
    for r in range(4):
        for i in range(8): box((.40, .30, .15), (-1.5 + i * .42 + (.2 if r % 2 else 0), .06, 2.81 + r * .17), mat("concrete", (.50, .33, .20), .9, scale=5), None, .014)
    # central case with pinion
    box((1.04, .02, 1.1), (.02, .165, 0), CREM(), None, 0)
    for z in (-.56, .56):
        holed_x = (.30, -.30)[0 if z > 0 else 1]
        for sg in (-1, 1): e0, e1 = (holed_x + .07, .56) if sg > 0 else (-.52, holed_x - .07); box((e1 - e0, .30, .045), ((e0 + e1) / 2, .02, z), K, None, .006)
    box((.045, .30, 1.12), (-.52, .02, 0), K, None, .006); box((.045, .30, .43), (.56, .02, .345), K, None, .006); box((.045, .30, .11), (.56, .02, -.505), K, None, .006)
    g = empty((0, 0, 0)); bake(g, rot=lambda t: (0, T * q(t) / .226, 0)); gear(.24, .10, 14, BRASS(), g); disc(.12, .13, K, g); hexbolt((0, -.09, 0), .055, g)
    for i in range(5): an = 2 * PI * i / 5; disc(.020, .114, DARK(), g, (.155 * math.cos(an), 0, .155 * math.sin(an)), 16)
    for x in (-.46, .49):
        for z in (-.49, .49): hexbolt((x, -.10, z), .024); cyl(.018, .24, (x, .03, z), K, None, (PI / 2, 0, 0), 12)
    # vermilion rods: right one sinks, left one rises
    for sg in (1, -1):
        r = empty((sg * .30, 0, 0)); bake(r, loc=lambda t, sg=sg: (sg * .30, 0, -sg * T * q(t)))
        box((.08, .08, 2.47), (0, 0, sg * .785), SAFE(), r, .010)
        for i in range(8): box((.046, .08, .050), (-sg * .0625, 0, (i - 3.5) * .1013 + .05065), SAFE(), r, .008)
        tip = .29 if sg > 0 else .40
        poly = [(-.084, 0), (.084, 0), (.084, tip - .09), (.030, tip), (-.084, tip)]
        prism(poly if sg > 0 else [(u, -v) for u, v in poly][::-1], .13, SAFE(), r, (0, 0, sg * 2.0), bevel=.010); hexbolt((0, -.07, sg * 2.06), .022, r)
        cyl(.082, .035, (0, 0, sg * 1.74), BRASS(), r, n=28)
        s = spring(.066, .62, 9, STEEL(), .010, None, (sg * .30, 0, sg * 1.10), (0 if sg > 0 else PI, 0, 0)); bake(s, scale=lambda t: (1, 1, (.62 - T * q(t)) / .62))
        for z in (.72, 1.065):
            box((.21, .15, .07), (sg * .30, .01, sg * z), BRASS(), None, .012); box((.30, .03, .05), (sg * .30, .13, sg * z), K, None, .005)
            for dx in (-.075, .075): hexbolt((sg * .30 + dx, -.072, sg * z), .015, m=K)
    # bar, clamp and hand
    br = empty((0, 0, 0)); bake(br, loc=lambda t: (0, 0, -T * q(t))); cyl(.060, 1.35, (1.02, 0, 0), SAFE(), br, (0, PI / 2, 0), 32); box((.13, .15, .15), (.31, 0, 0), SAFE(), br, .02); hexbolt((.31, -.085, 0), .034, br); cyl(.068, .04, (.47, 0, 0), BRASS(), br, (0, PI / 2, 0), 28)
    h = empty((.86, 0, .06), br); bake(h, loc=lambda t: (.86, 0, .058 + .32 * (1 - smooth(.45, pu - .12, t)) + .03 * math.sin(5 * t) * (1 - smooth(.9, pu - .1, t)))); toyhand(h, .55, HERO["coat"])
    for c in ((.2, 0, 0), (.3, 0, 1.95), (-.3, 0, -2.1)): three_lights(c, .62)
    l1, l2 = point((.56, -.40, 2.02), 0, AMBER, .05), point((-.56, -.40, -2.02), 0, AMBER, .05); bake_energy(l1, lambda t: 1 + 4 * smooth(rl + .1, rl + .4, t)); bake_energy(l2, lambda t: 1 + 4 * smooth(D - .55, D - .3, t))
    dust((0, -.4, 1.7), (.6, .2, .6), 14, 2, size=.003); dust((-.2, -.4, -2.0), (.6, .2, .5), 14, 7, size=.003)
    # ride up the rod, hold close on the top latch while it leaves the header, then ride down to the floor latch
    t1, t2, t3 = rl - .45, rl + .62, D - .80
    camera(track([(0, (1.15, -2.35, .55)), (pu + .25, (.72, -2.25, .30)), (t1, (.06, -1.52, 1.98)), (t2, (.14, -1.40, 1.94)), (t3, (-.62, -1.85, -1.82)), (D, (-.46, -1.60, -1.92))]),
           track([(0, (.50, 0, .02)), (pu + .25, (.40, 0, -.06)), (t1, (.30, 0, 2.07)), (t2, (.30, 0, 2.04)), (t3, (-.29, 0, -2.13)), (D, (-.29, 0, -2.16))]), 45, 5, shake=.003, seed=11)


# ---------------------------------------------------------------- 6 force: school corridor, spring scale on the bar
def shot_force(D, E):
    ga, fr = E["gauge"], E["free"]
    world((.24, .32, .38), .8, (.40, .50, .58))
    box((5, 7, .1), (-2.35, -.6, -.05), mat("paint", (.66, .60, .47), .35), None, 0); tiles(9, 12, .4, -3.4, -3.0, mat("paint", (.24, .42, .46), .35))
    box((5, 7, .1), (2.65, -.6, -.07), mat("concrete", (.52, .50, .46), .9, scale=4), None, 0)
    box((3.2, .1, 3.6), (-1.5, 1.95, 1.8), CREM(), None, 0)
    for i in range(6):                                                            # lockers
        x = -2.12 + i * .42; c = mat("paint", (.16, .40, .50) if i % 2 else (.21, .47, .56), .4)
        box((.405, .36, 1.95), (x, 1.72, 1.05), c, None, .015); box((.35, .02, 1.85), (x, 1.535, 1.05), c, None, .01)
        for j in range(4): box((.20, .012, .018), (x, 1.522, 1.80 - .05 * j), DARK(), None, 0); box((.20, .012, .018), (x, 1.522, .36 - .05 * j), DARK(), None, 0)
        box((.03, .035, .13), (x + .13, 1.51, 1.08), STEEL(), None, .008)
    box((2.6, .42, .08), (-1.05, 1.72, 2.07), PET(), None, .01)
    for x, h, c in ((-.92, .20, (.75, .48, .15)), (-.40, .28, (.35, .42, .20))): box((.30, .22, h), (x, 1.68, 2.11 + h / 2), mat("paint", c, .6), None, .02)
    # wall holding the door, with brick outside
    W = mat("concrete", (.60, .54, .42), .85, scale=2)
    box((.20, 1.25, 3.6), (.20, 1.30, 1.8), W, None, 0); box((.20, 1.45, 1.4), (.20, -.02, 2.86), W, None, .01); box((.24, 1.36, .07), (.18, .02, 2.15), STEEL(), None, .01); box((.26, .06, 2.15), (.18, .69, 1.07), STEEL(), None, .01)
    J = CREM(); jy = -.60                                                         # cut jamb with open strike
    box((.20, .22, LATZ - .07), (.20, jy, (LATZ - .07) / 2), J, None, .01); box((.20, .22, 2.15 - LATZ - .07), (.20, jy, (2.15 + LATZ + .07) / 2), J, None, .01); box((.07, .22, .16), (.265, jy, LATZ), DARK(), None, 0)
    for z in (LATZ - .075, LATZ + .075): box((.22, .24, .018), (.20, jy, z), BRASS(), None, .004)
    for z in (.3, .7, 1.5, 1.9): hexbolt((.20, jy - .115, z), .020)
    box((12, .1, 8), (4.4, 7, 3), mat("emit", (.38, .64, .92), emit=1.3), None, 0); box((8, .6, 1.0), (4, 4.2, .4), mat("vinyl", (.16, .34, .13), .9), None, .1)
    for x, z in ((1.5, 1.9), (2.0, 2.2), (2.4, 1.8)): ball(.55, (x, 4.6, z), mat("vinyl", (.20, .42, .16), .9), n=18)
    cyl(.07, 1.8, (1.95, 4.6, .9), WOODD(), n=12)
    # door: once free it only eases open a hand's breadth, so scale, hand and latch stay in view
    H = (.12, .65, 0); ang = lambda t: .10 * smooth(fr + .40, fr + 1.6, t) + ring(t - fr - 1.6, .008, 1.5, 3); yw = lambda t: -PI / 2 + ang(t)
    hd = empty(H, rot=(0, 0, -PI / 2)); bake(hd, rot=lambda t: (0, 0, yw(t))); leaf(hd)
    g = lambda t: smooth(ga - .55, fr - .06, t); p = lambda t: .06 * smooth(.85, 1.05, t) + .34 * g(t) + .60 * smooth(fr - .05, fr + .16, t)
    panic(hd, p); rimlatch(hd, lambda t: smooth(fr - .02, fr + .12, t))
    # toy spring scale hanging from the door, its rod standing on the bar
    d0 = empty((.96, -.25, 1.88), hd, (0, 0, PI / 2 - .32)); disc(.25, .05, mat("vinyl", (.84, .78, .64), .5), d0); plate(circ(.285), circ(.245), .10, BRASS(), d0); disc(.27, .03, PET(), d0, (0, .035, 0))
    a0, am = -2.1, -2.1 + 4.2 * .24
    for i in range(19): an = a0 + 4.2 * i / 18; L = .055 if i % 3 == 0 else .032; box((.010, .012, L), (.215 * math.sin(an), -.030, .215 * math.cos(an)), DARK(), d0, 0, (0, an, 0))
    for i in range(9): an = a0 + (am - a0) * i / 9; box((.034, .010, .022), (.165 * math.sin(an), -.029, .165 * math.cos(an)), mat("paint", (.95, .55, .08), .5), d0, 0, (0, an, 0))
    box((.024, .022, .115), (.205 * math.sin(am), -.036, .205 * math.cos(am)), mat("paint", (.95, .55, .08), .5), d0, .004, (0, am, 0))
    nd = empty((0, -.050, 0), d0); bake(nd, rot=lambda t: (0, a0 + 4.2 * (.03 * smooth(.85, 1.05, t) + .21 * g(t) - .15 * smooth(fr + .05, fr + .4, t)) + .02 * wob(t, 3, 6) + ring(t - fr - .05, .18, 4, 5), 0))
    prism([(-.017, -.06), (.017, -.06), (.004, .195), (-.004, .195)], .010, DARK(), nd, bevel=.002); ball(.030, (0, -.006, 0), BRASS(), nd, (1, .6, 1), n=16)
    box((.05, .25, .05), (.96, -.115, 1.98), STEEL(), hd, .008); box((.12, .02, .16), (.96, -.008, 1.98), STEEL(), hd, .006); box((.09, .09, .05), (.96, -.20, 1.61), BRASS(), hd, .012)
    dip = lambda t: BARZ - bar_at(BARZ, p(t))[1]
    s = spring(.030, .22, 8, STEEL(), .006, hd, (.96, -.19, 1.59), (PI, 0, 0)); bake(s, scale=lambda t: (1, 1, (.22 + dip(t)) / .22))
    r = empty((.96, -.19, 0), hd); bake(r, loc=lambda t: (.96, bar_at(BARZ, p(t))[0], -dip(t))); cyl(.011, .58, (0, 0, 1.08), BRASS(), r, n=12); lathe([(.05, 0), (.045, .03), (.015, .05)], BRASS(), r, (0, 0, .782), n=18); cyl(.034, .02, (0, 0, 1.37), BRASS(), r, n=18)
    # small visitor with one resting hand
    fy = 1.22; f = person((-.46, -.04, 0), (.26, .50, .30), hair=(.22, .10, .03), style="bun", yaw=fy, pants=(.10, .12, .20))
    fl = lambda t: (-.50 + .04 * smooth(.2, .9, t) + .02 * smooth(fr, fr + .2, t) + .05 * smooth(fr + .5, fr + 1.6, t), -.04, 0); bake(f.root, loc=fl); gait(f, lambda t: .15 * smooth(fr + .5, fr + .7, t) * (1 - smooth(fr + 1.3, fr + 1.6, t)), 6)
    hand_to(f, "L", fl, fy, lambda t: vlerp(rest_hand(fl(t), fy, "L"), on_bar(H, yw(t), .84, BARZ, p(t)), smooth(.12, .85, t)))
    f.arm["R"].rotation_euler = (-.1, -.2, 0)
    bake(f.head, rot=lambda t: (-.22 * smooth(ga - .7, ga - .2, t) + .30 * smooth(fr, fr + .3, t) - .12 * smooth(fr + 1.1, fr + 1.7, t), .05 * math.sin(1.5 * t), -.10 * math.sin(1.2 * t) - .25 * smooth(fr + 1.1, fr + 1.7, t))); f.blink([.6, 2.2, 3.7]); f.brow(lambda t: (.03 * smooth(fr, fr + .2, t), 0))
    three_lights((-.15, -.1, 1.1), 1.05); area((2.6, 1.0, 3.2), (.2, -.3, 1.), 170, (.72, .88, 1), 1.4); area((-1.0, -1.2, 3.4), (-.5, 1.6, 1.2), 110, (1, .93, .82), 1.4); dust((-.2, -.6, 1.3), (.7, .4, .8), 18, 12, (.9, .95, 1), .004)
    camera(track([(0, (-1.36, -3.42, 1.64)), (ga, (-1.17, -3.22, 1.52)), (fr + .2, (-1.14, -3.12, 1.46)), (D, (-1.10, -3.18, 1.42))]), track([(0, (-.13, -.1, 1.12)), (ga, (-.11, -.12, 1.17)), (fr + .2, (-.10, -.15, 1.17)), (D, (-.09, -.15, 1.15))]), 45, 4.5, lambda t: (-.1, -.35, 1.1), .004, 13, lambda t: .012 * math.exp(-10 * (t - fr)) if t >= fr else 0)


# ---------------------------------------------------------------- 7 close: both sides of one door
def shot_close(D, E):
    sh, fr = E["shut"], E["free"]; leave = fr + .15; shutting = fr + .94
    tries = (sh - .68, sh, sh + .75)                                              # three tugs from outside, the door holds every time
    doorway_section()
    # same door as in the hook, seen from its sliced side: stays shut for the stranger, opens for the hero, falls shut again
    swing = lambda t: sum(.011 * max(0, ring(t - q, 1., 6, 4)) for q in tries) + 1.45 * smooth(fr + .06, fr + .72, t) * (1 - smooth(shutting, shutting + .58, t))
    hand = lambda t: smooth(fr - .30, fr + .02, t) * (1 - smooth(fr + .55, fr + .85, t))
    hd = exit_door(swing, lambda t: clamp(hand(t) + knock_press(t - D, 9.)), lambda t: clamp(sum(.10 * abs(ring(t - q, 1, 6, 4)) for q in tries) + smooth(fr - .10, fr + .05, t) * (1 - smooth(shutting + .56, shutting + .64, t))))
    # fixed pull handle on the outer face, deep enough to be seen past the post
    hx, hy2 = 1.03, .33
    tube([(hx, .08, .92), (hx, hy2, .92), (hx, hy2, 1.22), (hx, .08, 1.22)], .018, BRASS(), hd, 12)
    for z in (.92, 1.22): cyl(.034, .016, (hx, .088, z), BRASS(), hd, (PI / 2, 0, 0), 20)
    # inside: the hero waits, reaches out, presses and walks straight out
    hy = 2.45; f = person((.66, -.80, 0), yaw=hy, **HERO)
    go = lambda t: smooth(leave, leave + .88, t); near = lambda t: smooth(sh + .1, sh + .9, t)
    walk = lambda t: near(t) * (1 - near(t)) * 3 + smooth(leave, leave + .15, t) * (1 - smooth(leave + .75, leave + .9, t))
    fl = lambda t: (.66 + .06 * near(t), -.80 + .12 * near(t) + 2.08 * go(t), .025 * abs(math.sin(10 * t)) * clamp(walk(t)))
    bake(f.root, loc=fl); gait(f, lambda t: clamp(walk(t)), 10)
    def palm(t):
        y, z = exit_bar(hand(t)); return rel((0, 0, 0), swing(t), .66, y - .085, z + .060)
    hand_to(f, "R", fl, hy, lambda t: vlerp(vlerp(rest_hand(fl(t), hy, "R"), palm(t), smooth(fr - 1.05, fr - .42, t)), rest_hand(fl(t), hy, "R"), smooth(fr + .28, fr + .60, t)))
    bake(f.arm["L"], rot=lambda t: (-.1 + .5 * math.sin(10 * t) * clamp(walk(t)), .2, 0))
    bake(f.body, rot=lambda t: (-.10 * smooth(leave, leave + .2, t) * (1 - go(t)), .014 * math.sin(2.2 * t), 0))
    bake(f.head, rot=lambda t: (.04 * math.sin(1.9 * t) + .14 * smooth(fr - .95, fr - .55, t) * (1 - smooth(fr, fr + .25, t)), .04 * math.sin(1.4 * t), -.45 * (1 - smooth(fr - 1.1, fr - .7, t)) + .05 * math.sin(1.1 * t)))
    f.blink([.8, 2.1, 3.5]); f.brow(lambda t: (.03 * smooth(fr, fr + .2, t), 0))
    # outside: the stranger stands clear behind the shut leaf, holds its handle and leans back on it; nothing gives.
    # When the hero presses the bar they let go and step back out of the way of the door
    sy = .22; s = person((.95, .64, 0), (.22, .30, .40), hair=(.05, .03, .02), hat="bowler", yaw=sy, pants=(.08, .08, .10), shirt=(.8, .8, .75))
    aw = lambda t: smooth(fr - .30, fr + .28, t)
    tug = lambda t: sum(smooth(q - .16, q + .04, t) * (1 - smooth(q + .16, q + .36, t)) for q in tries)
    tilt = lambda t: -.09 * tug(t)
    sl = lambda t: (.95 + .43 * aw(t), .64 + .10 * aw(t) + .035 * tug(t), .03 * abs(math.sin(11 * t)) * aw(t) * (1 - aw(t)) * 4)
    bake(s.root, loc=sl); gait(s, lambda t: 2.8 * aw(t) * (1 - aw(t)), 11)
    bake(s.body, rot=lambda t: (tilt(t), 0, 0))
    def grip(t):
        # hand closed round the handle, expressed before the lean of the body so that it stays on the handle
        g = rel((0, 0, 0), swing(min(t, fr)), hx + .012, hy2 + .034, 1.075); l = sl(t); a = tilt(t)
        y, z = g[1] - l[1], g[2] - l[2] - .5
        return (g[0], l[1] + y * math.cos(a) + z * math.sin(a), l[2] + .5 - y * math.sin(a) + z * math.cos(a))
    hand_to(s, "R", sl, sy, lambda t: vlerp(vlerp(rest_hand(sl(t), sy, "R"), grip(t), smooth(-.50, .25, t)), rest_hand(sl(t), sy, "R"), smooth(fr - .50, fr - .15, t)), 1.7)
    bake(s.arm["L"], rot=lambda t: (-.12 + .22 * tug(t), .2 + .15 * tug(t), 0))
    bake(s.head, rot=lambda t: (.05 * math.sin(1.7 * t) + .10 * tug(t), .12 * smooth(sh + .2, sh + .5, t) * (1 - smooth(fr - .5, fr - .1, t)), .16 + .06 * math.sin(1.3 * t) - .34 * smooth(fr + .1, fr + .5, t)))
    s.brow(lambda t: (.01 + .025 * smooth(fr + .05, fr + .3, t), .24 * smooth(sh - .5, sh, t) * (1 - smooth(fr, fr + .3, t)))); s.blink([.5, 1.9, 2.9, 3.9])
    # the hip of the hook is already on its way when the film restarts
    knock_hip(hd, lambda t: t - D, 9., 10.)
    exit_lights(swing)
    fade = lambda t: 1 - smooth(D - 1.10, D - .20, t)                             # lamps of the wide view leave with it
    for p, q, e, col, sz in (((4.3, -2.5, 2.9), (.60, -.30, .90), 230, (1, .92, .82), 1.4), ((3.4, 1.6, 2.4), (1.0, .55, 1.0), 170, (1, .76, .48), 1.2), ((-.5, -2.7, 2.7), (-.90, 0, 1.30), 85, (1, .90, .76), 1.2)):
        l = area(p, q, 0, col, sz); bake_energy(l, lambda t, e=e: e * fade(t))
    dust((1.0, 1.2, 1.3), (.7, .7, .8), 26, 14)
    # both figures with the closed door between them, a small pan with the opening, then one glide into the first frame of the hook
    p0, q0, f0 = hook_view()
    camera(track([(0, (5.12, -2.16, 1.52)), (sh, (5.04, -2.13, 1.46)), (fr - .10, (4.92, -2.09, 1.42)), (fr + .60, (4.80, -2.20, 1.36)), (D - .20, (.965, -1.075, .928)), (D, p0)]),
           track([(0, (.70, .02, .95)), (sh, (.71, .03, .94)), (fr - .10, (.72, .04, .93)), (fr + .60, (1.00, .22, .91)), (D - .20, (.725, -.196, .713)), (D, q0)]), 45, 5,
           track([(0, (.95, .05, 1.0)), (fr - .10, (.95, .05, 1.0)), (fr + .60, (1.00, .20, .95)), (D - .20, (.782, -.25, .752)), (D, f0)]), .0012, 2,
           lambda t: .004 * math.exp(-9 * (t - sh)) if t >= sh else 0)

def hook_view():
    """First frame of the film: camera place, target and focus. The last shot ends exactly here."""
    return (.94, -1.04, .92), (.72, -.20, .71), (.78, -.25, .75)

def exit_bar(p):
    """Centre (y, z) of the thick crossbar pressed by p, in the space of the door."""
    a = .75 * p
    return -.05 - .17 * math.cos(a) + .07 * math.sin(a), .82 - .17 * math.sin(a) - .07 * math.cos(a)

def exit_door(swing, press, back):
    """The exit door of hook and close: petrol leaf, thick vermilion bar on two arms, latch case with an open window."""
    ZL = .995
    hd = empty((0, 0, 0)); bake(hd, rot=lambda t: (0, 0, swing(t))); leaf(hd)
    for zc, h in ((.465, .27), (1.115, .34)):                                     # raised mouldings on the face
        plate(rrect(.72, h, .035), rrect(.66, h - .06, .02), .022, PETL(), hd, (.53, -.006, zc), .006)
        for sx in (-1, 1):
            for sz in (-1, 1): ball(.009, (.53 + sx * .345, -.019, zc + sz * (h / 2 - .015)), BRASS(), hd, n=10)
    tube([(.93, .08, .84), (.93, .15, .87), (.93, .15, 1.13), (.93, .08, 1.16)], .016, BRASS(), hd, 10)   # pull handle outside
    # far end case
    box((.12, .055, .27), (.12, -.0275, .80), STEEL(), hd, .014)
    for z in (.70, .90): hexbolt((.12, -.060, z), .017, hd)
    # near end case: closed below, open window above where the bolt slides
    box((.16, .055, .25), (1.01, -.0275, .765), STEEL(), hd, .014)
    box((.155, .012, .21), (1.01, -.006, ZL), DARK(), hd, .002)
    plate(rrect(.16, .22, .022), rrect(.112, .125, .014), .070, STEEL(), hd, (1.01, -.037, ZL), .005)
    for x in (.945, 1.075):
        for z in (ZL - .087, ZL + .087): hexbolt((x, -.074, z), .010, hd)
    for x in (.95, 1.07): hexbolt((x, -.058, .665), .013, hd)
    # vermilion bolt with its return spring
    bo = empty((1.1325, -.040, ZL), hd); bake(bo, loc=lambda t: (1.1325 - .115 * back(t), -.040, ZL))
    prism([(-.0725, -.042), (.0725, -.042), (.0725, .012), (.048, .042), (-.0725, .042)], .050, SAFE(), bo, bevel=.006)
    hexbolt((-.045, -.027, 0), .011, bo)
    s = spring(.024, .10, 6, BRASS(), .0055, hd, (.957, -.040, ZL), (0, PI / 2, 0)); bake(s, scale=lambda t: (1, 1, max(.04, 1 - 1.15 * back(t))))
    # swinging arms and the bar
    for x in (.12, .98):
        cyl(.036, .13 if x < .5 else .09, (x, -.05, .82), BRASS(), hd, (0, PI / 2, 0), 24)
    pv = empty((0, -.05, .82), hd); bake(pv, rot=lambda t: (.75 * press(t), 0, 0))
    for x in (.12, .98): tube([(x, 0, 0), (x, -.10, .004), (x, -.17, -.07)], .027, SAFE(), pv, 14)
    cyl(.050, .94, (.55, -.17, -.07), SAFE(), pv, (0, PI / 2, 0), 40)
    for x in (.08, 1.02): ball(.050, (x, -.17, -.07), SAFE(), pv, n=24)
    for x in (.19, .895): cyl(.0545, .026, (x, -.17, -.07), BRASS(), pv, (0, PI / 2, 0), 36)
    return hd

def exit_set(cut=False):
    """Doorway shared by hook and close. Inside is -Y, the evening street +Y; the wall is sliced at x = 1.34.
    cut=True also slices the latch-side post off above the keeper, so both sides of the shut door can be seen at once."""
    world((.17, .17, .16), .75, (.30, .27, .22))
    W, BR, T = mat("concrete", (.60, .50, .35), .85, scale=2), mat("concrete", (.50, .31, .18), .9, scale=5), STEEL()
    # wall left of the hinge, header, sliced stub on the latch side
    box((3.4, .2, 3.6), (-1.795, .1, 1.8), W, None, 0)
    box((1.435, .1, 1.43), (.6225, .05, 2.885), W, None, 0); box((1.435, .1, 1.43), (.6225, .15, 2.885), BR, None, 0)
    sh = .14 if cut else 2.17                                                     # height left of the wall stub
    box((.125, .1, sh), (1.2775, .05, sh / 2), W, None, 0); box((.125, .1, sh), (1.2775, .15, sh / 2), BR, None, 0)
    for i in range(26):
        z = .08 + i * .136
        if not cut or z < .10 or z > 2.23: box((.014, .082, .112), (1.343, .152, z), mat("concrete", (.64, .41, .24), .9, scale=5), None, .006)
    for i in range(9):
        z = .25 + i * .40
        if not cut or z > 2.2: box((.012, .070, .014), (1.343, .050, z), WOODD(), None, 0)
    # steel frame
    ph = 1.14 if cut else 2.16
    box((.10, .21, ph), (1.165, .10, ph / 2), T, None, .006); box((1.235, .21, .05), (.5975, .10, 2.145), T, None, .006); box((.08, .012, 2.14), (-.065, -.008, 1.07), T, None, .003)
    if cut: box((.104, .214, .012), (1.165, .10, ph + .004), BRASS(), None, .003)
    for z in (.35, .70, 1.35, 1.75):
        if z < ph: hexbolt((1.165, -.010, z), .014)
    box((1.10, .24, .025), (.56, .11, -.004), BRASS(), None, .005)
    # open keeper on the frame: back plate, two lips and an end stop
    ZL = .995
    box((.130, .012, .25), (1.182, -.011, ZL), BRASS(), None, .003)
    for sg in (-1, 1): box((.130, .056, .022), (1.182, -.044, ZL + sg * .060), BRASS(), None, .005); hexbolt((1.182, -.022, ZL + sg * .098), .014, m=T)
    box((.020, .056, .14), (1.237, -.044, ZL), BRASS(), None, .005)
    # inside: wainscot, wallpaper stripes, picture, lamp, plant
    box((3.30, .024, .86), (-1.78, -.012, .43), WOODL(), None, .004); box((3.32, .06, .05), (-1.78, -.025, .88), WOODD(), None, .01); box((3.32, .05, .12), (-1.78, -.024, .06), WOODD(), None, .01)
    for i in range(6): plate(rrect(.42, .56, .03), rrect(.33, .47, .02), .03, WOODD(), None, (-.42 - .52 * i, -.030, .47))
    for i in range(11): box((.05, .008, 2.6), (-.28 - .29 * i, -.003, 2.22), mat("paint", (.16, .36, .36), .6), None, 0)
    picture_frame((-1.12, -.035, 1.56), .50, .60, (.80, .55, .25))
    lathe([(.02, 0), (.07, .02), (.085, .10), (.05, .17), (.001, .18)], LAMP(), None, (-.42, -.17, 1.66), n=18)
    tube([(-.42, -.01, 1.54), (-.42, -.13, 1.54), (-.42, -.17, 1.66)], .013, BRASS(), None, 8); disc(.045, .02, BRASS(), None, (-.42, -.012, 1.54), 24); point((-.42, -.36, 1.74), 9, AMBER, .1)
    lathe([(.10, 0), (.14, .24), (.155, .25), (.155, .29), (.001, .28)], BRASS(), None, (-1.10, -.34, 0), n=28)
    for i in range(11):
        a = i * 2.4; r = .10 + .012 * i
        tube([(-1.10, -.34, .27), (-1.10 + r * .5 * math.cos(a), -.34 + r * .5 * math.sin(a), .52 + .03 * i), (-1.10 + r * 1.2 * math.cos(a), -.34 + r * 1.1 * math.sin(a), .58 + .03 * i)], .018, mat("vinyl", (.08, .30, .14), .5), None, 8)
    # lit exit sign, symbol only
    box((.50, .08, .20), (.55, -.04, 2.40), mat("emit", (.04, .55, .28), emit=1.6), None, .01)
    prism([(-.14, -.02), (.02, -.02), (.02, -.06), (.13, 0), (.02, .06), (.02, .02), (-.14, .02)], .01, mat("emit", (.8, 1, .9), emit=2.), None, (.55, -.087, 2.40), bevel=0)
    # floor, pavement and the ground in section
    box((5.6, 3.6, .1), (-.70, -1.8, -.052), mat("paint", (.64, .57, .43), .4), None, 0); tiles(13, 8, .42, -3.36, -3.40, mat("paint", (.07, .22, .24), .4))
    box((14.1, 7, .09), (-4.95, 3.5, -.060), mat("concrete", (.52, .38, .25), .9, scale=4), None, 0)
    for i in range(6): box((.016, 6.9, .008), (1.5 - .9 * i, 3.5, -.014), mat("concrete", (.28, .20, .14), .9), None, 0)
    box((14.1, 10.6, 1.8), (-4.95, 1.7, -1.004), mat("concrete", (.30, .24, .19), .9, scale=4), None, 0)
    rnd = random.Random(12)
    for i in range(26): ball(rnd.uniform(.03, .08), (2.10, rnd.uniform(-2.2, 2.8), rnd.uniform(-1.2, -.18)), mat("concrete", rnd.choice([(.55, .47, .36), (.42, .32, .22), (.36, .36, .34)]), .85), None, (.35, 1.25, .85), (rnd.uniform(0, 3), 0, 0), 10)
    # amber evening street
    box((44, .1, 16), (-5, 6.9, 5), mat("emit", (1, .58, .24), emit=1.5), None, 0)
    for i in range(10):
        x, w, h = 2.4 - i * 1.45, 1.05 + .12 * (i % 3), 1.7 + .55 * ((i * 2) % 3)
        box((w, .5, h), (x, 5.9, h / 2), mat("paint", (.36, .18, .10), .8), None, .02); prism([(-w * .56, 0), (w * .56, 0), (0, .42)], .6, mat("paint", (.20, .13, .11), .8), None, (x, 5.9, h))
        for a in (-.22, .22): box((.16, .02, .24), (x + a, 5.64, h * .68), LAMP(), None, 0)
    street_lamp((.62, 3.2, 0), 1.75, 40); street_lamp((-1.50, 2.7, 0), 1.95, 50)
    for i in range(5): ball(.26, (-2.3 - i * .62, 3.5, .17), mat("vinyl", (.24, .32, .12), .9), None, (1.1, .9, 1), n=16)

def exit_lights(swing):
    """Light of the close-up, identical in hook and close; the amber blade only exists while the door is ajar."""
    three_lights((.75, -.10, .85), .80, 1.0)
    area((2.0, -2.4, 1.9), (.85, -.10, .80), 62, (1, .93, .84), .7)
    area((.55, -1.7, 2.7), (.80, -.05, .75), 34, (1, .90, .76), .6)
    l = area((1.05, 2.0, 1.55), (.90, -.8, .70), 0, (1, .58, .22), .8); bake_energy(l, lambda t: 300 * clamp(swing(t) / .22))
    q = point((1.02, .42, 1.05), 0, AMBER, .08); bake_energy(q, lambda t: 11 * clamp(swing(t) / .10))

def knock_press(u, c):
    """Bar travel in hook time u: a first knock that is too weak, then the full slam at c."""
    return .45 * smooth(.07, .16, u) * (1 - smooth(.36, .58, u)) + max(0, ring(u - .58, .08, 5, 6)) * (1 - smooth(c - .3, c - .1, u)) + smooth(c, c + .15, u)

def knock_hip(par, clock, c, o):
    """Hip in a long yellow coat, in the space of the door; clock(t) gives hook time (negative = still on the way).
    Its far side always lies on the front of the bar while it pushes. Coat and sleeve run out of the picture above and below."""
    def place(t):
        u = clock(t)
        if u < -.62: return (0, -1.5, -9)
        s = 1.6 * max(0, .07 - u); q = clamp((u - c + .27) / .27)
        gap = .10 * smooth(.50, .95, u) * (1 - q * q)
        x = .49 - .67 * max(0, s - .112) - .08 * smooth(.50, .95, u) - .15 * smooth(o - .10, o + .60, u)
        return (x, exit_bar(knock_press(u, c))[0] - .275 - .74 * s - gap, .72 - .035 * knock_press(u, c) + .012 * smooth(.6, 1., u) * (1 - q))
    def turn(t):
        u = clock(t); w = smooth(.50, .95, u) * (1 - smooth(c - .27, c, u))
        return (.10 * knock_press(u, c) - .07 * w, .04 * w, -.10 * w + .08 * smooth(o, o + .6, u))
    r = empty((0, -1.5, -9), par); bake(r, loc=place, rot=turn)
    C, CD, L = mat("vinyl", HERO["coat"], .5), mat("vinyl", (.62, .31, .03), .55), mat("vinyl", (.16, .07, .03), .4)
    lathe([(.001, -.13), (.235, -.13), (.250, -.08), (.250, .08), (.238, .17), (.218, .30), (.212, .45), (.222, .65), (.228, .95), (.226, 1.28), (.001, 1.32)], C, r, scale=(1, .9, 1), n=56)
    lathe([(.236, .140), (.249, .146), (.246, .200), (.230, .206)], L, r, scale=(1, .9, 1), n=56)
    # long skirt of the coat, swinging a little after each knock
    k = empty((0, 0, -.09), r); bake(k, rot=lambda t: (ring(clock(t) - .09, .05, 2.2, 4) + ring(clock(t) - c - .03, .06, 2.2, 3.5), 0, 0))
    lathe([(.001, 0), (.249, 0), (.254, -.10), (.266, -.30), (.284, -.51), (.286, -.53), (.270, -.53), (.001, -.42)], C, k, scale=(1, .9, 1), n=56)
    lathe([(.281, -.480), (.2875, -.484), (.2900, -.500), (.285, -.504)], CD, k, scale=(1, .9, 1), n=56)
    def on(a, rad, z): return (rad * math.cos(a), .9 * rad * math.sin(a), z)
    f = -.62                                                                      # front opening, turned a little to the viewer
    tube([on(f, .248, -.12), on(f, .253, -.06), on(f, .253, .08), on(f, .241, .17), on(f, .221, .30), on(f, .215, .45), on(f, .225, .65), on(f, .231, .95), on(f, .229, 1.26)], .006, CD, r, 8)
    tube([on(f, .252, -.02), on(f, .257, -.10), on(f, .269, -.30), on(f, .286, -.50)], .006, CD, k, 8)
    for z, rad in ((-.05, .254), (.07, .254), (.29, .224), (.42, .217), (.58, .223), (.74, .228)): ball(.020, on(f + .20, rad, z), BRASS(), r, n=14)
    for z, rad in ((-.10, .258), (-.24, .266)): ball(.020, on(f + .20, rad, z), BRASS(), k, n=14)
    box((.080, .020, .080), on(f, .250, .173), BRASS(), r, .008, (0, 0, f + PI / 2)); box((.046, .026, .046), on(f, .250, .173), L, r, .004, (0, 0, f + PI / 2))
    g = -1.50                                                                     # pocket with flap on the side
    box((.125, .026, .125), on(g, .248, .010), C, r, .010, (0, 0, g + PI / 2)); box((.142, .034, .042), on(g, .250, .072), CD, r, .012, (0, 0, g + PI / 2)); ball(.013, on(g, .272, .068), BRASS(), r, n=12)
    # near arm hanging at the side, elbow slightly bent
    tube([(-.13, -.24, 1.12), (-.14, -.27, .80), (-.12, -.31, .45), (-.03, -.345, .16)], .075, C, r, 20)
    tube([(-.047, -.338, .215), (-.022, -.348, .135)], .083, CD, r, 20)
    ball(.074, (-.005, -.355, .085), mat("vinyl", SKIN, .42), r, (1, .9, 1.15), n=20)
    return r

def doorway_section():
    """The doorway of the hook, sliced for the last shot. Inside is -Y, the evening street +Y.
    The latch-side post stands at full door height as a thin slice (steel, plaster, brick), so the doorway is closed
    from floor to header while both sides of the door stay in view."""
    world((.17, .17, .16), .75, (.30, .27, .22))
    W, BR, T = mat("concrete", (.60, .50, .35), .85, scale=2), mat("concrete", (.50, .31, .18), .9, scale=5), STEEL()
    BK = mat("concrete", (.64, .41, .24), .9, scale=5)
    # wall left of the hinge, header, foot of the wall on the latch side
    box((3.4, .2, 3.6), (-1.795, .1, 1.8), W, None, 0)
    box((1.435, .1, 1.43), (.6225, .05, 2.885), W, None, 0); box((1.435, .1, 1.43), (.6225, .15, 2.885), BR, None, 0)
    box((.125, .1, .14), (1.2775, .05, .07), W, None, 0); box((.125, .1, .14), (1.2775, .15, .07), BR, None, 0)
    for i in range(26):
        z = .08 + i * .136
        if z < .10 or z > 2.23: box((.014, .082, .112), (1.343, .152, z), BK, None, .006)
    for i in range(9):
        z = .25 + i * .40
        if z > 2.2: box((.012, .070, .014), (1.343, .050, z), WOODD(), None, 0)
    # steel frame; the latch post is a thin slice from the floor to the header
    box((.10, .12, 2.13), (1.165, .055, 1.065), T, None, .006); box((1.235, .21, .05), (.5975, .10, 2.145), T, None, .006); box((.08, .012, 2.14), (-.065, -.008, 1.07), T, None, .003)
    box((.018, .056, 2.03), (1.224, .028, 1.155), W, None, 0)
    for i in range(15): box((.020, .055, .118), (1.225, .0865, .205 + i * .1352), BK, None, .005)
    for z in (.35, .70, 1.35, 1.75): hexbolt((1.165, -.010, z), .014)
    box((1.10, .24, .025), (.56, .11, -.004), BRASS(), None, .005)
    # open keeper on the frame: back plate, two lips and an end stop
    ZL = .995
    box((.130, .012, .25), (1.182, -.011, ZL), BRASS(), None, .003)
    for sg in (-1, 1): box((.130, .056, .022), (1.182, -.044, ZL + sg * .060), BRASS(), None, .005); hexbolt((1.182, -.022, ZL + sg * .098), .014, m=T)
    box((.020, .056, .14), (1.237, -.044, ZL), BRASS(), None, .005)
    # inside: wainscot, wallpaper stripes, picture, lamp, plant
    box((3.30, .024, .86), (-1.78, -.012, .43), WOODL(), None, .004); box((3.32, .06, .05), (-1.78, -.025, .88), WOODD(), None, .01); box((3.32, .05, .12), (-1.78, -.024, .06), WOODD(), None, .01)
    for i in range(6): plate(rrect(.42, .56, .03), rrect(.33, .47, .02), .03, WOODD(), None, (-.42 - .52 * i, -.030, .47))
    for i in range(11): box((.05, .008, 2.6), (-.28 - .29 * i, -.003, 2.22), mat("paint", (.16, .36, .36), .6), None, 0)
    picture_frame((-1.12, -.035, 1.56), .50, .60, (.80, .55, .25))
    lathe([(.02, 0), (.07, .02), (.085, .10), (.05, .17), (.001, .18)], LAMP(), None, (-.42, -.17, 1.66), n=18)
    tube([(-.42, -.01, 1.54), (-.42, -.13, 1.54), (-.42, -.17, 1.66)], .013, BRASS(), None, 8); disc(.045, .02, BRASS(), None, (-.42, -.012, 1.54), 24); point((-.42, -.36, 1.74), 9, AMBER, .1)
    lathe([(.10, 0), (.14, .24), (.155, .25), (.155, .29), (.001, .28)], BRASS(), None, (-1.10, -.34, 0), n=28)
    for i in range(11):
        a = i * 2.4; r = .10 + .012 * i
        tube([(-1.10, -.34, .27), (-1.10 + r * .5 * math.cos(a), -.34 + r * .5 * math.sin(a), .52 + .03 * i), (-1.10 + r * 1.2 * math.cos(a), -.34 + r * 1.1 * math.sin(a), .58 + .03 * i)], .018, mat("vinyl", (.08, .30, .14), .5), None, 8)
    # lit exit sign, symbol only
    box((.50, .08, .20), (.55, -.04, 2.40), mat("emit", (.04, .55, .28), emit=1.6), None, .01)
    prism([(-.14, -.02), (.02, -.02), (.02, -.06), (.13, 0), (.02, .06), (.02, .02), (-.14, .02)], .01, mat("emit", (.8, 1, .9), emit=2.), None, (.55, -.087, 2.40), bevel=0)
    # floor, pavement and the ground in section
    box((5.6, 3.6, .1), (-.70, -1.8, -.052), mat("paint", (.64, .57, .43), .4), None, 0); tiles(13, 8, .42, -3.36, -3.40, mat("paint", (.07, .22, .24), .4))
    box((14.1, 7, .09), (-4.95, 3.5, -.060), mat("concrete", (.52, .38, .25), .9, scale=4), None, 0)
    for i in range(6): box((.016, 6.9, .008), (1.5 - .9 * i, 3.5, -.014), mat("concrete", (.28, .20, .14), .9), None, 0)
    box((14.1, 10.6, 1.8), (-4.95, 1.7, -1.004), mat("concrete", (.30, .24, .19), .9, scale=4), None, 0)
    rnd = random.Random(12)
    for i in range(26): ball(rnd.uniform(.03, .08), (2.10, rnd.uniform(-2.2, 2.8), rnd.uniform(-1.2, -.18)), mat("concrete", rnd.choice([(.55, .47, .36), (.42, .32, .22), (.36, .36, .34)]), .85), None, (.35, 1.25, .85), (rnd.uniform(0, 3), 0, 0), 10)
    # amber evening street
    box((44, .1, 16), (-5, 6.9, 5), mat("emit", (1, .58, .24), emit=1.5), None, 0)
    for i in range(10):
        x, w, h = 2.4 - i * 1.45, 1.05 + .12 * (i % 3), 1.7 + .55 * ((i * 2) % 3)
        box((w, .5, h), (x, 5.9, h / 2), mat("paint", (.36, .18, .10), .8), None, .02); prism([(-w * .56, 0), (w * .56, 0), (0, .42)], .6, mat("paint", (.20, .13, .11), .8), None, (x, 5.9, h))
        for a in (-.22, .22): box((.16, .02, .24), (x + a, 5.64, h * .68), LAMP(), None, 0)
    street_lamp((.62, 3.2, 0), 1.75, 40); street_lamp((-1.50, 2.7, 0), 1.95, 50)
    for i in range(5): ball(.26, (-2.3 - i * .62, 3.5, .17), mat("vinyl", (.24, .32, .12), .9), None, (1.1, .9, 1), n=16)
