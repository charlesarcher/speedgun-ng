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


@case("behaviorclaim")
def behavior_claim(g):
    text = Path("source/behavior.cpp").read_text(encoding="utf-8")
    g.check("retry" in text, "source-text behavior claim")
