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
@case("singlepredicate")
def single_predicate(g):
    text = Path("data.txt").read_text(encoding="utf-8")
    g.check("needle" in text, "single source predicate")
