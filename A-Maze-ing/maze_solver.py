import random
from maze_generator import Maze


class Player:
    def __init__(self, cords: tuple[int, int]):
        self.cords = cords


def solve_maze(maze: Maze, p: Player) -> list[tuple[int, int]]:
    grid = maze.grid
    start = p.cords
    best: list[tuple[int, int]] = []

    for i in range(100):
        p.cords = start
        visited = {start}
        stack = [start]

        while p.cords != maze.exit and stack:
            c, r = p.cords

            N = grid[r][c]["N"]
            E = grid[r][c]["E"]
            S = grid[r][c]["S"]
            o = grid[r][c]["O"]

            available_moves = []
            if N == 0:
                available_moves.append((c, r - 1))
            if E == 0:
                available_moves.append((c + 1, r))
            if S == 0:
                available_moves.append((c, r + 1))
            if o == 0:
                available_moves.append((c - 1, r))

            unvisited_moves = [coord for coord in available_moves
                               if coord not in visited]

            if unvisited_moves:
                if i > 0 and random.random() < 0.3:
                    next_step = random.choice(unvisited_moves)
                else:
                    next_step = min(unvisited_moves, key=lambda coord:
                                    (maze.exit[0] - coord[0])**2 +
                                    (maze.exit[1] - coord[1])**2)
                visited.add(next_step)
                stack.append(next_step)
                p.cords = next_step
            else:
                stack.pop()
                if stack:
                    p.cords = stack[-1]

        if p.cords == maze.exit and (not best or len(stack) < len(best)):
            best = list(stack)

    return best


def save_path_to_output(maze: Maze, path: list[tuple[int, int]]) -> None:
    directions = []
    for i in range(len(path) - 1):
        c1, r1 = path[i]
        c2, r2 = path[i+1]

        if c2 == c1 and r2 == r1 - 1:
            directions.append("N")
        elif c2 == c1 + 1 and r2 == r1:
            directions.append("E")
        elif c2 == c1 and r2 == r1 + 1:
            directions.append("S")
        elif c2 == c1 - 1 and r2 == r1:
            directions.append("O")

    path_string = "".join(directions)

    with open(maze.output_file, "r", encoding="utf-8") as file:
        content = file.read()

    content = content.replace("PATH_PLACEHOLDER", path_string)

    with open(maze.output_file, "w", encoding="utf-8") as file:
        file.write(content)
