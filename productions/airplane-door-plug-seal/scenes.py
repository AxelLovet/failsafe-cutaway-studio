"""Scenes of airplane-door-plug-seal, written by an agent and checked by studio.guard."""
import math, random
from kit import *
from fx import *
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), shirt=(.8, .75, .65))
SKIN = (.78, .45, .30)
CREW = dict(coat=(.05, .26, .42), pants=(.03, .06, .12), shirt=(.88, .82, .70))
ENGINEER = dict(coat=(.10, .36, .30), pants=(.05, .06, .08), shirt=(.85, .80, .68))
HALF = math.pi / 2
HUBX, WINX, WINZ, GRIPX, GRIPY = .36, .20, .68, -.60, -.17      # door face layout, handle macro scale
LUGS = (-1.30, -.45, .45, 1.30)
CAM0, AIM0, FOC0 = (.22, -2.62, .22), (-.01, -.05, .10), (-.05, -.16, .06)   # first frame of the hook = last frame of the film


# ---------------------------------------------------------------- materials
def doorm(): return mat("paint", (.82, .73, .58), .42)
def liningm(): return mat("paint", (.66, .54, .39), .5)
def petrolm(): return mat("paint", (.045, .17, .20), .42)
def deepm(): return mat("paint", (.018, .07, .09), .45)
def rubberm(): return mat("vinyl", (.03, .035, .04), .6)
def gripm(): return mat("vinyl", (.90, .84, .70), .35)
def woolm(): return mat("concrete", (.72, .52, .25), .9, scale=14)
def woodm(): return mat("wood", (.34, .17, .07), .5, scale=3)
def airm(): return own("airpale", (.78, .92, 1.), .76, .5, .35)
def cloudm(): return own("cloudwhite", (.93, .95, 1.), 1., .38, .9)


# ---------------------------------------------------------------- small helpers
def aim(d):
    """Euler rotation that turns local +Z into direction d."""
    n = math.sqrt(sum(c * c for c in d))
    return (0, math.acos(clamp(d[2] / n, -1, 1)), math.atan2(d[1], d[0]))

def circ(r, n=48): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def moved(pts, x, z): return [(a + x, b + z) for a, b in pts]
def ycyl(r, h, loc, m, parent=None, n=32): return cyl(r, h, loc, m, parent, (HALF, 0, 0), n)
def bolt(loc, r=.025, parent=None, m=None): return ycyl(r, r * .9, loc, m or BRASS(), parent, 6)

def air(a, b, ph, on, L=.4, w=.22, rate=.8, parent=None, off=0.):
    """Pale arrow that flies from a to b and flattens itself against the surface at b."""
    h = L * .45
    o = lathe([(.001, -L), (w * .20, -L), (w * .23, -L * .7), (w * .22, -h), (w * .5, -h - .02 * w), (.001, 0)], airm(), parent, a, aim(tuple(q - p for p, q in zip(a, b))), n=24, sharp=True)
    o.visible_shadow = False
    def st(t): return ((t - off) * rate + ph) % 1
    def scl(t):
        u = st(t); e = max(.001, clamp(on(t)) * min(1, u * 8, (1 - u) * 7)); q = smooth(.55, .74, u)
        return (e * (1 + .5 * q), e * (1 + .5 * q), e * (1 - .58 * q))
    bake(o, loc=lambda t: vlerp(a, b, smooth(0, .62, st(t))), scale=scl)
    return o

def sky(y, w, h, z=0., col=(.22, .48, .82), e=1.): return box((w, .1, h), (0, y, z), mat("emit", col, emit=e), None, 0)

def clouds(y, zs, s=1., speed=.5, off=0., span=6., x=0.):
    """Clouds sliding towards -X; off shifts the clock so that two shots can share a sky."""
    n = len(zs)
    for i, z in enumerate(zs):
        e = empty((0, y, z)); x0 = span * i / n + .3 * math.sin(i * 2.4)
        for px, pz, r in ((-.52, -.03, .22), (-.20, .10, .32), (.18, .06, .36), (.52, -.03, .24), (0, -.08, .30)):
            ball(r * s, (px * s, 0, pz * s), cloudm(), e, (1.15, .6, .85), n=18)
        bake(e, loc=lambda t, x0=x0, z=z, i=i: (x + (x0 - (t - off) * speed) % span - span / 2, y + .1 * (i % 3), z))

def bar(l, w, m, parent, y=0., depth=.03):
    """Flat link along +X with pins in both ends."""
    prism(rrect(l + w, w, w * .48), depth, m, parent, (l / 2, y, 0), bevel=.005)
    for x in (0, l): ycyl(w * .26, depth + .03, (x, y, 0), BRASS(), parent, 20)

def link2(F, G, l1, l2, side, y, m):
    """Two-stage arm: fixed pivot F, moving end G(t), elbow solved exactly."""
    def sol(t):
        gx, gz = G(t); dx, dz = gx - F[0], gz - F[1]
        d = clamp(math.hypot(dx, dz), abs(l1 - l2) + .01, l1 + l2 - .001)
        p1 = math.atan2(dz, dx) + side * math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
        ex, ez = F[0] + l1 * math.cos(p1), F[1] + l1 * math.sin(p1)
        return p1, ex, ez, math.atan2(gz - ez, gx - ex)
    a, b = empty((F[0], y, F[1])), empty((0, y, 0)); bar(l1, .11, m, a, 0, .05); bar(l2, .09, BRASS(), b, -.055, .045)
    bake(a, rot=lambda t: (0, -sol(t)[0], 0))
    bake(b, loc=lambda t: (sol(t)[1], y, sol(t)[2]), rot=lambda t: (0, -sol(t)[3], 0))

def reach(f, side, P, loc, yaw, s=1.):
    """Point an arm at the moving world position P(t). loc(t), yaw, s describe the figure's root."""
    sx = -.225 if side == "L" else .225; c, k = math.cos(yaw), math.sin(yaw)
    def vec(t):
        dx, dy, dz = [(p - q) / s for p, q in zip(P(t), loc(t))]
        return (dx * c + dy * k - sx, -dx * k + dy * c, dz - .9)
    def size(v): return max(1e-4, math.sqrt(sum(q * q for q in v)))
    bake(f.arm[side], rot=lambda t: (lambda v: (math.asin(clamp(v[1] / size(v), -1, 1)), math.atan2(-v[0], -v[2]), 0))(vec(t)),
         scale=lambda t: (1, 1, clamp(size(vec(t)) / .335, .75, 1.6)))

def seat(loc, yaw=0., parent=None, col=(.06, .20, .34)):
    """Airliner seat matching sit(): cushion top at z + .38."""
    e = empty(loc, parent, (0, 0, yaw)); U, T = mat("vinyl", col, .75), mat("vinyl", tuple(c * .6 for c in col), .75)
    box((.62, .58, .15), (0, -.03, .305), U, e, .05); box((.62, .15, .90), (0, .33, .78), U, e, .06, (-.08, 0, 0))
    box((.44, .05, .60), (0, .245, .74), T, e, .02, (-.08, 0, 0)); box((.46, .13, .24), (0, .36, 1.28), T, e, .05, (-.08, 0, 0))
    for sg in (-1, 1): box((.06, .46, .05), (sg * .33, .02, .60), STEEL(), e, .02); box((.05, .06, .3), (sg * .33, .20, .46), DARK(), e, .01); cyl(.025, .30, (sg * .22, .1, .12), STEEL(), e, n=14)
    return e


