"""The bodies of the parts KiCad's library has no STEP file for, built inside Blender for the README's pictures
(scripts/render_blender.py imports this).  Dimensions are from the makers' drawings, in mm; a body stands on the board's top
face (z = 0) at its footprint's origin, x to the footprint's right and y up the page (KiCad's y, negated).

    body(kind, value) -> a list of Blender meshes, made once and shared by every part of that kind

gen_models.py's boxes stay the ones KiCad shows; a kind that is missing here falls back to those boxes.
"""
import math, os, re
import bmesh, bpy

MM = 0.001
# name: (colour, metallic, roughness, extra Principled inputs)
MATERIALS = {
    "gold": ((0.90, 0.64, 0.27), 1.0, 0.22, {}),
    "goldpin": ((0.93, 0.68, 0.30), 1.0, 0.28, {}),
    "nickel": ((0.66, 0.65, 0.62), 1.0, 0.27, {}),
    "steel": ((0.60, 0.60, 0.60), 1.0, 0.34, {}),
    "tin": ((0.72, 0.72, 0.72), 1.0, 0.36, {}),
    "black": ((0.018, 0.018, 0.020), 0.0, 0.42, {}),
    "epoxy": ((0.022, 0.022, 0.024), 0.0, 0.50, {}),
    "ferrite": ((0.045, 0.045, 0.050), 0.0, 0.55, {}),
    "ink": ((0.55, 0.55, 0.54), 0.0, 0.60, {}),
    "nylon": ((0.86, 0.86, 0.83), 0.0, 0.38, {}),
    "ptfe": ((0.88, 0.87, 0.83), 0.0, 0.45, {}),
    "ceramic": ((0.80, 0.79, 0.75), 0.0, 0.50, {}),
    "ltcc": ((0.42, 0.52, 0.60), 0.0, 0.45, {}),
    "termblue": ((0.018, 0.13, 0.42), 0.0, 0.40, {}),
    "resonator": ((0.75, 0.42, 0.05), 0.0, 0.35, {}),
    "ptc": ((0.055, 0.12, 0.055), 0.0, 0.45, {}),
    "hole": ((0.004, 0.004, 0.004), 0.0, 0.8, {}),
    "led_g": ((0.55, 0.80, 0.42), 0.0, 0.20, {}),
    "led_r": ((0.90, 0.40, 0.32), 0.0, 0.20, {}),
    "led_b": ((0.45, 0.62, 0.92), 0.0, 0.20, {}),
    "led_y": ((0.92, 0.78, 0.25), 0.0, 0.20, {}),
}


def material(name):
    m = bpy.data.materials.get("b_" + name)
    if m is None:
        c, metal, rough, extra = MATERIALS[name]
        m = bpy.data.materials.new("b_" + name)
        m.use_nodes = True
        q = m.node_tree.nodes["Principled BSDF"].inputs
        q["Base Color"].default_value = (*c, 1)
        q["Metallic"].default_value, q["Roughness"].default_value = metal, rough
        for k, v in extra.items():
            q[k].default_value = v
    return m


def paint(rgb):
    """A plain plastic of a given colour, for the fallback boxes."""
    name = "paint_%02x%02x%02x" % tuple(int(v * 255) for v in rgb)
    if name not in MATERIALS:
        MATERIALS[name] = (tuple(v ** 2.2 for v in rgb), 0.0, 0.45, {})
    return name


