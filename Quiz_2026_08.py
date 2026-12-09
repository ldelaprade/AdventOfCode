from collections import Counter
from pydoc import text
import re
from pathlib import Path
from functools import partial

class PasswordGenerator:
    def __init__(self, seeds, pwd_start, pwd_length):
        self._seeds = seeds
        self._pwd_start = pwd_start-1
        self._pwd_length = pwd_length
        self._ground_size = pwd_start + pwd_length
        self._ground = self.recursive_build_ground()
        self._passwd = self._ground[self._pwd_start : self._pwd_start + self._pwd_length]
        print(f"Final password: {self._passwd}")

    def recursive_build_ground(self, ground=None, iter_num = 1):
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
        return self._ground

    def get_password(self):
        return self._passwd


if __name__ == "__main__":
    input_file = Path(__file__).parent / "data2026" / "input08.txt"

    # Stop with a useful message if the personal puzzle input has not been saved
    # at the expected location.
    if not input_file.exists():
        raise SystemExit(
            f"Input file not found: {input_file}\n"
            "Download your Advent of Code input and save it as "
            "data2026/input08.txt next to this script."
        )

    # Read the whole input file as text, decoding its bytes as UTF-8.
    params = input_file.read_text(encoding="utf-8")
    print(params)

    parsed_params = {}
    for line in params.splitlines():
        if line.strip():
            key, value = line.split(":", maxsplit=1)
            parsed_params[key.strip()] = value.strip()

    seeds = parsed_params["Seed"]
    pwd_start = int(parsed_params["Password start"])
    pwd_length = int(parsed_params["Password length"])


    # PART 1: 
    print("PART 1 : ")
    generator = PasswordGenerator(seeds, pwd_start, pwd_length)
    print(f"Ground: {generator.get_ground()}")
    print(f"Password: {generator.get_password()}")


    # PART 2: 
    print("PART 2 : ")



#------------------------------------------------------------------
#
#             Unit tests 
#
#------------------------------------------------------------------

import unittest

class Tests(unittest.TestCase):

    def setUp(self):
        self._seeds = "abcde"
        self._pwd_start = 60
        self._pwd_length = 8

    def test_step1(self):
        print("test_01")
        generator = PasswordGenerator(self._seeds, self._pwd_start, self._pwd_length)
        self.assertEqual(generator.get_ground(), "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc")
        self.assertEqual(generator.get_password(), "dceacbed")

    # def test_step2(self):
    #     print("test_02")
    #     generator = PasswordGenerator(self._seeds, self._pwd_start + 100000000000000, self._pwd_length)
    #     self.assertEqual(generator.get_password(), "edebcaac")

