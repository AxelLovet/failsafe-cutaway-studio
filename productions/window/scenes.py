"""FAILSAFE #2: the hole in the airplane window. One function per shot; camera looks towards +Y, Z is up."""
import math, random
import bpy
from kit import *

HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), style="short", shirt=(.8, .75, .65))
NAVY, CREAM_, SKY = (.018, .035, .075), (.78, .62, .43), (.16, .38, .68)
AIR, OUT = (1, .52, .14), (.35, .70, 1)

# ---------------------------------------------------------------- materials & helpers
def glassy(col=(.62, .84, .92), alpha=.22, emit=.0):
    m = bpy.data.materials.new("glassy"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); I = b.inputs
    I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = .05; I["Alpha"].default_value = alpha; I["Coat Weight"].default_value = 1
    I["Emission Color"].default_value = (*col, 1); I["Emission Strength"].default_value = emit; m.surface_render_method = "BLENDED"; return m

def rrect(w, h, r, n=9):
    """Rounded rectangle outline in XZ, counter-clockwise seen from -Y."""
    out = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out

def frame(outer, inner, depth, m, parent=None, loc=(0, 0, 0), bevel=.02):
    """Plate with an opening: both outlines have the same number of points."""
    n, d = len(outer), depth / 2
    v = [(x, y, z) for y in (-d, d) for pts in (outer, inner) for x, z in pts]; f = []
    for i in range(n):
        j = (i + 1) % n; o0, o1, i0, i1 = i, j, n + i, n + j
        f += [(o0, o1, i1, i0), (2 * n + o0, 2 * n + i0, 2 * n + i1, 2 * n + o1), (o0, 2 * n + o0, 2 * n + o1, o1), (i0, i1, 2 * n + i1, 2 * n + i0)]
    o = _obj_("frame", v, f, m, parent, loc)
    b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.harden_normals = bevel, 3, "ANGLE", True
    return o
def _obj_(*a):
    import kit; return kit._obj(*a)

def cloud_mat():
    if "cloud" not in bpy.data.materials:
        m = bpy.data.materials.new("cloud"); m.use_nodes = True; I = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
        I["Base Color"].default_value = (.85, .88, .92, 1); I["Roughness"].default_value = 1; I["Specular IOR Level"].default_value = 0; I["Emission Color"].default_value = (.62, .76, .95, 1); I["Emission Strength"].default_value = .22
    return bpy.data.materials["cloud"]

def cotton(n, box_, y0, seed=0, speed=0., size=(.35, 1.1), z=0., parent=None):
    """Sea of toy clouds: clusters of matte white balls drifting backwards."""
    rnd, m = random.Random(seed), cloud_mat(); (x0, x1), (ya, yb) = box_, y0
    g = empty((0, 0, 0), parent)
    for _ in range(n):
        cx, cy, s = rnd.uniform(x0, x1), rnd.uniform(ya, yb), rnd.uniform(*size)
        for _ in range(6): ball(s * rnd.uniform(.45, .8), (cx + rnd.gauss(0, .7) * s, cy + rnd.gauss(0, .3) * s, z + rnd.gauss(0, .16) * s), m, g, (1, 1, .72), n=18)
    if speed: bake(g, loc=lambda t: (speed * t, 0, 0))
    return g

