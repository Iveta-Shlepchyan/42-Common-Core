import sys
import random
from typing import Callable, Dict, List, Optional, Set, Tuple


MAX_MAZE_CELLS = 250_000


class MazeGenerator:
    """
    This is the main class that genaretes and stores the generated maze.

    It validates the data from the config and it
    can reset itself for the generation of a new maze.

    The function "reserve_42_pattern" checks if the maze
    is big enought to host the pattern and, if it can,
    it reserves the cells making them unsable by the mazegen

    It also saves the exadecimal output in the "maze.txt" file.
    """
    def __init__(self, width: int, height: int,
                 entry: Tuple[int, int], exit: Tuple[int, int],
                 perfect: bool = False,
                 seed: Optional[int] = None) -> None:
        self.width: int = width
        self.height: int = height
        self.entry: Tuple[int, int] = entry
        self.exit: Tuple[int, int] = exit
        self.perfect: bool = perfect
        self.seed: Optional[int] = seed
        self._rng = random.Random(seed)
        self.on_step: Optional[Callable[[], None]] = None

        self._validate_data()
        self.reset()

    def reset(self) -> None:
        self._path: List[Tuple[int, int]] = []
        self.grid: List[List[Dict[str, int]]] = []
        self.visited: Set[Tuple[int, int]] = set()
        self.init_grid()

    def _validate_data(self) -> None:
        if (
            not isinstance(self.width, int)
            or isinstance(self.width, bool)
            or not isinstance(self.height, int)
            or isinstance(self.height, bool)
        ):
            raise ValueError("WIDTH and HEIGHT must be integers.")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("WIDTH and HEIGHT must be greater than 0.")
        if self.width > MAX_MAZE_CELLS // self.height:
            raise ValueError(
                f"Maze dimensions exceed the maximum supported area of "
                f"{MAX_MAZE_CELLS:,} cells."
            )

        for name, point in (("ENTRY", self.entry), ("EXIT", self.exit)):
            if (
                not isinstance(point, tuple)
                or len(point) != 2
                or any(not isinstance(value, int) or isinstance(value, bool)
                       for value in point)
            ):
                raise ValueError(
                    f"{name} must be a pair of integer coordinates."
                )

        for name, (x, y) in (("ENTRY", self.entry), ("EXIT", self.exit)):
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{name} coordinates {(x, y)} "
                                 "out of bounds.")

        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT cannot be identical.")

        cells_42 = self._compute_42_cells()
        for name, (x, y) in (("ENTRY", self.entry), ("EXIT", self.exit)):
            if (y, x) in cells_42:
                raise ValueError(f"{name} {(x, y)} cannot be on the "
                                 "'42' pattern.")

    def init_grid(self) -> None:
        self.grid = [
            [{"N": 1, "E": 1, "S": 1, "W": 1} for _ in range(self.width)]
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
                    self.grid[r][c]["W"] = 2
                if c == max_c:
                    self.grid[r][c]["E"] = 2

    def _compute_42_cells(self) -> Set[Tuple[int, int]]:
        """
        Return the (row, col) cells of the '42' pattern
        (empty if too small).
        """
        if self.width < 10 or self.height < 10:
            return set()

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
        return set(cells_42)

    def reserve_42_pattern(self) -> None:
        if self.width < 10 or self.height < 10:
            print("\033[31m[Error]\033[0m Maze too small for the '42' "
                  "pattern (minimum 10x10), pattern omitted.",
                  file=sys.stderr)
            return

        for r, c in self._compute_42_cells():
            self.grid[r][c] = {"N": 2, "E": 2, "S": 2, "W": 2}
            self.visited.add((r, c))

    def carve_passages(self, start_r: int, start_c: int) -> None:
        stack = [(start_r, start_c)]
        self.visited.add((start_r, start_c))

        while stack:
            r, c = stack[-1]

            directions = [
                (-1, 0, "N", "S"),
                (1, 0, "S", "N"),
                (0, 1, "E", "W"),
                (0, -1, "W", "E"),
            ]
            self._rng.shuffle(directions)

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
                        self._notify()
                        moved = True
                        break

            if not moved:
                stack.pop()

    def _would_create_3x3_open_area(self, r: int, c: int, d: str) -> bool:
        opp = {"N": "S", "S": "N", "E": "W", "W": "E"}[d]
        dr, dc = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}[d]
        nr, nc = r + dr, c + dc

        if not (0 <= nr < self.height and 0 <= nc < self.width):
            return True
        if self.grid[r][c][d] != 1 or self.grid[nr][nc][opp] != 1:
            return True

        self.grid[r][c][d] = 0
        self.grid[nr][nc][opp] = 0

        has_3x3 = False
        min_top_r = max(0, min(r, nr) - 2)
        max_top_r = min(self.height - 3, max(r, nr))
        min_left_c = max(0, min(c, nc) - 2)
        max_left_c = min(self.width - 3, max(c, nc))

        for top_r in range(min_top_r, max_top_r + 1):
            for left_c in range(min_left_c, max_left_c + 1):
                open_area = True
                for i in range(3):
                    for j in range(3):
                        curr_r, curr_c = top_r + i, left_c + j
                        if self.grid[curr_r][curr_c]["N"] == 2 and i == 0:
                            pass
                        if (
                            self.grid[curr_r][curr_c]["N"] == 2
                            and self.grid[curr_r][curr_c]["E"] == 2
                            and self.grid[curr_r][curr_c]["S"] == 2
                            and self.grid[curr_r][curr_c]["W"] == 2
                        ):
                            open_area = False
                            break
                        if j < 2 and self.grid[curr_r][curr_c]["E"] != 0:
                            open_area = False
                        if i < 2 and self.grid[curr_r][curr_c]["S"] != 0:
                            open_area = False
                    if not open_area:
                        break
                if open_area:
                    has_3x3 = True
                    break
            if has_3x3:
                break

        self.grid[r][c][d] = 1
        self.grid[nr][nc][opp] = 1

        return has_3x3

    def _open_corners_and_center(self) -> None:
        corners = [
            (0, 0),
            (0, self.width - 1),
            (self.height - 1, 0),
            (self.height - 1, self.width - 1),
        ]
        for r, c in corners:
            if not (0 <= r < self.height and 0 <= c < self.width):
                continue
            for d, opp, dr, dc in [
                ("S", "N", 1, 0),
                ("E", "W", 0, 1),
                ("N", "S", -1, 0),
                ("W", "E", 0, -1),
            ]:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < self.height
                    and 0 <= nc < self.width
                    and self.grid[r][c][d] == 1
                    and self.grid[nr][nc][opp] == 1
                    and not self._would_create_3x3_open_area(r, c, d)
                ):
                    self.grid[r][c][d] = 0
                    self.grid[nr][nc][opp] = 0
                    break

        center_r = self.height // 2
        center_c = self.width // 2
        for d, opp, dr, dc in [
            ("E", "W", 0, 1),
            ("S", "N", 1, 0),
            ("W", "E", 0, -1),
            ("N", "S", -1, 0),
        ]:
            nr, nc = center_r + dr, center_c + dc
            if (
                0 <= center_r < self.height
                and 0 <= center_c < self.width
                and 0 <= nr < self.height
                and 0 <= nc < self.width
                and self.grid[center_r][center_c][d] == 1
                and self.grid[nr][nc][opp] == 1
                and not self._would_create_3x3_open_area(center_r, center_c, d)
            ):
                self.grid[center_r][center_c][d] = 0
                self.grid[nr][nc][opp] = 0
                break

    def make_pacman_board(self) -> None:
        if self.perfect:
            return

        self._open_corners_and_center()

        dead_ends = []
        for r in range(self.height):
            for c in range(self.width):
                closed_walls = sum(
                    1
                    for d in ["N", "E", "S", "W"]
                    if self.grid[r][c][d] != 0
                )
                if closed_walls == 3:
                    dead_ends.append((r, c))

        self._rng.shuffle(dead_ends)
        for r, c in dead_ends:
            possible_walls = []
            for d, opp, dr, dc in [
                ("N", "S", -1, 0),
                ("S", "N", 1, 0),
                ("E", "W", 0, 1),
                ("W", "E", 0, -1),
            ]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.height and 0 <= nc < self.width:
                    if self.grid[r][c][d] == 1 and self.grid[nr][nc][opp] == 1:
                        possible_walls.append((d, opp, dr, dc))

            for d, opp, dr, dc in possible_walls:
                if not self._would_create_3x3_open_area(r, c, d):
                    self.grid[r][c][d] = 0
                    self.grid[r + dr][c + dc][opp] = 0
                    self._notify()
                    break

    def cell_to_hex(self, r: int, c: int) -> str:
        cell = self.grid[r][c]
        n_bit = 1 if cell["N"] > 0 else 0
        e_bit = 1 if cell["E"] > 0 else 0
        s_bit = 1 if cell["S"] > 0 else 0
        w_bit = 1 if cell["W"] > 0 else 0

        val = (n_bit * 1) + (e_bit * 2) + (s_bit * 4) + (w_bit * 8)
        return format(val, "X")

    def save_output_file(self, output_file: str) -> None:
        with open(output_file, "w", encoding="utf-8") as file:
            for r in range(self.height):
                file.write("".join(self.cell_to_hex(r, c)
                                   for c in range(self.width)) + "\n")
            file.write("\n")
            file.write(f"{self.entry[0]},{self.entry[1]}\n")
            file.write(f"{self.exit[0]},{self.exit[1]}\n")
            file.write(f"{self.solution}\n")

    def generate(self) -> None:
        self.reserve_42_pattern()
        start_r, start_c = self.entry[1], self.entry[0]
        self.carve_passages(start_r, start_c)
        self.make_pacman_board()

    def solve(self) -> List[Tuple[int, int]]:
        start, goal = self.entry, self.exit
        queue: List[Tuple[int, int]] = [start]
        idx = 0
        parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {
            start: None
        }

        while idx < len(queue):
            c, r = queue[idx]
            idx += 1

            if (c, r) == goal:
                path: List[Tuple[int, int]] = []
                curr: Optional[Tuple[int, int]] = goal
                while curr is not None:
                    path.append(curr)
                    curr = parent[curr]
                path.reverse()
                self._path = path
                return path

            for nc, nr, wall in [(c, r - 1, "N"), (c + 1, r, "E"),
                                 (c, r + 1, "S"), (c - 1, r, "W")]:
                if (0 <= nc < self.width and 0 <= nr < self.height
                        and self.grid[r][c][wall] == 0
                        and (nc, nr) not in parent):
                    parent[(nc, nr)] = (c, r)
                    queue.append((nc, nr))

        self._path = []
        return []

    @property
    def solution(self) -> str:
        if not self._path:
            self.solve()
        moves = {(0, -1): "N", (1, 0): "E", (0, 1): "S", (-1, 0): "W"}
        return "".join(
            moves[(b[0] - a[0], b[1] - a[1])]
            for a, b in zip(self._path, self._path[1:])
        )

    def _notify(self) -> None:
        if self.on_step is not None:
            self.on_step()
