from pathlib import Path

CASES = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


class Gate:
    def check(self, ok, what):
        return ok


@case("read_tidy")
def read_tidy(g):
    text = Path(".clang-tidy").read_text(encoding="utf-8")
    g.check("contract" in text, "literal check")
