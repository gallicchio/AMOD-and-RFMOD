"""What scripts/render_boards.py runs inside Blender (4.2 or later):

    blender -b --factory-startup -P scripts/render_blender.py -- build STEM FOLDER            the board as FOLDER/STEM.blend
    blender -b --factory-startup -P scripts/render_blender.py -- shoot STEM FOLDER VIEW MODE  a picture of it (MODE: full or quick)
    ... -- docked STEM FOLDER HOST HOST_FOLDER X,Y,TURN,MIDDLE,EDGE SOCKET MODE                         the board plugged into its host

FOLDER has KiCad's parts as glTF (x right, y away from the reader, z up, in metres, the origin in the board's middle), the two
faces as pictures (red: mask open, green: lettering, blue: copper), the holes, and the places of the parts that
scripts/render_bodies.py draws.
"""
import json, math, os, sys
import bpy, mathutils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MM = 0.001
THICK = 1.6
# where the camera stands and what it looks at (mm), its lens (mm) or the width it sees (ortho, mm), the picture's size
VIEWS = {
    "iso": dict(at=(-62, -222, 368), target=(0.5, -3.5, 2), lens=111, size=(1500, 1360)),
    "top": dict(at=(0, 0, 500), ortho=106.0, shift=(0, -3.5), size=(1908, 2016)),
    "bottom": dict(at=(0, 0, -500), ortho=106.0, shift=(0, -3.5), size=(1908, 2016)),
}


def outline(size, r):
    w, h = size[0] / 2, size[1] / 2
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, a0 in ((w - r, h - r, 0), (r - w, h - r, 90), (r - w, r - h, 180), (w - r, r - h, 270))
            for a in (math.radians(a0 + 9 * k) for k in range(11))]


def slab(stem, folder):
    """The bare board: its outline and holes as a solid, its faces from the plots."""
    info = json.load(open(os.path.join(folder, "info.json")))
    cu = bpy.data.curves.new(stem + "_board", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", THICK / 2 * MM

    def loop(P):
        s = cu.splines.new("POLY")
        s.points.add(len(P) - 1)
        s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, P):
            q.co = (x * MM, y * MM, 0, 1)
    loop(outline(info["size"], info["corner"]))
    for x, y, dx, dy, turn in info["holes"]:
        r, half = min(dx, dy) / 2, abs(dx - dy) / 2
        a0, n = math.radians(turn + (0 if dx >= dy else 90)), 20
        loop([(x + math.cos(a0) * half * s + r * math.cos(a0 + a), y + math.sin(a0) * half * s + r * math.sin(a0 + a))
              for s, b in ((1, -90), (-1, 90)) for a in (math.radians(b + 180 * k / n) for k in range(n + 1))])
    o = bpy.data.objects.new(stem + "_board", cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = (0, 0, THICK / 2 * MM)
    cu.materials.append(faces(stem, folder, info["size"]))


def faces(stem, folder, size):
    m = bpy.data.materials.new(stem + "_board")
    m.use_nodes = True
    T = m.node_tree
    N, link = T.nodes, T.links.new
    b = N["Principled BSDF"]

    def node(kind, **k):
        n = N.new("ShaderNode" + kind)
        for a, v in k.items():
            setattr(n, a, v)
        return n

    def calc(op, x, y):
        n = node("Math", operation=op, use_clamp=True)
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]

    def mix(f, x, y):
        n = node("Mix", data_type="RGBA")
        link(f, n.inputs[0])
        for i, v in ((6, x), (7, y)):
            if isinstance(v, tuple):
                n.inputs[i].default_value = (*v, 1)
            else:
                link(v, n.inputs[i])
        return n.outputs[2]
    place = node("Mapping")
    link(node("TexCoord").outputs["Object"], place.inputs[0])
    place.inputs["Scale"].default_value = (1000 / size[0], 1000 / size[1], 0)
    place.inputs["Location"].default_value = (0.5, 0.5, 0)
    image = {}
    for s in "FB":
        n = node("TexImage", extension="CLIP", interpolation="Cubic")
        n.image = bpy.data.images.load(os.path.join(folder, "face_%s.png" % s))
        n.image.colorspace_settings.name = "Non-Color"
        link(place.outputs[0], n.inputs[0])
        image[s] = n.outputs[0]
    way = node("SeparateXYZ")
    link(node("NewGeometry").outputs["True Normal"], way.inputs[0])
    up = way.outputs[2]
    split = node("SeparateColor")
    link(mix(calc("GREATER_THAN", up, 0.5), image["B"], image["F"]), split.inputs[0])
    is_open, ink, copper = split.outputs[0], split.outputs[1], split.outputs[2]
    face = calc("GREATER_THAN", calc("MULTIPLY", up, up), 0.5)
    gold = calc("MULTIPLY", calc("MULTIPLY", is_open, copper), face)
    c = mix(copper, (0.0035, 0.042, 0.015), (0.006, 0.078, 0.025))                      # the mask over laminate and over copper
    c = mix(ink, c, (0.82, 0.83, 0.81))
    c = mix(is_open, c, (0.36, 0.30, 0.16))
    c = mix(gold, c, (0.93, 0.68, 0.30))
    c = mix(face, (0.32, 0.30, 0.17), c)                                                  # the board's edge
    link(c, b.inputs["Base Color"])
    link(gold, b.inputs["Metallic"])
    rough = node("Mix")
    link(ink, rough.inputs[0])
    rough.inputs[2].default_value, rough.inputs[3].default_value = 0.30, 0.6
    link(rough.outputs[0], b.inputs["Roughness"])
    bump = node("Bump")
    bump.inputs["Distance"].default_value, bump.inputs["Strength"].default_value = 0.00004, 0.55
    link(calc("ADD", calc("MULTIPLY", copper, 0.7), calc("MULTIPLY", ink, 0.3)), bump.inputs["Height"])
    link(bump.outputs[0], b.inputs["Normal"])
    return m


