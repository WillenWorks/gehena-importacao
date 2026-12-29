"""Material do cabelo no Blender, com a mesma conta que vai para o jogo: tres tons quebrados pelos fios, linha pintada, brilho que so aparece em parte dos fios e recorte pelas pontas."""
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__)); back = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
COLOR = [(.0887, .0612, .0467, 1)]
def color(h):
    COLOR[0] = tuple(back(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)
    for m in bpy.data.materials:
        if m.name.startswith("Cabelo"): m.node_tree.nodes["Cor"].outputs[0].default_value = COLOR[0]
def hair():
    if "Cabelo" not in bpy.data.materials: _make(False); _make(True); color("".join(f"{round(255 * (c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055)):02X}" for c in COLOR[0][:3]))
    return bpy.data.materials["Cabelo"], bpy.data.materials["Cabelo linha"]
def _make(line):
    img = bpy.data.images.get("fios.png") or bpy.data.images.load(os.path.join(HERE, "fios.png")); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"
    m = bpy.data.materials.new("Cabelo linha" if line else "Cabelo"); m.use_nodes = True; m.use_backface_culling = line; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    def node(kind, **k):
        n = N.new("ShaderNode" + kind); [setattr(n, a, b) for a, b in k.items()]; return n
    def put(s, v): L.new(v, s) if hasattr(v, "node") else setattr(s, "default_value", v)
    def calc(op, a, b=0.0, c=0.0): n = node("Math", operation=op); [put(s, v) for s, v in zip(n.inputs, (a, b, c))]; return n.outputs[0]
    def step(a, b, v): n = node("MapRange", interpolation_type="SMOOTHSTEP"); put(n.inputs[0], v); n.inputs[1].default_value, n.inputs[2].default_value = a, b; return n.outputs[0]
    def blend(a, b, t, mode="MIX"): n = node("Mix", data_type="RGBA", blend_type=mode); n.clamp_result = False; put(n.inputs[0], t); put(n.inputs[6], a); put(n.inputs[7], b); return n.outputs[2]
    def gray(v): n = node("CombineColor"); [L.new(v, i) for i in n.inputs[:3]]; return n.outputs[0]
    cor = node("RGB", name="Cor").outputs[0]; t = node("TexImage"); t.image = img; px = node("SeparateColor"); L.new(t.outputs[0], px.inputs[0]); value, strand, ink = px.outputs
    e = node("Emission"); clear = node("BsdfTransparent"); mix = node("MixShader"); L.new(calc("GREATER_THAN", t.outputs[1], .45), mix.inputs[0]); L.new(clear.outputs[0], mix.inputs[1]); L.new(e.outputs[0], mix.inputs[2]); out = node("OutputMaterial"); L.new(mix.outputs[0], out.inputs[0])
    dark = blend(blend(cor, (.20, .15, .14, 1), 1.0, "MULTIPLY"), (.030, .013, .011, 1), .5)
    if line: L.new(dark, e.inputs[0]); return
    c = node("Attribute", attribute_name="Contorno"); a = node("SeparateColor"); L.new(c.outputs[0], a.inputs[0]); ao, band, tone = a.outputs[1], a.outputs[2], calc("MULTIPLY", c.outputs[3], 1.25)
    sun = node("CombineXYZ", name="Sol"); g = node("NewGeometry"); at = node("Attribute", attribute_name="Massa"); d = node("VectorMath", operation="DOT_PRODUCT"); fl = node("VectorMath", operation="SCALE"); L.new(g.outputs["Normal"], fl.inputs[0]); L.new(calc("MULTIPLY_ADD", g.outputs["Backfacing"], -2.0, 1.0), fl.inputs["Scale"]); L.new(fl.outputs[0], d.inputs[0]); L.new(sun.outputs[0], d.inputs[1]); rough = calc("SUBTRACT", strand, .5)
    side = calc("SUBTRACT", calc("MULTIPLY_ADD", rough, .42, d.outputs["Value"]), calc("MULTIPLY", calc("SUBTRACT", 1.0, ao), .62)); lit, half = step(.10, .34, side), step(-.16, -.02, side)
    shade = blend(blend((.50, .375, .37, 1), (.80, .67, .60, 1), half), (1, 1, 1, 1), lit)
    v = calc("MULTIPLY", calc("MULTIPLY", value, 2.0), calc("MULTIPLY", tone, calc("MULTIPLY_ADD", ao, .45, .55))); v = calc("POWER", v, 1.25)
    shine = calc("MULTIPLY", step(.62, .86, calc("MULTIPLY_ADD", rough, 1.0, calc("MULTIPLY", band, .80))), calc("MULTIPLY_ADD", lit, .75, .25))
    paint = blend(blend(cor, gray(v), 1.0, "MULTIPLY"), shade, 1.0, "MULTIPLY"); glow = blend(blend(paint, (1.55, 1.5, 1.45, 1), 1.0, "MULTIPLY"), (.020, .018, .017, 1), 1.0, "ADD"); paint = blend(paint, glow, shine); L.new(blend(paint, dark, calc("MULTIPLY", ink, .85)), e.inputs[0])
