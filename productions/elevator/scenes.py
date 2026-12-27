"""FAILSAFE #1: the elevator. One function per shot; camera looks towards +Y, Z is up."""
import math, random
from kit import *
import bpy

def bpy_get(n): return bpy.data.objects[n]

WALNUT, IVORY, TEAL = (.20, .075, .028), (.72, .60, .43), (.02, .16, .18)
HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), style="short", shirt=(.8, .75, .65))

# ---------------------------------------------------------------- shared sets
def rail(x, z0, z1, parent=None, y=.1):
    h = z1 - z0; zc = (z0 + z1) / 2
    box((.035, .16, h), (x, y - .06, zc), STEEL(), parent, .004); box((.16, .03, h), (x, y + .03, zc), STEEL(), parent, .004)

def shaft(z0, z1, parent=None, w=1.42, lamps=True):
    C, S = mat("concrete", (.10, .135, .15), .85, scale=3), mat("concrete", (.30, .27, .23), .8, scale=5)
    h, zc = z1 - z0, (z0 + z1) / 2
    box((w * 2 + .1, .15, h), (0, 1.15, zc), C, parent, 0)
    for sg in (-1, 1):
        box((.22, 1.9, h), (sg * (w + .11), .2, zc), C, parent, 0)
        rail(sg * 1.19, z0, z1, parent)
    z = math.ceil(z0 / 3.2) * 3.2
    while z < z1:
        for sg in (-1, 1):
            box((3, 1.9, .24), (sg * (w + 1.6), .2, z), S, parent, .02)
            box((.22, .25, .07), (sg * 1.32, .12, z + .9), DARK(), parent); box((.22, .25, .07), (sg * 1.32, .12, z + 2.3), DARK(), parent)
            box((3, .1, 3), (sg * (w + 1.6), 1.1, z + 1.6), mat("paint", TEAL, .6), parent, 0)
        box((1.5, .06, 2.2), (0, 1.06, z + 1.22), mat("metal", (.35, .28, .2), .4), parent, .02)
        box((.015, .02, 2.2), (0, 1.02, z + 1.22), DARK(), parent, 0)
        if lamps:
            for sg in (-1, 1):
                box((.05, .1, .34), (sg * 1.385, -.45, z + 1.7), mat("emit", AMBER, emit=9), parent, .02)
                point((sg * 1.22, -.5, z + 1.7), 16, AMBER, .1, parent)
        z += 3.2

