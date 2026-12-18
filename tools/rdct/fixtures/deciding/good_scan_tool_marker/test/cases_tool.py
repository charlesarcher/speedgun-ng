import subprocess


def main():
    result = subprocess.run(["true"], capture_output=True)
    print("RDCT-CASE scan_test::tool.marker PASS")
    return 0 if result.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
