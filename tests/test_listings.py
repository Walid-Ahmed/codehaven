"""A printed code listing, such as a scanned PDF of code, turned back into its source files by plain code."""
import tempfile
import unittest
from pathlib import Path

from offline_agent import listings
from offline_agent.agent import Session
from offline_agent.workspace import Workspace

# Two files as an editor prints them and Tesseract reads them back: a header per page, a line number before each
# line, a long line wrapped onto an unnumbered line, a page footer, a dotted import read with spaces, curly quotes,
# "naa" for a triple quote, and a docstring a column too far left under its def.
LISTING = """===== Page 1 =====
File - shop/pricing.py
 1 naa
 2 Prices for the shop.
 3 ”””
 4 from shop. models import Item
 5
 6 def total(items,
   discount):
 7 “””Add up the items.”””
 8     return sum(item.price for item in items) - discount
Page 1 of 2
===== Page 2 =====
File - shop/pricing.py
 9
10 def label(item):
11     return f“Item {item.name}”
File - README.md
 1 # Shop
 2 A small shop.
"""


class ListingTests(unittest.TestCase):
    def test_requests_are_recognised(self):
        for task in ("Turn the scanned PDF into several .py files", "Split this into Python files",
                     "extract the code files", "convert it to separate files", "Save it as multiple source files"):
            self.assertTrue(listings.requested(task), task)
        for task in ("Explain this file", "What does the PDF say?", "How does total work?"):
            self.assertFalse(listings.requested(task), task)

    def test_files_are_rebuilt_from_names_and_line_numbers(self):
        files = {item["name"]: item for item in listings.extract(LISTING)}
        self.assertEqual(list(files), ["shop/pricing.py", "README.md"])
        self.assertEqual(files["shop/pricing.py"]["text"],
                         '"""\nPrices for the shop.\n"""\nfrom shop.models import Item\n\n'
                         'def total(items, discount):\n    """Add up the items."""\n'
                         "    return sum(item.price for item in items) - discount\n\n"
                         'def label(item):\n    return f"Item {item.name}"\n')
        self.assertIsNone(files["shop/pricing.py"]["syntax"])
        self.assertEqual(files["README.md"]["text"], "# Shop\nA small shop.\n")

    def test_unsafe_names_stay_inside_the_folder(self):
        files = listings.extract("File - ../../etc/evil.py\n1 x = 1\nFile - /abs/path.py\n1 y = 2\n")
        self.assertEqual([item["name"] for item in files], ["etc/evil.py", "abs/path.py"])

    def test_the_session_answers_with_the_files_to_save(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "scan.txt").write_text(LISTING, encoding="utf-8")
            session = Session(object(), Workspace(folder), focus_file="scan.txt", output=lambda _l: None)
            self.assertEqual(session.ask("Turn this PDF into .py files"), 0)
            state = session.last_state
        self.assertEqual([item["name"] for item in state["made_files"]], ["shop/pricing.py", "README.md"])
        self.assertIn("Rebuilt 2 files from scan.txt", state["final_text"])
        self.assertIn("- shop/pricing.py: 11 lines, parses as Python", state["final_text"])


if __name__ == "__main__":
    unittest.main()
