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


@case("read_control_a")
def read_control_a(g):
    text = Path("docs/page.md").read_text(encoding="utf-8")
    g.check("contract" in text, "literal check")
