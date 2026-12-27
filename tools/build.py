from pathlib import Path
import ctypes as ct, sys, subprocess, tempfile
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
import os

os.chdir(Path(__file__).resolve().parent)
tmp = tempfile.TemporaryDirectory()
lib = tmp.name + "/outline.so"
subprocess.run(
    ["c++", "-std=c++17", "-O3", "-shared", "-fPIC", "contour.cpp", "-o", lib],
    check=True,
)
engine = ct.CDLL(lib)
shape = engine.shape


def fit(ends, row, stem, parts, target):
    return engine.fit(
        len(ends),
        (ct.c_int * len(ends))(*ends),
        (ct.c_int * (2 * len(row)))(*(z for p in row for z in p)),
        stem,
        parts,
        target,
    )


shape.restype = None
proof = (
    "가나다라마바사아자차카타파하 서울의 여백 시간과 공간 한글 글꼴 고운바탕 세로 사랑하는 마음이 아름다운 계절 맑은 햇살 값 꽃 빛 삶 흙 뚫 쀍 뷁 꽉 꿇 뺨 뿔 쌓 읽 힣 옳 뼈 쫓 쟁 떡 햇 잎 닿 왜 왼 손 끝 얇 굵 별 헤는 밤 봄날 우리 사이, 인스트루먼트 세리프 그리고 새로운 시작 나만의 작은 이야기"
    + "".join(chr(i) for i in range(32, 127))
)
proof += " 타이포그래피 활자 조용히 피어나는 새벽 고요의 언어 흔들리는 꽃들과 바람 비밀 맑은 밝은 넓은 젊은 없앴 읊다 앉다 괜찮아 너에게 닿기를 모든 순간을 기억해 차분한 문장 숲을 걷다 겨울 저녁 봄날 초여름 아름다움 빗소리 동해물과 백두산이 마르고 닳도록 오늘이라면 한강 좋아요 달이 뜨는 밤 너와 나의 마음 사이로 사람들 노을 윤슬 함께 꿈을 꾸다 첫눈이 내리던 날 깊고 푸른 바다"
proof += "랄락랆랇랖랏ᄅ힐한글"
proof += "라래랴럐러레려례로롸뢔뢰료루뤄뤠뤼류르릐리락란랄람랍랑린릴림립링럭런럴럼럽렁렉렌렐렘렙렝자리"
proof += "".join(chr(ord("럐") + i) for i in range(28))
quick = "--proof" in sys.argv
from forms import remake, stats

f = TTFont("source/GowunBatang-Regular.ttf")
for tag in ["DSIG", "vhea", "vmtx"]:
    if tag in f:
        del f[tag]
if quick:
    sub = subset.Subsetter()
    sub.populate(text=proof)
    sub.subset(f)
# Replace basic Latin with a separate group of display outlines.
ins = TTFont("source/InstrumentSerif-Regular.ttf")
latin = ins.getGlyphSet()
order = f.getGlyphOrder()[:]
for cp in range(33, 127):
    name = "display%04X" % cp
    source = ins.getBestCmap()[cp]
    pen = DecomposingRecordingPen(latin)
    latin[source].draw(pen)
    tt = TTGlyphPen(None)
    pen.replay(TransformPen(tt, Transform(1.05, 0, 0, 1.05, 0, 0)))
    g = tt.glyph()
    g.recalcBounds(f["glyf"])
    f["glyf"][name] = g
    f["hmtx"][name] = (round(latin[source].width * 1.05), g.xMin)
    order.append(name)
    for table in f["cmap"].tables:
        if table.isUnicode() and hasattr(table, "cmap") and cp in table.cmap:
            table.cmap[cp] = name
f.setGlyphOrder(order)
f["hmtx"][f.getBestCmap()[32]] = (207, 0)
from latin import install_pairs

install_pairs(f, ins)
names = f["name"]
names.names = []
for key, val in {
    0: "Copyright 2021 The Gowun Batang Project Authors (https://github.com/yangheeryu/Gowun-Batang)\nCopyright 2022 The Instrument Serif Project Authors (https://github.com/Instrument/instrument-serif)",
    1: "Sero Serif",
    2: "Regular",
    3: "0.330;NONE;SeroSerif-Regular",
    4: "Sero Serif Regular",
    5: "Version 0.330",
    6: "SeroSerif-Regular",
    9: "Original designs by Yanghee Ryu and Rodrigo Fuenzalida. Adapted for Sero Serif.",
    10: "Independent condensed variable display typeface. Based on Gowun Batang and Instrument Serif.",
    13: "Licensed under the SIL Open Font License, Version 1.1. See the accompanying OFL text.",
    14: "https://openfontlicense.org",
}.items():
    names.setName(val, key, 3, 1, 1033)
