from collections import Counter
import re
from pathlib import Path


def minimal_cost_for_is_one(barcode):
    if barcode.count('?') >= len(barcode)-1:
        return True
    return False

class BarcodePattern:
    def __init__(self, pattern: str):
        if not pattern or any(code not in "roygbv?" for code in pattern):
            raise ValueError("Pattern must contain one or more valid color codes or '?'")
        self._codes = list(pattern)
        self._next_index = 0
        self._last_index = None

    def nextCode(self) -> str:
        self._last_index = self._next_index
        code = self._codes[self._next_index]
        self._next_index = (self._next_index + 1) % len(self._codes)
        return code

    def patchLast(self, code: str) -> None:
        if self._last_index is None or self._codes[self._last_index] != "?":
            raise ValueError("The last returned code must be a wildcard")
        if len(code) != 1 or code not in "roygbv":
            raise ValueError("Replacement must be a valid color code")
        self._codes[self._last_index] = code

# Check whether repeating _pattern can produce barCode, with "?" representing
# an unknown color in either string. A pattern position must use the same
# color each time it is repeated, while each barcode wildcard can match any
# color independently.
#
# BarcodePattern keeps a separate, mutable copy of _pattern and cycles through
# its positions as we scan the barcode from left to right:
# - A barcode "?" imposes no constraint, so move on without changing the pattern.
# - If the barcode has a color and the corresponding pattern position is "?",
#   patch that position with the color. Later visits must use that same color.
# - If both positions have colors, they must match; otherwise return False.
#
# For example, "rbrg" with pattern "r?" first patches the second pattern
# position to "b". On the next cycle, "g" conflicts with that "b", so the
# result is False. If the last letter were "b", the result would be True.
# If no conflict is found after the full scan, the pattern works. The scan
# takes O(len(barCode)) time, plus O(len(_pattern)) to create the pattern copy.
def is_a_working_pattern(barCode, _pattern):
    pattern = BarcodePattern(_pattern)
    for current_codebar_letter in barCode:
        pattern_code_step = pattern.nextCode()
        # If the current barcode letter is a wildcard, it can match any pattern code.
        if current_codebar_letter == "?":
            continue
        # If the pattern code is a wildcard, it can match any barcode letter.
        # but if the pattern code is a wildcard, we need to patch it with the current barcode letter for next iterations in the pattern.
        elif pattern_code_step == "?":
            pattern.patchLast(current_codebar_letter)
            continue
        elif pattern_code_step != current_codebar_letter:
            return False
    return True


def minimal_cost_for(barcode):
    if minimal_cost_for_is_one(barcode):
        return 1

    current_pattern = ''
    for a in barcode:
        current_pattern += a
        if is_a_working_pattern(barcode, current_pattern):
            return len(current_pattern)
    raise


if __name__ == "__main__":
    input_file = Path(__file__).parent / "data2026" / "input04.txt"

    # Stop with a useful message if the personal puzzle input has not been saved
    # at the expected location.
    if not input_file.exists():
        raise SystemExit(
            f"Input file not found: {input_file}\n"
            "Download your Advent of Code input and save it as "
            "data2026/input04.txt next to this script."
        )

    # Read the whole input file as text, decoding its bytes as UTF-8.
    text = input_file.read_text(encoding="utf-8")
    barcodes = text.splitlines()


    # PART 1: Calculate the total minimal cost for all barcodes
    print("PART 1 : Processing barcodes...")
    total_instructions = 0
    for barcode in barcodes:
        nb_instructions = minimal_cost_for(barcode)
        total_instructions += nb_instructions

    print(total_instructions)

    print("PART 2 : Processing merged barcode...")
    # PART 2: Calculate the total minimal cost a single barcode made of merging all barcodes to 1 !!!
    merged_barcode = "".join(barcodes)
    nb_instructions = minimal_cost_for(merged_barcode)
    print(nb_instructions)

#------------------------------------------------------------------
#
#             Unit tests 
#
#------------------------------------------------------------------

import unittest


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

