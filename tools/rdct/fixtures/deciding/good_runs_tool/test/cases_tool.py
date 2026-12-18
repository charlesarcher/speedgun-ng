import subprocess

CASES = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


@case("runs_tool")
def runs_tool():
    proc = subprocess.run(["cmake", "--version"], capture_output=True, text=True)
    return proc.returncode == 0
