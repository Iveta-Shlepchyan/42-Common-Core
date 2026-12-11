import sys

from config_parser import parse_config
from mazegen import MazeGenerator as Maze
from maze_decoder import decoder


def clear_screen() -> None:
    print("\033[2J\033[H", end="", flush=True)


def regenerate(maze: Maze, output_file: str) -> None:
    maze.reset()
    maze.generate()
    maze.solve()
    maze.save_output_file(output_file)


def main() -> None:
    clear_screen()
    game = True
    solver = False
    err = False
    gen = True
    color = 0

    if len(sys.argv) < 2:
        print("\033[31m[Error]\033[0m Missing configuration file.")
        print("\033[33m[usage]\033[0m python main.py <config_file>")
        sys.exit(1)

    cfg = parse_config(sys.argv[1])
    output_file = cfg["OUTPUT_FILE"]

    maze = Maze(
        width=cfg["WIDTH"],
        height=cfg["HEIGHT"],
        entry=cfg["ENTRY"],
        exit=cfg["EXIT"],
        perfect=cfg["PERFECT"],
        seed=cfg["SEED"],
    )
    maze.generate()
    maze.solve()
    maze.save_output_file(output_file)

    while game is True:
        decoder(maze, solver, color)
        if err is True:
            print("\033[31m[Error]\033[0m " +
                  "Use one of the diplayed commands")
            err = False
        elif gen is True:
            print("\033[35m[update]\033[0m Maze generated successfully" +
                  f" and saved in '{output_file}'!")
            gen = False
        else:
            print()
        print("\033[0m=== Amazing ===")
        print("1. re-generate a new maze")
        print("2. show / hide the shortest path")
        print("3. rotate maze colors")
        print("4. toggle perfect/imperfect and regenerate "
              "\033[31m(maze is now {})\033[31m)\033[0m".format(
                  "\033[32mperfect" if maze.perfect
                  else "\033[33mimperfect"))
        print("5. quit")
        a = input("Choice?(1-5) ")
        if a == "1":
            gen = True
            clear_screen()
            regenerate(maze, output_file)
        elif a == "2":
            clear_screen()
            solver = not solver
        elif a == "3":
            clear_screen()
            color = color + 1 if color < 4 else 0
        elif a == "4":
            maze.perfect = not maze.perfect
            gen = True
            clear_screen()
            regenerate(maze, output_file)
        elif a == "5":
            clear_screen()
            game = False
        else:
            clear_screen()
            err = True


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\033[33m[Exit]\033[0m Program interrupted by user. Goodbye!")
        sys.exit(0)
    except FileNotFoundError:
        print(f"\033[31m[Error]\033[0m Config file '{sys.argv[1]}' "
              "not found.", file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError) as err:
        print(f"\033[31m[Error]\033[0m {err}", file=sys.stderr)
        sys.exit(1)
    except Exception as err:
        print(f"\033[31m[Error]\033[0m Unexpected error: {err}",
              file=sys.stderr)
        sys.exit(1)
