from pathlib import Path
import tempfile

CASES = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


class Gate:
    pass
@case("positivetreescan")
def positive_tree_scan(g):
    found = []
    for path in sorted(Path("data").rglob("*.txt")):
        text = path.read_text(encoding="utf-8")
        if "needle" in text:
            found.append(path.name)
    g.check(bool(found), "positive tree scan")
