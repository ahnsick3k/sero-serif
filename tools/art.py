"""Construct the cover from outlines of S at successive weight and width positions."""

from pathlib import Path
from math import sin, pi
from copy import deepcopy
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform

root = Path(__file__).resolve().parents[1] / "docs"
f = TTFont(root / "fonts/SeroSerif-VF.ttf")
name = f.getBestCmap()[ord("S")]
glyph = f["glyf"][name]
tuples = f["gvar"].variations[name]
paths = []
for n in range(52):
    t = n / 51
    w = 100 + 800 * t
    a = max(0, (400 - w) / 300)
    b = max(0, (w - 400) / 500)
    x = 1 - t
    g = deepcopy(glyph)
    coords = GlyphCoordinates(g.coordinates)
    for tup, amount in zip(tuples, [a, b, x, a * x, b * x]):
        diff = GlyphCoordinates(tup.coordinates[:-4])
        diff *= amount
        coords += diff
    g.coordinates = coords
    pen = SVGPathPen(None, ntos=lambda x: str(round(x, 1)))
    tr = (
        Transform()
        .translate(427 + (t - 0.5) * 241, 460 + (t - 0.5) * 82)
        .rotate((t - 0.5) * 0.62 - 0.14)
        .scale(1.26, -0.99)
        .translate(-211, -378)
    )
    g.draw(TransformPen(pen, tr), f["glyf"])
    paths.append('<path d="' + pen.getCommands() + '"/>')
(root / "assets" / "form.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 920" fill="none" stroke="#a32f22" stroke-width="1.36">'
    + "\n".join(paths)
    + "</svg>"
)
