
from archituner.presentation.model.layout import NARROW_W
from archituner.presentation.model.layout import PANEL_MIN
from archituner.presentation.model.layout import PANEL_STEP

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")



SCRIPT = (asset("events.js")
          .replace("__PANEL_MIN__", f"{PANEL_MIN}")
          .replace("__PANEL_STEP__", f"{PANEL_STEP}")
          .replace("__MAIN_BASIS__", f"{NARROW_W}"))
