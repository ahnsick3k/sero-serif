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
