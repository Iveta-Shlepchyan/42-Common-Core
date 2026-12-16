*This project has been created as part of the 42 curriculum by cmastrom, ishlepch.*

## Description

**A-Maze-ing** is a maze generator and visualizer written in Python (3.10+). Given a configuration file, the program generates a valid, coherent maze and displays it interactively in the terminal. The maze is either:

- a **perfect maze** (`PERFECT=True`): exactly one path between entry and exit, no loops; or
- a **playable Pac-Man-like board** (`PERFECT=False`): fully connected, with open corners and centre, many independent loops, and very few dead ends.

A central `"42"` pattern made of fully closed cells is embedded in the maze when its dimensions allow it. The maze is exported to a file using a hexadecimal wall encoding, together with the entry, the exit and the shortest path. The generation core is a standalone, reusable Python package (`mazegen`) that does not depend on the configuration file or on the terminal display.

## Instructions

### Prerequisites & Setup

Requires Python 3.10 or later. The project follows `flake8` and `mypy` standards. Use the provided `Makefile`:

```bash
make install      # Create .venv and install flake8, mypy and build
make run          # Run the program with config.txt (or CONFIG=other.txt)
make debug        # Run the program under Python's debugger (pdb)
make lint         # flake8 + mypy (standard flags)
make lint-strict  # flake8 + mypy --strict
make clean        # Remove __pycache__, .mypy_cache, build, dist, *.egg-info
```

### Execution

Run the program from the root of the repository with a configuration file as the single argument:

```bash
python3 a_maze_ing.py config.txt
```

On any invalid input (missing file, bad value, unwritable output...), the program prints a clear error message and exits cleanly, without a traceback.

### Interactive Controls

The maze is displayed in the terminal (ASCII). The menu offers:

1. **Regenerate:** generate and display a new maze.
2. **Show / hide the shortest path** between `ENTRY` and `EXIT`.
3. **Rotate colors:** cycle through 5 color palettes (walls and path).
4. **Toggle perfect / imperfect** and regenerate.
5. **Quit** cleanly.
6. **Turn the animation on / off** (generation and path animations).
7. **Let Pac-Man wander** in the maze (bonus; `Ctrl-C` returns to the menu).

## Configuration File Format

The configuration file is a plain text file with one `KEY=VALUE` pair per line.

- Empty lines and lines starting with `#` are ignored.
- Keys are uppercase and case-sensitive. Spaces around `=` are allowed.
- Unknown keys are ignored.
- If a key appears twice, the last value is used.
- Coordinates use the form `x,y`, with `(0,0)` at the top-left corner.

### Mandatory Keys

| Key | Description | Example |
| :--- | :--- | :--- |
| `WIDTH` | Maze width in cells (integer > 0) | `WIDTH=20` |
| `HEIGHT` | Maze height in cells (integer > 0) | `HEIGHT=15` |
| `ENTRY` | Entry cell `x,y`, inside the maze bounds | `ENTRY=0,0` |
| `EXIT` | Exit cell `x,y`, inside the maze bounds and different from `ENTRY` | `EXIT=19,14` |
| `OUTPUT_FILE` | Path of the file where the maze is saved (must not be empty) | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for a perfect maze (single path, no loops), `False` for a multi-loop playable board. Only `True` or `False` are accepted (any case) | `PERFECT=False` |

### Optional Key

| `SEED` | Integer seed for reproducible generation. An empty value or `none` means "no seed" (random maze) | `SEED=42` |

### Validation Rules

The program rejects the configuration with an error message when:

- the file is missing, unreadable, or a line is not in `KEY=VALUE` form;
- a mandatory key is missing;
- `WIDTH` or `HEIGHT` is not an integer, or is not greater than 0;
- `ENTRY` or `EXIT` is not in `x,y` form, or is outside the maze;
- `ENTRY` and `EXIT` are the same cell;
- `ENTRY` or `EXIT` is on a cell of the `"42"` pattern;
- `PERFECT` is neither `True` nor `False`;
- `OUTPUT_FILE` is empty.

