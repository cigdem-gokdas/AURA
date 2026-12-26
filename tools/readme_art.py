# ruff: noqa
"""Draws the README pictures: READMATH=<readmath>/skills/readmath/scripts python3 tools/readme_art.py"""
from readme_style import *
from readmath.maths import Scene, box, ellipse, polygon, segment


def scale(t=1):
    """A balance: a coin on one side, a shield on the other. The shield wins."""
    s = Scene((-1.05, -1.0, 1.05, .92), gap=.03); a = math.radians(-14 + 26 * t); r = .72; top = (0, .56)
    s.put(box(.86, .12, 0, -.9, .05), 2, .1); s.put(box(.5, .1, 0, -.78, .04), 0, .08)
    s.put(box(.15, 1.3, 0, -.09, .03), 2, .06)
    ends = [(k * r * math.cos(a), top[1] - k * r * math.sin(a)) for k in (-1, 1)]
    s.put(segment(*ends[0], *ends[1], .045), 1, .07); s.put(ellipse(.1, .1, *top), 1, .08); s.put(ellipse(.05, .09, 0, .72), 1, .06)
    for (x, y), side in zip(ends, "cs"):
        py = y - .72
        for d in (-.28, .28): s.put(segment(x, y, x + d, py, .014), 6, .03, gap=0)
        s.put(box(.66, .08, x, py - .03, .04), 1, .07)
        if side == "c":
            s.put(ellipse(.19, .19, x, py + .2), 1, .12); s.put(ellipse(.1, .1, x, py + .2), 6, .08)
        else:
            s.put(polygon([(x - .2, py + .44), (x, py + .5), (x + .2, py + .44), (x + .17, py + .16), (x, py + .02), (x - .17, py + .16)]), 0, .14)
    return s


save(hero("AURA", "A trading agent that has to prove every trade before it is allowed to place one.", scale, "26 checks before every order", frames=5), "hero", (860, 300), (440, 530),
     "AURA. A trading agent that has to prove every trade before it is allowed to place one. 26 checks before every order. A balance made of dots with a coin on one side and a heavier shield on the other.")
pic("docs/pipeline.jpg", "pipeline", "One idea, followed from the market to the decision. Here risk said no.", "AURA dashboard: BTC-USDT is selected over ETH-USDT, seven of nine steps ran and the risk step rejected the trade because the spread was too wide", 1760 / 2300)
pic("docs/risk.jpg", "risk", "The language model may object. Only the rules can approve.", "Market Critic with a counter-argument beside the pre-trade risk certificate that ends in entry rejected", 1160 / 2300, False)
pic("docs/evidence.jpg", "evidence", "Every tool call and every reason is on record.", "Trace of exchange tool calls and the decision record, ending with execution not called", 1220 / 2300, False)
save(diagram({"m": ("Market", "OKX, read only", "outside"), "f": ("Score", "12 pairs, 0 to 100"), "c": ("Critic", "language model"), "r": ("Risk", "26 checks", "main"), "e": ("Order", "spot, long only"), "p": ("Protection", "every 7 s")},
             [("m", "f"), ("f", "c"), ("c", "r"), ("r", "e"), ("e", "p")]), "flow", (860, 160), (440, 640),
     "Market data is read, up to 12 pairs are scored, a language model criticises the best one, 26 risk checks decide, only then an order is sent, and open positions are protected every seven seconds")
