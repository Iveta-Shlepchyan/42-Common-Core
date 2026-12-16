from mazegen import MazeGenerator as Maze
from typing import Callable, Optional
import time
import random
import shutil


def decoder(maze: Maze, solved: bool, color: int,
            upto: Optional[int] = None,
            pacman: Optional[tuple[int, int]] = None,
            eaten: Optional[set[tuple[int, int]]] = None) -> None:
    """
    This function is used to decode the maze and
    print it in the terminal with different colors.
    It also handles the toggle feature for
    showing or not showing the shortest path,
    and pacman printing.
    """
    grid = maze.grid

    colors = [("\033[94m", "\033[33m"), ("\033[91m", "\033[36m"),
              ("\033[92m", "\033[35m"), ("\033[93m", "\033[32m"),
              ("\033[97m", "\033[31m")]

    if solved is False:
        print(colors[color][0] + "+---" * maze.width + "+")
        for r in range(maze.height):
            bot = f"{colors[color][0]}+\033[0m"
            mid = f"{colors[color][0]}|\033[0m"

            for c in range(maze.width):
                if (
                    grid[r][c]["N"] == 2
                    and grid[r][c]["E"] == 2
                    and grid[r][c]["S"] == 2
                    and grid[r][c]["W"] == 2
                ):
                    mid += "\033[0m███"
                elif pacman == (c, r):
                    mid += "\033[93m C \033[0m"
                elif maze.entry == (c, r):
                    mid += "\033[0m E "
                elif maze.exit == (c, r):
                    mid += "\033[0m X "
                elif eaten is not None and (c, r) not in eaten:
                    mid += "\033[0m \033[2m·\033[0m "
                else:
                    mid += "   "

                if grid[r][c]["E"] == 0:
                    mid += " "
                else:
                    mid += f"{colors[color][0]}|\033[0m"

                if grid[r][c]["S"] == 0:
                    bot += f"{colors[color][0]}   +\033[0m"
                else:
                    bot += f"{colors[color][0]}---+\033[0m"

            print(mid)
            print(bot)

    else:
        path_set = set(maze.solve()[:upto])
        print(colors[color][0] + "+---" * maze.width + "+")

        for r in range(maze.height):
            bot = f"{colors[color][0]}+\033[0m"
            mid = f"{colors[color][0]}|\033[0m"

            for c in range(maze.width):
                if (
                    grid[r][c]["N"] == 2
                    and grid[r][c]["E"] == 2
                    and grid[r][c]["S"] == 2
                    and grid[r][c]["W"] == 2
                        ):
                    mid += "\033[0m███"
                elif maze.entry == (c, r):
                    mid += "\033[0m E "
                elif maze.exit == (c, r):
                    mid += "\033[0m X "
                elif (c, r) in path_set:
                    mid += f"{colors[color][1]} # \033[0m"
                elif eaten is not None and (c, r) not in eaten:
                    mid += "\033[0m \033[2m·\033[0m "
                else:
                    mid += "   "

                if grid[r][c]["E"] == 0:
                    mid += " "
                else:
                    mid += f"{colors[color][0]}|\033[0m"

                if grid[r][c]["S"] == 0:
                    bot += f"{colors[color][0]}   +\033[0m"
                else:
                    bot += f"{colors[color][0]}---+\033[0m"

            print(mid)
            print(bot)


def animate_generation(maze: Maze, color: int,
                       delay: float = 0.015) -> Callable[[], None]:
    """Return a callback that redraws the maze during generation."""
    every = max(1, (maze.width * maze.height) // 150)
    counter = 0

    def step() -> None:
        """Redraw the maze every few calls."""
        nonlocal counter
        counter += 1
        if counter % every:
            return
        print("\033[H", end="")
        decoder(maze, False, color)
        time.sleep(delay)

    return step


def animate_path(maze: Maze, color: int, delay: float = 0.03) -> None:
    """Draw the shortest path progressively, from entry to exit."""
    path = maze.solve()
    stride = max(1, len(path) // 60)
    print("\033[?25l", end="")
    try:
        for n in range(stride, len(path) + stride, stride):
            print("\033[H", end="")
            decoder(maze, True, color, n)
            time.sleep(delay)
    finally:
        print("\033[?25h", end="")


MOVES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}


def _needed_size(maze: Maze) -> tuple[int, int]:
    """Return the (columns, lines) the terminal needs for Pac-Man."""
    return 4 * maze.width + 2, 2 * maze.height + 2


def _fits(maze: Maze) -> bool:
    """Tell whether the terminal is big enough for the maze."""
    cols, lines = _needed_size(maze)
    size = shutil.get_terminal_size()
    return size.columns >= cols and size.lines >= lines


def pacman_wander(maze: Maze, color: int,
                  delay: float = 0.08) -> None:
    """Let Pac-Man walk randomly and eat pac-gums. Ctrl-C stops it."""
    cols, lines = _needed_size(maze)
    if not _fits(maze):
        size = shutil.get_terminal_size()
        print("\033[33m[Info]\033[0m Terminal too small for Pac-Man: "
              f"need {cols}x{lines}, have {size.columns}x{size.lines}.")
        return

    grid = maze.grid
    total = sum(1 for r in range(maze.height) for c in range(maze.width)
                if not all(grid[r][c][d] == 2 for d in "NESW"))
    x, y = maze.width // 2, maze.height // 2
    eaten = {(x, y)}
    last = ""
    rng = random.Random()

    print("\033[?25l", end="")
    try:
        while len(eaten) < total:
            print("\033[H", end="")
            decoder(maze, False, color, pacman=(x, y), eaten=eaten)
            print(f"\033[0mPac-Man: {len(eaten)}/{total} pac-gums "
                  "(Ctrl-C to stop)\033[K")
            time.sleep(delay)

            options = [d for d in "NESW" if grid[y][x][d] == 0]
            if len(options) > 1 and last:
                options = [d for d in options if d != OPPOSITE[last]]
            last = rng.choice(options)
            dx, dy = MOVES[last]
            x, y = x + dx, y + dy
            eaten.add((x, y))
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[?25h", end="")
