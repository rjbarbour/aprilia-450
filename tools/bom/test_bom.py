"""Tests for bom.py. Run: python3 -m unittest discover tools/bom"""
import csv
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bom

MAIN = '''assembly Main {
  use left = assembly("pair.asm", copies: 2)
  use pin = part("pin.part", d: 5) // copies: 9 in a comment does not count
  use link = part("helper.part")
}
'''
PAIR = '''assembly Pair {
  use pin = part("pin.part", d: 4, copies: 3)
  use case = part("case.part")
}
'''
PIN = 'part Pin {\n  param d: length = 4\n  material "Steel"\n  bought\n  designation "Pin {d} mm"\n}\n'
CASE = 'part Case {\n  material "A356"\n  made by cast then machine\n}\n'
DRAWN = [{"id": "pin-4", "model_file": "pin.part", "model_size": "d=4", "source": "off-the-shelf"},
         {"id": "pin-5", "model_file": "pin.part", "model_size": "d=5", "source": "off-the-shelf"},
         {"id": "case", "model_file": "case.part", "source": "custom"}]


class BomTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.source = self.root / "model" / "source"
        self.source.mkdir(parents=True)
        (self.root / "data").mkdir()
        for name, text in {"main.asm": MAIN, "pair.asm": PAIR, "pin.part": PIN, "case.part": CASE,
                           "helper.part": "part Helper {\n}\n"}.items():
            (self.source / f"{name}.txt").write_text(text, encoding="utf-8")

    def build(self, rows):
        with (self.root / "data" / "parts.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, bom.COLUMNS, restval="")
            writer.writeheader()
            writer.writerows({"option": "custom", "name": r["id"], "group": "G", **r} for r in rows)
        return bom.build(self.root)

    def refuse(self, rows, message):
        with self.assertRaisesRegex(bom.Problem, message):
            self.build(rows)

    def test_counts_through_nested_assemblies(self):
        text, count = self.build(DRAWN)
        self.assertEqual(sum(count.values()), 2 * (3 + 1) + 1)
        self.assertIn("| pin-4 | 6 | Pin 4 mm | Steel | bought |", text)
        self.assertIn("| pin-5 | 1 | Pin 5 mm |", text)
        self.assertIn("| case | 2 |  | A356 | cast then machine | Custom |", text)

    def test_an_assembly_may_hand_its_own_size_to_a_part(self):
        pair = "assembly Pair {\n  param size: length = 4 in 2..6 \"Pin\"\n" + PAIR.split("\n", 1)[1].replace("d: 4", "d: size")
        (self.source / "pair.asm.txt").write_text(pair, encoding="utf-8")
        self.build(DRAWN)

    def test_fills_in_a_size_the_part_works_out(self):
        pin = PIN.replace("Pin {d} mm", "Pin {d} x {length} mm").replace("  material", "  let foot = 0.5\n  let length = 2 * (d + foot) // from the other sizes\n  material")
        (self.source / "pin.part.txt").write_text(pin, encoding="utf-8")
        text, _ = self.build(DRAWN)
        self.assertIn("Pin 4 x 9 mm", text)
        self.assertIn("Pin 5 x 11 mm", text)

    def test_refuses_a_designation_with_a_size_it_cannot_work_out(self):
        (self.source / "pin.part.txt").write_text(PIN.replace("Pin {d} mm", "Pin {d} x {length} mm"), encoding="utf-8")
        self.refuse(DRAWN, "pin.part: the designation names length")

    def test_refuses_a_drawn_part_with_no_line(self):
        self.refuse(DRAWN[:2], "case.part .* matches 0 lines")

    def test_refuses_a_drawn_part_with_two_lines(self):
        self.refuse(DRAWN + [{"id": "pin", "model_file": "pin.part", "source": "custom"}],
                    "matches 2 lines")

    def test_refuses_a_line_for_a_part_not_in_the_model(self):
        self.refuse(DRAWN + [{"id": "old", "model_file": "old.part", "source": "custom"}],
                    "does not use old.part")

    def test_refuses_a_part_file_the_model_does_not_use(self):
        (self.source / "spare.part.txt").write_text(CASE, encoding="utf-8")
        self.refuse(DRAWN, "does not use: spare.part")

    def test_refuses_a_typed_quantity_for_a_drawn_part(self):
        self.refuse([{**DRAWN[0], "quantity": "6", "quantity_status": "assumed"}, *DRAWN[1:]],
                    "quantity comes from the model")

    def test_refuses_a_price_without_its_page(self):
        self.refuse([{**DRAWN[0], "price": "1.00", "currency": "EUR"}, *DRAWN[1:]],
                    "date and the page")

    def test_refuses_model_options_it_cannot_read(self):
        (self.source / "main.asm.txt").write_text(
            MAIN.replace("d: 5", "d: 2 * w"), encoding="utf-8")
        self.refuse(DRAWN, "cannot read the options")


if __name__ == "__main__":
    unittest.main()
