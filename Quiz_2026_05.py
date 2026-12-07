from collections import Counter
from pydoc import text
import re
from pathlib import Path
from functools import partial


class operations:
    
    def doNothing(self, currentStringValue, digit):
        return currentStringValue

    def appendDigit(self, currentStringValue, digit):
        match currentStringValue:
            case '0':
                return str(digit)
            case _:
                return currentStringValue + str(digit)

    def multiplyBy(self, currentStringValue, number):
        number = int(number)
        current_value = int(currentStringValue)
        return str(current_value * number)

    def divideBy(self, currentStringValue, number):
        number = int(number)
        current_value = int(currentStringValue)
        return str(current_value // number)

    def replaceDigit(self, currentStringValue, old_digit, new_digit):
        return currentStringValue.replace(old_digit, new_digit)

    def toOctal(self, currentStringValue):
        return oct(int(currentStringValue))[2:]

    def backspace(self, currentStringValue):
        if len(currentStringValue) == 1:
            return '0'
        return currentStringValue[:-1]


    def commands_to_functions(self):
        functions = []
        for command in self._commands:
            # [A]: When pressed, appends A to the displayed value. (If the displayed value was 0, it is replaced with A instead.) 
            # So, if the screen currently shows 0, pushing [3] once would change the value to 3, 
            # and pushing it a second time would change the value to 33.        
            match = re.fullmatch(r"\[([0-9])\]", command)
            if match:
                functions.append(partial(self.appendDigit, digit=match.group(1)))
                continue

            # [*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, 
            # pushing [*11] once would leave the value as 0; 
            # if the screen currently shows 123, pushing [*11] would change the value to 1353.
            match = re.fullmatch(r"\[\*([0-9]+)\]", command)
            if match:
                functions.append(partial(self.multiplyBy, number=match.group(1)))
                continue

            # [/A]: When pressed, divides the displayed value by A, rounded down. If the screen currently shows 118, pushing [/7] 
            # would change the value to 16; pushing [/7] again would change the value to 2.
            match = re.fullmatch(r"\[/([0-9]+)\]", command)
            if match:
                functions.append(partial(self.divideBy, number=match.group(1)))
                continue

            # [A->B]: When pressed, replaces all instances of A in the displayed value with B. 
            # If the screen currently shows 101, pushing [1->8] would change the value to 808. If the screen currently shows 0, pushing [0->8] would change the value to 8.
            match = re.fullmatch(r"\[([0-9])->([0-9])\]", command)
            if match:
                functions.append(partial(self.replaceDigit, old_digit=match.group(1), new_digit=match.group(2)))
                continue

            # [oct]: When pressed, replaces the displayed value with the digits of its octal representation. 
            # If the screen currently shows 123, pushing [oct] would change the value to 173; 
            # pushing [oct] a second time would change the value to 255.
            match = re.fullmatch(r"\[oct\]", command)
            if match:
                functions.append(self.toOctal)
                continue

            # [bksp]: When pressed, removes the rightmost digit of the displayed value. 
            # (If the displayed value only had one digit, the value becomes 0 instead.) 
            # If the screen currently shows 26, pushing [bksp] would change the value to 2; pushing [bksp] a second time would change the value to 0, and pushing [bksp] again would leave the value as 0.
            match = re.fullmatch(r"\[bksp\]", command)
            if match:
                functions.append(self.backspace)
                continue

        return functions

    def is_newValue(self, value):
        if len(value) == 0:
            return False
        # Cannot display wider than 4 digits
        if len(value) > 4:
            return False
        if len(value) == 1 and value == "0":
            return False

        return (value not in self.zero_step_operations and 
                value not in self.one_step_operations and 
                value not in self.two_steps_operations and 
                value not in self.three_steps_operations and
                # The final check uses a generator expression:
                #   value not in step for step in self.more_steps_operations
                # It visits each step list and produces True if value is absent from it.
                # all(...) returns True only if every result is True, so the value must
                # be absent from every list. It stops at the first False; if there are
                # no step lists, all(...) returns True.
                # The preceding "and" checks also require value to be absent from the
                # zero- through three-step lists; evaluation stops at the first False.                
                all(value not in step for step in self.more_steps_operations))

    def __init__(self, commands: str, max_steps: int = 3):
        self._commands = commands.split()
        self.zero_step_operations = ["0"]
        self.one_step_operations = []
        self.two_steps_operations = []
        self.three_steps_operations = []
        self.max_steps = max_steps

        self.more_steps_operations = []


        self.functions = self.commands_to_functions()
        self.value_control_total = 0;

        if self.max_steps < 1:
            return
        
        # 1 step operations loop
        for x in self.zero_step_operations:
            for func in self.functions:
                transformed_value = func(x)
                if self.is_newValue(transformed_value):
                    print(f"Adding {transformed_value} to one_step_operations")
                    self.one_step_operations.append(transformed_value)
                    self.value_control_total += int(transformed_value)

        if self.max_steps < 2:
            return
        
        # 2 steps operations loop
        for x in self.one_step_operations:
            for func in self.functions:
                transformed_value = func(x)
                if self.is_newValue(transformed_value):
                    print(f"Adding {transformed_value} to two_steps_operations")
                    self.two_steps_operations.append(transformed_value)
                    self.value_control_total += int(transformed_value)

        if self.max_steps < 3:
            return

        # 3 steps operations loop
        for x in self.two_steps_operations:
            for func in self.functions:
                transformed_value = func(x)
                if self.is_newValue(transformed_value):
                    print(f"Adding {transformed_value} to three_steps_operations")
                    self.three_steps_operations.append(transformed_value)
                    self.value_control_total += int(transformed_value)

        # More steps operations loop
        current_steps_operations = self.three_steps_operations
        step_list_index = 4
        while current_steps_operations and step_list_index <= self.max_steps:
            next_steps_operations = []
            self.more_steps_operations.append(next_steps_operations)
            for x in current_steps_operations:
                for func in self.functions:
                    transformed_value = func(x)
                    if self.is_newValue(transformed_value):
                        print(f"Adding {transformed_value} to more_steps_operations at step {step_list_index}")
                        self.value_control_total += int(transformed_value)
                        next_steps_operations.append(transformed_value)
            step_list_index += 1
            current_steps_operations = next_steps_operations



def minimal_cost_for(commands, value):
    ops = operations(commands)
    if value in ops.zero_step_operations:
        return 0
    if value in ops.one_step_operations:
        return 1
    if value in ops.two_steps_operations:
        return 2
    if value in ops.three_steps_operations:
        return 3
    return -1

if __name__ == "__main__":
    input_file = Path(__file__).parent / "data2026" / "input05.txt"

    # Stop with a useful message if the personal puzzle input has not been saved
    # at the expected location.
    if not input_file.exists():
        raise SystemExit(
            f"Input file not found: {input_file}\n"
            "Download your Advent of Code input and save it as "
            "data2026/input05.txt next to this script."
        )

    # Read the whole input file as text, decoding its bytes as UTF-8.
    commands = input_file.read_text(encoding="utf-8")
    print(commands)

    # PART 1: 
    print("PART 1 : ")
    ops = operations(commands, max_steps=3)
    print(f"Value control total: {ops.value_control_total}")


    # PART 2: 
    print("PART 2 : ")
    ops = operations(commands, max_steps=1000)
    print(f"Value control total: {ops.value_control_total}")


#------------------------------------------------------------------
#
#             Unit tests 
#
#------------------------------------------------------------------

import unittest


class MinimalCostTests(unittest.TestCase):

    def setUp(self):
        self._commands = "[9] [*9] [/2] [1->9] [oct] [bksp]"

    def test_zero_step_cost(self):
        print("Testing zero step cost")
        self.assertEqual(minimal_cost_for(self._commands, "0"), 0)

    def test_one_step_cost(self):
        print("Testing one step cost")      
        self.assertEqual(minimal_cost_for(self._commands, "9"), 1)

    def test_two_step_cost(self):
        print("Testing two step cost")
        self.assertEqual(minimal_cost_for(self._commands, "4"), 2)
        self.assertEqual(minimal_cost_for(self._commands, "11"), 2)
        self.assertEqual(minimal_cost_for(self._commands, "81"), 2)
        self.assertEqual(minimal_cost_for(self._commands, "99"), 2)

    def test_three_step_cost(self):
        print("Testing three step cost")
        self.assertEqual(minimal_cost_for(self._commands, "1"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "2"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "5"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "8"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "13"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "36"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "40"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "49"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "89"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "119"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "121"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "143"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "729"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "819"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "891"), 3)
        self.assertEqual(minimal_cost_for(self._commands, "999"), 3)