# ---------------------------------------------------------------- the door seen from the cabin (handle macro scale)
def door_face(parent, opened=False):
    """Cabin side of the door: skin with window hole, tapered body, big handle. Skin at y=0, outside towards +Y."""
    g = empty((0, 0, 0), parent); C = doorm(); win = moved(rrect(.46, .62, .2), WINX, WINZ)
    plate(moved(rrect(1.9, 3.4, .22), 0, .05), win, .05, C, g, (0, .025, 0), .012)
    plate(moved(rrect(1.66, 3.16, .18), 0, .05), win, .04, STEEL(), g, (0, .28, 0), .01)
    edge = [(.78, .04), (.95, .04), (.83, .30), (.70, .30)]
    for sg in (-1, 1):
        prism(edge if sg > 0 else [(-x, z) for x, z in edge[::-1]], 3.0, C, g, (0, 0, .05), (-HALF, 0, 0), .008)
        box((1.5, .22, .10), (0, .16, .05 + sg * 1.5), C, g, .01)
        for z in LUGS: box((.20, .07, .22), (sg * 1.04, .065, z), STEEL(), g, .015); bolt((sg * 1.05, .022, z), .035, g)
    for w, h, r, y, d, m in ((.68, .84, .30, -.02, .07, gripm()), (.54, .70, .24, .14, .27, C), (.50, .66, .22, -.045, .03, rubberm())):
        plate(moved(rrect(w, h, r), WINX, WINZ), win, d, m, g, (0, y, 0), .012)
    prism(rrect(.48, .64, .2), .012, glassy(), g, (WINX, .20, WINZ), bevel=0)
    # upholstered pad beside the window, with stitched buttons
    prism(rrect(.34, .92, .08), .04, mat("vinyl", (.60, .36, .17), .7), g, (-.38, -.012, .72), bevel=.015)
    for x in (-.48, -.28):
        for z in (.36, .60, .84, 1.08): ball(.015, (x, -.036, z), BRASS(), g, (1, .5, 1), n=12)
    # petrol recess and trim behind the handle
    prism(rrect(1.18, .48, .22), .02, petrolm(), g, (-.02, -.004, 0), bevel=.004)
    plate(rrect(1.25, .55, .25), rrect(1.17, .47, .215), .045, STEEL(), g, (-.02, -.015, 0), .008)
    for x in (-.46, -.16, .14): bolt((x, -.02, .205), .013, g); bolt((x, -.02, -.205), .013, g)
    # handle, turning around its hub
    h = empty((HUBX, -.02, 0), g)
    ycyl(.18, .10, (0, -.05, 0), STEEL(), h, 48); ycyl(.145, .04, (0, -.115, 0), DARK(), h, 40); ycyl(.105, .05, (0, -.15, 0), BRASS(), h, 40); bolt((0, -.19, 0), .05, h, STEEL())
    for i in range(6): q = i * math.pi / 3 + .3; bolt((.135 * math.cos(q), -.138, .135 * math.sin(q)), .014, h)
    prism([(-.40, -.062), (-.02, -.125), (-.02, .125), (-.40, .062)], .07, STEEL(), h, (0, -.10, 0), bevel=.015)
    prism([(-.33, -.022), (-.17, -.045), (-.17, .045), (-.33, .022)], .02, DARK(), h, (0, -.132, 0), bevel=.004)
    box((.09, .10, .13), (-.355, -.145, 0), STEEL(), h, .02)
    ribs = [(.001, -.27), (.07, -.265), (.092, -.23)]
    for i in range(8): ribs += [(.092, -.20 + i * .052), (.084, -.187 + i * .052), (.092, -.174 + i * .052)]
    lathe(ribs + [(.092, .23), (.07, .265), (.001, .27)], gripm(), h, (GRIPX, GRIPY, 0), (0, HALF, 0), n=40)
    for x in (-.245, .245): lathe([(.09, -.022), (.104, -.014), (.104, .014), (.09, .022)], BRASS(), h, (GRIPX + x, GRIPY, 0), (0, HALF, 0), n=40)
    # grab rail and kick panel
    tube([(-.78, 0, -.3), (-.78, -.13, -.25), (-.78, -.13, 1.15), (-.78, 0, 1.2)], .035, STEEL(), g)
    for z in (-.3, 1.2): ycyl(.07, .03, (-.78, -.012, z), BRASS(), g, 24)
    r = dict(root=g, handle=h, cranks=[], link=None)
    plate(rrect(1.36, .78, .10), rrect(1.24, .66, .06), .04, STEEL(), g, (0, -.01, -1.0), .008)
    for x in (-.60, 0, .60): bolt((x, -.034, -.65), .018, g); bolt((x, -.034, -1.35), .018, g)
    if not opened:
        prism(rrect(1.25, .67, .06), .02, liningm(), g, (0, -.004, -1.0), bevel=.004)
        for i in range(5): box((1.0, .02, .025), (0, -.016, -.80 - i * .10), doorm(), g, .008)
        return r
    # opened kick panel: parallel cranks and rods driven by the handle hub
    prism(rrect(1.25, .67, .06), .012, deepm(), g, (0, -.002, -1.0), bevel=0); prism(rrect(.30, .46, .1), .012, deepm(), g, (HUBX, -.002, -.45), bevel=0)
    for x in (-HUBX, HUBX):
        ycyl(.15, .02, (x, -.015, -1.0), petrolm(), g, 36); c = empty((x, -.05, -1.0), g); r["cranks"].append(c)
        gear(.13, .025, 14, STEEL(), c); q = math.radians(200); ycyl(.05, .07, (0, -.01, 0), BRASS(), c, 24)
        prism(rrect(.24, .08, .038), .025, BRASS(), c, (.06 * math.cos(q), -.022, .06 * math.sin(q)), (0, -q, 0), .004)
    k = empty((0, 0, 0), g); r["link"] = k
    box((.055, .025, 1.0), (HUBX, -.085, -.5), STEEL(), k, .01); box((2 * HUBX, .025, .055), (0, -.085, -1.0), STEEL(), k, .01)
    for x, z in ((HUBX, 0), (HUBX, -1.0), (-HUBX, -1.0)): ycyl(.04, .05, (x, -.09, z), BRASS(), k, 20)
    for z in (-.86, -1.14): cyl(.018, .30, (-.02, -.03, z), BRASS(), g, (0, HALF, 0), 14)
    return r

def turn_handle(d, ang, pull=lambda t: 0.):
    """ang(t) lifts the grip; cranks and rods follow as a parallel linkage."""
    bake(d["handle"], loc=lambda t: (HUBX, -.02 - pull(t), 0), rot=lambda t: (0, ang(t), 0))
    for c in d["cranks"]: bake(c, rot=lambda t: (0, ang(t), 0))
    if d["link"]: bake(d["link"], loc=lambda t: (.11 * math.cos(math.radians(200) - ang(t)), 0, .11 * math.sin(math.radians(200) - ang(t))))

def frame_face(parent, red=True):
    """Fuselage frame round the door, stop blocks outboard of the pads, cabin lining cut back to show them."""
    plate(moved(rrect(9.6, 7.2, .2), 0, .05), moved(rrect(1.80, 3.28, .18), 0, .05), .14, petrolm(), parent, (0, .27, 0), .012)
    plate(moved(rrect(10, 7.6, .2), 0, .05), moved(rrect(2.62, 3.74, .26), .04, .05), .08, liningm(), parent, (0, -.01, 0), .015)
    plate(moved(rrect(2.76, 3.88, .30), .04, .05), moved(rrect(2.60, 3.72, .25), .04, .05), .12, BRASS(), parent, (0, -.02, 0), .015)
    for sg in (-1, 1):
        for z in LUGS:
            if red: box((.24, .10, .36), (sg * 1.06, .15, z), SAFE(), parent, .02)
            for dz in (-.24, .24): bolt((sg * 1.10, .19, z + dz), .024, parent)
        for x in (1.75, 2.75, 3.75): box((.03, .03, 7.2), (sg * x, -.055, 0), doorm(), parent, .008)

def grip_hand(parent, skin=SKIN, coat=HERO["coat"]):
    """Large vinyl hand closed round the grip (axis X), forearm leaving to the lower left."""
    e = empty((0, 0, 0), parent); K, C = mat("vinyl", skin, .42), mat("vinyl", coat, .5)
    ball(.17, (0, -.13, -.03), K, e, (1.18, .62, 1.0), n=36)
    for i in range(4):
        x = -.140 + i * .092; arc = [(x, -.127 * math.cos(math.radians(a)), .127 * math.sin(math.radians(a))) for a in range(5, 176, 10)]
        tube(arc, .046, K, e, 18); ball(.047, arc[-1], K, e, n=16); ball(.052, arc[0], K, e, n=16)
    tube([(.10, -.17, -.06), (.17, -.17, -.10), (.21, -.10, -.12), (.20, -.03, -.11)], .052, K, e, 18); ball(.054, (.20, -.035, -.11), K, e, n=16)
    d = (-.52, -.40, -.755); back = tuple(-c for c in d); p = lambda s: (-.02 + d[0] * s, -.15 + d[1] * s, -.07 + d[2] * s)
    capsule(.110, .115, .34, p(0), K, e, aim(back), 28); capsule(.150, .200, 1.3, p(.36), C, e, aim(back), 32)
    lathe([(.12, -.035), (.165, -.035), (.178, 0), (.165, .035), (.12, .035)], C, e, p(.29), aim(back), n=36)
    lathe([(.170, -.012), (.180, 0), (.170, .012)], BRASS(), e, p(.40), aim(back), n=36)
    return e

def tug(t): return .055 + .05 * math.sin(2 * math.pi * 1.55 * t + .4) + .008 * math.sin(t * 61)

AIRS = [((-.95, -1.05, .95), (-.38, -.045, .62)), ((-.75, -1.15, .15), (-.42, -.045, .98)), ((.95, -1.0, .30), (.50, -.01, .32)), ((.85, -1.1, -.75), (.42, -.01, -.44)),
        ((-.85, -1.0, -.30), (-.47, -.01, -.42)), ((.25, -1.2, -.80), (.02, -.01, -.50)), ((.95, -1.0, 1.15), (.50, -.03, 1.12)), ((-.25, -1.2, .75), (-.18, -.045, .42))]

def hook_set(off, red):
    """The setting shared by the first and the last shot."""
    world((.05, .08, .09), .7, (.16, .19, .20)); d = door_face(None); frame_face(None, red)
    sky(4.5, 16, 14, 0); clouds(1.9, (.78, 1.18, .92, 1.32, .72, 1.05), .42, .62, off, 4.2, .2)
    three_lights((0, 0, .1), 1.15); area((-1.5, -2.2, 2.2), (-.1, 0, .1), 42, (1, .74, .46), .5); point((.75, -.7, -.65), 6, AMBER, .15)
    return d


# ---------------------------------------------------------------- the plug door in section (cabin at the left, sky at the right)
def skin_in(z): return -.15 + .10 * (1 - (z / .62) ** 2)

def plug_outline(k=0.):
    a = [(.15 + .10 * (1 - u * u) - k, .50 * u * (1 - k * 1.9)) for u in [-1 + i / 6 for i in range(13)]]
    return a + [(-.15 + .10 * (1 - u * u) + k, .62 * u * (1 - k * 1.7)) for u in [1 - i / 6 for i in range(13)]]

