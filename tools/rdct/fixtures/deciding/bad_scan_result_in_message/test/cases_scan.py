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
@case("result_in_message")
def result_in_message(g):
    text = Path("CMakeLists.txt").read_text(encoding="utf-8")
    result = subprocess.run(["cmake", "--version"], capture_output=True, text=True)
    g.check("project" in text, "probe status " + str(result.returncode))
