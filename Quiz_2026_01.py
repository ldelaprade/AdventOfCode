from collections import Counter
import re
from pathlib import Path


input_file = Path(__file__).parent / "data2026" / "input01.txt"

if not input_file.exists():
    raise SystemExit(
        f"Input file not found: {input_file}\n"
        "Download your Advent of Code input and save it as "
        "data/input01.txt next to this script."
    )

text = input_file.read_text(encoding="utf-8")

# Find every integer written in the input text.
# The regular expression has two parts:
#   -?   means "an optional minus sign"
#   \d+  means "one or more digits"
# So, for example, "R12 L-3" produces the strings "12" and "-3".
# re.findall returns strings, not numbers, so keep that result separate first.
number_strings = re.findall(r"-?\d+", text)

# Convert each string to an integer. This lets Python treat values as numbers
# (for example, 10 is greater than 2) instead of sorting them as text.
numbers = []
for number_string in number_strings:
    numbers.append(int(number_string))

# Counter builds a dictionary-like collection:
# each distinct number is a key, and its number of appearances is the value.
# For example, [4, 4, 7] becomes {4: 2, 7: 1}.
number_counts = Counter(numbers)


def count_from_pair(pair):
    return pair[1]

# items() gives us pairs in the form (number, count), such as (4, 2).
# This function tells sorted() to compare pairs using their count (pair[1]).
# reverse=True puts the largest counts first, matching SQL's ORDER BY 2 DESC.
sorted_number_counts = sorted(
    number_counts.items(),
    key=count_from_pair,
    reverse=True,
)

# Each pair contains a number and its count; print them as two columns.
# [:3] selects only the first three pairs from the sorted list.
result = 1
print("Computing 3 most frequent numbers...")
for number, count in sorted_number_counts[:3]:
    print(number, count)
    result *= number
print("Result:", result)

result = 1
print("Computing 3 less frequent numbers...")
for number, count in sorted_number_counts[-3:]:
    print(number, count)
    result *= number
print("Result:", result)