def sky(y=26, low=(.36, .60, .86), high=(.03, .125, .38), strength=1.0, warm=None):
    m = mat("sky", low, 1.).copy(); n, L = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    for k in list(b.inputs["Base Color"].links): L.remove(k)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0
    tc, sp, mr, cr = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeValToRGB")
    mr.inputs[1].default_value, mr.inputs[2].default_value = -.22 * y, .42 * y; L.new(tc.outputs["Object"], sp.inputs[0]); L.new(sp.outputs["Z"], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Emission Color"])
    e = cr.color_ramp.elements; e[0].color, e[1].color = (*low, 1), (*high, 1)
    if warm: x = e.new(.28); x.color = (*warm, 1)
    b.inputs["Emission Strength"].default_value = strength
    box((y * 12, .1, y * 8), (0, y, 1), m, None, 0).visible_shadow = False

def fig(*a, **k):
    """Figure with the mouth seated on the face, so it never floats in profile."""
    f = Figure(*a, **k)
    if f.mouth and not k.get("beard"): f.mouth.location = (0, -.247, .125)
    return f

def sit(f):
    """Bend a figure's legs forward so it sits."""
    for o in f.root.children:
        if o.type == "MESH" and abs(o.location[0]) > .1:
            if o.location[2] > .4: o.rotation_euler = (-1.45, 0, 0)
            else: o.location = (o.location[0], -.47, .46); o.rotation_euler = (-.2, 0, 0)

# ---------------------------------------------------------------- cabin wall (hook, close)
def cabin(warm=False):
    world((.05, .07, .10), .6, (.12, .16, .22))
    W = mat("paint", CREAM_, .5); wo, wi = rrect(1.12, 1.52, .44), rrect(.86, 1.26, .36)
    big = [(max(-2.6, min(2.6, x * 40)), max(-3.0, min(3.0, z * 40))) for x, z in rrect(1.12, 1.52, .44)]
    frame(big, wo, .10, W, None, (.42, .75, 1.55), .03)                                    # wall panel
    frame(wo, wi, .20, mat("paint", (.80, .76, .68), .4), None, (.42, .74, 1.55), .05)      # sculpted reveal
    for x in (-1.55, 2.4): box((.05, .04, 6), (x, .68, 1.6), mat("paint", (.50, .46, .40), .5))
    # three panes: thin scratch pane, vermilion-gasketed middle pane with the hole, outer pane
    prism(rrect(.88, 1.28, .37), .012, glassy(alpha=.07), None, (.42, .80, 1.55), bevel=0)
    frame(rrect(.90, 1.30, .38), rrect(.84, 1.24, .35), .05, SAFE(), None, (.42, .90, 1.55), .01)
    prism(rrect(.88, 1.28, .37), .03, glassy(alpha=.10), None, (.42, .90, 1.55), bevel=0); prism(rrect(.90, 1.30, .38), .05, glassy(alpha=.10), None, (.42, 1.06, 1.55), bevel=0)
    H = (.42, .87, 1.10)
    lathe([(.013, -.02), (.026, -.02), (.026, .02), (.013, .02), (.013, -.02)], SAFE(), None, H, (math.pi / 2, 0, 0), n=32); cyl(.0125, .012, H, mat("emit", (.01, .02, .03), emit=.2), None, (math.pi / 2, 0, 0), 24)
    rnd, fr = random.Random(5), mat("vinyl", (.92, .96, 1), .3)                             # frost crystals around the hole
    for i in range(420):
        a, r = rnd.uniform(0, 6.28), .030 + abs(rnd.gauss(0, .045)); s = rnd.uniform(.0010, .0032) * (1 - min(.7, r * 3)); ball(s, (H[0] + r * math.cos(a), .882, H[2] + r * math.sin(a)), fr, None, (3.2, .3, .7), (0, -a, 0), 8)
    # seat and tray
    S = mat("vinyl", NAVY, .8); box((.95, .9, .24), (-1.0, .1, .42), S, None, .1); box((.24, .9, 1.55), (-1.52, .1, 1.0), S, None, .1, (0, -.12, 0)); box((.22, .6, .34), (-1.62, .1, 1.95), mat("vinyl", (.75, .70, .62), .7), None, .08, (0, -.12, 0))
    box((.10, .5, .06), (-1.05, -.36, .86), mat("metal", (.42, .45, .48), .32)); box((8, 6, .1), (0, -1, -.05), mat("paint", (.03, .05, .08), .8), None, 0)
    if warm: sky(low=(1, .52, .24), high=(.10, .16, .36), warm=(1, .66, .40), strength=1.2)
    else: sky()
    cotton(26, (-9, 10), (7, 20), 3, .5, (.6, 1.6), -1.6)
    area((1.2, 5.5, 4.2), (.1, .2, 1.2), 420, (1, .72, .45) if warm else (1, .93, .82), 1.2); area((-1.6, -3.2, 3.3), (0, .4, 1.4), 150, (1, .74, .50), 1.6); area((2.6, -2.6, 1.6), (0, .5, 1.4), 42, (.45, .7, 1), 1.8)
    h = fig((-.72, .08, .05), yaw=math.radians(108), **HERO); sit(h); return h, H

def shot_hook(D, E):
    h, H = cabin(); tp = E["pull"]; k = lambda t: smooth(tp, tp + 1.15, t); q = lambda t: smooth(tp + .5, D, t)
    h.arms(lambda t: {"L": (-.5, .15), "R": (lerp(-.5, -1.72, smooth(E["point"], E["point"] + .35, t)), .1)})
    bake(h.head, rot=lambda t: (lerp(.05, .16, k(t)) + .02 * math.sin(t * 5), 0, lerp(-.1, -1.05, smooth(E["turn"], E["turn"] + .35, t))))
    h.blink([1.9, D * .8], lambda t: lerp(1.0, 1.25, k(t))); h.brow(lambda t: (.035 * smooth(E["turn"], E["turn"] + .3, t), .3 * smooth(E["turn"], E["turn"] + .3, t))); h.mouth.scale = (1.0, .45, .7)
    dust((-.2, -.2, 1.6), (1.2, .5, .9), 40, col=(1, .9, .75), size=.005)
    camera(lambda t: vlerp((H[0] + .10 - .05 * t, H[1] - .62, H[2] + .06), vlerp((-.16, -4.3, 1.62), (-.10, -3.75, 1.55), q(t)), k(t)), lambda t: vlerp(H, vlerp((-.13, .5, 1.36), (-.09, .5, 1.36), q(t)), k(t)), 42, 2.0, lambda t: vlerp(H, (-.3, .3, 1.3), k(t)), shake=.004)

def shot_close(D, E):
    h, H = cabin(True); s = lambda t: smooth(E["smile"], E["smile"] + .5, t); k = lambda t: smooth(.2, D, t)
    h.arms(lambda t: {"L": (-.5, .15), "R": (lerp(-.6, -1.72, smooth(.2, .7, t)) + .10 * math.sin(t * 9) * (t > .7) * (t < 1.7), .1)})
    bake(h.head, rot=lambda t: (.12, 0, lerp(-.1, -1.05, s(t)))); h.blink([E["smile"] + .1, D * .85]); h.brow(lambda t: (.02 * s(t), -.05)); bake(h.mouth, scale=lambda t: vlerp((1, .4, .35), (1.9, .4, .42), s(t)))
    dust((-.2, -.2, 1.6), (1.2, .5, .9), 40, col=(1, .7, .4), size=.005)
    camera(lambda t: vlerp((-.12, -4.0, 1.60), (H[0] + .06, H[1] - .75, H[2] + .10), k(t)), lambda t: vlerp((-.10, .5, 1.36), H, k(t)), 42, 2.2, lambda t: vlerp((-.4, .2, 1.4), H, smooth(D * .45, D, t)), shake=.004)

# ---------------------------------------------------------------- toy jet
def jet(parent=None, stripe=True, rear=False):
    r = empty((0, 0, 0), parent); B, M = mat("paint", (.82, .83, .84), .25), STEEL()
    prof = [(.001, -2.6), (.10, -2.56), (.24, -2.38), (.36, -2.05), (.42, -1.6), (.43, 0), (.43, 1.2), (.36, 1.9), (.22, 2.5), (.08, 2.95), (.001, 3.0)]
    lathe(prof, B, r, rot=(0, math.pi / 2, 0), n=48)                                                            # nose towards -X
    for sg in (-1, 1):
        prism([(-.5, 0), (.35, 0), (1.15, 2.6), (.75, 2.6)][::(1 if sg > 0 else -1)] if sg < 0 else [(-.5, 0), (.75, 2.6), (1.15, 2.6), (.35, 0)], .07, B, r, (0, 0, -.16), (sg * math.pi / 2, 0, 0), .02)
        prism([(2.5, 0), (2.78, .95), (3.0, .95), (3.05, 0)] if rear else [(2.2, 0), (2.6, .95), (2.85, .95), (2.8, 0)], .05, B, r, (0, 0, 1.22 if rear else .12), (sg * math.pi / 2, 0, 0), .015)
        lathe([(.10, -.36), (.17, -.34), (.185, -.1), (.15, .35), (.09, .45)], mat("paint", (.10, .14, .22), .3), r, (1.62, sg * .56, .10) if rear else (-.05, sg * .95, -.36), (0, math.pi / 2, 0), n=28)
        for i in range(17): box((.065, .02, .10), (-1.45 + i * .17, sg * .424, .10), mat("emit", (1, .74, .42), emit=1.6), r, .008)
    prism([(2.0, .30), (2.95, .25), (3.05, 1.25), (2.70, 1.25)], .07, mat("paint", (.03, .08, .20), .35), r, bevel=.02)
    if stripe: box((3.6, .875, .04), (.1, 0, -.06), mat("paint", (.03, .08, .20), .35), r, .004)
    box((.30, .50, .11), (-2.12, 0, .24), mat("paint", (.02, .03, .05), .1), r, .03, (0, -.55, 0)); return r

def shot_press(D, E):
    """Cut through the wall: crowded air inside, thin air outside, three beads to one."""
    wall(); slab(XI, .05, -HH, HH, glassy(alpha=.16)); middle(); slab(XO, .17, -HH, HH, glassy((.62, .84, .92), .40))
    beads(78, (-2.7, -.40, -2.0), (XI - .09, .8, 2.0), AIR, 1, 1.7, .05, emit=1.4); beads(12, (XI + .07, -.35, -1.35), (XM - .11, .8, 1.35), AIR, 2, 1.7, .05); beads(26, (XO + .16, -.40, -2.0), (2.6, .8, 2.0), OUT, 3, 1.7, .05, emit=1.6)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-2.9, -5.2, .3), (2.0, -6.6, .4), k(t)), lambda t: vlerp((-1.35, 0, 0), (.25, 0, 0), k(t)), 38, 4, lambda t: (0, -.3, 0))

