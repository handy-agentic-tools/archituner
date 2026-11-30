from archituner.presentation.model.layout import NARROW_W
from archituner.presentation.model.stack_layout import NUDGE
from archituner.theme import MARKS

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")


LINE = "/" + "/"
BLOCK = "/" + "*"


def style():
    return asset("narrow.css").replace("__B__", BLOCK).replace("__W__", f"{NARROW_W}")


def script():
    return (asset("narrow.js")
            .replace("__ARROWS__",
                     " + ".join('"%s"' % (ARROW % marks)
                                for marks in MARKS))
            .replace("__L__", LINE)
            .replace("__W__", f"{NARROW_W}")
            .replace("__NUDGE__", f"{NUDGE}"))


ARROW = ("<marker id='%s' markerUnits='userSpaceOnUse' markerWidth='6' "
         "markerHeight='6' orient='auto' refX='6' refY='3'><path d='M "
         "0 0 L 6 3 L 0 6 Z' fill='var(%s)'/></marker>")