def plug(parent, dx, zt=1.4, depth=.9, rows=(.08, .45, .82), squash=lambda t: 0., glow=None):
    """Tapered door edge, sloped frame, grey pads and vermilion stop blocks. Pads touch the blocks when dx = 0."""
    P, C, y0 = petrolm(), doorm(), depth / 2
    for sg in (-1, 1):
        poly = [(0, .59), (.17, .52), (.17, zt), (0, zt)] if sg > 0 else [(0, -zt), (.17, -zt), (.17, -.52), (0, -.59)]
        prism(poly, depth, P, parent, (0, y0, 0), bevel=.006); prism(poly, .012, STEEL(), parent, (0, -.004, 0), bevel=.003)
        box((.025, depth, zt - .52), (.183, y0, sg * (zt + .52) / 2), STEEL(), parent, .004)
        box((.165, depth, .02), (.085, y0, sg * .543), rubberm(), parent, .005, (0, sg * .39, 0))
        for z in (.67, .80): bolt((.09, -.016, sg * z), .018, parent)
        for y in rows:
            b = box((.10, .19, .17), (-.05, y, sg * .745), SAFE(), parent, .014)
            bake(b, scale=lambda t: (1 - 1.6 * squash(t), 1 + squash(t), 1 + squash(t)))
            if glow:
                s = box((.106, .20, .18), (-.05, y, sg * .745), own("safeglow", VERMILION, .45, 2.2, .4), parent, .016); s.visible_shadow = False
                bake(s, scale=lambda t: (max(.001, glow(t)),) * 3)
        bolt((-.05, -.022, sg * .745), .024, parent)
    d = empty((0, 0, 0), parent); bake(d, loc=lambda t: (dx(t), 0, 0), scale=lambda t: (1 - squash(t), 1, 1 + .4 * squash(t)))
    plate(plug_outline(), plug_outline(.045), depth, C, d, (0, y0, 0), .005); plate(plug_outline(.002), plug_outline(.043), .012, BRASS(), d, (0, -.004, 0), .003)
    prism(plug_outline(.03), .02, P, d, (0, depth - .03, 0), bevel=0)
    for z in (-.36, -.13, .13, .36):
        x = .10 * (1 - (z / .56) ** 2); box((.20, depth * .92, .026), (x, y0, z), STEEL(), d, .004); bolt((x - .05, .0, z), .012, d); bolt((x + .05, .0, z), .012, d)
    for z in (-.25, .25): box((.15, depth * .7, .17), (.07, depth * .55, z), woolm(), d, .035)
    cyl(.028, depth, (.09, y0, 0), STEEL(), d, (HALF, 0, 0), 20); gear(.075, .03, 12, BRASS(), d, (.09, .02, 0)); ycyl(.03, .05, (.09, .01, 0), DARK(), d, 20)
    for sg in (-1, 1):
        for y in rows:
            box((.085, .15, .29), (-.1575, y, sg * .665), STEEL(), d, .012); cyl(.068, .024, (-.112, y, sg * .745), mat("metal", (.62, .64, .66), .4), d, (0, HALF, 0), 28)
            cyl(.03, .025, (-.208, y, sg * .745), BRASS(), d, (0, HALF, 0), 6)
        bolt((-.158, -.002, sg * .60), .018, d)
    return dict(door=d)

def press(d, zs, y, on, L=.32, w=.2, far=.55, rate=.8):
    for i, z in enumerate(zs): air((skin_in(z) - far, y, z), (skin_in(z), y, z), i * .37, on, L, w, rate, d)

def side_handle(parent, y, z):
    """The same big handle seen from the side on a sectioned door."""
    e = empty((-.05, y, z), parent); X = (0, HALF, 0)
    cyl(.085, .05, (-.025, 0, 0), STEEL(), e, X, 32); cyl(.05, .03, (-.06, 0, 0), BRASS(), e, X, 24); cyl(.022, .02, (-.08, 0, 0), STEEL(), e, X, 6)
    box((.035, .20, .06), (-.06, -.11, 0), STEEL(), e, .012); box((.10, .04, .055), (-.09, -.17, 0), STEEL(), e, .012)
    lathe([(.001, -.12), (.035, -.115), (.045, -.09), (.045, .09), (.035, .115), (.001, .12)], gripm(), e, (-.13, -.26, 0), (HALF, 0, 0), n=24)
    for q in (-.10, .10): cyl(.051, .02, (-.13, -.26 + q, 0), BRASS(), e, (HALF, 0, 0), 24)
    return e


# ================================================================ SHOTS
def shot_hook(D, E):
    d = hook_set(0., False); s = E["shut"]; a0 = E["air"]
    pull = lambda t: smooth(s - .55, s - .06, t) * (1 - smooth(s, s + .07, t))
    ang = lambda t: tug(t) * (1 - .6 * smooth(s, s + .2, t)) + .10 * pull(t) + ring(t - s, .05, 5, 5)
    turn_handle(d, ang, lambda t: .10 * max(0, tug(t)) + .035 * pull(t))
    grip_hand(empty((GRIPX, GRIPY, 0), d["handle"]))
    bake(d["root"], loc=lambda t: (0, -.012 * pull(t) + ring(t - s, .012, 7, 7), 0))
    on = lambda t: smooth(a0 - .45, a0, t)
    for i, (a, b) in enumerate(slants()): air_slant(a, b, i * .37, on, .38, .14, .95)
    dust((0, -.8, .3), (.7, .5, .8), 14, 3, size=.004)
    l = point((-.45, -.5, .35), 0, (.70, .88, 1), .12); bake_energy(l, lambda t: 1 + 3 * on(t) + 6 * math.exp(-((t - s) / .16) ** 2))
    k = lambda t: smooth(0, D * 1.1, t)
    camera(lambda t: vlerp(CAM0, (-.32, -2.36, .06), k(t)), lambda t: vlerp(AIM0, (-.03, -.05, .08), k(t)), 45, 4., lambda t: FOC0, shake=.0015, seed=1,
           kick=lambda t: .010 * math.exp(-7 * (t - s)) if t >= s else 0)


def shot_meet(D, E):
    p, m = E["push"], E["meet"]; world((.07, .09, .10), .75, (.20, .24, .27))
    dx = lambda t: -.42 + .13 * smooth(p, p + .55, t) + .13 * smooth(p + .85, p + 1.4, t) + .16 * smooth(m - .42, m, t) ** 1.6
    sq = lambda t: .05 * smooth(m - .03, m + .05, t) * math.exp(-3 * max(0, t - m)) + .012 * smooth(m, m + .2, t) + ring(t - m, .012, 5, 5)
    glow = lambda t: smooth(m - .02, m + .12, t) * (.96 + .05 * math.sin(t * 9))
    r = plug(None, dx, 1.7, .9, squash=sq, glow=glow)
    press(r["door"], (-.40, -.13, .14, .41), .10, lambda t: smooth(-.3, p, t), .34, .20, .50, 1.05)
    press(r["door"], (-.27, .02, .29), .55, lambda t: smooth(-.2, p + .2, t), .30, .18, .55, .9)
    # fuselage running on behind, cabin on the left, open sky on the right
    box((.17, 2.6, 3.4), (.085, 2.25, 0), petrolm(), None, 0); box((.03, 2.6, 3.4), (.19, 2.25, 0), STEEL(), None, 0)
    for sg in (-1, 1):
        box((.035, .9, .75), (-.02, .45, sg * 1.24), liningm(), None, .008); box((.045, .92, .03), (-.03, .45, sg * .875), BRASS(), None, .008)
        for y in (.2, .55): bolt((.09, -.016, sg * (.90 + y * .5)), .016)
    box((3.2, 3.2, .10), (-1.64, 1.5, -1.02), mat("concrete", (.10, .26, .30), .9, scale=9), None, 0); box((3.2, .05, .12), (-1.64, -.10, -1.02), BRASS(), None, .01)
    box((3.2, .1, 4), (-1.62, 2.4, .5), mat("paint", (.72, .56, .36), .5), None, 0)
    for x in (-.35, -.95, -1.55): box((.03, .04, 4), (x, 2.33, .5), woodm(), None, .005)
    box((3.2, .06, .10), (-1.62, 2.33, -.25), woodm(), None, .01); box((.40, 2.6, .40), (-.24, 1.9, 1.16), doorm(), None, .06)
    seat((-.72, 1.55, -.97), HALF * .9)
    sky(7, 16, 14); clouds(3.2, (-.9, .1, .8, -.3, 1.3), .55, .9, 0, 5.5, 1.4)
    three_lights((-.05, 0, .05), 1.15); point((-.85, -.35, .75), 9, AMBER, .15); area((1.6, -.8, .6), (0, .2, 0), 34, (.75, .88, 1), .8)
    for z in (-.74, .74): l = point((-.22, -.16, z), 0, (1, .16, .05), .05); bake_energy(l, lambda t: 1.3 * glow(t) + 3 * math.exp(-((t - m) / .12) ** 2))
    sparks((-.10, -.03, .74), m, m + .08, 14, (1, .72, .40), (-.4, -.6, .5), .9, .35, 4, size=.004)
    dust((-.4, -.2, .1), (.5, .4, .9), 26, 5, size=.005)
    k = lambda t: smooth(.3, m + .5, t)
    camera(lambda t: vlerp((-.95, -2.75, .30), (-.42, -1.62, .78), k(t)), lambda t: vlerp((-.12, .15, -.14), (-.09, .08, .55), k(t)), 45, 4., lambda t: vlerp((-.1, 0, 0), (-.1, 0, .7), k(t)),
           shake=.003, seed=4, kick=lambda t: .02 * math.exp(-8 * (t - m)) if t >= m else 0)


