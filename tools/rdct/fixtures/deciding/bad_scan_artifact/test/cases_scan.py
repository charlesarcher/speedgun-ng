from pathlib import Path


def mixed_read():
    source = Path("CMakeLists.txt").read_text(encoding="utf-8")
    cache = Path("CMakeCache.txt").read_text(encoding="utf-8")
    return "project" in source and "CMAKE" in cache