class Mesh:
    """One material's share of a body."""

    def __init__(self, mat):
        self.bm, self.mat = bmesh.new(), mat

    def box(self, x0, x1, y0, y1, z0, z1, bevel=0.0, seg=2):
        b = bmesh.new()
        v = [b.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            b.faces.new([v[i] for i in f])
        if bevel:
            bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=seg, affect="EDGES", profile=0.5)
        return self._take(b)

    def prism(self, pts, z0, z1, bevel=0.0):
        """A polygon (x, y) from z0 to z1."""
        b = bmesh.new()
        lo, hi = [b.verts.new((x, y, z0)) for x, y in pts], [b.verts.new((x, y, z1)) for x, y in pts]
        n = len(pts)
        b.faces.new(lo[::-1])
        b.faces.new(hi)
        for i in range(n):
            b.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
        if bevel:
            b.edges.ensure_lookup_table()
            top = [e for e in b.edges if all(abs(v.co.z - z1) < 1e-6 for v in e.verts)]
            bmesh.ops.bevel(b, geom=top, offset=bevel, segments=2, affect="EDGES", profile=0.5)
        return self._take(b)

    def lathe(self, profile, cx=0.0, cy=0.0, seg=40, axis="z"):
        """Turn a closed profile [(radius, height)] round an axis through (cx, cy); radius 0 closes on the axis."""
        b = bmesh.new()
        rings = []
        for r, h in profile:
            if r < 1e-6:
                rings.append([b.verts.new(self._ax(axis, 0, 0, h, cx, cy))])
            else:
                rings.append([b.verts.new(self._ax(axis, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), h, cx, cy)) for k in range(seg)])
        for a, c in zip(rings, rings[1:] + rings[:1]):
            if len(a) == 1 and len(c) == 1:
                continue
            for k in range(seg):
                j = (k + 1) % seg
                q = [a[0], c[j], c[k]] if len(a) == 1 else [a[k], a[j], c[0]] if len(c) == 1 else [a[k], a[j], c[j], c[k]]
                b.faces.new(q)
        return self._take(b)

    @staticmethod
    def _ax(axis, u, v, h, cx, cy):
        return (cx + u, cy + v, h) if axis == "z" else (h, cx + u, cy + v) if axis == "x" else (cx + u, h, cy + v)

    def wire(self, path, r, sides=10, square=False):
        """A round (or square) wire along a path of (x, y, z)."""
        from mathutils import Vector
        P = [Vector(p) for p in path]
        b, rings = bmesh.new(), []
        n = 4 if square else sides
        up = None
        for i, p in enumerate(P):
            t = ((P[min(i + 1, len(P) - 1)] - p).normalized() + (p - P[max(i - 1, 0)]).normalized()).normalized()
            if up is None:
                up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = t.cross(up).normalized()
            w = u.cross(t).normalized()
            up = w
            a0 = math.pi / 4 if square else 0
            k = r * (math.sqrt(2) if square else 1)
            rings.append([b.verts.new(p + u * k * math.cos(a0 + 2 * math.pi * s / n) + w * k * math.sin(a0 + 2 * math.pi * s / n)) for s in range(n)])
        for a, c in zip(rings, rings[1:]):
            for s in range(n):
                b.faces.new((a[s], a[(s + 1) % n], c[(s + 1) % n], c[s]))
        b.faces.new(rings[0][::-1])
        b.faces.new(rings[-1])
        return self._take(b)

    def _take(self, b):
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        me = bpy.data.meshes.new("t")
        b.to_mesh(me)
        b.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self

    def done(self, name):
        self.bm.transform(__import__("mathutils").Matrix.Scale(MM, 4))
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(material(self.mat))
        for p in me.polygons:
            p.use_smooth = True
        if hasattr(me, "set_sharp_from_angle"):
            me.set_sharp_from_angle(angle=math.radians(32))
        return me


class Body(dict):
    def __missing__(self, mat):
        self[mat] = Mesh(mat)
        return self[mat]

    def meshes(self, name):
        return [m.done("%s_%s" % (name, k)) for k, m in self.items()]


def arc(cx, cy, r, a0, a1, n=8):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def solder(b, x, y, r=1.0, thick=1.6):
    """The solder cone of a through-hole joint on the board's back."""
    b["tin"].lathe([(0, -thick - 0.9), (0.42 * r, -thick - 0.85), (0.55 * r, -thick - 0.45), (r, -thick - 0.02), (0, -thick - 0.02)], x, y, seg=20)


