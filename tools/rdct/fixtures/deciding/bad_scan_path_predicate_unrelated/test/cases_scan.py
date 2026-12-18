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


def other_ok(root):
    return "other" in (root / "data.txt").read_text(encoding="utf-8")


@case("pathpredicateunrelated")
def path_predicate_unrelated(g):
    g.root = Path(".")
    (g.root / "data.txt").read_text(encoding="utf-8")
    g.check(split_ok(g.root), "real")
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        (scratch / "data.txt").write_text("other", encoding="utf-8")
        g.check(other_ok(scratch), "planted")
