#!/usr/bin/env python3
"""The long lines of a board, routed once and frozen: the Pmod's lines from the plug to the tiles that use them, and any
other net the board module names in LANES.

    python3 scripts/lanes.py amod_a [amod_b ...]     route, and write boards/lanes/<board>.json

gen_pcb lays what the file says (Board.lanes); DRC and the connectivity check judge it like any other copper, so a file
that no longer fits the board (a tile was re-laid, a part moved) stops the build, and this is run again.  It needs numpy
and numba, which the build itself does not: that is why the result is kept.

How: gen_pcb, asked with LANES_DUMP, stops after the tiles' own copper and writes every pad, track, via, hole and
courtyard.  For each net, the pieces of copper that exist are clusters; the lines grow from the plug's pad to the nearest
unreached piece until one is left.  A grid of STEP mm, two layers (L1 and L4), eight directions.  The back is cheap and the
front dear, the gutters and margins are cheaper than the ground inside a tile, a courtyard and an RF tile's front the
dearest.  Nets are routed one after the other, in several orders; the cheapest complete set is kept.
"""
import json, math, os, random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
STEP, SIZE = 0.1, 100.0
N = int(SIZE / STEP) + 1
EDGE = 0.45                                        # copper to the board's edge
VIA = {False: (0.6, 0.3), True: (0.45, 0.25)}
WIDTHS = ((0.2, 0.2), (0.15, 0.15), (0.15, 0.13))  # (track, clearance), the first that connects a net is used
VIA_COST, TURN = 35.0, 0.6
ORDERS, WORKERS = 4, 2


def _search():
    import heapq, numba as nb, numpy as np

    @nb.njit(cache=True)
    def search(cost, via_ok, starts, goal, via_cost, turn):
        """Dijkstra from the start cells to the first goal cell.  cost < 0: blocked.  Returns the path's cells (l, i, j) back to front."""
        L, n, m = cost.shape
        dist = np.full((L, n, m), np.inf, dtype=np.float32)
        come = np.full((L, n, m), -1, dtype=np.int8)
        done = np.zeros((L, n, m), dtype=np.uint8)
        DI = np.array([1, 1, 0, -1, -1, -1, 0, 1]); DJ = np.array([0, 1, 1, 1, 0, -1, -1, -1])
        heap = [(np.float32(0.0), 0, 0, 0)]
        heap.pop()
        for k in range(starts.shape[0]):
            l, i, j = starts[k]
            dist[l, i, j] = 0.0
            heapq.heappush(heap, (np.float32(0.0), int(l), int(i), int(j)))
        end = (-1, -1, -1)
        while heap:
            d, l, i, j = heapq.heappop(heap)
            if done[l, i, j]:
                continue
            done[l, i, j] = 1
            if goal[l, i, j]:
                end = (l, i, j)
                break
            c0 = come[l, i, j]
            for k in range(8):
                a, b = i + DI[k], j + DJ[k]
                if a < 0 or b < 0 or a >= n or b >= m or cost[l, a, b] < 0 or done[l, a, b]:
                    continue
                w = cost[l, a, b] * (1.41421356 if k % 2 else 1.0)
                if c0 >= 0 and c0 < 8 and c0 != k:
                    t = abs(int(c0) - k); t = min(t, 8 - t)
                    if t > 2:
                        continue
                    w += turn * t
                nd = np.float32(d + w)
                if nd < dist[l, a, b]:
                    dist[l, a, b] = nd; come[l, a, b] = k
                    heapq.heappush(heap, (nd, l, a, b))
            if via_ok[i, j]:
                o = 1 - l
                if cost[o, i, j] >= 0 and not done[o, i, j]:
                    nd = np.float32(d + via_cost)
                    if nd < dist[o, i, j]:
                        dist[o, i, j] = nd; come[o, i, j] = 8
                        heapq.heappush(heap, (nd, o, i, j))
        out = []
        if end[0] < 0:
            return np.float32(-1.0), np.zeros((0, 3), dtype=np.int64)
        l, i, j = end
        total = dist[l, i, j]
        while True:
            out.append((l, i, j))
            if dist[l, i, j] == 0.0:
                break
            c = come[l, i, j]
            if c == 8:
                l = 1 - l
            else:
                i -= DI[c]; j -= DJ[c]
        r = np.zeros((len(out), 3), dtype=np.int64)
        for k in range(len(out)):
            r[k, 0], r[k, 1], r[k, 2] = out[k]
        return total, r
    return search


