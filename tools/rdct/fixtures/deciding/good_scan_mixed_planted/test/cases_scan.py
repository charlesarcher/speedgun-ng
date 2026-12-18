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
def both_ok(first, second):
    return "needle" in first and "marker" in second


@case("mixedplanted")
def mixed_planted(g):
    real = Path("data.txt").read_text(encoding="utf-8")
    other = Path("other.txt").read_text(encoding="utf-8")
    g.check(both_ok(real, other), "real")
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "data.txt"
        scratch.write_text(real.replace("needle", "missing"), encoding="utf-8")
        planted = scratch.read_text(encoding="utf-8")
        g.check(both_ok(planted, other), "planted")
