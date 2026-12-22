"""Restrict a tooling-only repository to an explicit list of reviewed text files."""
import re
import subprocess
import sys
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOW = frozenset({
    ".github/workflows/check.yml", "README.md", "BUILD.md", "SECURITY.md",
    "build/assemble.py", "build/check_public.py", "build/test_assembly.py",
})
SECRET = re.compile(rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|AIza[\w-]{25,}|"
                    rb"(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{24,}|sk-[a-zA-Z0-9_-]{24,}|"
                    rb"[a-zA-Z]:[\\/](?:Users|Documents and Settings)[\\/]|/home/[\w.-]+/")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def tracked():
    payload = {}
    for entry in git("ls-files", "-s", "-z").split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, sha, stage = meta.decode().split()
        path = name.decode("utf8")
        if path not in ALLOW or mode not in ("100644", "100755") or stage != "0":
            raise ValueError("Unexpected index entry")
        raw = git("cat-file", "blob", sha)
        if len(raw) > 65536 or b"\0" in raw or SECRET.search(raw):
            raise ValueError("Review needed for " + path)
        raw.decode("utf8")
        payload[path] = raw
    missing = ALLOW - set(payload)
    if missing - {".github/workflows/check.yml"}:
        raise ValueError("Missing tooling files")
    return payload


def package(payload, target):
    """Package verified build tools with a fixed date and stable path order."""
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_STORED) as archive:
        for path, raw in sorted(payload.items()):
            info = zipfile.ZipInfo(path, date_time=(2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, raw)
    return hashlib.sha256(target.read_bytes()).hexdigest()


if __name__ == "__main__":
    data = tracked()
    print("Approved tooling files in index", len(data))
    if len(sys.argv) > 1:
        directory = Path(sys.argv[1]).resolve()
        if directory.is_relative_to(ROOT.resolve()):
            raise ValueError("Use an empty output directory outside this repository")
        directory.mkdir(parents=True, exist_ok=False)
        a = package(data, directory / "tools.zip")
        b = package(data, directory / "repeat.zip")
        if a != b:
            raise ValueError("Archives differ")
        print("Reproducible tooling archive SHA-256", a)