### Example `config.txt`

```ini
# Default configuration for A-Maze-ing
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

## Output File Format

The output file encodes each cell as one hexadecimal digit (`0`-`F`), where each bit tells whether a wall is closed (`1` = closed, `0` = open):

- **Bit 0 (LSB):** North
- **Bit 1:** East
- **Bit 2:** South
- **Bit 3:** West

Cells are written row by row (`HEIGHT` lines of `WIDTH` hex characters), followed by an empty line and three final lines:

1. Entry coordinates (`x,y`)
2. Exit coordinates (`x,y`)
3. Shortest valid path from entry to exit, using `N`, `E`, `S`, `W`

All lines end with `\n`. Cells of the `"42"` pattern are fully closed (`F`).

The `"42"` pattern needs room: for mazes smaller than 10x10 it is omitted, and an error message is printed on the console (stderr).

## Maze Generation Algorithm

- **Chosen Algorithm:** an iterative **Recursive Backtracker** (randomized depth-first search with an explicit stack), followed, when `PERFECT=False`, by a **braiding pass** that removes dead ends and opens the corners and the centre.

How it works:

1. The cells of the `"42"` pattern are reserved first (fully closed and marked as visited), so the search never carves through them.
2. The DFS starts at the entry cell. At each step it picks a random unvisited neighbour (shuffled with a local `random.Random(seed)`), removes the wall between the two cells, and pushes the neighbour on the stack. When a cell has no unvisited neighbour, it backtracks.
3. If `PERFECT=True`, the result is kept as is.
4. If `PERFECT=False`, the four corners and the centre are opened, then each dead end gets one extra wall removed. Before every removal, a check makes sure it would not create a 3x3 open area.

- **Why This Algorithm:**
  - The DFS produces a **spanning tree** of the free cells: all cells are connected, there is exactly one path between any two cells (a perfect maze).
  - Reserving the `"42"` cells before carving is trivial, because they are simply treated as already visited.
  - Each wall removed from a perfect maze adds exactly one loop, so the second pass creates loops in a controlled way for the Pac-Man board, while the 3x3 check enforces the "corridors at most 2 cells wide" rule.
  - It produces long, winding corridors, which makes mazes more interesting to solve than other algorithms with many short dead ends.
  - It is simple, fast (linear in the number of cells), and the stack avoids Python's recursion limit on large mazes.

The shortest path is computed with a breadth-first search, which returns a shortest path from entry to exit.

## Code Reusability (`mazegen`)

The generation logic is encapsulated in a standalone class, `MazeGenerator`, in the `mazegen` package. It knows nothing about the configuration file, the terminal or `sys.exit`. It is distributed as a pip-installable package (`mazegen-*.whl` / `mazegen-*.tar.gz`) at the root of the repository, built from `pyproject.toml`, with `LICENSE.md` governing reuse terms.

### Build and Installation

```bash
python3 -m venv .build_venv && source .build_venv/bin/activate
pip install --upgrade pip build
python -m build                          # creates dist/mazegen-1.0.0-*
cp dist/mazegen-*.whl .
pip install ./mazegen-1.0.0-py3-none-any.whl
```

### Usage Example

```python
from mazegen import MazeGenerator

# Instantiate with custom parameters (no config file needed)
generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=True,
    seed=42,
)

generator.generate()                 # returns None, it fills generator.grid
grid = generator.grid                # list of rows; each cell is a dict
                                     # {"N","E","S","W"}: 0 = open, 1 = wall,
                                     # 2 = fixed wall (border / "42")
moves = generator.solution           # string such as "SSEENW..."
cells = generator.solve()            # list of (x, y) from entry to exit
generator.save_output_file("maze.txt")

