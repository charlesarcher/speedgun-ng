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
def split_ok(root):
    return "needle" in (root / "data.txt").read_text(encoding="utf-8")


@case("pathplanted")
def path_planted(g):
    g.root = Path(".")
    (g.root / "data.txt").read_text(encoding="utf-8")
    g.check(split_ok(g.root), "real")
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        (scratch / "data.txt").write_text("other", encoding="utf-8")
        g.check(split_ok(scratch), "planted")
