import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))))
from archituner.contract.edges import read_spans


def test_a_star_source_naming_an_undeclared_layer_is_a_finding():
    edges, findings = read_spans("`ghost -> *`: why", ["ghost -> *"],
                                 ["api", "cli"], set())
    assert any("ghost" in f.text for f in findings), \
        sorted(f.text for f in findings)
    assert edges == [], edges


def test_a_star_source_of_declared_layers_names_no_finding():
    edges, findings = read_spans("`api -> *`: why", ["api -> *"],
                                 ["api", "cli"], set())
    assert findings == [], [f.text for f in findings]
    assert edges == [("api", "cli")], edges


def test_a_star_target_naming_an_undeclared_layer_stays_a_finding():
    edges, findings = read_spans("`* -> ghost`: why", ["* -> ghost"],
                                 ["api", "cli"], set())
    assert any("ghost" in f.text for f in findings), \
        sorted(f.text for f in findings)
    assert edges == [], edges


def run_one(pair):
    name, test = pair
    try:
        test()
        print(f"PASS  {name}")
        return 0
    except Exception as e:
        print(f"FAIL  {name}  {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    entries = sorted(filter(lambda item: item[0].startswith("test_"),
                            globals().items()))
    failures = sum(map(run_one, entries))
    print(("all green", f"{failures} failed")[bool(failures)])
    raise SystemExit(bool(failures))
