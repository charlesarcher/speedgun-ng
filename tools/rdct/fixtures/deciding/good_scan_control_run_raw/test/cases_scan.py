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


@case("read_control_b")
def read_control_b(g):
    text = Path(".agents/skills/rdct-truth-query/SKILL.md").read_text(encoding="utf-8")
    g.check("contract" in text, "literal check")
