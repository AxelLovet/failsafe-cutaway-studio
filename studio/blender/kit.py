"""Reusable art kit for FAILSAFE dioramas (Blender 5.2, EEVEE).
Everything is procedural and original. Animation is baked per frame from Python functions of time."""
import bpy, math, random
from mathutils import Vector, noise

VERMILION = (0.95, 0.075, 0.015)   # reserved for the part that saves you
PETROL, CREAM, AMBER = (0.012, 0.055, 0.075), (0.80, 0.68, 0.50), (1.0, 0.55, 0.22)
FPS, NF = 24, 1

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, t): x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def ring(t, amp, freq=3., damp=4.): return amp * math.exp(-damp * t) * math.sin(freq * 2 * math.pi * t) if t > 0 else 0.
def wob(t, seed, f=1.): return noise.noise(Vector((t * f, seed * 7.13, 0)))

def reset(fps, frames, w, h, samples):
    global FPS, NF
    bpy.ops.wm.read_factory_settings(use_empty=True)
    FPS, NF = fps, frames
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.render.fps = 0, frames - 1, fps
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.image_settings.file_format, s.render.image_settings.compression = "PNG", 20
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    e = s.eevee
    e.taa_render_samples, e.use_raytracing = samples, True
    e.use_shadows, e.shadow_ray_count = True, 1
    e.shadow_resolution_scale = .5      # measured: 30% faster, SSIM 0.996
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, 0.5
    return s

def world(col=PETROL, strength=.5, top=(.05, .16, .2)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = next(x for x in n if x.type == "BACKGROUND")
    tc, sep, mr = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(tc.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs["Z"], mr.inputs[0]); l.new(mr.outputs[0], bg.inputs[0])
    mr.color_ramp.elements[0].color, mr.color_ramp.elements[1].color = (*col, 1), (*top, 1)
    bg.inputs[1].default_value = strength

# --- materials -------------------------------------------------------------
_m = {}
def mat(kind, col=(.5, .5, .5), rough=.4, emit=0., scale=8.):
    key = (kind, tuple(col), rough, emit, scale)
    try:
        if key in _m and _m[key].name: return _m[key]
    except ReferenceError: pass
    m = bpy.data.materials.new(kind); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    I = b.inputs
    I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = rough
    if kind == "emit":
        I["Base Color"].default_value = (0, 0, 0, 1)
        I["Emission Color"].default_value = (*col, 1); I["Emission Strength"].default_value = emit
    elif kind == "vinyl":
        I["Coat Weight"].default_value, I["Coat Roughness"].default_value = .25, .2
        I["Subsurface Weight"].default_value, I["Subsurface Radius"].default_value = .12, (.1, .04, .02)
    elif kind == "glass":
        I["Transmission Weight"].default_value, I["Alpha"].default_value = 0, .18
        I["Metallic"].default_value = .3; m.surface_render_method = "BLENDED"
    else:
        tc, ns = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise")
        mp = n.new("ShaderNodeMapping"); l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], ns.inputs["Vector"])
        ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = scale, 6
        cr = n.new("ShaderNodeValToRGB"); l.new(ns.outputs[0], cr.inputs[0])
        lo, hi, bump = .72, 1.18, .0
        if kind == "metal":
            I["Metallic"].default_value = 1; mp.inputs["Scale"].default_value = (1, 1, 6)
            mr = n.new("ShaderNodeMapRange"); l.new(ns.outputs[0], mr.inputs[0])
            mr.inputs[3].default_value, mr.inputs[4].default_value = rough * .6, min(1, rough * 1.5); l.new(mr.outputs[0], I["Roughness"]); bump = .04
        elif kind == "wood":
            mp.inputs["Scale"].default_value = (6, 6, .7); lo, hi, bump = .45, 1.35, .15
        elif kind == "concrete": lo, hi, bump = .6, 1.25, .35
        elif kind == "paint": I["Coat Weight"].default_value = .35; lo, hi, bump = .88, 1.08, .03
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .3, .7
        cr.color_ramp.elements[0].color = (*[c * lo for c in col], 1); cr.color_ramp.elements[1].color = (*[min(1, c * hi) for c in col], 1)
        l.new(cr.outputs[0], I["Base Color"])
        if bump:
            bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
            l.new(ns.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], I["Normal"])
    _m[key] = m
    return m

