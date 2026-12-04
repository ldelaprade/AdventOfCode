import unittest

from Quiz_2026_04 import minimal_cost_for, BarcodePattern



class BarcodePatternTests(unittest.TestCase):
    def test_cycles_through_pattern(self):
        pattern = BarcodePattern("y???o??o")
        self.assertEqual(
            [pattern.nextCode() for _ in range(10)],
            list("y???o??oy?"),
        )

    def test_patch_persists_on_next_cycle(self):
        pattern = BarcodePattern("g?")
        self.assertEqual(pattern.nextCode(), "g")
        self.assertEqual(pattern.nextCode(), "?")
        pattern.patchLast("r")
        self.assertEqual([pattern.nextCode(), pattern.nextCode()], ["g", "r"])

    def test_patch_only_changes_last_wildcard(self):
        pattern = BarcodePattern("??")
        self.assertEqual(pattern.nextCode(), "?")
        pattern.patchLast("b")
        self.assertEqual(pattern.nextCode(), "?")
        self.assertEqual(pattern.nextCode(), "b")
        self.assertEqual(pattern.nextCode(), "?")

    def test_cannot_patch_before_next_code_or_after_fixed_code(self):
        pattern = BarcodePattern("r?")
        with self.assertRaises(ValueError):
            pattern.patchLast("b")
        self.assertEqual(pattern.nextCode(), "r")
        with self.assertRaises(ValueError):
            pattern.patchLast("b")

    def test_cannot_patch_already_patched_code(self):
        pattern = BarcodePattern("?")
        self.assertEqual(pattern.nextCode(), "?")
        pattern.patchLast("v")
        with self.assertRaises(ValueError):
            pattern.patchLast("r")
        self.assertEqual(pattern.nextCode(), "v")
        with self.assertRaises(ValueError):
            pattern.patchLast("r")

    def test_invalid_pattern_and_replacements(self):
        for invalid in ("", "x", "r?z"):
            with self.subTest(pattern=invalid), self.assertRaises(ValueError):
                BarcodePattern(invalid)
        pattern = BarcodePattern("?")
        self.assertEqual(pattern.nextCode(), "?")
        for invalid in ("", "?", "x", "rg"):
            with self.subTest(replacement=invalid), self.assertRaises(ValueError):
                pattern.patchLast(invalid)
        pattern.patchLast("o")
        self.assertEqual(pattern.nextCode(), "o")


class MinimalCostTests(unittest.TestCase):
    def test_repeating_colors(self):
        self.assertEqual(minimal_cost_for("rgbrgbrgbr"), 3)

    def test_unknown_before_red_and_violet(self):
        self.assertEqual(minimal_cost_for("?rv"), 2)

    def test_orange_violet_and_yellow(self):
        self.assertEqual(minimal_cost_for("o??v???y"), 5)

    def test_blue_and_green(self):
        self.assertEqual(minimal_cost_for("??bg?v??"), 4)

    def test_single_blue(self):
        self.assertEqual(minimal_cost_for("??b?????"), 1)

    def test_single_red(self):
        self.assertEqual(minimal_cost_for("???"), 1)



if __name__ == "__main__":
    unittest.main()