class Field:
    """The board's copper as shapes, and the grids made from them."""
    def __init__(self, d):
        import numpy as np
        self.np, self.d = np, d
        self.X = np.arange(N) * STEP
        base = np.ones((2, N, N), dtype=np.float32)
        inside = np.zeros((N, N), dtype=bool)
        for (x0, y0, x1, y1, rf) in d["cells"]:
            s = self.box(x0, y0, x1, y1)
            inside[s] = True
        base[0][:] = 2.0; base[1][inside] = 1.5; base[0][inside] = 4.0
        for (x0, y0, x1, y1, rf) in d["cells"]:
            if rf:
                base[0][self.box(x0, y0, x1, y1)] = 9.0
        for (x0, y0, x1, y1) in d["courtyards"]:
            base[0][self.box(x0, y0, x1, y1)] = 14.0
        for it in d["items"]:                                       # room for the spokes of a ground pin on the back's pour
            if it["kind"] == "pad" and it["net"] == "GND" and it.get("hole"):
                s, k = self.near(("seg", (it["x"], it["y"]), (it["x"], it["y"]), max(it["x1"] - it["x0"], it["y1"] - it["y0"]) / 2), 0.9)
                base[1][s] = np.where(k, 9.0, base[1][s])
        self.novia = np.zeros((N, N), dtype=bool)                   # a via would cut a rail's narrow pour on L3 in two
        for poly in d["narrow"]:
            self.novia |= self.inside(poly)
            for a, b in zip(poly, poly[1:] + poly[:1]):
                s, k = self.near(("seg", tuple(a), tuple(b), 0.0), 0.5)
                self.novia[s] |= k
        self.base = base; self.fixed = {}; self.rf = set(d["rfnets"])

    def inside(self, poly):
        """The cells inside a polygon (even-odd)."""
        np = self.np; X, Y = self.X[:, None], self.X[None, :]; out = np.zeros((N, N), dtype=bool)
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            if ay != by:
                out ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        return out

    def box(self, x0, y0, x1, y1):
        f = lambda v: int(min(N, max(0, math.ceil(v / STEP - 1e-6))))                    # noqa: E731
        g = lambda v: int(min(N, max(0, math.floor(v / STEP + 1e-6) + 1)))               # noqa: E731
        return (slice(f(x0), g(x1)), slice(f(y0), g(y1)))

    def near(self, shape, r):
        """(slices, mask): the cells closer than r to a shape: ("seg", a, b, half-width), ("box", x0, y0, x1, y1)."""
        np = self.np
        if shape[0] == "seg":
            (ax, ay), (bx, by), hw = shape[1:]
            q = r + hw
            s = self.box(min(ax, bx) - q, min(ay, by) - q, max(ax, bx) + q, max(ay, by) + q)
            X, Y = self.X[s[0]][:, None], self.X[s[1]][None, :]
            dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
            u = 0.0 if L2 == 0 else np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
            return s, np.hypot(X - ax - u * dx, Y - ay - u * dy) < q - 1e-6
        x0, y0, x1, y1 = shape[1:]
        s = self.box(x0 - r, y0 - r, x1 + r, y1 + r)
        X, Y = self.X[s[0]][:, None], self.X[s[1]][None, :]
        return s, np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0), np.maximum(np.maximum(y0 - Y, Y - y1), 0)) < r - 1e-6


def shapes(items):
    """[(net, layers, shape, hole)] of the dump's items; layers a tuple of 0 (front), 1 (back)."""
    out = []
    for it in items:
        k = it["kind"]
        if k == "track":
            out.append((it["net"], (it["layer"],), ("seg", tuple(it["a"]), tuple(it["b"]), it["w"] / 2), None))
        elif k == "via":
            p = (it["x"], it["y"])
            out.append((it["net"], (0, 1), ("seg", p, p, it["d"] / 2), (p, p, it["hole"] / 2)))
        else:
            c = (it["x"], it["y"])
            s = ("seg", c, c, (it["x1"] - it["x0"]) / 2) if it["round"] else ("box", it["x0"], it["y0"], it["x1"], it["y1"])
            h = it.get("hole")
            out.append((it["net"], tuple(it["layers"]), s, ((tuple(h[0]), tuple(h[1]), h[2]) if h else None)))
    return out


