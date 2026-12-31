#!/usr/bin/env python3
"""The boards as they will look, ray-traced: docs/images/<board>-render-*.jpg, and each tile's picture for the handbooks.

    python3 scripts/render_boards.py                        every board whose files changed since its pictures were made
    python3 scripts/render_boards.py --force amod_a         these boards whether or not they changed
    python3 scripts/render_boards.py --quick --view iso amod_a     small and coarse, into build/render/, to look at while changing something
    python3 scripts/render_boards.py --check                say which pictures are older than their board (exit 1 if any)

1. KiCad: a copy of the board keeps the parts that have a STEP file in KiCad's library and is exported as glTF; the places of the
   others (the SMA jacks, switches, terminals, the Pmod plug ...) are written down, and scripts/render_bodies.py draws them from
   the makers' drawings.  The copper, mask and lettering of each face are plotted into one picture.  hardware/ is not touched.
2. Blender (4.2 or later, Cycles on the CPU) builds build/render/<board>/<board>.blend and renders the views.
3. Intel's Open Image Denoise takes the grain out, and the picture is laid on white.

docs/images/renders.json keeps the hash of the board file behind each picture, so that --check can tell a stale one.
Needs KiCad 10, Blender, poppler (pdftoppm), and a virtual environment for the denoiser, made by hand once:
    python3 -m venv build/render/venv && build/render/venv/bin/pip install oidn numpy pillow
"""
import argparse, hashlib, json, math, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import kienv                                                                                   # noqa: E402

WORK, OUT = os.path.join(ROOT, "build", "render"), os.path.join(ROOT, "docs", "images")
VENV = os.path.join(WORK, "venv", "bin", "python")
STAMPS = os.path.join(OUT, "renders.json")
BOARDS = ["amod_p", "amod_n", "amod_a", "amod_c", "amod_m", "amod_b", "rf_mod", "phmod", "iq_mod"]
VIEWS = ("iso", "top", "bottom")
SIZE, DOTS = 100.0, 42                                                                          # mm; dots a mm in the faces' pictures
WIDTH = {"iso": 1500, "top": 1600, "bottom": 1600}                                              # px in docs/images
TOP_SIZE = (1908, 2016)                                                                         # render_blender's top view, px
TOP_MM, TOP_DOWN = 106.0, 3.5                                                                   # what render_blender's top view sees: its width, and how far its middle is below the board's
TILE_MARGIN, TILE_SCALE = 0.9, 15.0                                                             # as scripts/tile_thumbs.py had: mm round each tile, px a mm