# ---------------------------------------------------------------------------------------------------- the bodies --
def sma():
    """BWSMA-KE-Z001 (Bat Wireless' drawing, July 2025): a 6.5 mm square flange 1.5 mm thick, 8 mm of barrel with a 1/4-36
    thread, so 9.5 mm above the board; four 0.9 mm square legs and a 0.9 mm pin, 4 mm long."""
    b = Body()
    b["gold"].box(-3.25, 3.25, -3.25, 3.25, 0, 1.5, 0.12)
    ro, rr = 3.10, 2.74                                       # crest and root of the 1/4-36 thread
    P = [(0, 1.4), (2.62, 1.4), (2.62, 3.9), (rr, 4.05)]
    z, pitch = 4.05, 25.4 / 36
    while z + pitch < 8.75:
        P += [(ro, z + 0.42 * pitch), (ro, z + 0.58 * pitch), (rr, z + pitch)]
        z += pitch
    P += [(rr, 8.8), (2.80, 8.85), (2.80, 9.42), (2.72, 9.5), (2.34, 9.5), (2.30, 9.46), (2.30, 7.6), (0, 7.6)]
    b["gold"].lathe(P, seg=48)
    b["ptfe"].lathe([(0, 7.55), (2.29, 7.55), (2.29, 7.66), (0.66, 7.66), (0.66, 7.6), (0, 7.6)], seg=40)
    b["goldpin"].lathe([(0, 7.0), (0.63, 7.0), (0.63, 9.05), (0.56, 9.12), (0.47, 9.12), (0.47, 7.4), (0, 7.4)], seg=24)
    b["hole"].lathe([(0, 7.40), (0.46, 7.40), (0.46, 7.44), (0, 7.44)], seg=20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b["gold"].box(sx * 2.55 - 0.45, sx * 2.55 + 0.45, sy * 2.55 - 0.45, sy * 2.55 + 0.45, -4.0, 0.1, 0.05)
            solder(b, sx * 2.55, sy * 2.55, 1.1)
    b["goldpin"].lathe([(0, -4.0), (0.38, -4.0), (0.45, -3.9), (0.45, 0.1), (0, 0.1)], seg=16)
    solder(b, 0, 0, 1.0)
    return b


def slide():
    """MSK12C02 (Shouhan's drawing, 2024): 6.6 x 2.8 x 1.4 mm, a nickel cover over black, tabs to 8.0 mm; three pins on one
    side and a white knob 1.3 mm wide that stands 1.45 mm out of the other and travels 1.6 mm."""
    b = Body()
    b["black"].box(-3.2, 3.2, -1.3, 1.3, 0.05, 1.25, 0.05)
    b["nickel"].box(-3.3, 3.3, -1.4, 1.4, 1.2, 1.4, 0.08)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 3.3, sx * 3.12))
        b["nickel"].box(x0, x1, -1.4, 1.4, 0.35, 1.3, 0.05)
        for y in (-1.1, 1.1):
            x0, x1 = sorted((sx * 3.15, sx * 4.0))
            b["nickel"].box(x0, x1, y - 0.24, y + 0.24, 0.0, 0.16, 0.05)
            x0, x1 = sorted((sx * 3.3, sx * 3.14))
            b["nickel"].box(x0, x1, y - 0.24, y + 0.24, 0.0, 0.6, 0.02)
    b["nickel"].box(-2.0, 2.0, -1.41, -1.30, 1.02, 1.32)
    b["nylon"].box(-0.8 - 0.65, -0.8 + 0.65, -2.85, -1.1, 0.16, 1.12, 0.12)
    b["hole"].box(-1.7, 1.7, -1.315, -1.2, 0.12, 1.1)
    for x in (-2.25, 0.75, 2.25):
        b["tin"].box(x - 0.2, x + 0.2, 1.25, 2.4, 0.0, 0.15, 0.03)
    return b


def loop():
    """RH-5019 (Keystone 5019's drawing): a stamped strip 2.0 mm wide bent into a low bridge 3.8 mm long, 1.9 mm high."""
    b = Body()
    path = [(-1.9, 0.13), (-1.25, 0.13)] + [(x, z) for x, z in arc(-1.25, 0.43, 0.30, -90, -20, 5)]
    path += [(-0.72, 1.25)] + arc(-0.42, 1.36, 0.34, 160, 90, 5)
    path += [(-x, z) for x, z in path[::-1]]
    t, w = 0.13, 1.0
    left, right = [], []
    for i, (x, z) in enumerate(path):
        x0, z0 = path[max(i - 1, 0)]
        x1, z1 = path[min(i + 1, len(path) - 1)]
        d = math.hypot(x1 - x0, z1 - z0) or 1
        nx, nz = -(z1 - z0) / d, (x1 - x0) / d
        left.append((x + nx * t, z + nz * t))
        right.append((x - nx * t, z - nz * t))
    m = b["tin"]
    for i in range(len(path) - 1):
        q = [left[i], left[i + 1], right[i + 1], right[i]]
        bm = bmesh.new()
        lo, hi = [bm.verts.new((x, -w, z)) for x, z in q], [bm.verts.new((x, w, z)) for x, z in q]
        bm.faces.new(lo)
        bm.faces.new(hi[::-1])
        for k in range(4):
            bm.faces.new((lo[k], hi[k], hi[(k + 1) % 4], lo[(k + 1) % 4]))
        m._take(bm)
    return b


def led(value):
    """An 0805 LED: a white base, end terminals, a tinted lens; the cathode's end is marked green underneath."""
    v = value.lower()
    tint = "led_b" if "blue" in v else "led_y" if "yellow" in v or v in ("+15v", "+8v") else "led_r" if "red" in v or v.startswith("-") or "lock" in v else "led_g"
    b = Body()
    b["nylon"].box(-0.98, 0.98, -0.62, 0.62, 0, 0.32, 0.02)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 1.0, sx * 0.68))
        b["goldpin"].box(x0, x1, -0.625, 0.625, 0, 0.35, 0.02)
    b[tint].box(-0.62, 0.62, -0.60, 0.60, 0.3, 0.80, 0.12)
    return b