def shot_fly(D, E):
    c, w = E["cruise"], E["weight"]; world((.16, .26, .36), .8, (.30, .46, .62)); S, X0 = .95, 1.24
    lands = [lerp(c + .38, w, i / 7) for i in range(8)]
    hit = lambda t: sum(math.exp(-9 * (t - q)) for q in lands if t >= q); load = lambda t: sum(smooth(q, q + .1, t) for q in lands) / 8
    # round fuselage, open at the door and towards the camera
    arc = [math.radians(36 + 288 * i / 60) for i in range(61)]
    ringp = [(1.54 * math.cos(a), 1.54 * math.sin(a)) for a in arc] + [(1.38 * math.cos(a), 1.38 * math.sin(a)) for a in arc[::-1]]
    prism(ringp, .86, doorm(), None, (0, .43, 0), bevel=.008); prism(ringp, .02, BRASS(), None, (0, -.012, 0), bevel=.004)
    plate(circ(1.54, 72), circ(1.38, 72), 1.8, doorm(), None, (0, 1.77, 0), .01)
    for i in range(18):
        a = math.radians(44 + 272 * i / 17); bolt((1.46 * math.cos(a), -.03, 1.46 * math.sin(a)), .026, None, STEEL())
    disc(1.39, .06, mat("paint", (.74, .58, .38), .5), None, (0, 2.6, 0)); box((.62, .05, 1.5), (-.15, 2.54, .13), woodm(), None, .02); box((.08, .05, .08), (.08, 2.50, .1), BRASS(), None, .02)
    # floor, hold, bins, seats
    box((2.2, 2.6, .07), (-.10, 1.3, -.645), mat("concrete", (.10, .27, .32), .9, scale=9), None, .005); box((2.2, .03, .09), (-.10, -.01, -.65), STEEL(), None, .008)
    for x in (-.8, -.3, .2, .7): box((.05, 2.4, .16), (x, 1.25, -.76), DARK(), None, .008)
    for x, y, a, b, q in ((-.55, .35, .42, .34, (.34, .17, .07)), (-.05, .30, .46, .26, (.12, .32, .33)), (.42, .40, .36, .36, (.62, .42, .16)), (-.2, .9, .6, .4, (.45, .40, .32))):
        box((a, .34, b), (x, y, -1.22 + b / 2), mat("vinyl", q, .6), None, .04); box((a * .3, .03, .04), (x, y - .18, -1.18 + b), BRASS(), None, .01)
    box((1.5, 2.4, .04), (0, 1.25, -1.25), STEEL(), None, .005)
    box((.50, 2.2, .34), (-.72, 1.4, .88), doorm(), None, .08); box((.42, 1.6, .30), (.74, 1.75, .92), doorm(), None, .08)
    for y in (.55, 1.25, 1.95): box((.04, .5, .22), (-.455, y, .86), liningm(), None, .02)
    seat((-.72, 1.15, -.61), 0); seat((-.72, 2.0, -.61), 0)
    f2 = sit(person((-.72, 1.10, -.61), (.20, .42, .30), hair=(.45, .30, .14), simple=True)); f2.pose((-.8, .15), (-.8, .15))
    # door in section on its blocks
    g = empty((X0, 0, 0)); g.scale = (S, S, S)
    r = plug(g, lambda t: 0., .95, squash=lambda t: .008 * load(t) + .035 * min(1, hit(t)), glow=lambda t: (.25 + .75 * load(t)) * smooth(lands[0], lands[0] + .2, t))
    pull = lambda t: max(0, math.sin(2 * math.pi * 1.15 * t - .4)) ** 1.5; h = side_handle(r["door"], .55, .15)
    bake(h, rot=lambda t: (.09 * pull(t) + .02 * pull(t) * math.sin(t * 55), 0, 0))
    at = lambda t: (.77 - .07 * pull(t), .49, -.61)
    f = person(at(0), yaw=HALF, **HERO); f.root.scale = (.9, .9, .9); bake(f.root, loc=at)
    grip = lambda t: (X0 - S * .19, S * .29, S * .15 + .02 * pull(t)); reach(f, "L", grip, at, HALF, .9); f.arm["R"].rotation_euler = (-.5, -.35, 0)
    bake(f.head, rot=lambda t: (.10 * pull(t), 0, -.35 + .25 * math.sin(t * 1.3) - .3 * smooth(w - .3, w + .1, t))); f.brow(lambda t: (.012 * pull(t), .25)); f.blink((.9, 2.3, w + .25))
    # big air arrow carrying the weights
    ar = empty((0, 0, 0)); tip = X0 + S * skin_in(-.36) - .005
    bake(ar, loc=lambda t: (tip - .30 * (1 - smooth(-.1, c + .3, t)), -.14, -.34 - .018 * min(1, hit(t))), scale=lambda t: (1, 1, 1 - .05 * min(1, hit(t))))
    prism([(-1.24, -.12), (-.30, -.12), (-.30, -.23), (0, -.07), (0, .07), (-.30, .23), (-.30, .12), (-1.24, .12)], .30, airm(), ar, bevel=.03)
    W = mat("metal", (.36, .39, .42), .45)
    for i, tl in enumerate(lands):
        x, z = -1.12 + .225 * (i % 4), .12 + .168 * (i // 4); k = .84 if i == 7 else 1.; b = empty((x, 0, z), ar)
        prism([(-.103, 0), (.103, 0), (.084, .15), (-.084, .15)], .24, W, b, bevel=.014); box((.15, .02, .035), (0, -.125, .07), BRASS(), b, .006); ycyl(.022, .02, (0, -.137, .07), STEEL(), b, 6); box((.09, .12, .018), (0, 0, .157), DARK(), b, .005)
        def fall(t, tl=tl): return .92 * (1 - clamp((t - tl + .40) / .40) ** 2) + max(0, ring(t - tl, .03, 4, 9))
        bake(b, loc=lambda t, x=x, z=z, fall=fall: (x, 0, z + fall(t)), scale=lambda t, tl=tl, k=k: (max(.001, k * smooth(tl - .50, tl - .34, t)),) * 3)
    press(r["door"], (-.05, .42), .06, lambda t: smooth(c, c + .3, t), .26, .16, .42)
    # wings, engines, clouds
    for sg in (-1, 1):
        poly = [(1.1, 1.7), (6, 3.2), (6, 3.9), (1.1, 3.4)]; prism(poly if sg > 0 else [(-x, z) for x, z in poly[::-1]], .10, STEEL(), None, (0, 0, -.72), (-HALF, 0, 0), .03)
        lathe([(.30, -.55), (.40, -.35), (.44, .2), (.42, .5), (.36, .56), (.33, .5), (.33, .3)], doorm(), None, (sg * 2.05, 1.7, -1.22), (HALF, 0, 0), n=40); ycyl(.33, .04, (sg * 2.05, 1.38, -1.22), DARK(), None, 36); ball(.11, (sg * 2.05, 1.33, -1.22), BRASS())
        box((.10, .8, .40), (sg * 2.05, 2.0, -.86), STEEL(), None, .03)
    sky(16, 50, 40, 0, (.24, .50, .84), 1.05); clouds(4.5, (-2.5, -2.9, -2.3, -3.1, -2.7, -2.4), 1.7, 1.1, 0, 12); clouds(8, (2.4, 3.6, 1.7, -1.4), 1.0, .7, 0, 13); clouds(2.6, (-3.4, -3.0, -3.3), 1.3, 1.6, 0, 9)
    three_lights((.4, 0, .1), 1.8, 1.6); area((-1.5, -4.5, 3), (0, 0, 0), 170, (1, .90, .76), 1.8); point((-.1, .8, 1.05), 24, AMBER, .25); point((.55, 1.1, .45), 9, AMBER, .2)
    k = lambda t: smooth(.45, 2.2, t); j = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-1.1, -7.5, 1.0), (.05 + .25 * j(t), -4.1 + .25 * j(t), .55), k(t)), lambda t: vlerp((.08, .2, -.25), (.68, .15, -.08), k(t)), 45, 5.6, lambda t: (.8, .0, .0), shake=.004, seed=7,
           kick=lambda t: .008 * min(1, hit(t)))


def shot_handle(D, E):
    tn, iw = E["turn"], E["inward"]; world((.14, .13, .11), .8, (.30, .27, .22)); S = .45
    g = empty((0, 0, .80)); g.scale = (S, S, S); d = door_face(g, True); frame_face(g)
    ang = lambda t: .10 * smooth(.55, .85, t) - .06 * smooth(.95, 1.15, t) + .90 * smooth(tn - .40, tn + .45, t) + .22 * smooth(iw - .5, iw + .05, t)
    pull = lambda t: .38 * smooth(iw - .50, iw + .12, t) + ring(t - iw - .1, .015, 4, 6); turn_handle(d, ang); bake(d["root"], loc=lambda t: (0, -pull(t), 0))
    grip = lambda t: (S * (HUBX + GRIPX * math.cos(ang(t))), S * (GRIPY - .04 - pull(t)), .80 + S * .60 * math.sin(ang(t)))
    at = lambda t: (-.52 + .10 * smooth(tn - .4, tn + .4, t) - .04 * smooth(iw - .5, iw, t), -.44 - .20 * smooth(iw - .5, iw + .1, t), .02 * abs(math.sin((t - iw) * 9)) * smooth(iw - .5, iw - .4, t) * (1 - smooth(iw, iw + .1, t)))
    f = person(at(0), style="bun", hair=(.16, .06, .03), yaw=1.25, skin=(.62, .36, .24), **CREW); bake(f.root, loc=at)
    reach(f, "R", lambda t: vlerp((-.35, -.40, .62), grip(t), smooth(-.2, .5, t)), at, 1.25); f.arm["L"].rotation_euler = (-.35, .35, 0)
    bake(f.head, rot=lambda t: (.12 - .16 * smooth(tn - .3, tn + .4, t), .06 * math.sin(t * 2), .30 - .55 * smooth(iw - .1, iw + .4, t))); f.brow(lambda t: (.02 * smooth(iw, iw + .2, t), -.10 + .15 * smooth(iw, iw + .2, t))); f.blink((.35, 2.0, 3.2))
    lathe([(.10, .47), (.115, .49), (.115, .53), (.10, .55)], mat("vinyl", (.90, .66, .18), .5), f.body, n=24)
    # cabin: carpet, galley, ceiling, folded jump seat
    box((6, 5, .08), (0, -1.9, -.04), mat("concrete", (.13, .30, .33), .9, scale=9), None, 0); box((1.0, .10, .05), (0, -.05, .01), BRASS(), None, .01)
    box((6, 3.2, .06), (0, -1.4, 2.42), doorm(), None, 0); box((2.6, .22, .04), (0, -.7, 2.37), mat("emit", (1, .80, .55), emit=3.), None, .01)
    box((.70, .62, 1.0), (-1.28, -.38, .50), woodm(), None, .02); box((.76, .68, .05), (-1.28, -.38, 1.02), STEEL(), None, .01)
    for z in (.26, .72): box((.60, .03, .38), (-1.28, -.70, z), mat("wood", (.48, .26, .11), .5, scale=3), None, .015); box((.20, .04, .03), (-1.28, -.735, z + .1), BRASS(), None, .01)
    lathe([(.001, 0), (.09, 0), (.10, .05), (.08, .20), (.05, .26), (.001, .27)], STEEL(), None, (-1.15, -.42, 1.045), n=28); tube([(-1.06, -.42, 1.10), (-.98, -.42, 1.17), (-1.07, -.42, 1.26)], .013, DARK())
    for i in range(3): lathe([(.03, 0), (.045, .09), (.04, .09), (.001, .02)], gripm(), None, (-1.42 + i * .1, -.52, 1.045), n=20)
    box((.44, .06, .62), (1.06, -.07, .98), mat("vinyl", (.10, .30, .40), .7), None, .04); box((.44, .10, .30), (1.06, -.10, .56), mat("vinyl", (.08, .24, .33), .7), None, .05); box((.36, .05, .20), (1.06, -.08, 1.46), mat("vinyl", (.08, .24, .33), .7), None, .04)
    for x in (.88, 1.24): strap([[(x, -.115, 1.30), (x, -.125, .95), (x + (.06 if x < 1 else -.06), -.14, .72)]], .035, mat("vinyl", (.80, .72, .55), .7), across=(1, 0, 0)); box((.05, .03, .05), (x, -.12, 1.30), BRASS(), None, .008)
    # gate outside
    sky(9, 24, 16, 1, (.42, .60, .82), 1.1); box((7, .6, 1.5), (0, 4.6, .9), mat("paint", (.62, .60, .54), .5), None, .02); [box((.8, .05, .7), (-2.8 + i * .95, 4.28, 1.15), mat("emit", (1, .74, .42), emit=1.4), None, .01) for i in range(7)]
    box((7.4, .8, .14), (0, 4.5, 1.72), STEEL(), None, .02)
    three_lights((0, -.2, .8), 1.5); area((1.6, -2.6, 2.1), (.35, 0, .85), 60, (1, .90, .76), .9); point((.75, -.55, 1.5), 7, AMBER, .15); l = point((.62, -.18, .85), 0, (1, .80, .55), .06); bake_energy(l, lambda t: 2.4 * smooth(iw - .4, iw + .1, t))
    dust((.1, -.9, 1.1), (.9, .5, .8), 26, 6)
    k = lambda t: smooth(0, D, t); q = lambda t: smooth(iw - .7, iw + .3, t)
    camera(lambda t: vlerp(vlerp((1.35, -3.45, 1.35), (1.45, -2.95, 1.25), k(t)), (1.75, -2.25, 1.10), q(t)), lambda t: vlerp((-.08, -.15, .83), (.14, -.05, .82), q(t)), 45, 4.5, lambda t: vlerp((-.1, -.2, .9), (.4, 0, .85), q(t)), shake=.004, seed=9)


