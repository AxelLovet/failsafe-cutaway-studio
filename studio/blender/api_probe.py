"""Prints the real signature, defaults and enum values of a bpy identifier in the installed Blender. Read only."""
import json, sys, bpy
q = sys.argv[-1]; o = {"query": q, "blender": bpy.app.version_string}
def prop(p):
    d = {"type": p.type, "description": p.description[:160]}
    if p.type == "ENUM": d["values"] = [e.identifier for e in p.enum_items][:60]
    if p.type in ("INT", "FLOAT") and not p.is_array: d.update(default=p.default, min=p.hard_min, max=p.hard_max)
    if p.type == "BOOLEAN" and not p.is_array: d["default"] = p.default
    return d
parts = q.removeprefix("bpy.").split(".")
try:
    if parts[0] == "ops":
        r = getattr(getattr(bpy.ops, parts[1]), parts[2]).get_rna_type(); o["properties"] = {p.identifier: prop(p) for p in r.properties if p.identifier != "rna_type"}
    else:
        n = parts[1] if parts[0] == "types" else parts[0]; r = getattr(bpy.types, n).bl_rna; rest = parts[2:] if parts[0] == "types" else parts[1:]
        if rest: o["property"] = prop(r.properties[rest[0]])
        else: o["properties"] = {p.identifier: p.type for p in r.properties if p.identifier != "rna_type"}; o["functions"] = {f.identifier: [p.identifier for p in f.parameters] for f in r.functions}
        if n.startswith("ShaderNode") and not rest:
            m = bpy.data.materials.new("t"); m.use_nodes = True; s = m.node_tree.nodes.new(n); o["inputs"] = [f"{i.name} ({i.type})" for i in s.inputs]; o["outputs"] = [i.name for i in s.outputs]
except Exception as e:
    o["error"] = f"{type(e).__name__}: {e}"; key = parts[-1].lower(); o["similar"] = [t for t in dir(bpy.types) if key[:8] in t.lower()][:15]
print("PROBE" + json.dumps(o, default=str))