STEEL = lambda: mat("metal", (.42, .45, .48), .32)
DARK = lambda: mat("metal", (.10, .12, .14), .42)
BRASS = lambda: mat("metal", (.85, .52, .18), .25)
SAFE = lambda: mat("paint", VERMILION, .3)

# --- geometry --------------------------------------------------------------
def _obj(name, verts, faces, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth_=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if smooth_: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    return o

def empty(loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(o)
    o.location, o.parent, o.rotation_euler = loc, parent, rot
    return o

def box(size, loc, m, parent=None, bevel=.015, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o = _obj("box", v, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], m, parent, loc, rot, bevel > 0)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.harden_normals = min(bevel, min(size) * .45), 3, True
    return o

def prism(poly, depth, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.01):
    """Extrude an XZ polygon (counter-clockwise seen from -Y) along Y."""
    n, d = len(poly), depth / 2
    v = [(x, -d, z) for x, z in poly] + [(x, d, z) for x, z in poly]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = _obj("prism", v, f, m, parent, loc, rot)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.harden_normals = bevel, 2, True
    return o

def lathe(profile, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), n=40, sharp=False):
    """Revolve [(radius, z)] around Z."""
    v, f = [], []
    for r, z in profile: v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(profile) - 1):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple((len(profile) - 1) * n + i for i in range(n))]
    o = _obj("lathe", v, f, m, parent, loc, rot); o.scale = scale
    if sharp:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.harden_normals = .012, 2, "ANGLE", True
    return o

def cyl(r, h, loc, m, parent=None, rot=(0, 0, 0), n=40): return lathe([(r, -h / 2), (r, h / 2)], m, parent, loc, rot, n=n, sharp=True)
def ball(r, loc, m, parent=None, scale=(1, 1, 1), rot=(0, 0, 0), n=28):
    k = n // 2
    return lathe([(max(1e-4, r * math.sin(math.pi * i / k)), -r * math.cos(math.pi * i / k)) for i in range(k + 1)], m, parent, loc, rot, scale, n)
def capsule(r0, r1, h, loc, m, parent=None, rot=(0, 0, 0), n=24):
    """Rounded limb from the origin (radius r0) down to -h (radius r1)."""
    a = [(max(1e-4, r1 * math.sin(math.pi / 2 * i / 7)), -h - r1 * math.cos(math.pi / 2 * i / 7)) for i in range(8)]
    b = [(max(1e-4, r0 * math.cos(math.pi / 2 * i / 7)), r0 * math.sin(math.pi / 2 * i / 7)) for i in range(8)]
    return lathe(a + b, m, parent, loc, rot, n=n)

def rope(paths, m, r=.03, parent=None, strands=6, pitch=None, sides=6):
    """Laid rope following paths[0]; further paths become shape keys (same topology)."""
    pitch = pitch or r * 9
    def build(path):
        pts = [Vector(p) for p in path]; L = 0; verts = []
        up = Vector((.31, .92, .23))
        for i, p in enumerate(pts):
            if i: L += (p - pts[i - 1]).length
            tan = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = tan.cross(up).normalized(); b = tan.cross(a)
            for s in range(strands):
                th = 2 * math.pi * (s / strands + i * .055); c = p + (a * math.cos(th) + b * math.sin(th)) * r * .62
                for k in range(sides):
                    q = 2 * math.pi * k / sides
                    verts.append(c + (a * math.cos(q) + b * math.sin(q)) * r * .42)
        return verts
    n = len(paths[0]); f = []
    for i in range(n - 1):
        for s in range(strands):
            o0, o1 = (i * strands + s) * sides, ((i + 1) * strands + s) * sides
            f += [(o0 + k, o0 + (k + 1) % sides, o1 + (k + 1) % sides, o1 + k) for k in range(sides)]
    o = _obj("rope", build(paths[0]), f, m, parent)
    if len(paths) > 1:
        o.shape_key_add(name="Basis")
        for j, p in enumerate(paths[1:]):
            k = o.shape_key_add(name=f"k{j}")
            k.data.foreach_set("co", [c for v in build(p) for c in v])
    return o

def line(a, b, step=.03):
    a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / step))
    return [tuple(a.lerp(b, i / (n - 1))) for i in range(n)]