def shot_clear(D, E):
    """Plan view: picture plane = floor plan. Left is the nose, up is outboard, the camera hangs above the door's top edge."""
    c, o = E["clear"], E["out"]; world((.15, .17, .18), .85, (.26, .28, .28)); C = doorm()
    # against the blocks, back into the cabin, sideways, halfway through the slots (short hold), then out
    zf = lambda t: -.20 + .20 * smooth(.12, .46, t) - .20 * smooth(.62, .95, t) + .33 * smooth(c + .20, o - .46, t) + .88 * smooth(o - .24, D + .15, t)
    xf = lambda t: -.21 * smooth(c - .42, c + .05, t) - .68 * smooth(o + .09, D + .3, t); knock = lambda t: ring(t - .46, .012, 7, 8)
    d = empty((0, 0, 0)); bake(d, loc=lambda t: (xf(t), 0, zf(t) - abs(knock(t))))
    out = [(-.65, -.16), (.65, -.16), (.57, .14), (-.57, .14)]; inn = [(-.585, -.12), (.585, -.12), (.52, .10), (-.52, .10)]
    plate(out, inn, .42, C, d, (0, .21, 0), .008); plate(out, inn, .014, BRASS(), d, (0, -.004, 0), .003); prism(inn, .02, petrolm(), d, (0, .30, 0), bevel=0)
    for x in (-.42, 0, .42):
        box((.21, .10, .235), (x, .05, -.01), STEEL(), d, .008); box((.13, .15, .10), (x, -.075, -.01), mat("metal", (.62, .64, .66), .38), d, .015); bolt((x, -.158, -.01), .034, d)
        for dz in (-.085, .07): bolt((x - .08, -.008, dz), .013, d); bolt((x + .08, -.008, dz), .013, d)
    for x in (-.21, .21): box((.17, .20, .15), (x, .20, -.01), woolm(), d, .03); cyl(.02, .20, (x, .03, -.01), BRASS(), d, (0, HALF, 0), 16)
    # handle, low enough on the door to pass under the blocks
    cyl(.022, .24, (.20, .16, -.20), STEEL(), d, (HALF, 0, 0), 16); lathe([(.001, -.15), (.035, -.145), (.042, -.11), (.042, .11), (.035, .145), (.001, .15)], gripm(), d, (.06, .11, -.235), (0, HALF, 0), n=24); ycyl(.055, .06, (.24, .11, -.215), BRASS(), d, 28)
    # hinge pin in line with the first pad, so that it uses the same slot
    ycyl(.035, .38, (-.42, -.16, -.13), STEEL(), d, 24); box((.14, .10, .07), (-.42, .0, -.145), DARK(), d, .012)
    # frame: jambs, and three separate vermilion blocks with open slots between them
    P = petrolm()
    prism([(.665, 0), (.92, 0), (.92, .20), (.605, .20)], .72, P, None, (0, .16, 0), bevel=.01); box((.24, .72, .20), (-1.02, .16, .10), P, None, .01)
    for x in (.76, -1.02): box((.18 if x > 0 else .23, .012, .17), (x + (.02 if x > 0 else 0), -.205, .10), STEEL(), None, .004); [bolt((x + q, -.215, .10), .022) for q in (-.05, .07)]
    for x in (-.42, 0, .42):
        box((.17, .20, .16), (x, -.10, .12), SAFE(), None, .014)
        box((.12, .035, .13), (x, -.219, .215), STEEL(), None, .006); box((.12, .038, .016), (x, -.219, .284), BRASS(), None, .003)      # its own bracket, sawn off by the cutaway
        box((.10, .09, .05), (x, -.165, .222), DARK(), None, .006)
        for q in (-.035, .035): bolt((x + q, -.243, .19), .017)
    ghost = box((1.18, .010, .09), (.085, -.215, .235), glassy((.70, .88, .95), .10), None, 0); ghost.visible_shadow = False                # header above the door, only hinted
    for sg, x0 in ((-1, -1.14), (1, .92)):
        box((3, .5, .035), (x0 + sg * 1.5, .1, .183), STEEL(), None, .006); box((3, .5, .03), (x0 + sg * 1.5, .1, .012), C, None, .006); box((3, .3, .12), (x0 + sg * 1.5, .2, .095), woolm(), None, .03)
        for i in range(6): box((.03, .5, .15), (x0 + sg * (.25 + i * .32), .08, .095), DARK(), None, .005)
    link2((-1.02, -.30), lambda t: (xf(t) - .42, zf(t) - .13), .66, .66, -1, -.33, STEEL())
    ycyl(.075, .30, (-1.02, -.20, -.30), BRASS(), None, 32); box((.20, .24, .34), (-1.04, -.06, -.17), P, None, .02); ycyl(.035, .06, (-1.02, -.39, -.30), STEEL(), None, 6)
    # cabin floor with a flat ribbed sill, galley and jump seat below; apron outside above
    box((7, .1, 4), (0, .62, -2.0), mat("concrete", (.13, .33, .36), .9, scale=9), None, 0); box((1.62, .03, .22), (-.12, .575, .09), DARK(), None, .005)
    for z in (.02, .06, .10, .14, .18): box((1.56, .012, .010), (-.12, .556, z), STEEL(), None, .003)
    for x in (-.5, 0, .5): box((.42, .03, .02), (x, .565, -.62), mat("emit", (1, .76, .42), emit=2.2), None, .005)
    box((.80, .5, .62), (-1.05, .30, -1.02), woodm(), None, .03); box((.70, .03, .52), (-1.05, .045, -1.02), STEEL(), None, .01)
    for x, z, r in ((-1.2, -.92, .10), (-.93, -.93, .055), (-.80, -.93, .055), (-.87, -1.10, .055)): ycyl(r, .12, (x, -.02, z), gripm(), None, 32); ycyl(r * .78, .02, (x, -.082, z), mat("vinyl", (.20, .09, .035), .2), None, 32)
    for w_, h_, y, z in ((.62, .52, .32, -1.05), (.62, .14, .10, -1.36)): prism(rrect(w_, h_, .06), .22, mat("vinyl", (.07, .25, .40), .7), None, (.72, y, z), bevel=.03)
    for x in (.38, 1.06): prism(rrect(.08, .50, .035), .2, STEEL(), None, (x, .20, -1.08), bevel=.01)
    box((14, .1, 9), (0, 2.2, 4.4), mat("concrete", (.40, .42, .42), .9, scale=3), None, 0)
    box((14, .02, .10), (0, 2.13, 1.55), mat("paint", (.85, .58, .10), .6), None, 0); [box((.05, .02, 9), (-3.0 + i * 1.6, 2.13, 4.4), mat("concrete", (.27, .29, .30), .9), None, 0) for i in range(5)]
    box((.80, .45, .62), (.85, 1.75, 1.22), mat("paint", (.10, .34, .40), .45), None, .05)
    for x, z, q in ((.66, 1.30, (.58, .34, .12)), (.98, 1.32, (.74, .66, .50)), (.86, 1.08, (.30, .16, .08))): box((.27, .16, .19), (x, 1.46, z), mat("vinyl", q, .6), None, .03); box((.09, .02, .025), (x, 1.37, z), BRASS(), None, .006)
    for x in (.52, 1.18):
        for z in (.98, 1.46): cyl(.08, .06, (x, 1.95, z), rubberm(), None, (0, HALF, 0), 24)
    three_lights((0, 0, .1), 1.35); area((-1.2, -2.6, 2.4), (-.2, .3, .3), 95, (1, .93, .82), 1.); area((1, -1, 4), (0, 2, 1.8), 170, (1, .95, .86), 2.); point((.1, -.65, -.75), 6, AMBER, .15)
    dust((0, -.5, 0), (.9, .2, .8), 18, 9, size=.005); sparks((0, -.12, .03), .46, .52, 10, (1, .75, .42), (0, -.6, -.5), .8, .35, 3, size=.004)
    k = lambda t: smooth(0, c, t); q = lambda t: smooth(o - .25, D + .1, t)
    camera(lambda t: vlerp(vlerp((.50, -3.45, -.60), (-.10, -3.30, -.38), k(t)), (-.58, -4.45, -.10), q(t)), lambda t: vlerp(vlerp((.0, 0, -.10), (-.15, 0, -.04), k(t)), (-.62, 0, .26), q(t)), 45, 4.5, lambda t: (lerp(0, -.4, q(t)), -.1, .05),
           shake=.003, seed=11, kick=lambda t: .012 * math.exp(-9 * (t - .46)) if t >= .46 else 0)


