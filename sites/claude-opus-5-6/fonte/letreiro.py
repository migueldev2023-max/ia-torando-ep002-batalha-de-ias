"""Letreiro vetorial (sobreposições unidas) e fontes reduzidas. Requer fonttools, skia-pathops e brotli."""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools import subset

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(R, "_trabalho")
CAR = "".join(chr(c) for c in list(range(32, 127)) + list(range(0xA0, 0x100))) + "–—‘’“”•…·"
for a, b in (("GrenzeGotisch.ttf", "grenze-gotisch.woff2"), ("Piazzolla.ttf", "piazzolla.woff2")):
    f = TTFont(os.path.join(T, a))
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "liga", "calt", "mark", "mkmk", "ccmp", "locl", "onum", "lnum", "tnum"]
    s = subset.Subsetter(o); s.populate(text=CAR); s.subset(f)
    f.flavor = "woff2"; f.save(os.path.join(R, "assets", "fontes", b))
f = instantiateVariableFont(TTFont(os.path.join(T, "GrenzeGotisch.ttf")), {"wght": 500}, overlap=OverlapMode.REMOVE)
gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
for palavra in ("Véspera", "Oca"):
    x, p, bb = 0, SVGPathPen(gs, lambda v: str(round(v))), BoundsPen(gs)
    for c in palavra:
        g = cm[ord(c)]
        for pen in (p, bb):
            gs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
        x += hm[g][0]
    print(palavra, [round(v) for v in bb.bounds]); open(os.path.join(T, palavra[0] + ".txt"), "w").write(p.getCommands())
