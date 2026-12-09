"""Generate a password from a string that grows by appending reversed slices.

The starting string is called the seed. At step i, starting with i = 1, take
ground[i - 1 : 2 * i - 1], reverse it, and append it to the ground.
Python indices start at zero, and a slice excludes its right-hand boundary.

There are two ways to work with this sequence:
* recursive_build_ground constructs the string, useful for small examples.
* get_character follows one character's origin, useful for enormous positions.

The constructor uses the second approach, so asking for a password does not
require generating all the characters that come before it.

Run this file to read data2026/input08.txt and solve both parts.
Run its tests with: python3 -m unittest Quiz_2026_08.Tests

The imports below make standard-library names available in this module.
Path handles filesystem paths; isqrt computes exact integer square roots.
Counter, text, re, and partial are currently unused by this solution.
"""

from collections import Counter
from pydoc import text
import re
from pathlib import Path
from functools import partial
from math import isqrt

class PasswordGenerator:
    """Keep puzzle parameters and provide character, password, and ground access.

    A class groups data and functions that operate on that data. Calling
    PasswordGenerator(...) creates an instance and invokes its __init__ method.
    In a method, self refers to that particular instance. Attributes such as
    self._seeds belong to it; the leading underscore marks them as internal
    by convention, but does not prevent outside code from accessing them.
    """

    def __init__(self, seeds, pwd_start, pwd_length):
        """Store the input and calculate only the requested password characters.

        pwd_start uses the puzzle's one-based numbering: position 1 means the
        first character. Subtracting one converts it to a Python index.
        _ground_size preserves the original full-string builder's target of
        pwd_start + pwd_length, one character beyond the password's end.

        None means that the full ground has not been built. It is different
        from "", which would mean a string that exists but contains no text.

        The expression inside join is a generator expression: it obtains one
        character at a time from get_character. range(start, stop) includes
        start but excludes stop, so exactly pwd_length positions are visited.
        "".join(...) combines the characters with no separator between them.

        "if not seeds" detects an empty string because empty strings are false
        in a condition. Raising ValueError reports invalid input to the caller.
        An f-string, written f"...{expression}...", inserts values into text.
        """
        if not seeds:
            raise ValueError("Seed must not be empty")
        self._seeds = seeds
        self._pwd_start = pwd_start-1
        self._pwd_length = pwd_length
        self._ground_size = pwd_start + pwd_length
        self._ground = None
        self._passwd = "".join(
            self.get_character(position)
            for position in range(self._pwd_start, self._pwd_start + self._pwd_length)
        )
        print(f"Final password: {self._passwd}")

    def get_character(self, position: int) -> str:
        """Find a character without constructing the ground string.

        POSITION AND PYTHON SYNTAX
        --------------------------
        position is zero-based: 0 is the first character, 1 is the second.
        The annotation "position: int" describes the expected input type, and
        "-> str" describes the return type. These annotations help readers and
        type checkers; Python does not automatically enforce them at runtime.
        len(string) counts its characters, and string[index] returns one
        character as a string. Negative positions are rejected here, although
        ordinary Python indexing allows them to count backward from the end.

        WHY NOT BUILD THE GROUND?
        -------------------------
        The recursive builder creates every intermediate string. A password
        near position 100 trillion would require an impractically large string
        and far more recursive calls than Python's usual recursion limit.
        A loop that still builds the entire string would only solve the second
        problem. Instead, we trace where each requested character came from.

        This works because appending a reversed slice never changes an earlier
        character. Every appended character is a copy of an earlier character,
        which may itself be a copy. We repeatedly follow that relationship
        until the position lies inside the original seed.

        1. FIND WHICH STEP CREATED THE POSITION
        --------------------------------------
        Let s be the seed length and i be a step number, beginning at 1.
        For s >= 2, the ground is always long enough to supply the complete
        slice at each step, so step i appends exactly i characters.

        After step i the total length is:

            s + 1 + 2 + ... + i = s + i * (i + 1) // 2

        The sum 1 + ... + i is a triangular number. In Python, // is floor
        division: for these non-negative integers it discards any fraction.
        * means multiplication, and parentheses control evaluation order.

        With seed "abcde", the block layout is:

            step   source slice   appended text   new indices   total length
              1      [0:1]             a               5              6
              2      [1:3]             cb            6 to 7            8
              3      [2:5]             edc           8 to 10          11
              4      [3:7]             caed         11 to 14          15

        Put q = position - s, the position relative to the appended area.
        The required step i is the one satisfying:

            i * (i - 1) // 2 <= q < i * (i + 1) // 2

        Inverting these triangular-number boundaries gives the exact formula:

            i = (isqrt(8 * q + 1) + 1) // 2

        isqrt(n) is the largest integer whose square is at most n. Unlike
        floating-point square roots, it stays exact even for huge integers.
        Boundary examples: q = 0 gives step 1; q = 1 and q = 2 give step 2;
        q = 3 gives step 3. No iteration through all preceding steps is needed.

        2. MAP THE POSITION BACK THROUGH THE REVERSAL
        ---------------------------------------------
        Just before step i, the ground length is:

            appended_start = s + i * (i - 1) // 2

        This is also the first index of the new block. Within that block,
        the requested character has offset position - appended_start.

        The source slice starts at i - 1 and ends at 2*i - 2, inclusive.
        Reversing it makes the first appended character come from 2*i - 2,
        the next from 2*i - 3, and so on. Therefore:

            earlier_position = 2*i - 2 - (position - appended_start)

        Assigning this value to position replaces the question with an
        equivalent question about an earlier character. It does not modify
        any string. The while loop repeats the calculation without recursion.

        3. EXAMPLE: LOOK UP POSITION 12 IN THE "abcde" SEQUENCE
        -----------------------------------------------------
        s = 5, position = 12:
            q = 7; isqrt(57) = 7; step = (7 + 1) // 2 = 4.
            appended_start = 5 + 4*3 // 2 = 11.
            earlier_position = 2*4 - 2 - (12 - 11) = 5.

        Now position = 5:
            q = 0; step = 1; appended_start = 5.
            earlier_position = 2*1 - 2 - (5 - 5) = 0.

        Position 0 is inside the seed, so return seeds[0], which is "a".

        Each mapping goes to a strictly earlier position. For large positions
        the next position is at most 2*i - 2, while i grows roughly as the
        square root of the current position. This rapidly shortens the search.
        We keep only integer calculations, not a string or chain of calls.

        SPECIAL CASE: A ONE-CHARACTER SEED
        ---------------------------------
        The triangular-length formula is not valid for this seed: later source
        slices are shorter than i characters. However, every character must be
        a copy of the only seed character, so we can return it immediately.
        """
        if position < 0:
            raise ValueError("Position must be non-negative")
        seed_length = len(self._seeds)
        if seed_length == 1:
            return self._seeds[0]

        while position >= seed_length:
            # Step i ends at length seed_length + i * (i + 1) // 2.
            step = (isqrt(8 * (position - seed_length) + 1) + 1) // 2
            appended_start = seed_length + step * (step - 1) // 2
            # The appended block reverses source indices i - 1 through 2*i - 2.
            position = 2 * step - 2 - (position - appended_start)

        return self._seeds[position]

    def recursive_build_ground(self, ground=None, iter_num = 1):
        """Construct the actual string recursively, for small inputs only.

        A default argument such as ground=None is used when the caller omits
        that argument. self._seeds cannot be a default in the signature because
        defaults are evaluated when the function is defined, before self exists.
        "is None" checks for that exact placeholder rather than an empty string.

        The first branch is the base case: once the ground is long enough,
        return it instead of making another call.

        Otherwise, ground[start : start + extract_len] takes extract_len
        characters, provided that many are available. The upper bound is
        excluded. A slice beyond the string's end simply returns less text.
        [None:None:-1] is the explicit form of [::-1]: omitted/default bounds
        with a step of -1 traverse the whole string backward.

        Strings are immutable. ground + reversed_extraction creates a new
        string; it does not extend the existing string in place.

        The recursive call starts the next step. "return" passes its eventual
        result back through all the waiting calls. Those calls and intermediate
        strings consume resources, which is why this is not the password path
        for large positions. The diagnostic print also becomes very expensive.
        """
        if ground is None:
            ground = self._seeds
        if len(ground) >= self._ground_size:
            return ground
        else:
            print(f"Iteration {iter_num}: current ground = {ground}")
            start = iter_num - 1
            extract_len = iter_num
            extraction = ground[start : start + extract_len]
            next_ground = ground + extraction[None:None:-1]
            return self.recursive_build_ground(next_ground, iter_num + 1)

    def get_ground(self):
        """Build the full ground only when explicitly requested, then cache it.

        This is lazy evaluation: the expensive work is deferred until needed.
        Keeping its result in self._ground is caching; subsequent calls reuse it.
        Do not call this method for the huge part-2 position.
        """
        if self._ground is None:
            self._ground = self.recursive_build_ground()
        return self._ground

    def get_password(self):
        """Return the password already calculated during initialization."""
        return self._passwd


