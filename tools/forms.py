"""Optical masters for isolated Hangul components. Coordinates in font units."""

from math import hypot
from collections import Counter

stats = Counter()
vowels = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
# Initial rieul beside a vertical vowel: (widen the rieul, shift the rest
# right) in normal-master units. The redrawn rieul inherits the source
# bounding box, already narrow beside a vowel, and the 0.725 condense plus
# unscaled stem weight crushes its counters; for ㅓㅔㅕㅖ the neighbour rule
# in pieces() also clips its right side. Widening alone would collide with
# the vowel, so the vowel (and, by less, any final) moves right with it.
RIEUL_OPEN = {
    "ㅏ": (20, 25),
    "ㅐ": (40, 65),
    "ㅑ": (20, 25),
    "ㅒ": (40, 75),
    "ㅓ": (20, 70),
    "ㅔ": (65, 65),
    "ㅕ": (20, 70),
    "ㅖ": (65, 65),
    "ㅣ": (20, 75),
}
# Complex vowels keep the rieul merged with the horizontal stroke, so the
# combined contour is stretched slightly and the right pillar shifts.
RIEUL_COMPLEX = {"ㅘ": 0, "ㅙ": 35, "ㅚ": 35, "ㅝ": 35, "ㅞ": 35, "ㅟ": 35, "ㅢ": 35}


def Y(y):
    return (y - 390) * 0.922 + 375


class Stroke:
    def __init__(s):
        s.p = []
        s.f = []

    def line(s, x, y):
        s.p.append((round(x), round(y)))
        s.f.append(1)

    def q(s, x, y, a, b):
        s.p.append((round(x), round(y)))
        s.f.append(0)
        s.line(a, b)

    def close(s):
        if s.p[-1] == s.p[0] and s.f[-1]:
            s.p.pop()
            s.f.pop()
        # Keep identical endpoint topology in all masters.
        return (s.p, s.f)


def oval(cx, cy, a, b, inner):
    # Quadratic octants, with extra tension in the counter as on a pen cut.
    s = Stroke()
    L = s.line
    Q = s.q
    u = 0.747 if inner else 0.717
    v = 0.723 if inner else 0.715
    k = 0.453 if inner else 0.428
    h = 0.481 if inner else 0.431
    L(cx, cy + b)
    Q(cx + k * a, cy + b, cx + u * a, cy + v * b)
    Q(cx + a, cy + h * b, cx + a, cy)
    Q(cx + a, cy - h * b, cx + u * a, cy - v * b)
    Q(cx + k * a, cy - b, cx, cy - b)
    Q(cx - k * a, cy - b, cx - u * a, cy - v * b)
    Q(cx - a, cy - h * b, cx - a, cy)
    Q(cx - a, cy + h * b, cx - u * a, cy + v * b)
    Q(cx - k * a, cy + b, cx, cy + b)
    p, f = s.close()
    if inner:
        p.reverse()
        f.reverse()
    return p, f


def pillar(cx, b, t, thick, hair, feet, bars=(), hand=1):
    # Concave flag, fine beak with softly bracketed foot. Bars drawn into spine.
    s = Stroke()
    L = s.line
    Q = s.q
    l = cx - thick / 2
    r = cx + thick / 2
    h = min(16, 4 + hair * 0.36)
    bracket = min(44, feet * 0.85 + 6)
    reach = feet * 1.13
    L(l, b + bracket)

    def arm(y, end, side):
        hh = hair * 0.50
        x = r if side > 0 else l
        d = abs(end - x)
        m = min(10, d * 0.15)
        z = min(30, d * 0.43)
        L(x, y + side * (hh + 6))
        Q(x, y + side * hh, x + side * m, y + side * hh)
        Q(end - side * z, y + side * hh, end - side * 8, y + side * (hh + 16))
        Q(end - side * 2, y + side * (hh + 20), end, y + side * (hh + 11))
        L(end, y - side * (hh - 1))
        Q(end, y - side * (hh + 3), end - side * 6, y - side * (hh + 3))
        Q(end - side * z, y - side * hh, x + side * m, y - side * hh)
        Q(x, y - side * hh, x, y - side * (hh + 6))

    if hand < 0:
        for y, end in sorted(bars):
            arm(y, end, -1)
    L(l, t - 73)
    Q(l, t - 48, l - reach * 0.8, t - 43)
    Q(l - reach, t - 42, l - reach, t - 37)
    L(l - reach, t - 37 + h * 0.45)
    Q(l - reach, t - 32 + h * 0.45, l - reach * 0.79, t - 31 + h * 0.45)
    Q(cx, t - 20 + h * 0.45, r - 9, t - 2)
    Q(r, t + 4, r, t - 6)
    if hand > 0:
        for y, end in sorted(bars, reverse=True):
            arm(y, end, 1)
    L(r, b + bracket)
    Q(r, b + h + 3, r + feet * 0.8, b + h)
    Q(r + feet, b + h - 1, r + feet, b + h * 0.48)
    Q(r + feet, b, r + feet * 0.78, b)
    L(l - feet * 0.78, b)
    Q(l - feet, b, l - feet, b + h * 0.48)
    Q(l - feet, b + h - 1, l - feet * 0.8, b + h)
    Q(l, b + h + 3, l, b + bracket)
    return s.close()


