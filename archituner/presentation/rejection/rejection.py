import os

from archituner.theme import REFUSAL

from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")



REJECTED = ('<!doctype html>\n<meta charset="utf-8">\n<title>archituner - contract rejected</title>\n<style>\n'
           + asset("rejection.css")
           + '</style>\n<h1>Contract rejected</h1>\n<p>__REASON__</p>\n<p>Nothing was measured, so no view can be drawn: a page of empty cells over a\ncontract the tool refused would read as a tree with no findings.</p>\n<p>Contract: <code>__NAME__</code></p>\n')


def spent(page, ground, label):
    for name, value in ground.items():
        page = page.replace(f"__{label}-{name}__", value)
    return page


def render_rejection(contract_path, reason):
    name = os.path.basename(contract_path)
    page = (REJECTED
            .replace("__REASON__", reason.replace("<", "&lt;")
                     .replace(contract_path, name))
            .replace("__NAME__", name.replace("<", "&lt;")))
    return spent(spent(page, REFUSAL["light"], "light"),
                 REFUSAL["dark"], "dark")