def tidy_materials():
    """KiCad's exporter calls every body a metal: tell gold, tin and plastic apart by colour."""
    for m in bpy.data.materials:
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if not b:
            continue
        q = b.inputs
        r, g, bl, _ = q["Base Color"].default_value
        metal, grey = q["Metallic"].default_value, max(r, g, bl) - min(r, g, bl) < 0.08
        if metal > 0.5 and r > 0.6 and bl < 0.35 and r > bl + 0.25:
            q["Base Color"].default_value = (0.93, 0.68, 0.30, 1)
            q["Roughness"].default_value, q["Metallic"].default_value = 0.26, 1
        elif grey and r > 0.42 and metal > 0.3:
            q["Metallic"].default_value, q["Roughness"].default_value = 1, 0.32
        elif metal > 0.3:
            q["Metallic"].default_value, q["Roughness"].default_value = 0, 0.45


def build(stem, folder):
    import render_bodies as RB
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.join(folder, "parts.glb"))
    bpy.context.view_layer.update()
    tidy_materials()
    info, count, none = json.load(open(os.path.join(folder, "info.json"))), 0, set()
    for p in info["places"]:
        meshes = RB.body(p["kind"], p["value"], p["wrl"], p["lay"])
        if not meshes:
            none.add(p["kind"])
            continue
        flip = p["side"] != "F.Cu"
        M = mathutils.Matrix.Translation((p["x"] * MM, p["y"] * MM, (0 if flip else THICK) * MM)) @ mathutils.Matrix.Rotation(math.radians(p["turn"]), 4, "Z")
        if flip:
            M = M @ mathutils.Matrix.Rotation(math.pi, 4, "Y")
        for me in meshes:
            o = bpy.data.objects.new("%s_%s" % (p["ref"], me.name), me)
            o.matrix_world = M
            sc.collection.objects.link(o)
        count += 1
    slab(stem, folder)
    bpy.context.view_layer.update()
    P = [o.matrix_world @ mathutils.Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
    print("BOX", [[round(f(p[i] for p in P) / MM, 1) for i in range(3)] for f in (min, max)], "| %d parts from KiCad's files, %d drawn here" % (info["stock"], count), "| nothing for", sorted(none))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, stem + ".blend"), compress=True)
    print("BUILT", stem)


def light(up=1, scale=1.0, power=1.0):
    sc = bpy.context.scene

    def aim(o, target):
        o.rotation_euler = (mathutils.Vector([v * MM for v in target]) - o.location).to_track_quat("-Z", "Y").to_euler()

    def panel(name, at, size, watts, tint=(1, 1, 1)):
        d = bpy.data.lights.new(name, "AREA")
        d.shape, d.size, d.energy, d.color = "DISK", size * scale * MM, watts * power * scale ** 2, tint
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = [v * scale * MM for v in at]
        aim(o, (0, 0, 0))
    panel("key", (-230, 160, 380 * up), 230, 4.0, (1, 0.97, 0.92))
    panel("fill", (330, -140, 300 * up), 330, 1.5, (0.92, 0.96, 1))
    panel("back", (320, 330, 190 * up), 190, 1.5)
    panel("low", (-120, -420, 170 * up), 260, 0.8)
    w = bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"].inputs
    bg["Color"].default_value, bg["Strength"].default_value = (0.94, 0.96, 1, 1), 0.50
    return aim


