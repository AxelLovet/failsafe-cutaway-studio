"""FAILSAFE #3: the red glass bulb of a fire sprinkler. One function per shot; camera looks towards +Y, Z is up."""
import math, random
import bpy, os
from kit import *

HERO = dict(coat=(.90, .50, .06), pants=(.03, .07, .13), style="short", shirt=(.8, .75, .65))
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "ArchivoBlack-Regular.ttf")
WATER = (.30, .62, .95)
def S_(): return mat("metal", (.60, .63, .66), .3)

# ---------------------------------------------------------------- materials & effects
def own(name, col, alpha=1., emit=0., rough=.1, ecol=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; I = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = rough; I["Alpha"].default_value = alpha; I["Coat Weight"].default_value = 1 if rough < .3 else 0
    I["Emission Color"].default_value = (*(ecol or col), 1); I["Emission Strength"].default_value = emit
    if alpha < 1: m.surface_render_method = "BLENDED"
    return m

def puff_mat(col, strength, density, seed):
    """Soft, uneven, self-coloured volume look on a sphere: used for flames, smoke and steam."""
    m = bpy.data.materials.new("puff"); m.use_nodes = True; m.surface_render_method = "BLENDED"; n, L = m.node_tree.nodes, m.node_tree.links; b = next(x for x in n if x.type == "BSDF_PRINCIPLED"); I = b.inputs
    I["Base Color"].default_value = (0, 0, 0, 1); I["Specular IOR Level"].default_value = 0; I["Emission Color"].default_value = (*col, 1); I["Emission Strength"].default_value = strength
    lw, mr, ns, cr, mu, tc, mp = [n.new("ShaderNode" + k) for k in ("LayerWeight", "MapRange", "TexNoise", "MapRange", "Math", "TexCoord", "Mapping")]
    mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .05, .72, density, 0
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 3.2, 2; cr.inputs[1].default_value, cr.inputs[2].default_value = .30, .72; mp.inputs["Location"].default_value = (seed * 3.1, seed * 1.7, 0)
    L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], ns.inputs["Vector"]); L.new(ns.outputs[0], cr.inputs[0]); L.new(lw.outputs["Facing"], mr.inputs[0]); mu.operation = "MULTIPLY"
    L.new(mr.outputs[0], mu.inputs[0]); L.new(cr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], I["Alpha"]); return m

def plume(c, w, h, n, amount, kind="fire", rate=1.1, seed=0, parent=None):
    """Looping column of puffs. amount(t) in 0..1 scales it; puffs are invisible when they wrap around."""
    if kind == "fire": n = int(n * 1.9)
    rnd = random.Random(seed); pal = {"fire": [((1, .47, .075), 1.25, .55), ((1, .20, .012), .95, .55), ((1, .065, .002), .62, .50)], "smoke": [((.16, .16, .17), 1, .42), ((.10, .10, .11), 1, .5)], "steam": [((.62, .68, .74), 1, .26), ((.50, .56, .62), 1, .30)]}[kind]
    ms = [puff_mat(*p, seed + i + j * .37) for i, p in enumerate(pal) for j in range(2)]
    for i in range(n):
        ph, x, y, tw, k = i / n + rnd.uniform(0, .5 / n), rnd.gauss(0, .38) * w, rnd.gauss(0, .30) * w, rnd.uniform(-3, 3), rnd.uniform(.75, 1.25)
        m = ms[min(len(ms) - 1, int(min(.999, abs(x) / (.62 * w + 1e-6) + rnd.uniform(0, .25)) * len(ms)))] if kind == "fire" else ms[int(rnd.random() * len(ms))]; o = ball(1, c, m, parent, n=20); o.visible_shadow = False
        def st(t, ph=ph): return (t * rate * k + ph) % 1
        def loc(t, x=x, y=y, i=i):
            u = st(t); q = (1 - .82 * u) if kind == "fire" else (1 + 1.1 * u)
            return (c[0] + x * q + .10 * w * wob(t, i + seed, 1.6), c[1] + y * q, c[2] + h * (u ** .85) * (.35 + .65 * amount(t)))
        def scl(t):
            u = st(t); e = min(1, u * 7, (1 - u) * 5); s = (.25 * (1 - .60 * u) if kind == "fire" else .26 + .42 * u) * w * e * (amount(t) ** .6 if amount(t) > .01 else 0)
            return (s, s, s * (2.9 if kind == "fire" else 1))
        bake(o, loc=loc, rot=lambda t, tw=tw, i=i: (i, tw * t, i * 2), scale=scl)

def fire_light(c, energy, amount, seed=0, r=.25): l = point(c, 0, (1, .40, .09), r); bake_energy(l, lambda t: energy * amount(t) * (1 + .35 * wob(t, seed, 7))); return l

def spray(c, on, n=150, r0=.5, v=(1.5, 2.9), fall=3.2, size=.020, g=6.5, seed=0, parent=None):
    """Umbrella of drops leaving the deflector; loops while on(t) > 0."""
    rnd, m = random.Random(seed), own("drop", (.42, .70, .95), .72, .16, .04)
    T = (v[0] * .25 + math.sqrt(2 * fall / g))
    for i in range(n):
        a, s, ph, up = rnd.uniform(0, 6.283), rnd.uniform(*v), rnd.random(), rnd.uniform(-.5, .5); o = ball(size * rnd.uniform(.6, 1.3), c, m, parent, n=8)
        def u(t, ph=ph): return (t / T + ph) % 1
        def loc(t, a=a, s=s, up=up): x = u(t) * T; return (c[0] + math.cos(a) * (r0 + s * x), c[1] + math.sin(a) * (r0 + s * x), c[2] + up * x - g / 2 * x * x)
        def rot(t, a=a, s=s, up=up): x = u(t) * T; return Vector((math.cos(a) * s, math.sin(a) * s, up - g * x)).to_track_quat("Z", "Y").to_euler()
        bake(o, loc=loc, rot=rot, scale=lambda t: (lambda e: (e, e, e * 3.4))(on(t) * min(1, u(t) * 12, (1 - u(t)) * 12)))

