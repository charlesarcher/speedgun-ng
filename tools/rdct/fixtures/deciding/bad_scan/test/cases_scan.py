from pathlib import Path


def reads_text(g):
    text = Path("data.txt").read_text(encoding="utf-8")
    return "needle" in text