# --- animation (baked) -----------------------------------------------------
def bake(o, loc=None, rot=None, scale=None):
    base = tuple(o.location)
    for f in range(-1, NF + 1):
        t = f / FPS
        if loc: o.location = loc(t); o.keyframe_insert("location", frame=f)
        if rot: o.rotation_euler = rot(t); o.keyframe_insert("rotation_euler", frame=f)
        if scale: o.scale = scale(t); o.keyframe_insert("scale", frame=f)
    return base

def bake_keys(o, fns):
    for i, fn in enumerate(fns):
        kb = o.data.shape_keys.key_blocks[i + 1]
        for f in range(-1, NF + 1): kb.value = clamp(fn(f / FPS)); kb.keyframe_insert("value", frame=f)

def bake_energy(l, fn):
    for f in range(NF): l.data.energy = fn(f / FPS); l.data.keyframe_insert("energy", frame=f)

def show_from(o, t0, t1=1e9):
    for f, h in ((-1, t0 > 0), (round(t0 * FPS), False), (round(min(t1, 9999) * FPS), t1 < 1e8)):
        o.hide_render = h; o.keyframe_insert("hide_render", frame=f)

def merge_static():
    """Join meshes that never move relative to their parent. Same picture, far fewer objects to sync per frame."""
    bpy.context.view_layer.update(); groups = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.animation_data or o.data.shape_keys or not o.visible_shadow or not o.data.materials or o.children: continue
        m = o.data.materials[0]
        if m.name.startswith(("sky", "fog")): continue
        groups.setdefault((o.parent.name if o.parent else "", m.name), []).append(o)
    for (pn, mn), objs in groups.items():
        if len(objs) < 2: continue
        base = _obj("static", [], [], bpy.data.materials[mn], bpy.data.objects.get(pn) if pn else None)
        bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.convert(target="MESH")
        base.select_set(True); bpy.context.view_layer.objects.active = base; bpy.ops.object.join()

# --- light & camera --------------------------------------------------------
def area(loc, target, energy, col=(1, 1, 1), size=1., parent=None, sy=None):
    d = bpy.data.lights.new("a", "AREA"); d.energy, d.color, d.size = energy, col, size
    if sy: d.shape, d.size_y = "RECTANGLE", sy
    o = bpy.data.objects.new("a", d); bpy.context.collection.objects.link(o)
    o.location, o.parent = loc, parent
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def point(loc, energy, col=AMBER, r=.08, parent=None):
    d = bpy.data.lights.new("p", "POINT"); d.energy, d.color, d.shadow_soft_size = energy, col, r
    o = bpy.data.objects.new("p", d); bpy.context.collection.objects.link(o); o.location, o.parent = loc, parent
    return o

def camera(loc, target, lens=45, fstop=2.8, focus=None, shake=.006, seed=1, kick=None):
    """loc/target/focus: functions of t. kick(t) adds impact shake."""
    d = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", d); bpy.context.collection.objects.link(c)
    bpy.context.scene.camera = c
    d.sensor_fit, d.sensor_height, d.lens = "VERTICAL", 36, lens
    d.dof.use_dof, d.dof.aperture_fstop = True, fstop
    c.rotation_mode = "QUATERNION"
    prev = None
    for f in range(-1, NF + 1):
        t = f / FPS; k = shake + (kick(t) if kick else 0)
        p = Vector(loc(t)) + Vector((wob(t, seed, 1.3), wob(t, seed + 1, 1.3), wob(t, seed + 2, 1.3))) * shake * 4
        q = Vector(target(t)) + Vector((wob(t, seed + 3, 9), 0, wob(t, seed + 4, 9))) * k * 2
        r = (q - p).to_track_quat("-Z", "Y")
        if prev and prev.dot(r) < 0: r.negate()
        prev = r.copy()
        c.location, c.rotation_quaternion = p, r
        d.dof.focus_distance = (Vector((focus or target)(t)) - p).length
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f); d.dof.keyframe_insert("focus_distance", frame=f)
    return c

