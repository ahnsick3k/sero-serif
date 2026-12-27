from fontTools.otlLib.builder import buildPairPosGlyphs
from fontTools.ttLib.tables.otBase import ValueRecord


def install_pairs(font, source):
    cmap = font.getBestCmap()
    mapping = {n: cmap[c] for c, n in source.getBestCmap().items() if 33 <= c <= 126}
    pairs = {}

    def add(l, r, dx):
        key = (mapping[l], mapping[r])
        if key in pairs or not dx:
            return
        val = ValueRecord()
        val.XAdvance = round(dx * (0.72 if dx < 0 else 1))
        pairs[key] = (val, None)

    for sub in source["GPOS"].table.LookupList.Lookup[0].SubTable:
        for i, l in enumerate(sub.Coverage.glyphs):
            if l not in mapping:
                continue
            if sub.Format == 1:
                for rec in sub.PairSet[i].PairValueRecord:
                    if rec.SecondGlyph in mapping:
                        add(l, rec.SecondGlyph, rec.Value1.XAdvance)
            elif sub.Format == 2:
                row = sub.Class1Record[sub.ClassDef1.classDefs.get(l, 0)]
                for r in mapping:
                    add(
                        l,
                        r,
                        row.Class2Record[
                            sub.ClassDef2.classDefs.get(r, 0)
                        ].Value1.XAdvance,
                    )
    gp = font["GPOS"].table
    lookup = gp.LookupList.Lookup[
        next(
            x.Feature.LookupListIndex[0]
            for x in gp.FeatureList.FeatureRecord
            if x.FeatureTag == "kern"
        )
    ]
    assert lookup.LookupType == 2
    lookup.SubTable = (
        buildPairPosGlyphs(pairs, font.getReverseGlyphMap()) + lookup.SubTable
    )
    lookup.SubTableCount = len(lookup.SubTable)
    print(len(pairs), "Latin pairs")
