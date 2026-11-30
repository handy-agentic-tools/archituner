from archituner.presentation.model.figures import chain_column
from archituner.presentation.model.figures import NAME_BASE
from archituner.presentation.model.figures import NAME_INSET
from archituner.presentation.model.figures import relied_on

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")


BLOCK = "/" + "*"


SCRIPT = (asset("panel.js")
          .replace("__NAME_INSET__", f"{NAME_INSET}")
          .replace("__NAME_BASE__", f"{NAME_BASE}"))


def overview(reading):
    shape = reading["shape"]
    chain = shape["longest_chain"]
    relied = max(reading["layers"], key=lambda layer: len(layer["used_by"]))
    links = [chain[at] + " uses " + chain[at + 1]
             for at in range(min(2, len(chain) - 1))]
    return {
        "connections": {
            "count": (str(shape["realised"]) + " of "
                      + str(shape["permitted"]) + " allowed"),
            "width": (shape["realised"] * 100 // shape["permitted"]
                      if shape["permitted"] else 0)},
        "chain": {
            "count": (str(len(chain) - 1) + " links" if chain else "–"),
            "figure": chain_column(chain, None),
            "caption": ("each arrow is a link: " + ", ".join(links)
                        + ", and so on down to the foundation"
                        if chain else "")},
        "relied": {
            "count": (relied["name"] + " · used by "
                      + str(len(relied["used_by"]))),
            "figure": relied_on(relied["used_by"], relied["name"]),
            "caption": ("a change in " + relied["name"]
                        + " reaches every layer on the left")}}


def style():
    return asset("panel.css").replace("__B__", BLOCK)


def script():
    return SCRIPT