def shot_bolts(D, E):
    """The windscreen frame: undersized bolts work loose and fly off."""
    world((.05, .08, .13), .8, (.12, .24, .42)); sky(24, low=(.20, .36, .56), high=(.02, .08, .24)); M = mat("metal", (.52, .55, .58), .32); sh = lambda t: .006 * math.sin(t * 95) * (1 + 1.5 * smooth(0, D, t))
    g = empty((0, 0, 0)); bake(g, loc=lambda t: (sh(t), 0, sh(t + .013))); box((7, .30, .95), (0, .2, 0), M, g, .03); box((7, .10, 2.2), (0, .30, -1.45), glassy(alpha=.30), g, .01); box((7, .5, 2.6), (0, .45, 1.75), DARK(), g, .03)
    for i, x in enumerate((-1.44, -.72, 0, .72, 1.44)):
        cyl(.135, .02, (x, .045, 0), mat("paint", (.012, .012, .014), .9), g, (math.pi / 2, 0, 0), 32); lathe([(.135, -.01), (.20, -.01), (.20, .012), (.135, .012), (.135, -.01)], DARK(), g, (x, .045, 0), (math.pi / 2, 0, 0), n=40)
        t0 = E["pops"][(2, 0, 4, 1, 3)[i]]; b = empty((x, 0, 0), g); cyl(.17, .10, (0, -.06, 0), STEEL(), b, (math.pi / 2, 0, 0), 6); cyl(.085, .5, (0, .22, 0), BRASS(), b, (math.pi / 2, 0, 0), 24)
        v = (.5 * math.sin(i * 2.1), -5.5, 1.2 + .5 * math.cos(i)); bake(b, loc=lambda t, x=x, t0=t0, v=v: (x + v[0] * max(0, t - t0), -.10 * smooth(t0 - .5, t0, t) + v[1] * max(0, t - t0), v[2] * max(0, t - t0) - 3 * max(0, t - t0) ** 2), rot=lambda t, t0=t0, i=i: (6 * max(0, t - t0), 2.5 * smooth(t0 - .6, t0, t) + 9 * max(0, t - t0), 3 * max(0, t - t0)))
    gone = lambda t: 1 - smooth(D * .40, D * .47, t)
    for z, rad, mm in ((.60, .150, SAFE()), (-.62, .088, BRASS())):               # difference exaggerated for legibility
        q = empty((-.25, -1.0, z)); cyl(.24, .16, (-.42, 0, 0), mm if z > 0 else STEEL(), q, (0, math.pi / 2, 0), 6); cyl(rad, .85, (.08, 0, 0), mm, q, (0, math.pi / 2, 0), 28); [lathe([(rad, -.02), (rad + .014, 0), (rad, .02)], mm, q, (.10 + .055 * i, 0, 0), (0, math.pi / 2, 0), n=28) for i in range(7)]
        bake(q, scale=lambda t: (max(.001, gone(t)),) * 3, rot=lambda t, z=z: (t * 1.6, .06 * math.sin(t * 3 + z), .12))
    area((-3, -4, 3), (0, 0, 0), 300, (1, .88, .72), 1.5); area((3, -3, -1), (0, 0, 0), 130, (.45, .72, 1), 1.6); area((0, -1.5, 3.5), (0, .2, 0), 90, (.9, .95, 1), 1)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-1.5, -3.4, .5), (.7, -3.9, .15), k(t)), lambda t: vlerp((-.35, 0, .02), (.1, 0, .02), k(t)), 42, 3.2, lambda t: (0, -.1, 0), kick=lambda t: .02)