def rule(l, r, y, h):
    s = Stroke()
    L = s.line
    Q = s.q
    a = y + h * 0.5
    b = y - h * 0.5
    d = min((r - l) * 0.20, 70)
    L(l + 4, a + 10)
    Q(l + d * 0.6, a, l + d, a)
    L(r - d, a)
    Q(r - d * 0.45, a, r - 18, a + 24)
    Q(r - 12, a + 29, r - 9, a + 20)
    L(r, b + 3)
    Q(r + 1, b - 3, r - 9, b - 3)
    Q(r - d * 0.5, b, r - d, b)
    L(l + d, b)
    Q(l + d * 0.3, b, l + 21, b - 6)
    Q(l + 15, b - 7, l + 12, b - 1)
    L(l - 1, a + 3)
    Q(l - 3, a + 12, l + 4, a + 10)
    return s.close()


def rieul(l, r, b, t, w, h):
    s = Stroke()
    L = s.line
    Q = s.q
    mid = (b + t) * 0.5
    x = l + 13
    z = r - 12
    radius = min(w * 0.55, 28)
    h = min(h, (t - b) * 0.205)
    L(l + 2, t)
    Q(l + 30, t - 4, x + 42, t - 4)
    L(z - 18, t)
    Q(z, t + 1, z, t - 12)
    L(z, mid + h * 0.5 + 14)
    Q(z, mid + h * 0.5 + 6, z + 6, mid + h * 0.5)
    Q(z + 12, mid - h * 0.5, z - 1, mid - h * 0.5)
    L(x + w + 8, mid - h * 0.5)
    Q(x + w, mid - h * 0.5, x + w, mid - h * 0.5 - 9)
    L(x + w, b + h + radius)
    Q(x + w, b + h, x + w + radius, b + h)
    L(r - 43, b + h)
    Q(r - 21, b + h, r - 13, b + h + 20)
    Q(r - 8, b + h + 25, r - 6, b + h + 17)
    L(r, b + 6)
    Q(r, b, r - 8, b)
    L(x + radius, b)
    Q(x, b, x, b + radius)
    L(x, mid - h * 0.5 - 13)
    Q(x, mid - h * 0.5, l, mid + h * 0.5 - 4)
    Q(l - 3, mid + h * 0.5 + 2, l + 4, mid + h * 0.5 + 2)
    Q(x + 24, mid + h * 0.5, x + 38, mid + h * 0.5)
    L(z - w - 7, mid + h * 0.5)
    Q(z - w, mid + h * 0.5, z - w, mid + h * 0.5 + 7)
    L(z - w, t - h - 11)
    Q(z - w, t - h - 4, z - w - 9, t - h - 4)
    L(x + 29, t - h - 4)
    Q(l + 8, t - h - 10, l + 7, t - h - 4)
    L(l - 4, t - 5)
    Q(l - 5, t + 1, l + 2, t)
    return s.close()