def block(F, cost, via, item, width, clear, vd, vh, own=False, soft=False):
    """One piece of copper in the way of a line of another net (own: of the same net, where only its hole matters)."""
    np = F.np; n, layers, shape, hole = item
    if n in F.rf:
        clear = max(clear, 0.26)                                           # the RF net class's clearance
    if hole:
        s, k = F.near(("seg", hole[0], hole[1], hole[2]), 0.5 + vh / 2 + 0.02)
        via[s] &= ~k                                                       # no hole within 0.5 mm of a hole, whatever the net
        s, k = F.near(shape, vd / 2 + 0.6 + 0.22); s2, k2 = F.near(shape, vd / 2 + 0.6)
        ring = np.zeros((N, N), dtype=bool); ring[s] = k; ring[s2] &= ~k2
        via[s] &= ~ring[s]                                                 # nor where two antipads leave a sliver of plane under 0.2 mm
    if own:
        return
    for l in layers:
        if soft:                                                           # another line: leave room for the pour between, where there is room
            s, k = F.near(shape, 0.75 + width / 2)
            cost[l][s] = np.where(k & (cost[l][s] > 0) & (cost[l][s] < 3), cost[l][s] * 1.6, cost[l][s])
        s, k = F.near(shape, clear + width / 2)
        cost[l][s] = np.where(k, -1, cost[l][s])
    s, k = F.near(shape, max(clear, 0.15) + vd / 2 + 0.005)
    via[s] &= ~k
    if hole:
        s, k = F.near(("seg", hole[0], hole[1], hole[2]), 0.3 + width / 2)
        cost[:, s[0], s[1]] = np.where(k[None], -1, cost[:, s[0], s[1]])


def grids(F, S, net, width, clear, fine):
    np = F.np; vd, vh = VIA[fine]; lanes = set(F.d["nets"])
    if (width, clear) not in F.fixed:                                      # what no line changes, once
        cost = F.base.copy(); via = np.ones((N, N), dtype=bool)
        e = EDGE + width / 2
        m = np.ones((N, N), dtype=bool); m[F.box(e, e, SIZE - e, SIZE - e)] = False
        cost[:, m] = -1
        e = EDGE + vd / 2
        m = np.ones((N, N), dtype=bool); m[F.box(e, e, SIZE - e, SIZE - e)] = False
        via[m | F.novia] = False
        for item in S:
            if item[0] not in lanes:
                block(F, cost, via, item, width, clear, vd, vh)
        for (x, y, r, layers) in F.d["voids"]:
            s, k = F.near(("seg", (x, y), (x, y), r), width / 2 + 0.1)
            for l in layers:
                cost[l][s] = np.where(k, -1, cost[l][s])
            via[s] &= ~k
        for (x0, y0, x1, y1) in F.d["courtyards"]:
            via[F.box(x0, y0, x1, y1)] = False
        F.fixed[(width, clear)] = (cost, via)
    cost, via = (a.copy() for a in F.fixed[(width, clear)])
    for item in S:
        if item[0] in lanes:
            block(F, cost, via, item, width, clear, vd, vh, own=item[0] == net, soft=True)
    return cost, via


def touch(a, b):
    """Two shapes of one net on a common layer: is there copper from one to the other?"""
    def pts(s):
        if s[0] == "seg":
            (ax, ay), (bx, by), hw = s[1:]
            k = max(1, int(math.hypot(bx - ax, by - ay) / 0.05))
            return [(ax + (bx - ax) * i / k, ay + (by - ay) * i / k) for i in range(k + 1)], hw
        x0, y0, x1, y1 = s[1:]
        return None, (x0, y0, x1, y1)

    def d_box(p, q):
        x0, y0, x1, y1 = q
        return math.hypot(max(x0 - p[0], p[0] - x1, 0), max(y0 - p[1], p[1] - y1, 0))
    def bound(s):
        if s[0] == "box":
            return s[1:]
        (ax, ay), (bx, by), hw = s[1:]
        return (min(ax, bx) - hw, min(ay, by) - hw, max(ax, bx) + hw, max(ay, by) + hw)
    p, q = bound(a), bound(b)
    if p[0] > q[2] or q[0] > p[2] or p[1] > q[3] or q[1] > p[3]:
        return False
    (pa, ha), (pb, hb) = pts(a), pts(b)
    if pa is None and pb is None:
        return min(ha[2], hb[2]) > max(ha[0], hb[0]) and min(ha[3], hb[3]) > max(ha[1], hb[1])
    if pa is None:
        (pa, ha), (pb, hb) = (pb, hb), (pa, ha)
    if pb is None:
        return min(d_box(p, hb) for p in pa) < 0.01
    if len(pa) * len(pb) > 4000000:
        pa = pa[::4]
    return min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in pa for q in (pb if len(pb) < 400 else pb[::3])) < max(ha, hb) - 0.01


