"""Optical drawing for the leading rieul in U+B77C only."""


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
