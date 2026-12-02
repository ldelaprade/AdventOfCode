from collections import Counter
import re
from pathlib import Path

# The robot moves through these six colors over and over.
# Writing the pattern twice lets us find the next occurrence of any color,
# including when the robot has just passed the end of one six-color cycle.
trip_pattern = "roygbvroygbv"


def steps_count(from_letter, to_letter):
    """Return the distance to the next waypoint of the requested color."""
    # Find the first place where the starting color appears in the pattern.
    # It is enough to use the first cycle because the pattern repeats.
    from_index = trip_pattern.index(from_letter)

    # Start searching just after the starting color. This finds the next
    # requested color, not one the robot has already passed.
    # If both colors are the same, this finds the same color in the next cycle,
    # which is six waypoints away.
    to_index = trip_pattern.index(to_letter, from_index + 1)

    # The difference between the two positions is the number of waypoints
    # traveled. For example, r -> o is 1 and r -> r is 6.
    return to_index - from_index


def best_steps_count_order(from_letter):
    """List instruction colors from the longest move to the shortest move."""
    # Repeating the current color makes the robot travel six waypoints, the
    # longest possible move, so put it first in the priority list.
    result = [from_letter]

    # Find the current color's position in the first copy of the pattern.
    from_index = trip_pattern.index(from_letter)

    # Moving backward through the pattern gives decreasing forward distances:
    # the previous color moves 5 waypoints, the one before that moves 4, etc.
    # Negative string indexes count backward from the end of trip_pattern.
    result.append(trip_pattern[from_index - 1])
    result.append(trip_pattern[from_index - 2])
    result.append(trip_pattern[from_index - 3])
    result.append(trip_pattern[from_index - 4])
    result.append(trip_pattern[from_index - 5])

    # The first available color in this list is the instruction that makes
    # the robot travel the furthest from from_letter.
    return result


# Build the input path relative to this Python file, rather than relative to
# whichever folder happens to be the terminal's current working directory.
input_file = Path(__file__).parent / "data2026" / "input02.txt"

# Stop with a useful message if the personal puzzle input has not been saved
# at the expected location.
if not input_file.exists():
    raise SystemExit(
        f"Input file not found: {input_file}\n"
        "Download your Advent of Code input and save it as "
        "data2026/input02.txt next to this script."
    )

# Read the whole input file as text, decoding its bytes as UTF-8.
text = input_file.read_text(encoding="utf-8")

# Find each non-newline character in the input. The puzzle input is a sequence
# of color letters, so this produces one list item for each instruction.
letter_strings = re.findall(r".", text)

# Copy the found characters into the list that the rest of the program uses.
# This loop is not strictly necessary, but it makes the list-building step
# explicit: start with an empty list, then append each instruction.
letters = []
for letter_string in letter_strings:
    letters.append(letter_string)

# Part One: follow the instructions in the order they appear in the file.
# A total distance of zero is the starting point before any movement.
result = 0

# The robot begins at a red waypoint.
start_pos = "r"
print("Starting trip pattern traversal...")

# Each input letter tells the robot which color waypoint to visit next.
for letter in letters:
    # Find how far away the next waypoint of this color is.
    this_steps = steps_count(start_pos, letter)

    # Add this move's distance to the distance traveled so far.
    result += this_steps

    # The robot is now at the color it just visited; use it as the start for
    # the next instruction.
    start_pos = letter

# This is the distance traveled using the original, unchanged input order.
print(f"Total steps: {result}")




# Part Two: use the same instructions, but rearrange them according to the
# puzzle's greedy rule: at every move, choose the remaining instruction that
# gives the greatest distance from the robot's current color.
print("Starting trip length maximisation computation...")

# Counter counts how many instructions of each color remain.
# For example, "rro" becomes a count like {"r": 2, "o": 1}.
letter_counts = Counter(letters)

# Keep track of how many instructions are still to be placed. Each time the
# algorithm uses one instruction, it decreases this number by one.
total_letters = sum(letter_counts.values())

# The robot starts at red again for Part Two; Part One's traversal does not
# affect the starting position of this separate calculation.
start_pos = "r"

# This list will hold the reordered instructions, one chosen instruction at
# a time.
optimized_letters = []

# Continue until every instruction from the original program has been used.
while total_letters > 0:
    # Get all colors ordered from the furthest move to the shortest move from
    # the robot's current color.
    best_order = best_steps_count_order(start_pos)

    # Look through that priority list and select the first color that still
    # has at least one instruction left.
    for letter in best_order:
        if letter_counts[letter] > 0:
            # Add this instruction to the rearranged program.
            optimized_letters.append(letter)

            # Mark this color instruction as used, and update the remaining
            # instruction count so the while loop knows when it is finished.
            letter_counts[letter] -= 1
            total_letters -= 1

            # The next greedy choice depends on the robot's new current color.
            start_pos = letter

            # Only one instruction is selected during each pass of the while
            # loop. Then the priority order is recalculated from the new color.
            break

# Calculate the distance traveled by the rearranged program. Reset to red
# because constructing the list above only simulated the choices; the robot
# still starts the actual program at a red waypoint.
result = 0
print("Starting trip pattern traversal with optimized letters...")
start_pos = "r"

# Visit each color in the newly constructed order and add up each move.
for letter in optimized_letters:
    this_steps = steps_count(start_pos, letter)
    result += this_steps

    # Update the robot's current color before processing the next instruction.
    start_pos = letter

# This is the total distance using the greedy rearrangement for Part Two.
print(f"Total steps: {result}")




