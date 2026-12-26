# ruff: noqa
"""The look of all my READMEs: things drawn as dots, standing on the page itself. No frames, no coloured
backgrounds. Violet belongs to the crocus only. Words are in the page's own black or white.

Needs readmath (github.com/cigdem-gokdas/readmath): READMATH=/path/to/readmath/skills/readmath/scripts
"""
import copy, math, os, sys
from html import escape
from pathlib import Path
sys.path.insert(0, os.environ["READMATH"])
from readmath import maths as M, parts, render, themes
from readmath import type as ty

# (base, light) of every colour a subject can have: pastels
CORAL, SAFFRON, TEAL, GREEN = ("#e58c86", "#ffc9c1"), ("#eeb04a", "#ffe0a0"), ("#6fb7bd", "#bfe6e6"), ("#7dbb95", "#c6ebd1")
SKIN, INK, PAPER = ("#eab690", "#ffe3cb"), ("#4a3f3d", "#75655f"), ("#e6d3ac", "#fff6df")
BROWN, WOOD, STEEL, SKY = ("#8a5f49", "#c39a7f"), ("#c79a6b", "#ecc9a0"), ("#93a0ab", "#d3dbe1"), ("#7fb4da", "#c5e2f6")
PETAL, DEEP = ("#6a45d1", "#c9b2ff"), ("#4d35a0", "#9a7cf0")          # the flower, nothing else
THINGS = [CORAL, SAFFRON, TEAL, GREEN, SKIN, INK, PAPER, BROWN, WOOD, STEEL, SKY]      # colour numbers of a subject: 0 to 10
FLOWER = [PETAL, SAFFRON, DEEP, *THINGS[3:]]

THEMES = themes("#b45f06", accent="#ffb02e", fonts="art")
for mode, ink, dim, glow, bg in (("light", "#1f2328", "#59636e", "#9a5b00", "#ffffff"), ("dark", "#f0f6fc", "#9198a1", "#ffb84d", "#0d1117")):
    t = THEMES[mode]; t.ink, t.dim, t.glow, t.bg, t.panel, t.main = ink, dim, glow, bg, bg, glow


def say(s, words, x, y, size, colour="ink", *a, **k): return s.text(words, x, y, size, colour, *a, on=s.t.bg, **k)


def dots(s, make, box, inks=THINGS, cell=4.4, frames=1, delay=.2, step=.16):
    """Print a subject: every part a clean pastel shape, lit by dots. The same on light and dark pages.
    make(t) goes from 0 to 1; with frames > 1 it grows once and stays finished."""
    page, s.t = s.t, copy.copy(s.t); s.t.mode = "dark"
    s.style("@keyframes on{0%,99.9%{opacity:1}to{opacity:0}}@keyframes off{0%,99.9%{opacity:0}}.on{opacity:0;animation:on 1s}.off{animation:off 1s backwards}")
    for i in range(frames):
        last = i == frames - 1; f = make(1 if last else i / (frames - 1)); flat = [q[3] is not None and not callable(q[3]) for q in f.layers]
        css = f"animation-duration:{delay + i * step:.2f}s" if last else f"animation-duration:{step}s;animation-delay:{delay + i * step:.2f}s"
        with s.group(**({"class_": "off" if last else "on", "style": css} if frames > 1 else {})):
            f(99, 99); A = f.areas; meet = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
            late = [flat[k] and not any(meet(A[k], A[j]) and not flat[j] for j in range(k + 1, len(flat))) for k in range(len(flat))]      # flat marks on top stay clean of dots
            def lay(k): q = f.layers[k]; c = inks[q[1]]; s.path(M._edge(f, k, box), M.mix(c[0], c[1], min(1, q[3])) if flat[k] and q[1] != 5 else c[0], fill_rule="evenodd")
            for k in range(len(flat)): late[k] or lay(k)
            g = M.Scene(f.view, 0, (-.5, .62, .6)); g.layers = [(a, b, c, (lambda x, y: -1) if z else e, 0) for (a, b, c, e, _), z in zip(f.layers, flat)]
            M.draw_halftone(s, g, box, cell=cell, colors=[(c[1],) for c in inks])
            for k in range(len(flat)): late[k] and lay(k)
    s.t = page