# ---------------------------------------------------------------- the head
def head(parent=None, loc=(0, 0, 0), scale=1., bulb=True, brass=True, fine=True):
    """Pendent sprinkler, deflector down. Origin at the deflector centre; bulb between z=.16 and z=.98."""
    r = empty(loc, parent); r.scale = (scale,) * 3; M = BRASS() if brass else S_(); N = 48 if fine else 16
    lathe([(.30, 1.18), (.42, 1.20), (.42, 1.46), (.33, 1.50)], M, r, n=6, sharp=True)
    for i in range(7 if fine else 2): lathe([(.27, -.03), (.315, 0), (.27, .03)], M, r, (0, 0, 1.55 + i * .075), n=N)
    cyl(.27, .62, (0, 0, 1.76), M, r, n=N); cyl(.17, .10, (0, 0, 1.15), M, r, n=N)
    for sg in (-1, 1):
        p = [(sg * (lerp(.34, .12, (i / 36) ** 1.7) + .27 * math.sin(math.pi * i / 36) ** 1.2), 0, 1.22 - 1.20 * i / 36) for i in range(37)]; rope([p], M, .085, r, strands=1, sides=10)
    lathe([(.001, -.02), (.16, -.02), (.17, .05), (.10, .15), (.001, .16)], M, r, n=N)
    d = empty((0, 0, 0), r); lathe([(.001, -.055), (.40, -.055), (.42, -.04), (.40, -.02), (.001, -.02)], M, d, n=N)
    for i in range(14): q = 2 * math.pi * i / 14; box((.20, .085, .035), (.49 * math.cos(q), .49 * math.sin(q), -.045), M, d, .008, (0, .12, q))
    cap = lathe([(.001, 0), (.15, 0), (.17, .02), (.17, .07), (.10, .10), (.001, .10)], SAFE() if not bulb else M, r, (0, 0, 1.00), n=N); B = None
    if bulb:
        B = empty((0, 0, 0), r); red = own("bulbred", (.62, .006, .002), .62, .22, .04, (1, .02, .002)); prof = [(.001, .14), (.05, .15), (.075, .20), (.125, .34), (.142, .56), (.125, .78), (.075, .92), (.05, .97), (.001, .985)]
        lathe(prof, red, B, n=N); lathe([(a * 1.10, .565 + (z - .565) * 1.02) for a, z in prof], own("shellglass", (1, .75, .68), .05, .0, .02), B, n=N)
    else: lathe([(.001, .15), (.09, .16), (.06, .40), (.06, .75), (.09, .99), (.001, 1.0)], SAFE(), r, n=N)
    return dict(root=r, bulb=B, cap=cap, deflector=d)

def bubble(b, k=lambda t: 1.):
    o = ball(.066, (.02, -.07, .80), own("bubble", (1, .86, .78), .92, .55, .02), b, n=24); bake(o, scale=lambda t: (k(t),) * 3, loc=lambda t: (.02 + .012 * math.sin(t * 2.1), -.07, .80 + .008 * math.sin(t * 3))); return o

def fig(*a, **k):
    f = Figure(*a, **k)
    if f.mouth and not k.get("beard"): f.mouth.location = (0, -.247, .125)      # seated on the face, never floating in profile
    return f

def old_head(loc, opens=None):
    """1880s idea, after Parmelee's patent: a pierced brass rose sealed by a cap soldered on with low-melting metal (vermilion band)."""
    r = empty(loc); M = BRASS(); cyl(.045, .30, (0, 0, .30), M, r, n=16); lathe([(.05, .14), (.075, .15), (.075, .20), (.05, .22)], M, r, n=6, sharp=True)
    lathe([(.001, -.035), (.05, -.03), (.085, 0), (.095, .05), (.08, .11), (.045, .14)], M, r, n=24)
    c = empty((0, 0, 0), r); lathe([(.001, -.075), (.07, -.07), (.115, -.03), (.125, .04), (.125, .075), (.10, .075)], M, c, n=28); lathe([(.10, .075), (.132, .075), (.132, .115), (.095, .115), (.10, .075)], SAFE(), c, n=28)
    if opens is not None: bake(c, loc=lambda t: (.5 * max(0, t - opens), -.3 * max(0, t - opens), -4.6 * max(0, t - opens) ** 2), rot=lambda t: (5 * max(0, t - opens), 7 * max(0, t - opens), 0))
    return r

def ceiling(z=1.52, warm=True):
    c = mat("paint", (.80, .77, .72), .6); o = [(8 * math.cos(6.283 * i / 48), 8 * math.sin(6.283 * i / 48)) for i in range(48)]
    v = [(x, y, 0) for x, y in o] + [(.36 * math.cos(6.283 * i / 48), .36 * math.sin(6.283 * i / 48), 0) for i in range(48)]
    import kit; kit._obj("ceil", v, [(i, 48 + i, 48 + (i + 1) % 48, (i + 1) % 48) for i in range(48)], c, None, (0, 0, z))
    lathe([(.36, 0), (.70, -.015), (.72, .01), (.36, .06)], mat("paint", (.88, .86, .82), .35), None, (0, 0, z - .01), n=64)
    if warm:                                                                     # out-of-focus home behind the macro shots
        box((30, .1, 14), (0, 7.5, -5), mat("emit", (.030, .062, .066), emit=1.), None, 0)

