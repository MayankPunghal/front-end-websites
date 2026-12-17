# Builds The Power Zone gym as a Blender scene from code (no downloaded models) and renders pilot stills.
# Run headless:  blender -b -P tools/powerzone-gym.py            (pilot stills, 1280x720)
#                set SAVE=1 to also write artifacts/powerzone/3d/gym.blend
# Units are metres, Z up. Room runs along X (0 to 14), Y 0 to 8, ceiling 3.4.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

ROOT = r"C:\Users\mayan\Desktop\Freelance Work\sunroof"
OUT = os.path.join(ROOT, "artifacts", "powerzone", "3d")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- materials ----------
def mat(name, color, metal=0.0, rough=0.5, emit=0.0, bump=0.0, scale=60.0, alpha=None, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    if image:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(image)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .002
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

M = {
    "frame": mat("Powder coat black", (.018, .018, .02), .15, .58, bump=.15, scale=300),
    "yellow": mat("Safety yellow", (.85, .62, .03), 0, .5),
    "chrome": mat("Chrome", (.8, .8, .82), 1, .25),
    "steel": mat("Brushed steel", (.6, .6, .62), 1, .3, bump=.3, scale=800),
    "leather": mat("Black leather", (.012, .012, .013), 0, .55, bump=.35, scale=90),
    "redleather": mat("Red leather", (.25, .02, .02), 0, .5, bump=.35, scale=90),
    "rubber": mat("Rubber", (.02, .02, .02), 0, .8, bump=.2, scale=200),
    "plate": mat("Bumper plate", (.015, .015, .016), 0, .62, bump=.1, scale=120),
    "belt": mat("Treadmill belt", (.025, .025, .025), 0, .9, bump=.6, scale=400),
    "screen": mat("Console screen", (.05, .25, .6), 0, .1, emit=2.5),
    "floor": None,  # built below: matte 1.5 ft rubber tiles
    "turf": mat("Turf", (.018, .1, .025), 0, .95, bump=1.5, scale=900),
    "wall": mat("Wall paint", (.46, .44, .41), 0, .85, bump=.15, scale=30),
    "ceiling": mat("Ceiling", (.32, .32, .31), 0, .9),
    "pillar": mat("Pillar yellow", (.85, .65, .05), 0, .6),
    "mirror": mat("Mirror", (.92, .93, .94), 1, .015),
    "banner": mat("Banner navy", (.02, .04, .14), 0, .7),
    "led": mat("LED panel", (1, .97, .92), 0, .4, emit=18),
    "curtain": mat("Curtain", (.03, .03, .03), 0, .9, bump=.4, scale=20),
    "window": mat("Window", (.75, .85, 1), 0, .1, emit=7),
    "tyre": mat("Tyre", (.012, .012, .012), 0, .85, bump=1.5, scale=40),
    "wood": mat("Hammer handle", (.55, .4, .02), 0, .5),
    "bag": mat("Punch bag", (.08, .01, .01), 0, .45, bump=.4, scale=60),
}
logo_png = os.path.join(ROOT, "artifacts", "powerzone", "src", "logo.png")
M["logo"] = mat("Logo", (1, 1, 1), 0, .6, image=logo_png if os.path.exists(logo_png) else None)
if os.path.exists(logo_png):
    # keep the original round logo: transparent corners cut out, gold kept true with a little self-light
    _nt = M["logo"].node_tree; _b = _nt.nodes["Principled BSDF"]; _t = [n for n in _nt.nodes if n.type == "TEX_IMAGE"][0]
    _t.interpolation = "Cubic"; _nt.links.new(_t.outputs["Alpha"], _b.inputs["Alpha"])
    _nt.links.new(_t.outputs["Color"], _b.inputs["Emission Color"]); _b.inputs["Emission Strength"].default_value = .35
    _b.inputs["Roughness"].default_value = .7

def rubber_tiles():
    # interlocking gym mats: 0.457 m (1.5 ft) squares, matte, faint seams and per-tile tone shifts
    m = bpy.data.materials.new("Rubber mats"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .88; b.inputs["Metallic"].default_value = 0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0; br.squash = 1
    br.inputs["Scale"].default_value = 1; br.inputs["Brick Width"].default_value = .457; br.inputs["Row Height"].default_value = .457
    br.inputs["Mortar Size"].default_value = .004; br.inputs["Mortar Smooth"].default_value = .3; br.inputs["Bias"].default_value = 0
    br.inputs["Color1"].default_value = (.010, .010, .011, 1); br.inputs["Color2"].default_value = (.015, .015, .016, 1); br.inputs["Mortar"].default_value = (.004, .004, .004, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 260; n.inputs["Detail"].default_value = 10
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = .35
    nt.links.new(br.outputs["Color"], mix.inputs["A"]); nt.links.new(n.outputs["Color"], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    h = nt.nodes.new("ShaderNodeMath"); h.operation = "ADD"; nt.links.new(br.outputs["Fac"], h.inputs[0]); nt.links.new(n.outputs["Fac"], h.inputs[1]); h.inputs[1].default_value = 0
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .003
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    bp2 = nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = .6; bp2.inputs["Distance"].default_value = .004
    nt.links.new(br.outputs["Fac"], bp2.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bp2.inputs["Normal"]); nt.links.new(bp2.outputs["Normal"], b.inputs["Normal"])
    return m
M["floor"] = rubber_tiles()

def gym_look(m, accent=True):
    # Power Zone machines: matte black powder coat, safety-yellow trim, black upholstery, satin steel rods
    if not m or not m.use_nodes or m.get("pz"): return
    m["pz"] = 1
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    if not b or "glass" in m.name.lower(): return
    for k in ("Metallic", "Roughness"):
        for l in list(b.inputs[k].links): nt.links.remove(l)
    bc = b.inputs["Base Color"]; metal = b.inputs["Metallic"].default_value
    yellow = (.85, .62, .03, 1)
    if bc.is_linked:
        src = bc.links[0].from_socket
        sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.mode = "HSV"; nt.links.new(src, sep.inputs["Color"])
        fac = nt.nodes.new("ShaderNodeMapRange"); fac.inputs["From Min"].default_value = .35; fac.inputs["From Max"].default_value = .5
        if not accent: fac.inputs["To Max"].default_value = 0
        nt.links.new(sep.outputs[1], fac.inputs["Value"])
        dark = nt.nodes.new("ShaderNodeHueSaturation"); dark.inputs["Saturation"].default_value = 0; dark.inputs["Value"].default_value = .2
        nt.links.new(src, dark.inputs["Color"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["B"].default_value = yellow
        nt.links.new(fac.outputs["Result"], mx.inputs["Factor"]); nt.links.new(dark.outputs["Color"], mx.inputs["A"]); nt.links.new(mx.outputs["Result"], bc)
        b.inputs["Metallic"].default_value = .15; b.inputs["Roughness"].default_value = .6
        return
    r, g, bl = bc.default_value[:3]; hi = max(r, g, bl); lo = min(r, g, bl); sat = (hi - lo) / hi if hi else 0
    if sat > .4 and r > g > bl:                       # yellows and oranges become safety yellow
        bc.default_value = yellow if g > .2 * r else (.02, .02, .022, 1); b.inputs["Metallic"].default_value = 0; b.inputs["Roughness"].default_value = .5
    elif metal > .5 and hi > .4:                      # guide rods and pins: satin steel
        b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = .35
    else:                                             # frames, plastics, leather: matte black
        bc.default_value = (min(r, .03), min(g, .03), min(bl, .032), 1) if hi < .5 else (.03, .03, .032, 1)
        b.inputs["Metallic"].default_value = .1 if metal > .5 else 0; b.inputs["Roughness"].default_value = max(.55, b.inputs["Roughness"].default_value)

# ---------- geometry helpers ----------
GROUP = None  # objects are parented to the current machine's empty
def _finish(o, m, bevel=0.0, seg=3, smooth=True):
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("Bevel", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "ANGLE"; bv.harden_normals = True
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if GROUP: o.parent = GROUP
    return o

def box(loc, size, m, bevel=.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, m, bevel)

def cyl(loc, r, depth, m, rot=(0, 0, 0), verts=48, bevel=.002):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    return _finish(bpy.context.object, m, bevel)

def _align(a, b):
    a, b = Vector(a), Vector(b); d = b - a
    return (a + b) / 2, d.length, Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()

def tube(a, b, r, m, verts=24):  # round tube between two points
    c, L, e = _align(a, b); return cyl(c, r, L, m, e, verts, bevel=0)

def sq(a, b, w, m, h=None):  # square/rect steel section between two points (gym frames are box section)
    c, L, e = _align(a, b); return box(c, (w, h or w, L), m, .006, e)

def group(name, loc, rz=0):
    global GROUP
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e)
    GROUP = e; return e, (loc, rz)

def place(g):
    e, (loc, rz) = g; e.location = (*loc, 0)[:3] if len(loc) == 2 else loc; e.rotation_euler = (0, 0, math.radians(rz))
    global GROUP; GROUP = None

def plate(loc, r, m=None, axis="x", t=.05):
    rot = (0, math.pi / 2, 0) if axis == "x" else (math.pi / 2, 0, 0) if axis == "y" else (0, 0, 0)
    cyl(loc, r, t, m or M["plate"], rot, 64, .006)
    cyl(loc, r * .55, t + .004, M["rubber"], rot, 48, .002)  # inner hub
    cyl(loc, .026, t + .01, M["steel"], rot, 24, 0)

def stack(x, y, z0, n=14, w=.32, d=.14):  # weight stack with guide rods and top plate
    for i in range(n): box((x, y, z0 + i * .032), (w, d, .028), M["frame"], .003)
    for dx in (-.11, .11): tube((x + dx, y, z0 - .05), (x + dx, y, z0 + 1.2), .012, M["chrome"])
    box((x, y, z0 + n * .032 + .02), (w * .9, d * .9, .02), M["chrome"], .003)
    tube((x, y + .09, z0 + .2), (x, y - .09, z0 + .2), .006, M["chrome"])  # pin
    cyl((x, y + .1, z0 + .2), .016, .03, M["redleather"], (math.pi / 2, 0, 0))

def pad(loc, size, rot=(0, 0, 0), m=None):  # upholstered pad on a board
    box(loc, size, m or M["leather"], min(size) * .35, rot)

# ---------- room ----------
L_, W_, H_ = 14.0, 8.0, 3.4
box((L_ / 2, W_ / 2, -.05), (L_, W_, .1), M["floor"], 0)
box((7.3, 2.6, .006), (8.6, 2.2, .012), M["turf"], .002)  # turf strip down the free-weight side
CEIL = box((L_ / 2, W_ / 2, H_ + .05), (L_, W_, .1), M["ceiling"], 0)
box((L_ / 2, -.05, H_ / 2), (L_, .1, H_), M["wall"], 0)
box((L_ / 2, W_ + .05, H_ / 2), (L_, .1, H_), M["wall"], 0)
box((L_ + .05, W_ / 2, H_ / 2), (.1, W_, H_), M["wall"], 0)
box((-.05, W_ / 2, H_ / 2), (.1, W_, H_), M["wall"], 0)
for x in (3.5, 7, 10.5):  # yellow pillars
    box((x, .18, H_ / 2), (.36, .36, H_), M["pillar"], .01)
    box((x, W_ - .18, H_ / 2), (.36, .36, H_), M["pillar"], .01)
box((8.75, .02, 1.25), (6.6, .02, 1.9), M["mirror"], 0)  # mirror wall behind the dumbbells
for x in range(1, 14, 3):  # LED panels
    for y in (2.2, 5.8):
        box((x + .5, y, H_ - .02), (1.2, .6, .03), M["led"], .002)
for x in (2.2, 6.2, 10.2):  # ceiling fans
    cyl((x, 4, H_ - .25), .02, .5, M["chrome"])
    cyl((x, 4, H_ - .52), .1, .08, M["wall"])
    for a in range(3): box((x + .45 * math.cos(a * 2.09), 4 + .45 * math.sin(a * 2.09), H_ - .5), (.8, .12, .01), M["wall"], .002, (0, 0, a * 2.09))
for x in (1.5, 5.3, 12.4):  # windows with curtains on the far wall
    box((x, W_ - .01, 1.9), (1.4, .02, 1.3), M["window"], 0)
    for dx in (-.72, .72): box((x + dx, W_ - .03, 1.9), (.06, .06, 1.42), M["steel"], .004)  # frame
    for z in (1.24, 2.56): box((x, W_ - .03, z), (1.5, .06, .06), M["steel"], .004)
    box((x - .95, W_ - .12, 1.75), (.5, .08, 1.9), M["curtain"], .01)  # curtain drawn to one side
    wl = bpy.data.lights.new("Window light", "AREA"); wl.energy = 520; wl.size = 1.4; wl.size_y = 1.3; wl.shape = "RECTANGLE"; wl.color = (.82, .9, 1)
    wo = bpy.data.objects.new("Window light", wl); scene.collection.objects.link(wo); wo.location = (x, W_ - .12, 1.9); wo.rotation_euler = (-math.pi / 2, 0, 0)
# banners: navy panels with yellow lettering
def banner(text, loc, rotz, w=3.2):
    box(loc, (w, .02, .55) if rotz in (0, 180) else (.02, w, .55), M["banner"], .002)
    c = bpy.data.curves.new(text, "FONT"); c.body = text; c.align_x = "CENTER"; c.align_y = "CENTER"; c.size = .32; c.extrude = .004
    o = bpy.data.objects.new(text, c); scene.collection.objects.link(o); o.data.materials.append(M["yellow"])
    off = .015
    o.location = (loc[0], loc[1] + off, loc[2]) if rotz == 0 else (loc[0], loc[1] - off, loc[2]) if rotz == 180 else (loc[0] - off, loc[1], loc[2])
    if rotz == 180: o.rotation_euler = (math.pi / 2, 0, 0)
    o.rotation_euler = (math.pi / 2, 0, math.pi if rotz == 0 else math.radians(-rotz))  # face into the room
banner("STRENGTH AREA", (3.0, .04, 2.75), 0)
banner("LIFTING AREA", (8.75, .04, 2.75), 0)
banner("EVERYBODY CHANGED", (13.94, 4, 2.6), 90, 4)
banner("THE POWER ZONE", (3.0, W_ - .04, 2.75), 180)
bpy.ops.mesh.primitive_plane_add(size=1.3, location=(13.93, 4, 1.5), rotation=(math.pi / 2, 0, -math.pi / 2)); _finish(bpy.context.object, M["logo"], smooth=False)  # gym logo on the end wall

# ---------- machines ----------
def treadmill(name, loc, rz=0):
    g = group(name, loc, rz)
    box((0, 0, .12), (1.9, .86, .16), M["frame"], .03)               # base deck
    box((.05, 0, .21), (1.7, .56, .02), M["belt"], .004)             # belt
    for y in (-.36, .36): box((.05, y, .22), (1.7, .1, .03), M["rubber"], .01)  # side rails
    box((-.95, 0, .14), (.12, .8, .14), M["frame"], .02)            # motor hood
    for y in (-.33, .33): sq((-.85, y, .2), (-.95, y * .9, 1.25), .07, M["frame"])  # uprights
    box((-.98, 0, 1.3), (.28, .78, .12), M["frame"], .03)            # console
    box((-.92, 0, 1.36), (.02, .42, .2), M["screen"], .002, (0, -.6, 0))
    for y in (-.4, .4): tube((-.9, y, 1.15), (-.5, y, 1.1), .022, M["chrome"])  # handrails
    place(g)

def bench(name, loc, rz=0, back=0, decline=False):
    g = group(name, loc, rz)
    sq((-.6, 0, .05), (.6, 0, .05), .08, M["frame"]); sq((-.6, -.25, .04), (-.6, .25, .04), .07, M["frame"])
    sq((.6, -.25, .04), (.6, .25, .04), .07, M["frame"])
    sq((.15, 0, .05), (.15, 0, .38), .07, M["frame"]); sq((-.35, 0, .05), (-.35, 0, .38), .07, M["frame"])
    for xx in (-.6, .6):
        for y in (-.25, .25): cyl((xx, y, .015), .03, .03, M["rubber"])
    a = math.radians(back)
    if decline:
        pad((.25, 0, .5), (.42, .28, .08), (0, math.radians(-12), 0))
        pad((-.35, 0, .38), (.85, .28, .08), (0, math.radians(18), 0))
        sq((.55, 0, .05), (.6, 0, .55), .06, M["frame"])
        for y in (-.18, .18): cyl((.62, y, .58), .07, .22, M["leather"], (math.pi / 2, 0, 0))
    else:
        pad((.32, 0, .45), (.42, .28, .08))  # seat
        L = 1.0
        pad((-.1 - L / 2 * math.cos(a), 0, .45 + L / 2 * math.sin(a) + .02), (L, .28, .08), (0, -a, 0))  # back
        if back: sq((-.2, 0, .05), (-.2 - .6 * math.cos(a), 0, .45 + .5 * math.sin(a)), .06, M["yellow"])  # yellow adjuster
    place(g)

def rack_uprights(x0, x1, y, h):
    for xx in (x0, x1): sq((xx, y, 0), (xx, y, h), .08, M["frame"])

def preacher(name, loc, rz=0):
    g = group(name, loc, rz)
    sq((0, 0, 0), (0, 0, .55), .08, M["frame"]); box((0, 0, .03), (.7, .55, .06), M["frame"], .01)
    pad((-.15, 0, .6), (.35, .32, .08))                              # seat
    sq((.15, 0, .03), (.3, 0, .95), .07, M["frame"])
    pad((.36, 0, 1.0), (.42, .5, .07), (0, math.radians(-40), 0))    # angled arm pad
    for y in (-.32, .32): sq((.3, y, .8), (.5, y, 1.25), .05, M["frame"])
    # EZ curl bar on the hooks
    tube((.52, -.65, 1.25), (.52, .65, 1.25), .014, M["chrome"])
    for y in (-.55, .55): plate((.52, y, 1.25), .17, axis="y", t=.035)
    place(g)

def leg_press(name, loc, rz=0):
    g = group(name, loc, rz)
    a = math.radians(45)
    box((0, 0, .06), (2.3, 1.0, .12), M["frame"], .02)                # base
    for y in (-.35, .35):                                            # rails at 45 degrees
        sq((-.2, y, .12), (.95, y, .12 + 1.15), .09, M["frame"])
        sq((.95, y, .12), (.95, y, 1.27), .09, M["frame"])
    box((.55, 0, .85), (.12, .95, .8), M["steel"], .02, (0, a, 0))   # foot plate on the sled
    box((.45, 0, .62), (.5, .9, .1), M["yellow"], .02, (0, -a, 0))   # sled carriage
    for y in (-.55, .55):
        tube((.5, y * .8, .7), (.5, y * 1.25, .7), .025, M["chrome"])    # weight horns
        for i in range(3): plate((.5, y * (.9 + i * .07), .7), .225 - i * .03, axis="y", t=.045)
    pad((-.75, 0, .42), (.6, .55, .1))                                # seat
    pad((-1.05, 0, .72), (.12, .55, .65), (0, math.radians(-30), 0))  # backrest
    for y in (-.33, .33): tube((-.7, y, .4), (-.55, y * 1.05, .4), .02, M["chrome"])  # grips
    place(g)

def leg_curl(name, loc, rz=0):
    g = group(name, loc, rz)
    box((0, 0, .04), (1.6, .6, .08), M["frame"], .02)
    sq((-.3, 0, .08), (-.3, 0, .62), .09, M["frame"]); sq((.25, 0, .08), (.25, 0, .62), .09, M["frame"])
    pad((-.1, 0, .7), (1.2, .36, .1), (0, math.radians(-8), 0))       # lying pad, slight hip bend
    sq((.55, 0, .62), (.7, 0, .3), .06, M["frame"])                    # lever arm
    for z in (.32, .52): cyl((.75, 0, z), .065, .5, M["leather"], (math.pi / 2, 0, 0))  # ankle rollers
    for y in (-.16, .16): tube((-.6, y * 1.2, .62), (-.6, y * 1.8, .62), .018, M["chrome"])  # hand grips
    sq((.75, .45, .0), (.75, .45, 1.6), .08, M["frame"])               # stack tower
    stack(.75, .45, .15, 10)
    tube((.75, .45, 1.6), (.7, 0, .45), .004, M["chrome"])            # cable
    place(g)

def cable_crossover(name, loc, rz=0):
    g = group(name, loc, rz)
    span = 3.2
    for x in (-span / 2, span / 2):
        for dx in (-.25, .25): sq((x + dx, 0, 0), (x + dx, 0, 2.35), .09, M["frame"])
        box((x, 0, .03), (.7, .7, .06), M["frame"], .01)
        box((x, 0, 2.38), (.7, .2, .08), M["frame"], .01)
        stack(x, 0, .15, 16)
        for dx in (-.25, .25): box((x + dx, 0, 1.2), (.03, .1, 2.2), M["yellow"], .004)  # yellow trim strips
        # adjustable pulley carriage on an outer column, cable to the top
        sq((x + (.45 if x > 0 else -.45), 0, 0), (x + (.45 if x > 0 else -.45), 0, 2.35), .08, M["frame"])
        px = x + (.52 if x > 0 else -.52)
        cyl((px, 0, 1.4), .06, .03, M["steel"], (math.pi / 2, 0, 0)); tube((px, 0, 1.4), (x, 0, 2.38), .004, M["chrome"])
        tube((px, 0, 1.4), (px - (.3 if x > 0 else -.3), .2, 1.25), .004, M["chrome"])
        tube((px - (.33 if x > 0 else -.33), .2, 1.27), (px - (.33 if x > 0 else -.33), .2, 1.15), .014, M["chrome"])  # D handle
    sq((-span / 2, 0, 2.38), (span / 2, 0, 2.38), .1, M["frame"])      # top crossbar
    tube((-.9, -.25, 2.25), (.9, -.25, 2.25), .016, M["chrome"])        # pull-up bar
    for x in (-.9, .9): sq((x, -.25, 2.25), (x, 0, 2.35), .05, M["frame"])
    cyl((-span / 2 + .35, 0, 2.45), .05, .04, M["steel"], (math.pi / 2, 0, 0)); cyl((span / 2 - .35, 0, 2.45), .05, .04, M["steel"], (math.pi / 2, 0, 0))
    place(g)

def dumbbell_rack(name, loc, rz=0, n=10):
    g = group(name, loc, rz)
    w = 3.0
    for x in (-w / 2, 0, w / 2): sq((x, 0, 0), (x, 0, .85), .07, M["frame"]); sq((x, -.25, 0), (x, .25, 0), .07, M["frame"])
    for z, tilt in ((.45, 12), (.82, 12)):
        box((0, 0, z), (w, .42, .04), M["frame"], .01, (math.radians(tilt), 0, 0))
    for row, z in ((0, .5), (1, .87)):
        for i in range(n):
            x = -w / 2 + .15 + i * (w - .3) / (n - 1); s = .055 + (i + row * n) * .004
            for dy in (-.1, .1):
                cyl((x, dy * 1.0 + (.0 if dy < 0 else 0), z + s), s, .07 + s * .4, M["plate"], (0, math.pi / 2, 0), 6, .004)  # hex heads
            tube((x, -.06, z + s), (x, .06, z + s), .016, M["steel"])
    place(g)

def plate_tree(name, loc):
    g = group(name, loc)
    sq((0, 0, 0), (0, 0, 1.2), .07, M["frame"]); box((0, 0, .03), (.6, .6, .06), M["frame"], .01)
    for i, (dx, dy, z) in enumerate(((.15, 0, .35), (-.15, 0, .35), (0, .15, .7), (0, -.15, .7))):
        tube((0, 0, z), (dx * 1.6, dy * 1.6, z + .08), .025, M["chrome"])
        for k in range(3): plate((dx * (1 + k * .25), dy * (1 + k * .25), z + .04), .225 - k * .02, axis="x" if dx else "y", t=.045)
    place(g)

def squat_rack(name, loc, rz=0):
    g = group(name, loc, rz)
    for x in (-.6, .6):
        for y in (-.5, .5): sq((x, y, 0), (x, y, 2.3), .075, M["frame"])
        sq((x, -.5, 2.3), (x, .5, 2.3), .075, M["frame"]); sq((x, -.5, .04), (x, .5, .04), .075, M["frame"])
        for z in range(10): box((x, -.5, .3 + z * .2), (.02, .02, .02), M["steel"], 0)  # hole marks
        box((x, -.55, 1.4), (.1, .08, .06), M["yellow"], .01)  # J-hooks
    tube((-1.1, -.55, 1.45), (1.1, -.55, 1.45), .014, M["steel"])     # olympic bar
    for x in (-1.0, 1.0):
        tube((x * .9, -.55, 1.45), (x * 1.1, -.55, 1.45), .025, M["chrome"])
        plate((x * .95, -.55, 1.45), .225, axis="x", t=.06)
    sq((-.6, -.5, 2.3), (.6, -.5, 2.3), .075, M["frame"])
    place(g)

def tyre(loc):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=.62, minor_radius=.24, major_segments=64, minor_segments=24)
    o = bpy.context.object; o.scale = (1, 1, .8); _finish(o, M["tyre"])
    tube((loc[0] + .3, loc[1] + .2, 0), (loc[0] + .45, loc[1] + .05, 1.0), .018, M["wood"])  # sledgehammer leaning in
    box((loc[0] + .3, loc[1] + .2, .06), (.22, .09, .09), M["steel"], .01)

def punch_bag(loc):
    cyl((loc[0], loc[1], H_ - .3), .02, .6, M["chrome"]); cyl((loc[0], loc[1], 1.3), .18, 1.1, M["bag"], verts=48, bevel=.04)

# layout (x along the room, y across; free weights by the mirror wall y~0, machines towards y~8)
MD = os.path.join(os.path.dirname(OUT), "3d", "models")  # free CC BY models from Sketchfab, credits in artifacts/powerzone/3d/models.md
def imp(key, loc, rz=0, h=None, decimate=0, accent=True):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(MD, key + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    for o in new:
        for s in getattr(o, "material_slots", []): gym_look(s.material, accent)
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    e = bpy.data.objects.new(key, None); scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.matrix_world = Matrix.Translation(-c) @ o.matrix_world; o.parent = e
        if decimate and o.type == "MESH" and len(o.data.polygons) > 20000:
            m = o.modifiers.new("dec", "DECIMATE"); m.ratio = decimate
    s_ = h / (hi.z - lo.z) if h else 1; e.scale = (s_, s_, s_)
    e.location = (loc[0], loc[1], 0); e.rotation_euler = (0, 0, math.radians(rz))
    return e

imp("treadmill", (1.6, 6.9), 180, 1.45); imp("treadmill", (1.6, 5.7), 180, 1.45)
imp("trainer", (4.3, 7.2), 0, 2.1)
imp("row", (6.4, 7.3), 0, 1.45, .35)
imp("fly", (8.3, 7.3), 0, 2.0, .3)
imp("legpress", (10.3, 6.7), 0, 1.6, accent=False)
imp("legcurl", (12.7, 6.9), 0, 1.55)
imp("flat", (4.2, 3.0), 0, 1.3)
imp("incline", (5.7, 3.0), 0, 1.2)
imp("adjust", (7.1, 3.0), 0, .82, .4)
imp("preacher", (8.7, 3.0), 0, 1.15, .3)
imp("dbrack", (9.2, .45), 0, .8, .3)
imp("storage", (6.3, .45), 0, 1.4, .15)
imp("squat", (11.5, 2.4), 0, 2.3)
bench("Decline bench", (2.6, 3.0), 90, decline=True)
tyre((12.9, 4.2, .22)); punch_bag((1.0, 1.0))

# ---------- light, world, render ----------
w = bpy.data.worlds.new("World"); scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.02, .022, .025, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1
for x in range(1, 14, 3):
    for y in (2.2, 5.8):
        l = bpy.data.lights.new("Panel", "AREA"); l.energy = 170; l.size = 1.2; l.size_y = .6; l.shape = "RECTANGLE"; l.color = (1, .91, .8)
        o = bpy.data.objects.new("Panel light", l); scene.collection.objects.link(o); o.location = (x + .5, y, H_ - .06)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 2.5; sun.angle = .05; sun.color = (1, .9, .78)
so = bpy.data.objects.new("Sun", sun); scene.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(200))

eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
ee = scene.eevee
for k, v in (("use_raytracing", True), ("taa_render_samples", 64), ("use_shadows", True), ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("shadow_pool_size", "1024")):
    try: setattr(ee, k, v)
    except Exception: pass
try: ee.ray_tracing_options.resolution_scale = "2"
except Exception: pass
scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.image_settings.file_format = "PNG"
bpy.context.preferences.system.gl_texture_limit = "CLAMP_1024"

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 22; cam_d.dof.use_dof = False
cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
def look(pos, target):
    cam.location = pos; d = Vector(target) - Vector(pos); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

PILOTS = [  # entrance, cable stations, bench row, leg press, squat rack and tyre, overhead layout check
    ((.5, 3.6, 1.6), (8, 4.2, 1.2)),
    ((3.6, 4.4, 1.5), (6.4, 7.3, 1.1)),
    ((3.0, 4.9, 1.3), (8.7, 2.6, .7)),
    ((8.4, 4.8, 1.5), (11.5, 6.8, .8)),
    ((9.4, 4.6, 1.3), (13.9, 3.2, 1.2)),
    ((7, 4, 9.5), (7, 4.01, 0)),
    ((11.6, 4.0, 1.55), (13.93, 4.0, 1.5)),  # logo close-up
]
# fly-through: camera glides down the aisle, turning to each station. ANIM=1 renders frames 1..288 (24 fps, 12 s);
# FRAMES=1,96,200 renders only those frames (pilot). Output: artifacts/powerzone/3d/frames/####.png at 960x540.
PATH_ = [(1, (.6, 4.0, 1.55), (6, 4.4, 1.2)), (72, (3.2, 4.3, 1.5), (6.4, 7.0, 1.1)), (144, (6.0, 4.0, 1.45), (8.7, 2.8, .8)),
         (216, (8.8, 4.4, 1.5), (11, 6.6, .9)), (288, (9.8, 4.1, 1.5), (13.9, 4.8, 1.3))]
if os.environ.get("ANIM") or os.environ.get("FRAMES"):
    tgt = bpy.data.objects.new("Cam target", None); scene.collection.objects.link(tgt)
    for fr, p, t in PATH_:
        cam.location = p; tgt.location = t
        cam.keyframe_insert("location", frame=fr); tgt.keyframe_insert("location", frame=fr)
    cam.rotation_euler = (0, 0, 0); c_ = cam.constraints.new("TRACK_TO"); c_.target = tgt; c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
    cam_d.lens = 24; scene.frame_start, scene.frame_end = 1, 288; scene.render.fps = 24
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    try: ee.taa_render_samples = 24
    except Exception: pass
    fr_ = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else range(1, 289)
    os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
    for fr in fr_:
        p_ = os.path.join(OUT, "frames", f"{fr:04d}.png")
        if os.path.exists(p_) and not os.environ.get("FRAMES"): continue  # resume
        scene.frame_set(fr); scene.render.filepath = p_; bpy.ops.render.render(write_still=True)
    raise SystemExit
only = os.environ.get("PILOT")
for i, (p, t) in enumerate(PILOTS):
    if only and str(i) not in only.split(","): continue
    if p[2] > 5: CEIL.hide_render = True
    look(p, t); scene.render.filepath = os.path.join(OUT, f"pilot-{i}.png"); bpy.ops.render.render(write_still=True)
if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "gym.blend"))
