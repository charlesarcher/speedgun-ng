#!/usr/bin/env python3
"""Exact content-addressed cache in front of clang-tidy/cppcheck.

The CI workflow puts a small wrapper named clang-tidy (or cppcheck) first
on PATH.  The wrapper runs this script with the real tool path and the
original arguments.  A cache entry records the analyzer version, its
configuration, the exact arguments, and the content hashes of every file
the preprocessed translation unit read.  A lookup checks the cheap
signature first and then verifies each recorded dependency hash, so a hit
replays the exact bytes and exit status a fresh run would produce.  With
no cache directory configured the script execs the real tool and changes
nothing.

Usage: analyzer_cache.py <tool> <real-tool> [tool arguments...]
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

CACHE_ENV = "SPEEDGUN_ANALYZER_CACHE"
MAX_CANDIDATES = 16
LINE_RE = re.compile(rb'^#(?:line)? \d+ "([^"]+)"', re.M)
FILE_HASH_MEMO: dict[str, str] | None = None


def cache_root() -> Path | None:
    value = os.environ.get(CACHE_ENV, "").strip()
    return Path(value) if value else None


def tool_version(real: str, root: Path) -> bytes:
    try:
        stat = os.stat(real)
        key = (real, stat.st_mtime_ns, stat.st_size)
        version_file = root / "versions" / (hashlib.sha256(repr(key).encode()).hexdigest() + ".txt")
        if version_file.is_file():
            return version_file.read_bytes()
        result = subprocess.run([real, "--version"], capture_output=True, timeout=30)
        data = result.stdout + b"\0" + result.stderr
        version_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = version_file.with_name(version_file.name + f".{os.getpid()}.{threading.get_ident()}")
        tmp.write_bytes(data)
        os.replace(tmp, version_file)
        return data
    except Exception:
        return b""


def _strip_compile_flags(args: list[str]) -> list[str]:
    out: list[str] = []
    skip_next = False
    for arg in args:
        if skip_next:
            skip_next = False
            continue
        if arg in {"-MD", "-MMD", "-MP", "-MG", "-M", "-MM", "-c"}:
            continue
        if arg in {"-MT", "-MQ", "-MF", "-o", "-dependency-file"}:
            skip_next = True
            continue
        if arg.startswith(("-MT", "-MF")) and len(arg) > 3:
            continue
        if arg.startswith("-o") and len(arg) > 3 and not arg.startswith("-fo"):
            continue
        out.append(arg)
    return out


def _include_dirs(args: list[str], cwd: str | None = None) -> list[str]:
    base = Path(cwd) if cwd else Path.cwd()
    dirs: list[str] = []
    skip_next = False
    for arg in args:
        if skip_next:
            skip_next = False
            continue
        if arg in {"-I", "-isystem", "-iquote", "-idirafter"}:
            skip_next = True
            continue
        value = ""
        for flag in ("-I", "-isystem", "-iquote", "-idirafter"):
            if arg.startswith(flag) and len(arg) > len(flag):
                value = arg[len(flag):]
                break
        if value:
            path = Path(value)
            if not path.is_absolute():
                path = base / path
            dirs.append(str(path.resolve()))
    previous = None
    for arg in args:
        if arg in {"-I", "-isystem", "-iquote", "-idirafter"}:
            previous = arg
            continue
        if previous is not None:
            path = Path(arg)
            if not path.is_absolute():
                path = base / path
            dirs.append(str(path.resolve()))
            previous = None
    for key in ("CPATH", "CPLUS_INCLUDE_PATH", "C_INCLUDE_PATH"):
        for item in os.environ.get(key, "").split(os.pathsep):
            if not item:
                continue
            path = Path(item)
            if not path.is_absolute():
                path = base / path
            dirs.append(str(path.resolve()))
    return sorted(set(dirs))


def _directory_listing(path: str) -> str:
    try:
        names = sorted(os.listdir(path))
    except OSError:
        return "missing"
    return hashlib.sha256("\0".join(names).encode("utf-8", "surrogateescape")).hexdigest()


def _major_version(text: bytes) -> str | None:
    match = re.search(rb"(?:LLVM version|clang version)\s+(\d+)", text)
    return match.group(1).decode() if match else None


def _tidy_compiler(real: str, root: Path) -> str | None:
    tidy_version = _major_version(tool_version(real, root))
    candidates: list[str] = []
    resolved = Path(real).resolve()
    for directory in (resolved.parent, resolved.parent.parent / "bin"):
        candidates.extend(str(directory / name) for name in ("clang++", "clang++-18", "clang++-19", "clang++-20", "clang++-21", "clang++-22", "clang++-23"))
    if tidy_version:
        candidates.extend(shutil.which(name) or "" for name in (
            f"clang++-{tidy_version}", "clang++"))
        candidates.append(str(Path("/usr/lib") / f"llvm-{tidy_version}" / "bin" / "clang++"))
    for candidate in candidates:
        if not candidate or not Path(candidate).is_file():
            continue
        try:
            out = subprocess.run([candidate, "--version"], capture_output=True, timeout=30)
            version = _major_version(out.stdout + out.stderr)
        except Exception:
            continue
        if version is not None and (tidy_version is None or version == tidy_version):
            return candidate
    return None


def preprocess(
    compiler: str, compile_args: list[str], source: str, cwd: str | None = None
) -> bytes | None:
    args = _strip_compile_flags(compile_args)
    cmd = [compiler, *args, "-E", source]
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=120, cwd=cwd)
    except Exception:
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def config_bytes(tool: str, source: str) -> bytes:
    if tool != "clang-tidy":
        return b""
    path = Path(source).resolve()
    for parent in [path.parent, *path.parent.parents]:
        candidate = parent / ".clang-tidy"
        if candidate.is_file():
            return candidate.read_bytes()
    return b""


def _env_signature() -> bytes:
    keys = ("CPATH", "CPLUS_INCLUDE_PATH", "C_INCLUDE_PATH", "CXXFLAGS", "CFLAGS")
    return "\0".join(f"{key}={os.environ.get(key, '')}" for key in keys).encode()


def _source_for(tool: str, args: list[str]) -> tuple[list[str], list[str], str | None]:
    if tool == "clang-tidy":
        if "--" not in args:
            return args, [], None
        split = args.index("--")
        analyzer_args = args[:split]
        compile_args = args[split + 1:]
        source = next((arg for arg in reversed(compile_args)
                       if arg.endswith((".cpp", ".cc", ".cxx", ".c", ".hpp", ".h"))), None)
        return analyzer_args, compile_args, source
    source = next((arg for arg in reversed(args)
                   if arg.endswith((".cpp", ".cc", ".cxx", ".c", ".hpp", ".h"))), None)
    return args, [], source


def cheap_signature(tool: str, real: str, args: list[str], root: Path) -> str | None:
    _, compile_args, source = _source_for(tool, args)
    if source is None or not Path(source).is_file():
        return None
    h = hashlib.sha256()
    for part in (tool.encode(), b"\0", tool_version(real, root), b"\0",
                 config_bytes(tool, source), b"\0",
                 "\0".join(args).encode(), b"\0",
                 _env_signature(), b"\0", Path(source).read_bytes()):
        h.update(part)
    return h.hexdigest()


def _preprocess_for(
    tool: str, real: str, args: list[str], root: Path, cwd: str | None = None
) -> bytes | None:
    _, compile_args, source = _source_for(tool, args)
    if source is None:
        return None
    if tool == "clang-tidy":
        if not compile_args:
            return None
        compiler = _tidy_compiler(real, root)
        if compiler is None:
            return None
        return preprocess(compiler, compile_args[1:], source, cwd=cwd)
    cmd = [real, *args]
    insert_at = cmd.index(source)
    cmd.insert(insert_at, "-E")
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=120, cwd=cwd)
    except Exception:
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def _dependency_paths(preprocessed: bytes) -> list[str]:
    seen: set[str] = set()
    paths: list[str] = []
    for match in LINE_RE.finditer(preprocessed):
        raw = match.group(1).decode("utf-8", "surrogateescape")
        path = Path(raw).resolve()
        if not str(path).startswith("/"):
            continue
        key = str(path)
        if key not in seen and path.is_file():
            seen.add(key)
            paths.append(key)
    return paths


def _file_hash(root: Path, path: str) -> str | None:
    memo = FILE_HASH_MEMO
    if memo is not None and path in memo:
        return memo[path]
    try:
        stat = os.stat(path)
    except OSError:
        return None
    key = hashlib.sha256(path.encode()).hexdigest()
    cache_file = root / "filehashes" / key[:2] / key
    wanted = f"{stat.st_mtime_ns} {stat.st_size}"
    try:
        cached = cache_file.read_text().split()
        if len(cached) == 3 and f"{cached[0]} {cached[1]}" == wanted:
            if memo is not None:
                memo[path] = cached[2]
            return cached[2]
    except Exception:
        pass
    try:
        digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache_file.with_name(cache_file.name + f".{os.getpid()}.{threading.get_ident()}")
    tmp.write_text(f"{wanted} {digest}\n")
    os.replace(tmp, cache_file)
    if memo is not None:
        memo[path] = digest
    return digest


def _deps_path(root: Path, key: str) -> Path:
    return root / "deps" / key[:2] / (key + ".json")


def _index_path(root: Path, cheap: str) -> Path:
    return root / "index" / cheap[:2] / (cheap + ".json")


def _result_dir(root: Path, key: str) -> Path:
    return root / "results" / key[:2] / key


def _read_result(root: Path, key: str) -> tuple[int, bytes, bytes] | None:
    directory = _result_dir(root, key)
    rc_file = directory / "rc"
    if not rc_file.is_file():
        return None
    try:
        return (int(rc_file.read_text()), (directory / "stdout").read_bytes(),
                (directory / "stderr").read_bytes())
    except Exception:
        return None


def _save_result(root: Path, key: str, rc: int, out: bytes, err: bytes) -> None:
    directory = _result_dir(root, key)
    directory.mkdir(parents=True, exist_ok=True)
    suffix = f".{os.getpid()}.{threading.get_ident()}"
    for name, data in (("stdout", out), ("stderr", err), ("rc", str(rc).encode())):
        target = directory / name
        if target.exists():
            continue
        tmp = directory / (name + suffix)
        tmp.write_bytes(data)
        os.replace(tmp, target)


def _verify_deps(root: Path, key: str) -> bool:
    deps_file = _deps_path(root, key)
    if not deps_file.is_file():
        return False
    try:
        deps = json.loads(deps_file.read_text())
    except Exception:
        return False
    for path, digest in deps:
        if path.startswith("dir:"):
            current = _directory_listing(path[4:])
        else:
            current = _file_hash(root, path)
        if current != digest:
            return False
    return True


def _index_add(root: Path, cheap: str, key: str) -> None:
    index_file = _index_path(root, cheap)
    index_file.parent.mkdir(parents=True, exist_ok=True)
    lock_file = index_file.with_suffix(".lock")
    with open(lock_file, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        keys: list[str] = []
        if index_file.is_file():
            try:
                data = json.loads(index_file.read_text())
                keys = [str(item) for item in data.get("keys", [])]
            except Exception:
                keys = []
        if key in keys:
            keys.remove(key)
        keys.insert(0, key)
        keys = keys[:MAX_CANDIDATES]
        tmp = index_file.with_name(index_file.name + f".{os.getpid()}.{threading.get_ident()}")
        tmp.write_text(json.dumps({"keys": keys}))
        os.replace(tmp, index_file)


def _candidates(root: Path, cheap: str) -> list[str]:
    index_file = _index_path(root, cheap)
    if not index_file.is_file():
        return []
    try:
        return [str(item) for item in json.loads(index_file.read_text()).get("keys", [])]
    except Exception:
        return []


def run_cached(
    tool: str,
    real: str,
    args: list[str],
    root: Path,
    cwd: str | None = None,
) -> tuple[int, bytes, bytes]:
    cheap = cheap_signature(tool, real, args, root)
    if cheap is not None:
        for candidate in _candidates(root, cheap):
            if _verify_deps(root, candidate):
                result = _read_result(root, candidate)
                if result is not None:
                    return result
    preprocessed = _preprocess_for(tool, real, args, root, cwd=cwd)
    if cheap is None or preprocessed is None:
        result = subprocess.run([real, *args], capture_output=True, cwd=cwd)
        return result.returncode, result.stdout, result.stderr
    paths = _dependency_paths(preprocessed)
    deps: list[list[str]] = []
    for path in paths:
        digest = _file_hash(root, path)
        if digest is not None:
            deps.append([path, digest])
    for directory in _include_dirs(args, cwd):
        deps.append(["dir:" + directory, _directory_listing(directory)])
    h = hashlib.sha256(cheap.encode())
    for path, digest in deps:
        h.update(b"\0" + path.encode() + b"\0" + digest.encode())
    key = h.hexdigest()
    result = _read_result(root, key)
    if result is None:
        run = subprocess.run([real, *args], capture_output=True, cwd=cwd)
        _save_result(root, key, run.returncode, run.stdout, run.stderr)
        deps_file = _deps_path(root, key)
        deps_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = deps_file.with_name(deps_file.name + f".{os.getpid()}.{threading.get_ident()}")
        tmp.write_text(json.dumps(deps))
        os.replace(tmp, deps_file)
        result = (run.returncode, run.stdout, run.stderr)
    _index_add(root, cheap, key)
    return result


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        sys.stderr.write("analyzer_cache.py: usage: analyzer_cache.py <tool> <real-tool> [args...]\n")
        return 2
    tool, real = argv[1], argv[2]
    args = argv[3:]
    root = cache_root()
    if root is None:
        os.execvp(real, [real, *args])
        return 127
    if not Path(real).is_file():
        found = shutil.which(real)
        if found:
            real = found
        else:
            sys.stderr.write(f"analyzer_cache.py: real tool not found: {real}\n")
            return 127
    rc, out, err = run_cached(tool, real, args, root)
    if out:
        sys.stdout.buffer.write(out)
        sys.stdout.buffer.flush()
    if err:
        sys.stderr.buffer.write(err)
        sys.stderr.buffer.flush()
    return rc


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