def dip(n):
    """DSHP0nTS half-pitch slide DIP (KingTek): 5.4 mm across the rows, 1.27 n + 1.6 mm along them, 2.5 mm high."""
    b = Body()
    hw = n * 0.635 + 0.8
    b["black"].box(-hw, hw, -2.7, 2.7, 0.15, 2.45, 0.08)
    for k in range(n):
        x = (k - (n - 1) / 2.0) * 1.27
        b["hole"].box(x - 0.36, x + 0.36, -1.15, 1.15, 2.40, 2.465)
        b["nylon"].box(x - 0.32, x + 0.32, -1.05, -0.02, 2.35, 2.78, 0.05)
        for s in (-1, 1):
            b["tin"].box(x - 0.2, x + 0.2, min(s * 2.65, s * 2.95), max(s * 2.65, s * 2.95), 0.05, 1.0, 0.02)
            b["tin"].box(x - 0.2, x + 0.2, min(s * 2.85, s * 4.3), max(s * 2.85, s * 4.3), 0.0, 0.16, 0.03)
    # ON: a mark at the end it is printed on
    b["ink"].box(-hw + 0.25, -hw + 0.85, 1.75, 1.95, 2.44, 2.462)
    b["ink"].box(-hw + 0.45, -hw + 0.65, 1.45, 2.25, 2.44, 2.462)
    return b


def terminal(n):
    """KF301-5.0-nP (KEFA): 5.0 mm a way, 7.7 mm deep, 10 mm high; the wires enter from the footprint's top (y +3.7)."""
    b = Body()
    w = (n * 5.0 + 0.4) / 2
    m = b["termblue"]
    for i in range(n):
        x = (i - (n - 1) / 2.0) * 5.0
        e0, e1 = (-w if i == 0 else x - 2.5), (w if i == n - 1 else x + 2.5)
        m.box(e0, x - 1.75, -4.0, 3.7, 0, 9.2, 0.1)                       # the walls and the floor round the wire's opening
        m.box(x + 1.75, e1, -4.0, 3.7, 0, 9.2, 0.1)
        m.box(e0 + 0.05, e1 - 0.05, -3.98, 2.4, 0, 9.2)
        m.box(e0 + 0.05, e1 - 0.05, -3.98, 3.68, 0, 1.9)
        m.box(e0 + 0.05, e1 - 0.05, -3.98, 3.68, 6.4, 9.2)
        m.box(e0, e1, -3.4, 2.2, 9.1, 10.0, 0.35)
        b["steel"].box(x - 1.65, x + 1.65, 1.6, 2.9, 2.2, 6.2, 0.1)
        b["hole"].box(x - 1.15, x + 1.15, 2.85, 2.92, 2.8, 4.9)
        b["hole"].lathe([(0, 9.96), (2.0, 9.96), (2.0, 10.01), (0, 10.01)], x, -0.55, seg=36)
        b["steel"].lathe([(0, 9.7), (1.78, 9.7), (1.78, 10.05), (1.55, 10.2), (0, 10.2)], x, -0.55, seg=36)
        b["hole"].box(x - 1.5, x + 1.5, -0.55 - 0.23, -0.55 + 0.23, 10.12, 10.206)
        b["tin"].box(x - 0.45, x + 0.45, -0.4, 0.4, -3.4, 0.1, 0.05)
        solder(b, x, 0, 1.1)
    return b


def plug():
    """PZ254R-12-12P (XFCN): 2 x 6 right-angle pins, 0.64 mm square, the usual 2.54 mm header: the block 15.24 x 2.54 mm and
    5.08 mm high, 1.5 mm past the nearer row of holes, and 6 mm of pin past it (to 11.31 mm from the middle, where JLCPCB's
    drawing ends too).  The rows: pads at y -1.27 (odd, the lower row of pins) and +1.27 (even, the upper row)."""
    b = Body()
    b["black"].box(-7.62, 7.62, -5.31, -2.77, 0.0, 5.08, 0.12)
    for k in range(6):
        x = -6.35 + k * 2.54
        for y, z in ((-1.27, 1.27), (1.27, 3.81)):
            path = [(x, y, -3.1), (x, y, z - 0.6)] + [(x, y - 0.6 + 0.6 * math.cos(a), z - 0.6 + 0.6 * math.sin(a)) for a in (math.radians(18 * j) for j in range(1, 5))]
            path += [(x, y - 0.6, z), (x, -11.0, z)]
            b["goldpin"].wire(path, 0.32, square=True)
            b["goldpin"].box(x - 0.22, x + 0.22, -11.31, -10.95, z - 0.22, z + 0.22, 0.1)
            solder(b, x, y, 0.9)
    return b


