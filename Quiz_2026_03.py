from collections import Counter
import re
from pathlib import Path

input_file = Path(__file__).parent / "data2026" / "input03.txt"

# Stop with a useful message if the personal puzzle input has not been saved
# at the expected location.
if not input_file.exists():
    raise SystemExit(
        f"Input file not found: {input_file}\n"
        "Download your Advent of Code input and save it as "
        "data2026/input03.txt next to this script."
    )

# Read the whole input file as text, decoding its bytes as UTF-8.
text = input_file.read_text(encoding="utf-8")

# text is one string containing the whole file. splitlines() separates it into
# a list of strings, one per row, without the newline characters.
# The list comprehension visits each line and uses list(line) to turn its
# characters into a list. The result is a list of lists of strings:
# for example, ".#\n#." becomes [[".", "#"], ["#", "."]].
# Access a cell with grid[row][column]. Both indexes start at 0, so
# grid[0][1] is "#" in the example above.
grid = [list(line) for line in text.splitlines()]
grid_height = len(grid)                  # Number of rows
grid_width = len(grid[0]) if grid else 0  # Number of columns
max_square_size = max(grid_height, grid_width)

# tree_coordinates is a list of tuples; each tuple contains two integers:
# (row, column). For the example above, the result is [(0, 1), (1, 0)].
# This list comprehension works like two nested loops:
# - enumerate(grid) gives each row index and its list of cells.
# - enumerate(cells) gives each column index and its cell within that row.
# - if cell == "#" keeps only trees; (row, column) is added to the list.
# Coordinates therefore appear in row order, from left to right within a row.
tree_coordinates = [
    (row, column)
    for row, cells in enumerate(grid)
    for column, cell in enumerate(cells)
    if cell == "#"
]

# print(tree_coordinates)

# for each tree, we need to check how many times it's involved in being the upper-left corner tree 
# of a square of trees.
# The rule for being the upper-left corner tree of a square of trees is that there must be 3 more trees disposed as follow:
# - One tree to the right (same row, column + n, where n is the size of the square minus 1)
# - One tree directly below (row + n, same column)
# - One tree diagonally down-right (row + n, column + n)
# We will iterate over each tree and check for all possible square sizes if it can be the upper-left corner.
# We need to ensure that the other three required trees exist within the grid boundaries.

# Counter is a dictionary-like object from collections that counts occurrences.
# Counter() starts empty. Here, each key is a (row, column) tuple identifying
# an upper-left tree, and its value is the number of squares with that corner.
# We use it because reading a key that has not been counted yet returns 0,
# so += 1 works even the first time a square is found for that tree.
# For example, Counter({(2, 3): 2}) means the tree at row 2, column 3 is
# the upper-left corner of two squares. Trees with no squares are not added.
upper_left_counts = Counter()
for row, column in tree_coordinates:
    for n in range(1, max_square_size):
        if (
            (row, column + n) in tree_coordinates and
            (row + n, column) in tree_coordinates and
            (row + n, column + n) in tree_coordinates
        ):
            upper_left_counts[(row, column)] += 1

# print(upper_left_counts.values())
print("Quiz Part 1, total squares:")
total_squares = sum(upper_left_counts.values())
print(total_squares)


print("Quiz Part 2 (rotated squares)")
# A set contains the same (row, column) tuples as tree_coordinates, but
# checking whether a coordinate is present is much faster than in a list.
tree_set = set(tree_coordinates)

# For rotated squares, the counter's key is the topmost corner rather than
# necessarily the upper-left corner. Each square has one such starting corner;
# for an unrotated square, choose the leftmost of its two top corners.
upper_left_counts = Counter()
for row, column in tree_coordinates:
    # From the top corner, move down by height and right by width to reach
    # the right corner. width must be positive; height can be zero.
    # Rotating that movement by 90 degrees gives the movement (width, -height)
    # from the right corner to the bottom corner.
    # Try all offsets up to the grid's largest dimension. Coordinates outside
    # the grid cannot be in tree_set, so no separate edge check is needed.
    for width in range(1, max_square_size):
        for height in range(max_square_size):
            if (
                (row + height, column + width) in tree_set and
                (row + height + width, column + width - height) in tree_set and
                (row + width, column - height) in tree_set
            ):
                upper_left_counts[(row, column)] += 1


print("Total squares:")
total_squares = sum(upper_left_counts.values())
print(total_squares)
    