INSIDE = r"""
import json, os, sys, pcbnew
src, folder, stock, hw = sys.argv[1:5]
b = pcbnew.LoadBoard(src)
mm = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox(); cx, cy = mm(bb.GetCenter().x), mm(bb.GetCenter().y)
places, holes, kept, bare = [], [], 0, []
for f in b.GetFootprints():
    o, ref = f.GetPosition(), f.GetReference()
    x, y = mm(o.x) - cx, cy - mm(o.y)
    for p in f.Pads():
        d = p.GetDrillSize()
        if d.x >= pcbnew.FromMM(0.6):
            q = p.GetPosition()
            holes.append((mm(q.x) - cx, cy - mm(q.y), mm(d.x), mm(d.y), p.GetOrientationDegrees()))
    old = list(f.Models()); f.Models().clear()
    for m in old:
        path = m.m_Filename.replace("${KICAD10_3DMODEL_DIR}", stock).replace("${KIPRJMOD}", hw)
        step = os.path.splitext(path)[0] + ".step"
        if os.path.exists(step):
            m.m_Filename = step; f.Models().append(m); kept += 1
        else:
            places.append(dict(ref=ref, kind=os.path.splitext(os.path.basename(path))[0], value=f.GetValue(), wrl=path, x=x, y=y, turn=f.GetOrientationDegrees(), side=b.GetLayerName(f.GetLayer()),
                               lay=[[getattr(v, k) for k in "xyz"] for v in (m.m_Scale, m.m_Rotation, m.m_Offset)]))
    if not old:
        bare.append(ref)
b.Save(os.path.join(folder, "render.kicad_pcb"))
arcs = [mm(d.GetRadius()) for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_ARC]
size = [round(mm(v) * 10) / 10 for v in (bb.GetWidth(), bb.GetHeight())]
json.dump(dict(places=places, holes=holes, stock=kept, bare=bare, centre=(cx, cy), size=size, corner=max(arcs or [0.01])), open(os.path.join(folder, "info.json"), "w"))
print("DONE")
"""
JOIN = """
import sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
w = sys.argv[1]
Image.merge("RGB", [ImageOps.invert(Image.open("%s/%s.png" % (w, n)).convert("L")) for n in sys.argv[3:6]]).save(sys.argv[2], compress_level=1)
"""
FINISH = """
import sys, json, numpy as np
from PIL import Image
import oidn
src, out, width, tiles = sys.argv[1], sys.argv[2], int(sys.argv[3]), json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
a = np.asarray(Image.open(src).convert("RGBA"), dtype=np.float32) / 255
rgb = np.ascontiguousarray(a[..., :3] * a[..., 3:] + (1 - a[..., 3:])); clean = np.zeros_like(rgb)
d = oidn.NewDevice(); oidn.CommitDevice(d); f = oidn.NewFilter(d, "RT")
oidn.SetSharedFilterImage(f, "color", rgb, oidn.FORMAT_FLOAT3, rgb.shape[1], rgb.shape[0])
oidn.SetSharedFilterImage(f, "output", clean, oidn.FORMAT_FLOAT3, rgb.shape[1], rgb.shape[0])
oidn.CommitFilter(f); oidn.ExecuteFilter(f)
h, w = clean.shape[:2]                                    # the shadow fades out before the picture's edge, so that it stands on the page
ramp = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (0.07 * n), 0, 1)
k = np.minimum.outer(ramp(h), ramp(w)); k = (k * k * (3 - 2 * k))[..., None]
k = np.where(a[..., 3:] > 0.97, 1, k)
clean = 1 - (1 - clean) * k
im = Image.fromarray((np.clip(clean, 0, 1) * 255 + 0.5).astype("uint8"))
JPEG = dict(quality=88, optimize=True, progressive=True)
for t in tiles or []:
    im.crop(t["box"]).resize(t["size"], Image.LANCZOS).save(t["path"], **JPEG)
if width and im.width > width:
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
im.save(out, **(JPEG if out.endswith("jpg") else {}))
"""


def run(cmd, why, **k):
    r = subprocess.run(["nice"] + cmd, text=True, capture_output=True, **k)
    if r.returncode:
        raise SystemExit("%s: %s" % (why, (r.stdout + r.stderr)[-1200:]))
    return r.stdout


HOST = "ECP5-2ADC-2DAC"                                                                         # the host board of the plugged-in picture: its repository, beside this one


def pcb_of(stem):
    return os.path.join(ROOT, "..", HOST, HOST + ".kicad_pcb") if stem == HOST else os.path.join(ROOT, "hardware", stem + ".kicad_pcb")


def digest(stem):
    """The board file without its identifiers and the points of its poured copper (KiCad fills the same board a little differently every time)."""
    text = re.sub(r"\n(\t+)\(filled_polygon\n.*?\n\1\)", "", open(pcb_of(stem)).read(), flags=re.S)
    return hashlib.sha256(re.sub(r'\(uuid "[^"]*"\)', "", text).encode()).hexdigest()[:16]


def kicad():
    r = kienv.runner()
    return [r, "kicad-cli"] if r else ["kicad-cli"]


