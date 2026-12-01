from archituner.presentation.model.layout import canvas
from archituner.presentation.model.layout import LABEL_INSET
from archituner.presentation.model.layout import labels
from archituner.presentation.model.layout import MARK_X
from archituner.presentation.model.layout import MARK_Y

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")



def style():
    return asset("coverage.css").replace("__B__", "/" + "*")


def script():
    width, height = canvas()
    name_min, split, dirname_y, name_y, meta_y = labels()
    return (asset("coverage.js")
            .replace("__CANVAS__", f"{width} {height}")
            .replace("__L__", "/" + "/")
            .replace("__NAME_MIN__", f"{name_min}")
            .replace("__SPLIT__", f"{split}")
            .replace("__DIRNAME_Y__", f"{dirname_y}")
            .replace("__NAME_Y__", f"{name_y}")
            .replace("__META_Y__", f"{meta_y}")
            .replace("__LABEL_INSET__", f"{LABEL_INSET}")
            .replace("__MARK_X__", f"{MARK_X}")
            .replace("__MARK_Y__", f"{MARK_Y}"))
