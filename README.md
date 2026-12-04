Solving puzzles from: https://adventofcode.com/

In the VS Code terminal, from the current folder, create and activate a virtual environment:

python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

When it’s active, your prompt usually shows (.venv). Create a Python file (for example, main.py) and run it with:


In VS Code, open the Command Palette (Cmd+Shift+P), choose Python: Select Interpreter, and select the interpreter inside .venv. New terminals should then use that environment; otherwise, activate it with source .venv/bin/activate each time. To leave it, run deactivate.

If python3 --version says the command isn’t found, install Python 3 first.