def studio_lights(e=1.): area((-2.6, -3.2, 1.0), (0, 0, .6), 95 * e, (1, .88, .74), 1.2); area((2.8, -2.0, -.2), (0, 0, .6), 48 * e, (.45, .72, 1), 1.4); area((.4, 2.4, .7), (0, 0, .6), 60 * e, (1, .72, .45), .9)

# ---------------------------------------------------------------- macro shots
def shot_hook(D, E):
    world((.04, .06, .07), .6, (.14, .16, .17)); ceiling(); h = head(); bubble(h["bulb"]); studio_lights()
    g = E["glint"]; l = point((-.35, -.55, .6), 0, (1, .35, .12), .05); bake_energy(l, lambda t: 1.2 + 7 * math.exp(-((t - g) / .28) ** 2) + 1.5 * smooth(1.4, 2.4, t))
    k = lambda t: smooth(0, D, t); dust((0, -.6, .4), (1.2, .5, .9), 26, col=(1, .8, .6), size=.005)
    camera(lambda t: (lambda a, d: (math.sin(a) * d, -math.cos(a) * d, lerp(.42, -.05, k(t))))(lerp(-.75, .55, k(t)), lerp(2.0, 3.6, k(t))), lambda t: vlerp((0, 0, .60), (0, 0, .62), k(t)), 48, 2.6, lambda t: (0, -.12, .58), shake=.004)

def cut_pipe():
    """Supply pipe and head cut open to show the water waiting behind the cap."""
    P, W = mat("paint", (.10, .13, .14), .4), own("waterbody", WATER, .34, .16, .6)
    for z in (2.12, 3.75): box((9, 1.1, .14), (0, .45, z), P, None, .02) if z > 3 else [box((4.2, 1.1, .14), (sg * 2.42, .45, z), P, None, .02) for sg in (-1, 1)]
    box((9, .12, 1.7), (0, 1.0, 2.95), P, None, 0); box((9, .95, 1.5), (0, .42, 2.94), W, None, 0)
    for sg in (-1, 1): box((.13, 1.0, 1.06), (sg * .30, .40, 1.62), BRASS(), None, .015); box((.16, 1.0, .26), (sg * .46, .40, 1.30), BRASS(), None, .02)
    box((.46, .9, 1.12), (0, .42, 1.62), W, None, 0); box((.62, .1, 1.1), (0, .92, 1.62), BRASS(), None, 0)

def drops_in_pipe(n, push, seed=1):
    rnd, m = random.Random(seed), own("drop", (.42, .70, .95), .72, .16, .04)
    def bn(p, v, lo, hi, t): w = hi - lo; x = (p - lo + v * t) % (2 * w); return lo + (x if x < w else 2 * w - x)
    for i in range(n):
        neck = i < n * .24; lo, hi = ((-.18, -.05, 1.12), (.18, .5, 2.2)) if neck else ((-3.2, -.05, 2.26), (3.2, .75, 3.6)); p = [rnd.uniform(a, b) for a, b in zip(lo, hi)]; v = [rnd.choice((-1, 1)) * rnd.uniform(.5, 1) * (1.0 if neck else 1.3) for _ in range(3)]
        o = ball(.045, p, m, n=12); bake(o, loc=lambda t, p=p, v=v, lo=lo, hi=hi: tuple(bn(p[j], v[j], lo[j], hi[j], t + .5 * push(t)) for j in range(3)))

def bare_head(cut=True):
    """Arms, deflector, cap and bulb without the threaded body, for the cutaway."""
    r = empty((0, 0, 0)); M = BRASS()
    for sg in (-1, 1): rope([[(sg * (lerp(.38, .12, (i / 36) ** 1.7) + .25 * math.sin(math.pi * i / 36) ** 1.2), .1, 1.22 - 1.20 * i / 36) for i in range(37)]], M, .085, r, strands=1, sides=10)
    lathe([(.001, -.02), (.16, -.02), (.17, .05), (.10, .15), (.001, .16)], M, r, n=40); lathe([(.001, -.055), (.40, -.055), (.42, -.04), (.40, -.02), (.001, -.02)], M, r, n=48)
    for i in range(14): q = 2 * math.pi * i / 14; box((.20, .085, .035), (.49 * math.cos(q), .49 * math.sin(q), -.045), M, r, .008, (0, .12, q))
    cap = lathe([(.001, 0), (.15, 0), (.21, .02), (.21, .08), (.10, .11), (.001, .11)], M, r, (0, 0, .99), n=40); B = empty((0, 0, 0), r); red = own("bulbred", (.62, .006, .002), .62, .22, .04, (1, .02, .002)); prof = [(.001, .14), (.05, .15), (.075, .20), (.125, .34), (.142, .56), (.125, .78), (.075, .92), (.05, .97), (.001, .985)]
    lathe(prof, red, B, n=40); lathe([(a * 1.10, .565 + (z - .565) * 1.02) for a, z in prof], own("shellglass", (1, .75, .68), .05, .0, .02), B, n=40); return r, cap, B

def shot_valve(D, E):
    world((.03, .05, .06), .6, (.08, .14, .18)); cut_pipe(); r, cap, B = bare_head(); bubble(B); p = E["push"]; ps = lambda t: smooth(p, p + .5, t); drops_in_pipe(120, ps)
    bake(cap, loc=lambda t: (.006 * wob(t, 1, 22) * ps(t), 0, .99 - .012 * ps(t))); box((30, .1, 16), (0, 7.5, 0), mat("emit", (.012, .045, .055), emit=1.), None, 0)
    l = point((0, -.7, .6), 0, (1, .22, .05), .08); bake_energy(l, lambda t: 1.5 + 7 * ps(t)); studio_lights(1.1); area((-3, -4, 4.5), (0, 0, 2.8), 190, (.75, .9, 1), 1.6)
    k = lambda t: smooth(0, D, t)
    camera(lambda t: vlerp((-1.6, -6.6, 2.7), (.55, -4.7, .9), k(t)), lambda t: vlerp((0, .2, 1.95), (0, .1, .74), k(t)), 42, 3.4, lambda t: (0, 0, lerp(2.3, .9, k(t))), shake=.005)