def car(parent=None, light=55, glow=False):
    """Dollhouse cabin, open at the front. Floor at z=0, inner size 1.9 x 1.4 x 2.3."""
    r = empty((0, 0, 0), parent)
    W, T, F = mat("wood", WALNUT, .35, scale=3), BRASS(), mat("paint", (.028, .06, .07), .45)
    box((2.06, 1.5, .12), (0, .1, -.06), F, r); box((2.06, 1.5, .10), (0, .1, 2.36), F, r)
    for i in range(8):
        for j in range(6):
            box((.24, .24, .012), (-.84 + i * .24, -.5 + j * .24, .004), mat("paint", IVORY if (i + j) % 2 else (.05, .10, .11), .22), r, .004)
    for i in range(4): box((.455, .05, 1.28), (-.705 + i * .47, .80, 1.52), W, r, .012); box((.455, .05, .74), (-.705 + i * .47, .80, .47), W, r, .012)
    box((1.95, .03, 2.3), (0, .84, 1.15), mat("paint", (.10, .05, .02), .5), r, 0); box((1.9, .02, .02), (0, .775, .855), T, r, .004)
    for sg in (-1, 1):
        box((.06, 1.42, 2.3), (sg * .99, .12, 1.15), mat("paint", IVORY, .5), r); box((.075, .06, 2.42), (sg * .99, -.62, 1.15), T, r, .012)
        cyl(.022, 1.5, (0, .70, .93), T, r, (0, math.pi / 2, 0)) if sg > 0 else None
        cyl(.018, .1, (sg * .6, .745, .93), T, r, (math.pi / 2, 0, 0))
    box((.05, .3, .7), (.945, .1, 1.3), T, r)
    for k in range(6): cyl(.032, .03, (.912, .04 + .12 * (k % 2), 1.08 + .13 * (k // 2)), mat("emit", (1, .8, .45), emit=3), r, (0, math.pi / 2, 0), 16)
    box((1.3, .8, .03), (0, .12, 2.295), mat("emit", (1, .80, .55), emit=7), r, .01)
    area((0, .1, 2.26), (0, .1, 0), light, (1, .78, .52), 1.2, r, .8)
    # steel sling, crosshead, safety boxes with vermilion wedges
    for sg in (-1, 1):
        box((.07, .22, 2.95), (sg * 1.075, .1, 1.25), DARK(), r)
        box((.26, .34, .34), (sg * 1.13, .1, -.27), DARK(), r, .02)
        prism([(0, -.62), (sg * .15, -.62), (sg * .10, -.12), (0, -.12)][::(1 if sg > 0 else -1)], .42, mat("emit", (1, .035, .002), emit=1.5) if glow else SAFE(), r, (sg * 1.10, .06, 0), bevel=.012)
        box((.14, .2, .16), (sg * 1.15, .1, 2.68), DARK(), r, .02)
    box((2.3, .26, .2), (0, .1, 2.72), DARK(), r, .02); box((2.3, .24, .16), (0, .1, -.2), DARK(), r, .02)
    for x in (-.8, -.4, 0, .4, .8): cyl(.03, .03, (x, -.04, 2.72), T, r, (math.pi / 2, 0, 0), 6)
    return r

def whip(x, z0, z1, side, y=.1, n=150):
    """Path of a rope recoiling after snapping at its lower end."""
    out = []
    for i in range(n):
        k = i / (n - 1); u = k * k
        out.append((x + side * (.85 * u * math.sin(k * 9)), y - .5 * u * math.sin(k * 7 + 1), lerp(z1, z0 + 1.6, k) + .25 * u * math.sin(k * 12)))
    return out

def snap_rope(x, z0, z1, t0, side, m, y=.1, stub_parent=None, stub=True):
    """Rope anchored high at z1, breaking just above z0 at t0; leaves a frayed stub on the car."""
    p0 = [(x, y, lerp(z1, z0 - .02, i / 149)) for i in range(150)]
    o = rope([p0, whip(x, z0 + .3, z1, side, y), whip(x, z0 + .5, z1, -side * .7, y)], m, .032)
    bake_keys(o, [lambda t: smooth(t0, t0 + .16, t) * (.55 + .45 * math.cos(max(0, t - t0) * 7) * math.exp(-max(0, t - t0))),
                  lambda t: smooth(t0 + .1, t0 + .4, t) * (.45 - .45 * math.cos(max(0, t - t0) * 7) * math.exp(-max(0, t - t0)))])
    if not stub: return
    st = rope([line((0, 0, -.02), (0, 0, .27))], m, .032, stub_parent); st.location = (x, y, z0); bake(st, scale=lambda t: (1, 1, 1) if t >= t0 else (0, 0, 0))
    for k in range(5):
        a = k * 1.257; e = capsule(.008, .004, .11, (x, y, z0 + .26), m, stub_parent, (math.pi + .5 * math.sin(a), .5 * math.cos(a), 0), 8)
        bake(e, scale=lambda t: (1, 1, 1) if t >= t0 else (0, 0, 0))

def key_lights(z=1.2, e=1.):
    area((-3.2, -4.5, z + 2.2), (0, 0, z), 260 * e, (1, .80, .60), 2)
    area((3.6, -3.2, z + .4), (0, 0, z), 130 * e, (.30, .62, .85), 2.4)
    area((0, .9, z + 5), (0, .3, z), 120 * e, (.45, .8, 1), 1.2)

def phone(parent, loc=(0, -.07, -.38), rot=(1.1, 0, 0)):
    p = empty(loc, parent, rot); box((.13, .02, .24), (0, 0, 0), mat("paint", (.02, .02, .025), .2), p, .009)
    box((.115, .004, .21), (0, .011, 0), mat("emit", (.45, .8, 1), emit=3), p, 0); return p

def sky_glow(m):
    """Low sun through hall glass: warm radial gradient, no flat backdrop."""
    n, L = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    for k in list(b.inputs["Base Color"].links): L.remove(k)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    tc, mp, gr, cr = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexGradient"), n.new("ShaderNodeValToRGB")
    gr.gradient_type = "SPHERICAL"; mp.inputs["Location"].default_value = (.28, 0, -.02); mp.inputs["Scale"].default_value = (.045, 0, .045)
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], gr.inputs[0]); L.new(gr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Emission Color"])
    e = cr.color_ramp.elements; e[0].color, e[1].color = (.045, .085, .10, 1), (1, .62, .28, 1); x = e.new(.5); x.color = (.36, .17, .085, 1); b.inputs["Emission Strength"].default_value = 1.5

# ---------------------------------------------------------------- shots
def shot_hook(D, E):
    world(); shaft(-3, 9.4); t0 = E["snap"]
    jolt = lambda t: -.26 * smooth(t0, t0 + .11, t) + ring(t - t0 - .1, .11, 3.0, 2.6)
    c = car(); bake(c, loc=lambda t: (0, 0, jolt(t)), rot=lambda t: (0, ring(t - t0, .035, 1.6, 1.6), 0))
    for i, x in enumerate((-.5, -.3, -.1, .1, .3, .5)):
        if i == 3: snap_rope(x, 2.82, 9, t0, -1, STEEL(), stub_parent=c)
        else: o = rope([line((x, .1, 2.7), (x, .1, 9))], STEEL(), .032); bake(o, loc=lambda t: (0, 0, jolt(t) * .5))
    h = Figure((0, .12, .01), parent=c, **HERO); phone(h.arm["R"])
    up = lambda t: smooth(t0 + .05, t0 + .3, t)
    sh = lambda t: smooth(E["shrug"], E["shrug"] + .35, t)
    h.arms(lambda t: {"L": (lerp(lerp(-.1, -.5, up(t)), -.75, sh(t)), lerp(lerp(.2, 1.9, up(t)) + ring(t - t0 - .2, .3, 2.5, 2), 1.05, sh(t))), "R": (lerp(lerp(-1.35, -1.0, up(t)), -.75, sh(t)), lerp(lerp(.05, .9, up(t)), 1.05, sh(t)))})
    bake(h.head, rot=lambda t: (lerp(lerp(.10, -.40, smooth(E["look"], E["look"] + .22, t)), .02, sh(t)) + .04 * wob(t, 3, 2), .16 * sh(t), .1 * wob(t, 4, 1) + .3 * math.sin(clamp((t - E["shrug"] + .45) / .5) * math.pi)))
    bake(h.body, loc=lambda t: (0, 0, .5 - .09 * math.exp(-((t - t0 - .15) / .12) ** 2)), rot=lambda t: (0, ring(t - t0, .13, 1.6, 1.8), 0))
    h.blink([t0 + .02, D * .72], lambda t: lerp(1, 1.28, up(t))); h.brow(lambda t: (.045 * up(t), .4 * up(t)))
    bake(h.mouth, scale=lambda t: vlerp((1.2, .4, .35), (.9, .5, 1.25), up(t)))
    sparks((.1, .05, 3.05), t0, t0 + .08, 60, speed=1.5, spread=1.1, seed=2)
    dust((0, -.7, 1.8), (1.6, .9, 2.4), 60); key_lights()
    k = lambda t: smooth(t0 + .5, D, t); w = lambda t: smooth(t0 + .14, t0 + .62, t)
    camera(lambda t: vlerp((.75 - .3 * t, -1.95, 3.25), vlerp((.55, -5.3, 1.95), (.25, -3.9, 1.65), k(t)), w(t)), lambda t: vlerp((.08, .1, 3.42), vlerp((0, .1, 1.5), (0, .1, 1.28), k(t)), w(t)), 42, 2.6,
           lambda t: vlerp((.1, .1, 3.3), (0, 0, 1.3), w(t)), kick=lambda t: .09 * math.exp(-4.5 * (t - t0)) if t >= t0 else 0)

def shot_ropes(D, E):
    world(); shaft(-3, 12.6, lamps=False)
    s = E["snaps"]; bump = lambda t: sum(ring(t - x, .035, 4, 5) for x in s) - .012 * sum(smooth(x, x + .1, t) for x in s)
    c = car(); bake(c, loc=lambda t: (0, 0, bump(t)), rot=lambda t: (0, sum(ring(t - x, .018, 2, 3) for x in s), 0))
    xs, order = (-.5, -.3, -.1, .1, .3, .5), {0: 0, 5: 1, 2: 2, 4: 3, 1: 4}
    for i, x in enumerate(xs):
        lathe([(.045, 0), (.06, .02), (.06, .1), (.036, .16)], BRASS(), c, (x, .1, 2.80), n=20)
        if i in order:
            snap_rope(x, 2.93, 9.6, s[order[i]], 1 if x > 0 else -1, STEEL(), stub_parent=c)
            sparks((x, .05, 3.2), s[order[i]], s[order[i]] + .05, 22, speed=1.4, spread=1.1, seed=i)
        else:
            o = rope([line((x, .1, 2.85), (x, .1, 9.6))], STEEL(), .036); bake(o, loc=lambda t: (0, 0, bump(t) * .5))
    dust((0, -.6, 3.8), (1.4, .8, 1.6), 50); key_lights(1.2, .8)
    h = Figure((0, .12, .01), parent=c, **HERO); h.arms(lambda t: (-.1, .35 + .3 * sum(math.exp(-4 * (t - x)) for x in s if t >= x))); h.head.rotation_euler = (-.38, 0, 0); h.blink([s[1], s[3]], lambda t: 1.2); h.brow(lambda t: (.04, .35)); h.mouth.scale = (.9, .5, 1.0)
    area((-2.6, -2.6, 5.4), (0, .1, 3.2), 190, (1, .72, .46), 1.2); area((2.4, -2, 3), (0, .1, 3.6), 85, (.3, .65, .9), 1.5); area((0, -.2, 8.5), (0, .1, 3), 150, (.6, .85, 1), .8)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp(vlerp((-1.2, -3.0, 2.9), (.55, -2.7, 3.2), smooth(0, s[0], t)), (.5, -7.0, 2.6), smooth(s[2], D + .3, t)), lambda t: vlerp((0, .1, 3.50), (.05, .1, 1.62), smooth(s[2], D + .3, t)), 40, 2.4,
           lambda t: (.1, .06, lerp(3.1, 2.2, smooth(s[2], D, t))), kick=lambda t: sum(.022 * math.exp(-7 * (t - x)) for x in s if t >= x))

def shot_fall(D, E):
    world(); t0 = E["snap"]; g = lambda t: 5.6 * max(0, t - t0) ** 2     # the shaft rushes up past a framed car
    sh = empty(); shaft(-42, 9.6, sh); bake(sh, loc=lambda t: (0, 0, g(t)))
    v = lambda t: smooth(t0, t0 + .5, t)
    c = car(); bake(c, loc=lambda t: (.02 * v(t) * wob(t, 1, 9), 0, .03 * v(t) * wob(t, 2, 8)), rot=lambda t: (0, .02 * v(t) * wob(t, 5, 5), 0))
    r = rope([line((.1, .1, 2.8), (.1, .1, 9.4)), list(reversed(whip(.1, 3.1, 9.4, 1, n=len(line((.1, .1, 2.8), (.1, .1, 9.4))))))], STEEL(), .036, sh)
    bake_keys(r, [lambda t: smooth(t0, t0 + .15, t)])
    [rope([line((x, .1, 2.78), (x, .1, 3.02))], STEEL(), .034, c) for x in (-.5, -.3, -.1, .1, .3, .5)]
    h = Figure((0, .1, .01), parent=c, **HERO)
    bake(h.root, loc=lambda t: (0, .1, .01 + .34 * smooth(t0 + .15, D, t)), rot=lambda t: (0, .22 * v(t) * math.sin(t * 2.4), 0))
    h.arms(lambda t: (lerp(-.1, -.3, v(t)), lerp(.25, 2.35, v(t)) + .25 * v(t) * math.sin(t * 13)))
    h.blink([], lambda t: lerp(1.05, 1.35, v(t))); h.brow(lambda t: (.05 * v(t), .45 * v(t))); bake(h.head, rot=lambda t: (lerp(-.35, .05, v(t)), .06 * wob(t, 8, 4), 0))
    bake(h.mouth, scale=lambda t: vlerp((1, .4, .35), (1.25, .5, 1.9), v(t)))
    p = phone(c, (.5, -.25, .9)); bake(p, loc=lambda t: (.31 + .25 * v(t), -.03 - .25 * v(t), .58 + 1.0 * smooth(t0 + .1, D + .2, t)), rot=lambda t: (.15 + 3 * v(t) * t, v(t) * t * 2, .3 * v(t)))
    sparks((.1, .05, 3.0), t0, t0 + .05, 30, speed=1.5, spread=1.1, seed=5); key_lights()
    k = lambda t: smooth(t0 - .2, D, t)
    camera(lambda t: vlerp((-.5, -5.6, 2.3), (-.25, -4.3, .55), k(t)), lambda t: vlerp((0, .1, 1.9), (0, .1, 1.42), k(t)), 38, 2.5,
           lambda t: (0, 0, 1.3), shake=.012, kick=lambda t: .02 * v(t))

def shot_governor(D, E):
    world((.01, .035, .05)); tr, cl = E["trip"], E["clamp"]
    W = mat("paint", (.02, .12, .14), .35)
    # angular speed: idles, runs away, then stops dead when the jaw bites
    sp = lambda t: 2.2 + 17 * smooth(D * .12, tr, t) if t < cl else 19.2 * max(0, 1 - (t - cl) / .14)
    ang, a = {}, 0.
    for f in range(-2, 2000):
        ang[f] = a; a += sum(sp((f + i / 8) / 24) for i in range(8)) / 8 / 24
    A = lambda t: -ang[max(-2, round(t * 24))]
    out = lambda t: smooth(D * .15, tr, t)
    box((5.4, .3, 6), (0, 1.0, 0), mat("concrete", (.09, .13, .145), .85, scale=3), None, 0)
    for z in (-1.75, 1.75): box((5, .12, .2), (0, .8, z), DARK())
    box((2.9, 1.0, .16), (0, .2, -1.52), DARK())
    for sg in (-1, 1): prism([(-.16, -1.45), (.16, -1.45), (.1, .12), (-.1, .12)], .1, W, loc=(0, .2 + sg * .3, 0))
    w = empty((0, .2, 0))
    def ringp(r0, r1, d, m, y=0): return lathe([(r0, -d), (r1, -d), (r1, -d * .45), (r1 - .07, 0), (r1, d * .45), (r1, d), (r0, d), (r0, -d)], m, w, (0, y, 0), (math.pi / 2, 0, 0), n=72)
    for i in range(72): pass
    lathe([(.86, -.12), (1.10, -.12), (1.10, -.07), (1.02, 0), (1.10, .07), (1.10, .12), (.86, .12), (.86, -.12)], STEEL(), w, (0, 0, 0), (math.pi / 2, 0, 0), n=80)
    for i in range(5):
        q = 2 * math.pi * i / 5; box((.13, .1, .78), (.5 * math.sin(q), 0, .5 * math.cos(q)), W, w, .03, (0, q, 0))
    cyl(.2, .3, (0, 0, 0), BRASS(), w, (math.pi / 2, 0, 0)); cyl(.07, .5, (0, 0, 0), STEEL(), w, (math.pi / 2, 0, 0))
    for sg in (0, math.pi):                         # vermilion fly-weights, pivoted on the spokes, thrown outwards
        pv = empty((.52 * math.cos(sg), -.2, .52 * math.sin(sg)), w, (0, -sg, 0)); q = empty((0, 0, 0), pv)
        prism([(-.14, -.1), (.12, -.13), (.27, .15), (.25, .5), (.08, .72), (-.08, .66), (.04, .42), (-.02, .14)], .14, SAFE(), q, bevel=.025)
        cyl(.055, .22, (0, 0, 0), BRASS(), q, (math.pi / 2, 0, 0), 24)
        bake(q, rot=lambda t: (0, lerp(-.42, .30, out(t)) + .03 * out(t) * math.sin(t * 40), 0))
    bake(w, rot=lambda t: (0, A(t), 0))
    lathe([(1.30, -.05), (1.42, -.05), (1.42, .05), (1.30, .05), (1.30, -.05)], DARK(), None, (0, .42, 0), (math.pi / 2, 0, 0), n=80)
    # rope over the wheel; its lay visibly travels, then freezes
    m = mat("paint", VERMILION, .32)
    L = lambda t: 1.06 * A(t)
    def lay(sg):
        g = empty((sg * 1.06, .2, 0)); rope([line((0, 0, 0), (0, 0, -4.4))], m, .05, g); return g
    pitch = .03 / .055 / 6      # one strand step
    for sg in (-1, 1): bake(lay(sg), loc=lambda t, sg=sg: (sg * 1.06, .2, .0 + ((-sg * L(t)) % pitch) * 1.0))
    arc = [(1.06 * math.cos(q), .2, 1.06 * math.sin(q)) for q in [math.pi * i / 110 for i in range(111)]]
    rope([arc], m, .05)
    # jaw
    j = empty((1.62, .2, -.98)); bite = lambda t: smooth(tr, cl, t) + ring(t - cl, .1, 9, 9)
    prism([(-.42, -.2), (-.08, -.26), (.2, -.1), (.2, .14), (-.08, .24), (-.42, .2)], .32, SAFE(), j, bevel=.03)
    cyl(.07, .42, (.05, 0, 0), BRASS(), j, (math.pi / 2, 0, 0), 24)
    bake(j, loc=lambda t: (lerp(1.95, 1.53, bite(t)), .2, lerp(-.72, -.98, bite(t))), rot=lambda t: (0, lerp(.55, 0, bite(t)), 0))
    box((.2, .34, .56), (.90, .2, -.98), DARK(), None, .03); box((.5, .2, .2), (1.75, .45, -1.3), DARK())
    sparks((1.08, .05, -.95), cl - .02, cl + .5, 80, direction=(.1, -.8, -.5), speed=2.4, spread=.8, seed=9)
    dust((0, -1, 0), (1.6, .8, 1.8), 40)
    area((-2.6, -3.2, 2.6), (0, 0, 0), 250, (1, .74, .48), 1.3); area((3, -2.2, .6), (0, .2, 0), 120, (.28, .65, .95), 1.6); area((0, -.4, 3.4), (0, .3, 0), 120, (.8, .92, 1), 1)
    k = lambda t: smooth(0, D, t); q = lambda t: smooth(tr - .3, cl + .3, t)
    camera(lambda t: vlerp((-2.1, -5.6, .9), vlerp((-.6, -4.9, .2), (.75, -4.0, -.35), q(t)), k(t)), lambda t: vlerp((0, .1, .05), (.92, .1, -.55), q(t)), 40, 2.8,
           lambda t: vlerp((0, 0, 0), (.9, 0, -.6), q(t)), kick=lambda t: .05 * math.exp(-6 * (t - cl)) if t >= cl else 0)

def shot_wedges(D, E):
    world((.01, .035, .05)); tc, ts = E["contact"], E["stop"]
    v0 = 7.; pos = lambda t: v0 * t if t < tc else v0 * tc + v0 * ((min(t, ts) - tc) - (min(t, ts) - tc) ** 2 / (2 * (ts - tc)))
    r = empty(); bake(r, loc=lambda t: (0, 0, pos(t)))       # rail runs upward through a car-mounted camera
    P = mat("metal", (.50, .53, .56), .22)
    top = -(v0 * D) - 4
    box((.13, .75, 4 - top), (0, .12, (4 + top) / 2), P, r, .006); box((.75, .13, 4 - top), (0, .56, (4 + top) / 2), STEEL(), r, .006)
    z = top
    while z < 4:
        for sg in (-1, 1): cyl(.05, .07, (sg * .25, .47, z), DARK(), r, (math.pi / 2, 0, 0), 6)
        box((.15, .02, .03), (0, -.255, z + .5), mat("paint", (.85, .8, .7), .5), r, .004); z += 1.1
    box((14, .3, 16), (0, 2.6, 0), mat("concrete", (.10, .14, .155), .85, scale=2.5), None, 0)
    up = lambda t: smooth(tc - .5, tc, t); hard = lambda t: smooth(tc, ts, t)
    sh = lambda t: (.022 * wob(t, 1, 14) * (1 if tc <= t < ts else .15) * (1 - .3 * hard(t)))
    B, fr = mat("paint", (.02, .12, .14), .35), empty(); bake(fr, loc=lambda t: (sh(t), 0, sh(t + 5)))
    for sg in (-1, 1):
        pl = [(sg * x, z) for x, z in [(.62, -.85), (1.15, -.85), (1.15, .85), (.36, .85)]]
        prism(pl if sg > 0 else pl[::-1], .62, B, fr, bevel=.03)
        for z in (-.62, 0, .62): cyl(.075, .1, (sg * .98, -.33, z), BRASS(), fr, (math.pi / 2, 0, 0), 6)
        w = empty((0, 0, 0), fr)
        pl = [(sg * x, z) for x, z in [(0, -.55), (.43, -.55), (.29, .45), (0, .45)]]
        prism(pl if sg > 0 else pl[::-1], .5, SAFE(), w, bevel=.02)
        for z in range(5): box((.02, .52, .03), (sg * .012, 0, -.42 + z * .2), DARK(), w, .004)
        bake(w, loc=lambda t, sg=sg: (sg * lerp(.20, .072, up(t)), 0, lerp(-.62, .02, up(t)) + .05 * hard(t)))
        for i, (a, b) in enumerate(((tc, (tc + ts) / 2), ((tc + ts) / 2, D))):
            sparks((sg * .08, -.22, .42), a, b, 110 if i == 0 else 60, direction=(sg * .45, -.55, 1.0), speed=4.2 - i, spread=.7, seed=sg + 3 * i, size=.011)
    for sg in (-1, 1): box((.4, .5, .22), (sg * .95, .1, 1.0), DARK(), fr, .02)
    lift = lambda t: lerp(-.62, .02, up(t)) + .05 * hard(t)
    y = empty((0, 0, 0), fr); box((1.42, .16, .17), (.22, -.40, -.66), STEEL(), y, .025); [box((.16, .5, .13), (x, -.2, -.64), STEEL(), y, .02) for x in (-.24, .24)]
    cyl(.10, .24, (.78, -.42, -.66), BRASS(), y, (math.pi / 2, 0, 0), 6); lathe([(.10, 0), (.12, .03), (.10, .2), (.065, .26)], BRASS(), y, (.78, -.52, -.60), n=24)
    rope([line((.78, -.52, -.5), (.78, -.52, 3.6))], SAFE(), .055, y); bake(y, loc=lambda t: (0, 0, lift(t) - .05 * smooth(tc - .75, tc - .5, t) * (1 - up(t))))
    l = point((0, -.6, .7), 0, (1, .42, .1), .1); bake_energy(l, lambda t: 70 * (1 - .6 * hard(t)) * (.7 + .5 * wob(t, 3, 20)) if tc <= t < ts else 0)
    area((-2.6, -3.4, 2.2), (0, 0, 0), 230, (1, .76, .52), 1.2); area((3, -2, -.6), (0, 0, 0), 130, (.28, .65, .95), 1.6); area((0, -1, 3.6), (0, 0, 0), 90, (.8, .92, 1), .9)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-.9, -6.4, .1), (.7, -4.9, .45), k(t)), lambda t: vlerp((.2, 0, -.15), (.06, 0, .02), k(t)), 44, 3.2, lambda t: (0, -.25, 0),
           kick=lambda t: .02 * (1 - hard(t)) if tc <= t < ts else (.05 * math.exp(-7 * (t - ts)) if t >= ts else 0))