def wrap(s, line, size, limit):
    """Lines of even length, so no single word is left alone."""
    f = s.face("body"); best = ty.wrap(line, size, f, limit); n = len(best)
    while limit > 120 and len(q := ty.wrap(line, size, f, limit - 10)) == n: limit -= 10; best = q
    return best


def hero(title, line, make, note="", frames=1, inks=THINGS):
    """The top of every README: words on the left, the drawing on the right. On phones the drawing comes first."""
    def draw(s):
        box = (70, 6, 300, 300) if s.mobile else (548, 4, 292, 292); x, y, limit = (4, 366, 432) if s.mobile else (4, 126, 500)
        dots(s, make, box, inks, frames=frames)
        say(s, title, x, y, 46, "ink", "display", limit=limit); y += 42
        for ln in wrap(s, line, 18, limit): say(s, ln, x, y, 18, "dim"); y += 27
        if note: say(s, note, x, y + 12, 15, "glow", "bold", limit=limit)
    return draw


# ---------------------------------------------------------------- architecture: little things and arrows, no boxes
def thing(s, kind, x, y, k=1.):
    """A small pastel object around (x, y), about 60 px wide."""
    R = lambda a, b, w, h, c, r=4: s.rect(x + a * k, y + b * k, w * k, h * k, c, r * k)
    O = lambda a, b, r, c: s.circle(x + a * k, y + b * k, r * k, c)
    P = lambda pts, c, **o: s.path([(x + a * k, y + b * k) for a, b in pts], c, close=True, **o)
    E_ = lambda a, b, u, v, c: s.path([(a + u * math.cos(i * math.pi / 24), b + v * math.sin(i * math.pi / 24)) for i in range(48)], c, close=True)
    L = lambda pts, c, w=3: s.path([(x + a * k, y + b * k) for a, b in pts], None, c, w * k, stroke_linecap="round", stroke_linejoin="round")
    co, sa, te, gr, sk, ink, pa, wo, st, sy = (q for q in (CORAL, SAFFRON, TEAL, GREEN, SKIN, INK, PAPER, WOOD, STEEL, SKY)); d = ink[0]
    def cloud(c): [O(a, b, r, c) for a, b, r in ((-14, 6, 13), (2, -4, 17), (17, 7, 12))]; R(-16, 4, 34, 15, c, 7)
    if kind == "phone": R(-17, -30, 34, 60, d, 8); R(-14, -25, 28, 47, co[1], 4); R(-10, -20, 20, 13, co[0], 3); R(-10, -3, 20, 4, pa[1], 2); R(-10, 5, 13, 4, pa[1], 2); O(0, 26, 1.8, pa[1])
    elif kind == "browser": R(-31, -23, 62, 46, sy[0], 6); R(-28, -13, 56, 33, pa[1], 3); [O(-25 + 7 * i, -18, 2.2, pa[1]) for i in range(3)]; R(-22, -7, 20, 21, sy[1], 3); R(3, -6, 20, 4, st[0], 2); R(3, 2, 14, 4, st[1], 2)
    elif kind == "laptop": R(-24, -22, 48, 33, d, 5); R(-21, -19, 42, 27, te[1], 3); P([(-24, 13), (24, 13), (31, 21), (-31, 21)], st[0]); L([(-6, -11), (-12, -5.5), (-6, 0)], te[0]); L([(6, -11), (12, -5.5), (6, 0)], te[0])
    elif kind == "cloud": cloud(sy[1]); R(-8, 0, 20, 5, sy[0], 2.5); R(-8, 8, 13, 5, sy[0], 2.5)
    elif kind == "spark": P([(0, -30), (6, -7), (28, 0), (6, 7), (0, 30), (-6, 7), (-28, 0), (-6, -7)], sa[1]); P([(0, -16), (4, -4), (15, 0), (4, 4), (0, 16), (-4, 4), (-15, 0), (-4, -4)], sa[0]); P([(22, -28), (24, -21), (31, -19), (24, -17), (22, -10), (20, -17), (13, -19), (20, -21)], co[1])
    elif kind == "data":
        for i, c in enumerate((gr[0], gr[1], gr[0])):
            b = 14 - i * 15; R(-23, b - 7, 46, 14, c, 6); O(-14, b, 1.9, pa[1])
        E_(x, y - 22 * k, 22 * k, 5 * k, gr[1])
    elif kind == "photo": R(-27, -23, 54, 46, pa[1], 5); R(-23, -19, 46, 38, sy[1], 3); O(11, -9, 5.5, sa[1]); P([(-23, 17), (-8, -4), (4, 9), (11, 2), (23, 15), (23, 19), (-23, 19)], gr[0])
    elif kind == "shield": P([(0, -30), (24, -21), (22, 6), (0, 30), (-22, 6), (-24, -21)], te[0], stroke_linejoin="round"); P([(0, -23), (17, -16), (16, 4), (0, 22), (-16, 4), (-17, -16)], te[1]); L([(-8, 0), (-2, 7), (9, -8)], te[0], 4)
    elif kind == "gauge": O(0, 2, 27, sa[1]); O(0, 2, 20, pa[1]); L([(0, 2), (9, -9)], co[0], 4); O(0, 2, 4, d); [O(15 * math.cos(q), 2 - 15 * math.sin(q), 1.8, sa[0]) for q in (0, .8, 1.57, 2.35, 3.14)]
    elif kind == "card": R(-30, -20, 60, 40, co[1], 6); R(-30, -11, 60, 9, co[0], 0); R(-23, 6, 17, 6, pa[1], 2)
    elif kind == "chat": R(-30, -24, 42, 28, te[1], 9); P([(-20, 2), (-8, 2), (-21, 12)], te[1]); [O(-19 + 10 * i, -10, 2.6, te[0]) for i in range(3)]; R(-6, -2, 36, 24, co[1], 8); P([(12, 20), (23, 20), (24, 29)], co[1]); R(2, 5, 20, 4, co[0], 2); R(2, 12, 12, 4, co[0], 2)
    elif kind == "ear": O(0, -12, 14, co[1]); R(-14, -12, 28, 22, co[1], 13); R(-3, 16, 6, 12, st[0], 2); R(-13, 26, 26, 5, st[0], 2.5); [R(-8, -15 + 8 * i, 16, 3.5, co[0], 1.7) for i in range(3)]
    elif kind == "sound": P([(-28, -9), (-16, -9), (-2, -21), (-2, 21), (-16, 9), (-28, 9)], sa[0], stroke_linejoin="round"); [L([(5 + 9 * i, -8 - 5 * i), (10 + 11 * i, 0), (5 + 9 * i, 8 + 5 * i)], sa[1], 4) for i in range(2)]
    elif kind == "face": E_(x, y - 3 * k, 25 * k, 28 * k, BROWN[0]); R(-25, 0, 50, 25, BROWN[0], 8); R(-6, 10, 12, 16, sk[0], 3); E_(x, y, 17 * k, 21 * k, sk[1]); P([(-17, -6), (-9, -20), (12, -20), (17, -6), (4, -13)], BROWN[0]); O(-6, 0, 2.2, d); O(6, 0, 2.2, d); E_(x, y + 11 * k, 5 * k, 2.8 * k, co[0])
    elif kind == "statue": E_(x, y - 9 * k, 14 * k, 17 * k, st[1]); R(-5, 4, 10, 12, st[0], 3); P([(-24, 28), (-20, 15), (-6, 11), (6, 11), (20, 15), (24, 28)], st[1], stroke_linejoin="round"); O(-5, -9, 1.6, st[0]); O(5, -9, 1.6, st[0])
    elif kind == "scissors": [s.circle(x + a * k, y + 17 * k, 7 * k, None, co[0], 4.5 * k) for a in (-13, 13)]; L([(-9, 11), (11, -26)], st[0], 5); L([(9, 11), (-11, -26)], st[1], 5); O(0, -6, 2.6, d)
    elif kind == "brush": L([(24, -26), (2, -1)], wo[0], 7); P([(-2, -7), (8, 3), (0, 14), (-20, 24), (-15, 4)], co[1]); P([(-10, 5), (-2, 12), (-20, 24)], co[0]); L([(6, -6), (-1, 1)], st[0], 9)
    elif kind == "bones": [(O(a, b, 5.5, c), O(a + e, b + f, 5.5, c), L([(a, b), (a + e, b + f)], c, 6)) for a, b, e, f, c in ((0, -24, 0, 20, sa[1]), (-4, -4, -20, 6, sa[0]), (4, -4, 20, 6, sa[0]), (-3, 2, -8, 24, sa[1]), (3, 2, 8, 24, sa[1]))]
    elif kind == "cube": P([(0, -29), (26, -15), (0, -1), (-26, -15)], co[1]); P([(-26, -15), (0, -1), (0, 29), (-26, 14)], co[0]); P([(26, -15), (0, -1), (0, 29), (26, 14)], sa[1])
    elif kind == "ruler": R(-31, -11, 62, 22, sa[1], 4); [R(-25 + 8 * i, -11, 2.4, 12 if i % 2 == 0 else 7, sa[0], 1) for i in range(7)]
    elif kind == "book": P([(0, -18), (-29, -22), (-29, 17), (0, 22)], gr[1]); P([(0, -18), (29, -22), (29, 17), (0, 22)], gr[0]); [L([(-23, -11 + 9 * i), (-7, -8 + 9 * i)], gr[0], 2.6) for i in range(3)]; [L([(7, -8 + 9 * i), (23, -11 + 9 * i)], gr[1], 2.6) for i in range(3)]
    elif kind == "rules": R(-21, -28, 42, 56, pa[1], 5); R(-21, -28, 42, 8, pa[0], 4); [(L([(-15, -9 + 13 * i), (-12, -6 + 13 * i), (-7, -12 + 13 * i)], gr[0], 3), R(-2, -11 + 13 * i, 16, 4, st[0], 2)) for i in range(3)]
    elif kind == "gear": [P([(q * math.cos(a + e), q * math.sin(a + e)) for q, e in ((20, -.2), (30, -.13), (30, .13), (20, .2))], st[0]) for a in (i * math.pi / 4 for i in range(8))]; O(0, 0, 22, st[0]); O(0, 0, 15, st[1]); O(0, 0, 6.5, st[0])
    elif kind == "coin": O(0, 0, 27, sa[0]); O(0, 0, 21, sa[1]); L([(-11, 6), (-4, -2), (2, 3), (11, -9)], sa[0], 4)
    elif kind == "medal": P([(-15, -30), (-2, -30), (7, 0), (-7, 2)], te[0]); P([(15, -30), (2, -30), (-7, 0), (7, 2)], te[1]); O(0, 11, 19, sa[0]); O(0, 11, 14, sa[1]); P([((9 if i % 2 == 0 else 4) * math.sin(i * math.pi / 5), 11 - (9 if i % 2 == 0 else 4) * math.cos(i * math.pi / 5)) for i in range(10)], sa[0])
    elif kind == "house": P([(0, -29), (31, -3), (-31, -3)], co[0], stroke_linejoin="round"); R(-22, -4, 44, 31, pa[1], 3); R(-6, 8, 13, 19, wo[0], 3); R(-17, 4, 8, 8, sy[1], 2); R(11, 4, 8, 8, sy[1], 2)
    elif kind == "flower":
        for a in (-38, 38, 0): c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); P([(u * c - v * z, 8 + u * z + v * c) for u, v in ((0, 0), (-9, -14), (-7, -27), (0, -37), (7, -27), (9, -14))], PETAL[1] if a else "#b49af5", stroke_linejoin="round")
        L([(0, 8), (0, 29)], gr[0], 4); L([(0, 27), (-14, 12)], gr[1], 4)
    else: raise ValueError(f"no drawing for {kind!r}")


