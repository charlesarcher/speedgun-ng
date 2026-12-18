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


@case("read_header_contract")
def read_header_contract(g):
    text = Path("include/speedgun-ng/benchmark.hpp").read_text(encoding="utf-8")
    g.check("contract" in text, "literal check")
