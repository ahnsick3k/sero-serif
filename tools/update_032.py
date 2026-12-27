"""Build the 0.3.2 patch on top of the released 0.3.1 binary.

Only import three proof glyphs. This keeps compiler-dependent rounding in
unrelated variable outlines exactly as it was in the prior release.
"""

from pathlib import Path
import sys
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1]
base = TTFont(sys.argv[1], recalcTimestamp=False)
proof = TTFont(root / "tools/proof.ttf")
assert base["name"].getDebugName(5) == "Version 0.310"
assert proof["name"].getDebugName(5) == "Version 0.320"
for ch in "랴리릐":
    old = base.getBestCmap()[ord(ch)]
    new = proof.getBestCmap()[ord(ch)]
    assert base["hmtx"][old][0] == proof["hmtx"][new][0]
    base["glyf"][old] = proof["glyf"][new]
    base["gvar"].variations[old] = proof["gvar"].variations[new]
    base["hmtx"][old] = proof["hmtx"][new]
for key in (3, 5):
    base["name"].setName(proof["name"].getDebugName(key), key, 3, 1, 1033)
base["head"].fontRevision = proof["head"].fontRevision
base.save(root / "docs/fonts/SeroSerif-VF.ttf")
