"""Scenes of space-heater-tip-over-switch, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
OAT, OAT2 = (.74, .60, .40), (.62, .48, .30)
PV = .85                                   # macro base: outer edge of the right foot
FOOT = .31                                 # figure-scale heater: outer edge of the feet
GLX, GLY, GLZ = .345, -.10, .125           # cord gland on the small heater
HCAM, HTGT = (.30, -1.13, .13), (.16, -.12, .135)   # first frame of the hook = last frame of the film

CRM = lambda: mat("paint", (.80, .68, .50), .35)
TEAL = lambda: mat("paint", (.02, .17, .19), .38)
RUB = lambda: mat("vinyl", (.022, .022, .026), .6)
CERA = lambda: mat("vinyl", (.82, .78, .70), .35)
CLOTH = lambda: mat("vinyl", (.70, .56, .34), .75)
COPPER = lambda: mat("metal", (.86, .47, .20), .22)

# --- shared helpers ----------------------------------------------------------
def coil(parent, loc, rot, r, h, turns, wire, g):
    """Heating coil whose glow follows g(t): one spring per brightness level."""
    top = 7
    lev = lambda t: int(round(clamp(g(t)) * top))
    used = sorted({lev(i / 24) for i in range(-1, 200)})
    for q in used:
        u = q / top
        m = mat("metal", (.20, .19, .18), .5) if q == 0 else mat("emit", vlerp((.34, .12, .025), (1, .45, .10), u), emit=.4 + 4.6 * u ** 1.5)
        o = spring(r, h, turns, m, wire, parent, loc, rot)
        if len(used) > 1:
            bake(o, scale=lambda t, q=q: (1, 1, 1) if lev(t) == q else (.001, .001, .001))

def arch(w, h, r, th):
    """Outline of an upside-down U with rounded shoulders, standing on z=0."""
    a, ri, n = w / 2, max(.008, r - th), 8
    q = [math.pi / 2 * i / n for i in range(n + 1)]
    out = [(a, 0)] + [(a - r + r * math.cos(x), h - r + r * math.sin(x)) for x in q]
    out += [(-a + r - r * math.sin(x), h - r + r * math.cos(x)) for x in q] + [(-a, 0)]
    inn = [(-a + th, 0)] + [(-a + r - ri * math.cos(x), h - r + ri * math.sin(x)) for x in q]
    inn += [(a - r + ri * math.sin(x), h - r + ri * math.cos(x)) for x in q] + [(a - th, 0)]
    return out + inn

def course(pts, n=64, soft=5):
    """Evenly resampled, softened polyline: every cord state has the same number of points."""
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total, out = sum(seg), []
    for i in range(n):
        s, j = total * i / (n - 1), 0
        for l in seg[:-1]:
            if s > l:
                s, j = s - l, j + 1
            else:
                break
        out.append(vlerp(pts[j], pts[j + 1], clamp(s / max(seg[j], 1e-6))))
    for k in range(soft):
        out = [out[0]] + [tuple((a + 2 * b + c) / 4 for a, b, c in zip(out[i - 1], out[i], out[i + 1])) for i in range(1, n - 1)] + [out[-1]]
    return out

def cord(states, s):
    """Braided cord moving through its states; s(t) is the (fractional) state index."""
    o = rope(states, CLOTH(), .015, strands=3, sides=8)
    bake_keys(o, [lambda t, i=i: 1 - abs(s(t) - i) for i in range(1, len(states))])
    return o

def slack(gx, gz):
    """Cord lying in a loose loop on the floor in front of the heater."""
    return course([(gx, GLY, gz), (gx + .05, GLY - .03, max(.05, gz - .05)), (gx + .05, -.24, .02), (gx - .12, -.37, .016), (gx - .02, -.47, .016), (gx + .28, -.40, .016), (gx + .45, -.05, .055), (1.95, .45, .055)])

def taut(gx, gz):
    return course([(gx, GLY, gz), (.60, .24, .14), (.87, .60, .14)])

def tuft(x, y, z, h, r, m, parent=None, lean=(0, 0, 0)):
    return lathe([(r * .7, 0), (r * .92, h * .45), (r, h * .78), (r * .72, h * .94), (.001, h)], m, parent, (x, y, z), lean, n=10)

def planks(w, y0, y1, z=0., dy=.42, col=(.30, .16, .07)):
    for i in range(int((y1 - y0) / dy) + 1):
        k = (1, .82, 1.15)[i % 3]
        box((w, dy - .012, .08), (0, y0 + (i + .5) * dy, z - .04), mat("wood", tuple(c * k for c in col), .5, scale=3), None, .006)
    box((w, y1 - y0 + 1, .1), (0, (y0 + y1) / 2, z - .13), mat("wood", (.08, .04, .02), .6), None, 0)

# --- the modern heater, figure scale -----------------------------------------
def heater(parent, g, ext=None):
    """Cream heater on a teal base, 0.95 tall. Front faces -Y, pin under the right half."""
    r = empty((0, 0, 0), parent)
    C, T, S, B = CRM(), TEAL(), STEEL(), BRASS()
    # base
    box((.66, .40, .10), (0, 0, .125), T, r, .03)
    box((.668, .408, .012), (0, 0, .163), B, r, .004)
    box((.58, .33, .012), (0, 0, .071), DARK(), r, .004)
    for x in (-.27, .27):
        for y in (-.14, .14):
            lathe([(.036, 0), (.042, .01), (.040, .05), (.030, .078)], RUB(), r, (x, y, 0), n=28)
        disc(.014, .012, B, r, (x * 1.08, -.203, .125), 20)
        box((.020, .006, .004), (x * 1.08, -.211, .125), DARK(), r, 0)
    for i in range(6):
        prism(rrect(.014, .046, .006, 4), .010, DARK(), r, (-.16 + i * .030, -.199, .122), bevel=.002)
    lathe([(.040, .052), (.054, .054), (.056, .070), (.040, .076)], B, r, (.12, -.14, 0), n=32)
    p = empty((.12, -.14, 0), r)
    lathe([(.001, 0), (.022, .002), (.033, .010), (.036, .024), (.036, .20)], SAFE(), p, n=36)
    if ext:
        bake(p, loc=lambda t: (.12, -.14, -ext(t)))
    # body
    plate(rrect(.60, .625, .09), rrect(.47, .44, .05), .26, C, r, (0, 0, .487), .012)
    plate(rrect(.49, .46, .055), rrect(.465, .435, .05), .02, B, r, (0, -.128, .487), .004)
    box((.50, .012, .50), (0, .115, .487), S, r, 0)
    for z in (.345, .487, .629):
        cutaway([(.062, 0), (.062, .46)], B, r, (-.23, .035, z), (0, math.pi / 2, 0), .006, 180, 18)
        cyl(.013, .46, (0, .0, z), CERA(), r, (0, math.pi / 2, 0), 14)
        coil(r, (-.205, 0, z), (0, math.pi / 2, 0), .027, .41, 13, .0065, g)
        for x in (-.222, .222):
            cyl(.030, .022, (x, 0, z), CERA(), r, (0, math.pi / 2, 0), 18)
    for i in range(9):
        x = -.20 + i * .05
        tube([(x, -.128, .275), (x, -.160, .305), (x, -.160, .668), (x, -.128, .70)], .0055, S, r, 8)
    for z in (.40, .575):
        tube([(-.235, -.128, z), (-.21, -.166, z), (.21, -.166, z), (.235, -.128, z)], .006, S, r, 8)
    # knobs, screws, handle, cord gland
    for x in (.17, .235):
        cyl(.024, .022, (x, -.140, .222), B, r, (math.pi / 2, 0, 0), 24)
        box((.005, .008, .030), (x, -.154, .222), DARK(), r, 0)
    for x in (-.265, .265):
        disc(.011, .01, B, r, (x, -.132, .745), 16)
    for x in (-.15, .15):
        lathe([(.022, .79), (.020, .81), (.012, .83)], B, r, (x, 0, 0), n=18)
    tube([(-.15, 0, .82), (-.15, 0, .885), (-.10, 0, .90), (.10, 0, .90), (.15, 0, .885), (.15, 0, .82)], .012, S, r, 12)
    cyl(.021, .18, (0, 0, .90), mat("wood", (.34, .17, .07), .45), r, (0, math.pi / 2, 0), 20)
    for i in range(5):
        box((.34, .012, .006), (0, -.08 + i * .04, .801), DARK(), r, 0)
    cyl(.024, .035, (.335, GLY, GLZ), B, r, (0, math.pi / 2, 0), 20)
    l = point((0, -.24, .47), 0, (1, .50, .16), .12, r)
    bake_energy(l, lambda t: 7 * clamp(g(t)) * (1 + .05 * math.sin(t * 9)))
    return r

# --- the living room of hook, fall and close -----------------------------------
def room():
    world((.10, .16, .18), .75, (.32, .36, .38))
    rnd = random.Random(4)
    tones = [mat("concrete", c, .55, scale=5) for c in ((.46, .44, .40), (.40, .39, .37), (.52, .48, .42))]
    box((9, 9, .1), (0, 0, -.065), mat("concrete", (.22, .21, .20), .8), None, 0)
    for i in range(12):
        for j in range(13):
            box((.392, .392, .04), (-2.1 + i * .40, -2.3 + j * .40, -.02), rnd.choice(tones), None, .008)
    # wall: petrol wainscot below, cream above
    W = mat("paint", (.03, .19, .22), .5)
    box((9, .1, 1.1), (0, 2.75, .55), W, None, 0)
    for i in range(15):
        box((.035, .03, .92), (-2.8 + i * .4, 2.69, .58), mat("paint", (.025, .14, .165), .5), None, .008)
    box((9, .07, .14), (0, 2.68, .07), CRM(), None, .012)
    box((9, .08, .06), (0, 2.68, 1.10), mat("wood", (.34, .17, .07), .5), None, .012)
    box((9, .1, 3.2), (0, 2.76, 2.70), mat("concrete", (.66, .52, .35), .85, scale=2), None, 0)
    # window with daylight, sill and mustard curtains
    box((1.50, .03, 1.15), (.45, 2.69, 1.95), mat("emit", (.30, .56, .85), emit=1.25), None, 0)
    for x in (-.32, .45, 1.22):
        box((.07, .08, 1.25), (x, 2.66, 1.95), CRM(), None, .012)
    for z in (1.34, 1.95, 2.56):
        box((1.62, .08, .07), (.45, 2.66, z), CRM(), None, .012)
    box((1.80, .22, .05), (.45, 2.60, 1.29), mat("wood", (.34, .17, .07), .5), None, .012)
    cyl(.022, 3.2, (.45, 2.52, 2.72), BRASS(), None, (0, math.pi / 2, 0), 16)
    for c in (-.95, 1.85):
        for i in range(7):
            capsule(.055, .065, 2.45, (c - .24 + i * .08, 2.52 + .03 * (i % 2), 2.62), mat("vinyl", (.62, .40, .10), .8), n=12)
    # plush rug on the right
    box((1.75, 1.9, .02), (1.40, .15, .01), mat("vinyl", OAT2, .9), None, .005)
    for j in range(20):
        n, w = 24, 1.74
        poly = [(-w / 2, 0), (w / 2, 0)]
        for i in range(n):
            x, h = w / 2 - w * i / n, rnd.uniform(.036, .048)
            poly += [(x - .004, .020), (x - .016, h * .9), (x - .036, h), (x - .056, h * .9)]
        poly.append((-w / 2, .018))
        prism(poly, .07, mat("vinyl", OAT if j % 2 else OAT2, .9), None, (1.40, -.75 + j * .095, .004), bevel=.004)
    # a plant and a low stool at the back
    lathe([(.14, 0), (.19, .30), (.20, .32), (.17, .32), (.001, .29)], mat("paint", (.75, .55, .30), .5), None, (-1.55, 1.9, 0), n=28)
    for i in range(9):
        a = i * .70
        strap([[(-1.55, 1.9, .28), (-1.55 + .12 * math.cos(a), 1.9 + .12 * math.sin(a), .70), (-1.55 + .38 * math.cos(a), 1.9 + .38 * math.sin(a), .80 + .05 * (i % 3))]], .07, mat("vinyl", (.06, .28, .12), .5), None, .008, (-math.sin(a), math.cos(a), 0))

def roomlight():
    three_lights((.3, -.1, .5), 1.55, 1.3)
    area((.45, 2.35, 2.1), (.4, 0, .3), 60, (.60, .80, 1), 1.3)
    area((0, -3.2, 2.9), (.4, 1.6, 1.0), 120, (1, .88, .72), 2.2)

def socks(f):
    for x in (-.12, .12):
        ball(.126, (x, -.05, .072), mat("vinyl", (.84, .80, .70), .85), f.root, (.88, 1.38, .64), n=22)
        ball(.085, (x, -.155, .066), mat("vinyl", (.05, .30, .34), .85), f.root, (1.02, .92, .78), n=18)
        for z in (.13, .17, .21):
            lathe([(.090, z - .018), (.100, z), (.090, z + .018)], mat("vinyl", (.84, .80, .70), .85), f.root, (x, 0, 0), n=20)

# --- the base opened in section, macro scale ------------------------------------
def mech(b, ext, g, on):
    """Lower part of the heater cut open. ext(t): how far the pin has slid out (0 to .24). Contacts part beyond .10."""
    T, S, B, C = TEAL(), STEEL(), BRASS(), CRM()
    prism(arch(1.84, 1.14, .16, .08), .85, T, b, (0, .075, .28))
    prism(arch(1.835, 1.137, .158, .074), .014, B, b, (0, -.357, .28), bevel=.003)
    box((1.72, .04, 1.04), (0, .48, .84), mat("paint", (.05, .26, .28), .5), b, 0)
    for sg in (-1, 1):
        box((.76, .85, .08), (sg * .52, .075, .32), T, b, .008)
        box((.74, .014, .066), (sg * .52, -.357, .32), B, b, .003)
        for y in (-.10, .34):
            lathe([(.13, 0), (.15, .03), (.145, .20), (.11, .285)], RUB(), b, (sg * .70, y, 0), n=36)
        for z in (.07, .12):
            lathe([(.148, z - .012), (.156, z), (.148, z + .012)], DARK(), b, (sg * .70, -.10, 0), n=36)
        for z in (.62, 1.10):
            disc(.035, .03, B, b, (sg * .50, .455, z), 20)
        box((.045, .5, .90), (sg * .815, .18, .82), DARK(), b, .008)
        # spring bracket
        box((.20, .30, .04), (sg * .17, 0, .88), S, b, .006)
        box((.04, .30, .52), (sg * .27, 0, .62), S, b, .006)
        box((.14, .30, .03), (sg * .34, 0, .375), S, b, .006)
        cyl(.030, .03, (sg * .36, -.09, .405), B, b, n=6)
        # terminal posts
        box((.15, .24, .54), (sg * .62, .02, .63), DARK(), b, .012)
        box((.24, .30, .20 if sg < 0 else .335), (sg * .66, .02, .985 if sg < 0 else 1.045), CERA(), b, .02)
        cyl(.050, .045, (sg * .66, -.02, 1.135 if sg < 0 else 1.264), B, b, n=6)
    box((.28, .30, .08), (0, .35, .32), T, b, .006)
    cutaway([(.145, .22), (.145, .36)], B, b, wall=.035, open_=150, n=36)
    # pin, spring
    p = empty((0, 0, 0), b)
    lathe([(.001, 0), (.055, .004), (.090, .030), (.10, .065), (.10, .60), (.17, .60), (.17, .66), (.055, .66), (.052, 1.06), (.032, 1.095), (.001, 1.095)], SAFE(), p, n=44, sharp=True)
    bake(p, loc=lambda t: (0, 0, -ext(t)))
    s = spring(.118, .44, 5, mat("metal", (.72, .76, .80), .2), .019, b)
    bake(s, loc=lambda t: (0, 0, .67 - ext(t)), scale=lambda t: (1, 1, (.185 + ext(t)) / .44))
    # brass leaf: bowed up, just touching, hanging free
    k1 = lambda t: clamp(ext(t) / .10)
    k2 = lambda t: clamp((ext(t) - .10) / .06)
    bowed = [(-.74, 0, 1.10), (-.30, 0, 1.115), (0, 0, 1.11), (.44, 0, 1.10)]
    touch = [(-.74, 0, 1.10), (-.30, 0, 1.05), (0, 0, 1.01), (.44, 0, 1.10)]
    free = [(-.74, 0, 1.10), (-.30, 0, 1.02), (0, 0, .95), (.44, 0, .90)]
    leaf = strap([bowed, touch, free], .20, B, b, .026)
    bake_keys(leaf, [lambda t: k1(t) * (1 - k2(t)), k2])
    silver = mat("metal", (.80, .82, .84), .16)
    mc = lathe([(.075, -.025), (.075, .015), (.060, .025)], silver, b, (.36, 0, 1.138), n=32)
    bake(mc, loc=lambda t: (.36, 0, lerp(1.138, .948, k2(t))), rot=lambda t: (0, .11 * k2(t), 0))
    lathe([(.060, -.025), (.075, -.015), (.075, .025)], silver, b, (.36, 0, 1.190), n=32)
    box((.48, .20, .026), (.53, 0, 1.228), B, b, .005)
    # heater body above, also in section
    for sg in (-1, 1):
        box((.08, .78, 1.9), (sg * .84, .08, 2.37), C, b, .012)
        box((.066, .014, 1.9), (sg * .84, -.315, 2.37), B, b, .003)
        cyl(.045, .03, (sg * .70, -.12, 1.43), B, b, n=20)
    box((1.62, .03, 1.9), (0, .44, 2.37), S, b, 0)
    box((1.60, .74, .03), (0, .06, 1.435), C, b, .006)
    for z in (1.80, 2.26, 2.72):
        cutaway([(.19, 0), (.19, 1.42)], B, b, (-.71, .16, z), (0, math.pi / 2, 0), .014, 185, 26)
        cyl(.038, 1.44, (0, 0, z), CERA(), b, (0, math.pi / 2, 0), 18)
        coil(b, (-.60, 0, z), (0, math.pi / 2, 0), .085, 1.20, 15, .021, g)
        for sg in (-1, 1):
            cyl(.10, .05, (sg * .65, 0, z), CERA(), b, (0, math.pi / 2, 0), 26)
            cyl(.05, .06, (sg * .70, 0, z), B, b, (0, math.pi / 2, 0), 6)
    # wires and the amber pulse
    wl = [(-.70, -.10, 1.80), (-.72, -.14, 1.60), (-.70, -.12, 1.42), (-.76, -.14, 1.26), (-.70, -.10, 1.13)]
    wr = [(.70, -.10, 1.25), (.76, -.14, 1.32), (.70, -.12, 1.43), (.73, -.14, 1.60), (.70, -.10, 1.80)]
    tube(wl, .026, CLOTH(), b, 12)
    tube(wr, .026, CLOTH(), b, 12)
    lift = lambda q: [(x, y - .035, z) for x, y, z in q]
    flow(lift(wl) + [(-.30, -.13, 1.13), (0, -.13, 1.13), (.36, -.13, 1.14), (.40, -.13, 1.24)] + lift(wr), on, mat("emit", (1, .58, .16), emit=7), 30, .42, .024, parent=b)
    l = point((0, -.45, 2.0), 0, (1, .50, .16), .2, b)
    bake_energy(l, lambda t: 34 * clamp(g(t)) * (1 + .05 * math.sin(t * 11)))

# --- shots ---------------------------------------------------------------------
def shot_hook(D, E):
    room()
    roomlight()
    r = E["rock"]
    def th(t):
        a = .070 * smooth(r, r + .50, t) - .050 * smooth(r + .62, r + .92, t) + .065 * smooth(1.35, D, t)
        return a + ring(t - r - .92, .008, 4, 5) * (1 - smooth(1.6, 2.0, t)) + .002 * math.sin(t * 31) * smooth(0, .2, t)
    ext = lambda t: max(0, .19 * math.tan(th(t)))
    piv = empty((FOOT, 0, 0))
    b = empty((-FOOT, 0, 0), piv)
    bake(piv, rot=lambda t: (0, th(t), 0))
    trim_pin(heater(b, lambda t: 1., ext))
    tight = lambda t: smooth(-.06, .42, t)
    cord([slack(GLX, GLZ), taut(GLX, GLZ)], lambda t: tight(t) + .03 * math.sin(t * 24) * math.exp(-3 * t) * (1 if t > .4 else 0))
    point((.05, .34, .07), 3.2, (1, .52, .18), .05)
    l = point((.45, -.55, .10), 0, (1, .80, .55), .06)
    bake_energy(l, lambda t: 1.0 + .8 * math.sin(math.pi * clamp(t / D)))
    dust((.1, -.35, .25), (.4, .25, .22), 22, col=(1, .8, .55), size=.0022, rise=.02)
    k = lambda t: .12 * smooth(0, 1.4, t) + .88 * smooth(1.25, D + .1, t)
    camera(lambda t: vlerp(HCAM, (-.12, -1.58, .17), k(t)), lambda t: vlerp(HTGT, (.04, -.10, .17), k(t)), 45, 5.6, lambda t: (.14, -.17, .08), shake=.0015, kick=lambda t: .0025 * math.exp(-8 * abs(t - r - .92)))

def shot_fall(D, E):
    room()
    roomlight()
    f, p, land, top = E["falls"], E["pop"], E["dark"] + .22, 1.527
    def th(t):
        if t < p:
            return .34 * smooth(f - .12, p + .10, t)
        u = clamp((t - p) / (land - p))
        x = t - land
        start = .34 * smooth(f - .12, p + .10, p)
        return start + (top - start) * u ** 2.1 - (.09 * abs(math.sin(7 * x)) * math.exp(-5 * x) if x > 0 else 0)
    def ext(t):
        need = .19 * math.tan(min(th(t), .5))
        return lerp(min(need, .11), .11, smooth(p - .03, p + .07, t)) + ring(t - p, .018, 6, 6)
    piv = empty((FOOT, 0, 0))
    b = empty((-FOOT, 0, 0), piv)
    bake(piv, loc=lambda t: (FOOT, 0, .022 * clamp(th(t) / top)), rot=lambda t: (0, th(t), 0))
    g = lambda t: 1 - .30 * smooth(p + .05, p + .35, t) - .70 * smooth(p + .40, E["dark"] + .12, t)
    heater(b, g, ext)
    # a small light keeps the sprung pin readable under the tipping base
    l = point((-.35, -.75, .35), 0, (1, .86, .66), .08)
    bake_energy(l, lambda t: 9 * smooth(p - .3, p + .1, t))
    # the cord is looped round the ankle and follows the gland
    def gland(a):
        dx = GLX - FOOT
        return FOOT + dx * math.cos(a) + GLZ * math.sin(a), max(.03, GLZ * math.cos(a) - dx * math.sin(a) + .02 * a / top)
    states = [course([(GLX, GLY, GLZ), (.45, .02, .05), (.62, .05, .055), (.70, .38, .055), (.87, .60, .14)])]
    for i in range(4):
        x, z = gland(top * i / 3)
        sag = .03 * i
        states.append(course([(x, GLY, z), (lerp(x, .87, .5) + .04 * i, .25 + .03 * i, max(.055, lerp(z, .14, .5) - sag)), (.87, .60, .14)]))
    cord(states, lambda t: smooth(-.15, f, t) + 3 * clamp(th(t) / top))
    hero = person((1.0, .64, .03), yaw=-.5, **HERO)
    socks(hero)
    lathe([(.100, .115), (.116, .13), (.100, .145)], CLOTH(), hero.root, (-.12, 0, 0), n=24)
    fl = lambda t: smooth(f, f + .25, t)
    up = lambda t: smooth(p - .25, p + .12, t)
    hop = lambda t: .07 * math.sin(math.pi * clamp((t - land) / .28))
    bake(hero.root, loc=lambda t: (1.0 + .05 * up(t), .64 + .10 * up(t), .03 + hop(t)))
    bake(hero.body, rot=lambda t: (.16 * fl(t) - .42 * up(t) + .10 * smooth(land, D, t), .05 * math.sin(t * 9) * up(t), .10 * fl(t)))
    bake(hero.head, rot=lambda t: (.12 + .16 * up(t) + .14 * smooth(land - .2, land + .2, t), 0, -.10 * fl(t) + .16 * smooth(p, land, t)))
    hero.arms(lambda t: {"L": (-.35 * fl(t) - .95 * up(t) + .04 * math.sin(t * 22), .25 + 1.0 * up(t)), "R": (-.20 * fl(t) - .80 * up(t), .30 + 1.5 * up(t) - .4 * smooth(land, D, t))})
    hero.blink([.12, land + .02], wide=lambda t: 1 + .28 * up(t))
    hero.brow(lambda t: (.012 * fl(t) + .028 * up(t), .30 * up(t)))
    plume((.85, -.30, .03), .5, .22, 10, lambda t: .7 * smooth(land, land + .08, t) * (1 - smooth(land + .2, D + .2, t)), "steam", .8, 5)
    dust((.4, -.4, .8), (1.0, .6, .6), 26, size=.004)
    k = lambda t: smooth(0, D + .15, t)
    camera(lambda t: vlerp((-.75, -3.15, .62), (-1.35, -2.75, .98), k(t)), lambda t: vlerp((.30, .05, .58), (.58, .12, .46), smooth(f, land + .2, t)), 45, 5.6, lambda t: (.3, -.1, .5), shake=.003, kick=lambda t: .012 * math.exp(-7 * (t - land)) if t >= land else 0)

def shot_rug(D, E):
    world((.34, .28, .20), .7, (.55, .46, .34))
    sm = E["smoke"]
    dim = lambda t: 1 - .55 * smooth(sm + .1, D, t)
    # a quiet cream sitting room behind
    box((9, .1, 5), (0, 2.9, 2.0), mat("concrete", (.66, .54, .38), .85, scale=2), None, 0)
    for i in range(16):
        box((.14, .02, 4.4), (-3.0 + i * .4, 2.84, 2.1), mat("paint", (.58, .44, .28), .6), None, 0)
    box((9, .08, .30), (0, 2.82, -.16), mat("paint", (.80, .74, .62), .5), None, .02)
    box((1.5, 1.0, .55), (1.35, 2.05, .28), mat("vinyl", (.06, .28, .30), .8), None, .12)
    box((1.5, .35, 1.3), (1.35, 2.50, .75), mat("vinyl", (.06, .28, .30), .8), None, .14)
    box((.28, 1.0, .85), (.60, 2.05, .40), mat("vinyl", (.05, .24, .26), .8), None, .10)
    for x in (.62, 2.0):
        lathe([(.03, -.30), (.055, 0)], mat("wood", (.30, .15, .06), .5), None, (x, 1.62, 0), n=16)
    lathe([(.20, -.30), (.20, -.26), (.03, -.24), (.03, 1.45)], BRASS(), None, (-1.15, 2.2, 0), n=28)
    lathe([(.34, 1.35), (.20, 1.85)], mat("emit", (1, .72, .40), emit=1.5), None, (-1.15, 2.2, 0), n=32)
    lamp = point((-1.15, 1.7, 1.5), 0, AMBER, .2)
    bake_energy(lamp, lambda t: 45 * dim(t))
    # floor and carpet, both cut in section
    planks(7, -2.7, 2.9, -.42, .42, (.34, .19, .09))
    box((4.4, 2.3, .05), (0, .55, -.325), mat("wood", (.48, .32, .16), .9), None, .006)
    box((4.4, .012, .018), (0, -.606, -.325), BRASS(), None, 0)
    rnd = random.Random(8)
    M = [mat("vinyl", OAT, .9), mat("vinyl", OAT2, .9), mat("vinyl", (.80, .68, .48), .9)]
    brown, char = mat("vinyl", (.17, .085, .03), .9), mat("vinyl", (.022, .017, .014), .95)
    for j, y in enumerate((-.52, -.41, -.30, -.16, 0.)):
        for i in range(33):
            x = -1.58 + i * .099 + .03 * (j % 2)
            under = -.86 < x < .76
            h = rnd.uniform(.285, .305) if under else rnd.uniform(.33, .40)
            lean = (rnd.uniform(-.07, .07), rnd.uniform(-.09, .09), 0)
            tuft(x, y, -.30, h, .054, M[int(rnd.random() * 3)], None, lean)
            d = abs(x - .08)
            if d < .56:
                for m, t0, lim in ((brown, .45, .56), (char, 1.55, .40)):
                    if d < lim:
                        a = t0 + 2.0 * d + rnd.uniform(0, .25)
                        o = tuft(x, y, -.30, h, .054, m, None, lean)
                        bake(o, scale=lambda t, a=a, e=(.02 if m == char else 0): (lambda q: (q + e, q + e, q - .02 + e))(lerp(.86, 1.06, smooth(a, a + 1.0, t))))
    for j in range(9):
        poly = [(-2.1, 0), (2.1, 0)]
        for i in range(36):
            x, h = 2.1 - 4.2 * i / 36, rnd.uniform(.31, .37) if abs(2.1 - 4.2 * i / 36) > .85 else .28
            poly += [(x - .006, .18), (x - .03, h * .94), (x - .058, h), (x - .09, h * .94)]
        prism(poly, .11, M[j % 3], None, (0, .16 + j * .17, -.30), bevel=.012)
    # a plain sage heater, no pin, lying on its face: side section
    h = empty((0, 0, 0))
    bake(h, loc=lambda t: (0, 0, .12 * (1 - smooth(-.1, .26, t)) + abs(ring(t - .26, .03, 2.2, 5))), rot=lambda t: (0, .05 * (1 - smooth(-.1, .30, t)) + .004 * math.sin(t * 2), 0))
    SG, S, B = mat("paint", (.30, .42, .34), .4), STEEL(), BRASS()
    prism(arch(1.30, .62, .13, .05), .72, SG, h, (.08, 0, .05))
    prism(arch(1.295, .617, .128, .044), .014, CRM(), h, (.08, -.366, .05), bevel=.003)
    prism(arch(1.16, .53, .10, .014), .68, S, h, (.08, 0, .06), bevel=.003)
    box((1.16, .02, .52), (.08, .345, .32), S, h, 0)
    for x in (-.28, .08, .44):
        prism(arch(.29, .20, .144, .014), .66, B, h, (x, 0, .19), bevel=.003)
        cyl(.030, .68, (x, 0, .235), CERA(), h, (math.pi / 2, 0, 0), 18)
        coil(h, (x, .32, .235), (math.pi / 2, 0, 0), .075, .64, 11, .018, lambda t: 1.)
        cyl(.016, .12, (x, 0, .45), B, h, n=12)
        cyl(.034, .03, (x, 0, .51), DARK(), h, n=6)
    for i in range(8):
        y = -.32 + i * .09
        tube([(-.54, y, .10), (-.50, y, .035), (.66, y, .035), (.70, y, .10)], .014, S, h, 10)
    for x in (-.18, .32):
        tube([(x, -.34, .055), (x, .34, .055)], .014, S, h, 10)
    tube([(-.46, -.10, .50), (-.10, -.12, .54), (.30, -.12, .53), (.60, -.10, .47)], .016, CLOTH(), h, 10)
    plate(rrect(.24, .84, .06), rrect(.15, .75, .03), .84, TEAL(), h, (-.69, 0, .37), .01)
    plate(rrect(.235, .835, .06), rrect(.158, .758, .03), .014, CRM(), h, (-.69, -.426, .37), .003)
    box((.15, .03, .75), (-.69, .38, .37), DARK(), h, 0)
    for z in (.08, .66):
        for y in (-.30, .28):
            lathe([(.075, 0), (.085, .02), (.08, .10), (.06, .13)], RUB(), h, (-.94, y, z), (0, math.pi / 2, 0), n=24)
        cyl(.022, .13, (-.75, -.30, z), B, h, (0, math.pi / 2, 0), 6)
    tube([(.72, -.1, .30), (.82, -.1, .30), (.84, -.1, .36), (.84, -.1, .46), (.82, -.1, .52), (.72, -.1, .52)], .020, S, h, 12)
    hot = point((.08, -.50, .13), 0, (1, .48, .14), .12, h)
    bake_energy(hot, lambda t: 11 + 3 * math.sin(t * 5) + 3 * smooth(.3, 2.4, t))
    # one continuous wisp out of the blackened front tufts: dense core in a soft halo
    grey = (.23, .23, .25)
    for R, dens, sd in ((.068, .50, 3), (.034, 1.0, 7)):
        wisp((.27, -.52, -.05), sm - .50, D - .10, D + .05, 1.28, R, puff_mat(grey, 1, dens, sd))
    for loc, e, c, sz in (((-2.4, -3.3, 2.3), 190, (1, .88, .74), 1.4), ((2.8, -2.4, 1.6), 105, (.55, .76, 1), 1.5), ((.3, 1.9, 2.3), 110, (1, .76, .50), 1.2), ((0, -.4, 3.6), 110, (1, .88, .72), 2.0)):
        l = area(loc, (.0, .6, .3), e, c, sz)
        bake_energy(l, lambda t, e=e: e * dim(t))
    k = lambda t: smooth(-.2, D, t)
    camera(lambda t: vlerp((-.95, -4.3, .95), (.50, -3.55, .50), k(t)), lambda t: vlerp((-.06, 0, .12), (.10, 0, .16), k(t)), 45, 5.6, lambda t: (.1, -.45, .1), shake=.004)

def shot_why(D, E):
    world((.06, .13, .15), .75, (.20, .32, .36))
    pr, li, pa = E["press"], E["lift"], E["part"]
    drop = lambda t: .30 * (1 - clamp((t + .05) / (pr + .05)) ** 2) + abs(ring(t - pr, .016, 3, 9))
    def th(t):
        return .118 * smooth(li - .08, pa + .25, t) + .20 * smooth(pa - .03, pa + .62, t) + .012 * math.sin(6 * (t - pa)) * smooth(pa + .5, pa + .8, t)
    ext = lambda t: min(.24, drop(t) + PV * math.tan(max(0, th(t))))
    shut = lambda t: smooth(pr - .15, pr + .05, t) * (1 - smooth(pa + .02, pa + .14, t))
    g = lambda t: smooth(pr - .05, pr + .65, t) * (1 - smooth(pa + .05, pa + .85, t))
    piv = empty((PV, 0, 0))
    b = empty((-PV, 0, 0), piv)
    bake(piv, loc=lambda t: (PV, 0, drop(t)), rot=lambda t: (0, th(t), 0))
    mech(b, ext, g, shut)
    sparks((.36, -.08, 1.15), pa + .04, pa + .16, 12, (.65, .85, 1), (0, -.5, .2), .7, .35, 3, b, .006)
    # workshop-like petrol room with panels, pipes and a lit shelf
    planks(9, -3.4, 2.9, 0., .42, (.40, .22, .10))
    box((10, .1, 6), (0, 2.95, 2.5), mat("concrete", (.07, .25, .28), .8, scale=2), None, 0)
    for i in range(10):
        box((.05, .05, 5), (-2.7 + i * .6, 2.87, 2.5), mat("paint", (.04, .17, .20), .5), None, .01)
    box((10, .10, .22), (0, 2.84, .11), mat("wood", (.30, .15, .06), .5), None, .015)
    for z, r in ((2.95, .06), (3.15, .04)):
        cyl(r, 8, (0, 2.68, z), COPPER(), None, (0, math.pi / 2, 0), 20)
    for x in (-1.6, .2, 1.9):
        box((.12, .22, .36), (x, 2.75, 3.05), DARK(), None, .015)
    box((2.3, .40, .07), (-1.35, 2.62, 1.55), mat("wood", (.40, .21, .09), .5), None, .015)
    for i, x in enumerate((-2.2, -1.9, -1.55, -1.2, -.85, -.5)):
        lathe([(.11, 0), (.12, .03), (.12, .22), (.07, .30), (.07, .34)], (BRASS(), mat("vinyl", (.75, .60, .36), .4), TEAL())[i % 3], None, (x, 2.60, 1.585), n=24)
    lathe([(.24, 2.38), (.07, 2.60), (.03, 2.75)], BRASS(), None, (1.45, 2.35, 0), n=32)
    ball(.085, (1.45, 2.35, 2.36), mat("emit", (1, .74, .42), emit=7), n=20)
    point((1.45, 2.2, 2.2), 55, AMBER, .15)
    three_lights((0, 0, .9), 2.0, 1.6)
    area((0, -3.0, 3.6), (0, 2.5, 1.6), 190, (.80, .92, 1), 2.4)
    l = point((0, -1.0, .30), 0, (1, .84, .66), .15)
    bake_energy(l, lambda t: 9 + 9 * smooth(li, pa, t))
    dust((0, -.8, 1.2), (1.1, .5, 1.0), 26, size=.006)
    k1, k2 = lambda t: smooth(-.3, li, t), lambda t: smooth(li - .2, D + .1, t)
    camera(lambda t: vlerp(vlerp((-.85, -4.75, 1.45), (-.20, -4.10, 1.10), k1(t)), (.85, -3.85, .95), k2(t)), lambda t: vlerp(vlerp((0, 0, .92), (.0, 0, .80), k1(t)), (.34, 0, .86), k2(t)), 45, 5.6, lambda t: (.1, -.1, .8), shake=.004, kick=lambda t: .008 * math.exp(-9 * (t - pr)) if t >= pr else 0)

def pedestal(r, tilt, g):
    """Round 1919 heater: bell foot cut open, hanging weight inside, copper bowl above."""
    EN, B, S = mat("paint", (.05, .22, .20), .35), BRASS(), STEEL()
    cutaway([(.27, 0), (.27, .035), (.24, .065), (.20, .20), (.165, .32), (.12, .44), (.07, .50), (.05, .53)], EN, r, wall=.022, open_=165)
    lathe([(.262, .0), (.262, .014)], DARK(), r, n=44)
    for i in range(7):
        a = math.radians(20 + i * 23)
        ball(.011, (.258 * math.cos(a), .258 * math.sin(a), .045), B, r, n=10)
    # weight on its rod, always plumb
    box((.20, .035, .022), (0, .02, .445), B, r, .004)
    cyl(.018, .09, (0, 0, .44), S, r, (math.pi / 2, 0, 0), 18)
    w = empty((0, 0, .44), r)
    bake(w, rot=lambda t: (0, -tilt(t), 0))
    cyl(.009, .28, (0, 0, -.14), S, w, n=12)
    lathe([(.014, -.245), (.050, -.24), (.058, -.215), (.055, -.165), (.030, -.135), (.012, -.12)], SAFE(), w, n=36)
    lathe([(.012, -.305), (.028, -.30), (.030, -.275), (.014, -.262)], B, w, n=28)
    # fixed contact finger, touching the brass tip while upright
    box((.125, .045, .014), (-.105, 0, .152), B, r, .003)
    cyl(.022, .014, (-.037, 0, .152), mat("metal", (.80, .82, .84), .16), r, (0, math.pi / 2, 0), 20)
    box((.05, .07, .07), (-.165, .02, .152), CERA(), r, .008)
    tube([(-.165, 0, .19), (-.135, .02, .30), (-.075, .03, .42), (-.02, .02, .52)], .007, CLOTH(), r, 8)
    tube([(.02, .02, .52), (.06, .05, .46), (.03, .03, .44)], .007, CLOTH(), r, 8)
    # neck, fork, bowl
    lathe([(.055, .52), (.062, .535), (.035, .56), (.030, .60), (.045, .62), (.02, .63)], B, r, n=28)
    tube([(-.285, .03, .84), (-.275, .03, .72), (-.17, .03, .625), (0, .03, .605), (.17, .03, .625), (.275, .03, .72), (.285, .03, .84)], .014, B, r, 12)
    for sg in (-1, 1):
        cyl(.030, .03, (sg * .292, .03, .84), B, r, (0, math.pi / 2, 0), 20)
    d = empty((0, .09, .84), r, (1.48, 0, 0))
    lathe([(.03, -.02), (.14, .01), (.23, .08), (.268, .15), (.256, .156), (.218, .095), (.13, .03), (.001, .012)], COPPER(), d, n=56)
    lathe([(.262, .146), (.276, .152), (.262, .160)], B, d, n=56)
    lathe([(.050, .01), (.040, .05), (.026, .18), (.001, .19)], CERA(), d, n=26)
    coil(d, (0, 0, .045), (0, 0, 0), .048, .12, 7, .010, g)
    for i in range(6):
        a = math.pi * i / 6
        c, s = math.cos(a), math.sin(a)
        tube([(-.266 * c, -.266 * s, .155), (-.16 * c, -.16 * s, .215), (0, 0, .235), (.16 * c, .16 * s, .215), (.266 * c, .266 * s, .155)], .005, B, d, 8)
    lathe([(.126, .222), (.133, .227), (.126, .232)], B, d, n=40)
    l = point((0, -.28, .84), 0, (1, .50, .16), .10, r)
    bake_energy(l, lambda t: 13 * clamp(g(t)) * (1 + .05 * math.sin(t * 10)))

def shot_story(D, E):
    world((.20, .13, .07), .7, (.34, .25, .16))
    iv, tl = E["inventor"], E["tilt"]
    WD, WL = mat("wood", (.30, .15, .06), .5, scale=3), mat("wood", (.44, .25, .11), .5, scale=3)
    planks(8, -3.0, 2.7, 0., .42, (.24, .12, .05))
    for i in range(20):
        box((.37, .08, 4.6), (-3.6 + i * .38, 2.75, 2.1), (WL, mat("wood", (.38, .21, .09), .55, scale=3))[i % 2], None, .012)
    # evening window
    box((1.0, .03, 1.15), (.95, 2.68, 2.0), mat("emit", (.22, .42, .72), emit=1.3), None, 0)
    for x in (.42, .95, 1.48):
        box((.06, .08, 1.25), (x, 2.64, 2.0), WD, None, .01)
    for z in (1.38, 2.0, 2.62):
        box((1.14, .08, .06), (.95, 2.64, z), WD, None, .01)
    # shelf with jars, coils and books; tools on the wall
    for z in (1.55, 2.15):
        box((1.7, .34, .05), (-.80, 2.52, z), WD, None, .01)
        for x in (-1.5, -.1):
            box((.04, .28, .16), (x, 2.54, z - .10), DARK(), None, .006)
    rnd = random.Random(12)
    for i in range(7):
        lathe([(.07, 0), (.08, .02), (.08, .18), (.05, .23), (.05, .27)], (BRASS(), glassy((.55, .80, .70), .45), mat("vinyl", (.72, .58, .36), .5), COPPER())[i % 4], None, (-1.50 + i * .23, 2.50, 1.575), n=20)
    for i in range(10):
        h = rnd.uniform(.24, .36)
        box((.065, .22, h), (-1.50 + i * .078, 2.50, 2.175 + h / 2), mat("vinyl", ((.05, .22, .24), (.55, .36, .12), (.70, .60, .44))[i % 3], .6), None, .008)
    lathe([(.14, 0), (.15, .02), (.04, .05), (.04, .20), (.15, .23), (.14, .25)], COPPER(), None, (-.38, 2.50, 2.18), n=28)
    for i, x in enumerate((1.75, 1.95, 2.15)):
        box((.035, .03, .34), (x, 2.67, 1.75), WD, None, .008)
        box((.13 - .03 * i, .04, .07), (x, 2.66, 1.95), STEEL(), None, .01)
    # the bench
    box((2.9, .66, .07), (0, -.33, .465), WL, None, .012)
    box((2.8, .05, .16), (0, -.62, .35), WD, None, .008)
    for x in (-.85, 0, .85):
        box((.62, .03, .12), (x, -.655, .35), WL, None, .01)
        ball(.022, (x, -.685, .35), BRASS(), n=14)
    for x in (-1.3, 1.3):
        for y in (-.58, -.08):
            box((.10, .10, .44), (x, y, .22), WD, None, .012)
    box((.42, .30, .006), (-.38, -.42, .504), mat("vinyl", (.16, .34, .46), .8), None, 0, (0, 0, .15))
    for a, b in (((-.50, -.50), (-.28, -.47)), ((-.50, -.42), (-.28, -.39)), ((-.42, -.53), (-.45, -.33)), ((-.32, -.52), (-.35, -.31))):
        tube([(a[0], a[1], .509), (b[0], b[1], .509)], .0025, CERA(), None, 6)
    cyl(.016, .20, (-.05, -.52, .517), mat("wood", (.60, .36, .12), .5), None, (0, math.pi / 2, .5), 14)
    for i in range(6):
        cyl(.018, .014, (.02 + .05 * i, -.58 + .02 * (i % 3), .508), BRASS(), None, n=6)
    # lamp
    lathe([(.10, .50), (.10, .52), (.03, .54), (.014, .56)], BRASS(), None, (-.80, -.22, 0), n=28)
    tube([(-.80, -.22, .55), (-.82, -.22, 1.10), (-.76, -.24, 1.36), (-.62, -.27, 1.42)], .013, BRASS(), None, 12)
    lathe([(.15, -.10), (.13, -.03), (.05, .04), (.03, .07)], mat("paint", (.04, .26, .20), .35), None, (-.60, -.28, 1.40), (0, .25, 0), n=36)
    ball(.050, (-.61, -.28, 1.32), mat("emit", (1, .78, .46), emit=8), n=18)
    point((-.59, -.34, 1.22), 15, (1, .68, .34), .08)
    # the heater, tilted about the right edge of its foot
    an = lambda t: .035 * smooth(tl - .45, tl - .1, t) + .365 * smooth(tl - .08, tl + .62, t)
    sway = lambda t: an(t) + ring(t - tl - .35, .07, 1.7, 2.6)
    piv = empty((.62, -.24, .50))
    r = empty((-.324, 0, 0), piv)
    r.scale = (1.2, 1.2, 1.2)
    bake(piv, rot=lambda t: (0, an(t), 0))
    pedestal(r, sway, lambda t: 1 - smooth(tl + .12, tl + .85, t))
    # inventor with moustache, waistcoat, shirt sleeves and watch chain
    f = person((-.24, .22, 0), (.20, .11, .05), skin=(.80, .50, .34), hair=(.07, .045, .03), pants=(.04, .05, .07), shirt=(.82, .78, .70), yaw=.40)
    for k in ("L", "R"):
        capsule(.075, .061, .235, (0, 0, 0), mat("vinyl", (.82, .78, .70), .6), f.arm[k], n=24)
        lathe([(.066, -.265), (.070, -.25), (.066, -.235)], mat("vinyl", (.20, .11, .05), .5), f.arm[k], n=24)
    for sg in (-1, 1):
        ball(.050, (sg * .042, -.285, .160), mat("vinyl", (.07, .045, .03), .4), f.head, (1.35, .45, .48), (0, sg * .35, 0), 16)
        ball(.035, (sg * .038, -.190, .505), mat("vinyl", (.04, .24, .26), .5), f.body, (1.2, .5, .8), n=14)
    tube([(-.10, -.190, .17), (-.05, -.212, .12), (.02, -.215, .13), (.09, -.198, .20)], .006, BRASS(), f.body, 8)
    tap = lambda t: smooth(.1, .5, t) * (1 - smooth(1.25, iv, t))
    hold = lambda t: smooth(tl - 1.3, tl - .6, t)
    push_ = lambda t: smooth(tl - .08, tl + .62, t)
    show = lambda t: smooth(iv, iv + .4, t) * (1 - smooth(3.3, 3.9, t))
    point_ = lambda t: smooth(3.5, 4.0, t) * (1 - smooth(tl - .5, tl, t))
    f.arms(lambda t: {"R": (-.35 - .95 * tap(t) - .10 * tap(t) * math.sin(t * 15) - .92 * hold(t) - .15 * push_(t), .18 + .10 * tap(t) + .22 * push_(t)),
                      "L": (-.35 - .95 * show(t) - .70 * point_(t), .20 + .75 * show(t) + .10 * math.sin(t * 7) * show(t))})
    bake(f.body, rot=lambda t: (.07 + .08 * tap(t) - .08 * show(t) + .10 * point_(t) + .13 * push_(t), .03 * math.sin(t * 2.2), .10 * point_(t) + .16 * push_(t)))
    bake(f.head, rot=lambda t: (.16 - .16 * show(t) + .08 * hold(t), .06 * show(t) * math.sin(t * 4), .18 - .42 * show(t) + .10 * point_(t)))
    f.blink([.9, iv + .1, 3.4, 4.9], wide=lambda t: 1 + .15 * smooth(tl + .2, tl + .5, t))
    f.brow(lambda t: (.020 * show(t) + .028 * smooth(tl + .2, tl + .6, t), 0))
    three_lights((.15, -.1, 1.05), 1.35, 1.3)
    area((-.5, -2.0, 3.6), (0, 2.6, 1.7), 130, (1, .80, .55), 2.0)
    area((.95, 2.45, 2.0), (.3, 0, 1.0), 40, (.50, .72, 1), 1.0)
    l = point((.34, -.85, .78), 0, (1, .86, .68), .08)
    bake_energy(l, lambda t: 3 + 5 * smooth(3.3, tl, t))
    dust((0, -.5, 1.3), (1.0, .5, .7), 30, size=.004)
    a, b, c = (lambda t: smooth(.35, iv + .45, t)), (lambda t: smooth(2.6, tl - .2, t)), (lambda t: smooth(tl - .4, D + .1, t))
    camera(lambda t: vlerp(vlerp(vlerp((.95, -2.15, 1.30), (-.30, -3.25, 1.35), a(t)), (.12, -2.55, 1.00), b(t)), (.42, -2.95, .98), c(t)),
           lambda t: vlerp(vlerp(vlerp((.30, -.2, 1.02), (.08, 0, 1.04), a(t)), (.16, -.1, .93), b(t)), (.40, -.15, 1.00), c(t)), 45, 5.6, lambda t: (.2, -.25, 1.0), shake=.003)

def shot_plush(D, E):
    world((.16, .24, .36), .8, (.38, .50, .66))
    st, le = E["stuck"], E["lean"]
    th = lambda t: .17 + .030 * math.sin(2.6 * t) * (1 - .6 * smooth(le - .3, le, t)) + .075 * smooth(le - .25, le + .30, t) - .035 * smooth(le + .35, D, t)
    sink = lambda t: -.14 - .012 * math.sin(2.6 * t + .6)
    ext = lambda t: .075 * (1 - smooth(st - .55, st, t)) + .010 * (1 + math.sin(5.2 * t)) * .5
    piv = empty((PV, 0, -.14))
    b = empty((-PV, 0, 0), piv)
    bake(piv, loc=lambda t: (PV, 0, sink(t)), rot=lambda t: (0, th(t), 0))
    mech(b, ext, lambda t: 1., lambda t: 1.)
    # deep carpet, cut open along the front like the heater
    rnd = random.Random(21)
    M = [mat("vinyl", OAT, .9), mat("vinyl", OAT2, .9), mat("vinyl", (.80, .68, .48), .9)]
    H = .60
    def top(x, y, free, t):
        line_ = sink(t) + (PV - x) * math.tan(th(t))
        if abs(x) < .15 and abs(y) < .17:
            return line_ - ext(t) * math.cos(th(t)) + .004
        if abs(abs(x) - .70) < .19:
            return min(free, line_ + .006)
        near = .07 * smooth(st - .5, st, t) if abs(x) < .34 else 0
        return min(free + near + .012 * math.sin(3 * t + 5 * x), line_ + .25)
    for j, y in enumerate((-.24, -.11, .02, .15, .30, .46, .66)):
        for i in range(25):
            x = -1.56 + i * .13 + (0 if j % 2 else .0)
            free, m = rnd.uniform(.09, .17), M[int(rnd.random() * 3)]
            lean = (rnd.uniform(-.05, .05), rnd.uniform(-.06, .06), 0)
            if -1.0 < x < 1.0 and y < .6:
                o = tuft(x, y, -.45, H, .070, m, None, lean if abs(x) > .15 else (0, 0, 0))
                bake(o, scale=lambda t, x=x, y=y, free=free: (lambda q: (1.04 + .25 * (1 - q), 1.04 + .25 * (1 - q), q))((top(x, y, free, t) + .45) / H))
            else:
                tuft(x, y, -.45, free + .48, .070, m, None, lean)
    for j in range(7):
        poly = [(-2.6, 0), (2.6, 0)]
        for i in range(36):
            x, h = 2.6 - 5.2 * i / 36, rnd.uniform(.54, .63)
            poly += [(x - .008, .34), (x - .035, h * .94), (x - .072, h), (x - .11, h * .94)]
        prism(poly, .14, M[j % 3], None, (0, .84 + j * .22, -.45), bevel=.014)
    box((5.2, 2.75, .07), (0, 1.05, -.485), mat("wood", (.48, .32, .16), .9), None, .008)
    box((5.2, .012, .025), (0, -.33, -.485), BRASS(), None, 0)
    planks(9, -3.4, 2.9, -.52, .42, (.34, .20, .10))
    # blue bedroom: panelled wall, window, bed and lamp
    box((10, .1, 6), (0, 2.95, 2.3), mat("concrete", (.22, .36, .52), .8, scale=2), None, 0)
    for i in range(9):
        box((.05, .04, 1.7), (-2.6 + i * .65, 2.88, .5), mat("paint", (.60, .66, .70), .5), None, .01)
    box((10, .07, .08), (0, 2.87, 1.38), mat("paint", (.66, .70, .72), .5), None, .015)
    box((1.2, .03, 1.3), (-1.35, 2.88, 2.35), mat("emit", (.55, .76, .95), emit=1.3), None, 0)
    for x in (-1.97, -1.35, -.73):
        box((.07, .08, 1.4), (x, 2.84, 2.35), CRM(), None, .01)
    for z in (1.68, 2.35, 3.02):
        box((1.32, .08, .07), (-1.35, 2.84, z), CRM(), None, .01)
    box((1.9, 1.1, .42), (1.75, 2.15, .36), mat("vinyl", (.70, .66, .56), .8), None, .12)
    box((1.95, 1.15, .22), (1.75, 2.15, .10), mat("wood", (.34, .18, .08), .5), None, .03)
    box((.8, .5, .22), (1.35, 2.35, .66), mat("vinyl", (.84, .82, .76), .8), None, .09)
    box((.42, .42, .75), (.38, 2.45, .15), mat("wood", (.40, .22, .10), .5), None, .02)
    ball(.025, (.38, 2.22, .32), BRASS(), n=14)
    lathe([(.09, .53), (.12, .62), (.05, .80), (.02, .88)], TEAL(), None, (.38, 2.45, 0), n=28)
    lathe([(.24, .86), (.14, 1.16)], mat("emit", (1, .76, .44), emit=2.2), None, (.38, 2.45, 0), n=32)
    point((.38, 2.1, 1.0), 28, AMBER, .15)
    three_lights((.1, 0, .7), 1.9, 1.5)
    area((0, -2.6, 3.5), (0, 2.5, 1.2), 170, (.78, .90, 1), 2.2)
    l = point((-.25, -1.0, .32), 0, (1, .86, .68), .12)
    bake_energy(l, lambda t: 9 + 9 * smooth(st - .6, st, t))
    dust((0, -.9, .9), (1.0, .4, .8), 20, size=.005)
    k1, k2 = lambda t: smooth(-.2, st + .5, t), lambda t: smooth(st + .2, D + .1, t)
    camera(lambda t: vlerp(vlerp((1.45, -2.45, .32), (.85, -2.75, .42), k1(t)), (-.95, -3.70, .62), k2(t)), lambda t: vlerp(vlerp((.06, 0, .25), (.08, 0, .46), k1(t)), (.16, 0, .74), k2(t)), 45, 5.6, lambda t: (.05, -.12, .45), shake=.004)

def shot_close(D, E):
    room()
    roomlight()
    st, se = E["set"], E["seat"]
    # (x, z, lean) of the heater; it lands on its left feet, then the pin side comes down
    P = [(1.05, .045, 0.), (.86, .15, .03), (.27, .14, -.06), (0., 0., -.19), (0., 0., 0.)]
    s = lambda t: 3 * smooth(-.12, st, t) + .50 * smooth(st + .25, se - .45, t) + .50 * smooth(se - .38, se, t)
    def pose(t):
        q = clamp(s(t), 0, 3.9999)
        i = int(q)
        return vlerp(P[i], P[i + 1], q - i)
    def ext(t):
        x, z, a = pose(t)
        return clamp(z + .43 * math.tan(-a), 0, .11)
    piv = empty((-FOOT, 0, 0))
    b = empty((FOOT, 0, 0), piv)
    bake(piv, loc=lambda t: (pose(t)[0] - FOOT, 0, pose(t)[1]), rot=lambda t: (0, pose(t)[2], 0))
    g = lambda t: smooth(se + .02, se + .75, t)
    heater(b, g, ext)
    states = []
    for x, z, a in P:
        dx = GLX + FOOT
        states.append(slack(x - FOOT + dx * math.cos(a) + GLZ * math.sin(a), z - dx * math.sin(a) + GLZ * math.cos(a)))
    cord(states, s)
    rim = point((.05, .34, .07), 0, (1, .52, .18), .05)
    bake_energy(rim, lambda t: 3.2 * g(t))
    fr = point((.45, -.55, .10), 0, (1, .80, .55), .06)
    bake_energy(fr, lambda t: 1.0 * smooth(2.2, se, t) + 2.2 * math.exp(-((t - se) / .12) ** 2))
    # hero carries it by the wooden handle with both fists, sets it down, lets go, then steps out of the frame
    f = person((1.05, .44, .03), **HERO)
    socks(f)
    free = lambda t: smooth(se + .05, se + .28, t)
    away = lambda t: smooth(se + .16, se + .86, t)
    walk = lambda t: smooth(.1, .35, t) * (1 - smooth(st - .25, st, t)) + away(t) * (1 - smooth(se + .65, se + .9, t))
    low = lambda t: smooth(st - .35, st, t) * (1 - away(t))
    def grip(t, px):
        """World position of a point on the wooden handle."""
        x, z, a = pose(t)
        u = FOOT + px
        return (x - FOOT + u * math.cos(a) + .90 * math.sin(a), 0, z - u * math.sin(a) + .90 * math.cos(a))
    def where(t):
        x, z, a = pose(t)
        fx_ = x + .4 * (grip(t, 0)[0] - x) + 1.75 * away(t)
        return (fx_, .44 - .08 * smooth(.06, .13, z) + .44 * away(t), .035 * smooth(.35, .65, fx_) + .020 * abs(math.sin(t * 11)) * walk(t))
    turn = lambda t: (0, .035 * math.sin(t * 11) * walk(t), .5 * away(t))
    bend = lambda t: lerp(.22, .05, smooth(.95, 1.04, grip(t, 0)[2])) * (1 - away(t))
    bake(f.root, loc=where, rot=turn)
    bake(f.body, rot=lambda t: (bend(t), 0, 0))
    bake(f.head, rot=lambda t: (.06 + .10 * low(t) - .4 * bend(t), .05 * math.sin(t * 5), -.22 * walk(t) * (1 - away(t))))
    def shoulder(t, sg):
        q, r, p = where(t), turn(t), bend(t)
        x, y, z = sg * .215, -.4 * math.sin(p), .5 + .4 * math.cos(p)
        x, z = x * math.cos(r[1]) + z * math.sin(r[1]), z * math.cos(r[1]) - x * math.sin(r[1])
        x, y = x * math.cos(r[2]) - y * math.sin(r[2]), x * math.sin(r[2]) + y * math.cos(r[2])
        return (q[0] + x, q[1] + y, q[2] + z)
    def hand(t, sg):
        a, k = shoulder(t, sg), free(t)
        rest = (a[0] + sg * .08, a[1] - .06 - .06 * sg * math.sin(t * 11) * walk(t), a[2] - .33)
        h, arc = vlerp(grip(t, sg * .072), rest, k), math.sin(math.pi * k)
        return (h[0] + sg * .10 * arc, h[1], h[2] + .07 * arc)
    for k in ("L", "R"):
        f.arm[k].scale = (.001, .001, .001)
    for sg in (-1, 1):
        grip_arm(lambda t, sg=sg: shoulder(t, sg), lambda t, sg=sg: hand(t, sg), lambda t: pose(t)[2] * (1 - free(t)), sg, HERO["coat"], HERO["shirt"], (.78, .45, .30))
    f.blink([.55, 1.9, 2.9])
    f.brow(lambda t: (.014 * walk(t) + .016 * smooth(st, st + .3, t), 0))
    dust((.1, -.35, .25), (.4, .25, .22), 22, col=(1, .8, .55), size=.0022, rise=.02)
    k1 = lambda t: smooth(-.1, st + .25, t)
    k2 = lambda t: .94 * smooth(st + .15, se - .02, t) + .06 * smooth(se - .5, D, t)
    camera(lambda t: vlerp(vlerp((1.15, -2.85, 1.18), (.26, -2.65, 1.06), k1(t)), HCAM, k2(t)),
           lambda t: vlerp(vlerp((.96, .10, .66), (.06, .08, .62), k1(t)), HTGT, k2(t)), 45, 5.6,
           lambda t: vlerp((pose(t)[0], -.06, .7), (.14, -.17, .08), k2(t)), shake=.0015, kick=lambda t: .0025 * math.exp(-10 * (t - se)) if t >= se else 0)

def wisp(root, t0, t1, end, H, R, m):
    """One continuous tapering ribbon of smoke growing out of root, its S-curve travelling upwards."""
    rings, sides, n = 60, 16, 18
    def shape(T):
        G = smooth(t0, t1, T)
        def mid(u):
            h = H * G * u
            return (root[0] + .15 * smooth(0, .8, h) * math.sin(6.2 * h - 2.8 * (T - t0)) + .10 * h, root[1] + .05 * smooth(0, .4, h), root[2] + h)
        co = []
        for j in range(rings):
            u = j / (rings - 1)
            c, p, q = mid(u), mid(u - .01), mid(u + .01)
            dx, dz = q[0] - p[0], q[2] - p[2] + 1e-6
            l = math.hypot(dx, dz)
            r = max(1e-4, R * (.26 + .74 * smooth(0, .65, H * G * u)) * (1 - smooth(.50, 1, u)) * smooth(0, .12, G))
            for i in range(sides):
                a = 2 * math.pi * i / sides
                co += [c[0] + r * math.cos(a) * dz / l, c[1] + r * math.sin(a), c[2] - r * math.cos(a) * dx / l]
        return co
    o = lathe([(.01, i * .01) for i in range(rings)], m, n=sides)
    o.visible_shadow = False
    o.data.vertices.foreach_set("co", shape(end))
    o.shape_key_add(name="Basis")
    for i in range(n):
        k = o.shape_key_add(name=f"k{i}")
        k.data.foreach_set("co", shape(lerp(t0, end, i / (n - 1))))
    s = lambda t: (n - 1) * clamp((t - t0) / (end - t0))
    bake_keys(o, [lambda t, i=i: 1 - abs(s(t) - i) for i in range(n)])
    return o

def grip_arm(shoulder, hand, tilt, sg, coat, cuff, skin):
    """Sleeve that always reaches from shoulder(t) to hand(t), ending in a fist with fingers curled over a bar along X."""
    def reach(t):
        a, b = shoulder(t), hand(t)
        d = [q - p for p, q in zip(a, b)]
        l = math.sqrt(sum(c * c for c in d))
        return d[0] / l, d[1] / l, d[2] / l, l
    def aim(t):
        x, y, z, l = reach(t)
        return (math.asin(clamp(y, -1, 1)), math.atan2(-x, -z), 0)
    arm = empty((0, 0, 0))
    capsule(.070, .050, .26, (0, 0, 0), mat("vinyl", coat, .5), arm, n=28)
    lathe([(.050, -.268), (.059, -.262), (.060, -.240), (.053, -.232)], mat("vinyl", cuff, .5), arm, n=28)
    bake(arm, loc=shoulder, rot=aim, scale=lambda t: (1, 1, max(.2, (reach(t)[3] - .072) / .26)))
    K = mat("vinyl", skin, .42)
    fist = empty((0, 0, 0))
    ball(.052, (0, 0, 0), K, fist, (.98, 1, 1), n=24)
    for i in range(4):
        x = -.033 + i * .022
        ball(.0165, (x, -.043, .004), K, fist, (.74, .95, 1.9), n=14)
        ball(.0165, (x, -.018, .043), K, fist, (.74, 1.7, .8), (.35, 0, 0), 14)
    ball(.017, (-sg * .020, -.032, -.038), K, fist, (1.8, .9, .85), n=14)
    bake(fist, loc=hand, rot=lambda t: (0, tilt(t), 0))
    return fist

def trim_pin(r, top=.15):
    """Shorten the pin of a heater() so its upper end stays hidden inside the teal base (deck at z=.17)."""
    for p in list(r.children):
        if abs(p.location[0] - .12) < .001 and abs(p.location[1] + .14) < .001:
            for o in list(p.children):
                for v in o.data.vertices:
                    v.co = (v.co[0], v.co[1], min(v.co[2], top))