def cracks(B, t0, t1, n=9, seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        a, z, pts = rnd.uniform(-2.6, -.5), rnd.uniform(.32, .80), []
        for j in range(8):
            rr = .152 * math.sin(math.pi * clamp((z - .14) / .85)) ** .55 + .004; pts.append((rr * math.cos(a), rr * math.sin(a), z)); a += rnd.uniform(-.22, .30); z = clamp(z + rnd.uniform(-.09, .09), .24, .90)
        o = rope([pts], mat("emit", (1, .92, .82), emit=2.4), .0045, B, strands=1); s = lerp(t0, t1, i / n); bake(o, scale=lambda t, s=s: (1, 1, 1) if t >= s else (0, 0, 0))

def tag(text, loc, t0, size=.13):
    """Small dark tag with a number: readable in any language."""
    g = empty(loc); c = bpy.data.curves.new("txt", "FONT"); c.body = text; c.size = size; c.align_x, c.align_y = "CENTER", "CENTER"; c.extrude = .004; c.font = bpy.data.fonts.load(FONT); c.materials.append(mat("emit", (1, .90, .76), emit=1.5))
    o = bpy.data.objects.new("txt", c); bpy.context.collection.objects.link(o); o.parent = g; o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -.022, 0); w = size * .66 * len(text) + .08; box((w, .03, size * 1.45), (0, 0, 0), mat("paint", (.012, .040, .048), .5), g, .012)
    bake(g, scale=lambda t: (max(.001, smooth(t0, t0 + .16, t) * (1 + .12 * math.exp(-9 * max(0, t - t0)))),) * 3); return g

def shot_heat(D, E):
    world((.035, .03, .03), .6, (.12, .09, .07)); ceiling(); h = head(); b = E["boil"]; k = lambda t: smooth(0, D, t); q = lambda t: smooth(b, D * .86, t); bubble(h["bulb"], lambda t: max(.02, 1 - q(t))); cracks(h["bulb"], D * .90, D * .99); tag("68°C", (-.015, -.30, 1.0), D * .70, .105)
    am = lambda t: smooth(-.3, 1.0, t); plume((-.1, .5, -2.7), 1.5, 2.7, 34, am, seed=4); fire_light((0, -.6, -1.3), 260, am, 1, .4); fire_light((-.7, 1.0, -1.0), 120, am, 5, .4); studio_lights(.45)
    rnd, m = random.Random(6), own("spark_in", (1, .75, .5), 1, 2.2, .3)
    for i in range(16):                                                          # shimmer of the expanding liquid
        a, r0, ph = rnd.uniform(0, 6.28), rnd.uniform(.02, .085), rnd.random(); o = ball(.009, (0, 0, .5), m, h["bulb"], n=8)
        bake(o, loc=lambda t, a=a, r0=r0, ph=ph: (r0 * math.cos(a + t), r0 * math.sin(a + t) - .03, .30 + .52 * ((ph + t * .35 + t * t * .06) % 1)), scale=lambda t, ph=ph: (lambda u: (min(1, u * 6, (1 - u) * 6) * q(t),) * 3)((ph + t * .35 + t * t * .06) % 1))
    rr = random.Random(8); em = mat("emit", (1, .42, .08), emit=14)
    for i in range(34):
        x, y, ph, sp = rr.uniform(-1.1, 1.1), rr.uniform(-.5, 1.2), rr.random(), rr.uniform(.35, .7); o = ball(.010 * rr.uniform(.5, 1.3), (x, y, 0), em, n=8)
        bake(o, loc=lambda t, x=x, y=y, ph=ph, sp=sp, i=i: (x + .25 * wob(t, i, 1.2), y, -2.4 + 3.7 * ((t * sp + ph) % 1)), scale=lambda t, ph=ph, sp=sp: (min(1, ((t * sp + ph) % 1) * 8, (1 - (t * sp + ph) % 1) * 8),) * 3)
    camera(lambda t: vlerp((1.5, -4.4, -.55), (-.30, -1.75, .52), k(t)), lambda t: vlerp((0, 0, .25), (0, 0, .58), k(t)), 46, 2.8, lambda t: (0, -.12, .56), shake=.006, kick=lambda t: .004 + .012 * smooth(D * .85, D, t))

