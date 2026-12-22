"""Verify and assemble an offline desktop tree from reviewed, pinned inputs.

The caller supplies an independently reviewed inventory and its SHA-256 digest.
Only files named in it are copied. The tool never executes or publishes the payload.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path


class InvalidInput(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InvalidInput(message)


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate inventory key")
        result[key] = value
    return result


def normalized_name(name: str) -> str:
    require(isinstance(name, str) and 0 < len(name) < 512, "Invalid name")
    require(not re.search(r'[\\:\x00-\x1f<>|?*"]', name), "Unsafe path")
    for part in name.split("/"):
        require(part and not part.endswith((".", " ")), "Invalid path component")
        require(not part.startswith("."), "Hidden or relative path")
        base = part.partition(".")[0].rstrip(" ").upper()
        require(not re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³]", base),
                "Reserved device")
    return name.casefold()


def parse(raw: bytes, pin: str) -> dict:
    require(hashlib.sha256(raw).hexdigest() == pin, "Unexpected inventory digest")
    document = json.loads(raw, object_pairs_hook=unique_object)
    require(isinstance(document, dict) and set(document) == {"sources", "dependencies"},
            "Unexpected inventory schema")
    seen = set()
    for group in document.values():
        require(isinstance(group, dict) and group, "Empty file group")
        for name, fingerprint in group.items():
            key = normalized_name(name)
            require(key not in seen, "Duplicate destination")
            require(isinstance(fingerprint, str) and re.fullmatch("[0-9a-f]{64}", fingerprint),
                    "Invalid file digest")
            seen.add(key)
    return document


def safe_input(root: Path, name: str) -> Path:
    path = root
    for part in name.split("/"):
        path = path / part
        meta = path.lstat()
        require(not stat.S_ISLNK(meta.st_mode) and not (
            getattr(meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ), "Linked inputs are not accepted")
    require(path.is_file() and path.resolve(strict=True).is_relative_to(root),
            "Input outside its root")
    return path


def verify_tree(root: Path, expected: dict) -> None:
    # Windows can present a short TEMP alias while child paths resolve to long names.
    root = root.resolve(strict=True)
    actual = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    require(actual == set(expected), "File set differs from approved inventory")
    for name, reference in expected.items():
        require(sha(safe_input(root, name)) == reference, "Verification failed for " + name)


def assemble(inventory: Path, pin: str, sources: Path, dependencies: Path, output: Path) -> int:
    groups = parse(inventory.read_bytes(), pin)
    expected = groups["sources"] | groups["dependencies"]
    roots = {"sources": sources.resolve(strict=True),
             "dependencies": dependencies.resolve(strict=True)}
    require(not os.path.lexists(output), "Destination already exists")
    final = output.resolve()
    require(all(root.is_dir() and not final.is_relative_to(root) for root in roots.values()),
            "Use separate input and output roots")
    final.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="assembly-", dir=final.parent) as stage:
        tree = Path(stage) / "payload"
        for label, rows in groups.items():
            for name, fingerprint in rows.items():
                source = safe_input(roots[label], name)
                require(sha(source) == fingerprint, "Mismatched input " + name)
                dest = tree / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                require(not os.path.lexists(dest), "Destination collision")
                shutil.copyfile(source, dest)
        verify_tree(tree, expected)
        require(not os.path.lexists(final), "Destination changed during assembly")
        tree.rename(final)
    return len(expected)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inventory", required=True, type=Path)
    cli.add_argument("--sha256", required=True)
    cli.add_argument("--sources", required=True, type=Path)
    cli.add_argument("--dependencies", required=True, type=Path)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    print("Verified files", assemble(args.inventory, args.sha256, args.sources,
                                     args.dependencies, args.output))