def shot_lock(D, E):
    ft, la = E["fit"], E["latch"]; world((.17, .13, .10), .8, (.32, .25, .18)); S, T, XM = .40, .60, .37; zc = T + .36
    land = ft - .32                                                              # the plug door is home while the voice still says "without"
    # shallow bench whose drawer front fills the lower part of the picture
    W2, W3 = mat("wood", (.46, .25, .10), .5, scale=3), mat("wood", (.56, .33, .15), .5, scale=3); box((3.6, 1.26, .08), (0, .0, T - .04), W2, None, .018); box((3.4, 1.08, 1.5), (0, .02, T - .83), woodm(), None, .01)
    for x in (-1.08, -.36, .36, 1.08):
        for z in (T - .245, T - .565):
            box((.67, .035, .28), (x, -.535, z), W3, None, .012); plate(rrect(.60, .21, .02), rrect(.57, .18, .014), .008, BRASS(), None, (x, -.556, z), .002)
            tube([(x - .08, -.552, z + .01), (x - .08, -.60, z), (x + .08, -.60, z), (x + .08, -.552, z + .01)], .013, BRASS()); [bolt((x + a, -.558, z + .01), .018, None, STEEL()) for a in (-.08, .08)]
    prism(rrect(1.72, .84, .06), .012, petrolm(), None, (0, -.12, T + .004), (HALF, 0, 0), .003)
    for x in (-.78, .78): cyl(.020, .012, (x, -.46, T + .014), BRASS(), n=20); cyl(.020, .012, (x, .22, T + .014), BRASS(), n=20)
    # a few tools in front of the models
    lathe([(.001, -.13), (.034, -.125), (.040, -.08), (.032, -.02), (.040, .06), (.030, .10), (.001, .105)], mat("vinyl", (.90, .62, .14), .4), None, (-.50, -.52, T + .048), (0, HALF, .20), n=24); cyl(.011, .30, (-.26, -.471, T + .048), STEEL(), None, (0, HALF, .20), 14)
    gear(.095, .03, 16, BRASS(), None, (.40, -.47, T + .026), (HALF, 0, 0)); cyl(.026, .05, (.40, -.47, T + .036), DARK(), n=20); gear(.060, .03, 12, STEEL(), None, (.565, -.46, T + .026), (HALF, 0, .1))
    for i, x in enumerate((.04, .14)): lathe([(.001, 0), (.018, 0), (.018, .03), (.009, .035), (.009, .10), (.001, .10)], STEEL(), None, (x, -.46 + .03 * i, T + .028), (HALF, 0, i * 1.1), n=12)
    # right: plug door dropping into its sloped frame
    g = empty((XM, -.30, zc), None, (0, HALF, 0)); g.scale = (S, S, S); u = lambda t: clamp((t + .04) / (land + .04))
    push = lambda t: smooth(land + .12, land + .44, t); beat = lambda t: .5 + .5 * math.sin(t * 13)
    r = plug(g, lambda t: -.72 * (1 - u(t) ** 2) - max(0, ring(t - land, .05, 3.4, 7)), .85, squash=lambda t: .045 * math.exp(-6 * (t - land)) * smooth(land - .02, land + .02, t) + .012 * push(t) * beat(t), glow=lambda t: smooth(land, land + .15, t) * (.55 + .45 * push(t)))
    press(r["door"], (-.36, 0, .36), .16, push, .54, .34, 1.05, 1.1)
    def stand(x0):
        for sg in (-1, 1): box((.11, .36, .292), (x0 + sg * .29, -.12, T + .146), petrolm(), None, .012); box((.15, .40, .035), (x0 + sg * .29, -.12, T + .024), BRASS(), None, .008); bolt((x0 + sg * .29, -.306, T + .085), .020)
    stand(XM); stand(-XM)
    # its own small latch hangs slack on the inner post
    s = empty((XM - .29, -.345, zc - .105)); prism([(-.020, .024), (-.026, -.10), (-.062, -.125), (-.055, -.155), (.020, -.150), (.024, .024)], .03, mat("metal", (.62, .65, .67), .4), s, bevel=.005); ycyl(.019, .06, (0, 0, 0), BRASS(), s, 18)
    bake(s, rot=lambda t: (0, .26 * math.sin(t * 5.2) * (1 - .4 * smooth(la, D, t)) + ring(t - land, .3, 2, 3), 0))
    # left: straight edges, no blocks, one big grey latch; the arrows strike together, one strike exactly on the word "lock"
    for sg in (-1, 1): box((.11, .36, .068), (-XM + sg * .29, -.12, zc - .034), petrolm(), None, .006); box((.105, .012, .062), (-XM + sg * .29, -.302, zc - .034), STEEL(), None, .004)
    RATE = 1.45; since = lambda t: ((t - la) * RATE) % 1; pulse = lambda t: smooth(0, .07, since(t)) * math.exp(-4.2 * since(t))
    strain = lambda t: push(t) * (.024 + .012 * smooth(la - .1, la + .1, t) + .078 * pulse(t) + .007 * math.sin(t * 57) * (.5 + pulse(t)))
    hx = -XM - .235; h = empty((hx, -.12, zc - .02)); bake(h, rot=lambda t: (0, strain(t), 0))
    plate(rrect(.46, .13, .012), rrect(.405, .080, .010), .36, doorm(), h, (.235, 0, 0), .004); plate(rrect(.455, .125, .012), rrect(.410, .085, .010), .010, BRASS(), h, (.235, -.183, 0), .002); prism(rrect(.44, .11, .01), .02, petrolm(), h, (.235, .15, 0), bevel=0)
    for x in (.10, .20, .30, .39): box((.012, .31, .095), (x, 0, 0), STEEL(), h, .003)
    for x in (.15, .25, .345): box((.072, .25, .07), (x, .02, 0), woolm(), h, .015)
    for y in (-.13, 0, .13): cyl(.024, .08, (hx - .005, -.12 + y, zc + .060), BRASS(), None, (HALF, 0, 0), 20); box((.07, .06, .055), (hx - .04, -.12 + y, zc + .028), BRASS(), None, .006); box((.10, .06, .012), (.045, y, .071), BRASS(), h, .003)
    # the pawl turns on the post; its toe reaches under the free edge and is all that carries the door
    G = mat("metal", (.60, .63, .66), .36); box((.10, .012, .20), (-XM + .29, -.306, zc - .05), DARK(), None, .005)
    lt = empty((-XM + .29, -.352, zc - .02)); prism([(-.34, -.150), (-.10, -.212), (.074, -.085), (.088, .080), (-.055, .092), (-.098, -.067), (-.34, -.067)], .07, G, lt, bevel=.009)
    box((.20, .19, .055), (-.230, .100, -.0945), G, lt, .006); ycyl(.058, .095, (0, -.01, 0), BRASS(), lt, 32); ycyl(.040, .02, (0, -.062, 0), DARK(), lt, 28); bolt((0, -.076, 0), .026, lt, STEEL())
    for x, z in ((-.29, -.108), (-.13, -.135)): bolt((x, -.040, z), .017, lt)
    bake(lt, rot=lambda t: (0, -1.28 * strain(t), 0))
    for i, x in enumerate((.09, .235, .38)): air((x, -.05, .52), (x, -.05, .067), .03 * i, push, .27, .17, RATE, h, la - .59 / RATE)
    # engineer behind the bench
    f = person((0, .92, .24), hair=(.30, .28, .26), skin=(.70, .42, .29), **ENGINEER); f.arms(lambda t: {"L": (-.95 - .12 * smooth(la - .3, la, t), .30), "R": (-.95, .30)})
    look = lambda t: smooth(land + .10, land + .60, t); bake(f.head, rot=lambda t: (.20 + .05 * push(t) * pulse(t) + .05 * smooth(la - .2, la + .1, t), .10 * smooth(la - .2, la + .2, t), lerp(.45, -.42, look(t))))
    f.brow(lambda t: (-.012 * look(t), lerp(.0, -.38, look(t)))); f.blink((.25, 1.40, 2.80)); bake(f.mouth, scale=lambda t: (1.2 - .45 * look(t), .4, .35))
    for x in (-.105, .105): plate(circ(.085, 32), circ(.070, 32), .014, BRASS(), f.head, (x, -.318, .262), .003)
    box((.05, .012, .012), (0, -.322, .268), BRASS(), f.head, .003)
    # painted cloud board and workshop wall
    stage((.24, .13, .06), (.36, .24, .13), 2.4, -1.0); box((3.3, .05, 2.5), (0, 1.75, 1.72), mat("emit", (.24, .50, .82), emit=.95), None, 0)
    for x in (-1.68, 1.68): box((.10, .10, 2.66), (x, 1.72, 1.72), W2, None, .02)
    for z in (.44, 3.0): box((3.46, .10, .10), (0, 1.72, z), W2, None, .02)
    for x, z, k in ((-.78, 2.28, 1.), (.78, 2.42, .8), (.92, 1.62, .9), (-.95, 1.50, .75), (.05, 2.66, .55)):
        for px, pz, rr in ((-.25, 0, .13), (-.05, .08, .19), (.18, .03, .15), (.33, -.02, .10)): disc(rr * k, .02, cloudm(), None, (x + px * k, 1.70 - .004 * rr, z + pz * k), 32)
        prism(rrect(.70 * k, .16 * k, .07 * k), .02, cloudm(), None, (x + .03 * k, 1.695, z - .06 * k), bevel=0)
    three_lights((0, 0, 1.0), 1.4); area((-1.3, -2.6, 2.4), (-.2, 0, .95), 80, (1, .88, .70), .9); point((0, -.85, 1.30), 3.5, AMBER, .1); area((0, .6, 3.0), (0, 1.7, 1.7), 40, (1, .95, .88), 1.); area((.6, -2.6, .7), (0, -.5, .3), 26, (1, .82, .58), .9)
    l = point((-.20, -.75, zc + .02), 0, (1, .90, .74), .06); bake_energy(l, lambda t: 2.6 * smooth(land + .3, land + .8, t) + 1.6 * push(t) * pulse(t)); dust((0, -.5, 1.4), (.7, .3, .5), 22, 8, size=.005)
    k = lambda t: smooth(.18, .90, t); q = lambda t: smooth(.85, la + .2, t)
    camera(lambda t: vlerp(vlerp((.28, -2.92 - .06 * t, 1.50), (.02, -3.66, 1.36), k(t)), (-.05, -3.45 + .03 * t, 1.18), q(t)), lambda t: vlerp(vlerp((.14, -.12, .99), (.0, -.12, 1.02), k(t)), (-.01, -.12, 1.03), q(t)), 45, 5., lambda t: vlerp((.20, -.30, 1.), (-.10, -.32, .95), k(t)),
           shake=.003, seed=13, kick=lambda t: .012 * math.exp(-8 * (t - land)) if t >= land else .004 * push(t) * pulse(t))