def _hall(D, ta, tk, th):
    world((.10, .12, .13), .9, (.55, .42, .28))
    W, WD = mat("wood", (.36, .17, .065), .5, scale=3), mat("wood", (.16, .07, .03), .5, scale=3)
    IR = mat("paint", (.10, .22, .20), .4)
    box((40, 46, .2), (0, 8, -.1), mat("wood", (.30, .17, .09), .5, scale=2), None, 0)
    # iron-and-glass hall
    for y in (4.2, 7.5, 11):
        for R in (6.2, 5.9):
            pts = [(R * math.cos(math.pi * i / 90), y, 3.2 + R * math.sin(math.pi * i / 90) * .95) for i in range(91)]; rope([pts], IR, .1, strands=1, sides=8)
        for x in (-6.05, 6.05): cyl(.16, 3.4, (x, y, 1.6), IR, n=20); lathe([(.32, 0), (.2, .3), (.17, .5)], IR, None, (x, y, 0), n=20)
        for i in range(1, 12):
            q = math.pi * i / 12; rope([[(r * math.cos(q), y, 3.2 + r * math.sin(q) * .95) for r in (5.9, 6.05, 6.2)]], IR, .05, strands=1)
    for i in range(13):
        q = math.pi * i / 12; x, z = 6.1 * math.cos(q), 3.2 + 6.1 * .95 * math.sin(q); rope([[(x, 4, z), (x, 7.5, z), (x, 12, z)]], IR, .05, strands=1)
    sky = box((60, .1, 60), (0, 26, 6), mat("sky", (1, .55, .24), 1), None, 0); sky_glow(sky.data.materials[0])
    for i in range(-9, 10): box((.09, .12, 24), (i * 1.0, 12.8, 9), IR, None, 0)
    for i in range(13): box((20, .12, .09), (0, 12.8, 1 + i * 1.5), IR, None, 0)
    # hoist: two notched guide posts and a head beam
    for sg in (-1, 1):
        box((.26, .3, 7.4), (sg * 1.45, .5, 3.7), W, None, .02)
        for i in range(34): prism([(0, 0), (0, .16), (-sg * .1, .0)][::(1 if sg > 0 else -1)], .22, DARK(), loc=(sg * 1.32, .5, .6 + i * .19), bevel=.004)
        box((.2, 2.2, .2), (sg * 1.45, 1.4, .1), WD); box((.16, .16, 2.6), (sg * 1.45, 1.25, 1.0), WD, None, .015, (.62, 0, 0))
    box((4.2, .45, .34), (0, .5, 7.5), W, None, .025); box((2.6, 1.3, .1), (1.2, .9, 7.72), WD)
    drop = lambda t: -.11 * smooth(ta, tk, t) ** 1 + ring(t - tk, .02, 6, 7)
    p = empty(); bake(p, loc=lambda t: (0, .5, 3.35 + .10 * smooth(0, ta * .8, t) + drop(t)), rot=lambda t: (0, ring(t - tk, .012, 5, 5), 0))
    for i in range(7): box((2.5, .24, .1), (0, -.78 + i * .26, 0), W, p, .012)
    box((2.5, .16, .16), (0, -.8, -.12), WD, p); box((2.5, .16, .16), (0, .8, -.12), WD, p)
    for sg in (-1, 1): box((.14, .16, 2.75), (sg * 1.12, .0, 1.4), W, p, .015)
    box((2.4, .2, .2), (0, 0, 2.8), W, p, .02)
    bent = lambda t: 1 - smooth(ta, tk, t)                   # wagon spring straightens and throws the vermilion dogs into the notches
    for j in range(3):
        n = 41; mk = lambda b: [(lerp(-1, 1, i / 40) * (1.02 - .17 * j + .06 * (1 - b)), 0, 2.98 + j * .045 + b * .30 * (1 - lerp(-1, 1, i / 40) ** 2)) for i in range(n)]
        s = rope([mk(0), mk(1)], STEEL(), .05, p, strands=1, sides=8); bake_keys(s, [bent])
    for sg in (-1, 1):
        g = empty((sg * 1.05, 0, 3.0), p); prism([(0, -.08), (sg * .24, -.03), (sg * .24, .03), (0, .08)][::(1 if sg > 0 else -1)], .2, SAFE(), g, bevel=.012)
        bake(g, loc=lambda t, sg=sg: (sg * lerp(1.19, 1.03, bent(t)), 0, 3.0))
    # rope: taut above, then the cut end falls
    hr = mat("wood", (.55, .38, .20), .8, scale=20)
    lo = [line((0, .5, 8.36), (0, .5, 14))]; rope(lo, hr, .05)
    ln = line((0, 0, 3.34), (0, 0, 3.42 + .0), .02)
    b = [(0, 0, 3.2 + i * .0186) for i in range(100)]
    c2 = [((.5 - .002 * i) * math.sin(i * .19 + .4) + .1 * math.sin(i * .07), .13 * math.cos(i * .19) - .05 * math.sin(i * .11), 3.13 + .0011 * i - .12 * abs(math.sin(i * .19 + .4)) ** 3) for i in range(100)]
    fr = rope([b, c2], hr, .05, p); bake_keys(fr, [lambda t: smooth(ta + .02, ta + .55, t) ** 1.6])
    ch = [(1.0, -.55), (.62, .5)]
    cyl(.32, .62, (.72, .25, .36), mat("wood", (.30, .13, .05), .45, scale=4), p); [lathe([(.325, 0), (.332, .03), (.325, .06)], DARK(), p, (.72, .25, z)) for z in (.1, .32, .56)]
    box((.55, .5, .45), (-.75, .3, .28), WD, p, .02)
    o = Figure((0, -.25, .05), (.035, .045, .075), hair=(.16, .075, .03), pants=(.12, .11, .10), beard=True, hat="top", shirt=(.8, .74, .62), parent=p)
    hk = lambda t: smooth(th, th + .3, t)
    o.arms(lambda t: {"L": (0, lerp(.25, 1.25, smooth(ta - 1.2, ta - .7, t)) - .9 * hk(t)), "R": (lerp(-.05, -.35, hk(t)), lerp(.25, 2.5, hk(t)))})
    bake(o.head, rot=lambda t: (-.35 * smooth(ta - 1.3, ta - .9, t) + .5 * smooth(ta + .1, ta + .45, t) , 0, .1 * wob(t, 2, .8)))
    bake(o.body, rot=lambda t: (.0, 0, .0), loc=lambda t: (0, 0, .5 - .07 * math.exp(-((t - tk - .06) / .1) ** 2)))
    o.blink([D * .15, ta + .05, D * .9]); o.brow(lambda t: (.03 * hk(t), 0))
    # the hat leaves the head with the hand
    q0 = tuple(o.hat.location); bake(o.hat, loc=lambda t: vlerp(q0, (.47, -.06, .25), hk(t)), rot=lambda t: (-.06, .55 * hk(t), 0))
    # axeman on the head beam
    x = Figure((.62, .75, 7.78), (.42, .06, .03), pants=(.07, .06, .05), hat="bowler", yaw=-.9)
    sw = lambda t: -2.75 + 2.1 * smooth(ta - .13, ta, t) + .35 * math.sin(clamp((t - ta + 1.2) / 1.) * math.pi) * -1
    x.arms(lambda t: (sw(t), .0))
    ax = empty((-.22, 0, -.33), x.arm["R"], (math.pi / 2, 0, 0)); cyl(.024, .8, (0, 0, .28), W, ax, n=12); prism([(-.02, .52), (.2, .46), (.24, .72), (-.02, .66)], .05, STEEL(), ax, rot=(0, 0, math.pi / 2), bevel=.006)
    bake(x.body, rot=lambda t: (.35 * smooth(ta - .13, ta, t), 0, 0))
    # crowd, seen from behind
    rnd = random.Random(4); cols = [(.10, .05, .035), (.03, .06, .08), (.16, .12, .08), (.05, .035, .06), (.22, .05, .03), (.04, .08, .055), (.30, .22, .13)]
    i = 0
    for row, (y, n) in enumerate(((-2.0, 6), (-2.9, 7), (-3.8, 6))):
        for j in range(n):
            px = (j - (n - 1) / 2) * .86 + rnd.uniform(-.12, .12); hat = rnd.choice(["top", "bowler", "bowler", "bonnet"])
            f = Figure((px, y + rnd.uniform(-.15, .15), 0), rnd.choice(cols), hat=hat, yaw=math.pi + rnd.uniform(-.25, .25) - px * .06, style="skirt" if hat == "bonnet" else "short", face=False, simple=True)
            ph = rnd.uniform(0, .25); f.head.rotation_euler = (-.42, 0, 0)
            bake(f.root, loc=lambda t, b=tuple(f.root.location), ph=ph: (b[0], b[1], .14 * abs(math.sin((t - tk - ph) * 8)) * smooth(tk + .25 + ph, tk + .5 + ph, t)))
            f.arms(lambda t, ph=ph, i=i: (0, lerp(.2, 2.5 if i % 3 else .5, smooth(tk + .25 + ph, tk + .6 + ph, t)))); i += 1
    dust((0, -.5, 4), (3, 1.5, 3), 80, col=(1, .8, .5), size=.009)
    area((-5, -3.5, 9), (0, .3, 4), 900, (1, .72, .42), 1.6); area((5, -4, 4), (0, .3, 3.6), 260, (.45, .70, .85), 3); area((2, 4, 9), (0, .5, 4.6), 500, (1, .85, .6), 1.4)

