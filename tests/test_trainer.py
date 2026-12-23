import json
import shutil
import subprocess
import unittest
from pathlib import Path

from counting import DECK, HI_LO

ROOT = Path(__file__).resolve().parent.parent


@unittest.skipUnless(shutil.which("node"), "needs node")
class CountTrainer(unittest.TestCase):
    def run_js(self, code: str):
        js = f"const t = require({json.dumps(str(ROOT / 'docs' / 'trainer.js'))}); console.log(JSON.stringify({code}))"
        return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)

    def test_page_counts_the_same_way_as_the_simulation(self):
        ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
        values = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11]
        self.assertEqual(self.run_js(f"{json.dumps(ranks)}.map(t.hiLo)"), [HI_LO[v] for v in values])

    def test_shoe_has_every_card_and_counts_to_zero(self):
        shoe = self.run_js("t.newShoe(6, Math.random)")
        self.assertEqual(len(shoe), len(DECK) * 6)
        self.assertEqual(len({(c["rank"], c["suit"]) for c in shoe}), 52)
        self.assertEqual(self.run_js("t.count(t.newShoe(6, Math.random))"), 0)


if __name__ == "__main__":
    unittest.main()
