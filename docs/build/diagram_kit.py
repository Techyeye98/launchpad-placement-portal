"""Tiny diagram engine on top of matplotlib, used by diag604.py.

Why not draw lines by hand: every connector here is clipped exactly at the border of the two shapes it joins
(rectangles, circles, ellipses, diamonds, data stores, actors), so arrows always start and end on the shape.
check() then fails the build if a line runs through a shape it does not connect, if a label overlaps a shape,
a line or another label, or if two shapes overlap.
Units are inches, so font sizes in points stay the same size when the figure is placed in the report."""
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

INK = "#24282E"      # lines and text
MUTED = "#5F6670"    # secondary text
TEAL = "#0D6E64"     # actors / external entities
GOLD = "#B7791F"     # AI parts
FILL_AI = "#FBF3E4"
FILL_EXT = "#E7F2F0"
FONT = "DejaVu Sans"
MONO = "DejaVu Sans Mono"

STYLE = {  # edge colour, fill, title colour
    "plain": (INK, "white", INK),
    "ext": (TEAL, FILL_EXT, TEAL),
    "ai": (GOLD, FILL_AI, INK),
    "soft": ("#9AA1AA", "#F5F6F7", MUTED),
}


class Node:
    def __init__(self, name, kind, cx, cy, w, h):
        self.name, self.kind, self.cx, self.cy, self.w, self.h = name, kind, cx, cy, w, h

    def contains(self, x, y, m=0.0):
        """True if (x, y) is inside the shape grown by margin m."""
        dx, dy = x - self.cx, y - self.cy
        if self.kind in ("circle", "ellipse"):
            a, b = self.w / 2 + m, self.h / 2 + m
            return (dx / a) ** 2 + (dy / b) ** 2 <= 1
        if self.kind == "diamond":
            return abs(dx) / (self.w / 2 + m) + abs(dy) / (self.h / 2 + m) <= 1
        return abs(dx) <= self.w / 2 + m and abs(dy) <= self.h / 2 + m

    @property
    def box(self):
        return (self.cx - self.w / 2, self.cy - self.h / 2, self.cx + self.w / 2, self.cy + self.h / 2)


