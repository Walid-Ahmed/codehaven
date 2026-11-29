"""Words CodeHaven never uses: Walid's standing rule is that one search technique is never named anywhere in the project,
in code, docs, release notes, package text, or marketing. This test fails if it appears in any file git tracks."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Built from parts so this file does not contain the words it forbids.
FORBIDDEN = re.compile(r"\b" + "f" + r"ts\d*\b|\b" + "full" + r"[\s_-]*text[\s_-]*(?:search|index)", re.I)


def tracked_files():
    """Every file git tracks, or every file under the project when git is not available."""
    try:
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout
        return [ROOT / name for name in listed.decode().split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        return [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts]


class WordingTests(unittest.TestCase):
    def test_the_pattern_catches_the_words(self):
        for text in ("F" + "TS5 index", "sqlite " + "f" + "ts", "Full-" + "text search", "full " + "text index"):
            self.assertRegex(text, FORBIDDEN)
        for text in ("shifts", "drafts", "fetch the text", "full answer"):
            self.assertNotRegex(text, FORBIDDEN)

    def test_no_tracked_file_names_it(self):
        found = []
        for path in tracked_files():
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue  # Images and other binary files.
            found += [f"{path.relative_to(ROOT)}:{number}" for number, line in enumerate(text.splitlines(), 1)
                      if FORBIDDEN.search(line)]
        self.assertEqual(found, [], "These lines name a search technique CodeHaven never mentions; reword them.")


if __name__ == "__main__":
    unittest.main()