def prepare(stem):
    """KiCad's part: the glTF file, the places, and the two faces."""
    folder = os.path.join(WORK, stem)
    tmp = os.path.join(folder, "tmp")
    os.makedirs(tmp, exist_ok=True)
    env = dict(os.environ, TMPDIR=tmp)
    stock = os.path.join(kienv.share_dir(), "3dmodels")
    out = run([kienv.runner(), "python3.11", "-c", INSIDE, pcb_of(stem), folder, stock, os.path.dirname(pcb_of(stem))], stem + ", KiCad's Python", env=env)
    if "DONE" not in out:
        raise SystemExit("%s: KiCad's Python stopped early" % stem)
    info = json.load(open(os.path.join(folder, "info.json")))
    (cx, cy), (w, h) = info["centre"], info["size"]

    def glb():
        run(kicad() + ["pcb", "export", "glb", "--force", "--no-dnp", "--no-board-body", "--user-origin", "%gx%gmm" % (cx, cy), "-o", os.path.join(folder, "parts.glb"),
                       os.path.join(folder, "render.kicad_pcb")], stem + ", glTF", env=env)

    def face(side):
        names = ["%s.%s" % (side, n) for n in ("Mask", "Silkscreen", "Cu")]
        for n in names:
            pdf = os.path.join(folder, n + ".pdf")
            run(kicad() + ["pcb", "export", "pdf", "--mode-single", "--black-and-white", "--drill-shape-opt", "0", "--subtract-soldermask", "-l", n, "-o", pdf, pcb_of(stem)], "%s, %s" % (stem, n), env=env)
            run(["pdftoppm", "-r", "%g" % (DOTS * 25.4), "-x", str(int((cx - w / 2) * DOTS)), "-y", str(int((cy - h / 2) * DOTS)), "-W", str(int(w * DOTS)), "-H", str(int(h * DOTS)),
                 "-gray", "-png", "-singlefile", pdf, pdf[:-4]], "%s, %s" % (stem, n))
        run([VENV, "-c", JOIN, folder, os.path.join(folder, "face_%s.png" % side[0])] + names, stem + ", face")
        for n in names:
            os.remove(os.path.join(folder, n + ".pdf"))
            os.remove(os.path.join(folder, n + ".png"))
    with ThreadPoolExecutor(3) as pool:
        for j in [pool.submit(glb), pool.submit(face, "F"), pool.submit(face, "B")]:
            j.result()


def blender(*args, threads=8):
    return run(["blender", "-b", "-t", str(threads), "--factory-startup", "-P", os.path.join(HERE, "render_blender.py"), "--"] + list(args), "Blender " + " ".join(args[:2] + args[3:]))


def tile_boxes(stem, width, height):
    """Where each tile lies in the top view, and its picture's name and size."""
    meta, k, out = json.load(open(os.path.join(ROOT, "out", stem + "_tiles.json"))), width / TOP_MM, []
    os.makedirs(os.path.join(OUT, "tiles"), exist_ok=True)
    for t in meta["tiles"]:
        x0, y0 = t["x0"] - TILE_MARGIN - (SIZE - TOP_MM) / 2, t["y0"] - TILE_MARGIN - SIZE / 2 - TOP_DOWN + height / k / 2
        w, h = t["w"] + 2 * TILE_MARGIN, t["h"] + 2 * TILE_MARGIN
        out.append(dict(box=[round(v * k) for v in (x0, y0, x0 + w, y0 + h)], size=[int(w * TILE_SCALE), int(h * TILE_SCALE)], path=os.path.join(OUT, "tiles", "%s_%s.jpg" % (stem, t["id"]))))
    return out


def shoot(stem, view, quick):
    folder, t = os.path.join(WORK, stem), time.time()
    blender("shoot", stem, folder, view, "quick" if quick else "full")
    png = os.path.join(folder, "%s%s.png" % (view, "_quick" if quick else ""))
    if quick:
        out, args = png[:-4] + "_clean.png", ["0"]
    else:
        out, args = os.path.join(OUT, "%s-render-%s.jpg" % (stem, view)), [str(WIDTH[view])]
        if view == "top":
            args.append(json.dumps(tile_boxes(stem, *TOP_SIZE)))
    run([VENV, "-c", FINISH, png, out] + args, stem + ", denoise")
    return "%s in %.0f s" % (os.path.relpath(out, ROOT), time.time() - t)


def pads(stem, ref):
    """A connector's pads in its board's frame: {number: (x, y)}, mm from the board's middle, y up."""
    from sexp_parse import parse_file
    cx, cy = json.load(open(os.path.join(WORK, stem, "info.json")))["centre"]
    for fp in parse_file(pcb_of(stem)).kids("footprint"):
        if any(q.atom(0) == "Reference" and q.atom(1) == ref for q in fp.kids("property")):
            at = next(fp.kids("at"))
            v = [float(q) for q in at.atoms()]
            a, out = math.radians(v[2] if len(v) > 2 else 0), {}
            for p in fp.kids("pad"):
                q = next(p.kids("at"))
                x, y = float(q.atom(0)), float(q.atom(1))
                out[p.atom(0)] = (v[0] + x * math.cos(a) + y * math.sin(a) - cx, cy - (v[1] - x * math.sin(a) + y * math.cos(a)))
            return out
    raise SystemExit("%s has no %s" % (stem, ref))


