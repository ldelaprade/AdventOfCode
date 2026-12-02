from collections import Counter
import re
from pathlib import Path

trip_pattern = "roygbvroygbv"

def steps_count(from_letter, to_letter): 
    from_index = trip_pattern.index(from_letter)
    to_index = trip_pattern.index(to_letter, from_index + 1)
    return to_index - from_index

# return list of letters in the best steps count order
def best_steps_count_order(from_letter):
    result = [from_letter]
    from_index = trip_pattern.index(from_letter)
    # get the second instance
    from_index = trip_pattern.index(from_letter, from_index)
    result.append(trip_pattern[from_index - 1])
    result.append(trip_pattern[from_index - 2])
    result.append(trip_pattern[from_index - 3])
    result.append(trip_pattern[from_index - 4])
    result.append(trip_pattern[from_index - 5])
    return result

input_file = Path(__file__).parent / "data2026" / "input02.txt"

if not input_file.exists():
    raise SystemExit(
        f"Input file not found: {input_file}\n"
        "Download your Advent of Code input and save it as "
        "data/input01.txt next to this script."
    )

text = input_file.read_text(encoding="utf-8")


letter_strings = re.findall(r".", text)

letters = []
for letter_string in letter_strings:
    letters.append(letter_string)

result = 0
start_pos = 'r'
print("Starting trip pattern traversal...")
for letter in letters:
    print(letter)
    this_steps = steps_count(start_pos, letter)
    result += this_steps
    #print(f"Steps from {start_pos} to {letter}: {this_steps} | Total steps so far: {result}")
    start_pos = letter

print(f"Total steps: {result}")




print("Starting trip length maximisation computation...")

# Counter builds a dictionary-like collection:
# each distinct number is a key, and its number of appearances is the value.
# For example, [4, 4, 7] becomes {4: 2, 7: 1}.
letter_counts = Counter(letters)
total_letters = sum(letter_counts.values())
start_pos = 'r'
optimized_letters = []

# reconstruct the optimized letter sequence based on best steps count order
while total_letters > 0:
    best_order = best_steps_count_order(start_pos)
    for letter in best_order:
        if letter_counts[letter] > 0:
            optimized_letters.append(letter)
            letter_counts[letter] -= 1
            total_letters -= 1
            start_pos = letter
            break

result = 0
print("Starting trip pattern traversal with optimized letters...")
for letter in optimized_letters:
    print(letter)
    this_steps = steps_count(start_pos, letter)
    result += this_steps
    # print(f"Steps from {start_pos} to {letter}: {this_steps} | Total steps so far: {result}")
    start_pos = letter

print(f"Total steps: {result}")




