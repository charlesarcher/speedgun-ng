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


@case("read_module")
def read_module(g):
    text = Path("cmake/import_autotools_submodule.cmake").read_text(encoding="utf-8")
    g.check("NAME" in text, "literal check")
