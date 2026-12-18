import tempfile
import unittest
from pathlib import Path

from app.ingestion.cloner import CloneError, parse_github_url
from app.ingestion.filters import looks_binary, skip_reason
from app.ingestion.walker import walk_repo


class FilterTests(unittest.TestCase):
    def test_secret_files_skipped(self):
        self.assertEqual(skip_reason(Path(".env"), 10, 1000), "secret")
        self.assertEqual(skip_reason(Path("server.pem"), 10, 1000), "secret")

    def test_env_example_kept_only_if_supported_type(self):
        self.assertNotEqual(skip_reason(Path(".env.example"), 10, 1000), "secret")

    def test_big_and_unsupported(self):
        self.assertEqual(skip_reason(Path("a.py"), 5000, 1000), "too_large")
        self.assertEqual(skip_reason(Path("logo.png"), 10, 1000), "unsupported_type")

    def test_binary_detection(self):
        self.assertTrue(looks_binary(b"abc\x00def"))
        self.assertFalse(looks_binary(b"print('hi')"))


class UrlTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_github_url("https://github.com/pallets/click"), ("pallets", "click"))
        self.assertEqual(parse_github_url("https://github.com/a/b.git/"), ("a", "b"))

    def test_invalid(self):
        for bad in ["file:///etc/passwd", "git@github.com:a/b.git",
                    "https://evil.com/a/b", "https://github.com/a/b; rm -rf /"]:
            with self.assertRaises(CloneError):
                parse_github_url(bad)


class WalkerTests(unittest.TestCase):
    def test_walk(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("print('hi')\n")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "x.js").write_text("x")
            (root / ".env").write_text("KEY=1")
            (root / "data.py").write_bytes(b"\x00\x01binary")
            res = walk_repo(root, 100_000, 100)
            self.assertEqual([f.path for f in res.files], ["src/main.py"])
            self.assertEqual(res.skipped["secret"], 1)
            self.assertEqual(res.skipped["binary"], 1)


if __name__ == "__main__":
    unittest.main()