def docked(stem, socket, quick, keep):
    """The board plugged into the host's Pmod socket.  Its place is worked out from both boards' pads: Pmod pin 1 toward pin 6 must run
    the same way on both, and the plug's plastic stops at the socket's face."""
    if not keep:
        prepare(HOST)
        print("   " + next(x for x in blender("build", HOST, os.path.join(WORK, HOST), threads=6).splitlines() if x.startswith("BOX")))
    host, plug = pads(HOST, socket), pads(stem, plug_ref(stem))
    print("   %s's pads: %s" % (socket, {k: [round(c, 2) for c in v] for k, v in sorted(host.items())}))
    row = lambda P: (sum(x for x, y in P.values()) / 12, sum(y for x, y in P.values()) / 12)                     # noqa: E731
    (hx, hy), (px, py) = row(host), row(plug)
    size = json.load(open(os.path.join(WORK, HOST, "info.json")))["size"]
    # the host's socket opens east; the tile board's plug points south: a quarter turn clockwise brings south to west
    turn = -90.0
    x = size[0] / 2 + FACE_GAP + (-py)                                                                  # plug at (px, py) goes to (py, -px) after the turn
    y = hy + px
    print("   the tile board's middle at (%.2f, %.2f) mm from the host's, its plug %.2f mm east of the host's edge" % (x, y, x + py - size[0] / 2))
    said = blender("docked", stem, os.path.join(WORK, stem), HOST, os.path.join(WORK, HOST), "%f,%f,%f,%f,%f" % (x, y, turn, (x + 50 - size[0] / 2 - 8) / 2, size[0] / 2), socket, "quick" if quick else "full")
    print("   " + next(q for q in said.splitlines() if q.startswith("SOCKET")))
    png = os.path.join(WORK, stem, "docked%s.png" % ("_quick" if quick else ""))
    out = png[:-4] + "_clean.png" if quick else os.path.join(OUT, "plugged-in.jpg")
    run([VENV, "-c", FINISH, png, out, "0" if quick else "1500"], "docked, denoise")
    print("   " + os.path.relpath(out, ROOT))


def plug_ref(stem):
    meta = json.load(open(os.path.join(ROOT, "out", stem + "_tiles.json")))
    return next(p["ref"] for t in meta["tiles"] for p in t["parts"] if p["key"] == "PMOD")


FACE_GAP = 5.31                                                                                 # mm from the middle of the plug's rows to its plastic's far face, which meets the socket's


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("boards", nargs="*", help="default: all nine")
    ap.add_argument("--view", default=",".join(VIEWS))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--keep", action="store_true", help="use the .blend of the run before: only the light, the camera or the size changed")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--docked", metavar="SOCKET", help="the one board named, plugged into this socket of ../ECP5-2ADC-2DAC (J303): docs/images/plugged-in.jpg")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    boards = a.boards or BOARDS
    stamps = json.load(open(STAMPS)) if os.path.exists(STAMPS) else {}
    stale = [b for b in boards if stamps.get(b) != digest(b)]
    if a.check:
        print("  pictures: " + ("all nine follow their boards" if not stale else "older than the board: " + " ".join(stale)))
        return 1 if stale else 0
    todo = boards if (a.force or a.quick or a.keep) else stale
    if not os.path.exists(VENV):
        raise SystemExit("the denoiser is missing: see the top of scripts/render_boards.py")
    if a.docked:
        docked(boards[0], a.docked, a.quick, a.keep)
        return 0

    def make(stem):
        t = time.time()
        if not a.keep:
            prepare(stem)
            said = blender("build", stem, os.path.join(WORK, stem), threads=4).splitlines()
            print("   " + next(x for x in said if x.startswith("BOX")) + " (%s, %.0f s)" % (stem, time.time() - t), flush=True)
            for x in sorted(set(x for x in said if x.startswith("PLAIN"))):
                print("   %s: %s has only a plain box: draw it in scripts/render_bodies.py" % (stem, x[6:]), flush=True)
        for v in a.view.split(","):
            print("   " + shoot(stem, v, a.quick), flush=True)
        return stem
    with ThreadPoolExecutor(a.jobs) as pool:
        for stem in pool.map(make, todo):
            if not a.quick and set(a.view.split(",")) >= set(VIEWS):
                stamps = json.load(open(STAMPS)) if os.path.exists(STAMPS) else {}
                stamps[stem] = digest(stem)
                json.dump(stamps, open(STAMPS, "w"), indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
