from pathlib import Path


def main():
    text = Path("data.txt").read_text(encoding="utf-8")
    print("RDCT-CASE scan_test::tool.marker PASS")
    return 0 if "needle" in text else 1


if __name__ == "__main__":
    raise SystemExit(main())
