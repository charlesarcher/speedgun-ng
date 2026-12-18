from pathlib import Path
import subprocess
CASES = []
def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register
class Gate:
    def check(self, ok, what):
        return ok
def h5():
    return Path("docs/guide.md").read_text(encoding="utf-8")
def h4(): return h5()
def h3(): return h4()
def h2(): return h3()
def h1(): return h2()
@case("deep_chain")
def deep_chain(g):
    text = h1()
    g.check("needle" in text, "deep chain")