for key, val in {1: "세로 세리프", 2: "Regular", 4: "세로 세리프 Regular"}.items():
    names.setName(val, key, 3, 1, 1042)
f["head"].fontRevision = 0.33
f["OS/2"].achVendID = "NONE"
f["OS/2"].sCapHeight = 756
f["OS/2"].sxHeight = 536
f["hhea"].ascent = 1000
f["hhea"].descent = -300
weights = [
    "Thin",
    "ExtraLight",
    "Light",
    "Regular",
    "Medium",
    "SemiBold",
    "Bold",
    "ExtraBold",
    "Black",
]
inst = [
    dict(location=dict(wght=i * 100, wdth=100), stylename=w)
    for i, w in enumerate(weights, 1)
]
fb = FontBuilder(font=f)
fb.setupFvar([("wght", 100, 400, 900, "Weight"), ("wdth", 80, 100, 100, "Width")], inst)
buildStatTable(
    f,
    [
        dict(
            tag="wght",
            name="Weight",
            values=[
                dict(value=i * 100, name=w, flags=2 if i == 4 else 0)
                for i, w in enumerate(weights, 1)
            ],
        ),
        dict(
            tag="wdth",
            name="Width",
            values=[
                dict(value=80, name="Narrow"),
                dict(value=100, name="Normal", flags=2),
            ],
        ),
    ],
)
f["gvar"] = newTable("gvar")
variations = f["gvar"].variations = {}
lo = (-1, -1, 0)
hi = (0, 1, 1)
regions = [
    dict(wght=lo),
    dict(wght=hi),
    dict(wdth=lo),
    dict(wght=lo, wdth=lo),
    dict(wght=hi, wdth=lo),
]
kor = {
    n
    for c, n in f.getBestCmap().items()
    if (0xAC00 <= c <= 0xD7A3 or 0x3130 <= c <= 0x318F or 0x1100 <= c <= 0x11FF)
}
cpmap = {n: c for c, n in f.getBestCmap().items()}
glyf = f["glyf"]
for idx, name in enumerate(order):
    g = glyf[name]
    if g.numberOfContours <= 0:
        continue
    g.removeHinting()
    kind = 1 if name in kor else 2 if name.startswith("display") else 0
    if not kind:
        continue
    n = len(g.coordinates)
    ar = ct.c_int
    out = (ar * (12 * n))()
    shape(
        g.numberOfContours,
        (ar * g.numberOfContours)(*g.endPtsOfContours),
        (ar * (n * 2))(*map(int, g.coordinates._a)),
        bytes(g.flags),
        kind,
        out,
    )
    advance = f["hmtx"][name][0]
    raw = [
        list(zip(out[k : k + 2 * n : 2], out[k + 1 : k + 2 * n : 2]))
        for k in range(0, 12 * n, 2 * n)
    ]
    if kind == 1:
        raw = remake(cpmap[name], g, raw, fit)
    ms = []
    for j in range(6):
        xs, ys = zip(*raw[j])
        scale = ((0.725, 0.58) if kind == 1 else (1, 0.90))[j // 3]
        aw = round(advance * scale)
        pad = (1, -3, 13)[j % 3] if kind == 1 else (5, -1, 27)[j % 3]
        dx = pad + max(0, 21 - min(xs)) if kind == 1 else pad
        aw = max(aw + 2 * pad, max(xs) + dx + 22) if kind == 1 else aw + 2 * pad
        ms.append(
            [(x + dx, y) for x, y in zip(xs, ys)] + [(0, 0), (aw, 0), (0, 0), (0, 0)]
        )
    g.coordinates = GlyphCoordinates(ms[0][:-4])
    g.recalcBounds(glyf)
    f["hmtx"][name] = (ms[0][-3][0], g.xMin)
    vs = []
    for j, reg in enumerate(regions, 1):
        if j <= 3:
            delta = [(x - a, y - b) for (x, y), (a, b) in zip(ms[j], ms[0])]
        else:
            delta = [
                (x - a - u + p, y - b - v + q)
                for (x, y), (a, b), (u, v), (p, q) in zip(
                    ms[j], ms[3], ms[j - 3], ms[0]
                )
            ]
        vs.append(TupleVariation(reg, delta))
    variations[name] = vs
    if idx % 2000 == 0:
        print(idx, flush=True)
f["OS/2"].recalcAvgCharWidth(f)
print(stats, flush=True)
f.recalcTimestamp = False
f.save("proof.ttf" if quick else "../docs/fonts/SeroSerif-VF.ttf")
