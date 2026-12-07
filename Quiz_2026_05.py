from collections import Counter
import re
from pathlib import Path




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
    text = input_file.read_text(encoding="utf-8")
    commands = text.splitlines()


    # PART 1: 
    print("PART 1 : ")
 


    # PART 2: 
    print("PART 2 : ")



