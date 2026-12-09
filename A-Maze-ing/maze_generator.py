import random
import sys
from typing import Dict, List, Set, Tuple


class Maze:

    def __init__(self, config_path: str) -> None:
        self.width: int = 0
        self.height: int = 0
        self.entry: Tuple[int, int] = (0, 0)
        self.exit: Tuple[int, int] = (0, 0)
        self.output_file: str = ""
        self.perfect: bool = False

        self.reset()
        self.read_config(config_path)
        self.init_grid()

    def reset(self) -> None:
        self.grid: List[List[Dict[str, int]]] = []
        self.visited: Set[Tuple[int, int]] = set()
        self.init_grid()

    def read_config(self, config_path: str) -> None:
        keys_found = set()

        try:
            with open(config_path, "r", encoding="utf-8") as file:
                for line_number, line in enumerate(file, start=1):
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue

                    if "=" not in line:
                        raise ValueError("\033[31m[Error]\033[0m " +
                                         f"Line {line_number}:" +
                                         "Invalid format.")

                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip()

                    if key == "WIDTH":
                        self.width = int(value)
                    elif key == "HEIGHT":
                        self.height = int(value)
                    elif key == "ENTRY":
                        x, y = value.split(",")
                        self.entry = (int(x), int(y))
                    elif key == "EXIT":
                        x, y = value.split(",")
                        self.exit = (int(x), int(y))
                    elif key == "OUTPUT_FILE":
                        self.output_file = value
                    elif key == "PERFECT":
                        self.perfect = value.lower() == "true"
                    else:
                        continue

                    keys_found.add(key)

        except FileNotFoundError:
            print("\033[31m[Error]\033[0m " +
                  f"Config file '{config_path}'" +
                  " not found.", file=sys.stderr)
            sys.exit(1)
        except ValueError as err:
            print("\033[31m[Error]\033[0m " +
                  f"Configuration file error: {err}", file=sys.stderr)
            sys.exit(1)
        except Exception as err:
            print("\033[31m[Error]\033[0m Unexpected " +
                  f"error while reading config: {err}", file=sys.stderr)
            sys.exit(1)

        required_keys = {"WIDTH", "HEIGHT", "ENTRY",
                         "EXIT", "OUTPUT_FILE", "PERFECT"}
        missing_keys = required_keys - keys_found
        if missing_keys:
            print("\033[31m[Error]\033[0m Missing required" +
                  f" parameters: {missing_keys}", file=sys.stderr)
            sys.exit(1)

        self._validate_data()

    def _validate_data(self) -> None:
        if self.width <= 0 or self.height <= 0:
            print("\033[31m[Error]\033[0m WIDTH and " +
                  "HEIGHT must be greater than 0.", file=sys.stderr)
            sys.exit(1)

        entry_x, entry_y = self.entry
        if not (0 <= entry_x < self.width and 0 <= entry_y < self.height):
            print("\033[31m[Error]\033[0m ENTRY " +
                  f"coordinates {self.entry}" +
                  " out of bounds.", file=sys.stderr)
            sys.exit(1)

        exit_x, exit_y = self.exit
        if not (0 <= exit_x < self.width and 0 <= exit_y < self.height):
            print("\033[31m[Error]\033[0m EXIT " +
                  f"coordinates {self.exit}" +
                  " out of bounds.", file=sys.stderr)
            sys.exit(1)

        if self.entry == self.exit:
            print("\033[31m[Error]\033[0m ENTRY " +
                  "and EXIT coordinates" +
                  " cannot be identical.", file=sys.stderr)
            sys.exit(1)

        if not self.output_file:
            print("\033[31m[Error]\033[0m OUTPUT_FILE " +
                  "parameter cannot be empty.", file=sys.stderr)
            sys.exit(1)

    def init_grid(self) -> None:
        self.grid = [
            [{"N": 1, "E": 1, "S": 1, "O": 1} for _ in range(self.width)]
            for _ in range(self.height)
        ]
        max_r = self.height - 1
        max_c = self.width - 1

        for r in range(self.height):
            for c in range(self.width):
                if r == 0:
                    self.grid[r][c]["N"] = 2
                if r == max_r:
                    self.grid[r][c]["S"] = 2
                if c == 0:
                    self.grid[r][c]["O"] = 2
                if c == max_c:
                    self.grid[r][c]["E"] = 2

    def reserve_42_pattern(self) -> None:
        if self.width < 10 or self.height < 10:
            print("\033[33m[Warning]\033[0m " +
                  "Maze too small for '42' pattern.")
            return

        center_r = self.height // 2
        center_c = self.width // 2

        cells_42 = [
            (center_r - 2, center_c - 3), (center_r - 1, center_c - 3),
            (center_r, center_c - 3),
            (center_r, center_c - 2), (center_r, center_c - 1),
            (center_r - 2, center_c - 1), (center_r - 1, center_c - 1),
            (center_r + 1, center_c - 1), (center_r + 2, center_c - 1),
            (center_r - 2, center_c + 1), (center_r - 2, center_c + 2),
            (center_r - 2, center_c + 3),
            (center_r - 1, center_c + 3),
            (center_r, center_c + 1), (center_r, center_c + 2),
            (center_r, center_c + 3),
            (center_r + 1, center_c + 1),
            (center_r + 2, center_c + 1), (center_r + 2, center_c + 2),
            (center_r + 2, center_c + 3),
        ]

        for r, c in cells_42:
            if 0 <= r < self.height and 0 <= c < self.width:
                self.grid[r][c] = {"N": 2, "E": 2, "S": 2, "O": 2}
                self.visited.add((r, c))

    def carve_passages(self, start_r: int, start_c: int) -> None:
        stack = [(start_r, start_c)]
        self.visited.add((start_r, start_c))

        while stack:
            r, c = stack[-1]

            directions = [
                (-1, 0, "N", "S"),
                (1, 0, "S", "N"),
                (0, 1, "E", "O"),
                (0, -1, "O", "E"),
            ]
            random.shuffle(directions)

            moved = False
            for dr, dc, direct, opp_direct in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.height and 0 <= nc < self.width:
                    if (
                        (nr, nc) not in self.visited
                        and self.grid[r][c][direct] != 2
                        and self.grid[nr][nc][opp_direct] != 2
                    ):
                        self.grid[r][c][direct] = 0
                        self.grid[nr][nc][opp_direct] = 0
                        self.visited.add((nr, nc))
                        stack.append((nr, nc))
                        moved = True
                        break

            if not moved:
                stack.pop()

    def _would_create_3x3_open_area(self, r: int, c: int, d: str) -> bool:
        opp = {"N": "S", "S": "N", "E": "O", "O": "E"}[d]
        dr, dc = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "O": (0, -1)}[d]

        self.grid[r][c][d] = 0
        self.grid[r + dr][c + dc][opp] = 0

        has_3x3 = False
        for top_r in range(max(0, r - 2), min(self.height - 2, r + 1)):
            for left_c in range(max(0, c - 2), min(self.width - 2, c + 1)):
                open_area = True
                for i in range(3):
                    for j in range(3):
                        curr_r, curr_c = top_r + i, left_c + j
                        if j < 2 and self.grid[curr_r][curr_c]["E"] != 0:
                            open_area = False
                        if i < 2 and self.grid[curr_r][curr_c]["S"] != 0:
                            open_area = False
                if open_area:
                    has_3x3 = True
                    break

        self.grid[r][c][d] = 1
        self.grid[r + dr][c + dc][opp] = 1

        return has_3x3

    def _open_corners_and_center(self) -> None:
        corners = [
            (0, 0),
            (0, self.width - 1),
            (self.height - 1, 0),
            (self.height - 1, self.width - 1),
        ]
        for r, c in corners:
            for d, opp, dr, dc in [("S", "N", 1, 0), ("E", "O", 0, 1),
                                   ("N", "S", -1, 0), ("O", "E", 0, -1)]:
                nr, nc = r + dr, c + dc
                if (
                     0 <= nr < self.height
                     and 0 <= nc < self.width
                     and self.grid[r][c][d] == 1
                     ):
                    self.grid[r][c][d] = 0
                    self.grid[nr][nc][opp] = 0
                    break

    def make_pacman_board(self) -> None:
        if self.perfect:
            return

        self._open_corners_and_center()

        dead_ends = []
        for r in range(self.height):
            for c in range(self.width):
                closed_walls = sum(1
                                   for d in ["N", "E", "S", "O"]
                                   if self.grid[r][c][d] != 0)
                if closed_walls == 3:
                    dead_ends.append((r, c))

        random.shuffle(dead_ends)
        for r, c in dead_ends:
            possible_walls = []
            for d, opp, dr, dc in [("N", "S", -1, 0), ("S", "N", 1, 0),
                                   ("E", "O", 0, 1), ("O", "E", 0, -1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.height and 0 <= nc < self.width:
                    if self.grid[r][c][d] == 1 and self.grid[nr][nc][opp] == 1:
                        possible_walls.append((d, opp, dr, dc))

            for d, opp, dr, dc in possible_walls:
                if not self._would_create_3x3_open_area(r, c, d):
                    self.grid[r][c][d] = 0
                    self.grid[r + dr][c + dc][opp] = 0
                    break

    def cell_to_hex(self, r: int, c: int) -> str:
        cell = self.grid[r][c]
        n_bit = 1 if cell["N"] > 0 else 0
        e_bit = 1 if cell["E"] > 0 else 0
        s_bit = 1 if cell["S"] > 0 else 0
        o_bit = 1 if cell["O"] > 0 else 0

        val = (n_bit * 1) + (e_bit * 2) + (s_bit * 4) + (o_bit * 8)
        return format(val, "X")

    def save_output_file(self) -> None:
        with open(self.output_file, "w", encoding="utf-8") as file:
            for r in range(self.height):
                row_hex = "".join(self.cell_to_hex(r, c)
                                  for c in range(self.width))
                file.write(f"{row_hex}\n")

            file.write("\n")
            file.write(f"{self.entry[0]},{self.entry[1]}\n")
            file.write(f"{self.exit[0]},{self.exit[1]}\n")
            file.write("PATH_PLACEHOLDER\n")

    def generate(self) -> None:
        self.reserve_42_pattern()
        start_r, start_c = self.entry[1], self.entry[0]
        self.carve_passages(start_r, start_c)
        self.make_pacman_board()
        self.save_output_file()