def shot_many(D, E):
    ex, wd = E["exit"], E["wedge"]; world((.20, .16, .12), .85, (.36, .30, .22)); S, X0, Z0, XW, PY = .80, .50, .88, .29, .70
    op = lambda t: .035 * smooth(ex + .22, ex + .36, t) + .965 * smooth(ex + .42, ex + .98, t)
    # the real plug door in section, hidden behind the closed cabin wall until the panel swings away
    g = empty((X0, 0, Z0)); g.scale = (S, S, S)
    dx = lambda t: -.075 * smooth(ex + 1.0, ex + 1.45, t) * (1 - smooth(wd - .26, wd, t))
    r = plug(g, dx, 1.75, rows=(.08,), squash=lambda t: (.045 * math.exp(-5 * (t - wd)) if t >= wd else 0) + .01 * smooth(wd, wd + .2, t), glow=lambda t: smooth(wd - .02, wd + .15, t))
    w = plate(rrect(.34, .46, .15), rrect(.24, .36, .11), .04, gripm(), r["door"], (-.06, .55, .06), .01); w.rotation_euler = (0, 0, HALF)
    prism(rrect(.25, .37, .11), .01, mat("emit", (.40, .64, .92), emit=1.2), r["door"], (-.058, .55, .06), (0, 0, HALF), 0)
    press(r["door"], (-.34, -.10, .12, .36), .03, lambda t: smooth(ex + 1.0, ex + 1.4, t), .30, .17, .50, .95)
    # one continuous cabin wall: in front of the exit, above it, below it and behind it
    L, B = liningm(), BRASS()
    box((.03, 2.6, 2.32), (XW, -2.02, 1.16), L, None, 0); box((.03, .88, .70), (XW, -.28, 1.96), L, None, 0); box((.03, .78, .09), (XW, -.33, .05), L, None, 0); box((.03, 4.46, 2.32), (XW, 2.39, 1.16), L, None, 0)
    box((.012, .014, 1.54), (XW - .018, -.727, .85), B, None, .003); box((.012, .80, .014), (XW - .018, -.325, 1.615), B, None, .003); box((.040, .012, 2.30), (XW, .156, 1.15), B, None, .003)
    for y in (-1.45, -2.15): box((.02, .03, 2.3), (XW - .02, y, 1.15), doorm(), None, .005)
    # the panel with the small emergency exit, flush in that wall, swinging into the cabin and flat against the wall in front
    hp = empty((XW, -.70, 0), None, (0, 0, -HALF)); exit_panel(hp); bake(hp, rot=lambda t: (0, 0, -HALF + (HALF + 1.45) * op(t)))
    exit_sign((XW - .030, -.34, 1.77), (0, 0, -HALF)); point((.02, -.42, 1.72), 1.2, (.25, 1., .50), .08)
    # passenger in the window seat, shoulder against the wall
    seat((-.10, PY + .02, 0)); f = sit(person((-.10, PY, 0), **HERO)); f.arms(lambda t: {"L": (-.85, .10), "R": (-.80 - .35 * smooth(ex + 1.0, ex + 1.4, t) + .30 * smooth(wd - .3, wd + .1, t), .08)})
    turn = lambda t: smooth(ex - .50, ex, t)
    bake(f.head, rot=lambda t: (.04 + .08 * smooth(ex + 1.2, ex + 1.8, t), .05 * math.sin(t * 1.9), -.34 + .10 * math.sin(t * 2.4) * (1 - turn(t)) + 1.22 * turn(t) - .16 * smooth(ex + .5, ex + .8, t) + .10 * smooth(wd - .1, wd + .2, t)))
    f.brow(lambda t: (.03 * turn(t) + .015 * smooth(wd, wd + .2, t), .12)); f.blink((.3, ex - .3, 2.55, 4.1), wide=lambda t: 1 + .15 * smooth(ex + .5, ex + .8, t) * (1 - smooth(wd + .3, wd + .6, t)))
    strap([[(-.34, PY - .16, .44), (-.22, PY - .26, .53), (-.10, PY - .28, .55), (.02, PY - .26, .53), (.14, PY - .16, .44)]], .06, mat("vinyl", (.12, .16, .20), .7), across=(0, 0, 1)); box((.09, .03, .065), (-.10, PY - .295, .55), STEEL(), None, .012)
    # cabin beyond
    box((4.4, 8.6, .08), (-1.75, .9, -.04), mat("concrete", (.12, .30, .34), .9, scale=9), None, 0); box((3.9, .1, 3.2), (-1.47, 4.6, 1.3), mat("paint", (.70, .50, .30), .5), None, 0); box((.8, .05, 1.8), (-1.0, 4.52, .95), woodm(), None, .02)
    box((3.9, 6.0, .06), (-1.62, 1.65, 2.33), doorm(), None, 0); fx = XW - .015
    for y in (1.30, 2.05, 2.80, 3.55):
        w = plate(rrect(.40, .54, .17), rrect(.28, .42, .12), .05, gripm(), None, (fx - .01, y, 1.18), .01); w.rotation_euler = (0, 0, HALF); prism(rrect(.29, .43, .12), .012, mat("emit", (.40, .64, .92), emit=1.5), None, (fx - .012, y, 1.18), (0, 0, HALF), 0)
        box((.03, .03, 2.2), (fx - .01, y + .375, 1.1), doorm(), None, .006)
    box((.03, .03, 1.8), (fx - .01, .90, .95), doorm(), None, .006); box((.05, 4.3, .06), (fx - .02, 2.45, .62), doorm(), None, .012)
    box((.46, 3.6, .36), (.03, 2.75, 2.08), doorm(), None, .10); [box((.03, .82, .22), (-.21, 1.42 + i * .90, 2.08), liningm(), None, .02) for i in range(4)]; [box((.02, .12, .03), (-.232, 1.42 + i * .90, 2.0), BRASS(), None, .005) for i in range(4)]
    box((.10, 4.2, .03), (-.55, 2.3, 2.28), mat("emit", (1, .80, .52), emit=4.), None, .005)
    for y in (1.82, 2.95): seat((-.10, y, 0)); seat((-.85, y, 0))
    seat((-.85, PY + .02, 0)); f2 = sit(person((-.85, 1.80, 0), (.16, .40, .30), hair=(.42, .25, .10), simple=True)); f2.pose((-.8, .1), (-.8, .1)); f3 = sit(person((-.10, 2.93, 0), (.35, .28, .48), style="bun", simple=True)); f3.pose((-.8, .1), (-.8, .1))
    sky(7, 26, 16, 1); clouds(3.4, (.2, 1.0, 1.7, .6), .6, .7, 0, 5, 3.4)
    three_lights((.1, 0, 1.0), 1.4); area((-.9, -2.4, 1.9), (.3, .1, 1.0), 52, (1, .88, .70), .8); area((-2.3, -.9, 1.5), (0, .3, 1.0), 44, (.62, .80, 1), 1.2); area((-1.0, 2.2, 2.1), (-.1, .7, 1.3), 46, (1, .74, .48), .7)
    point((-.55, 1.35, 1.9), 16, AMBER, .2); point((-.5, 3.0, 1.9), 16, AMBER, .2)
    l = point((.20, -.22, Z0 + .46), 0, (1, .50, .26), .05); bake_energy(l, lambda t: 1.0 * smooth(ex + .8, ex + 1.2, t) + 1.6 * smooth(wd, wd + .15, t)); dust((-.2, -.2, 1.1), (.5, .4, .7), 24, 12, size=.005)
    k = lambda t: smooth(0, ex + .5, t); q = lambda t: smooth(ex + .55, wd - .15, t); z = lambda t: smooth(wd - .4, D + .2, t)
    camera(lambda t: vlerp(vlerp(vlerp((-1.82, -3.30, 1.50), (-1.72, -3.08, 1.44), k(t)), (-.76, -2.42, 1.27), q(t)), (-.68, -2.20, 1.22), z(t)),
           lambda t: vlerp(vlerp(vlerp((.11, .02, .96), (.13, .02, .98), k(t)), (.14, .10, .81), q(t)), (.16, .10, .81), z(t)), 45, 4.5, lambda t: vlerp((.05, .20, 1.15), (.38, 0, 1.15), q(t)),
           shake=.003, seed=15, kick=lambda t: .010 * math.exp(-8 * (t - wd)) if t >= wd else 0)


