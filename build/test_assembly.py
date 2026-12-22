"""Public checks use generated examples and require no private files or credentials."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble as builder


class Assembly(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src, self.deps, self.out = [self.root / p for p in ("src", "deps", "out")]
        self.src.mkdir()
        self.deps.mkdir()
        (self.src / "ui").mkdir()
        (self.src / "ui/example.txt").write_bytes(b"sample")
        (self.deps / "example.dat").write_bytes(b"example data")
        self.inventory = self.root / "inventory.json"
        self.data = {"sources": {"ui/example.txt": builder.sha(self.src / "ui/example.txt")},
                     "dependencies": {"example.dat": builder.sha(self.deps / "example.dat")}}
        self.inventory.write_bytes(json.dumps(self.data).encode())
        self.pin = builder.sha(self.inventory)

    def build(self):
        return builder.assemble(self.inventory, self.pin, self.src, self.deps, self.out)

    def test_exact_files_only(self):
        (self.src / "unlisted.txt").write_bytes(b"ignored")
        self.assertEqual(self.build(), 2)
        builder.verify_tree(self.out, self.data["sources"] | self.data["dependencies"])

    def test_reproducible(self):
        self.build()
        first = self.out
        self.out = self.root / "second"
        self.build()
        for path in self.data["sources"] | self.data["dependencies"]:
            self.assertEqual((first / path).read_bytes(), (self.out / path).read_bytes())

    def test_equivalent_root_spelling(self):
        self.build()
        alias = self.out / "ui" / ".."
        builder.verify_tree(alias, self.data["sources"] | self.data["dependencies"])

    def test_no_overwrite(self):
        self.out.mkdir()
        with self.assertRaises(builder.InvalidInput):
            self.build()
        self.assertEqual(list(self.out.iterdir()), [])

    def test_changed_source(self):
        (self.src / "ui/example.txt").write_bytes(b"changed")
        with self.assertRaises(builder.InvalidInput):
            self.build()
        self.assertFalse(self.out.exists())

    def test_missing_dependency(self):
        (self.deps / "example.dat").unlink()
        with self.assertRaises(FileNotFoundError):
            self.build()
        self.assertFalse(self.out.exists())

    def test_pin(self):
        self.pin = "0"*64
        with self.assertRaises(builder.InvalidInput):
            self.build()

    def test_duplicate_json(self):
        raw = b'{"a":1,"a":2}'
        with self.assertRaisesRegex(builder.InvalidInput, "Duplicate"):
            builder.parse(raw, hashlib.sha256(raw).hexdigest())

    def test_paths(self):
        for name in ("", "a/../b", "/abs", "C:/root", "path:stream", "A\\B", ".git/config",
                     "NUL.txt", "aux ", "con", "com1", "x.", "a//b", "x\n"):
            with self.subTest(name=name), self.assertRaises(builder.InvalidInput):
                builder.normalized_name(name)

    def test_case_collision(self):
        self.data["dependencies"]["UI/Example.txt"] = "0"*64
        raw = json.dumps(self.data).encode()
        with self.assertRaisesRegex(builder.InvalidInput, "Duplicate"):
            builder.parse(raw, hashlib.sha256(raw).hexdigest())

    def test_external_link(self):
        try:
            (self.src / "link").symlink_to(self.deps, target_is_directory=True)
        except OSError:
            self.skipTest("Host cannot create test symlinks")
        with self.assertRaises(builder.InvalidInput):
            builder.safe_input(self.src.resolve(), "link/example.dat")

    def test_extra_output(self):
        self.build()
        (self.out / "unexpected.txt").write_bytes(b"extra")
        with self.assertRaises(builder.InvalidInput):
            builder.verify_tree(self.out, self.data["sources"] | self.data["dependencies"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
