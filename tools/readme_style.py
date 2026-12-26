# ruff: noqa
"""The look of all my READMEs: a violet night, one warm spotlight, and a subject made of dots.

Needs readmath (github.com/cigdem-gokdas/readmath): READMATH=/path/to/readmath/skills/readmath/scripts
"""
import copy, math, os, sys
from pathlib import Path
sys.path.insert(0, os.environ["READMATH"])
from readmath import maths as M, parts, render, themes
from readmath import type as ty

NIGHT, LAMP, CREAM, LILAC = "#1b1036", "#ffc861", "#fff6e4", "#d5c8f2"
SAFFRON, GREEN = ("#ffb02e",), ("#2f8a6a", "#6fd3a8")
PETAL, DEEP, SKIN = ("#7d5be0", "#c9b2ff"), ("#4d35a0", "#9a7cf0"), ("#e8b48a", "#ffdcbc")
INK, PAPER = (NIGHT,), ("#fff1cf",)
INKS = (PETAL, SAFFRON, DEEP, GREEN, SKIN, INK, PAPER)      # colour numbers for every subject
THEME = themes("#7a4de0", accent="#ffb02e", fonts="art")["dark"]
STAGE = copy.copy(THEME); STAGE.bg, STAGE.panel, STAGE.line = NIGHT, "#2a1c50", "#6d5aa8"      # diagrams and charts on the night


def night(s): s.rect(0, 0, s.w, s.h, NIGHT, 22)


def lamp(s, box, delay=0):
    """The spotlight: a cone of light and the round pool it makes on the floor."""
    x, y, w, h = box; c, floor = x + w / 2, y + h - 12
    s.style("@keyframes lamp{0%{opacity:0}30%{opacity:.8}45%{opacity:.2}}.lamp{animation:lamp .9s ease-out backwards}")
    with s.group(class_="lamp", style=f"animation-delay:{delay}s"):
        s.path([(c - w * .13, 0), (c + w * .13, 0), (c + w * .5, floor), (c - w * .5, floor)], LAMP, close=True, opacity=.1)
        s.path([(c + w * .52 * math.cos(i * math.pi / 30), floor + 11 * math.sin(i * math.pi / 30)) for i in range(60)], LAMP, close=True, opacity=.16)


def dots(s, make, box, cell=4.6, frames=1, delay=.5, step=.16):
    """Print a subject as dots. make(t) goes from 0 to 1; with frames > 1 it grows on stage and stays finished."""
    s.style("@keyframes on{0%,99.9%{opacity:1}to{opacity:0}}@keyframes off{0%,99.9%{opacity:0}}.on{opacity:0;animation:on 1s}.off{animation:off 1s backwards}")
    for i in range(frames):
        last = i == frames - 1; t = 1 if last else i / (frames - 1)
        css = f"animation-duration:{delay + i * step:.2f}s" if last else f"animation-duration:{step}s;animation-delay:{delay + i * step:.2f}s"
        with s.group(class_="off" if last else "on", style=css): M.draw_halftone(s, make(t), box, cell=cell, colors=INKS, paper=NIGHT)


def words(s, title, line, x, y, limit, note=""):
    s.text(title, x, y, 44, CREAM, "display", limit=limit, on=NIGHT); y += 40
    for ln in ty.wrap(line, 17, s.face("body"), limit): s.text(ln, x, y, 17, LILAC, on=NIGHT); y += 26
    if note: s.text(note, x, y + 14, 14, SAFFRON[0], limit=limit, on=NIGHT)


def hero(title, line, make, note="", frames=1):
    """The cover of every README: words on the left, the subject on stage. On phones the stage is on top."""
    def draw(s):
        night(s); box = (70, 10, 300, 300) if s.mobile else (520, 8, 280, 284)
        lamp(s, box); dots(s, make, (box[0] + 8, box[1], box[2] - 16, box[3] - 6), frames=frames)
        words(s, title, line, *((28, 372, 384) if s.mobile else (40, 122, 440)), note)
    return draw


def shot(png, line, big=False, ratio=.625):
    """A real screenshot on the stage, with one line that says what happens on it."""
    def draw(s):
        night(s); m = 20 if big else 14; size = 17 if big else 15
        parts.frame(s, (m, m, s.w - 2 * m, (s.w - 2 * m) * ratio), png, "plain", limit_kb=400)
        s.text(line, m + 4, s.h - (18 if big else 15), size, CREAM, limit=s.w - 2 * m - 8, on=NIGHT)
    return draw


def pic(src, name, line, label, ratio=.625, wide=True, out="art"):
    """Frame a real picture. ratio is its height divided by its width."""
    size = (860, round(820 * ratio + 68)) if wide else (424, round(396 * ratio + 46))
    return save(shot(src, line, wide, ratio), name, size, (440, round(400 * ratio + 62)) if wide else None, label, out)


def diagram(nodes, edges, **k):
    def draw(s):
        s.t = STAGE; night(s); parts.flow(s, (22, 22, s.w - 44, s.h - 44), nodes, edges, **k)
    return draw


def save(draw, name, size, mobile, label, out="art"):
    """One night for light and dark pages, so two files: desktop and phone."""
    render(draw, name, {"dark": THEME}, size, out, label, mobile)
    for tail in ("", "-mobile") if mobile else ("",): Path(out, f"{name}{tail}-dark.svg").replace(Path(out, f"{name}{tail}.svg"))
    from html import escape
    if not mobile: return f'<img src="{out}/{name}.svg" width="{size[0]}" alt="{escape(label, quote=True)}">'
    return f'<picture>\n  <source media="(max-width: 600px)" srcset="{out}/{name}-mobile.svg">\n  <img src="{out}/{name}.svg" width="{size[0]}" alt="{escape(label, quote=True)}">\n</picture>'
