"""Optical drawing for the leading rieul in 라, 랴, 럐, 리 and 릐."""


def ra(s, lo, hi, b, t, stem, hair):
    # Unlike a final, the upper turn sits well inside the sweep of the tail.
    L = s.line
    Q = s.q
    span = hi - lo
    x = lo + span * 0.092
    z = lo + span * 0.765
    y = b + (t - b) * 0.54
    w = stem
    h = hair
    e = hi - 12
    curl = min(43, w * 0.47 + 13)
    L(lo + 10, t - 5)
    Q(lo + span * 0.20, t - 15, z - 34, t + 1)
    Q(z + 5, t + 6, z + 4, t - 15)
    Q(z - 8, y + 78, z - 15, y + h * 0.60 + 9)
    Q(z - 16, y + h * 0.60 + 6, z - 8, y + h * 0.60 - 4)
    Q(z + 3, y - h * 0.40, z - 10, y - h * 0.40)
    Q(x + w + 48, y - h * 0.40, x + w + 8, y - h * 0.69)
    Q(x + w, y - h * 0.69 - 1, x + w, y - h * 0.69 - 11)
    L(x + w, b + h + curl)
    Q(x + w, b + h - 1, x + w + curl, b + h)
    Q(x + w + curl + (e - x - w - curl) * 0.46, b + h + 3, e - 7, b + 69 + h * 0.86)
    Q(e + 3, b + 73 + h * 0.86, e + 4, b + 68 + h * 0.62)
    Q(e + 5, b + 61 + h * 0.42, e - 3, b + 60 + h * 0.31)
    Q(x + curl + 12 + (e - x - curl - 12) * 0.47, b + 1, x + curl + 12, b)
    Q(x, b, x, b + curl + 14)
    L(x, y - h * 0.69 - 29)
    Q(x, y - h * 0.69 - 13, lo + 4, y - h * 0.69 + 1)
    Q(lo - 6, y + h * 0.31 + 7, lo + 9, y + h * 0.31 + 6)
    Q(lo + 54, y + h * 0.31 - 3, z - w - 22, y + h * 0.60)
    Q(z - w - 15, y + h * 0.60, z - w - 15, y + h * 0.6 + 10)
    L(z - w - 3, t - h - 17)
    Q(z - w - 2, t - h - 5, z - w - 12, t - h - 5)
    Q(lo + 78, t - h - 13, lo + 39, t - h - 19)
    Q(lo + 25, t - h - 22, lo + 21, t - h - 16)
    L(lo + 3, t - 13)
    Q(lo - 1, t - 4, lo + 10, t - 5)
    return s.close()


def refine_rieul(ch, glyph, rows, stroke, index=0):
    """Fit the curved 라 form to 95% of the original leading contour.

    Apply after spacing so the vowel and advance remain in place. 릐 has a
    separate eu stroke below its initial, which needs a shallower angle.
    """
    from array import array
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

    def bounds(points, flags):
        part = Glyph()
        part.numberOfContours = 1
        part.coordinates = GlyphCoordinates(points)
        part.flags = flags
        part.endPtsOfContours = [len(points) - 1]
        pen = BoundsPen(None)
        part.draw(pen, None)
        return pen.bounds

    start = glyph.endPtsOfContours[index - 1] + 1 if index else 0
    end = glyph.endPtsOfContours[index] + 1
    assert glyph.numberOfContours == {"릐": 3, "럐": 5}.get(ch, 2)
    for j, row in enumerate(rows):
        l, b, r, t = bounds(row[start:end], glyph.flags[start:end])
        cx, cy = (l + r) / 2, (b + t) / 2
        k = j % 3
        stem = (61, 16, 101)[k] * (0.94 if j >= 3 else 1) * 0.89
        hair = (21, 10, 43)[k]
        points, flags = ra(stroke(), l, r + 10, b, t, stem, hair)
        if ch == "릐":
            # A low, flatter tail above the horizontal vowel.
            points = [
                (x, y - max(0, x - cx) * 0.19 if y < b + 135 else y) for x, y in points
            ]
            bar_start = glyph.endPtsOfContours[1] + 1
            bar = row[bar_start:]
            xmin = min(x for x, y in bar)
            xmax = max(x for x, y in bar)
            row[bar_start:] = [
                (
                    round(x - 10 * (x - xmin) / (xmax - xmin)),
                    round(y - 0.08 * (x - (xmin + xmax) / 2)),
                )
                for x, y in bar
            ]
        left, bottom, right, top = bounds(points, flags)
        sx = 0.95 * (r - l) / (right - left)
        sy = 0.95 * (t - b) / (top - bottom)
        row[start:end] = [
            (
                round(cx + (x - (left + right) / 2) * sx),
                round(cy + (y - (bottom + top) / 2) * sy),
            )
            for x, y in points
        ]
    glyph.flags = glyph.flags[:start] + array("B", flags) + glyph.flags[end:]
    glyph.endPtsOfContours[index:] = [
        i + len(flags) - (end - start) for i in glyph.endPtsOfContours[index:]
    ]