def pieces(cp, g):
    if not 44032 <= cp <= 55203:
        return {}
    v = vowels[(cp - 44032) // 28 % 21]
    final = (cp - 44032) % 28
    initial = (cp - 44032) // 588
    data = []
    start = 0
    for stop in g.endPtsOfContours:
        p = g.coordinates[start : stop + 1]
        x, y = zip(*p)
        data.append((p, min(x), max(x), min(y), max(y)))
        start = stop + 1
    jobs = {}
    for i, (p, l, r, b, t) in enumerate(data):
        if i in jobs:
            continue
        # Separate, nested oval contours. Reject counters with long straight edges.
        if (
            10 <= len(p) <= 24
            and r - l > 160
            and t - b > 115
            and all(
                abs(x - l) < (r - l) * 0.17
                or abs(x - r) < (r - l) * 0.17
                or abs(y - t) < (t - b) * 0.17
                or abs(y - b) < (t - b) * 0.17
                for x, y in p
            )
        ):
            if any(
                abs(x - u) > 0.49 * (r - l) or abs(y - z) > 0.49 * (t - b)
                for (x, y), (u, z) in zip(p, p[1:] + p[:1])
            ):
                continue
            for j, (a, L, R, B, T) in enumerate(data):
                if (
                    10 <= len(a) <= 24
                    and 28 < L - l < 82
                    and 28 < r - R < 82
                    and 22 < B - b < 67
                    and 22 < t - T < 67
                ):
                    jobs[i] = ("o", (l, r, b, t, False))
                    jobs[j] = ("o", (l, r, b, t, True))
        if (
            v in "ㅐㅙ"
            and t > 824
            and r > 677
            and l > 295
            and t - b > 379
            and 61 <= len(p) <= 100
        ):
            cx = r - 34
            x1 = max(x for x, y in p if x < cx - 94 and y > t - 108) - 34
            low = min(y for x, y in p if x < cx - 80)
            top = max(y for x, y in p if x < cx - 100)
            zz = [
                y for x, y in p if x1 + 36 < x < cx - 36 and low + 103 < y < top - 121
            ]
            if len(zz) >= 2 and 120 < cx - x1 < 230 and max(zz) - min(zz) < 97:
                jobs[i] = ("pair", (x1, cx, low, b, top, t, (min(zz) + max(zz)) * 0.5))
        if (
            v in "ㅏㅑㅓㅕㅣㅘㅚㅝㅟㅢㅔㅖㅞ"
            and t > 812
            and t - b > 375
            and r >= 620
            and l > 300
            and len(p) < 92
        ):
            typ = {"ㅘ": "ㅏ", "ㅝ": "ㅓ"}.get(v, v)
            side = 1 if typ in "ㅏㅑ" else -1
            cx = max(x for x, y in p if y > t - 84) - 34
            arms = 2 if typ in "ㅑㅕ" else 1 if typ in "ㅏㅓ" else 0
            pts = [
                (x, y) for x, y in p if (x - cx) * side > 84 and b + 67 < y < t - 106
            ]
            if arms == 0 and r - l > 156:
                continue
            if arms > 0 and (len(pts) < 6 or r - l > 386):
                continue
            bars = []
            if arms:
                groups = [pts]
                if arms == 2:
                    mid = (min(y for x, y in pts) + max(y for x, y in pts)) / 2
                    groups = [
                        [(x, y) for x, y in pts if (y - mid) * d > 0] for d in [-1, 1]
                    ]
                for group in groups:
                    if not group:
                        break
                    X, Z = zip(*group)
                    if max(Z) - min(Z) > 108:
                        break
                    bars.append(
                        ((max(Z) + min(Z)) / 2, (max(X) if side > 0 else min(X)))
                    )
            if len(bars) == arms:
                jobs[i] = ("i", (cx, b, t, bars, side, v in "ㅔㅖㅞ"))
        if (r - l > 680 and t - b < 134 and v == "ㅡ") or (
            initial == 18 and r - l > 342 and t - b < 114 and b > 395 and t - b > 64
        ):
            jobs[i] = ("h", (l, r, (b + t) * 0.5))
        if len(p) in range(79, 122) and r - l > 225 and t - b > 160:
            if (final in (8, 9, 10, 11, 12, 13, 14, 15) and b < 0 and t < 377) or (
                initial == 5
                and b > 92
                and t > 650
                and r < 665
                and v in "ㅏㅐㅑㅒㅓㅔㅕㅖㅣ"
            ):
                if b < 0 and 9 <= final <= 15:
                    # Make room for the second jongseong, even when it leans left.
                    neighbours = [
                        L
                        for _, L, R, B, T in data
                        if L > l + 157 and T < 365 and R > r + 45
                    ]
                    if neighbours:
                        r = min(r, max(l + 237, min(neighbours) - 12))
                        l = max(36, l - 16)
                elif b > 0 and v in "ㅓㅕㅔㅖ":
                    neighbours = [
                        L for _, L, R, B, T in data if L > l + 230 and T > 750 and R > r
                    ]
                    if neighbours:
                        r = min(
                            r,
                            max(l + 277, min(neighbours) - (38 if v in "ㅔㅖ" else 4)),
                        )
                jobs[i] = ("ra" if cp == 0xB77C else "r", (l, r, b, t))
    stats.update(j[0] for j in jobs.values())
    return jobs


def draw(j, kind, args, widen=0):
    width = (0.725, 0.58)[j // 3]
    widen *= width / 0.725
    k = j % 3
    thick = (61, 16, 101)[k] * (0.94 if j >= 3 else 1)
    hair = (21, 10, 43)[k]
    if kind == "pair":
        a, c, b, d, t, u, *mids = args
        a = a * width + 3
        c = c * width + 7
        w = min(thick * 0.89, (c - a) * 0.705)
        ft = min((c - a - w) * 0.35, 17)
        p, f = pillar(a, Y(b) + 7, Y(t) - 2, w, hair, ft)
        q, g = pillar(c, Y(d) + 7, Y(u) - 2, w, hair, ft)
        parts = [(p, f), (q, g)]
        h = hair * 0.47
        for mid in mids:
            y = Y(mid)
            bridge = [
                (round(x), round(z))
                for x, z in [(a, y - h), (a, y + h), (c, y + h), (c, y - h)]
            ]
            parts.append((bridge, [1] * 4))
        return parts
    if kind == "o":
        l, r, b, t, inner = args
        cx = (l + r) * width / 2
        cy = Y((t + b) / 2)
        a = (r - l) * width * 0.496
        z = (t - b) * 0.462
        return oval(
            cx,
            cy,
            a - min(a * 0.585, thick * 1.04) * inner,
            z - min(z * 0.47, hair) * inner,
            inner,
        )
    if kind == "h":
        l, r, y = args
        return rule(l * width + 4, r * width - 4, Y(y) - 3, hair)
    if kind == "ra":
        from ra import ra

        l, r, b, t = args
        return ra(
            Stroke(),
            l * width + 6,
            r * width - (21, 15, 33)[k] + widen,
            Y(b) + 6,
            Y(t) - 10,
            thick * 0.89,
            hair,
        )
    if kind == "r":
        l, r, b, t = args
        return rieul(
            l * width + 6,
            r * width - (15 if b < 0 and r < 530 else 6) + widen,
            Y(b) + 6,
            Y(t) - 10,
            min((r - l) * width * 0.34, thick * 0.88),
            hair,
        )
    cx, b, t, bars, side, paired = args
    foot = (29, 25, 22)[k] * (0.56 if paired or b > 20 else 1)
    tip = (3, 3, 0)[k] if side > 0 else (18, 14, 30)[k]
    return pillar(
        cx * width + (2, 0, 7)[k],
        Y(b) + 10,
        Y(t) - 3,
        thick * (0.91 if paired else 1),
        hair,
        foot,
        [(Y(y), x * width - side * tip) for y, x in bars],
        side,
    )


def remake(cp, g, masters, fit):
    jobs = pieces(cp, g)
    if not jobs:
        return masters
    # Initial rieul opening (see RIEUL_OPEN). The initial contour itself is
    # redrawn wider; every other contour shifts right, tall vowel contours
    # by the full shift and finals by less so they stay centred.
    initial = (cp - 44032) // 588 if 44032 <= cp <= 55203 else -1
    vowel = vowels[(cp - 44032) // 28 % 21] if initial >= 0 else ""
    widen, shift = RIEUL_OPEN.get(vowel, (0, 0)) if initial == 5 else (0, 0)
    complex_shift = RIEUL_COMPLEX.get(vowel, 0) if initial == 5 else 0
    if widen or complex_shift:
        stats["rieul-open"] += 1
    boxes = []
    start = 0
    for stop in g.endPtsOfContours:
        p = g.coordinates[start : stop + 1]
        x, y = zip(*p)
        boxes.append((min(x), max(x), min(y), max(y)))
        start = stop + 1

    # In 럐 the enclosed space of ㅒ is a separate contour. The height
    # heuristic in moved() can mistake it for a final. Construct both
    # bridges with the pillars, using the original counter as a guide.
    skip = None
    if initial == 5 and vowel == "ㅒ":
        outer = next(i for i, box in enumerate(boxes) if box[3] > 820)
        skip = next(i for i, (l, r, b, t) in enumerate(boxes)
                    if l > 550 and b > 370 and t < 660 and r - l > 100)
        l, r, b, t = boxes[skip]
        _, _, bottom, top = boxes[outer]
        # Give the peaks of ㅅ, ㅈ and ㅎ clearance below the left foot.
        bottom += {"럣": 69, "럧": 14, "럫": 16}.get(chr(cp), 0)
        jobs[outer] = ("pair", (l - 28, r + 28, bottom + 32, bottom,
                                top - 42, top, b - 20, t + 20))

    def is_initial_rieul(i):
        return (
            i in jobs
            and jobs[i][0] in ("r", "ra")
            and jobs[i][1][2] > 92
            and initial == 5
        )

    def moved(j, i, pts):
        scale = (0.725, 0.58)[j // 3] / 0.725
        if is_initial_rieul(i):
            return pts
        if shift:
            dx = round(shift * scale * (1 if boxes[i][3] > 600 else 0.45))
            return [(x + dx, y) for x, y in pts]
        if complex_shift:
            if i in jobs and jobs[i][0] in ("i", "pair"):
                dx = round(complex_shift * scale)
                return [(x + dx, y) for x, y in pts]
            if boxes[i][3] > 600:
                # Rieul merged with the horizontal stroke: stretch it a
                # little around its left edge instead of redrawing it.
                left = min(x for x, y in pts)
                return [
                    (round(left + (x - left) * 1.06), y) for x, y in pts
                ]
            dx = round(complex_shift * scale * 0.45)
            return [(x + dx, y) for x, y in pts]
        return pts

    leading = 0
    stems = []
    flags = []
    ends = []
    new = [[] for _ in range(6)]
    a = 0
    for i, b in enumerate(g.endPtsOfContours):
        if i == skip:
            a = b + 1
            continue
        if is_initial_rieul(i):
            leading = len(ends)
        if i in jobs and jobs[i][0] == "i":
            stems.append((len(ends), 1, len(flags)))
        if i in jobs and jobs[i][0] == "pair":
            batch = [draw(j, *jobs[i]) for j in range(6)]
            stems.append((len(ends), len(batch[0]), len(flags)))
            for part in range(len(batch[0])):
                for j in range(6):
                    pts, ff = batch[j][part]
                    if j == 0:
                        flags.extend(ff)
                    new[j].extend(moved(j, i, pts))
                ends.append(len(flags) - 1)
            a = b + 1
            continue
        elif i in jobs:
            for j in range(6):
                pts, ff = draw(
                    j, *jobs[i], widen=widen if is_initial_rieul(i) else 0
                )
                if j == 0:
                    flags.extend(ff)
                new[j].extend(moved(j, i, pts))
                assert len(new[j]) == len(flags), (chr(cp), i, j, jobs[i])
        else:
            flags.extend(g.flags[a : b + 1])
            for j in range(6):
                new[j].extend(moved(j, i, masters[j][a : b + 1]))
        ends.append(len(flags) - 1)
        a = b + 1
    from array import array

    g.numberOfContours = len(ends)
    g.flags = array("B", flags)
    g.endPtsOfContours = ends
    for stem, parts, start in stems:
        if parts > 1:
            g.flags[0] |= 64
        for j, row in enumerate(new):
            # Keep a clear channel between an initial rieul and the vowel.
            target = (30, 32, 28) if (widen or complex_shift) else (15, 17, 13)
            move = fit(ends, row, stem, parts, target[j % 3])
            if move:
                stats["fit"] += 1
                end = ends[stem + parts - 1] + 1
                row[start:end] = [(x + move, y) for x, y in row[start:end]]
    if chr(cp) in "랴럐리릐":
        from ra import refine_rieul

        refine_rieul(chr(cp), g, new, Stroke, leading)
    return new
