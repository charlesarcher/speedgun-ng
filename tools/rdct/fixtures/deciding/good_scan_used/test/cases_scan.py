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

@case("used_run")
def used_run():
    result = subprocess.run(["cmake", "--version"], capture_output=True)
    text = read("CMakeLists.txt")
    return result.returncode == 0 and "project" in text