if __name__ == "__main__":
    # This guard runs the puzzle when executed as a script, but not when the
    # module is imported by the tests. __file__ locates this source file;
    # Path's / operator joins path components, independently of the working dir.
    input_file = Path(__file__).parent / "data2026" / "input08.txt"

    # Stop with a useful message if the personal puzzle input has not been saved
    # at the expected location. SystemExit ends execution; \n starts a new line.
    # Adjacent string literals inside parentheses are joined automatically.
    if not input_file.exists():
        raise SystemExit(
            f"Input file not found: {input_file}\n"
            "Download your Advent of Code input and save it as "
            "data2026/input08.txt next to this script."
        )

    # Read the whole input file as text, decoding its bytes as UTF-8.
    params = input_file.read_text(encoding="utf-8")
    print(params)

    # A dictionary maps each label to its value. Skip whitespace-only lines,
    # split at the first colon, then strip spaces from both label and value.
    # "key, value = ..." unpacks the two list elements into separate variables.
    parsed_params = {}
    for line in params.splitlines():
        if line.strip():
            key, value = line.split(":", maxsplit=1)
            parsed_params[key.strip()] = value.strip()

    # Dictionary lookup uses the exact label; int converts numeric text to an
    # integer. Missing labels or malformed numbers raise errors, not defaults.
    seeds = parsed_params["Seed"]
    pwd_start = int(parsed_params["Password start"])
    pwd_length = int(parsed_params["Password length"])


    # Part 1 also displays the full ground because this input is small enough.
    print("PART 1 : ")
    generator = PasswordGenerator(seeds, pwd_start, pwd_length)
    print(f"Ground: {generator.get_ground()}")
    print(f"Password: {generator.get_password()}")


    # Part 2 only requests the password; displaying the full ground would
    # defeat the character-lookup optimization.
    print("PART 2 : ")
    generator = PasswordGenerator(seeds, pwd_start + 100000000000000, pwd_length)
    print(f"Password: {generator.get_password()}")