def shot_otis(D, E):
    ta = E["axe"]; _hall(D, ta, ta + .17, 1e3); k = lambda t: smooth(0, D * .55, t); q = lambda t: smooth(D * .55, D, t)
    camera(lambda t: vlerp(vlerp((-2.4, -11.6, 1.7), (-1.2, -10.2, 3.4), k(t)), (-.7, -10.4, 4.6), q(t)), lambda t: vlerp(vlerp((0, .5, 4.3), (.05, .5, 4.9), k(t)), (.1, .5, 5.3), q(t)), 40, 4, lambda t: (0, .2, 4.4))

def shot_held(D, E):
    tk = E["catch"]; _hall(D, E["cut"], tk, E["hat"]); q = lambda t: smooth(tk + .45, tk + 1.35, t)
    camera(lambda t: vlerp((.35, -1.9, 6.75), (.25, -5.0, 4.75), q(t)), lambda t: vlerp((1.12, .45, 6.28), (.06, .3, 4.85), q(t)), 40, 2.8, lambda t: vlerp((1.2, .4, 6.3), (0, .2, 4.4), q(t)), kick=lambda t: .035 * math.exp(-6 * (t - tk)) if t >= tk else 0)

def shot_halt(D, E):
    """The whole car, seen stopping: payoff of the fall."""
    world(); ts = E["stop"]; v = 9.; up = lambda t: v * (min(t, ts) - min(t, ts) ** 2 / (2 * ts))
    sh = empty(); shaft(-12, 12, sh); bake(sh, loc=lambda t: (0, 0, up(t) - v * ts / 2))
    j = lambda t: ring(t - ts, .10, 3.4, 4)
    c = car(glow=True); bake(c, loc=lambda t: (.02 * wob(t, 1, 12) * (t < ts), 0, j(t)), rot=lambda t: (0, ring(t - ts, .03, 2.4, 3), 0))
    [rope([line((x, .1, 2.78), (x, .1, 3.02))], STEEL(), .034, c) for x in (-.5, -.3, -.1, .1, .3, .5)]
    h = Figure((0, .1, .01), parent=c, **HERO); a = lambda t: 1 - smooth(ts - .05, ts + .16, t); sq = lambda t: math.exp(-((t - ts - .22) / .13) ** 2)
    bake(h.root, loc=lambda t: (0, .1, .01 + .34 * a(t)), rot=lambda t: (0, .18 * a(t), 0)); bake(h.body, loc=lambda t: (0, 0, .5 - .13 * sq(t)), rot=lambda t: (-.18 * sq(t), 0, 0))
    h.arms(lambda t: (-.3, lerp(.7 + .5 * sq(t), 2.35, a(t)))); h.blink([ts + .2, ts + .75], lambda t: 1.25); h.brow(lambda t: (.05, .4))
    bake(h.head, rot=lambda t: (.25 * sq(t), .22 * math.sin((t - ts) * 5) * smooth(ts + .4, ts + .7, t), 0)); h.mouth.scale = (1.0, .5, 1.1)
    for sg in (-1, 1):
        l = point((sg * 1.22, -.42, -.42), 0, (1, .20, .04), .06, c); bake_energy(l, lambda t: 90)
        sparks((sg * 1.2, -.1, -.1), 0, ts, 90, direction=(-sg * .1, -.5, 1.2), speed=3.6, spread=.6, seed=sg + 4, parent=c, size=.012)
    dust((0, -.7, 1.4), (1.6, .9, 2.4), 60); key_lights()
    k = lambda t: smooth(ts - .1, D + .2, t)
    camera(lambda t: vlerp((-.7, -6.6, .5), (.3, -5.4, 1.1), k(t)), lambda t: vlerp((0, .1, .85), (0, .1, 1.1), k(t)), 42, 3, lambda t: (0, -.1, 1.), kick=lambda t: .04 if t < ts else .10 * math.exp(-5 * (t - ts)))