def architecture(nodes, edges, rowgap=0):
    """nodes: {id: (thing, name, note, column, row)}; edges: [(a, b)] or [(a, b, "why")]. On phones columns become rows."""
    def draw(s):
        nc, nr = (max(v[i] for v in nodes.values()) + 1 for i in (3, 4)); K = 1 if s.mobile else 1.12
        across, along = (nr, nc) if s.mobile else (nc, nr); cw, ch = s.w / across, s.h / along; at = {}
        for i, (kind, name, note, c, r) in nodes.items():
            a, b = (r, c) if s.mobile else (c, r); x, y = cw * (a + .5), ch * (b + .5) - 22; at[i] = x, y
        for a, b, *why in edges:
            (x0, y0), (x1, y1) = at[a], at[b]; side = (abs(y1 - y0) < 9 or not s.mobile) and abs(x1 - x0) > 9; e = 42 * K
            if side: g = 1 if x1 > x0 else -1; p, q = (x0 + g * e, y0), (x1 - g * e, y1); m = (q[0] - p[0]) / 2; c1, c2 = (p[0] + m, p[1]), (q[0] - m, q[1]); tip = [(q[0] - 7 * g, q[1] - 5), q, (q[0] - 7 * g, q[1] + 5)]
            else: g = 1 if y1 > y0 else -1; p, q = (x0, y0 + (76 * K if g > 0 else -36 * K)), (x1, y1 - (38 * K if g > 0 else -76 * K)); m = (q[1] - p[1]) / 2; c1, c2 = (p[0], p[1] + m), (q[0], q[1] - m); tip = [(q[0] - 5, q[1] - 7 * g), q, (q[0] + 5, q[1] - 7 * g)]
            s.path(f"M{p[0]:.1f} {p[1]:.1f}C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {q[0]:.1f} {q[1]:.1f}", None, "dim", 1.8, stroke_linecap="round"); s.path(tip, None, "dim", 1.8, stroke_linecap="round", stroke_linejoin="round")
            if why: say(s, why[0], (p[0] + q[0]) / 2 + (0 if side else 8), (p[1] + q[1]) / 2 - (8 if side else -4), 13, "dim", "body", "middle" if side else "start")
        for i, (kind, name, note, c, r) in nodes.items():
            x, y = at[i]; thing(s, kind, x, y, K); say(s, name, x, y + 53 * K, 15, "ink", "bold", "middle", limit=cw - 8); say(s, note, x, y + 53 * K + 18, 13, "dim", "body", "middle", limit=cw - 6)
    return draw