def usb_c():
    """HRO TYPE-C-31-M-12: a shell 8.94 x 7.3 x 3.26 mm, its mouth toward the footprint's bottom (y -3.65)."""
    b = Body()

    def racetrack(w, h, zc, n=10):
        r = h / 2
        return [(w / 2 - r + r * math.cos(a), zc + r * math.sin(a)) for a in (math.radians(-90 + 180 * k / n) for k in range(n + 1))] + \
               [(-(w / 2 - r) - r * math.cos(a), zc - r * math.sin(a)) for a in (math.radians(-90 + 180 * k / n) for k in range(n + 1))]
    outer, inner, zc, y0, y1 = racetrack(8.94, 3.16, 1.63), racetrack(8.34, 2.56, 1.63), 1.63, -3.65, 3.65
    bm = bmesh.new()
    O0, I0 = [bm.verts.new((x, y0, z)) for x, z in outer], [bm.verts.new((x, y0, z)) for x, z in inner]
    O1, I1 = [bm.verts.new((x, y1, z)) for x, z in outer], [bm.verts.new((x, y1 - 1.2, z)) for x, z in inner]
    n = len(outer)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((O0[k], O0[j], I0[j], I0[k]))
        bm.faces.new((O0[k], O1[k], O1[j], O0[j]))
        bm.faces.new((I0[k], I0[j], I1[j], I1[k]))
    bm.faces.new(O1)
    bm.faces.new(I1)
    b["steel"]._take(bm)
    b["black"].box(-3.35, 3.35, -2.9, 2.4, zc - 0.36, zc + 0.36, 0.12)
    for k in range(8):
        x = (k - 3.5) * 0.65
        b["goldpin"].box(x - 0.13, x + 0.13, -2.7, 0.5, zc - 0.375, zc + 0.375)
    for sx in (-1, 1):
        for y in (-3.1 + 0.6, 1.05 + 0.6):
            b["steel"].box(min(sx * 4.2, sx * 4.47), max(sx * 4.2, sx * 4.47), y - 0.5, y + 0.5, -1.2, 1.2)
    return b


def barrel():
    """DC-005-5A-2.0 (XKB): 14 x 9 x 11 mm, a 5.5 / 2.1 mm jack, the plug's face at x -10.6."""
    b = Body()
    b["black"].box(-10.6, -7.4, -2.15, 6.85, 0, 11.0, 0.3)
    b["black"].box(-7.5, 3.4, -2.15, 6.85, 0, 6.4, 0.2)
    b["black"].lathe([(0, -7.5), (4.4, -7.5), (4.4, 3.2), (4.2, 3.4), (0, 3.4)], 2.35, 6.5, seg=48, axis="x")
    b["hole"].lathe([(0, -10.62), (3.15, -10.62), (3.15, -10.4), (0, -10.4)], 2.35, 6.5, seg=48, axis="x")
    b["nickel"].lathe([(3.1, -10.64), (3.4, -10.64), (3.4, -10.5), (3.1, -10.5)], 2.35, 6.5, seg=48, axis="x")
    b["nickel"].lathe([(0, -10.75), (0.7, -10.75), (1.0, -10.5), (1.0, -10.3), (0, -10.3)], 2.35, 6.5, seg=28, axis="x")
    for x, y in ((3.0, 2.35), (-3.0, 2.35)):
        b["tin"].box(x - 0.2, x + 0.2, y - 1.3, y + 1.3, -3.2, 0.2)
        solder(b, x, y, 1.4)
    b["tin"].box(-1.3, 1.3, -2.55, -2.15, -3.2, 0.2)
    solder(b, 0, -2.35, 1.4)
    return b


def crystal():
    """HC-49S SMD: a rounded steel can 10.5 x 4.0 mm on a black base, 4.2 mm high."""
    b = Body()

    def pill(w, h, n=14):
        r = h / 2
        return arc(w / 2 - r, 0, r, -90, 90, n) + arc(-(w / 2 - r), 0, r, 90, 270, n)
    b["black"].box(-5.7, 5.7, -2.35, 2.35, 0.1, 0.9, 0.08)
    b["nickel"].prism(pill(11.0, 4.5), 0.85, 1.25)
    b["nickel"].prism(pill(10.2, 3.7), 1.2, 4.1, bevel=0.4)
    for s in (-1, 1):
        b["tin"].box(min(s * 5.0, s * 6.3), max(s * 5.0, s * 6.3), -0.3, 0.3, 0, 0.2, 0.03)
    return b