generator.reset()                    # clears the grid to generate again
generator.generate()
```

- **Custom Parameters:** `width`, `height`, `entry` and `exit` (as `(x, y)` tuples), `perfect` (default `False`) and `seed` (default `None`, meaning random) are passed to the constructor. Invalid values (non-positive size, coordinates out of bounds, `entry == exit`, entry or exit on the `"42"` pattern) raise a `ValueError`.
- **Accessing Structure & Solution:**
  - `generator.grid[row][col]` gives the four walls of a cell. Note that the grid is indexed `[row][col]`, while `entry`, `exit` and the solution cells are `(x, y)`.
  - `generator.solve()` returns the shortest path as a list of `(x, y)` cells; `generator.solution` returns the same path as a string of moves.
  - `generator.save_output_file(path)` writes the hexadecimal format described above.
- **Optional hook:** `generator.on_step` can be set to a callable with no arguments. It is called after each change to the grid, which allows a caller to animate the generation.

## Advanced Features & Bonuses

- **Step-by-step generation animation:** the maze is drawn while it is being carved (corridors growing from the entry, then walls disappearing during the Pac-Man pass). The generator only exposes the optional `on_step` callback; all drawing and timing live in `maze_decoder.py`. Large mazes skip frames to keep the animation short, and it is disabled automatically if the maze does not fit in the terminal.
- **Shortest-path animation:** the solution is revealed progressively from entry to exit when the path is shown.
- **Animation toggle** (menu option 6) controls both animations.
- **Pac-Man mode** (menu option 7): Pac-Man starts in the centre and wanders randomly through the corridors, eating pac-gums until the whole board is cleared. He avoids turning back unless he is in a dead end. It is purely a display feature built on top of the generated grid; `Ctrl-C` returns to the menu.
- **Color palettes:** 5 palettes for walls and path, rotated from the menu.

## Team and Project Management

- **Team Roles:**
  - `cmastrom`: maze generation algorithm (backtracker, `"42"` pattern, Pac-Man pass), shortest-path solver, hexadecimal output exporter.
  - `ishlepch`: refactoring of the generator into the standalone `MazeGenerator` class, terminal renderer, animations and bonus features, packaging (`mazegen`, `pyproject.toml`).
  - Shared: configuration parser and error handling, README, testing.
- **Planning & Evolution:** initially was decided to make parsing, then generation, then solver, then display, then packaging and testing. The first version of the generator was tightly coupled to the configuration file and used `sys.exit`, with the solver in a separate module. During review we refactored it into a standalone `MazeGenerator` that takes parameters directly, raises `ValueError`, uses a local random instance for reproducibility, and includes its own solver. Configuration parsing moved to its own module. Bonus animations and Pac-Man mode were added last.
- **What Worked Well:** the separation between the reusable generator, the configuration parser and the display layer, which let us change one part without touching the others. Testing the generator across many seeds and both modes also caught problems early.
- **What Could Be Improved:** a formal automated test suite instead of ad-hoc scripts; adding other generation algorithms; using python libraries for visualisation instead of terminal.
- **Tools Used:** Python 3.10+, Git, `Makefile`, `flake8`, `mypy`, `build` / `setuptools` for packaging, and an ad-hoc audit script to check maze validity across seeds.

## Resources

- **Maze Generation & Graph Theory:**
  - [Jamis Buck: Maze Generation: Algorithm Recap](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap)
  - [Think Labyrinth: Maze Algorithms](https://www.astrolog.org/labyrnth/algrithm.htm)
- **Python Standards & Packaging:**
  - [PEP 257: Docstring Conventions](https://peps.python.org/pep-0257/)
  - [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
  - [Python `random` module](https://docs.python.org/3/library/random.html)
- **Terminal Display:**
  - [ANSI escape codes](https://en.wikipedia.org/wiki/ANSI_escape_code)
- **AI Usage Disclosure:**
  - AI was used to clarify concepts and discuss possible improvements to code readability and efficiency. All generated code and text were reviewed, tested and understood by the team before being kept.