def shot_close(D, E):
    hd, br = E["handle"], E["breath"]; d = hook_set(D, True); S = 2.2
    # passenger beside the door, in the same scale as the handle; once out of the picture the figure sinks away so that its shadow leaves the door and the light matches the hook
    g = empty((-1.02, -1.55, -2.10), None, (0, 0, 1.05)); g.scale = (S, S, S); bake(g, loc=lambda t: (-1.02, -1.55, -2.10 - 5 * smooth(D - .95, D - .25, t)))
    seat((0, .02, 0), 0, g); f = sit(person((0, 0, 0), parent=g, **HERO))
    look = lambda t: smooth(hd - .35, hd + .10, t) * (1 - smooth(1.25, 1.65, t)); inh = lambda t: smooth(br - .65, br, t) * (1 - smooth(br + .15, br + .85, t))
    bake(f.body, loc=lambda t: (0, 0, .5 + .035 * inh(t)), rot=lambda t: (-.07 * inh(t), 0, 0), scale=lambda t: (1 + .09 * inh(t), 1 + .13 * inh(t), 1 + .04 * inh(t)))
    bake(f.head, rot=lambda t: (.04 - .16 * inh(t), .04 * math.sin(t * 2.1), .15 + .85 * look(t))); f.brow(lambda t: (.03 * look(t) + .035 * inh(t), .22 * look(t)))
    f.blink((.12, 1.45, br - .05, br + .05, br + .15), wide=lambda t: 1 + .12 * look(t)); bake(f.mouth, scale=lambda t: (1.2 - .35 * inh(t), .4, .35 + .65 * inh(t)))
    f.arms(lambda t: (-.85 - .10 * inh(t), .12 + .22 * inh(t)))
    strap([[(-.24, -.12, .44), (-.13, -.25, .53), (0, -.275, .55), (.13, -.25, .53), (.24, -.12, .44)]], .06, mat("vinyl", (.12, .16, .20), .7), g, across=(0, 0, 1)); box((.09, .03, .065), (0, -.29, .55), STEEL(), g, .012)
    # floor, ceiling light, pocket and folded table beside the door
    box((12, 8, .12), (0, -3.6, -1.86), mat("concrete", (.12, .30, .34), .9, scale=5), None, 0); box((2.5, .16, .06), (.04, -.10, -1.79), BRASS(), None, .015); box((11, 1.0, .10), (0, -.5, 2.75), doorm(), None, .04)
    box((.90, .10, .70), (2.05, -.09, -.75), mat("vinyl", (.10, .30, .40), .7), None, .05); box((.80, .06, .30), (2.05, -.15, -.88), BRASS(), None, .02); box((.80, .08, 1.0), (2.05, -.08, .55), woodm(), None, .04)
    # air leaning on the door: slanted arrows round the handle and beside the vermilion blocks; then the hand comes back exactly as in the first frame
    on = lambda t: smooth(1.2, br - .2, t) * (1 - smooth(D - .55, D - .08, t))
    for i, (a, b) in enumerate(slants()): air_slant(a, b, i * .37, on, .42, .16, .95)
    for i, z in enumerate((.45, -.45, 1.30)): air_slant((1.68, -.70, z + .24), (.79, -.016, z), i * .35 + .15, on, .50, .21, .95, None, .13)
    grab = lambda t: smooth(D - 1.05, D - .50, t); hold = lambda t: smooth(D - .52, D - .30, t)
    turn_handle(d, lambda t: tug(t - D) * hold(t), lambda t: .10 * max(0, tug(t - D)) * hold(t))
    hand = empty((0, 0, 0), empty((GRIPX, GRIPY, 0), d["handle"])); grip_hand(hand)
    bake(hand, loc=lambda t: (-.95 * (1 - grab(t)), -.60 * (1 - grab(t)) - .16 * math.sin(math.pi * grab(t)), -1.5 * (1 - grab(t))), rot=lambda t: (.35 * (1 - grab(t)), 0, 0))
    show_from(hand, 0)
    lean = lambda t: on(t) * (.006 + .005 * math.sin(t * 9)); bake(d["root"], loc=lambda t: (0, lean(t), 0))
    # extra light on the figure and the blocks, gone by the last frame so that the light matches the hook
    fade = lambda t: 1 - smooth(D - 1.3, D - .15, t)
    for p, q, e, c in (((1.2, -4.6, 2.4), (-.9, -1.5, .4), 210, (1, .88, .72)), ((-3.4, -3.4, 1.8), (-.9, -1.5, .3), 120, (.62, .80, 1)), ((2.4, -2.8, 1.6), (1.0, 0, .2), 80, (1, .84, .62))):
        l = area(p, q, 0, c, 1.3); bake_energy(l, lambda t, e=e: e * fade(t))
    l = point((1.30, -.45, .1), 0, (1, .50, .25), .08); bake_energy(l, lambda t: 5 * on(t) * fade(t)); dust((0, -1.0, .3), (1.2, .7, 1.), 16, 3, size=.005)
    j = lambda t: smooth(0, br, t); k1 = lambda t: smooth(br - .45, br + .75, t); k2 = lambda t: smooth(br + .45, D, t)
    mix = lambda a, a2, b, c, t: vlerp(vlerp(vlerp(a, a2, j(t)), b, k1(t)), c, k2(t))
    camera(lambda t: mix((1.75, -6.7, .95), (1.45, -6.0, .75), (.95, -4.4, .45), CAM0, t), lambda t: mix((-.52, -.8, .12), (-.48, -.8, .16), (.38, 0, .10), AIM0, t), 45, 4., lambda t: mix((-.7, -1.7, .7), (-.7, -1.7, .7), (.5, 0, .2), FOC0, t), shake=.0015, seed=1)

def air_slant(a, b, ph, on, L=.38, w=.14, rate=.85, parent=None, r=.095):
    """Slim see-through arrow gliding in obliquely from a to b, so that shaft and head show in profile; a ripple spreads on the skin where it presses."""
    m = own("airslant", (.60, .85, 1.), .66, .55, .35); h = L * .42
    o = lathe([(.001, -L), (w * .20, -L), (w * .23, -L * .75), (w * .22, -h), (w * .5, -h - .02 * w), (.001, 0)], m, parent, a, aim(tuple(q - p for p, q in zip(a, b))), n=24, sharp=True)
    o.visible_shadow = False
    def st(t): return (t * rate + ph) % 1
    def scl(t):
        u = st(t); e = max(.001, clamp(on(t)) * min(1, u * 8, (1 - u) * 7)); q = smooth(.54, .68, u) * (1 - .5 * smooth(.70, .86, u))
        return (e * (1 + .22 * q), e * (1 + .22 * q), e * (1 - .28 * q))
    bake(o, loc=lambda t: vlerp(a, b, smooth(0, .60, st(t))), scale=scl)
    def rip(t, k):
        u = st(t); e = clamp(on(t)) * smooth(.52 + k * .08, .56 + k * .08, u) * (1 - smooth(.90, 1., u))
        s = max(.001, e * (.35 + 1.0 * smooth(.52 + k * .08, .92, u) - .45 * k)); return (s, max(.001, e), s)
    for k in (0, 1):
        c = plate(circ(r, 36), circ(r * (.86 - .08 * k), 36), .008, m, parent, (b[0], b[1] - .004, b[2]), 0); c.visible_shadow = False
        bake(c, scale=lambda t, k=k: rip(t, k))
    return o

def slants():
    """Arrow paths (start, landing point) round the handle: over the upholstered pad from the upper left, on the bare skin from below and from the right."""
    return [((-.66, -.66, 1.16), (-.40, -.050, .50)), ((.12, -.62, -1.10), (.02, -.016, -.35)), ((1.00, -.50, -.56), (.44, -.016, -.37)),
            ((-1.05, -.50, .82), (-.46, -.050, .74)), ((.46, -.60, -1.12), (.25, -.016, -.39)), ((-.24, -.66, 1.06), (-.29, -.050, .36))]

def exit_sign(loc, rot):
    """Green emergency exit sign with a running figure and a doorway, no lettering. Faces local -Y."""
    e = empty(loc, None, rot); G, W = mat("emit", (.02, .42, .17), emit=1.5), mat("emit", (.90, 1., .92), emit=1.7)
    box((.46, .035, .25), (0, .004, 0), STEEL(), e, .012); prism(rrect(.42, .21, .025), .012, G, e, (0, -.018, 0), bevel=0)
    disc(.021, .006, W, e, (-.030, -.027, .066), 20)
    for sx, sz, x, z, r in ((.034, .075, -.045, .014, .30), (.062, .020, -.026, -.030, .45), (.019, .050, -.004, -.060, .10), (.085, .020, -.082, -.050, -.70), (.056, .015, -.012, .026, .45), (.052, .015, -.076, .020, -.55)):
        box((sx, .006, sz), (x, -.027, z), W, e, 0, (0, r, 0))
    plate(rrect(.10, .165, .008), rrect(.068, .133, .005), .006, W, e, (.120, -.027, 0), 0)
    for x in (-.215, .215): bolt((x, -.016, 0), .009, e)
    return e

def exit_panel(parent):
    """Wall panel carrying the small emergency exit as seen from the seat: seam, window, pull handle under its flap. Hinge at the origin, panel towards local -X, cabin side local -Y."""
    x0 = -.38
    box((.76, .03, 1.50), (x0, 0, .85), liningm(), parent, .004)
    plate(rrect(.65, 1.27, .105), rrect(.60, 1.22, .085), .014, rubberm(), parent, (x0, -.018, .86), .003)
    prism(rrect(.60, 1.22, .085), .016, doorm(), parent, (x0, -.020, .86), bevel=.004)
    # pull handle in its recess, flap tilted up over it
    prism(rrect(.30, .125, .03), .006, deepm(), parent, (x0, -.030, 1.383), bevel=0)
    plate(rrect(.33, .155, .04), rrect(.29, .115, .028), .014, STEEL(), parent, (x0, -.032, 1.383), .003)
    tube([(x0 - .10, -.030, 1.375), (x0 - .10, -.072, 1.368), (x0 + .10, -.072, 1.368), (x0 + .10, -.030, 1.375)], .016, BRASS(), parent)
    box((.27, .010, .085), (x0, -.066, 1.432), STEEL(), parent, .004, (-.9, 0, 0)); cyl(.009, .28, (x0, -.036, 1.458), BRASS(), parent, (0, HALF, 0), 12)
    # window
    plate(rrect(.33, .44, .14), rrect(.23, .34, .10), .036, gripm(), parent, (x0, -.036, 1.065), .010)
    prism(rrect(.24, .35, .10), .008, mat("emit", (.40, .64, .92), emit=1.3), parent, (x0, -.031, 1.065), bevel=0)
    # upholstered lower pad
    prism(rrect(.44, .40, .06), .024, mat("vinyl", (.60, .36, .17), .7), parent, (x0, -.034, .56), bevel=.008)
    for x in (-.13, .13):
        for z in (.46, .66): ball(.013, (x0 + x, -.048, z), BRASS(), parent, (1, .5, 1), n=12)
    for x in (-.735, -.025):
        for z in (.16, .60, 1.10, 1.54): bolt((x, -.018, z), .010, parent, STEEL())
    for z in (.30, .85, 1.40): cyl(.016, .13, (0, -.008, z), BRASS(), parent, n=16)