def resonator():
    """A 455 kHz ceramic resonator, 7.0 x 3.5 x 9 mm with its two legs (KCR455E)."""
    b = Body()
    b["resonator"].box(-3.7, 3.7, -1.75, 1.75, 0.3, 8.6, 0.4)
    for s in (-1, 1):
        b["tin"].box(s * 2.5 - 0.28, s * 2.5 + 0.28, -0.15, 0.15, -3.0, 0.5)
        solder(b, s * 2.5, 0, 0.8)
    return b


def ceramic_case(w, d, h, pads, body="ceramic", gold="goldpin"):
    """A Mini-Circuits or LTCC case: a ceramic block with metal down its sides at the pads."""
    def make():
        b = Body()
        b[body].box(-w / 2, w / 2, -d / 2, d / 2, 0.02, h, 0.04)
        for x, y, pw, ph in pads:
            x0, x1 = max(-w / 2 - 0.03, x - pw / 2), min(w / 2 + 0.03, x + pw / 2)
            y0, y1 = max(-d / 2 - 0.03, y - ph / 2), min(d / 2 + 0.03, y + ph / 2)
            b[gold].box(x0, x1, y0, y1, 0.0, h * 0.99 if h < 1.3 else min(1.2, h * 0.45))
        b["ink"].lathe([(0, h - 0.01), (min(w, d) * 0.07, h - 0.01), (min(w, d) * 0.07, h + 0.005), (0, h + 0.005)], -w / 2 + 0.17 * w, -d / 2 + 0.2 * d, seg=20)
        return b
    return make


def transformer_case(w, d, h, xs, leg):
    """An open Mini-Circuits case: a ceramic or plastic top on a base with gull-wing leads."""
    def make():
        b = Body()
        b["black"].box(-w / 2, w / 2, -d / 2, d / 2, 0.15, h * 0.35, 0.08)
        b["nylon"].box(-w / 2 + 0.1, w / 2 - 0.1, -d / 2 + 0.1, d / 2 - 0.1, h * 0.33, h, 0.15)
        for x in xs:
            for s in (-1, 1):
                b["tin"].box(x - 0.25, x + 0.25, min(s * (d / 2 - 0.1), s * leg), max(s * (d / 2 - 0.1), s * leg), 0, 0.2, 0.03)
                b["tin"].box(x - 0.25, x + 0.25, min(s * d / 2, s * (d / 2 + 0.18)), max(s * d / 2, s * (d / 2 + 0.18)), 0, h * 0.3, 0.03)
        b["ink"].lathe([(0, h - 0.01), (0.3, h - 0.01), (0.3, h + 0.006), (0, h + 0.006)], -w / 2 + 0.9, -d / 2 + 0.8, seg=20)
        return b
    return make


def quad(w, d, h, nx, ny, pitch):
    """A leadless chip: black epoxy, tin at its edges, a dot at pin 1 (top left, KiCad's way)."""
    def make():
        b = Body()
        b["epoxy"].box(-w / 2, w / 2, -d / 2, d / 2, 0.02, h, 0.02)
        for k in range(nx):
            x = (k - (nx - 1) / 2) * pitch
            for s in (-1, 1):
                b["tin"].box(x - 0.11, x + 0.11, min(s * d / 2, s * (d / 2 - 0.3)) - 0.01, max(s * d / 2, s * (d / 2 - 0.3)) + 0.01, 0.0, 0.2)
        for k in range(ny):
            y = (k - (ny - 1) / 2) * pitch
            for s in (-1, 1):
                b["tin"].box(min(s * w / 2, s * (w / 2 - 0.3)) - 0.01, max(s * w / 2, s * (w / 2 - 0.3)) + 0.01, y - 0.11, y + 0.11, 0.0, 0.2)
        r = min(w, d) * 0.07
        b["ink"].lathe([(0, h - 0.01), (r, h - 0.01), (r, h + 0.004), (0, h + 0.004)], -w / 2 + 3 * r, d / 2 - 3 * r, seg=20)
        return b
    return make