def shot_burst(D, E):
    world((.03, .035, .04), .6, (.12, .10, .09)); ceiling(); tp = E["pop"]; h = head(); on = lambda t: smooth(tp + .05, tp + .16, t); cracks(h["bulb"], -1, 0); bake(h["bulb"], scale=lambda t: (1, 1, 1) if t < tp else (0, 0, 0))
    bake(h["cap"], loc=lambda t: (.0 + 2.6 * max(0, t - tp), -2.2 * max(0, t - tp), 1.0 - .3 * max(0, t - tp) - 5 * max(0, t - tp) ** 2), rot=lambda t: (14 * max(0, t - tp), 9 * max(0, t - tp), 0))
    rnd, G, R = random.Random(5), own("shard", (1, .80, .74), .55, .25, .03), own("reddrop", (.95, .05, .015), .9, .6, .05)
    for i in range(70):
        a, z = rnd.uniform(0, 6.28), rnd.uniform(.18, .95); p = (.13 * math.cos(a), .13 * math.sin(a), z); s = rnd.uniform(.7, 2.8); v = (math.cos(a) * s, math.sin(a) * s - .5, rnd.uniform(-.6, 1.3)); w = [rnd.uniform(-14, 14) for _ in range(3)]; L = rnd.uniform(.02, .07)
        o = prism([(0, 0), (L, .2 * L), (.45 * L, L)], .008, G, bevel=0, loc=p) if i % 3 else ball(rnd.uniform(.008, .018), p, R, n=8)
        bake(o, loc=lambda t, p=p, v=v: tuple(a_ + b_ * max(0, t - tp) - (3.2 * max(0, t - tp) ** 2 if j == 2 else 0) for j, (a_, b_) in enumerate(zip(p, v))), rot=lambda t, w=w: tuple(q * max(0, t - tp) for q in w), scale=lambda t: (1, 1, 1) if t >= tp else (0, 0, 0))
    jet = lathe([(.115, 0), (.105, -.4), (.12, -.95), (.001, -.96)], own("jetclear", (.60, .84, 1), .34, .18, .03), h["root"], (0, 0, 1.08), n=28); bake(jet, scale=lambda t: (on(t) * (1 + .05 * math.sin(t * 60)), on(t), max(.001, on(t))))
    for i in range(70):
        a, rr_, ph = rnd.uniform(0, 6.28), rnd.uniform(.02, .11), rnd.random(); o = ball(.018, (0, 0, .5), own("drop", (.42, .70, .95), .72, .16, .04), h["root"], n=8)
        bake(o, loc=lambda t, a=a, rr_=rr_, ph=ph: (rr_ * math.cos(a), rr_ * math.sin(a), 1.05 - 1.0 * ((t * 5 + ph) % 1)), scale=lambda t, ph=ph: (lambda e: (e, e, e * 5))(on(t) * min(1, ((t * 5 + ph) % 1) * 8, (1 - (t * 5 + ph) % 1) * 8)))
    spray((0, 0, -.05), on, 330, .45, (1.6, 3.8), 3.0, .017, 5.5, 2); am = lambda t: 1 - .8 * smooth(tp + .2, D, t); fire_light((0, -.8, -1.6), 230, am, 2, .4); studio_lights(1.2)
    l = point((0, -.7, .5), 0, (.75, .9, 1), .1); bake_energy(l, lambda t: 170 * math.exp(-9 * (t - tp)) + 26 if t >= tp else 0); k = lambda t: smooth(tp, D, t)
    camera(lambda t: vlerp((-.30, -1.85, .50), (.55, -4.7, -.35), k(t)), lambda t: vlerp((0, 0, .58), (0, 0, .18), k(t)), 46, 3.2, lambda t: (0, -.1, .4), shake=.006, kick=lambda t: .07 * math.exp(-6 * (t - tp)) if t >= tp else .012)