def shot_cruise(D, E):
    """Jet above the clouds."""
    world((.10, .18, .30), .9, (.10, .24, .48)); sky(40); cotton(70, (-18, 16), (-3, 26), 4, 2.4, (.8, 2.2), -2.9); area((-8, -4, 9), (0, 6, -3), 5200, (1, .90, .76), 6)
    j = jet(); bake(j, loc=lambda t: (.12 * math.sin(t * .9), 0, .06 * math.sin(t * 1.7)), rot=lambda t: (.05 * math.sin(t * .8) - .10, .02, .22))
    area((-5, -7, 8), (0, 0, 0), 1500, (1, .93, .82), 2.5); area((6, -4, -1), (0, 0, 0), 380, (.5, .75, 1), 3); area((0, 6, 6), (0, 0, 0), 700, (.8, .9, 1), 2)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-3.9, -8.0, 2.2), (-1.7, -4.9, 1.0), k(t)), lambda t: vlerp((.2, 0, .1), (-.35, -.35, .1), k(t)), 40, 4, lambda t: (0, -.4, 0), shake=.01)

# ---------------------------------------------------------------- cut through the window wall (inside at -X, outside at +X)
XI, XM, XO, ZH, HH = -.98, -.10, .62, -.72, 1.45
def bounce(p, v, lo, hi, t):
    w = hi - lo; x = (p - lo + v * t) % (2 * w); return lo + (x if x < w else 2 * w - x)
def beads(n, lo, hi, col, seed, speed=1.3, r=.042, fade=None, emit=1.1):
    """Air as beads bouncing in a box: more beads, more pressure."""
    rnd, m = random.Random(seed), mat("emit", col, emit=emit)
    for _ in range(n):
        p, v = [rnd.uniform(a, b) for a, b in zip(lo, hi)], [rnd.choice((-1, 1)) * rnd.uniform(.5, 1) * speed for _ in range(3)]
        o = ball(r, p, m, n=12); bake(o, loc=lambda t, p=p, v=v: tuple(bounce(p[i], v[i], lo[i], hi[i], t) for i in range(3)))
        if fade: bake(o, scale=lambda t, f=fade: (f(t),) * 3)

def wall():
    world((.03, .05, .08), .7, (.08, .16, .28)); sky(18, strength=.8); cotton(12, (2, 12), (5, 14), 6, 1.2, (.6, 1.4), -2.4)
    A, F, P = mat("metal", (.62, .65, .68), .3), mat("vinyl", (.70, .50, .16), .95), mat("paint", CREAM_, .5)
    box((8, .1, 14), (-4.62, 1.0, 0), mat("paint", (.10, .085, .07), .8), None, 0)                               # cabin side backdrop
    for sg in (-1, 1):
        z = sg * (HH + 1.35); box((.12, 1.5, 2.5), (XO + .02, .2, z), A, None, .02); box((.95, 1.45, 2.42), (-.02, .22, z), F, None, .08); box((.09, 1.5, 2.6), (XI - .05, .2, z), P, None, .03)
        box((1.72, 1.5, .10), (-.17, .2, sg * (HH + .06)), DARK(), None, .02)
        for x in (XI, XM, XO): box((.20 if x == XM else .14, 1.52, .13), (x, .2, sg * HH), SAFE() if x == XM else DARK(), None, .025)
        for y in (0,): cyl(.04, .03, (XO + .09, -.58, z - sg * .8), DARK(), None, (0, math.pi / 2, 0), 12)
    area((-2.6, -4, 3), (-.2, 0, 0), 260, (1, .84, .66), 1.6); area((3.2, -3, 1.5), (0, 0, 0), 170, (.55, .80, 1), 1.6); area((2.5, 3, 4), (0, .2, 0), 260, (.85, .94, 1), 1.4)
def slab(x, w, z0, z1, m, parent=None): return box((w, 1.3, z1 - z0), (x, .2, (z0 + z1) / 2), m, parent, .012)
def middle(parent=None, gl=None):
    g = gl or glassy((.70, .88, .94), .34); slab(XM, .12, ZH + .055, HH, g, parent); slab(XM, .12, -HH, ZH - .055, g, parent)
    for s in (-1, 1): box((.17, 1.32, .035), (XM, .2, ZH + s * .065), SAFE(), parent, .01)