def so8():
    """An SO-8 (the PowerPAD kind looks the same from above): the body, eight bent leads, a dot at pin 1 (top left)."""
    b = Body()
    b["epoxy"].box(-1.95, 1.95, -2.45, 2.45, 0.1, 1.55, 0.06)
    for k in range(4):
        y = 1.905 - 1.27 * k
        for s in (-1, 1):
            b["tin"].box(min(s * 1.9, s * 2.4), max(s * 1.9, s * 2.4), y - 0.21, y + 0.21, 0.72, 0.92, 0.03)
            b["tin"].box(min(s * 2.25, s * 2.45), max(s * 2.25, s * 2.45), y - 0.21, y + 0.21, 0.02, 0.92, 0.04)
            b["tin"].box(min(s * 2.25, s * 3.05), max(s * 2.25, s * 3.05), y - 0.21, y + 0.21, 0.02, 0.22, 0.03)
    b["ink"].lathe([(0, 1.545), (0.22, 1.545), (0.22, 1.556), (0, 1.556)], -1.4, 1.9, seg=20)
    return b


def power_coil(w, h):
    """A shielded power inductor: a ferrite drum in a square, notched ferrite frame."""
    def make():
        b = Body()
        c, q = w / 2, w / 2 * 0.72
        b["ferrite"].prism([(c, -q), (c, q), (q, c), (-q, c), (-c, q), (-c, -q), (-q, -c), (q, -c)], 0.12, h, bevel=0.12)
        r = w * 0.36
        b["black"].lathe([(r, h - 0.02), (r + 0.12, h - 0.02), (r + 0.12, h + 0.006), (r, h + 0.006)], seg=40)
        for s in (-1, 1):
            b["tin"].box(min(s * c, s * c * 0.45), max(s * c, s * c * 0.45), -q * 0.95, q * 0.95, 0, 0.16)
        return b
    return make


def fuse():
    """An 1812 PTC, 4.5 x 3.2 x 1.0 mm."""
    b = Body()
    b["ptc"].box(-2.1, 2.1, -1.6, 1.6, 0.05, 0.95, 0.04)
    for s in (-1, 1):
        b["tin"].box(min(s * 2.27, s * 1.75), max(s * 2.27, s * 1.75), -1.62, 1.62, 0, 1.0, 0.05)
    return b


P_1206 = [(-1.5, 0, 0.5, 1.6), (1.5, 0, 0.5, 1.6), (0, 0.75, 0.6, 0.35), (0, -0.75, 0.6, 0.35)]
KINDS = {
    "SMA_Vertical": sma, "SW_MSK12C02": slide, "TestLoop_RH-5019": loop, "PinHeader_2x06_RightAngle": plug,
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12": usb_c, "BarrelJack_DC005": barrel, "Crystal_HC49S_SMD": crystal, "Resonator_KCR455": resonator,
    "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm": so8,
    "Fuse_1812_4532Metric": fuse, "L_4x4": power_coil(4.0, 2.8), "L_6x6": power_coil(6.0, 4.5),
    "MiniCircuits_AT224": transformer_case(3.81, 3.0, 3.8, (-1.27, 0, 1.27), 2.2),
    "MiniCircuits_CD542": transformer_case(7.87, 5.0, 2.84, (-2.54, 0, 2.54), 3.6),
    "MiniCircuits_DB714": transformer_case(3.81, 3.3, 4.06, (-1.27, 0, 1.27), 2.2),
    "Filter_1206": ceramic_case(3.2, 1.6, 0.94, P_1206, gold="tin"),
    "Filter_2012": ceramic_case(2.0, 1.25, 0.9, [(0, 0.55, 1.2, 0.3), (0, -0.55, 1.2, 0.3), (0.95, 0, 0.25, 0.4), (-0.95, 0, 0.25, 0.4)], body="ltcc", gold="tin"),
    "Filter_2520": ceramic_case(2.5, 2.0, 0.9, [(0, 0.95, 2.1, 0.2), (0, -0.95, 2.1, 0.2), (1.2, 0, 0.2, 0.6), (-1.2, 0, 0.2, 0.6)], body="ltcc", gold="tin"),
    "Filter_1411": ceramic_case(1.4, 1.1, 0.5, [], body="nickel"), "Filter_1109": ceramic_case(1.1, 0.9, 0.45, [], body="nickel"),
    "Coupler_1608": ceramic_case(1.6, 0.8, 0.6, [(x, s * 0.35, 0.25, 0.2) for x in (-0.5, 0, 0.5) for s in (-1, 1)], body="ltcc", gold="tin"),
    "LFCSP-8_2x3": quad(3.0, 2.0, 0.8, 4, 0, 0.5), "DFN-6_1.5x1.5": quad(1.5, 1.5, 0.45, 3, 0, 0.5), "UDFN-6_1.5x1.0": quad(1.5, 1.0, 0.55, 3, 0, 0.5),
    "DFN-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm": quad(2.0, 2.0, 0.75, 0, 4, 0.5),
    "Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm": quad(2.0, 2.0, 0.75, 0, 4, 0.5),
    "QFN-24-1EP_4x4mm_P0.5mm_EP2.5x2.5mm": quad(4.0, 4.0, 0.85, 6, 6, 0.5), "QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm": quad(5.0, 5.0, 0.9, 8, 8, 0.5),
}