# ---------------------------------------------------------------- dollhouse
def shot_rooms(D, E):
    """All at once is the movie version; it rewinds, and only the head above the fire opens."""
    world((.03, .05, .06), .7, (.08, .14, .17)); ta, tu, to = E["all"], E["undo"], E["one"]; F = 4; RW, RH = 2.25, 2.0
    movie = lambda t: smooth(ta, ta + .12, t) * (1 - smooth(tu, tu + .15, t)); real = lambda t: smooth(to, to + .12, t); burn = lambda t: smooth(tu + .15, tu + .7, t) * (1 - .97 * smooth(to + .25, to + 1.3, t))
    walls = [(.13, .24, .25), (.36, .19, .10), (.30, .25, .15), (.12, .18, .27), (.22, .12, .15), (.17, .24, .15)]; W, K = mat("wood", (.24, .10, .04), .45, scale=3), mat("concrete", (.42, .37, .31), .8, scale=4); rnd = random.Random(4)
    looks = [dict(coat=(.90, .50, .06), pants=(.03, .07, .13)), dict(coat=(.10, .28, .30), style="bun", hair=(.12, .04, .015)), None, dict(coat=(.40, .10, .20), hair=(.35, .20, .06)), dict(coat=(.16, .22, .40), skin=(.32, .16, .09)), dict(coat=(.55, .50, .42), hair=(.45, .43, .40))]
    for i in range(6):
        cx, cz = (i % 2 - .5) * RW, (i // 2) * RH; box((RW, .08, RH), (cx, .95, cz + RH / 2), mat("paint", walls[i], .6), None, 0); box((RW, 1.7, .10), (cx, .12, cz), W, None, .01); box((RW + .1, 1.75, .12), (cx, .12, cz + RH - .06), K, None, .01)
        head(None, (cx, .1, cz + RH - .52), .20, fine=False); c = (cx, .1, cz + RH - .53); act = (lambda t: max(movie(t), real(t))) if i == F else movie
        jet = cyl(.02, .2, (cx, .1, cz + RH - .42), own("jetwater", (.55, .80, 1), .62, .35, .04), n=10); bake(jet, scale=lambda t, a=act: (a(t),) * 3); spray(c, act, 60 if i != F else 90, .09, (.35, 1.05), 1.25, .011, 6, i)
        area((cx, .1, cz + RH - .2), (cx, .3, cz), 42, (1, .78, .52), .8)
        box((.52, .04, .40), (cx + (.4 if i % 4 < 2 else -.4), .90, cz + 1.12), mat("paint", (.72, .66, .55), .5), None, .01); box((.44, .05, .32), (cx + (.4 if i % 4 < 2 else -.4), .885, cz + 1.12), mat("paint", rnd.choice([(.5, .2, .08), (.08, .2, .28), (.3, .32, .12)]), .7), None, 0)
        if i in (0, 3): box((.95, .5, .30), (cx + .42, .45, cz + .22), mat("vinyl", (.10, .16, .20) if i else (.42, .14, .06), .9), None, .07); box((.95, .16, .42), (cx + .42, .74, cz + .48), mat("vinyl", (.10, .16, .20) if i else (.42, .14, .06), .9), None, .07)
        if i in (1, 5): box((.8, .45, .05), (cx + .3, .4, cz + .60), W, None, .01); [box((.05, .05, .56), (cx + .3 + a * .33, .4 + b * .16, cz + .31), W, None, .005) for a in (-1, 1) for b in (-1, 1)]; ball(.09, (cx + .45, .4, cz + .72), mat("emit", (1, .72, .38), emit=4), n=16)
        if i == 2: box((.9, .55, .30), (cx, .5, cz + .22), mat("vinyl", (.62, .58, .50), .9), None, .06); box((.28, .42, .10), (cx - .27, .5, cz + .41), mat("vinyl", (.80, .77, .70), .9), None, .04)
        L = looks[i]
        if L and i != F:
            f = fig((cx - .42, .12, cz + .05), simple=True, yaw=.25 if i % 2 else -.2, **L); f.root.scale = (.62,) * 3; f.arms(lambda t, i=i: (-.2, lerp(.2, 2.3, movie(t)) + .15 * math.sin(t * 15 + i) * movie(t))); bake(f.head, rot=lambda t, i=i: (-.3 * movie(t), 0, (.5 if i % 2 else -.5) * smooth(tu + .5, tu + 1., t)))
    cx, cz = (F % 2 - .5) * RW, (F // 2) * RH; box((.55, .4, .34), (cx + .15, .35, cz + .24), W, None, .02); plume((cx + .15, .30, cz + .42), .42, .85, 20, burn, seed=9); fire_light((cx + .15, -.25, cz + .7), 75, burn, 3, .12); plume((cx + .15, .3, cz + .5), .34, .9, 9, lambda t: smooth(to + .5, to + 1.2, t) * .8, "steam", .5, 5)
    box((.30, 1.8, 6.4), (-RW - .12, .12, 3.0), K, None, .02); box((.30, 1.8, 6.4), (RW + .12, .12, 3.0), K, None, .02); prism([(-RW - .5, 6.0), (RW + .5, 6.0), (0, 7.5)], 1.9, mat("paint", (.10, .14, .15), .7), None, (0, .12, 0), bevel=.03); box((60, 30, .1), (0, 8, -.06), mat("concrete", (.07, .10, .10), .9), None, 0); box((60, .1, 40), (0, 16, 10), mat("paint", (.03, .08, .10), .9), None, 0)
    area((-5, -9, 9), (0, 0, 3), 2600, (1, .85, .68), 3); area((6, -8, 3), (0, 0, 3), 900, (.45, .72, 1), 3); k = lambda t: smooth(tu + .1, to + .5, t)
    camera(lambda t: vlerp((.3 + .25 * t, -12.6, 3.3), (cx + .25, -5.4, cz + 1.25), k(t)), lambda t: vlerp((0, 0, 3.05), (cx + .05, .1, cz + .98), k(t)), 40, 5, lambda t: vlerp((0, -.3, 3), (cx, .1, cz + 1), k(t)))

def shot_smoke(D, E):
    """Burnt toast smokes out the head; nothing. Heat glows; the bulb reacts."""
    world((.05, .06, .07), .6, (.14, .15, .16)); ceiling(); h = head(); bubble(h["bulb"]); tf = E["flame"]; sm = lambda t: smooth(E["puff"] - .5, E["puff"] + .3, t) * (1 - smooth(tf - .1, tf + .6, t)); ht = lambda t: smooth(tf, tf + .5, t)
    plume((.1, .15, -1.9), 1.5, 3.1, 40, sm, "smoke", .55, 3); studio_lights(.9); fire_light((0, -.7, -1.3), 240, ht, 2, .4); plume((-.1, .5, -2.8), 1.3, 2.3, 26, ht, seed=7); l = point((0, -.6, .55), 0, (1, .18, .04), .06); bake_energy(l, lambda t: 7 * ht(t) * (1 + .3 * math.sin(t * 18)))
    k = lambda t: smooth(0, D, t); camera(lambda t: vlerp((-1.5, -4.2, -.2), (.5, -3.1, .15), k(t)), lambda t: (0, 0, lerp(.35, .50, k(t))), 46, 3, lambda t: (0, -.12, .55), shake=.005)

# ---------------------------------------------------------------- Bolton, 1882
def mill(fire_amt, open_=None):
    world((.06, .05, .04), .7, (.22, .16, .10)); W, WD, B, I = mat("wood", (.24, .115, .045), .55, scale=3), mat("wood", (.12, .055, .025), .6, scale=3), mat("concrete", (.34, .125, .065), .85, scale=6), mat("paint", (.05, .075, .07), .45)
    box((11, 24, .12), (0, -1, -.06), W, None, 0); [box((.03, 24, .02), (-5.2 + i * .52, -1, .005), WD, None, 0) for i in range(21)]
    box((11, .2, 6), (0, 10.4, 2.6), B, None, 0); [box((.2, 24, 6), (sg * 4.6, -1, 2.6), B, None, 0) for sg in (-1, 1)]
    box((11, 24, .12), (0, -1, 4.55), WD, None, 0); [box((9.4, .26, .32), (0, y, 4.32), W, None, .02) for y in (-6.8, -4.0, -1.2, 1.6, 4.4, 7.2)]
    for x in (-2.6, 2.6):
        for y in (1.6, 4.4, 7.2): cyl(.11, 4.2, (x, y, 2.1), I, n=20); lathe([(.20, 0), (.14, .12), (.11, .3)], I, None, (x, y, 0), n=20); lathe([(.11, 0), (.22, .22)], I, None, (x, y, 3.95), n=20)
    for x in (-3.1, -1.05, 1.05, 3.1): box((1.15, .06, 2.0), (x, 10.27, 2.5), mat("emit", (1, .62, .30), emit=1.3), None, 0); [box((.05, .08, 2.0), (x + a, 10.22, 2.5), WD, None, 0) for a in (-.57, 0, .57)]; [box((1.15, .08, .05), (x, 10.22, 1.55 + b * .63), WD, None, 0) for b in range(4)]
    for sg in (-1, 1):                                                           # spinning mules: long carriages with rows of bobbins
        for y in (2.9, 5.4):
            box((2.9, .5, .16), (sg * 2.75, y, .82), I, None, .02); box((2.9, .10, .10), (sg * 2.75, y + .3, 1.35), I, None, .02); [box((.10, .5, .8), (sg * 2.75 + a, y, .42), I, None, .02) for a in (-1.35, 0, 1.35)]
            for j in range(13): lathe([(.02, 0), (.065, .03), (.055, .26), (.02, .32), (.012, .42)], mat("vinyl", (.80, .74, .62), .9), None, (sg * 2.75 - 1.3 + j * .217, y - .05, .90), n=12)
    box((8.6, .10, .10), (0, .75, 4.02), DARK(), None, .02); [cyl(.05, 8.4, (x, 4.2, 4.02), DARK(), None, (math.pi / 2, 0, 0), 12) for x in (-1.5, 1.5)]
    H = [(-1.5, .75), (1.5, .75), (0, .75), (-1.5, 3.6), (1.5, 3.6)]
    for i, (x, y) in enumerate(H): old_head((x, y, 3.60), open_[i] if open_ and i in open_ else None)
    rnd = random.Random(3)                                                       # shavings and cotton waste
    for i in range(240): a, r = rnd.uniform(0, 6.28), abs(rnd.gauss(0, .55)); ball(rnd.uniform(.05, .13), (r * math.cos(a) * 1.15, .9 + r * math.sin(a) * .7, .05 + .28 * math.exp(-r * r * 3) * rnd.random()), mat("vinyl", rnd.choice([(.72, .60, .40), (.55, .40, .22), (.80, .74, .62)]), .95), None, (rnd.uniform(1.6, 3.2), rnd.uniform(.25, .6), rnd.uniform(.15, .4)), (rnd.uniform(-.5, .5), rnd.uniform(-.7, .7), rnd.uniform(0, 6.28)), 10)
    plume((0, .85, .10), .95, 2.5, 40, fire_amt, seed=11); fire_light((0, -.1, 1.0), 640, fire_amt, 1, .4); fire_light((0, 2.2, 1.6), 420, fire_amt, 6, .5); plume((0, 1.1, 2.0), 1.9, 1.8, 24, lambda t: fire_amt(t) * .8, "smoke", .5, 13)
    area((-3.4, -5, 4.0), (0, 1, 1.4), 820, (1, .76, .50), 2); area((3.8, -4, 2.2), (0, 1, 1.4), 380, (.42, .62, .95), 2); return H

GEORGE = dict(coat=(.06, .085, .11), hair=(.10, .05, .02), pants=(.10, .09, .085), beard=True, hat="top", shirt=(.82, .76, .64))
def witnesses(cheer):
    out = []
    for i, (x, y, c, h) in enumerate(((-2.10, 1.75, (.16, .11, .06), "bowler"), (-1.66, 2.30, (.05, .07, .06), "bowler"), (1.66, 2.30, (.12, .06, .04), "top"), (2.10, 1.75, (.09, .09, .11), "bowler"))):
        f = fig((x, y, 0), c, hat=h, simple=True, yaw=(.75 if x < 0 else -.75), beard=i in (0, 3), hair=(.2 + .1 * i, .13 + .06 * i, .06 + .04 * i), shirt=(.75, .70, .6)); bake(f.root, loc=lambda t, x=x, y=y, i=i: (x, y, .12 * abs(math.sin(t * 8 + i)) * cheer(t))); f.arms(lambda t, i=i: (-.15, lerp(.22, 2.45, cheer(t)) + .12 * math.sin(t * 9 + i) * cheer(t))); f.blink([.8 + .3 * i, 2.6 + .4 * i]); f.brow(lambda t: (.03, .35 * (1 - cheer(t)))); out.append(f)
    return out

def shot_mill(D, E):
    tl = E["light"]; am = lambda t: smooth(tl + .30, D + .2, t) * .95; mill(am); witnesses(lambda t: 0.); g = fig((-1.0, -.75, 0), yaw=.50, **GEORGE); sw = lambda t: smooth(tl - .35, tl - .02, t)
    g.arms(lambda t: {"L": (-.1, .25), "R": (lerp(-.75, -1.55, sw(t)), .35)}); bake(g.head, rot=lambda t: (.10, 0, .25 * smooth(tl, tl + .4, t))); g.brow(lambda t: (.0, -.12)); bake(g.root, loc=lambda t: (-1.0 - .30 * smooth(tl + .5, tl + 1.4, t), -.75 - .25 * smooth(tl + .5, tl + 1.4, t), 0))
    rl = lambda t: max(0, t - tl); to = empty((0, 0, -.36), g.arm["R"]); cyl(.022, .55, (0, -.10, 0), mat("wood", (.24, .115, .045), .55, scale=3), to, (math.pi / 2 - .3, 0, 0), 10); held = lambda t: 1 - smooth(tl - .03, tl + .03, t); bake(to, scale=lambda t: (max(.001, held(t)),) * 3)
    plume((0, -.38, .06), .20, .34, 9, lambda t: 1., rate=1.8, seed=21, parent=to); fl = empty((0, 0, 0)); bake(fl, loc=lambda t: vlerp((-.60, -.95, 1.15), (0, .85, .2), clamp(rl(t) / .34)) if t > tl else (0, 0, -9)); cyl(.022, .55, (0, 0, 0), mat("wood", (.24, .115, .045), .55, scale=3), fl, (.8, .4, 0), 10); plume((0, 0, .05), .22, .36, 9, lambda t: 1., rate=1.8, seed=23, parent=fl)
    k = lambda t: smooth(0, D, t); camera(lambda t: vlerp((1.9, -7.8, 3.3), (-.15, -5.9, 1.6), k(t)), lambda t: vlerp((0, 1.4, 2.2), (-.15, .8, 1.35), k(t)), 38, 4, lambda t: (-.8, 0, 1.2))

def shot_mill_out(D, E):
    op, ou = E["open"], E["out"]; am = lambda t: 1.0 - .985 * smooth(op + .45, ou, t); H = mill(am, {2: op, 0: op + .22, 1: op + .34}); ch = lambda t: smooth(ou + .05, ou + .5, t); witnesses(ch)
    for i, d in ((2, 0.), (0, .22), (1, .34)):
        on = lambda t, d=d: smooth(op + d, op + d + .10, t); x, y = H[i]; spray((x, y, 3.56), on, 170, .08, (.5, 1.75), 3.2, .020, 7.5, i); l = point((x, y - .3, 3.3), 0, (.7, .88, 1), .12); bake_energy(l, lambda t, d=d: 60 * smooth(op + d, op + d + .1, t))
    plume((0, .9, .2), 1.6, 2.6, 18, lambda t: smooth(op + .5, ou + .2, t) * .9, "steam", .45, 31)
    g = fig((-1.20, -.85, 0), yaw=.42, **GEORGE); hat0 = tuple(g.hat.location); g.arms(lambda t: {"L": (-.1, .25), "R": (-.2 * ch(t), lerp(.25, 2.5, ch(t)))}); bake(g.hat, loc=lambda t: vlerp(hat0, (.47, -.06, .25), ch(t)), rot=lambda t: (-.06, .55 * ch(t), 0)); bake(g.head, rot=lambda t: (-.25 * (1 - ch(t)) * smooth(op, op + .3, t), 0, 0))
    k = lambda t: smooth(0, op, t); q = lambda t: smooth(op + .3, D, t)
    camera(lambda t: vlerp(vlerp((.7, -7.4, 1.2), (.2, -6.6, 1.5), k(t)), (-.7, -7.0, 2.0), q(t)), lambda t: vlerp(vlerp((0, .8, 1.5), (0, .8, 2.3), k(t)), (-.25, .7, 1.75), q(t)), 38, 4, lambda t: (0, .5, 1.6), kick=lambda t: .03 * math.exp(-5 * (t - op)) if t >= op else 0)

def shot_close(D, E):
    """Home. He looks up; the camera follows to the bulb."""
    world((.05, .06, .07), .6, (.14, .16, .17)); W = mat("wood", (.24, .10, .04), .45, scale=3); Z = 3.3; tl = E["look"]
    box((12, .1, 5), (0, 2.2, 1.7), mat("plaster", (.10, .20, .21), 1.), None, 0); box((12, 9, .1), (0, -1, -.05), W, None, 0); box((12, 9, .1), (0, -1, Z + .05), mat("paint", (.80, .77, .72), .6), None, 0); lathe([(.10, 0), (.21, -.006), (.215, .004), (.1, .02)], mat("paint", (.88, .86, .82), .35), None, (0, .2, Z - .004), n=48)
    s = .30; h = head(None, (0, .2, Z - 1.50 * s), s); bubble(h["bulb"])
    box((1.9, .75, .42), (0, 1.35, .30), mat("vinyl", (.42, .14, .06), .9), None, .10); box((1.9, .24, .62), (0, 1.75, .72), mat("vinyl", (.42, .14, .06), .9), None, .10); [box((.28, .8, .30), (sg * .95, 1.38, .62), mat("vinyl", (.42, .14, .06), .9), None, .09) for sg in (-1, 1)]
    cyl(.03, 1.5, (1.62, 1.5, .75), BRASS(), n=14); lathe([(.30, 0), (.17, .34)], mat("emit", (1, .66, .34), emit=3.2), None, (1.62, 1.5, 1.45), n=28); point((1.62, 1.3, 1.5), 70, (1, .66, .36), .2); box((.9, .05, .65), (-.95, 2.13, 1.95), W, None, .01); box((.8, .05, .55), (-.95, 2.11, 1.95), mat("paint", (.55, .24, .08), .7), None, 0)
    f = fig((0, .15, 0), **HERO); up = lambda t: smooth(tl, tl + .5, t); f.arms(lambda t: (-.1, lerp(.2, .35, up(t)))); bake(f.head, rot=lambda t: (lerp(.05, -.52, up(t)), 0, 0)); f.blink([.3, tl + .8]); f.brow(lambda t: (.03 * up(t), -.05)); bake(f.mouth, scale=lambda t: vlerp((1.1, .4, .35), (1.8, .4, .42), smooth(tl + .4, tl + .9, t)))
    area((-3, -4, 2.8), (0, 0, 1.3), 240, (1, .82, .62), 1.8); area((3.2, -3, 1.6), (0, 0, 1.6), 90, (.45, .72, 1), 1.8); area((-.6, -1.6, 2.5), (0, .2, 2.95), 26, (1, .9, .8), .5); l = point((-.12, -.12, 3.0), 0, (1, .28, .08), .03); bake_energy(l, lambda t: .5 * smooth(tl + .6, D * .7, t))
    k = lambda t: smooth(tl + .35, D * .92, t); b = (0, .2, Z - .94 * s)
    camera(lambda t: vlerp((.2, -4.6, 1.5), (-.42, -.62, Z - 1.16 * s), k(t)), lambda t: vlerp((0, .1, 1.35), b, k(t)), 44, 2.4, lambda t: vlerp((0, 0, 1.3), b, smooth(tl + .3, D * .7, t)), shake=.004)
