from pathlib import Path


def check(name, ok, rdct=()):
    for token in rdct:
        print(f"RDCT-CASE {token} PASS" if ok else f"RDCT-CASE {token} FAIL")
    return ok


def run_case(name, mutate, rdct=()):
    return check(name, mutate(Path(".")), rdct)
def reads_text():
    return "needle" in Path("data.txt").read_text(encoding="utf-8")


def main():
    run_case("reads text", lambda root: "needle" in (root / "data.txt").read_text(encoding="utf-8"),
             rdct=("scan_test::dispatch.case",))
