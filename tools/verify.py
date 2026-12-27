from PIL import ImageFont, Image, ImageDraw
from fontTools.ttLib import TTFont
from pathlib import Path

p = str(Path(__file__).resolve().parents[1] / "docs/fonts/SeroSerif-VF.ttf")
f = TTFont(p)
cm = f.getBestCmap()
assert all(
    cp in cm and len(f["gvar"].variations.get(cm[cp], [])) == 5
    for cp in range(0xAC00, 0xD7A4)
)


def sample(size, w, x):
    ft = ImageFont.truetype(p, size)
    ft.set_variation_by_axes([w, x])
    return ft


for w, x in [(100, 80), (400, 100), (900, 80), (900, 100), (537, 87)]:
    ft = sample(64, w, x)
    for k in range(0xAC00, 0xD7A4):
        assert ft.getmask(chr(k)).getbbox(), (k, w, x)
    print(w, x, "11172 OK", ft.getlength("가나다라마"), flush=True)
print(
    "Axis definitions",
    [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in f["fvar"].axes],
)
for x in (80, 84, 90, 100):
    areas = []
    for w in range(100, 901, 100):
        ft = sample(92, w, x)
        ink = sum(bytes(ft.getmask("아름다운 글자, 서울의 밤. Sero Serif 0123456789")))
        areas.append(ink)
    assert areas == sorted(areas)
    print(x, areas)


def check_yae(w, x):
    """Both bridges must meet both pillars without filling the counter."""
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.pens.pointInsidePen import PointInsidePen

    glyphs = f.getGlyphSet(location={"wght": w, "wdth": x})
    for cp in range(ord("럐"), ord("럐") + 28):
        pen = RecordingPen()
        glyphs[cm[cp]].draw(pen)
        contours = []
        for op, coords in pen.value:
            if op == "moveTo":
                contours.append([])
            contours[-1].extend(coords)
        # The two pillars are followed by two horizontal bridges.
        i = (
            next(i for i, pts in enumerate(contours) if max(y for _, y in pts) > 790)
            - 1
        )
        lower, upper = contours[i + 2 : i + 4]
        assert len(lower) == len(upper) == 4, (chr(cp), w, x)
        mid = (lower[1][1] + upper[0][1]) / 2
        for y, filled in [
            (mid, False),
            (sum(v for _, v in lower) / 4, True),
            (sum(v for _, v in upper) / 4, True),
        ]:
            for frac in (0, 0.5, 1):
                # Bridge endpoints coincide with the centres of the stems.
                u = lower[0][0] + frac * (lower[2][0] - lower[0][0])
                test = PointInsidePen(None, (u, y))
                pen.replay(test)
                assert test.getResult() == (filled or frac != 0.5), (chr(cp), w, x)


for w in (100, 400, 537, 900):
    for x in (80, 84, 100):
        check_yae(w, x)
print("럐 and 27 final combinations OK")