class Diagram:
    def __init__(self, w, h):
        self.W, self.H = w, h
        self.fig = plt.figure(figsize=(w, h), dpi=220)
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(0, h)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.nodes, self.edges, self.labels, self.free = {}, [], [], []

    # ---------------------------------------------------------------- shapes
    def _text(self, n, title, sub, style, fs, title_color=None):
        _, _, tc = STYLE[style]
        if sub:
            gap = 0.11 + 0.075 * sub.count("\n")
            self.ax.text(n.cx, n.cy + gap, title, ha="center", va="center", fontsize=fs, weight="bold",
                         color=title_color or tc, family=FONT, zorder=5)
            self.ax.text(n.cx, n.cy - 0.13 - 0.075 * title.count("\n"), sub, ha="center", va="center",
                         fontsize=fs - 1.6, color=MUTED, family=FONT, zorder=5, linespacing=1.25)
        else:
            self.ax.text(n.cx, n.cy, title, ha="center", va="center", fontsize=fs, weight="bold",
                         color=title_color or tc, family=FONT, zorder=5, linespacing=1.2)

    def box(self, name, cx, cy, w, h, title, sub="", style="plain", fs=10.5, round_=True):
        n = self.nodes[name] = Node(name, "rect", cx, cy, w, h)
        ec, fc, _ = STYLE[style]
        if round_:
            self.ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, fc=fc, ec=ec, lw=1.4, zorder=3,
                                             boxstyle="round,pad=0,rounding_size=0.08"))
        else:
            self.ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc=fc, ec=ec, lw=1.6, zorder=3))
        self._text(n, title, sub, style, fs)
        return n

    def ellipse(self, name, cx, cy, w, h, title, sub="", style="plain", fs=10):
        n = self.nodes[name] = Node(name, "ellipse" if w != h else "circle", cx, cy, w, h)
        ec, fc, _ = STYLE[style]
        self.ax.add_patch(Ellipse((cx, cy), w, h, fc=fc, ec=ec, lw=1.4, zorder=3))
        self._text(n, title, sub, style, fs)
        return n

    def process(self, name, cx, cy, r, num, title, style="plain", fs=9.5):
        """DFD process bubble: number on top, name below."""
        n = self.nodes[name] = Node(name, "circle", cx, cy, 2 * r, 2 * r)
        ec, fc, _ = STYLE[style]
        self.ax.add_patch(Circle((cx, cy), r, fc=fc, ec=ec, lw=1.5, zorder=3))
        self.ax.plot([cx - r * 0.82, cx + r * 0.82], [cy + r * 0.42, cy + r * 0.42], color=ec, lw=0.9, zorder=4)
        self.ax.text(cx, cy + r * 0.66, num, ha="center", va="center", fontsize=fs, weight="bold", color=INK,
                     family=FONT, zorder=5)
        self.ax.text(cx, cy - r * 0.12, title, ha="center", va="center", fontsize=fs - 0.5, color=INK, family=FONT,
                     zorder=5, linespacing=1.2)
        return n

    def store(self, name, cx, cy, w, h, sid, title, fs=9.5):
        """DFD data store: open-ended box with an ID cell."""
        n = self.nodes[name] = Node(name, "rect", cx, cy, w, h)
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        self.ax.add_patch(Rectangle((x0, y0), w, h, fc="#F5F6F7", ec="none", zorder=3))
        for xs, ys in (([x0, x1], [y1, y1]), ([x0, x1], [y0, y0]), ([x0, x0], [y0, y1]),
                       ([x0 + 0.42, x0 + 0.42], [y0, y1])):
            self.ax.plot(xs, ys, color=INK, lw=1.4, zorder=4, solid_capstyle="butt")
        self.ax.text(x0 + 0.21, cy, sid, ha="center", va="center", fontsize=fs, weight="bold", color=INK,
                     family=FONT, zorder=5)
        self.ax.text(x0 + 0.42 + (w - 0.42) / 2, cy, title, ha="center", va="center", fontsize=fs, color=INK,
                     family=FONT, zorder=5)
        return n

    def diamond(self, name, cx, cy, w, h, title, fs=9.5):
        n = self.nodes[name] = Node(name, "diamond", cx, cy, w, h)
        self.ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                                  closed=True, fc="white", ec=INK, lw=1.4, zorder=3))
        self.ax.text(cx, cy, title, ha="center", va="center", fontsize=fs, color=INK, family=FONT, zorder=5,
                     linespacing=1.15)
        return n

    def terminal(self, name, cx, cy, w, h, title, fs=10):
        n = self.nodes[name] = Node(name, "rect", cx, cy, w, h)
        self.ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, fc=INK, ec=INK, lw=1.4, zorder=3,
                                         boxstyle=f"round,pad=0,rounding_size={h / 2}"))
        self.ax.text(cx, cy, title, ha="center", va="center", fontsize=fs, weight="bold", color="white",
                     family=FONT, zorder=5)
        return n

    def actor(self, name, cx, cy, label, color=INK, fs=10.5):
        """UML stick figure; (cx, cy) is the centre of the body. Lines attach to its bounding box."""
        s = 0.95
        n = self.nodes[name] = Node(name, "rect", cx, cy - 0.05, 0.62, 1.05)
        kw = dict(color=color, lw=1.6, zorder=4, solid_capstyle="round")
        self.ax.add_patch(Circle((cx, cy + 0.32 * s), 0.13 * s, fc="white", ec=color, lw=1.6, zorder=4))
        self.ax.plot([cx, cx], [cy + 0.19 * s, cy - 0.17 * s], **kw)
        self.ax.plot([cx - 0.22 * s, cx + 0.22 * s], [cy + 0.07 * s, cy + 0.07 * s], **kw)
        self.ax.plot([cx, cx - 0.17 * s], [cy - 0.17 * s, cy - 0.42 * s], **kw)
        self.ax.plot([cx, cx + 0.17 * s], [cy - 0.17 * s, cy - 0.42 * s], **kw)
        self.ax.text(cx, cy - 0.58 * s, label, ha="center", va="top", fontsize=fs, weight="bold", color=color,
                     family=FONT, zorder=5)
        return n

    def entity(self, name, x, top, w, title, rows, fs=9):
        """ER entity: dark header + one row per attribute. PK/FK rows are highlighted."""
        rh, hh = 0.25, 0.34
        h = hh + rh * len(rows) + 0.08
        n = self.nodes[name] = Node(name, "rect", x + w / 2, top - h / 2, w, h)
        self.ax.add_patch(Rectangle((x, top - h), w, h, fc="white", ec=INK, lw=1.4, zorder=3))
        self.ax.add_patch(Rectangle((x, top - hh), w, hh, fc=INK, ec=INK, lw=1.4, zorder=3))
        self.ax.text(x + w / 2, top - hh / 2, title, ha="center", va="center", fontsize=fs + 1.5, weight="bold",
                     color="white", family=FONT, zorder=5)
        for i, r in enumerate(rows):
            key = r.split()[-1] if r.split()[-1] in ("PK", "FK") else ""
            color = GOLD if key == "PK" else TEAL if key == "FK" else INK
            self.ax.text(x + 0.1, top - hh - rh * (i + 0.5) - 0.04, r, va="center", fontsize=fs, family=MONO,
                         color=color, weight="bold" if key else "normal", zorder=5)
        return n

    def note(self, x, y, text, fs=8.5, ha="center", color=MUTED, style="italic"):
        t = self.ax.text(x, y, text, ha=ha, va="center", fontsize=fs, color=color, family=FONT, style=style,
                         zorder=6)
        self.free.append(t)
        return t

    def band(self, y0, y1, label, x0=0.05, x1=None):
        """Light background band for a tier, label on the left edge."""
        x1 = x1 if x1 is not None else self.W - 0.05
        self.ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.06",
                                         fc="#F4F5F7", ec="#E1E4E8", lw=0.8, zorder=1))
        self.ax.text(x0 + 0.17, (y0 + y1) / 2, label, rotation=90, ha="center", va="center", fontsize=8.5,
                     color=MUTED, family=FONT, weight="bold", zorder=2)

    def frame(self, x0, y0, x1, y1, label):
        self.ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.1",
                                         fc="#FAFAFB", ec="#9AA1AA", lw=1.0, zorder=1))
        self.ax.text((x0 + x1) / 2, y1 - 0.2, label, ha="center", va="center", fontsize=10, color=MUTED,
                     family=FONT, weight="bold", zorder=2)

    # ---------------------------------------------------------------- connectors
    def _clip(self, node, inside, outside):
        """Point where the segment inside->outside crosses the border of node (binary search)."""
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            x = inside[0] + (outside[0] - inside[0]) * mid
            y = inside[1] + (outside[1] - inside[1]) * mid
            if node.contains(x, y):
                lo = mid
            else:
                hi = mid
        return (inside[0] + (outside[0] - inside[0]) * lo, inside[1] + (outside[1] - inside[1]) * lo)

    def edge(self, a, b, via=(), start=None, end=None, label="", at=None, off=(0, 0.14), arrow="->",
             color=INK, ls="-", lw=1.25, fs=8.8, ha="center"):
        """Connect node a to node b.
        via   = bend points (orthogonal routes); start/end = points inside a / b where the line leaves / enters
                (default the centres). The first and last segments are clipped exactly at the shape borders.
        label = text placed on segment `at` (default: the longest) at its middle, shifted by off.
        arrow = '->', '<-', '<->' or '-' (no head)."""
        A, B = self.nodes[a], self.nodes[b]
        p0 = start or (A.cx, A.cy)
        pn = end or (B.cx, B.cy)
        pts = [p0, *via, pn]
        if not A.contains(*p0) or not B.contains(*pn):
            raise ValueError(f"start/end of {a}->{b} must be inside the shapes")
        pts[0] = self._clip(A, p0, pts[1])
        pts[-1] = self._clip(B, pn, pts[-2])
        xs, ys = zip(*pts)
        if len(pts) > 2:
            self.ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=2, solid_capstyle="butt")
        head = {"->": "-|>", "<-": "<|-", "<->": "<|-|>", "-": "-"}[arrow]
        if len(pts) > 2 and arrow == "<-":  # head at the start: draw it on the first segment
            self.ax.plot(xs[-2:], ys[-2:], color=color, lw=lw, ls=ls, zorder=2)
            self.ax.add_patch(FancyArrowPatch(pts[1], pts[0], arrowstyle="-|>", mutation_scale=11, lw=lw,
                                              color=color, shrinkA=0, shrinkB=0, zorder=2, linestyle=ls))
        elif len(pts) > 2 and arrow == "<->":
            self.ax.add_patch(FancyArrowPatch(pts[1], pts[0], arrowstyle="-|>", mutation_scale=11, lw=lw,
                                              color=color, shrinkA=0, shrinkB=0, zorder=2))
            self.ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=11, lw=lw,
                                              color=color, shrinkA=0, shrinkB=0, zorder=2))
        else:
            self.ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle=head, mutation_scale=11, lw=lw,
                                              color=color, shrinkA=0, shrinkB=0, zorder=2, linestyle=ls))
        e = {"a": a, "b": b, "pts": pts}
        self.edges.append(e)
        if label:
            segs = list(zip(pts[:-1], pts[1:]))
            i = at if at is not None else max(range(len(segs)), key=lambda k: math.dist(*segs[k]))
            (x0, y0), (x1, y1) = segs[i]
            t = self.ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], label, ha=ha, va="center",
                             fontsize=fs, color=MUTED, family=FONT, zorder=6, linespacing=1.15)
            self.labels.append(t)
        return e

    def end_label(self, edge, which, text, dx, dy, fs=9.5):
        """Cardinality near one end of an edge (ER diagrams)."""
        p = edge["pts"][0 if which == "a" else -1]
        t = self.ax.text(p[0] + dx, p[1] + dy, text, ha="center", va="center", fontsize=fs, weight="bold",
                         color=TEAL, family=FONT, zorder=6)
        self.labels.append(t)

    # ---------------------------------------------------------------- quality check
    def _bbox(self, t, pad=0.03):
        r = self.fig.canvas.get_renderer()
        bb = t.get_window_extent(renderer=r).transformed(self.ax.transData.inverted())
        return (bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad)

    def check(self, name):
        problems = []
        nodes = list(self.nodes.values())

        def inside_box(x, y, b):
            return b[0] <= x <= b[2] and b[1] <= y <= b[3]

        def overlap(p, q):
            return p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]

        samples = []  # (edge index, x, y) for every connector, ends excluded
        for k, e in enumerate(self.edges):
            pts = e["pts"]
            total = sum(math.dist(p, q) for p, q in zip(pts[:-1], pts[1:]))
            walked = 0.0
            for p, q in zip(pts[:-1], pts[1:]):
                L = math.dist(p, q)
                steps = max(2, int(L / 0.015))
                for s in range(steps + 1):
                    d = walked + L * s / steps
                    if d < 0.04 or d > total - 0.04:
                        continue
                    samples.append((k, p[0] + (q[0] - p[0]) * s / steps, p[1] + (q[1] - p[1]) * s / steps))
                walked += L
        for k, x, y in samples:  # a line must not run through any shape
            for n in nodes:
                if n.contains(x, y, -0.005):
                    problems.append(f"line {self.edges[k]['a']}->{self.edges[k]['b']} crosses {n.name}")
                    break
        for i, a in enumerate(nodes):  # shapes must not overlap
            for b in nodes[i + 1:]:
                if overlap(a.box, b.box) and a.kind != "frame":
                    problems.append(f"shapes {a.name} and {b.name} overlap")
        boxes = [(t.get_text(), self._bbox(t)) for t in self.labels + self.free]
        for i, (txt, bb) in enumerate(boxes):  # labels: inside canvas, clear of shapes, lines and other labels
            if bb[0] < 0 or bb[1] < 0 or bb[2] > self.W or bb[3] > self.H:
                problems.append(f"label '{txt}' is outside the figure")
            for n in nodes:
                if overlap(bb, n.box) and not (n.kind in ("circle", "ellipse", "diamond") and not any(
                        n.contains(x, y) for x, y in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]),
                                                      (bb[2], bb[3]), ((bb[0] + bb[2]) / 2, bb[1]),
                                                      ((bb[0] + bb[2]) / 2, bb[3])))):
                    problems.append(f"label '{txt}' overlaps shape {n.name}")
            for _, x, y in samples:
                if inside_box(x, y, bb):
                    problems.append(f"label '{txt}' overlaps a line")
                    break
            for txt2, bb2 in boxes[i + 1:]:
                if overlap(bb, bb2):
                    problems.append(f"labels '{txt}' and '{txt2}' overlap near ({bb[0]:.2f}, {bb[1]:.2f})")
        for k, e in enumerate(self.edges):  # every end must sit on its shape border
            for end, nn in ((e["pts"][0], e["a"]), (e["pts"][-1], e["b"])):
                n = self.nodes[nn]
                if not (n.contains(*end, 0.003) and not n.contains(*end, -0.003)):
                    problems.append(f"edge {e['a']}->{e['b']} does not end on the border of {nn}")
        if problems:
            raise SystemExit(f"{name}: " + "; ".join(dict.fromkeys(problems)))

    def save(self, path, name):
        self.check(name)
        self.fig.savefig(path, facecolor="white", dpi=220, bbox_inches="tight", pad_inches=0.06)
        plt.close(self.fig)