# --- effects ---------------------------------------------------------------
def sparks(origin, t0, t1, n=60, col=(1, .45, .1), direction=(0, -1, .6), speed=2.6, spread=1., seed=0, parent=None, size=.008):
    rnd, m = random.Random(seed), mat("emit", col, emit=30)
    for _ in range(n):
        s, life = rnd.uniform(t0, t1), rnd.uniform(.18, .5)
        v = Vector(direction) * speed * rnd.uniform(.4, 1) + Vector([rnd.gauss(0, spread) for _ in range(3)])
        o = ball(size, origin, m, parent, n=6)
        for f in range(max(0, int(s * FPS) - 1), min(NF, int((s + life) * FPS) + 2) + 1):
            t = f / FPS - s; on = 0 <= t <= life
            vv = v + Vector((0, 0, -7 * max(t, 0)))
            o.location = Vector(origin) + v * max(t, 0) + Vector((0, 0, -3.5 * max(t, 0) ** 2))
            o.rotation_euler = vv.to_track_quat("Z", "Y").to_euler()
            k = (1 - t / life) if on else 0; o.scale = (k * .55, k * .55, k * 6)
            for p in ("location", "rotation_euler", "scale"): o.keyframe_insert(p, frame=f)

def dust(center, ext, n=50, seed=0, col=(1, .75, .5), size=.006, rise=.05):
    rnd, m = random.Random(seed), mat("emit", col, emit=1.6)
    for i in range(n):
        p = [c + rnd.uniform(-e, e) for c, e in zip(center, ext)]
        o = ball(size * rnd.uniform(.4, 1.2), p, m, n=6)
        bake(o, loc=lambda t, p=p, i=i: (p[0] + .15 * wob(t, i, .4), p[1] + .15 * wob(t, i + .5, .4), p[2] + rise * t))

