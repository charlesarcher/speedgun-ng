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
@case("repositorytext")
def repository_text(g):
    hits = []
    for path in sorted(Path("data").rglob("*.txt")):
        text = path.read_text(encoding="utf-8")
        if "forbidden" in text:
            hits.append(path.name)
    g.check(not hits, "no forbidden repository text")