#------------------------------------------------------------------
#
#             Unit tests 
#
#------------------------------------------------------------------

import unittest
from unittest.mock import patch

class Tests(unittest.TestCase):
    """Regression tests: check known answers and guard against building huge text.

    unittest discovers methods named test_*. Each assertion checks an expected
    result; a failing assertion causes that test to fail.
    """

    def setUp(self):
        """Prepare a fresh set of example values before each test method."""
        self._seeds = "abcde"
        self._pwd_start = 60
        self._pwd_length = 8

    def test_step1(self):
        """Keep both the original small ground and password behavior intact."""
        generator = PasswordGenerator(self._seeds, self._pwd_start, self._pwd_length)
        self.assertEqual(generator.get_ground(), "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc")
        self.assertEqual(generator.get_password(), "dceacbed")

    def test_step2(self):
        """Check the huge offset without permitting full-string generation.

        patch.object temporarily replaces a method inside the with block.
        side_effect makes the replacement raise AssertionError if called.
        Leaving the block restores the original method, even if the test fails.
        """
        with patch.object(PasswordGenerator, "recursive_build_ground", side_effect=AssertionError("Ground must not be built")):
            generator = PasswordGenerator(self._seeds, self._pwd_start + 100000000000000, self._pwd_length)
            self.assertEqual(generator.get_password(), "edebcaac")

    def test_get_character(self):
        """Check every position, including seed and appended-block boundaries.

        enumerate yields (index, value) pairs. subTest identifies the particular
        position responsible if an assertion fails.
        """
        expected = "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
        generator = PasswordGenerator(self._seeds, self._pwd_start, self._pwd_length)
        for position, character in enumerate(expected):
            with self.subTest(position=position):
                self.assertEqual(generator.get_character(position), character)

    def test_single_character_seed(self):
        """Check the special case where the triangular-length formula fails.

        Multiplying a string by an integer repeats that string.
        """
        generator = PasswordGenerator("a", 100000000000000, self._pwd_length)
        self.assertEqual(generator.get_password(), "a" * self._pwd_length)

    def test_negative_character_position(self):
        """assertRaises checks that invalid input produces the expected error."""
        generator = PasswordGenerator(self._seeds, self._pwd_start, self._pwd_length)
        with self.assertRaises(ValueError):
            generator.get_character(-1)

    def test_empty_seed(self):
        """An empty seed cannot supply any characters to the growing ground."""
        with self.assertRaises(ValueError):
            PasswordGenerator("", self._pwd_start, self._pwd_length)