def shadow_table(z):
    """The table only catches shadows: the page's own white shows through."""
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, z * MM))
    t = bpy.context.active_object
    t.is_shadow_catcher = True
    m = bpy.data.materials.new("table")
    m.use_nodes = True
    q = m.node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (0.9, 0.9, 0.9, 1), 0.7
    t.data.materials.append(m)


def cycles(quick, size, samples=48):
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.cycles.samples = 24 if quick else samples
    sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = True, 0.05 if quick else 0.02
    sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = False, 8, 12
    sc.render.film_transparent = True
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.35
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 45 if quick else 100
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"


def chain(o):
    """An object and those above it: glTF puts a part's name on any of them."""
    while o:
        yield o
        o = o.parent


def docked(tile, folder, host, host_folder, place, socket, quick):
    """A tile board in the host's Pmod socket: both boards from their own files, the tile's plug at the place the host's socket has."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(host_folder, host + ".blend"))
    sc = bpy.context.scene
    x, y, turn, gap, edge = (float(v) for v in place.split(","))
    P = [o.matrix_world @ mathutils.Vector(c) for o in bpy.data.objects if o.type == "MESH" and any(a.name.split("_")[0].split(".")[0] == socket for a in chain(o)) for c in o.bound_box]
    if not P:
        raise SystemExit("no body for " + socket)
    lo, hi = [[f(p[i] for p in P) / MM for i in range(3)] for f in (min, max)]
    print("SOCKET", socket, "body", [round(v, 2) for v in lo], [round(v, 2) for v in hi], "| its face is %.2f mm past the board's edge" % (hi[0] - edge))
    x += hi[0] - edge
    with bpy.data.libraries.load(os.path.join(folder, tile + ".blend")) as (src, dst):
        dst.objects = src.objects
    top = bpy.data.objects.new("tile board", None)
    sc.collection.objects.link(top)
    for o in dst.objects:
        sc.collection.objects.link(o)
        if o.parent is None:
            o.parent = top
    top.rotation_euler, top.location = (0, 0, math.radians(turn)), (x * MM, y * MM, 0)
    bpy.context.view_layer.update()
    aim = light(1, 1.9)
    shadow_table(-3.2)
    cycles(quick, (1800, 1050))
    c = bpy.data.cameras.new("camera")
    cam = bpy.data.objects.new("camera", c)
    sc.collection.objects.link(cam)
    sc.camera, c.clip_end, c.lens = cam, 10, 96
    cam.location = [v * MM for v in (20, -600, 640)]
    aim(cam, (gap, -36, 0))
    sc.render.filepath = os.path.join(folder, "docked%s.png" % ("_quick" if quick else ""))
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)


def shoot(stem, folder, view, quick):
    V = VIEWS[view]
    bpy.ops.wm.open_mainfile(filepath=os.path.join(folder, stem + ".blend"))
    sc = bpy.context.scene
    up = -1 if view == "bottom" else 1
    aim = light(up)
    if view == "iso":
        shadow_table(-2.6)
    cycles(quick, V["size"])
    c = bpy.data.cameras.new("camera")
    cam = bpy.data.objects.new("camera", c)
    sc.collection.objects.link(cam)
    sc.camera, c.clip_end = cam, 10
    cam.location = [v * MM for v in V["at"]]
    if "ortho" in V:
        c.type = "ORTHO"
        c.sensor_fit, c.ortho_scale = "HORIZONTAL", V["ortho"] * MM
        cam.location.x += V["shift"][0] * MM
        cam.location.y += V["shift"][1] * MM
        cam.rotation_euler = (0, 0, 0) if up > 0 else (math.pi, 0, math.pi)              # the back as it looks when the board is turned over sideways
    else:
        c.lens = V["lens"]
        aim(cam, V["target"])
    sc.render.filepath = os.path.join(folder, view + ("_quick" if quick else "") + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "build":
        build(a[1], a[2])
    elif a[0] == "docked":
        docked(*a[1:7], a[7] == "quick")
    else:
        shoot(a[1], a[2], a[3], a[4] == "quick")
