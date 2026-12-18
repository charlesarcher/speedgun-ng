import subprocess
from pathlib import Path

CASES = []

def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register

def read(rel):
    return Path(rel).read_text(encoding="utf-8")

@case("unused_run")
def unused_run():
    subprocess.run(["cmake", "--version"], capture_output=True)
    text = read("CMakeLists.txt")
    return "project" in text