def clusters(mine):
    n = len(mine); up = list(range(n))

    def find(i):
        while up[i] != i:
            up[i] = up[up[i]]; i = up[i]
        return i
    for i in range(n):
        for j in range(i):
            if set(mine[i][1]) & set(mine[j][1]) and find(i) != find(j) and touch(mine[i][2], mine[j][2]):
                up[find(i)] = find(j)
    out = {}
    for i in range(n):
        out.setdefault(find(i), []).append(mine[i])
    return list(out.values())


def cells(F, group, wait=False):
    """Where a line may end on a piece of copper: {(l, i, j): the exact point}.  Through holes and vias at their middle.  A tile's own via
    with nothing on the back waits for the line, so the line goes there and nowhere else."""
    out = {}
    if wait:
        back = [s for (n, layers, s, hole) in group if layers == (1,)]
        w = [g for g in group if g[1] == (0, 1) and g[3] and g[2][0] == "seg" and g[2][3] < 0.35 and not any(touch(g[2], b) for b in back)]
        if w:
            group = [(n, (1,), s, hole) for (n, layers, s, hole) in w]
    for (n, layers, s, hole) in group:
        if hole or (s[0] == "seg" and s[1] == s[2]):
            c = s[1] if s[0] == "seg" else ((s[1] + s[3]) / 2, (s[2] + s[4]) / 2)
            P = [c]
        elif s[0] == "seg":
            (ax, ay), (bx, by), hw = s[1:]
            k = max(1, int(math.hypot(bx - ax, by - ay) / 0.05))
            P = [(ax + (bx - ax) * i / k, ay + (by - ay) * i / k) for i in range(k + 1)]
        else:
            P = [((s[1] + s[3]) / 2, (s[2] + s[4]) / 2)]
        for p in P:
            i, j = int(round(p[0] / STEP)), int(round(p[1] / STEP))
            if len(P) > 1:                                                 # the grid point's own foot on the track, not a sample beside it
                u = ((i * STEP - ax) * (bx - ax) + (j * STEP - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)
                u = min(1.0, max(0.0, u)); p = (ax + u * (bx - ax), ay + u * (by - ay))
            for l in layers:
                q = out.get((l, i, j))
                if q is None or math.hypot(q[0] - i * STEP, q[1] - j * STEP) > math.hypot(p[0] - i * STEP, p[1] - j * STEP):
                    out[(l, i, j)] = p
    return out


def route_all(job):
    d, order, fine = job
    import numpy as np
    search = _search()
    F = Field(d); S = shapes(d["items"]); total = 0.0; tracks, vias = [], []
    for net in order:
        ok = False
        mark = (len(S), len(tracks), len(vias), total)
        for width, clear in WIDTHS:
            del S[mark[0]:]; del tracks[mark[1]:]; del vias[mark[2]:]; total = mark[3]
            groups = clusters([s for s in S if s[0] == net])
            px, py = d["plug"].get(net, (-9, -9))
            plug = next((g for g in groups if any(s[3] and math.hypot((s[3][0][0] + s[3][1][0]) / 2 - px, (s[3][0][1] + s[3][1][1]) / 2 - py) < 0.05 for s in g)), groups[0])
            rest = [g for g in groups if g is not plug]
            tree = cells(F, plug); ok = True
            while rest:
                cost, via = grids(F, S, net, width, clear, fine)
                goal = np.zeros((2, N, N), dtype=np.uint8); where = []
                for g in rest:
                    c = cells(F, g, wait=True); where.append(c)
                    for q in c:
                        goal[q] = 1
                for q in list(tree) + [q for c in where for q in c]:
                    if cost[q] < 0:
                        cost[q] = 1.0
                st = np.array(list(tree), dtype=np.int64)
                got, path = search(cost, via, st, goal, VIA_COST, TURN)
                if got < 0:
                    ok = False
                    break
                total += float(got)
                path = [tuple(int(v) for v in p) for p in path][::-1]
                gi = next(k for k, c in enumerate(where) if path[-1] in c)
                pts = [(l, i * STEP, j * STEP) for (l, i, j) in path]
                pts[0], pts[-1] = (path[0][0], *tree[path[0]]), (path[-1][0], *where[gi][path[-1]])      # the exact ends, not the grid's
                run = [pts[0]]
                for p, q in zip(pts, pts[1:]):
                    if p[0] != q[0]:
                        emit(tracks, net, run, width); vias.append([net, round(p[1], 3), round(p[2], 3), fine]); run = [q]
                    else:
                        run.append(q)
                emit(tracks, net, run, width)
                new = []
                for (n2, l, P, w) in tracks[mark[1]:]:
                    new += [(net, (l,), ("seg", tuple(a), tuple(b), w / 2), None) for a, b in zip(P, P[1:])]
                for (n2, x, y, f) in vias[mark[2]:]:
                    new.append((net, (0, 1), ("seg", (x, y), (x, y), VIA[f][0] / 2), ((x, y), (x, y), VIA[f][1] / 2)))
                del S[mark[0]:]; S += new
                for g in (rest.pop(gi), new):
                    tree.update(cells(F, g))
            if ok:
                break
        if not ok:
            return (float("inf"), order, net, [], [])
    return (total, order, None, tracks, vias)


def emit(tracks, net, run, width):
    """A run of points on one layer as a polyline without the points that lie on a straight line."""
    P = [(round(p[1], 3), round(p[2], 3)) for p in run]
    Q = [P[0]]
    for p in P[1:]:
        if p == Q[-1]:
            continue
        if len(Q) > 1:
            (ax, ay), (bx, by) = Q[-2], Q[-1]
            if abs((bx - ax) * (p[1] - by) - (by - ay) * (p[0] - bx)) < 1e-7 and (bx - ax) * (p[0] - bx) + (by - ay) * (p[1] - by) > 0:
                Q[-1] = p
                continue
        Q.append(p)
    if len(Q) > 1:
        tracks.append([net, run[0][0], [list(q) for q in Q], width])


def dump(stem):
    import kienv
    path = os.path.join(tempfile.gettempdir(), "lanes_%s_%d.json" % (stem, os.getpid()))
    r = subprocess.run([kienv.runner(), "python3.11", os.path.join(HERE, "gen_pcb.py"), stem, os.path.join(ROOT, "out", stem + ".net"), path + ".kicad_pcb"],
                       capture_output=True, text=True, cwd=ROOT, env=dict(os.environ, LANES_DUMP=path))
    if not os.path.exists(path):
        raise SystemExit("gen_pcb: " + (r.stdout + r.stderr)[-1500:])
    d = json.load(open(path)); os.remove(path)
    for p in d["problems"]:
        print("   !! " + p)
    return d


def main(stems):
    import parts
    import numpy as np                                                      # compile once, before the processes start
    _search()(np.ones((2, 4, 4), dtype=np.float32), np.ones((4, 4), dtype=bool), np.zeros((1, 3), dtype=np.int64), np.ones((2, 4, 4), dtype=np.uint8), VIA_COST, TURN)
    for stem in stems:
        d = dump(stem)
        fine = bool(parts.BOARDS[stem].get("fine"))
        nets = d["nets"]
        S = shapes(d["items"])
        need = {n: len(clusters([s for s in S if s[0] == n])) for n in nets}
        nets = [n for n in nets if need[n] > 1]
        rnd = random.Random(1); orders = [nets, nets[::-1]]
        while len(orders) < min(ORDERS, math.factorial(min(len(nets), 6))):
            o = nets[:]; rnd.shuffle(o)
            if o not in orders:
                orders.append(o)
        with ProcessPoolExecutor(WORKERS) as pool:
            res = list(pool.map(route_all, [(d, o, fine) for o in orders if o]))
        best = min(res, key=lambda r: r[0]) if res else (0, [], None, [], [])
        done = [r for r in res if r[2] is None]
        if best[2] is not None:
            print("%s: NO COMPLETE SET; the nets that failed: %s" % (stem, sorted({r[2] for r in res})))
            continue
        out = os.path.join(ROOT, "boards", "lanes"); os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, stem + ".json"), "w") as fh:
            fh.write("{\"tracks\": [\n" + ",\n".join(json.dumps(t) for t in best[3]) + "],\n \"vias\": [\n" + ",\n".join(json.dumps(v) for v in best[4]) + "]}\n")
        mm = sum(math.hypot(a[0] - b[0], a[1] - b[1]) for t in best[3] for a, b in zip(t[2], t[2][1:]))
        front = sum(math.hypot(a[0] - b[0], a[1] - b[1]) for t in best[3] if t[1] == 0 for a, b in zip(t[2], t[2][1:]))
        print("%s: %d nets, %.0f mm (%.0f on the front), %d vias; %d of %d orders complete, cost %.0f (worst %.0f)" % (
            stem, len(nets), mm, front, len(best[4]), len(done), len(res), best[0], max(r[0] for r in done)))


if __name__ == "__main__":
    main(sys.argv[1:])
