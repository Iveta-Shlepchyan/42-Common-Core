from maze_generator import Maze


def decoder(maze: Maze, solved: bool, color: int) -> None:
    grid = maze.grid

    colors = [("\033[94m", "\033[33m"), ("\033[91m", "\033[36m"),
              ("\033[92m", "\033[35m"), ("\033[93m", "\033[32m"),
              ("\033[97m", "\033[31m")]

    if solved is False:
        print(colors[color][0] + "+---" * maze.width)
        for r in range(maze.height):
            bot = f"{colors[color][0]}+\033[0m"
            mid = f"{colors[color][0]}|\033[0m"

            for c in range(maze.width):
                if (
                    grid[r][c]["N"] == 2
                    and grid[r][c]["E"] == 2
                    and grid[r][c]["S"] == 2
                    and grid[r][c]["O"] == 2
                ):
                    mid += "\033[0m███"
                elif maze.entry == (c, r):
                    mid += "\033[0m E "
                elif maze.exit == (c, r):
                    mid += "\033[0m X "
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
        path_set = set(shortest_path(maze))
        print(colors[color][0] + "+---" * maze.width + "+")

        for r in range(maze.height):
            bot = f"{colors[color][0]}+\033[0m"
            mid = f"{colors[color][0]}|\033[0m"

            for c in range(maze.width):
                if (
                    grid[r][c]["N"] == 2
                    and grid[r][c]["E"] == 2
                    and grid[r][c]["S"] == 2
                    and grid[r][c]["O"] == 2
                        ):
                    mid += "\033[0m███"
                elif maze.entry == (c, r):
                    mid += "\033[0m E "
                elif maze.exit == (c, r):
                    mid += "\033[0m X "
                elif (c, r) in path_set:
                    mid += f"{colors[color][1]} # \033[0m"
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


def shortest_path(maze: Maze) -> list[tuple[int, int]]:
    with open("output.txt", "r", encoding="utf-8") as file:
        buff = file.readlines()

    path = buff[-1].strip()
    curr_x, curr_y = maze.entry
    path_cords = []

    for direction in path:
        if direction == 'N':
            curr_y -= 1
        elif direction == 'E':
            curr_x += 1
        elif direction == 'S':
            curr_y += 1
        elif direction == 'O':
            curr_x -= 1
        path_cords.append((curr_x, curr_y))

    return path_cords
