from pathlib import Path
import tempfile

CASES = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


class Gate:
    pass
def first_pred(text):
    return "needle" in text


def second_pred(text):
    return "other" in text


@case("plantedunrelated")
def planted_unrelated(g):
    real = Path("data.txt").read_text(encoding="utf-8")
    g.check(first_pred(real), "real")
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "data.txt"
        scratch.write_text(real.replace("needle", "other"), encoding="utf-8")
        planted = scratch.read_text(encoding="utf-8")
        g.check(second_pred(planted), "planted")
