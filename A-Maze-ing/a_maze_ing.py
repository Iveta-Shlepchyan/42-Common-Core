import sys

from config_parser import parse_config
from mazegen import MazeGenerator as Maze
from maze_decoder import (
    decoder, animate_generation,
    animate_path, pacman_wander,
)


def clear_screen() -> None:
    """
    This function is used to clear the terminal window.
    """
    print("\033[2J\033[3J\033[H", end="", flush=True)


def regenerate(maze: Maze, output_file: str, color: int,
               animate: bool) -> None:
    """
    Resets, regenerates, solves, and saves a new maze.
    Optionally animates the generation process if toggle is on.
    """
    maze.reset()
    if animate:
        maze.on_step = animate_generation(maze, color)
        print("\033[?25l", end="")
    try:
        maze.generate()
    finally:
        maze.on_step = None
        if animate:
            print("\033[?25h", end="")
    maze.solve()
    maze.save_output_file(output_file)
    clear_screen()


def main() -> None:
    """
    This is the main, which handles all the startup generation functions,
    and then it enters the main "game" loop where it
    takes care for all the commands from terminal.
    """
    clear_screen()
    game = True
    solver = False
    err = False
    gen = True
    color = 0
    animate = True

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
        seed=cfg.get("SEED"),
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
              "\033[31m(maze is now {}\033[31m)\033[0m".format(
                  "\033[32mperfect" if maze.perfect
                  else "\033[33mimperfect"))
        print("5. turn {} the animation".format(
            "\033[33moff\033[0m" if animate else "\033[32mon\033[0m"))
        print("6. let Pac-Man wander in the maze")
        print("7. quit")
        a = input("Choice?(1-7) ")
        clear_screen()
        if a == "1":
            gen = True
            solver = False
            regenerate(maze, output_file, color, animate)
        elif a == "2":
            if not solver and animate:
                animate_path(maze, color)
                clear_screen()
            solver = not solver
        elif a == "3":
            clear_screen()
            color = color + 1 if color < 4 else 0
        elif a == "4":
            maze.perfect = not maze.perfect
            gen = True
            solver = False
            regenerate(maze, output_file, color, animate)
        elif a == "5":
            animate = not animate
        elif a == "6":
            pacman_wander(maze, color)
        elif a == "7":
            game = False
            clear_screen()
        else:
            err = True


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\033[33m[Exit]\033[0m Program interrupted by user. Goodbye!")
        sys.exit(0)
    except FileNotFoundError as err:
        print(f"\033[31m[Error]\033[0m {err}", file=sys.stderr)
        sys.exit(1)
    except MemoryError:
        print("\033[31m[Error]\033[0m Not enough memory to generate "
              "this maze; reduce WIDTH and HEIGHT.", file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError) as err:
        print(f"\033[31m[Error]\033[0m {err}", file=sys.stderr)
        sys.exit(1)
    except Exception as err:
        print(f"\033[31m[Error]\033[0m Unexpected error: {err}",
              file=sys.stderr)
        sys.exit(1)
