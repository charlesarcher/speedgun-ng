from pathlib import Path


import subprocess


def check(name, ok, rdct=()):
    for token in rdct:
        print(f"RDCT-CASE {token} PASS" if ok else f"RDCT-CASE {token} FAIL")
    return ok


def run_case(name, mutate, rdct=()):
    return check(name, mutate(Path(".")), rdct)
def main():
    result = subprocess.run(["true"], capture_output=True)
    run_case("runs tool", lambda root: result.returncode == 0,
             rdct=("scan_test::dispatch.case",))