# --- characters: the "Cutaways", big-headed vinyl figures --------------------
class Figure:
    """Consistent toy character. Pivots (body, head, armL/R, eyelids) are empties you can bake."""
    def __init__(s, loc, coat, skin=(.78, .45, .30), hair=(.05, .025, .015), pants=(.03, .05, .09), style="short", parent=None, yaw=0, hat=None, beard=False, face=True, shirt=None, simple=False):
        K, N = mat("vinyl", skin, .42), 16 if simple else 30
        C, H, P = mat("vinyl", coat, .5), mat("vinyl", hair, .38), mat("vinyl", pants, .5)
        s.root = empty(loc, parent, (0, 0, yaw)); s.body = empty((0, 0, .5), s.root)
        for x in (-.12, .12):
            capsule(.105, .085, .36, (x, 0, .5), P, s.root, n=N)
            ball(.12, (x, -.05, .07), mat("vinyl", (.02, .015, .012), .25), s.root, (.85, 1.35, .6), n=N)
        if style == "skirt" or style == "bun": lathe([(.30, -.22), (.31, -.19), (.24, .1), (.2, .2)], C, s.body, n=N)
        lathe([(.001, -.09), (.15, -.08), (.235, -.01), (.245, .1), (.235, .25), (.205, .4), (.15, .5), (.08, .54), (.001, .55)], C, s.body, scale=(1, .82, 1), n=N)
        if shirt:
            ball(.1, (0, -.135, .42), mat("vinyl", shirt, .5), s.body, (.75, .55, 1.3), n=N)
            for z in (.1, .22): ball(.016, (0, -.205, z), BRASS(), s.body, n=10)
        s.head = empty((0, 0, .54), s.body)
        ball(.29, (0, 0, .25), K, s.head, (1, .95, .98), n=N + 6)
        s.lids, s.brows, s.mouth = [], [], None
        if face:
            B = mat("vinyl", (.006, .005, .008), .08); W = mat("emit", (1, 1, 1), emit=1.6)
            for x in (-.105, .105):
                e = empty((x, -.262, .265), s.head, (0, 0, x * 1.1)); s.lids.append(e)
                ball(.043, (0, 0, 0), B, e, (.82, .4, 1.15)); ball(.012, (-.012, -.018, .022), W, e, n=10)
                b = empty((x, -.268, .365), s.head, (0, 0, x * 1.1)); s.brows.append(b)
                capsule(.013, .013, .07, (.035, 0, 0), H, b, (0, math.pi / 2, 0), 10)
                ball(.045, (x * 1.62, -.215, .175), mat("vinyl", tuple(clamp(c * f) for c, f in zip(skin, (1.12, .72, .7))), .55), s.head, (1, .35, .7), n=16)
            ball(.034, (0, -.292, .205), K, s.head, n=14)
            s.mouth = ball(.032, (0, -.272, .125), mat("vinyl", (.12, .015, .015), .4), s.head, (1.2, .4, .35), n=16)
        for x in (-.287, .287): ball(.05, (x, .01, .22), K, s.head, (.5, .8, 1.1), n=14)
        # hair shell: a slightly larger cap tilted backwards, leaving the face clear
        if style != "bald":
            cap = [(max(1e-4, .312 * math.sin(a)), .312 * math.cos(a)) for a in [math.radians(94 - i * 94 / 12) for i in range(13)]]
            lathe(cap, H, s.head, (0, .035, .262), (math.radians(-24), 0, 0), (1.0, 1.0, 1.02), N + 6)
            if style == "short":
                s._locks(H, ((-.62, .10), (-.30, .12), (.06, .125), (.42, .115), (.72, .09)))
            if style == "bun": ball(.13, (0, .2, .5), H, s.head, n=20); s._locks(H, ((-.75, .1), (-.42, .125), (.42, .125), (.75, .1)))
        if beard:
            ball(.2, (0, -.125, .055), H, s.head, (1.18, .74, .72), n=26); s.mouth.location = (0, -.274, .098)
            for x in (-.05, .05): ball(.05, (x, -.285, .145), H, s.head, (1.35, .5, .55), (0, x * 7, 0), n=16)
        if hat == "top":
            Q = mat("vinyl", (.012, .012, .016), .3); s.hat = empty((0, .02, .47), s.head, (-.06, 0, 0))
            lathe([(.001, 0), (.33, 0), (.345, .015), (.33, .03), (.205, .035), (.2, .2), (.22, .37), (.21, .385), (.001, .385)], Q, s.hat, n=N + 6)
            lathe([(.2055, .04), (.204, .1)], mat("vinyl", (.30, .03, .03), .5), s.hat, n=N + 6)
        elif hat == "bowler":
            lathe([(.001, 0), (.32, .0), (.33, .02), (.235, .03), (.225, .13), (.14, .21), (.001, .235)], mat("vinyl", (.03, .025, .025), .5), s.head, (0, .02, .43), n=N)
        elif hat == "bonnet":
            ball(.335, (0, .06, .29), mat("vinyl", coat, .6), s.head, (1, .95, 1), n=N)
        s.arm = {}
        for k, x in (("L", -.225), ("R", .225)):
            a = empty((x, 0, .4), s.body); s.arm[k] = a
            capsule(.07, .055, .25, (0, 0, 0), C, a, n=N); ball(.062, (0, 0, -.335), K, a, n=18)
        s.pose()
    def _locks(s, H, specs):
        """Fringe: overlapping locks lying on the skull along the hairline."""
        for a, r in specs:
            d = Vector((math.sin(a) * .95, -math.cos(a) * .78, .72)).normalized()
            p = Vector((0, 0, .25)) + d * .262
            ball(r, p, H, s.head, (1, .52, 1.15), (-.75, .35 * a, a * .9), n=20)
    def pose(s, L=(0, .2), R=(0, .2)):
        """(pitch, outward) in radians: negative pitch swings the arm forward, outward 2.6 is overhead."""
        s.arm["L"].rotation_euler, s.arm["R"].rotation_euler = (L[0], L[1], 0), (R[0], -R[1], 0)
    def arms(s, fn):
        """fn(t) -> (pitch, outward) for both arms, or a dict per side."""
        for k, sg in (("L", 1), ("R", -1)):
            bake(s.arm[k], rot=lambda t, k=k, sg=sg: (lambda v: (v[0], sg * v[1], 0))(fn(t)[k] if isinstance(fn(t), dict) else fn(t)))
    def blink(s, times, wide=lambda t: 1.):
        def sc(t):
            k = min([1.] + [abs(t - b) / .085 for b in times]); return (wide(t), 1, max(.08, k) * wide(t))
        for e in s.lids: bake(e, scale=sc)
    def brow(s, fn):
        """fn(t) -> (raise, worry angle)"""
        for b, sg in zip(s.brows, (-1, 1)):
            x, y, z = b.location; rz = b.rotation_euler[2]
            bake(b, loc=lambda t, x=x, y=y, z=z: (x, y, z + fn(t)[0]), rot=lambda t, sg=sg, rz=rz: (0, sg * fn(t)[1], rz))