def shot_panes(D, E):
    """Exploded view: three panes glide apart."""
    world((.03, .05, .08), .7, (.10, .18, .30)); sky(22, low=(.045, .13, .19), high=(.006, .022, .045), strength=.9)
    ex = lambda t: smooth(E["split"], E["split"] + .9, t); A = [rrect(1.7, 2.5, .72), rrect(1.52, 2.3, .64)]
    for i, (y, al, m) in enumerate(((-1.35, .10, mat("paint", (.80, .76, .68), .4)), (0, .20, SAFE()), (1.45, .24, mat("metal", (.62, .65, .68), .3)))):
        g = empty((0, 0, 0)); d = (.06, .12, .18)[i]; frame(A[0], A[1], d + .06, m, g, bevel=.02); prism(rrect(1.54, 2.32, .65), d, glassy(alpha=al), g, bevel=0)
        bake(g, loc=lambda t, y=y, i=i: (lerp(0, (-.42, 0, .46)[i], ex(t)), lerp(y * .12, y, ex(t)), lerp(0, (-.30, 0, .30)[i], ex(t))), rot=lambda t, i=i: (0, 0, .10 * math.sin(t * .8 + i) * ex(t)))
        if i == 1:
            lathe([(.045, -.09), (.085, -.09), (.085, .09), (.045, .09), (.045, -.09)], SAFE(), g, (0, 0, -.78), (math.pi / 2, 0, 0), n=40)
            l = point((0, -.45, -.72), 0, (1, .25, .06), .1, g); bake_energy(l, lambda t: 26 * smooth(E["hole"], E["hole"] + .3, t))
    area((-3, -4, 3.5), (0, 0, 0), 420, (1, .90, .76), 1.8); area((3.5, -2, .5), (0, 0, 0), 220, (.45, .72, 1), 2); area((0, 4, 4), (0, 0, 0), 420, (.8, .92, 1), 2)
    k = lambda t: smooth(0, E["hole"], t); q = lambda t: smooth(E["hole"] - .15, D, t)
    camera(lambda t: vlerp(vlerp((-.4, -7.4, .4), (-3.1, -6.4, .9), k(t)), (-1.0, -3.6, -.45), q(t)), lambda t: vlerp((0, 0, 0), (0, 0, -.62), q(t)), 42, 3.2, lambda t: vlerp((0, -.6, 0), (0, -.1, -.78), q(t)))

def shot_hole(D, E):
    """The hole lets cabin air into the gap, so only the outer pane carries the load."""
    wall(); slab(XI, .05, -HH, HH, glassy(alpha=.16)); middle(); go = E["flow"]
    og = glassy((.62, .84, .92), .40); o = slab(XO, .17, -HH, HH, og); bake(o, loc=lambda t: (XO + .025 * smooth(go + .3, go + 1.3, t), .2, 0))
    ed = [box((.20, 1.34, .05), (XO, .2, sg * (HH - .10)), mat("emit", AIR, emit=2.2), None, .01) for sg in (-1, 1)]
    for b in ed: bake(b, scale=lambda t: (1, 1, max(.001, smooth(go + .6, go + 1.2, t))))
    beads(62, (-2.6, -.35, -2.0), (XI - .09, .8, 2.0), AIR, 1); beads(12, (XI + .07, -.35, -1.35), (XM - .11, .8, 1.35), AIR, 2); beads(9, (XO + .16, -.35, -2.2), (2.3, .8, 2.2), OUT, 3, 1.6)
    rnd, m = random.Random(9), mat("emit", AIR, emit=1.6)
    for i in range(24):                                                          # beads threading the hole one after another, then filling the gap
        t0, z1, y1, x1 = go + i * .085, rnd.uniform(-1.3, 1.35), rnd.uniform(-.3, .75), rnd.uniform(XM + .14, XO - .15); a = (XM - rnd.uniform(.35, .7), rnd.uniform(-.3, .5), ZH + rnd.uniform(-.5, .6)); vz = rnd.uniform(.5, 1.1)
        def path(t, t0=t0, a=a, z1=z1, y1=y1, x1=x1, vz=vz):
            u = (t - t0) / .32
            if u < 1: return vlerp(a, (XM, -.05, ZH), max(0, u) ** 1.5)
            w = min(1, (u - 1) / 1.6); s = max(0, t - t0 - .85)
            return (lerp(XM, x1, min(1, w * 1.4)), lerp(-.05, y1, w), bounce(lerp(ZH, z1, w), vz, -1.36, 1.36, s) if w >= 1 else lerp(ZH, z1, w))
        o = ball(.042, a, m, n=12); bake(o, loc=path, scale=lambda t, t0=t0: (smooth(t0 - .12, t0 + .05, t),) * 3)
    on = lambda t: smooth(E["load"] - .1, E["load"] + .35, t); l = point((XM, -.8, ZH), 0, (1, .28, .06), .12); bake_energy(l, lambda t: 22 * smooth(go - .4, go, t) * (1 - smooth(E["load"] - .45, E["load"] - .05, t)))
    gl = slab(XO, .19, -HH, HH, glassy(AIR, .42, .9)); bake(gl, loc=lambda t: (XO + .025 * on(t), .2, 0), scale=lambda t: (max(.001, on(t)), 1, max(.001, on(t)))); l2 = point((XO + .5, -1.0, .2), 0, AIR, .25); bake_energy(l2, lambda t: 70 * on(t))
    k = lambda t: smooth(0, go + .1, t); q = lambda t: smooth(E["load"] - .45, E["load"] + .8, t)
    camera(lambda t: vlerp(vlerp((-1.0, -7.2, .3), (-.55, -3.6, -.55), k(t)), (1.5, -5.9, .15), q(t)), lambda t: vlerp(vlerp((-.15, 0, 0), (XM, 0, ZH + .08), k(t)), (.42, 0, 0), q(t)), 42, 3.4, lambda t: (XM, -.3, 0))

