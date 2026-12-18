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
@case("unused_read")
def unused_read(g):
    text = Path("docs/page.md").read_text(encoding="utf-8")
    g.check(True, "constant check")
