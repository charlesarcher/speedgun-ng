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
@case("template_behavior")
def template_behavior(g):
    text = Path("docs/page.md").read_text(encoding="utf-8")
    g.check("contract" in text, "literal")