def wreck(ti):
    """Broken corner: black cavity, small flames licking out, masonry falling, dark smoke. Self-coloured, so the glow light cannot tint it."""
    rnd = random.Random(21); on = lambda t: (1, 1, 1) if t >= ti else (0, 0, 0)
    brk = mat("concrete", (.17, .15, .13), .9, scale=6)
    blk = mat("void", (.004, .004, .005), 1.).copy(); q = next(x for x in blk.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Specular IOR Level"].default_value = 0
    for k in list(q.inputs["Base Color"].links): blk.node_tree.links.remove(k)
    q.inputs["Base Color"].default_value = (.004, .004, .005, 1)
    # missing blocks of masonry: square-edged, overlapping, never a drawn shape
    for x, z, w, h in ((0, 0, .26, .22), (.07, .08, .22, .20), (-.08, -.05, .16, .16), (.10, -.07, .18, .14), (-.05, .11, .12, .12), (.15, .03, .10, .24), (-.13, .04, .08, .09)):
        bake(box((w, .05, h), (.55 + x, -.665, 10.42 + z), blk, None, 0), scale=on)
    for i in range(26):
        s = rnd.uniform(.02, .06); p = (.55 + rnd.uniform(-.2, .25), -.75, 10.42 + rnd.uniform(-.15, .15)); v = (rnd.uniform(-.3, .9), rnd.uniform(-1.1, -.2), rnd.uniform(-.1, .9)); r = [rnd.uniform(-6, 6) for _ in range(3)]
        bake(box((s, s * .8, s * .7), p, brk, None, .004), loc=lambda t, p=p, v=v: tuple(a + b * max(0, t - ti) - (2.2 * max(0, t - ti) ** 2 if j == 2 else 0) for j, (a, b) in enumerate(zip(p, v))), rot=lambda t, r=r: tuple(x * max(0, t - ti) for x in r), scale=on)
    for i in range(38):                                  # the last eight stay in the hole as a soft, uneven fire glow
        fire = i >= 30; m = mat("smoke", (.05, .05, .055), 1.).copy(); m.surface_render_method = "BLENDED"; n, L = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        for k in list(b.inputs["Base Color"].links): L.remove(k)
        g = rnd.uniform(.035, .085); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Color"].default_value = (1, .17, .012, 1) if fire else (g, g * 1.02, g * 1.08, 1); b.inputs["Emission Strength"].default_value = 1.3 if fire else 1
        lw, mr, ns, mu = n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMath")
        mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .05, .70, rnd.uniform(.35, .6), 0
        ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 9, 5; cr = n.new("ShaderNodeMapRange"); cr.inputs[1].default_value, cr.inputs[2].default_value = .38, .62
        tc = n.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ns.inputs["Vector"]); L.new(ns.outputs[0], cr.inputs[0]); L.new(lw.outputs["Facing"], mr.inputs[0]); mu.operation = "MULTIPLY"; L.new(mr.outputs[0], mu.inputs[0]); L.new(cr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], b.inputs["Alpha"])
        o = ball(.15, (0, 0, 0), m, n=24); o.visible_shadow = False; t1 = ti + .03 + i * .075; dx, dy, sp = rnd.uniform(.05, .55), rnd.uniform(-.12, .12), rnd.uniform(-1.2, 1.2)
        if fire:
            o.location = (.55 + rnd.uniform(-.08, .12), -.70, 10.37 + rnd.uniform(-.06, .06))
            bake(o, rot=lambda t, i=i: (i, 1.6 * t, i * 2), scale=lambda t, i=i: tuple(c * (1 + .3 * wob(t, i, 6)) for c in (.62, .22, .5)) if t >= ti else (0, 0, 0)); continue
        bake(o, loc=lambda t, t1=t1, dx=dx, dy=dy: (.56 + dx * max(0, t - t1), -.84 + dy, 10.50 + .60 * max(0, t - t1)), rot=lambda t, sp=sp, i=i: (i, sp * t, i * 2), scale=lambda t, t1=t1: ((lambda q: (q, q, q * .9))(.55 + 1.5 * (t - t1)) if t >= t1 else (0, 0, 0)))

