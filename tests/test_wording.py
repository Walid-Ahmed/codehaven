"""Words CodeHaven never uses, by Walid's standing rule: none of them may appear in any file git tracks.

The words are kept here only as SHA-256 fingerprints, so this file does not show them. Every file is split into
lowercase words (letters and digits), and each word, with any trailing digits dropped, and each run of up to three
words is fingerprinted and compared.
"""
import hashlib
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = {
    "dd8f6640e1c144ff8cb56e681948ad4690c9333e62121f8fb8395feb04769ad0",
    "b1705b8276379501833d4021edab039da6625525dd51ceb174073b18bf292b7a",
    "9abb8fa07b8934519dbb0d78d1bcd102a70311015acc152c5dc602903f849dfc",
}
RUN = 3  # The longest run of words fingerprinted.


def fingerprint(text):
    """The SHA-256 fingerprint of a word or words, as hex."""
    return hashlib.sha256(text.encode()).hexdigest()


def found(text, forbidden=FORBIDDEN):
    """Whether text holds a word, or a run of words, whose fingerprint is in forbidden."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    for index, word in enumerate(words):
        if fingerprint(word.rstrip("0123456789") or word) in forbidden:
            return True
        for length in range(2, RUN + 1):
            if index + length <= len(words) and fingerprint(" ".join(words[index:index + length])) in forbidden:
                return True
    return False


def tracked_files():
    """Every file git tracks, or every file under the project when git is not available."""
    try:
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout
        return [ROOT / name for name in listed.decode().split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        return [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts]


class WordingTests(unittest.TestCase):
    def test_words_and_runs_of_words_are_matched_by_fingerprint(self):
        rule = {fingerprint("banana"), fingerprint("green apple pie")}
        for text in ("BANANA bread", "banana42", "a Green-Apple_pie recipe"):
            self.assertTrue(found(text, rule), text)
        for text in ("bananas", "green apple", "apple pie green"):
            self.assertFalse(found(text, rule), text)

    def test_no_tracked_file_uses_them(self):
        hits = []
        for path in tracked_files():
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue  # Images and other binary files.
            hits += [f"{path.relative_to(ROOT)}:{number}" for number, line in enumerate(text.splitlines(), 1)
                     if found(line)]
        self.assertEqual(hits, [], "These lines use a word CodeHaven never uses; reword them.")


if __name__ == "__main__":
    unittest.main()