def shot_crack(D, E):
    """The outer pane goes; the middle pane takes over."""
    wall(); slab(XI, .05, -HH, HH, glassy(alpha=.16)); tc, tb = E["crack"], E["burst"]
    hold = lambda t: smooth(tb, tb + .12, t); g = empty((0, 0, 0)); middle(g); bake(g, loc=lambda t: (.045 * hold(t) + ring(t - tb, .05, 7, 6), 0, 0))
    rnd = random.Random(12); G = glassy((.62, .84, .92), .42); zs = [-HH] + sorted(rnd.uniform(-HH + .15, HH - .15) for _ in range(9)) + [HH]; ys = (-.45, -.05, .35, .85)
    for a, b in zip(zs, zs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            c = ((y0 + y1) / 2, (a + b) / 2); o = box((.17, y1 - y0 - .004, b - a - .004), (XO, c[0], c[1]), G, None, .004); v = (rnd.uniform(3, 6.5), rnd.uniform(-1.6, .6), rnd.uniform(-1.2, 1.6)); w = [rnd.uniform(-7, 7) for _ in range(3)]
            bake(o, loc=lambda t, c=c, v=v: (XO + v[0] * max(0, t - tb), c[0] + v[1] * max(0, t - tb), c[1] + v[2] * max(0, t - tb) - 1.5 * max(0, t - tb) ** 2), rot=lambda t, w=w: tuple(q * max(0, t - tb) for q in w))
    for i in range(9):                                                           # cracks race across the outer pane
        z, pts = rnd.uniform(-.2, .5), [(XO - .09, -.46, .15)]
        a = rnd.uniform(0, 6.28)
        for j in range(9): pts.append((XO - .09 + rnd.uniform(0, .17), -.46, max(-HH, min(HH, pts[-1][2] + math.sin(a) * .17 + rnd.uniform(-.07, .07)))))
        c = rope([pts], mat("emit", (.9, .97, 1), emit=1.4), .009, strands=1); bake(c, scale=lambda t, i=i: (1, 1, 1) if tc + i * .05 <= t < tb else (0, 0, 0))
    beads(62, (-2.6, -.35, -2.0), (XI - .09, .8, 2.0), AIR, 1); beads(16, (XI + .07, -.35, -1.35), (XM - .11, .8, 1.35), AIR, 2)
    m = mat("emit", AIR, emit=1.6)
    for i in range(26):                                                          # gap air is lost outwards
        p = (rnd.uniform(XM + .14, XO - .15), rnd.uniform(-.3, .75), rnd.uniform(-1.3, 1.3)); v = (rnd.uniform(4, 7), rnd.uniform(-1, .5), rnd.uniform(-1, 1)); o = ball(.042, p, m, n=12)
        bake(o, loc=lambda t, p=p, v=v, i=i: tuple(a + b * max(0, t - tb) + .03 * wob(t, i + j, 3) for j, (a, b) in enumerate(zip(p, v))))
    for i in range(34):                                                          # after that, only a thin trickle through the hole
        t0 = tb + .35 + i * .19; o = ball(.034, (XM - .4, -.05, ZH), m, n=12); vv = (rnd.uniform(1.6, 2.4), rnd.uniform(-.2, .1), rnd.uniform(-.3, .3))
        bake(o, loc=lambda t, t0=t0, vv=vv: (XM - .35 + max(0, t - t0) * vv[0], -.05 + vv[1] * max(0, t - t0), ZH + vv[2] * max(0, t - t0 - .2)), scale=lambda t, t0=t0: (1, 1, 1) if t >= t0 else (0, 0, 0))
    sparks((XO + .1, -.3, .2), tb, tb + .06, 50, col=(.8, .93, 1), direction=(1, -.3, .1), speed=5, spread=1.4, seed=2, size=.010)
    l = point((XM + .3, -.8, 0), 0, (1, .22, .05), .2); bake_energy(l, lambda t: 95 * hold(t))
    k = lambda t: smooth(tb - .1, tb + 1.4, t)
    lk = lambda t: smooth(E["leak"] - .3, D, t)
    camera(lambda t: vlerp(vlerp((1.9, -6.2, .7), (.25, -5.4, -.1), k(t)), (.75, -3.1, -.62), lk(t)), lambda t: vlerp(vlerp((.35, 0, .1), (-.05, 0, -.12), k(t)), (.12, 0, ZH + .06), lk(t)), 42, 3.4, lambda t: (.2, -.4, 0), kick=lambda t: .10 * math.exp(-5 * (t - tb)) if t >= tb else .01 * smooth(tc, tb, t))

# ---------------------------------------------------------------- cockpit, 1990
def cockpit(out, night=False):
    """Dollhouse cockpit, nose to the left. out(t): 0 seated .. 1 captain pulled through the windscreen frame."""
    world((.08, .14, .22), .9, (.12, .26, .46)); sky(30, low=(.62, .78, .90), high=(.08, .24, .50)); cotton(44, (-40, 10), (4, 20), 8, 7., (.8, 1.9), -1.7); area((-8, -2, 9), (0, 9, -1), 4200, (1, .90, .76), 6); cotton(9, (-30, 6), (2.6, 4), 11, 15., (.4, .8), .2)
    S, L, C = mat("metal", (.60, .63, .66), .3), mat("paint", (.16, .20, .20), .6), mat("paint", (.055, .065, .07), .6)
    shell = [(2.6, -.12), (-1.55, -.12), (-2.15, .08), (-2.48, .46), (-2.42, .86), (-1.62, 1.34)]; roof = [(-1.0, 2.05), (.2, 2.62), (2.6, 2.70)]
    def skin(pts, th=.12):
        for a, b in zip(pts, pts[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]; box((math.hypot(dx, dz) + .07, 1.7, th), ((a[0] + b[0]) / 2, .35, (a[1] + b[1]) / 2), S, None, .03, (0, -math.atan2(dz, dx), 0))
    skin(shell); skin(roof)
    prism([(2.6, -.1), (2.6, 2.68), (.2, 2.58), (-1.0, 2.02), (-1.62, 1.34), (-2.42, .86), (-2.48, .46), (-2.15, .08), (-1.55, -.1)], .06, L, None, (0, 1.18, 0), bevel=0)
    for x in (.35, 1.25): prism(rrect(.52, .60, .14), .05, mat("emit", (.55, .74, .92), emit=1.0), None, (x, 1.14, 1.75), bevel=0); frame(rrect(.62, .70, .18), rrect(.50, .58, .13), .07, C, None, (x, 1.12, 1.75), .01)
    for p in ((-1.62, 1.34), (-1.0, 2.05)): box((.12, 1.74, .12), (p[0], .35, p[1]), DARK(), None, .03, (0, .7, 0))
    # panel, yokes, lights
    prism([(-1.95, .15), (-1.05, .15), (-1.20, 1.02), (-1.72, 1.22)], 1.4, C, None, (0, .38, 0), bevel=.03); rnd = random.Random(4)
    for i in range(16): cyl(.052, .03, (-1.09 - .013 * (i // 4) * 2.2, -.18 + .3 * (i % 4), .42 + .17 * (i // 4)), mat("emit", rnd.choice([(1, .72, .35), (.4, 1, .6), (.8, .92, 1)]), emit=1.6), None, (0, math.pi / 2, 0), 16)
    for y in (.05, .72): cyl(.025, .5, (-.86, y, .82), DARK(), None, (0, -.5, 0), 12); box((.05, .34, .22), (-.74, y, 1.06), C, None, .03)
    for y in (.05, .72): box((.6, .5, .14), (-.18, y, .44), mat("vinyl", NAVY, .8), None, .05); box((.14, .5, .95), (.14, y, .86), mat("vinyl", NAVY, .8), None, .05); box((.4, .3, .36), (-.15, y, .18), C, None, .02)
    # crew: white shirts, dark trousers
    U = dict(coat=(.80, .82, .84), pants=(.02, .03, .06)); w = lambda t: math.sin(t * 21) * .11 + .06 * math.sin(t * 33)
    cap = fig((-.22, .05, .02), yaw=-math.pi / 2, hair=(.30, .28, .26), **U); sit(cap); legs = [(o, tuple(o.location), tuple(o.rotation_euler)) for o in cap.root.children if o.type == "MESH" and abs(o.location[0]) > .1]
    bake(cap.root, loc=lambda t: vlerp((-.22, .05, .02), (-1.40, .10, 1.60), out(t)), rot=lambda t: (0, 0, -math.pi / 2))
    for o, l0, r0 in legs:
        up = r0[0] < -1; bake(o, loc=lambda t, up=up, l0=l0: vlerp(l0, (l0[0], .02 if up else .25, .5 if up else .10), out(t)), rot=lambda t, up=up: ((lerp(-1.45, .52, out(t)) if up else lerp(-.2, .52, out(t))), 0, 0))
    bake(cap.body, rot=lambda t: (-.80 * out(t) + .10 * w(t) * out(t), 0, 0)); bake(cap.head, rot=lambda t: (-.10 * out(t) + .5 * w(t) * out(t), 0, 0)); cap.arms(lambda t: {"L": (lerp(-1.1, 2.75 + 1.4 * w(t), out(t)), lerp(.1, .45, out(t))), "R": (lerp(-1.1, 2.55 + 1.4 * w(t + .3), out(t)), lerp(.1, .5, out(t)))})
    cop = fig((-.22, .72, .02), yaw=-math.pi / 2, hair=(.10, .05, .02), **U); sit(cop); cop.arms(lambda t: (-1.15 + .3 * w(t) * out(t), .05)); bake(cop.head, rot=lambda t: (.06 + .3 * w(t) * out(t), 0, -.25 * out(t)))
    area((-3, -5, 4.5), (-.6, 0, 1.4), 620, (1, .93, .82), 2); area((3, -3.4, 1.6), (-.2, .2, 1.2), 130, (1, .74, .46), 1.6); area((-3.5, 1, 5), (-1, .2, 1.8), 380, (.8, .92, 1), 1.5); point((.6, -.1, 2.3), 26, (1, .8, .55), .15)
    return cap, cop

def streaks(t0, n=26, seed=0):
    rnd, m = random.Random(seed), mat("emit", (.85, .94, 1), emit=1.3)
    for i in range(n):
        y, z, sp, ph = rnd.uniform(-1.4, 1.2), rnd.uniform(-.6, 3.9), rnd.uniform(15, 24), rnd.random()
        o = capsule(.006, .003, rnd.uniform(.5, 1.3), (-6, y, z), m, None, (0, -math.pi / 2, 0), 6); bake(o, loc=lambda t, y=y, z=z, sp=sp, ph=ph: (-6 + ((t * sp + ph * 13) % 13), y, z), scale=lambda t: (1, 1, 1) if t >= t0 else (0, 0, 0))

def shot_blowout(D, E):
    tb = E["blow"]; out = lambda t: smooth(tb + .06, tb + .42, t); cap, cop = cockpit(out); streaks(tb, 30, 1)
    pn = empty((-1.31, .35, 1.695), None, (0, -math.atan2(.71, .62), 0)); box((.92, 1.5, .07), (0, 0, 0), glassy(alpha=.30), pn, .01); [box((.94, .06, .10), (0, y, 0), S_(), pn, .01) for y in (-.74, .74)]
    base = tuple(pn.rotation_euler); bake(pn, loc=lambda t: (-1.31 + 9 * max(0, t - tb) ** 1.5, .35 - .8 * max(0, t - tb), 1.70 + 5.5 * max(0, t - tb)), rot=lambda t: (base[0] + 5 * max(0, t - tb), base[1] + 9 * max(0, t - tb), 0))
    rnd = random.Random(7)
    for i in range(14):                                                          # loose papers sucked towards the opening
        p = (rnd.uniform(-.6, 1.8), rnd.uniform(-.3, .8), rnd.uniform(.9, 2.0)); o = box((.17, .13, .004), p, mat("paint", (.9, .88, .82), .7), None, 0); t0 = tb + rnd.uniform(0, .35)
        bake(o, loc=lambda t, p=p, t0=t0: (lambda u: tuple(lerp(a, b, u) for a, b in zip(p, (-1.31, .35, 1.75))) if u < 1 else (-1.31 + 8 * (t - t0 - .4), .35, 1.9 + 3 * (t - t0 - .4)))(clamp((t - t0) / .4) ** 1.6 if t < t0 + .4 else 1), rot=lambda t, i=i, t0=t0: (i + 9 * max(0, t - t0), i * 2 + 7 * max(0, t - t0), 0), scale=lambda t, t0=t0: (1, 1, 1) if t >= tb - .01 else (0, 0, 0))
    k = lambda t: smooth(tb - .1, tb + .7, t)
    camera(lambda t: vlerp(vlerp((.6, -7.8, 1.5), (-.75, -5.6, 1.45), smooth(0, tb, t)), (-1.3, -6.6, 2.3), k(t)), lambda t: vlerp(vlerp((-.45, .2, 1.25), (-1.0, .2, 1.45), smooth(0, tb, t)), (-.80, .2, 1.85), k(t)), 40, 4, lambda t: (-.8, 0, 1.6), kick=lambda t: .13 * math.exp(-3 * (t - tb)) + .012 if t >= tb else 0)
def S_(): return mat("metal", (.60, .63, .66), .3)

def shot_grip(D, E):
    """The crew hold on to him."""
    out = lambda t: 1.; cap, cop = cockpit(out); streaks(-1, 30, 2); w = lambda t: math.sin(t * 9) * .03
    ste = fig((-.52, .02, .60), (.60, .06, .05), pants=(.02, .03, .06), yaw=-math.pi / 2, hair=(.05, .03, .02)); box((.50, .6, .56), (-.60, -.02, .28), mat("paint", (.055, .065, .07), .6), None, .03)
    bake(ste.root, loc=lambda t: (-.67 + w(t), .04, .62 + .5 * w(t + .1))); bake(ste.body, rot=lambda t: (-.10 + w(t), 0, 0)); [setattr(a, "scale", (1.05, 1.05, 1.32)) for a in ste.arm.values()]; ste.arms(lambda t: (-2.02 + .5 * w(t), -.06)); bake(ste.head, rot=lambda t: (-.10, .05, .12 * wob(t, 3, 2)))
    ste.brow(lambda t: (.02, .45)); l = point((-1.0, -.7, 1.75), 0, (1, .25, .06), .15); bake_energy(l, lambda t: 22)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-2.8, -6.6, 2.6), (-1.2, -4.7, 1.85), k(t)), lambda t: vlerp((-.75, .2, 1.85), (-.80, .1, 1.75), k(t)), 40, 3.2, lambda t: (-.8, 0, 1.7), kick=lambda t: .012)

def shot_landed(D, E):
    """Touchdown."""
    td = E["touch"]; world((.10, .14, .20), .9, (.20, .28, .40)); sky(60, low=(.95, .74, .52), high=(.16, .30, .52), warm=(.98, .84, .68), strength=1.1)
    box((300, 130, .1), (0, 24, -.06), mat("concrete", (.10, .16, .06), .9, scale=1), None, 0); box((300, 6, .1), (0, 0, -.04), mat("concrete", (.10, .105, .11), .8, scale=2), None, 0)
    g = empty((0, 0, 0)); v = lambda t: 11 * t - .9 * t * t; bake(g, loc=lambda t: (v(t), 0, 0))
    for i in range(-24, 6): box((1.5, .13, .02), (i * 3.2, 0, .02), mat("paint", (.82, .82, .78), .6), g, 0); [ball(.06, (i * 3.2, y, .06), mat("emit", (1, .85, .55), emit=8), g, n=10) for y in (-3.1, 3.1)]
    cotton(16, (-40, 30), (34, 52), 5, 2., (1.5, 3.4), 7.5)
    for i in range(22): rr = random.Random(i); ball(rr.uniform(.8, 1.6), (i * 7 - 110, 20 + rr.uniform(0, 8), .5), mat("vinyl", (.05, .10, .035), .9), g, (1.3, 1, .8), n=16)
    j = jet(rear=True); hgt = lambda t: .98 + 1.0 * (1 - smooth(-.6, td, t)) + ring(t - td, .05, 2.4, 3); bake(j, loc=lambda t: (0, 0, hgt(t)), rot=lambda t: (0, lerp(.10, .0, smooth(td + .2, td + 1.0, t)), 0))
    T, M = mat("vinyl", (.015, .015, .017), .8), STEEL()
    for x, y in ((-1.7, 0), (.35, -.35), (.35, .35)):
        cyl(.035, .5, (x, y, -.55), M, j, n=12)
        for s in (-.07, .07): lathe([(.05, -.045), (.15, -.045), (.17, -.02), (.17, .02), (.15, .045), (.05, .045)], T, j, (x, y + s, -.80), (math.pi / 2, 0, 0), n=24)
    rnd = random.Random(3)
    for i in range(34):                                                          # tyre smoke
        p = (.35, rnd.choice((-.35, .35)), .06); t0 = td + rnd.uniform(0, .25); o = ball(.10, p, mat("vinyl", (.70, .70, .70), .95), n=14); dz, dy = rnd.uniform(.15, .6), rnd.uniform(-.4, .4)
        bake(o, loc=lambda t, p=p, t0=t0, dz=dz, dy=dy: (p[0] + 9 * max(0, t - t0), p[1] + dy * max(0, t - t0), p[2] + dz * max(0, t - t0)), scale=lambda t, t0=t0: (lambda u: (u, u, u))(max(0, .6 + 2.2 * (t - t0)) * max(0, 1 - (t - t0) / .8)) if t >= t0 else (0, 0, 0))
    area((-9, -10, 9), (0, 0, .6), 2600, (1, .82, .60), 4); area((8, -7, 3), (0, 0, 1), 700, (.55, .75, 1), 4); area((0, 9, 7), (0, 0, 1), 900, (1, .75, .5), 3)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-6.8, -9.5, 1.0), (-3.4, -7.4, 1.5), k(t)), lambda t: vlerp((.2, 0, 1.75), (-.1, 0, 1.25), k(t)), 38, 4, lambda t: (0, -.4, 1), kick=lambda t: .05 * math.exp(-5 * (t - td)) if t >= td else 0)