def shot_tower(D, E):
    world((.20, .24, .26), 1.0, (.42, .50, .55)); ti, td = E["impact"], E["drop"]
    S, S2 = mat("concrete", (.30, .27, .23), .7, scale=1.5), mat("concrete", (.07, .09, .105), .8, scale=1)
    win, off = mat("emit", (1, .62, .28), emit=3.2), mat("paint", (.02, .035, .045), .2)
    rnd = random.Random(8); T = [(2.6, 0, 1.2), (2.1, 1.2, 3.2), (1.6, 3.2, 10.6), (1.25, 10.6, 11.5), (.85, 11.5, 12.2), (.42, 12.2, 13.2)]
    for w, a, b in T:
        for sg in (-1, 1): box((w / 2 - .17, w * .8, b - a), (sg * (w / 4 + .085), 0, (a + b) / 2), S, None, .015)
        box((.36, .4, b - a), (0, .12, (a + b) / 2), S2, None, 0)
        n = max(1, int((w / 2 - .25) / .15)); z = a + .1
        while z < b - .08:
            for sg in (-1, 1):
                for i in range(n): box((.06, .02, .085), (sg * (.27 + i * .15), -w * .4 - .004, z), win if rnd.random() < .10 else off, None, 0)
            z += .16
        for sg in (-1, 1):
            for i in range(n + 1): box((.028, .05, b - a), (sg * (.195 + i * .15), -w * .4 - .01, (a + b) / 2), S, None, 0)
    lathe([(.16, 0), (.12, .5), (.05, .6), (.02, 1.7), (.001, 1.75)], STEEL(), None, (0, 0, 13.2), n=16)
    # glowing cutaway shaft with the falling car
    box((.03, .03, 12), (-.15, -.4, 6.2), STEEL(), None, 0); box((.03, .03, 12), (.15, -.4, 6.2), STEEL(), None, 0)
    fy = -.42; box((.35, .02, 11.4), (0, -.10, 5.8), mat("emit", (.62, .22, .05), emit=.8), None, 0); [box((.35, .03, .03), (0, -.12, .3 + i * .16), DARK(), None, 0) for i in range(70)]
    g = lambda t: 10.1 - .58 * max(0, t - td) ** 2.0 + (0 if t < ti else ring(t - ti, .06, 5, 4))
    c = empty((0, fy, 0)); bake(c, loc=lambda t: (0, fy + .12, max(3.6, g(t))))
    box((.27, .2, .36), (0, 0, 0), mat("emit", (1, .74, .42), emit=11), c, .02); box((.31, .24, .04), (0, 0, .2), SAFE(), c, .01); box((.31, .24, .04), (0, 0, -.2), SAFE(), c, .01)
    point((0, -.25, 0), 14, (1, .6, .3), .1, c)
    for i, x in enumerate((-.08, 0, .08)):
        a = line((x, fy + .12, 10.25), (x, fy + .12, 12.1)); q = [(px + .16 * math.sin(j * .3 + i) * (1 - j / len(a)), py - .1 * math.cos(j * .4) * (1 - j / len(a)), pz + .45 * (1 - j / len(a))) for j, (px, py, pz) in enumerate(a)]
        r = rope([a, q], STEEL(), .016); bake_keys(r, [lambda t: smooth(td - .08, td + .2, t)])
    # twin-engine silhouette: seen for a moment, then only light in the fog
    pl = empty((0, 0, 0)); M = mat("paint", (.05, .06, .05), .5); a0, a1 = (4.0, -2.6, 11.55), (1.0, -.95, 10.62)
    lathe([(.001, -.42), (.03, -.40), (.055, -.25), (.06, 0), (.05, .25), (.02, .45), (.001, .46)], M, pl, rot=(math.pi / 2, 0, 0), n=20)
    box((1.25, .17, .022), (0, -.06, .0), M, pl, .008); box((.42, .10, .016), (0, .42, .03), M, pl, .006)
    for sg in (-1, 1):
        lathe([(.02, -.24), (.05, -.2), (.045, .05), (.012, .16)], M, pl, (sg * .24, -.03, -.01), (math.pi / 2, 0, 0), n=16); box((.014, .11, .14), (sg * .21, .42, .06), M, pl, .004)
        cyl(.13, .006, (sg * .24, -.28, -.01), mat("glass", (.2, .2, .2), .3), pl, (math.pi / 2, 0, 0), 24)
    dv = Vector(a1) - Vector(a0); pl.rotation_euler = (dv.to_track_quat("-Y", "Z")).to_euler()
    bake(pl, loc=lambda t: vlerp(a0, a1, clamp((t - ti + 1.75) / 1.75)), scale=lambda t: (1.75, 1.75, 1.75) if t < ti else (0, 0, 0))
    # impact read as light and embers high in the fog, not as spectacle
    hit = lambda t: math.exp(-3.2 * (t - ti)) if t >= ti else 0
    l = point((1.0, -1.2, 10.7), 0, (1, .30, .05), .3); bake_energy(l, lambda t: 1900 * hit(t) + (70 * (1 + .5 * wob(t, 4, 8)) if t > ti else 0))
    wreck(ti); sparks((.6, -.8, 10.75), ti, ti + .15, 120, direction=(.5, -.6, .3), speed=2.6, spread=.9, size=.016, seed=3)
    for i in range(46):
        x, y = rnd.uniform(-9, 9), rnd.uniform(2.6, 14); h = rnd.uniform(2, 6.8); w = rnd.uniform(.9, 1.7); box((w, w, h), (x, y, h / 2), S2, None, .02)
        for _ in range(2): box((.07, .02, .1), (x + rnd.uniform(-.4, .4) * w, y - w / 2 - .01, rnd.uniform(.3, .96) * h), win, None, 0)
    box((60, 60, .1), (0, 10, -.05), S2, None, 0)
    # layered fog cards: cheap, controllable depth
    for i, (y, a) in enumerate(((2.2, .30), (5, .38), (9, .5), (13.5, .75))):
        m = mat("fog", (.10 + .02 * i, .155 + .01 * i, .185), 1.); m = m.copy(); n, L = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (.40, .48, .53, 1); b.inputs["Emission Strength"].default_value = .55
        for k in list(b.inputs["Base Color"].links): L.remove(k)
        b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .16; tc = n.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], ns.inputs["Vector"]); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .3, .7, .55, 1.15; L.new(ns.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs["Emission Strength"]); b.inputs["Alpha"].default_value = a; m.surface_render_method = "BLENDED"
        box((60, .001, 40), (0, y, 12), m, None, 0).visible_shadow = False
    area((-7, -8, 13), (0, 0, 7), 2600, (.85, .93, 1), 5); area((6, -7, 5), (0, 0, 6), 420, (1, .66, .38), 3); area((3, 3, 15), (0, 0, 9), 700, (.6, .85, 1), 2)
    k = lambda t: smooth(0, td, t); q = lambda t: .45 * smooth(td + .05, D + .25, t)
    camera(lambda t: vlerp(vlerp((-3.4, -13, 7.4), (-1.7, -8.2, 10.3), k(t)), (-1.5, -6.2, g(t) + 1.7), q(t)), lambda t: vlerp(vlerp((.3, 0, 8.6), (.35, -.5, 10.5), k(t)), (0, -.4, g(t) - .1), q(t)), 40, 4,
           lambda t: (0, -.4, g(t)), kick=lambda t: .05 * hit(t))

