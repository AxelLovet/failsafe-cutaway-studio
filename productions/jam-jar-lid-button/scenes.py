"""Scenes of jam-jar-lid-button, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
JAM = (.15, .028, .17)
JS = .38                     # jar scale next to a figure
BH, BL = .07, -.055          # button height above the lid: standing high / pulled down
LZ = 1.04                    # lid top in jar units
CT = .50                     # table height
HOOK_C, HOOK_T = (-.16, -.78, 1.30), (.015, 0, .855)
OAK, WALNUT = (.34, .17, .07), (.16, .075, .03)
TEAL, SKY = (.03, .15, .17), (.30, .56, .92)


# ---------------------------------------------------------------- limbs
def rz(p, a):
    return (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2])

def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])

def aim(p, q):
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = max(1e-4, math.sqrt(dx * dx + dy * dy + dz * dz))
    return (-math.acos(clamp(-dz / ln, -1, 1)), 0, math.atan2(dx, -dy)), ln

def bone(p, q, r0, r1, m, parent=None):
    """Rounded bar between two fixed points."""
    r, ln = aim(p, q)
    return capsule(r0, r1, ln, p, m, parent, r, 20)

def limb(fp, fq, r0, r1, m, parent=None):
    """Rounded bar between two moving points."""
    l0 = aim(fp(0), fq(0))[1]
    o = capsule(r0, r1, l0, fp(0), m, parent, n=24)
    bake(o, loc=fp, rot=lambda t: aim(fp(t), fq(t))[0], scale=lambda t: (1, 1, aim(fp(t), fq(t))[1] / l0))
    return o

def hoop(r, th, m, parent=None, loc=(0, 0, 0), n=40):
    """Ring lying flat around Z."""
    pts = [(loc[0] + r * math.cos(6.28319 * i / n), loc[1] + r * math.sin(6.28319 * i / n), loc[2]) for i in range(n + 1)]
    return tube(pts, th, m, parent, 8)

def circ(r, n=40):
    return [(r * math.cos(6.28319 * i / n), r * math.sin(6.28319 * i / n)) for i in range(n)]

def arm(f, k, base, hand, coat=HERO["coat"], skin=SKIN, shift=None):
    """Replace the arm of a figure by one that really reaches the point hand(t)."""
    f.arm[k].scale = (.001, .001, .001)
    x = -.225 if k == "L" else .225
    sh = lambda t: (base[0] + x + (shift(t) if shift else 0), base[1], base[2] + .9)
    limb(sh, hand, .072, .056, mat("vinyl", coat, .5))
    h = ball(.066, hand(0), mat("vinyl", skin, .42), None, n=20)
    bake(h, loc=hand)
    return h


# ---------------------------------------------------------------- the jar
def button(parent, scale=1.):
    b = lathe([(.001, -.08), (.17, -.08), (.172, 0), (.164, .016), (.14, .032), (.08, .046), (.001, .05)], SAFE(), parent, n=56, sharp=True)
    b.scale = (scale, scale, scale)
    return b

def jar(loc=(0, 0, 0), s=JS, label=True, parent=None, seed=4):
    """Jam jar, lid and button. Base at loc, 1.04 units tall before scaling."""
    rnd = random.Random(seed)
    r = empty(loc, parent)
    r.scale = (s, s, s)
    G = glassy((.70, .88, .92), .20)
    lathe([(.001, 0), (.40, 0), (.45, .04), (.46, .12), (.46, .74), (.43, .82), (.385, .88), (.375, .90), (.375, 1.0), (.345, 1.0), (.345, .90), (.40, .81), (.43, .73), (.43, .10), (.40, .05), (.001, .05)], G, r, n=56)
    hoop(.36, .014, glassy((.80, .95, .98), .55), r, (0, 0, 1.0))
    hoop(.44, .014, glassy((.80, .95, .98), .45), r, (0, 0, .035))
    lathe([(.001, .055), (.38, .055), (.418, .11), (.418, .72), (.385, .80), (.335, .84), (.001, .84)], mat("vinyl", JAM, .22), r, n=48)
    tones = [mat("vinyl", c, .25) for c in ((.24, .05, .26), (.10, .02, .15), (.30, .08, .24))]
    for i in range(30):
        a, z = i * 2.4, rnd.uniform(.14, .72)
        ball(rnd.uniform(.045, .07), (.368 * math.cos(a), .368 * math.sin(a), z), tones[i % 3], r, n=14)
    for i in range(11):
        a, q = i * 2.4, .09 * math.sqrt(i)
        ball(.05, (q * math.cos(a), q * math.sin(a), .835), tones[i % 3], r, (1, 1, .55), n=14)
    if label:
        P = mat("vinyl", (.80, .70, .52), .7)
        cutaway([(.466, .22), (.466, .56)], P, r, (0, 0, 0), (0, 0, math.pi), .008, 250, 30, P)
        for x, z in ((-.05, .36), (.05, .36), (0, .43)):
            ball(.052, (x, -.462, z), tones[0], r, (1, .3, 1), n=14)
        ball(.05, (.06, -.462, .485), mat("vinyl", (.06, .22, .10), .5), r, (1.3, .25, .5), (0, -.5, 0), 14)
    L = empty((0, 0, LZ), r)
    M = BRASS()
    lathe([(.001, -.075), (.205, -.075), (.205, -.03), (.39, -.03), (.39, -.14), (.42, -.14), (.43, -.12), (.43, -.015), (.41, .01), (.385, .018), (.36, .008), (.30, .006), (.285, -.008), (.20, -.008), (.19, -.02), (.19, -.06), (.001, -.06)], M, L, n=64, sharp=True)
    for i in range(44):
        a = 6.28319 * i / 44
        box((.014, .022, .088), (.431 * math.cos(a), .431 * math.sin(a), -.068), M, L, .005, (0, 0, a))
    hoop(.42, .012, M, L, (0, 0, -.137))
    hoop(.198, .013, STEEL(), L, (0, 0, -.004))
    hoop(.335, .007, STEEL(), L, (0, 0, .008))
    B = button(L)
    B.location = (0, 0, BH)
    return dict(root=r, lid=L, btn=B)

def grip(par, pos, ang, k, hz, sh, coat=HERO["coat"]):
    """Vinyl hand pinching the lid from the right, in jar units. pos(t): lid centre, ang(t): twist,
    k(t): thumb 0 on the rim .. 1 over the button, hz(t): thumb height there, sh(t): shoulder."""
    K, C = mat("vinyl", SKIN, .42), mat("vinyl", coat, .5)
    G = empty((0, 0, 0), par)
    bake(G, loc=pos, rot=lambda t: (0, 0, ang(t)))
    ball(.19, (.86, .05, .09), K, G, (1.15, 1.1, .85))
    for path in (((.80, .16, .13), (.50, .50, .05), (.20, .478, -.05)), ((.84, .14, .01), (.64, .40, -.07), (.42, .305, -.10))):
        bone(path[0], path[1], .10, .09, K, G)
        bone(path[1], path[2], .09, .084, K, G)
    ball(.095, (.74, .02, -.05), K, G, n=18)
    ball(.085, (.80, -.07, -.05), K, G, n=18)
    knee = lambda t: vlerp((.58, -.41, .04), (.46, -.26, .34), k(t))
    tip = lambda t: add(vlerp((.27, -.443, -.05), (.04, -.05, hz(t)), k(t)), (0, 0, .2 * math.sin(math.pi * k(t))))
    limb(lambda t: (.82, -.10, .10), knee, .115, .092, K, G)
    limb(knee, tip, .092, .078, K, G)
    W = (1.14, .10, .13)
    bone((.90, .07, .10), W, .14, .12, K, G)
    wrist = lambda t: add(rz(W, ang(t)), pos(t))
    limb(sh, wrist, .19, .165, C, par)
    cuff = ball(.185, W, C, G, (.75, 1, 1), n=22)
    hoop_m = mat("vinyl", tuple(c * .7 for c in coat), .5)
    ball(.19, (1.10, .096, .127), hoop_m, G, (.22, 1, 1), n=22)
    return G, cuff


# ---------------------------------------------------------------- props and settings
def spoon(loaded=False):
    e = empty((0, 0, 0))
    bone((-.05, 0, 0), (.15, 0, .008), .012, .009, STEEL(), e)
    ball(.018, (-.055, 0, 0), BRASS(), e, n=12)
    ball(.044, (.19, 0, .010), STEEL(), e, (1.35, .9, .36), n=20)
    if loaded:
        ball(.030, (.19, 0, .022), mat("vinyl", (.80, .70, .52), .5), e, (1.3, .9, .5), n=14)
    return e

def bgjar(loc, s=.36, col=(.70, .36, .05)):
    """Plain background jar, without a button."""
    lathe([(.001, 0), (.42, 0), (.46, .06), (.46, .74), (.38, .88), (.37, .90), (.001, .90)], mat("vinyl", col, .2), None, loc, scale=(s, s, s), n=28)
    lathe([(.001, .88), (.42, .88), (.43, 1.0), (.40, 1.03), (.001, 1.03)], BRASS(), None, loc, scale=(s, s, s), n=28, sharp=True)
    lathe([(.001, .28), (.466, .28), (.466, .54), (.001, .54)], mat("vinyl", (.80, .70, .52), .7), None, loc, scale=(s, s, s), n=28)

def shelf(x, y, z, w, s=.34, seed=0, m=OAK):
    """Wooden board on brass brackets carrying jars, a bowl and a canister."""
    rnd = random.Random(seed)
    k = s / .34
    box((w, .34 * k, .05 * k), (x, y, z), mat("wood", m, .5), None, .01)
    for sg in (-1, 1):
        box((.03 * k, .28 * k, .03 * k), (x + sg * w * .38, y, z - .045 * k), BRASS(), None, .005)
        box((.03 * k, .03 * k, .22 * k), (x + sg * w * .38, y + .14 * k, z - .13 * k), BRASS(), None, .005)
    cols = [(.70, .36, .05), (.20, .05, .22), (.20, .34, .10), (.78, .62, .30)]
    n = int(w / (.40 * k))
    for i in range(n):
        px = x - w / 2 + (i + .5) * w / n
        if i % 4 == 2:
            lathe([(.001, 0), (.07, 0), (.15, .11), (.165, .17), (.15, .17), (.06, .03), (.001, .03)], mat("vinyl", (.16, .34, .36), .35), None, (px, y, z + .025 * k), scale=(k, k, k), n=28)
        else:
            bgjar((px, y, z + .025 * k), s * rnd.uniform(.85, 1.1), cols[(i + seed) % 4])

def window(x, y, z, w, h, sky=SKY, frame=(.80, .70, .54), curtain=(.78, .60, .30), e=1.3):
    """Window on a wall whose face is at y."""
    F = mat("paint", frame, .45)
    box((w, .03, h), (x, y - .01, z), mat("emit", sky, emit=e), None, 0)
    for cx, cz, r in ((-.18, .10, .12), (-.05, .14, .15), (.10, .10, .11)):
        ball(r * w, (x + cx * w, y - .02, z + cz * h), mat("emit", tuple(lerp(c, 1, .6) for c in sky), emit=e), None, (1.3, .08, .7), n=16)
    for sg in (-1, 1):
        box((.07, .09, h + .14), (x + sg * (w / 2 + .03), y - .04, z), F, None, .012)
        box((w + .14, .09, .07), (x, y - .04, z + sg * (h / 2 + .03)), F, None, .012)
        for i in range(4):
            capsule(.045, .055, h * .95, (x + sg * (w / 2 + .10 - i * .065), y - .13, z + h * .5), mat("vinyl", curtain, .85), None, n=14)
    box((.035, .05, h), (x, y - .04, z), F, None, .006)
    box((w, .05, .035), (x, y - .04, z), F, None, .006)
    box((w + .3, .2, .05), (x, y - .09, z - h / 2 - .08), F, None, .012)
    cyl(.016, w + .5, (x, y - .13, z + h / 2 + .06), BRASS(), None, (0, math.pi / 2, 0), 12)

def checker(c1, c2, y0=-1.5, nx=10, ny=10, s=.44):
    for i in range(nx):
        for j in range(ny):
            box((s - .012, s - .012, .02), ((i - nx / 2 + .5) * s, y0 + j * s, .0), mat("paint", c1 if (i + j) % 2 else c2, .4), None, 0)

def table(x0, x1, y0=-.42, y1=.20, top=OAK, body=TEAL, panels=True):
    """Kitchen island: wooden top, panelled front, brass knobs."""
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    box((w, d, .06), (cx, cy, CT - .03), mat("wood", top, .42), None, .014)
    P = mat("paint", body, .45)
    box((w - .08, d - .08, CT - .06), (cx, cy, (CT - .06) / 2), P, None, .01)
    n = max(1, int(w / .5))
    for i in range(n if panels else 0):
        px = x0 + .04 + (i + .5) * (w - .08) / n
        pw = (w - .08) / n - .05
        box((pw, .03, .34), (px, y0 + .035, .235), P, None, .012)
        box((pw - .09, .03, .24), (px, y0 + .022, .235), mat("paint", tuple(c * 1.35 for c in body), .45), None, .01)
        ball(.018, (px + pw * .40, y0 + .006, .30), BRASS(), None, n=14)

def waste_bin(loc):
    """Round pedal bin; returns the lid pivot (0 = shut, -1.8 = open)."""
    r = empty(loc)
    P = mat("paint", (.08, .30, .32), .35)
    lathe([(.001, 0), (.19, 0), (.20, .02), (.225, .50), (.205, .50), (.184, .035), (.001, .035)], P, r, n=48)
    for rr, z in ((.204, .03), (.214, .25), (.226, .49)):
        hoop(rr, .010, STEEL(), r, (0, 0, z))
    box((.10, .10, .018), (0, -.23, .03), DARK(), r, .006)
    for sg in (-1, 1):
        cyl(.012, .05, (sg * .05, .235, .505), BRASS(), r, (0, math.pi / 2, 0), 12)
    L = empty((0, .235, .505), r)
    lathe([(.001, 0), (.232, 0), (.238, .018), (.20, .048), (.10, .072), (.001, .078)], STEEL(), L, (0, -.235, 0), n=44)
    ball(.022, (0, -.235, .088), BRASS(), L, n=14)
    return L

def glow_wall(y, z, e=150, col=(1, .84, .64)):
    area((-1.6, y - 2.6, z + 1.6), (0, y, z), e, col, 1.8)
    area((1.8, y - 2.4, z + .8), (.4, y, z - .2), e * .6, col, 1.6)

def petrol_kitchen():
    """The corner of the hook and of the closing shot."""
    world((.05, .10, .11), .7, (.20, .20, .17))
    stage((.24, .12, .055), (.58, .42, .25), 2.9)
    for i in range(13):
        for j in range(3):
            box((.29, .03, .25), (-1.8 + i * .30, 2.78, .76 + j * .26), mat("paint", TEAL if (i + j) % 3 else (.045, .20, .22), .3), None, .012)
    P = mat("paint", (.035, .16, .18), .45)
    box((4.4, .62, .06), (0, 2.46, .60), mat("wood", OAK, .45), None, .014)
    box((4.3, .54, .57), (0, 2.48, .285), P, None, .01)
    for i in range(7):
        box((.54, .03, .46), (-1.8 + i * .60, 2.19, .30), P, None, .014)
        ball(.022, (-1.60 + i * .60, 2.165, .42), BRASS(), None, n=14)
    shelf(.55, 2.62, 1.74, 1.7, .36, 1)
    window(-.95, 2.79, 1.90, .85, .80, (1, .72, .40), e=1.5)
    for i, c in enumerate(((.70, .36, .05), (.78, .62, .30), (.20, .34, .10))):
        bgjar((.62 + i * .36, 2.50, .63), .38, c)
    lathe([(.001, 0), (.17, 0), (.20, .06), (.18, .20), (.09, .28), (.05, .30), (.001, .33)], BRASS(), None, (-.45, 2.45, .63), n=36)
    tube([(-.62, 2.45, .80), (-.60, 2.45, 1.02), (-.45, 2.45, 1.08), (-.30, 2.45, 1.02), (-.28, 2.45, .80)], .016, DARK())
    bone((-.28, 2.45, .72), (-.14, 2.43, .88), .04, .022, BRASS())
    box((.34, .03, .46), (-1.1, 2.66, .86), mat("wood", WALNUT, .5), None, .02, (-.10, 0, 0))
    lathe([(.24, 0), (.20, .09), (.08, .20), (.04, .24)], mat("paint", (.05, .22, .24), .35), None, (-.30, 1.25, 1.72), n=36)
    ball(.06, (-.30, 1.25, 1.72), mat("emit", (1, .70, .36), emit=7), None, n=18)
    cyl(.008, 1.6, (-.30, 1.25, 2.75), DARK(), n=8)
    point((-.30, 1.25, 1.60), 22, (1, .62, .28), .1)
    table(-1.2, 1.6)
    lathe([(.001, 0), (.08, 0), (.17, .08), (.19, .13), (.175, .13), (.07, .025), (.001, .025)], mat("wood", OAK, .45), None, (-.48, -.06, CT), n=36)
    for i in range(14):
        a, q = i * 2.4, .035 * math.sqrt(i)
        ball(.038, (-.48 + q * math.cos(a), -.06 + q * math.sin(a), CT + .115 + .03 * (1 - i / 14)), mat("vinyl", (.16, .05, .24), .3), None, n=14)
    for i in range(3):
        box((.26 - i * .01, .20, .012), (1.15, -.10, CT + .007 + i * .012), mat("vinyl", (.80, .68, .50) if i % 2 == 0 else (.16, .34, .36), .85), None, .005, (0, 0, .15))
    three_lights((.15, 0, .92), 1.25)
    glow_wall(2.7, 1.2, 130)
    area((-.9, -1.1, 1.9), (0, 0, .88), 16, (1, .80, .55), .5)

def bench_scene(ang, b, k, hz, spoon_hand, rest_hand, spoon_rot):
    """Jar, twisting hand, hero and spoon, shared by the first and the last shot."""
    petrol_kitchen()
    j = jar((0, 0, CT))
    lid = lambda t: (0, 0, LZ + .04 * max(0., ang(t)))
    bake(j["lid"], loc=lid, rot=lambda t: (0, 0, ang(t)))
    bake(j["btn"], loc=lambda t: (0, 0, b(t)))
    base = (.55, .45, 0)
    grip(j["root"], lid, ang, k, hz, lambda t: ((base[0] - .225) / JS, base[1] / JS, (.9 - CT) / JS))
    f = person(base, **HERO)
    f.arm["L"].scale = (.001, .001, .001)
    arm(f, "R", base, rest_hand)
    s = spoon()
    bake(s, loc=spoon_hand, rot=spoon_rot)
    return j, f


# ---------------------------------------------------------------- shots
def shot_hook(D, E):
    g = E["silent"]
    def one(t, a):
        return smooth(a - .10, a + .06, t) * (1 - smooth(a + .15, a + .26, t))
    pr = lambda t: one(t, g + .04) + one(t, g + .92)
    dip = lambda t: clamp((pr(t) - .35) / .65)
    b = lambda t: BH - .095 * dip(t) + ring(t, .020, 4, 3.5) + ring(t - g - .28, .035, 5, 5) * (1 - dip(t)) + ring(t - g - 1.16, .035, 5, 5)
    hz = lambda t: BH - .095 * dip(t) + .128 + .16 * (1 - clamp(pr(t) / .35))
    k = lambda t: smooth(g - .36, g - .08, t) * (1 - smooth(2.28, 2.52, t))
    ang = lambda t: -.10 + .52 * math.sin(math.pi / 2 * clamp(t / .58)) + .28 * smooth(2.50, 3.1, t)
    # same corner, hand, hero and spoon as bench_scene(), with the clear jar full of purple jam
    petrol_kitchen()
    j = jar_clear((0, 0, CT))
    lid = lambda t: (0, 0, LZ + .04 * max(0., ang(t)))
    bake(j["lid"], loc=lid, rot=lambda t: (0, 0, ang(t)))
    bake(j["btn"], loc=lambda t: (0, 0, b(t)))
    base = (.55, .45, 0)
    grip(j["root"], lid, ang, k, hz, lambda t: ((base[0] - .225) / JS, base[1] / JS, (.9 - CT) / JS))
    f = person(base, **HERO)
    f.arm["L"].scale = (.001, .001, .001)
    arm(f, "R", base, lambda t: (.86, .13, CT + .066))
    s = spoon()
    bake(s, loc=lambda t: (.74, .0, CT + .016), rot=lambda t: (0, 0, math.pi))
    dust((0, -.15, .98), (.28, .25, .25), 22, col=(1, .8, .55), size=.0022, rise=.02)
    q = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp(HOOK_C, (.12, -.73, 1.13), q(t)), lambda t: vlerp(HOOK_T, (.01, 0, .872), q(t)), 45, 9, lambda t: (0, -.07, .91), shake=.0012, kick=lambda t: .0015 * dip(t))

def shot_up(D, E):
    world((.20, .17, .12), .75, (.34, .32, .26))
    stage((.30, .16, .08), (.70, .52, .31), 2.9)
    checker((.66, .52, .34), (.10, .27, .28))
    for i in range(15):
        box((.27, .04, .78), (-2.1 + i * .30, 2.77, .39), mat("wood", OAK, .5), None, .012)
    box((4.6, .10, .06), (0, 2.74, .81), mat("wood", WALNUT, .5), None, .012)
    window(-.62, 2.79, 1.62, .95, 1.0)
    shelf(.95, 2.62, 1.30, 1.25, .36, 2)
    shelf(.95, 2.62, 1.88, 1.25, .34, 5)
    box((.55, .5, .62), (-1.05, 1.9, .31), mat("paint", (.14, .36, .36), .4), None, .02)
    box((.62, .56, .05), (-1.05, 1.9, .645), mat("wood", OAK, .5), None, .012)
    for z in (.20, .44):
        box((.46, .03, .20), (-1.05, 1.64, z), mat("paint", (.18, .43, .42), .4), None, .014)
        ball(.02, (-1.05, 1.615, z), BRASS(), None, n=12)
    bgjar((-1.12, 1.85, .67), .36, (.78, .62, .30))
    lathe([(.001, 0), (.07, 0), (.10, .05), (.07, .17), (.09, .20), (.001, .20)], mat("vinyl", (.16, .34, .36), .35), None, (-.85, 1.8, .67), n=24)
    for i in range(5):
        a = i * 1.26
        bone((-.85, 1.8, .86), (-.85 + .10 * math.cos(a), 1.8 + .10 * math.sin(a), 1.06), .008, .006, mat("vinyl", (.06, .24, .09), .6))
        ball(.04, (-.85 + .10 * math.cos(a), 1.8 + .10 * math.sin(a), 1.08), mat("vinyl", (.90, .66, .16), .6), None, n=12)
    three_lights((0, 0, .8), 1.5)
    glow_wall(2.7, 1.3, 130)
    r, s = E["raised"], E["stop"]
    base = (-.25, 0, 0)
    f = person(base, **HERO)
    lid = waste_bin((.33, -.05, 0))
    t2 = s + .36                                                   # the jar is released above the bin
    hold, over = (-.06, -.42, .55), (.33, -.05, .62)
    def jp(t):
        u = smooth(s - .02, t2 - .04, t)
        p = vlerp(hold, over, u)
        fall = clamp((t - t2) / .24) ** 2
        return (p[0] + .004 * wob(t, 3, 2), p[1], lerp(p[2] + .07 * math.sin(math.pi * u) + .008 * math.sin(t * 5) * (1 - u), .04, fall))
    j = jar(hold)
    bake(j["root"], loc=jp, rot=lambda t: (.05 * math.sin(t * 3) * (1 - smooth(s, t2, t)), 0, 0))
    bake(j["btn"], loc=lambda t: (0, 0, BH + ring(t - r + .05, .04, 4, 3.2)))
    off = (-.13, .145, .17)
    def rh(t):
        if t < t2:
            return add(jp(t), off)
        p = vlerp(add(over, off), (.25, .05, 1.0), smooth(t2, t2 + .22, t))
        return vlerp(p, (.27, -.07, .655), smooth(t2 + .30, t2 + .54, t))
    arm(f, "R", base, rh)
    low = lambda t: smooth(s - .42, s + .05, t)
    lh = lambda t: vlerp((-.43, -.31, .98 + .015 * math.sin(t * 6)), (-.56, -.16, .56), low(t))
    arm(f, "L", base, lh)
    sp = spoon()
    bake(sp, loc=lh, rot=lambda t: (0, lerp(-.35, 1.15, low(t)), lerp(-.15, .3, low(t))))
    bake(lid, rot=lambda t: (lerp(-1.85, 0, smooth(t2 + .30, t2 + .54, t) ** 1.5) - abs(ring(t - t2 - .54, .14, 4, 7)), 0, 0))
    bake(f.head, rot=lambda t: (.16 + .10 * smooth(t2, t2 + .2, t), 0, .45 * smooth(s, s + .3, t) + .16 * math.sin(t * 13) * smooth(1.3, 1.5, t) * (1 - smooth(1.95, 2.1, t))))
    f.brow(lambda t: (.035 * smooth(r - .1, r + .1, t) * (1 - smooth(2.6, 3.0, t)), -.22 * smooth(r, r + .3, t)))
    f.blink([.25, 2.2, 3.0])
    dust((0, .6, 1.0), (.9, .6, .7), 20, size=.005)
    q = lambda t: smooth(r - .32, r + .02, t) * (1 - smooth(s - .42, s + .04, t))
    camera(lambda t: vlerp(vlerp((.42, -2.45, 1.22), (.16, -2.20, 1.10), smooth(0, D, t)), (-.24 + .11 * t, -1.06 + .04 * t, 1.25 - .05 * t), q(t)),
           lambda t: vlerp((.05, 0, .66), (-.05, -.42, .905), q(t)), 45, 7, shake=.0025, kick=lambda t: .012 * math.exp(-9 * (t - t2 - .54)) if t > t2 + .54 else 0)

def shot_toxin(D, E):
    world((.18, .11, .06), .6, (.30, .22, .14))
    stage((.24, .12, .05), (.40, .22, .10), 2.9)
    W = mat("wood", (.42, .21, .085), .5)
    for i in range(13):
        box((.31, .05, 2.9), (-2.0 + i * .33, 2.76, 1.35), W, None, .014)
    for n, z in enumerate((.78, 1.26, 1.74)):
        shelf(0, 2.35, z, 3.2, .36, n * 3 + 1, WALNUT)
    for x in (-1.65, -.55, .55, 1.65):
        box((.06, .40, 2.3), (x, 2.38, 1.1), mat("wood", WALNUT, .5), None, .01)
    table(-1.1, 1.1, -.62, .12, (.50, .27, .11), (.44, .30, .16))
    box((.95, .56, .012), (.05, -.25, CT + .004), mat("vinyl", (.16, .36, .36), .85), None, .004)
    for i in range(7):
        box((.95, .018, .004), (.05, -.48 + i * .08, CT + .012), mat("vinyl", (.80, .70, .52), .85), None, 0)
    lathe([(.001, 0), (.10, 0), (.135, .012), (.13, .02), (.001, .016)], mat("vinyl", (.80, .74, .62), .3), None, (.38, -.30, CT + .012), n=36)
    for i in range(6):
        ball(.028, (.38 + .05 * math.cos(i * 1.1), -.30 + .05 * math.sin(i * 1.1), CT + .05), mat("vinyl", (.16, .05, .24), .3), None, n=12)
    J = (0, -.08, CT + .012)
    j = jar_clear(J, label=False)
    bake(j["btn"], loc=lambda t: (0, 0, BH + .006 * math.sin(t * 7)))
    # one ordinary berry with its leaf behind the glass: the only thing the lens ever finds
    BZ = .735
    jam_berry(None, (0, J[1] - .157, BZ), .027, .30)
    u = E["unseen"]
    base = (0, .46, -.10)
    f = person(base, **HERO)
    # search 0 .. u-.75, sniff around u, shrug after u+.5
    done = lambda t: smooth(u - .75, u - .25, t)
    sniff = lambda t: smooth(u - .55, u - .12, t) * (1 - smooth(u + .36, u + .62, t))
    shrug = lambda t: smooth(u + .48, u + .76, t)
    lean = lambda t: .03 + .19 * sniff(t)
    bake(f.body, rot=lambda t: (lean(t), 0, 0))
    # magnifying glass: sweeps across the jar front, then swings round the left side of the jar
    def lens(t):
        w = done(t)
        a = (lerp(-.080, .078, smooth(-.20, u - .72, t)), -.36, .735 + .018 * math.sin(t * 6))
        c = (-.42, -.36, .80)
        b = (-.30, .05, .92 + .05 * shrug(t) + .006 * math.sin(t * 5))
        return tuple((1 - w) * (1 - w) * p + 2 * w * (1 - w) * q + w * w * v for p, q, v in zip(a, c, b))
    spin = lambda t: -1.05 * done(t)
    HX = (-.36, .07, -.06)
    def lh(t):
        a = spin(t)
        return add(lens(t), (HX[0] * math.cos(a) + HX[2] * math.sin(a), HX[1], -HX[0] * math.sin(a) + HX[2] * math.cos(a)))
    M = empty((0, 0, 0))
    bake(M, loc=lens, rot=lambda t: (0, spin(t), 0))
    plate(circ(.122), circ(.102), .042, BRASS(), M, bevel=.005)
    hoop_pts = [(.112 * math.cos(6.28319 * i / 40), -.022, .112 * math.sin(6.28319 * i / 40)) for i in range(41)]
    tube(hoop_pts, .004, STEEL(), M, 8)
    bone((-.116, .022, -.019), (-.17, .033, -.028), .013, .016, BRASS(), M)
    bone((-.17, .033, -.028), (-.40, .078, -.067), .019, .024, mat("wood", WALNUT, .4), M)
    # plain enlarged jam seen through the lens; it slides out of the ring as the lens leaves the jar
    R = .101
    Q = empty((0, 0, 0), M)
    bake(Q, rot=lambda t: (0, -spin(t), 0))
    seen = lambda t: clamp((lens(t)[0] + .275) / .19)
    big = disc(R, .006, mat("vinyl", (.25, .028, .28), .3), Q, (0, .010, 0))
    bake(big, loc=lambda t: (R * (1 - seen(t)), .010, 0), scale=lambda t: (max(.001, seen(t)), 1, max(.001, math.sqrt(seen(t)))))
    # the berry, enlarged, crosses the lens from right to left while the lens sweeps over it
    MAG, BR = 1.6, .046
    def at(t):
        p = lens(t)
        return (-p[0] * MAG, (BZ - p[2]) * MAG)
    def place(t):
        x, z = at(t)
        k = min(1, R / max(.001, math.sqrt(x * x + z * z)))
        return (x * k, .004, z * k)
    def size(t):
        x, z = at(t)
        k = max(.001, clamp((R - .003 - math.sqrt(x * x + z * z)) / BR) * clamp(seen(t) * 3 - 2))
        return (k, k, k)
    bb = jam_berry(Q, (0, .004, 0), BR, .30)
    bake(bb, loc=place, scale=size)
    disc(.103, .004, glassy((.75, .93, 1), .08, .05), M, (0, -.014, 0))
    prism([(-.075, .030), (-.058, .022), (-.018, .068), (-.030, .080)], .002, glassy((1, 1, 1), .45, .5), M, (0, -.019, 0), bevel=0)
    # arms follow the leaning shoulders
    def shoulder(x):
        return lambda t: (x, base[1] - .4 * math.sin(lean(t)), base[2] + .5 + .4 * math.cos(lean(t)) + .035 * shrug(t))
    reach(f, "L", shoulder(-.225), lh)
    reach(f, "R", shoulder(.225), lambda t: vlerp((.35, .08, CT + .068), (.37, .18, .99 + .012 * math.sin(t * 8)), shrug(t)))
    bake(f.head, loc=lambda t: (0, 0, .54 - .025 * shrug(t) + .010 * sniff(t) * abs(math.sin(t * 15))),
         rot=lambda t: (lerp(.15, .20, sniff(t)) - .13 * shrug(t), .24 * shrug(t), 2.4 * lens(t)[0] * (1 - done(t)) + .16 * math.sin((t - u - .5) * 9) * shrug(t)))
    f.brow(lambda t: (.012 + .045 * shrug(t) - .02 * sniff(t), .18 * sniff(t) - .24 * shrug(t)))
    f.blink([.62, u + .1, 2.75], wide=lambda t: 1.15 - .15 * done(t))
    three_lights((0, 0, .85), 1.15)
    glow_wall(2.4, 1.3, 130, (1, .78, .50))
    area((.5, -1.2, 1.3), (0, -.1, .72), 10, (1, .9, .75), .4)
    dust((0, .1, 1.0), (.5, .5, .4), 22, size=.003)
    q1, q2 = lambda t: smooth(u - .85, u - .15, t), lambda t: smooth(u + .30, D + .1, t)
    camera(lambda t: vlerp(vlerp((-.07 + .09 * t, -1.37, .95), (.64, -1.56, 1.02), q1(t)), (.38, -2.08, 1.08), q2(t)),
           lambda t: vlerp(vlerp((0, 0, .725), (-.01, .08, .86), q1(t)), (.01, .12, .88), q2(t)), 45, 8,
           lambda t: vlerp((0, -.30, .74), (0, .0, .95), q1(t)), shake=.0018)

def half_ring(r, z0, z1, wall, m, parent=None, rim=None):
    """Ring of rectangular section, its front half removed."""
    return cutaway([(r, z0), (r, z1)], m, parent, wall=wall, open_=180, n=48, rim=rim or m)

def half_solid(r, z0, z1, m):
    """Solid half cylinder with its flat face towards the camera."""
    pts = [(r * math.cos(math.pi + math.pi * i / 36), r * math.sin(math.pi + math.pi * i / 36)) for i in range(37)]
    return prism(pts, z1 - z0, m, None, (0, 0, (z0 + z1) / 2), (math.pi / 2, 0, 0), .008)

def shot_seal(D, E):
    world((.06, .16, .18), .8, (.16, .28, .30))
    stage((.26, .13, .06), (.06, .25, .28), 3.2, -2.75)
    shelf(-.2, 2.7, 1.25, 4.6, .78, 1)
    shelf(.2, 2.7, -.85, 4.6, .78, 6)
    for i in range(8):
        box((.03, .03, 9), (-2.8 + i * .8, 3.08, 0), mat("paint", (.09, .32, .35), .5), None, 0)
    p, g, fl = E["press"], E["gap"], E["flip"]
    # jar in section
    cutaway([(1.05, -2.72), (1.05, -.98), (.92, -.68), (.90, -.60), (.90, 0)], glassy((.66, .88, .94), .30), None, wall=.075, open_=180, rim=glassy((.78, .95, 1), .85, .12))
    for z in (-.34, -.48):
        half_ring(.935, z - .025, z + .025, .035, glassy((.78, .95, 1), .6))
    JM = mat("vinyl", JAM, .25)
    half_solid(.968, -2.72, -1.0, JM)
    half_solid(.90, -1.02, -.86, JM)
    rnd = random.Random(8)
    tones = [mat("vinyl", c, .25) for c in ((.27, .06, .29), (.10, .02, .15), (.34, .10, .27))]
    for i in range(34):
        ball(rnd.uniform(.08, .15), (rnd.uniform(-.80, .80), .03, rnd.uniform(-2.5, -1.08)), tones[i % 3], None, (1, .55, 1), n=18)
    for i in range(20):
        x = -.72 + 1.44 * (i % 10) / 9
        ball(rnd.uniform(.08, .12), (x, .12 + .32 * (i // 10), -.87), tones[i % 3], None, (1, 1, .55), n=18)
    # lid in section: it rises and turns with the hand
    lift = lambda t: .37 * smooth(g, g + .62, t)
    tw = lambda t: -.05 * smooth(g - .25, g, t) + .24 * smooth(g, g + .7, t)
    Ld = empty((0, 0, 0))
    bake(Ld, loc=lambda t: (0, 0, lift(t)), rot=lambda t: (0, 0, tw(t)))
    M, ST = BRASS(), STEEL()
    CUT = mat("metal", (.95, .68, .30), .35)
    half_ring(1.0, .03, .10, .49, M, Ld, CUT)
    half_ring(1.0, -.24, .03, .05, M, Ld, CUT)
    half_ring(.945, 0, .03, .13, mat("vinyl", (.16, .34, .36), .6), Ld)
    half_ring(.82, .10, .125, .09, M, Ld, CUT)
    half_ring(.575, .10, .135, .05, ST, Ld)
    for i in range(23):
        a = math.pi * (i + .5) / 23
        box((.03, .05, .20), (1.005 * math.cos(a), 1.005 * math.sin(a), -.10), M, Ld, .01, (0, 0, a))
    LO, HI = .04, .36
    def dz(t):
        down = smooth(p - .12, p + .10, t)
        up = smooth(fl - .05, fl + .05, t)
        strain = .018 * math.sin(t * 34) * smooth(fl - .9, fl - .1, t) * (1 - up)
        return lerp(lerp(HI, LO, down), HI, up) + ring(t - p - .10, .04, 5, 6) + strain + ring(t - fl - .05, .10, 4.5, 4)
    d = empty((0, 0, HI), Ld)
    bake(d, loc=lambda t: (0, 0, dz(t)))
    lathe([(.001, -.02), (.44, -.02), (.46, 0), (.46, .045), (.44, .075), (.36, .10), (.20, .125), (.001, .135)], SAFE(), d, n=64, sharp=True)
    cyl(.055, .07, (0, .07, -.05), M, d, n=20)
    bel = cutaway([(.52, 0), (.505, .07), (.475, .15), (.44, .25)], mat("vinyl", (.80, .68, .50), .6), Ld, (0, 0, .10), wall=.022, open_=180, n=40, rim=mat("vinyl", (.80, .68, .50), .6))
    def bs(t):
        v = (dz(t) - .10) / .25
        return (1, 1, v if abs(v) > .02 else .02)
    bake(bel, scale=bs)
    # leaf spring lever under the disc
    lev = lambda z: [(-.84, .09, -.035), (-.56, .09, -.05), (-.20, .09, z - .10), (.07, .09, z - .085)]
    sp = strap([lev(LO), lev(HI + .10)], .15, ST, Ld, .024)
    bake_keys(sp, [lambda t: (dz(t) - LO) / (HI + .10 - LO)])
    box((.24, .18, .05), (-.76, .09, -.072), M, Ld, .012)
    for x in (-.82, -.70):
        cyl(.026, .03, (x, .05, -.108), DARK(), Ld, n=12)
    cyl(.03, .20, (-.55, .09, -.075), DARK(), Ld, (math.pi / 2, 0, 0), 14)
    # air: cream balls above, a few below, a stream when the lid opens
    A = mat("vinyl", (.88, .77, .58), .4)
    press = lambda t: smooth(p - .22, p + .02, t)
    kickup = lambda t: math.exp(-3.5 * (t - fl)) * smooth(fl, fl + .10, t) if t > fl else 0.
    for i in range(72):
        a = rnd.uniform(0, math.pi) if i % 3 else rnd.uniform(0, 6.283)
        q = .93 * math.sqrt(rnd.random()) if i % 3 else .38 * math.sqrt(rnd.random())
        x, y, ph, fr = q * math.cos(a), q * math.sin(a), rnd.random(), rnd.uniform(1.3, 2.1)
        on, tier, am = q < .42, (i % 4) * .125, rnd.uniform(.6, 1.2)
        def zz(t, on=on, tier=tier, ph=ph, fr=fr, am=am):
            s = lift(t) + (dz(t) + .135 if on else .125)
            return s + .065 + tier + am * lerp(.55, .15, press(t)) * abs(math.sin(math.pi * (t * fr + ph))) + (.55 * kickup(t) * am if on else 0) + .55 * (1 - press(t)) * (.4 + tier)
        o = ball(.062, (x, y, 1), A, None, n=14)
        bake(o, loc=lambda t, x=x, y=y, i=i, zz=zz: (x + .05 * wob(t, i, 1.2), y + .03 * wob(t, i + .5, 1.2), zz(t)))
    for i in range(7):
        x, y, z = -.6 + .2 * i, .15 + .25 * (i % 2), -.35 - .22 * rnd.random()
        o = ball(.055, (x, y, z), A, None, n=14)
        bake(o, loc=lambda t, x=x, y=y, z=z, i=i: (x + .22 * wob(t, i + 40, .6), y, z + .16 * wob(t, i + 50, .7)))
    for i in range(78):
        sg = -1 if i % 3 else 1
        st = g + .30 + (fl - g - .55) * (i / 78) + rnd.uniform(-.06, .06)
        h0 = (sg * rnd.uniform(1.18, 1.65), rnd.uniform(.0, .30), rnd.uniform(-.75, .75))
        door = (sg * .96, h0[1], .058)
        aim_x, aim_y, aim_z, ph = rnd.uniform(-.66, .66), rnd.uniform(.05, .45), rnd.uniform(-.72, -.05), rnd.random()
        def pos(t, st=st, h0=h0, door=door, aim_x=aim_x, aim_y=aim_y, aim_z=aim_z, ph=ph, i=i):
            u = t - st
            j0 = (h0[0] + .10 * wob(t, i + 80, .8), h0[1], h0[2] + .16 * wob(t, i + 90, .8))
            if u <= 0:
                return j0
            if u < .28:
                return vlerp(j0, door, (u / .28) ** 1.4)
            top = lift(t) + (dz(t) - .16 if abs(aim_x) < .38 else -.06)
            z = lerp(aim_z, top, .92 * abs(math.sin(math.pi * (1.7 * (u - .28) + ph * .2))) * smooth(.45, .8, u))
            return vlerp(door, (aim_x + .05 * wob(t, i, 1.5), aim_y, z), smooth(.28, .62, u))
        o = ball(.050, h0, A, None, n=14)
        bake(o, loc=pos)
    # the hand
    K, C = mat("vinyl", SKIN, .42), mat("vinyl", HERO["coat"], .5)
    H = empty((0, 0, 0), Ld)
    away = lambda t: 1 - smooth(g - .75, g - .22, t)
    bake(H, loc=lambda t: (1.5 * away(t), -.1 * away(t), .35 * away(t)))
    for a, m1, c in (((1.78, -.10, .36), (1.34, -.10, .42), (.90, .02, .26)), ((1.80, .05, .08), (1.48, -.06, -.02), (1.142, .05, -.09)), ((1.82, .24, .02), (1.48, .42, -.06), (1.06, .44, -.12))):
        bone(a, m1, .17, .145, K, H)
        bone(m1, c, .145, .13, K, H)
    ball(.34, (1.98, .10, .17), K, H, (1.1, 1, .85))
    bone((2.25, .12, .17), (3.9, .4, .10), .30, .36, C, H)
    three_lights((0, 0, -.1), 2.3, 1.6)
    glow_wall(3.0, .6, 330, (.80, .95, 1))
    area((0, -3.2, -2.2), (0, 0, -.3), 70, (1, .86, .66), 1.2)
    q1, q2, q3 = lambda t: smooth(0, g, t), lambda t: smooth(g - .7, g + .5, t), lambda t: smooth(g + .8, D, t)
    camera(lambda t: vlerp(vlerp(vlerp((-.75, -5.5, 1.25), (-.15, -5.0, .70), q1(t)), (.45, -5.7, .55), q2(t)), (-.10, -4.7, .25), q3(t)),
           lambda t: vlerp(vlerp((0, 0, -.22), (.16, 0, -.22), q2(t)), (0, 0, -.12), q3(t)), 45, 4, lambda t: (0, 0, 0), shake=.004,
           kick=lambda t: .018 * math.exp(-7 * (t - fl)) if t > fl else (.010 * math.exp(-7 * (t - p)) if t > p else 0))

def drawing():
    """Sheet with a line drawing of the lid and jar, no lettering."""
    e = empty((0, 0, 0))
    box((.38, .008, .44), (0, 0, 0), mat("vinyl", (.84, .76, .60), .8), e, .003)
    I = mat("vinyl", (.02, .10, .16), .6)
    y = -.007
    lid = [(-.13, .05), (-.13, .105), (-.07, .11), (-.045, .15), (0, .162), (.045, .15), (.07, .11), (.13, .105), (.13, .05), (-.13, .05)]
    glass = [(-.11, .03), (-.11, .0), (-.14, -.04), (-.14, -.16), (.14, -.16), (.14, -.04), (.11, 0), (.11, .03)]
    for path in (lid, glass):
        for a, b in zip(path, path[1:]):
            bone((a[0], y, a[1]), (b[0], y, b[1]), .0042, .0042, I, e)
    for i in range(7):
        bone((0, y, .19 - i * .055), (0, y, .165 - i * .055), .0025, .0025, I, e)
    for x in (-.165, .165):
        bone((x, y, .05), (x, y, .16), .0025, .0025, I, e)
        for z, s in ((.05, 1), (.16, -1)):
            for sg in (-1, 1):
                bone((x, y, z), (x + sg * .012, y, z + s * .02), .0025, .0025, I, e)
    return e

def shot_story(D, E):
    world((.18, .17, .12), .7, (.32, .30, .22))
    stage((.24, .13, .07), (.50, .54, .34), 2.9)
    checker((.72, .62, .44), (.16, .28, .20))
    for i in range(12):
        box((.05, .012, 1.7), (-1.95 + i * .36, 2.79, 1.85), mat("paint", (.68, .64, .42), .6), None, 0)
    box((5, .05, .9), (0, 2.78, .45), mat("paint", (.74, .64, .45), .5), None, .01)
    box((5, .09, .06), (0, 2.76, .93), mat("wood", OAK, .5), None, .012)
    window(.62, 2.79, 1.72, .85, .85, (1, .76, .44), (.70, .58, .40), (.30, .44, .36), 1.5)
    # enamel range with canning pot
    EN, DK = mat("paint", (.78, .70, .54), .3), DARK()
    sx, sy = -.72, 1.95
    box((.95, .62, .50), (sx, sy, .42), EN, None, .03)
    box((1.02, .68, .05), (sx, sy, .69), DK, None, .012)
    box((.52, .03, .30), (sx - .12, sy - .32, .42), mat("paint", (.20, .36, .28), .35), None, .02)
    bone((sx - .32, sy - .37, .54), (sx + .08, sy - .37, .54), .013, .013, BRASS())
    for i in range(4):
        cyl(.030, .03, (sx + .30, sy - .325, .28 + i * .09), BRASS(), None, (math.pi / 2, 0, 0), 18)
    for x in (-.40, .40):
        for y in (-.24, .24):
            lathe([(.02, 0), (.05, .03), (.03, .17)], DK, None, (sx + x, sy + y, 0), n=16)
    cyl(.07, 2.4, (sx - .32, sy + .18, 1.9), DK, n=24)
    for z in (1.1, 1.7, 2.3):
        hoop(.073, .012, BRASS(), None, (sx - .32, sy + .18, z))
    pot = mat("paint", (.05, .22, .32), .25)
    px, py = sx + .10, sy - .02
    lathe([(.001, 0), (.25, 0), (.27, .03), (.27, .36), (.285, .38), (.26, .38), (.25, .34), (.001, .34)], pot, None, (px, py, .715), n=48)
    hoop(.275, .012, mat("paint", (.80, .72, .56), .3), None, (px, py, 1.09))
    for sg in (-1, 1):
        tube([(px + sg * .26, py - .05, .98), (px + sg * .34, py - .05, 1.0), (px + sg * .34, py + .05, 1.0), (px + sg * .26, py + .05, .98)], .013, DK)
    pl = empty((px, py, 1.10))
    lathe([(.001, 0), (.285, 0), (.27, .03), (.12, .08), (.001, .09)], pot, pl, n=40)
    ball(.032, (0, 0, .11), BRASS(), pl, n=14)
    bake(pl, loc=lambda t: (px, py, 1.10 + .022 * abs(math.sin(t * 17)) * (.5 + .5 * math.sin(t * 3))), rot=lambda t: (.05 * math.sin(t * 19), .05 * math.sin(t * 15), 0))
    plume((px + .05, py - .10, 1.16), .36, .95, 16, lambda t: .9, "steam", .55, 3)
    shelf(.62, 2.62, 1.08, 1.0, .30, 3)
    # table, jar, board
    table(-.95, 1.05, -.42, .24, (.46, .24, .10), (.55, .42, .26))
    J = (-.24, -.06, CT)
    box((.44, .40, .010), (-.24, -.06, CT + .003), mat("vinyl", (.20, .36, .28), .9), None, .003)
    j = jar(add(J, (0, 0, .008)))
    dp = E["dip"]
    bake(j["btn"], loc=lambda t: (0, 0, lerp(BH, BL, smooth(dp - .06, dp + .10, t)) + .008 * math.sin(t * 24) * smooth(dp - .8, dp - .1, t) * (1 - smooth(dp - .1, dp, t)) + ring(t - dp - .10, .03, 5, 6)))
    bgjar((-.72, .04, CT), .34, (.70, .36, .05))
    plume(add(J, (0, 0, .46)), .12, .28, 6, lambda t: .5 * (1 - smooth(2.6, 3.4, t)), "steam", .6, 9)
    bx, by, bz = .55, .06, CT + .27
    WD = mat("wood", WALNUT, .5)
    box((.46, .025, .50), (bx, by, bz), WD, None, .008, (-.12, 0, 0))
    box((.50, .07, .025), (bx, by - .01, CT + .025), WD, None, .006)
    bone((bx, by + .05, bz + .20), (bx, by + .15, CT + .012), .012, .012, WD)
    n0 = E["file"]
    base = (.14, .52, 0)
    coat, skin = (.10, .24, .36), (.84, .56, .40)
    f = person(base, coat=coat, skin=skin, hair=(.12, .06, .025), pants=(.10, .07, .05), shirt=(.82, .76, .62), beard=True)
    S = drawing()
    place = lambda t: smooth(n0 - .55, n0, t)
    rest = (bx, by - .022, bz + .005)
    pp = lambda t: add(vlerp((.50, .15, 1.16 + .015 * math.sin(t * 4)), rest, place(t)), (0, -.10 * math.sin(math.pi * place(t)), 0))
    bake(S, loc=pp, rot=lambda t: (-.12 * place(t), .10 * (1 - place(t)) * math.sin(t * 3), .15 * (1 - place(t))))
    rest_r = smooth
    arm(f, "R", base, lambda t: vlerp(add(pp(t), (-.08, .055, .20)), (.36, .20, .78), rest_r(n0 + .5, n0 + 1.0, t)), coat, skin)
    pt = lambda t: smooth(.25, .70, t)
    lh = lambda t: vlerp((-.16, .30, .68), (-.13, .20, 1.02 + .02 * math.sin(t * 7)), pt(t))
    arm(f, "L", base, lh, coat, skin)
    limb(lh, lambda t: add(lh(t), (-.045, -.085, -.035)), .030, .022, mat("vinyl", skin, .42))
    nod = lambda t: .16 * abs(math.sin((t - dp - .25) * 7)) if t > dp + .25 else 0.
    look = lambda t: smooth(n0 - .7, n0 - .3, t) * (1 - smooth(dp - .65, dp - .35, t)) + smooth(dp + .25, dp + .55, t)
    bake(f.head, rot=lambda t: (.14 + nod(t), 0, lerp(-.38, .42, look(t))))
    f.brow(lambda t: (.035 * smooth(dp, dp + .15, t) + .012 * math.sin(t * 3), 0))
    f.blink([.9, 2.1, dp + .5])
    three_lights((.05, 0, .9), 1.5)
    glow_wall(2.7, 1.3, 150)
    dust((0, .6, 1.2), (1, .6, .6), 20, size=.005)
    q = lambda t: smooth(n0 - .1, dp + .1, t)
    camera(lambda t: vlerp(vlerp((.60, -3.25, 1.75), (.25, -2.85, 1.55), smooth(0, n0 + .6, t)), (-.16 + .04 * (t - dp), -1.72, 1.30), q(t)),
           lambda t: vlerp((.02, .20, .83), (.0, .0, .865), q(t)), 45, 6, lambda t: vlerp((.05, .25, 1.0), (-.18, 0, .93), q(t)), shake=.0025)

def shot_limit(D, E):
    limit_room()
    db, sp, ts = E["doubt"], E["spurt"], E["toss"]
    z0 = CT + .013
    t1, t2 = ts + .32, ts + .54                                   # released above the bin, landed
    def jp(t):
        u = smooth(ts - .02, t1 - .02, t)
        fall = clamp((t - t1) / (t2 - t1)) ** 2
        return (.55 * u, -.04 * u, lerp(lerp(z0, .62, smooth(0, .50, u)), .04, fall))
    j = jar_clear((0, 0, z0), label=True)
    R = j["root"]
    bake(R, loc=jp)
    # jam filled up into the neck, so that the surface lies just under the rim
    lathe([(.001, .83), (.335, .83), (.342, .845), (.342, .872), (.326, .882), (.001, .882)], mat("vinyl", (.16, .016, .18), .22), R, n=48)
    spots = ((.0, .03, .175), (-.232, -.105, .050), (.205, -.195, .036))
    tones = [mat("vinyl", c, .25) for c in ((.20, .022, .225), (.27, .035, .29), (.24, .03, .26))]
    for i in range(44):
        a, q = i * 2.4, .0445 * math.sqrt(i + .5)
        x, y = q * math.cos(a), q * math.sin(a)
        if all(math.sqrt((x - sx) ** 2 + (y - sy) ** 2) > sr * 1.12 + .030 for sx, sy, sr in spots):
            ball(.038, (x, y, .880), tones[i % 3], R, (1, 1, .55), n=16)
    # the mold: one big colony in the middle of the mouth, two young ones beside it
    for i, (x, y, r) in enumerate(spots):
        mo = fuzzy_mold(R, (x, y, .880), r, 3 + i)
        bake(mo, scale=lambda t: (lerp(.96, 1.04, smooth(sp, ts - .4, t)),) * 3)
    # lid and hand: two twists, the left edge is lifted and stays tilted on the rim while the jam spurts,
    # then the lid goes away to the right; it is back on before the toss
    TILT, TP = .38, (.07, 0, 1.155)
    gone = sp + .42
    out = lambda t: smooth(gone, gone + .26, t) * (1 - smooth(ts - .40, ts - .08, t))
    lifted = lambda t: smooth(sp - .10, sp + .05, t) if t < gone + .30 else 0.
    th = lambda t: TILT * lifted(t) * (1 - out(t))
    crack = lambda t: smooth(db + .30, sp - .05, t) * (1 - smooth(ts - .14, ts - .02, t))
    ang = lambda t: .42 * smooth(.34, db + .05, t) + .36 * smooth(db + .22, sp - .10, t) - .60 * smooth(ts - .30, ts - .02, t)
    def lp(t):
        o = out(t)
        seat = vlerp((0, 0, LZ + .07 * crack(t)), TP, lifted(t))
        p = vlerp(seat, (1.28, .08, LZ + .19), o)
        return add(p, (0, 0, .20 * max(0., math.sin(math.pi * o)) ** .6))
    bake(j["lid"], loc=lp, rot=lambda t: tilt_euler(ang(t), th(t)))
    # the button: pulled flat and sunk below the brass face, it jumps up when the seal breaks
    up = lambda t: smooth(sp - .14, sp - .05, t)
    bake(j["btn"], loc=lambda t: (0, 0, lerp(-.040, BH, up(t)) + ring(t - sp + .05, .025, 5, 6)),
         scale=lambda t: (1, 1, lerp(.35, 1, up(t))))
    shift = lambda t: .22 * smooth(ts - .05, t1, t)
    base = (.27, .56, 0)
    def hp(t):
        a = 1 - smooth(0, .34, t)
        rise = smooth(t1, t2, t)
        return add(lp(t), (.45 * a + .10 * rise, 0, .30 * a + (.62 - jp(t)[2]) / JS * smooth(t1 - .01, t1 + .01, t) + .35 * rise))
    WR = (1.14, .10, .13)                                          # wrist of grip(), kept on the sleeve while the hand tilts
    def hq(t):
        w = rz(WR, ang(t))
        v = tilt_y(w, th(t))
        return add(hp(t), (v[0] - w[0], v[1] - w[1], v[2] - w[2]))
    zero = lambda t: 0.
    G, cuff = grip(R, hq, ang, zero, zero, lambda t: ((base[0] + .225 + shift(t) - jp(t)[0]) / JS, (base[1] - jp(t)[1]) / JS, (.9 - jp(t)[2]) / JS))
    bake(G, loc=hp, rot=lambda t: tilt_euler(ang(t), th(t)))
    # the spurt: one connected arc from the jam, through the gap, over the rim and down onto the tray
    JUICE = mat("vinyl", (.27, .035, .30), .14)
    DA = 3.75
    ca, sa = math.cos(DA), math.sin(DA)
    r0, h0, r1, h1, peak, gr = .140, .914, .255, CT + .016, .968, 6.
    vz = math.sqrt(2 * gr * (peak - h0))
    fly = vz / gr + math.sqrt(2 * (peak - h1) / gr)
    path = [(.085 * ca, .085 * sa, .850), (.105 * ca, .105 * sa, .888), (.124 * ca, .124 * sa, .906)]
    for i in range(27):
        x = fly * i / 26
        q = lerp(r0, r1, i / 26)
        path.append((q * ca, q * sa, h0 + vz * x - gr / 2 * x * x))
    n = len(path) - 1
    radii = [.012 + .004 * math.sin(math.pi * i / n) for i in range(n + 1)]
    s0, run = sp - .06, .20
    liquid(path, radii, JUICE, lambda u: s0 + run * u, lambda u: gone - .02 + run * u)
    def front(t):
        v = clamp((t - s0) / run) * n
        i = min(n - 1, int(v))
        return vlerp(path[i], path[i + 1], v - i)
    head = ball(.021, path[0], JUICE, None, n=20)
    bake(head, loc=front, scale=lambda t: (max(.001, clamp((t - s0) / .05) * (1 - clamp((t - s0 - run) / .04))),) * 3)
    # flat puddle where the arc lands
    pud = empty((r1 * ca, r1 * sa, CT + .0125))
    for x, y, pr in ((0, 0, .032), (.014, -.018, .022), (-.006, .020, .021), (.018, .008, .020)):
        ball(pr, (x, y, 0), JUICE, pud, (1, 1, .16), n=28)
    def spread(t):
        k = max(.001, smooth(s0 + run - .02, gone + run, t))
        return (k, k, max(.001, min(1, k * 3)))
    bake(pud, scale=spread)
    # a thread of juice clinging to the outside of the glass, from the rim downwards
    prof = [(.372, 1.012), (.392, .985), (.394, .90), (.415, .865), (.445, .815), (.468, .75), (.470, .66), (.470, .56), (.470, .46), (.470, .37)]
    c2, s2 = math.cos(3.45), math.sin(3.45)
    liquid([(q * c2, q * s2, z) for q, z in prof], [.018] * 9 + [.027], JUICE, lambda u: sp + .08 + 1.0 * u, lambda u: 99., R, 0.)
    # figure: stays out of the macro view, then wrinkles the nose and fans the smell away
    f = person(base, **HERO)
    f.arm["R"].scale = (.001, .001, .001)
    bake(f.root, loc=lambda t: (base[0] + shift(t), base[1], 0))
    yuck = lambda t: smooth(ts - .62, ts - .36, t)
    fan = lambda t: yuck(t) * (1 - smooth(ts + .10, ts + .42, t))
    arm(f, "L", base, lambda t: vlerp((-.27 + shift(t), .14, CT + .066), (.02 + shift(t) + .05 * math.sin(t * 20), .22, 1.08), fan(t)), shift=shift)
    bake(f.head, loc=lambda t: (0, .05 * yuck(t), .54),
         rot=lambda t: (.12 - .10 * yuck(t), .10 * yuck(t), -.20 + .15 * math.sin(t * 15) * fan(t) + .40 * smooth(ts + .05, ts + .35, t)))
    f.brow(lambda t: (-.030 * yuck(t), -.10 * (1 - yuck(t)) + .38 * yuck(t)))
    f.blink([.5, 1.9], wide=lambda t: 1 - .42 * yuck(t) * (1 - smooth(ts + .2, ts + .5, t)))
    bake(f.mouth, scale=lambda t: (lerp(1.2, 1.7, yuck(t)), .4, lerp(.35, .20, yuck(t))), rot=lambda t: (0, .28 * yuck(t), 0))
    lid = waste_bin((.55, -.04, 0))
    bake(lid, rot=lambda t: (lerp(-1.85, 0, smooth(t2 + .03, t2 + .24, t) ** 1.5) - abs(ring(t - t2 - .24, .12, 4, 8)), 0, 0))
    # light: a low lamp from the left grazes the fuzz and models the mound
    three_lights((.1, 0, .9), .95)
    glow_wall(2.7, 1.0, 100, (.86, .94, 1))
    area((-.62, -.18, 1.36), (0, 0, .86), 9, (1, .88, .70), .25)
    # camera: low over the lid so the sunk button is obvious, a little back for the arc,
    # steep down into the mouth when the lid leaves, wide for the bin
    q1 = lambda t: smooth(.95, sp - .04, t)
    q2 = lambda t: smooth(gone - .04, gone + .32, t)
    q3 = lambda t: smooth(ts - .46, ts + .04, t)
    def cam(t):
        p = vlerp((-.10 + .05 * t, -.81 + .03 * t, 1.30), (-.21 + .05 * (t - sp), -1.04, 1.36), q1(t))
        p = vlerp(p, vlerp((-.03, -.53, 1.65), (.025, -.465, 1.61), smooth(gone, ts - .3, t)), q2(t))
        return vlerp(p, (.20 + .06 * (t - ts), -2.25, 1.50), q3(t))
    def tgt(t):
        p = vlerp((.005, 0, .862), (-.05, -.02, .80), q1(t))
        p = vlerp(p, (0, -.025, .872), q2(t))
        return vlerp(p, (.34, 0, .74), q3(t))
    def foc(t):
        p = vlerp((0, -.06, .905), (-.12, -.09, .90), q1(t))
        p = vlerp(p, (0, 0, .875), q2(t))
        return vlerp(p, (.42, .1, .9), q3(t))
    camera(cam, tgt, 45, 9, foc, shake=.0014, kick=lambda t: .003 * math.exp(-9 * (t - sp)) if t > sp else 0)

def shot_close(D, E):
    ls, ha = E["listen"], E["halt"]
    ang = lambda t: .48 * smooth(-.15, ls, t) + .05 * math.sin(t * 9) * smooth(ls, ls + .2, t) * (1 - smooth(ha, ha + .2, t)) - .58 * smooth(D - 1.15, D - .04, t)
    b = lambda t: BH + ring(t - .35, .03, 4, 3) + ring(t - D + 1.5, .025, 3.5, 3) * (1 - smooth(D - .4, D - .05, t))
    zero = lambda t: 0.
    down = lambda t: smooth(ha + .50, ha + 1.05, t)
    stop = (.72, .0, 1.09)
    def held(t):
        p = vlerp((.88, .06, .76), stop, smooth(.10, ha, t) ** .8)
        p = add(p, (0, 0, .010 * math.sin(t * 30) * math.exp(-5 * (t - ha)) if t > ha else 0))
        return vlerp(p, (.74, .0, CT + .016), down(t))
    def rest(t):
        p = add(held(t), (.02 * down(t), .012 * down(t), .052 * down(t)))
        return vlerp(p, (.86, .13, CT + .066), smooth(ha + 1.10, ha + 1.5, t))
    turn = lambda t: (0, lerp(.25, .0, down(t)), math.pi - .25 * (1 - down(t)))
    j, f = bench_scene(ang, b, zero, zero, held, rest, turn)
    hear = lambda t: smooth(ls - .25, ls + .15, t) * (1 - smooth(ha + .05, ha + .40, t))
    bake(f.head, loc=lambda t: (-.07 * hear(t), -.05 * hear(t), .54 - .02 * hear(t)),
         rot=lambda t: (.12 + .05 * math.sin(t * 2.5), -.42 * hear(t), -.28 * (1 - hear(t)) + .35 * hear(t) + .13 * math.sin(t * 12) * smooth(ha + .4, ha + .6, t) * (1 - smooth(ha + 1.2, ha + 1.4, t))))
    f.brow(lambda t: (.018 + .035 * smooth(ha - .05, ha + .10, t), -.10 - .18 * smooth(ha, ha + .3, t)))
    f.blink([.35, ls + .25, ha + .75], wide=lambda t: 1 + .22 * smooth(ha - .05, ha + .08, t))
    bake(f.mouth, scale=lambda t: (1.2 - .35 * smooth(ha, ha + .1, t), .4, .35 + .55 * smooth(ha, ha + .1, t)))
    dust((.2, -.1, 1.0), (.6, .4, .4), 20, col=(1, .8, .55), size=.0028, rise=.02)
    q = lambda t: smooth(ha + .35, D - 1 / 24, t)
    camera(lambda t: vlerp(vlerp((.66, -2.45, 1.34), (.34, -2.12, 1.24), smooth(-.4, ha + 1.2, t)), HOOK_C, q(t)),
           lambda t: vlerp((.34, .05, .91), HOOK_T, q(t)), 45, 9, lambda t: vlerp((.35, .12, 1.05), (0, -.07, .91), q(t)), shake=.0012)

def jar_clear(loc=(0, 0, 0), s=JS, label=True, parent=None, seed=4):
    """Same jar, lid and button as jar(), with clear glass and saturated purple jam with soft fruit lumps. Jam surface at z=.82."""
    rnd = random.Random(seed)
    r = empty(loc, parent)
    r.scale = (s, s, s)
    G = glassy((.72, .90, .96), .07)
    lathe([(.001, 0), (.40, 0), (.45, .04), (.46, .12), (.46, .74), (.43, .82), (.385, .88), (.375, .90), (.375, 1.0), (.345, 1.0), (.345, .84), (.34, .81), (.001, .80)], G, r, n=56)
    hoop(.36, .014, glassy((.80, .95, .98), .45), r, (0, 0, 1.0))
    hoop(.44, .012, glassy((.80, .95, .98), .30), r, (0, 0, .03))
    for a, z0, z1 in ((-2.66, .20, .72), (-.52, .42, .70)):
        tube([(.456 * math.cos(a), .456 * math.sin(a), lerp(z0, z1, i / 4)) for i in range(5)], .011, glassy((1, 1, 1), .40), r, 8)
    lathe([(.001, .055), (.38, .055), (.418, .11), (.418, .72), (.408, .79), (.385, .815), (.001, .82)], mat("vinyl", (.16, .016, .18), .22), r, n=48)
    hoop(.392, .012, mat("vinyl", (.34, .05, .36), .2), r, (0, 0, .808))
    # fruit lumps: close to the colour of the jam, never dark spots
    tones = [mat("vinyl", c, .25) for c in ((.24, .030, .26), (.29, .045, .32), (.20, .022, .225))]
    for i in range(46):
        a, z, br = i * 2.4, rnd.uniform(.13, .71), rnd.uniform(.036, .050)
        q = .427 - br
        ball(br, (q * math.cos(a), q * math.sin(a), z), tones[i % 3], r, n=16)
    for i in range(20):
        a, q = i * 2.4, .070 * math.sqrt(i)
        ball(.05, (q * math.cos(a), q * math.sin(a), .815), tones[i % 3], r, (1, 1, .55), n=14)
    if label:
        P = mat("vinyl", (.80, .70, .52), .7)
        cutaway([(.466, .22), (.466, .56)], P, r, (0, 0, 0), (0, 0, math.pi), .008, 250, 30, P)
        berry = mat("vinyl", (.24, .05, .26), .25)
        for x, z in ((-.05, .36), (.05, .36), (0, .43)):
            ball(.052, (x, -.462, z), berry, r, (1, .3, 1), n=14)
        ball(.05, (.06, -.462, .485), mat("vinyl", (.06, .22, .10), .5), r, (1.3, .25, .5), (0, -.5, 0), 14)
    L = empty((0, 0, LZ), r)
    M = BRASS()
    lathe([(.001, -.075), (.205, -.075), (.205, -.03), (.39, -.03), (.39, -.14), (.42, -.14), (.43, -.12), (.43, -.015), (.41, .01), (.385, .018), (.36, .008), (.30, .006), (.285, -.008), (.20, -.008), (.19, -.02), (.19, -.06), (.001, -.06)], M, L, n=64, sharp=True)
    for i in range(44):
        a = 6.28319 * i / 44
        box((.014, .022, .088), (.431 * math.cos(a), .431 * math.sin(a), -.068), M, L, .005, (0, 0, a))
    hoop(.42, .012, M, L, (0, 0, -.137))
    hoop(.198, .013, STEEL(), L, (0, 0, -.004))
    hoop(.335, .007, STEEL(), L, (0, 0, .008))
    B = button(L)
    B.location = (0, 0, BH)
    return dict(root=r, lid=L, btn=B)

def reach(f, k, shoulder, hand, coat=HERO["coat"], skin=SKIN):
    """Like arm(), for a body that leans: both the shoulder(t) and the hand(t) move."""
    f.arm[k].scale = (.001, .001, .001)
    limb(shoulder, hand, .072, .056, mat("vinyl", coat, .5))
    h = ball(.066, hand(0), mat("vinyl", skin, .42), None, n=20)
    bake(h, loc=hand)
    return h

def mold_patch(parent, loc, r, hairs=70, seed=12):
    """Fuzzy cream-grey cushion of mold, grey-green in the middle, lying on the jam. Returns its pivot."""
    rnd = random.Random(seed)
    e = empty(loc, parent)
    cream, grey = mat("vinyl", (.56, .52, .42), .95), mat("vinyl", (.36, .37, .31), .95)
    green, deep = mat("vinyl", (.15, .21, .12), .95), mat("vinyl", (.08, .125, .07), .95)
    ball(r * .92, (0, 0, 0), cream, e, (1.08, .94, .26), n=32)
    for i in range(13):
        a = 6.28319 * i / 13 + rnd.uniform(-.15, .15)
        ball(r * rnd.uniform(.24, .36), (r * .84 * math.cos(a) * 1.08, r * .84 * math.sin(a) * .94, .002), cream if i % 3 else grey, e, (1, 1, .55), n=16)
    ball(r * .66, (r * .04, r * .03, r * .07), grey, e, (1.05, .92, .30), n=28)
    ball(r * .46, (r * .05, r * .04, r * .13), green, e, (1.08, .90, .34), n=26)
    for i in range(9):
        a, q = i * 2.4, r * .13 * math.sqrt(i)
        ball(r * rnd.uniform(.06, .10), (r * .05 + q * math.cos(a), r * .04 + q * math.sin(a), r * .27), deep, e, (1, 1, .6), n=10)
    for i in range(hairs):
        a, u = i * 2.4, math.sqrt((i + .5) / hairs)
        q = r * u
        p = (q * math.cos(a) * 1.08, q * math.sin(a) * .94, r * .24 * (1 - u * u) + .002)
        out = r * (.05 + .20 * u)
        tip = (p[0] + out * math.cos(a) + rnd.uniform(-.006, .006), p[1] + out * math.sin(a) + rnd.uniform(-.006, .006), p[2] + r * rnd.uniform(.12, .20))
        rot, ln = aim(p, tip)
        capsule(.0055, .0035, ln, p, (green if i % 2 else grey) if u < .45 else (grey if i % 4 == 0 else cream), e, rot, 8)
    return e

def fuzzy_mold(parent, loc, r, seed=3):
    """Low soft cushion of mold covered in short woolly fuzz: cream rim, grey belt, grey-green heart. Returns its pivot."""
    rnd = random.Random(seed)
    e = empty(loc, parent)
    cream = mat("concrete", (.56, .51, .39), .95, scale=26.)
    grey = mat("concrete", (.31, .34, .26), .95, scale=26.)
    green = mat("concrete", (.10, .18, .09), .95, scale=26.)
    H = r * .25
    edge = lambda a: 1 + .08 * math.sin(2 * a + 1) + .07 * math.sin(5 * a + seed) + .04 * math.sin(9 * a)
    top = lambda u: H * math.sqrt(max(0., 1 - .9 * u * u))
    # smooth body under the fuzz
    ball(r * .92, (0, 0, 0), cream, e, (1, 1, H / (r * .92)), n=36)
    for i in range(14):
        a = 6.28319 * i / 14
        q = r * .80 * edge(a)
        ball(r * .21, (q * math.cos(a), q * math.sin(a), 0), cream, e, (1, 1, .62), n=16)
    ball(r * .58, (0, 0, H * .30), grey, e, (1, 1, H * .78 / (r * .58)), n=30)
    ball(r * .40, (0, 0, H * .38), green, e, (1, 1, H * .74 / (r * .40)), n=28)
    # fuzz: one fine thread per colour, curling in hundreds of tiny upright loops along a spiral
    gap = max(r * .075, .011)
    def fuzz(u0, u1, m, high):
        length = math.pi * r * r * (u1 * u1 - u0 * u0) / gap
        loops = max(8, int(length / (gap * .75)))
        jit = [(rnd.uniform(.6, 1.35), rnd.uniform(-.7, .7), rnd.uniform(-.5, .5)) for _ in range(loops + 1)]
        pts = []
        for i in range(loops * 9):
            size, side, slip = jit[i // 9]
            u = math.sqrt(lerp(u0 * u0, u1 * u1, i / (loops * 9)))
            a = 6.28319 * u * r / gap
            ph = 6.28319 * i / 9
            up = (.5 + .5 * math.sin(ph)) * high * size
            q = r * u * edge(a) + gap * side + up * .8 * u * u
            w = gap * (.75 * size * math.cos(ph) + slip)
            pts.append((q * math.cos(a) - w * math.sin(a), q * math.sin(a) + w * math.cos(a), top(u) + up))
        rope([pts], m, .0062, e, strands=1, sides=5)
    tall = max(.010, r * .10)
    fuzz(.56, 1.0, cream, tall)
    fuzz(.36, .62, grey, tall)
    fuzz(.02, .42, green, tall * .85)
    return e

def limit_room():
    """Blue kitchen with window, herb pots, island and a round enamel tray."""
    world((.18, .26, .34), .65, (.34, .46, .60))
    stage((.34, .19, .09), (.36, .52, .64), 2.9)
    window(.15, 2.79, 1.35, 1.9, 1.25, SKY, (.82, .76, .64), (.80, .72, .54), 1.3)
    for x in (-.62, .05, .72):
        lathe([(.001, 0), (.08, 0), (.11, .16), (.12, .17), (.001, .17)], mat("vinyl", (.62, .34, .16), .7), None, (x, 2.62, .72), n=24)
        for i in range(6):
            a = i * 1.05
            bone((x, 2.62, .88), (x + .12 * math.cos(a), 2.60 + .08 * math.sin(a), 1.10), .010, .022, mat("vinyl", (.08, .30, .11), .6))
    for i in range(12):
        box((.34, .03, .60), (-2.0 + i * .36, 2.78, .30), mat("paint", (.72, .66, .52), .5), None, .012)
    table(-1.3, .27, -.42, .20, (.52, .30, .13), (.20, .40, .48))
    bgjar((-.62, .05, CT), .34, (.78, .62, .30))
    # enamel tray, cream with a blue rim
    tx, ty = -.03, -.08
    lathe([(.001, 0), (.235, 0), (.262, .018), (.265, .024), (.256, .024), (.232, .012), (.001, .012)], mat("paint", (.70, .64, .50), .35), None, (tx, ty, CT), n=60)
    hoop(.261, .0045, mat("paint", (.05, .20, .36), .3), None, (tx, ty, CT + .023), 56)
    # fresh berries beside the jar
    for x, y, r in ((.08, -.275, .021), (.125, -.262, .019), (.105, -.235, .018), (.045, -.285, .017)):
        ball(r, (x, y, CT + .011 + r), mat("vinyl", (.10, .05, .24), .3), None, n=18)
        hoop(r * .36, r * .14, mat("vinyl", (.05, .02, .12), .5), None, (x, y, CT + .011 + r * 1.93), 10)

def jam_berry(parent, loc, r, depth=.35):
    """One whole berry with its leaf, flat against the jam. r = overall radius. Returns its pivot."""
    e = empty(loc, parent)
    light, mid = mat("vinyl", (.36, .07, .39), .2), mat("vinyl", (.30, .045, .33), .2)
    for i in range(6):
        a = 6.28319 * i / 6 + .3
        ball(r * .36, (r * .42 * math.cos(a), 0, r * .42 * math.sin(a) - r * .12), light if i % 2 else mid, e, (1, depth, 1), n=18)
    ball(r * .38, (0, -r * .05, -r * .12), light, e, (1, depth, 1), n=18)
    leaf = mat("vinyl", (.07, .30, .11), .45)
    for x, tilt in ((-.26, .55), (.28, -.55)):
        ball(r * .30, (r * x, -r * .05, r * .66), leaf, e, (1.15, depth * .7, .55), (0, tilt, 0), n=16)
    return e

def tilt_y(p, th):
    """Point p turned about the Y axis: a positive angle raises the left side."""
    return (p[0] * math.cos(th) + p[2] * math.sin(th), p[1], -p[0] * math.sin(th) + p[2] * math.cos(th))

def tilt_euler(a, th):
    """Euler angles of a lid twisted by a around its own axis, then tilted by th about the world Y axis."""
    return (math.atan2(math.sin(th) * math.sin(a), math.cos(th)),
            math.asin(clamp(math.sin(th) * math.cos(a), -1, 1)),
            math.atan2(math.sin(a), math.cos(th) * math.cos(a)))

def liquid(pts, radii, m, on, off, parent=None, wave=.14):
    """Connected stream through pts. on(u) / off(u): time at which the front / the tail passes the fraction u of the path."""
    n = len(pts) - 1
    for i in range(n):
        o = bone(pts[i], pts[i + 1], radii[i], radii[i + 1], m, parent)
        def sc(t, i=i):
            k = clamp((t - on(i / n)) / .04) * (1 - clamp((t - off(i / n)) / .05))
            w = max(.001, k * (1 + wave * math.sin(i * .8 - t * 30)))
            return (w, w, max(.001, min(1, k * 4)))
        bake(o, scale=sc)