TAGS = {}      # (folder, name) -> the tag for the README


def save(draw, name, size, mobile, label, out="art"):
    """Light and dark page, desktop and phone."""
    TAGS[out, name] = tag = render(draw, name, THEMES, size, out, label, mobile); return tag


def pic(src, name, label, width=860, out="art"):
    """A real screenshot, exactly as it is."""
    TAGS[out, name] = tag = f'<img src="{src}" width="{width}" alt="{escape(label, quote=True)}">'; return tag


def bars(title, note, rows, top, fmt, mark=None):
    """rows: (name, value, colour). mark: (value, words) draws a dashed limit."""
    def draw(s):
        say(s, title, 4, 30, 18 if s.mobile else 21, "ink", "bold", limit=s.w - 8); y = 66
        if note: say(s, note, 4, 54, 14, "dim"); y = 90
        x0 = 4 if s.mobile else 330 if max(len(r[0]) for r in rows) > 22 else 190; full = s.w - x0 - 84; y0 = y
        for name, v, c in rows:
            say(s, name, 4, y - 7 if s.mobile else y + 14, 15); w = max(full * v / top, 10); s.rect(x0, y, w, 18, c[0], min(9, w / 2)); say(s, fmt(v), x0 + w + 10, y + 14, 15, "ink", "bold"); y += 58 if s.mobile else 40
        if mark: x = x0 + full * mark[0] / top; s.line(x, y0 - 6, x, y - 10, "dim", 1.5, dash="4 4"); say(s, mark[1], x, y + 8, 14, "dim", "body", "end" if s.mobile else "middle")
    return draw