def shot_severed(D, E):
    """Three hoist ropes go, then the vermilion one that should have saved her."""
    world((.03, .02, .02)); shaft(-6, 9.6, lamps=False); tb = E["brake"]
    for i, (x, t0) in enumerate(zip((-.62, -.38, -.14), E["snaps"])):
        snap_rope(x, 1.1 + .25 * i, 9, t0, -1, STEEL(), stub=False); sparks((x, .0, 1.6 + .25 * i), t0, t0 + .05, 22, speed=1.4, spread=1., seed=i)
        lo = rope([line((x, .1, -5), (x, .1, 1.1 + .25 * i))], STEEL(), .032); bake(lo, loc=lambda t, t0=t0: (0, 0, -6 * max(0, t - t0) ** 2))
    snap_rope(.34, 1.3, 9, tb, 1, SAFE(), y=-.15, stub=False); lo = rope([line((.34, -.15, -5), (.34, -.15, 1.3))], SAFE(), .032); bake(lo, loc=lambda t: (0, 0, -7 * max(0, t - tb) ** 2))
    sparks((.34, -.2, 1.55), tb, tb + .1, 90, speed=2.2, spread=1.3, seed=8, size=.007)
    l = point((1.0, -1.0, 3.6), 0, (1, .32, .06), .25); bake_energy(l, lambda t: 210 * (1 + .6 * wob(t, 4, 9)))
    c = car(light=80); bake(c, loc=lambda t: (0, 0, 7.6 - 15 * max(0, t - tb - .12) ** 2)); b = Figure((-.05, .1, .2), (.42, .035, .035), skin=(.80, .50, .36), hair=(.13, .045, .015), style="bun", parent=c); b.arms(lambda t: (-.3, 2.2))
    dust((0, -.5, 1.6), (1.2, .7, 1.8), 130, col=(1, .55, .25), size=.009, rise=-.35)
    area((-2.4, -3, 2.6), (0, 0, 1.4), 170, (.65, .85, 1), 1.3); area((0, -1, 6), (0, 0, 1), 140, (1, .5, .2), .9)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp(vlerp((-.9, -4.3, .9), (.5, -2.9, 1.35), k(t)), (.4, -6.2, 1.5), smooth(tb + .08, tb + .6, t)), lambda t: vlerp((-.1, .1, 1.5), (.14, 0, 1.55), k(t)), 42, 2.4, lambda t: vlerp((-.2, .1, 1.5), (.34, -.15, 1.5), k(t)), kick=lambda t: .015 + (.06 * math.exp(-6 * (t - tb)) if t >= tb else 0))

