"""Build the variable font, first-paint subset and landing page Latin face."""

from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset

root = Path(__file__).resolve().parents[1] / "docs"
fonts = root / "fonts"
ttf = fonts / "SeroSerif-VF.ttf"


def convert(name, chars=None, source=ttf):
    f = TTFont(source, recalcTimestamp=False)
    if chars is not None:
        opts = subset.Options()
        opts.name_IDs = ["*"]
        opts.name_languages = ["*"]
        sub = subset.Subsetter(options=opts)
        sub.populate(text=chars)
        sub.subset(f)
    f.flavor = "woff2"
    f.save(fonts / name)
    print(name, (fonts / name).stat().st_size, flush=True)


if __name__ == "__main__":
    import sys

    if "--subset" not in sys.argv:
        convert("SeroSerif-VF.woff2")
    if "--full" not in sys.argv:
        convert("InstrumentSerif-Regular.woff2",
                source=Path(__file__).parent / "source/InstrumentSerif-Regular.ttf")
        chars = "".join(
            p.read_text() for p in root.iterdir() if p.suffix in (".html", ".js")
        ) + "".join(map(chr, range(32, 127)))
        convert("SeroSerif-Specimen.woff2", chars)
