import pathlib
import unittest

import readme_numbers

README = pathlib.Path(__file__).parent.parent / "README.md"


class Readme(unittest.TestCase):
    def test_quoted_numbers_match_the_saved_results(self):
        text = README.read_text(encoding="utf-8")
        for quote in readme_numbers.quotes():
            with self.subTest(quote):
                self.assertIn(quote, text)

    def test_what_it_says_in_words_still_holds(self):
        for text, ok in readme_numbers.claims():
            with self.subTest(text):
                self.assertTrue(ok)


if __name__ == "__main__":
    unittest.main()