def shot_pit(D, E):
    world((.01, .03, .04)); tw = E["wake"]
    shaft(-.4, 12, lamps=False); C = mat("concrete", (.13, .15, .155), .9, scale=4)
    box((3, 2.6, .3), (0, .1, -.35), C, None, .02)
    rnd = random.Random(3)
    for i in range(34):
        s = rnd.uniform(.05, .17); box((s, s * .8, s * .6), (rnd.uniform(-1.3, 1.3), rnd.uniform(-1.1, -.4), -.17 + s * .2), C, None, .012, (rnd.random() * 2, rnd.random(), rnd.random() * 3))
    # spring-like pile of fallen cable under the car
    for j, (r0, x, y, ph) in enumerate(((.80, 0, -.1, 0), (.62, .22, -.18, 1.4), (.72, -.2, 0, 3))):
        pts = [((r0 + .07 * math.sin(i * .21 + j)) * math.cos(i * .085 + ph) + x, (r0 * .8 + .06 * math.cos(i * .17)) * math.sin(i * .085 + ph) + y, -.12 + .00095 * i + .02 * j + .035 * math.sin(i * .11 + j)) for i in range(430)]
        rope([pts], STEEL(), .032)
    z = lambda t: .42 - .05 * smooth(0, .3, t) + ring(t, .09, 2.2, 3.2)
    c = car(light=30); bake(c, loc=lambda t: (0, 0, z(t)), rot=lambda t: (0, .055 + ring(t, .03, 2, 3), 0))
    b = Figure((-.05, .05, .02), (.42, .035, .035), skin=(.80, .50, .36), hair=(.13, .045, .015), style="bun", parent=c, shirt=None)
    for q in (.02, .16): ball(.018, (0, -.215, q), BRASS(), b.body, n=10)
    up = lambda t: smooth(tw - .25, tw + .45, t)
    b.root.location = (-.05, .30, -.30); b.root.rotation_euler = (0, .0, .12)     # seated against the rear wall
    for o in b.root.children:                                                   # legs forward
        if o.type == "MESH" and abs(o.location[0]) > .1:
            if o.location[2] > .4: o.rotation_euler = (-1.42, 0, 0)
            else: o.location = (o.location[0], -.47, .47); o.rotation_euler = (-1.2, 0, 0)
    b.arms(lambda t: {"L": (-.15, .5), "R": (lerp(-.1, -.7, up(t)), lerp(.5, .45, up(t)))})
    bake(b.head, rot=lambda t: (lerp(.42, -.06, up(t)), lerp(.30, .04, up(t)), .1 * up(t)))
    bake(b.body, rot=lambda t: (lerp(.1, -.05, up(t)), lerp(.10, 0, up(t)), 0))
    for e in b.lids: bake(e, scale=lambda t: (1, 1, lerp(.08, 1.05, smooth(tw, tw + .2, t)) * (.1 if abs(t - tw - .55) < .05 else 1)))
    b.brow(lambda t: (.03 * up(t), .25)); bake(b.mouth, scale=lambda t: vlerp((.9, .4, .3), (1.5, .4, .5), up(t)))
    for x, y, s in ((-.55, -.1, .16), (.5, .1, .2), (.66, -.32, .13)): box((s, s * .7, .03), (x, y, .03), mat("wood", WALNUT, .35, scale=3), c, .006, (.1, .2, x * 3))
    dust((0, -.5, 1.4), (1.3, .8, 1.5), 150, col=(1, .82, .6), size=.0045, rise=-.08)
    area((-.4, -1.2, 7), (-.05, .1, .6), 700, (.62, .85, 1), .5); area((-2.6, -4, 2.4), (0, 0, .9), 150, (1, .74, .5), 1.6); area((3, -3, 1.2), (0, 0, .8), 70, (.3, .62, .85), 2)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((1.2, -5.6, 2.5), (.35, -3.5, 1.55), k(t)), lambda t: vlerp((0, .1, 1.1), (-.05, .2, 1.05), k(t)), 42, 2.4, lambda t: (-.05, .05, 1.1),
           kick=lambda t: .05 * math.exp(-4 * t))

def shot_close(D, E):
    world(); shaft(-3, 9.4); ts, tc = E["shudder"], E["calm"]
    j = lambda t: ring(t - ts, .05, 4.5, 3)
    c = car(glow=True); bake(c, loc=lambda t: (0, 0, j(t)), rot=lambda t: (0, ring(t - ts, .015, 2.2, 2.5), 0))
    for x in (-.5, -.3, -.1, .1, .3, .5): rope([line((x, .1, 2.7), (x, .1, 9))], STEEL(), .032)
    for sg in (-1, 1):
        l = point((sg * 1.22, -.42, -.42), 0, (1, .16, .03), .06, c); bake_energy(l, lambda t: 8 + 50 * smooth(tc, tc + .8, t))
    h = Figure((0, .12, .01), parent=c, **HERO); phone(h.arm["R"])
    s = lambda t: smooth(ts, ts + .15, t) * (1 - smooth(tc, tc + .5, t)); r = lambda t: smooth(tc, tc + .6, t)
    h.arms(lambda t: {"L": (-.1, lerp(.2, 1.2, s(t))), "R": (lerp(-1.35, -.9, s(t)), lerp(.05, .5, s(t)))})
    bake(h.head, rot=lambda t: (lerp(.28, -.05, smooth(ts, ts + .2, t)) , .10 * r(t), .15 * s(t) * math.sin(t * 9)))
    bake(h.body, loc=lambda t: (0, 0, .5 + .018 * math.sin(clamp((t - tc) / 1.1) * math.pi) - .03 * s(t)))
    h.blink([ts, tc + .35, D * .9], lambda t: lerp(1, 1.2, s(t))); h.brow(lambda t: (.04 * s(t) + .02 * r(t), .35 * s(t)))
    bake(h.mouth, scale=lambda t: vlerp(vlerp((1.2, .4, .35), (.8, .5, .9), s(t)), (1.9, .4, .42), r(t)))
    dust((0, -.7, 1.4), (1.6, .9, 2.4), 60); key_lights()
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((.32, -4.4, 1.8), (.75, -5.9, .15), k(t)), lambda t: vlerp((0, .1, 1.35), (0, .1, .62), k(t)), 42, 3.2, lambda t: (0, -.1, 1.),
           kick=lambda t: .025 * math.exp(-5 * (t - ts)) if t >= ts else 0)
