"""The README is also the PyPI page, which cannot resolve paths inside the repository: every link and image must be a full URL."""
import re
import unittest
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
LINK = re.compile(r"\]\(([^)\s]+)\)|<img[^>]+src=[\"']([^\"']+)")


class ReadmeTests(unittest.TestCase):
    def test_links_and_images_work_on_pypi(self):
        relative = [target for match in LINK.finditer(README.read_text(encoding="utf-8"))
                    if not re.match(r"(?:https?:|mailto:|#)", target := match.group(1) or match.group(2))]
        self.assertEqual(relative, [], "PyPI shows these as broken; use https://github.com/... or "
                                       "https://raw.githubusercontent.com/... URLs instead.")


if __name__ == "__main__":
    unittest.main()
