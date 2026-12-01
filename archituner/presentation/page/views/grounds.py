
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")



GROUND = asset("grounds.css")
