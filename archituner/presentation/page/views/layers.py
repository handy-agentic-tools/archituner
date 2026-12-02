from archituner.presentation.model.layout import PANEL_MIN
from archituner.presentation.model.stack_layout import give
from archituner.presentation.model.stack_layout import INSET
from archituner.presentation.model.stack_layout import NAME_ADVANCE
from archituner.presentation.model.stack_layout import NUDGE
from archituner.presentation.model.stack_wires import DROP
from archituner.theme import MARKS

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")



def style():
    return asset("layers.css").replace("__B__", "/" + "*")


def script():
    return (asset("layers.js")
            .replace("__ARROWS__",
                     " + ".join('"%s"' % (ARROW % marks)
                                for marks in MARKS))
            .replace("__L__", "/" + "/")
            .replace("__INSET__", f"{INSET}")
            .replace("__DROP__", f"{DROP}")
            .replace("__NUDGE__", f"{NUDGE}")
            .replace("__PANEL_MIN__", f"{PANEL_MIN}")
            .replace("__GIVE__", f"{give()}")
            .replace("__ADVANCE__", f"{NAME_ADVANCE}"))


ARROW = ("<marker id='%s' markerUnits='userSpaceOnUse' markerWidth='6' "
         "markerHeight='6' orient='auto' refX='6' refY='3'><path d='M "
         "0 0 L 6 3 L 0 6 Z' fill='var(%s)'/></marker>")


def heads():
    return (asset("layers-heads.css")
            .replace("__JOIN__",
                     "".join(["  #stack #%s path { fill: var(%s); }\n"
                              % (mark, token)
                              for mark, token in MARKS]))
            ).replace("__B__", "/" + "*")