def boxes(path):
    """gen_models.py's own stand-in: its boxes, with their colours, their edges broken."""
    b = Body()
    for m in re.finditer(r"translation (\S+) (\S+) (\S+) children.*?diffuseColor (\S+) (\S+) (\S+).*?Box \{ size (\S+) (\S+) (\S+)", open(path).read(), re.S):
        x, y, z, r, g, bl, sx, sy, sz = (float(v) for v in m.groups())
        b[paint((r, g, bl))].box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z - sz / 2, z + sz / 2, 0.03)
    return b


def vrml(path, scale, turn, shift):
    """Another board's VRML model (indexed faces with one colour a shape, as EasyEDA's converted files are), laid as KiCad lays it."""
    from mathutils import Matrix
    text, b = open(path, errors="replace").read(), Body()
    M = Matrix.Translation(shift)
    for a, ax in zip((turn[2], turn[1], turn[0]), "ZYX"):
        M = M @ Matrix.Rotation(-math.radians(a), 4, ax)
    M = M @ Matrix.Diagonal((2.54 * scale[0], 2.54 * scale[1], 2.54 * scale[2], 1))
    colours = {}
    for shape in re.split(r"\bShape\s*\{", text)[1:]:
        c = re.search(r"diffuseColor\s+(\S+)\s+(\S+)\s+(\S+)", shape)
        name = re.search(r"material\s+(?:DEF\s+(\S+)|USE\s+(\S+))", shape)
        if c:
            rgb = tuple(float(v.rstrip(",")) for v in c.groups())
            if name and name.group(1):
                colours[name.group(1)] = rgb
        else:
            rgb = colours.get(name.group(2) if name else "", (0.5, 0.5, 0.5))
        pt, ix = re.search(r"point\s*\[(.*?)\]", shape, re.S), re.search(r"coordIndex\s*\[(.*?)\]", shape, re.S)
        if not pt or not ix:                                    # a Box or a Cylinder: this reader would leave it out without a word
            raise ValueError("%s has a shape that is not a face set: draw the part in KINDS" % path)
        v = [float(x) for x in re.findall(r"-?[\d.]+(?:[eE][-+]?\d+)?", pt.group(1))]
        r, g, bl = rgb
        mat = "goldpin" if r > 0.55 and bl < 0.45 and r > bl + 0.2 and g > 0.45 else "steel" if min(rgb) > 0.45 and max(rgb) - min(rgb) < 0.1 and max(rgb) < 0.86 else paint(rgb)
        bm = bmesh.new()
        V = [bm.verts.new(M @ __import__("mathutils").Vector(v[i:i + 3])) for i in range(0, len(v) - 2, 3)]
        face = []
        for k in re.findall(r"-?\d+", ix.group(1)):
            if k == "-1":
                if len(set(face)) > 2:
                    try:
                        bm.faces.new([V[i] for i in face])
                    except ValueError:
                        pass                                    # the same face twice
                face = []
            else:
                face.append(int(k))
        b[mat]._take(bm)
    return b


_made = {}


def body(kind, value="", wrl=None, lay=None):
    """The meshes of one kind of part (by its stand-in's file name), or None if nothing is known about it.
    `lay`: KiCad's scale, turn and shift of the model, for a file this module did not draw itself."""
    key = (kind, value if kind.startswith("LED") else "", str(lay) if lay else "")
    if key not in _made:
        m = re.match(r"SW_DIP_x(\d+)", kind) or re.match(r"TerminalBlock_KF301_1x(\d+)", kind)
        if kind in KINDS:
            b = KINDS[kind]()
        elif m:
            b = (dip if kind.startswith("SW") else terminal)(int(m.group(1)))
        elif kind == "LED_0805":
            b = led(value)
        elif wrl and os.path.exists(wrl) and "IndexedFaceSet" in open(wrl, errors="replace").read():
            b = vrml(wrl, *lay)
        else:
            b = boxes(wrl) if wrl and os.path.exists(wrl) else None
            print("PLAIN", kind)
        _made[key] = b.meshes(kind) if b else None
    return _made[key]
