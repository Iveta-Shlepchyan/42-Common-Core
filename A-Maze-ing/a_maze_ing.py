import sys
from maze_generator import Maze
from maze_decoder import decoder
from maze_solver import Player, solve_maze, save_path_to_output


def clear_screen() -> None:
    print("\033[2J\033[H", end="", flush=True)


if __name__ == "__main__":
    try:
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

        config_path = sys.argv[1]

        maze = Maze(config_path)
        maze.generate()

        player = Player(maze.entry)
        path = solve_maze(maze, player)
        save_path_to_output(maze, path)

        while game is True:
            decoder(maze, solver, color)
            if err is True:
                print("\033[31m[Error]\033[0m " +
                      "Use one of the diplayed commands")
                err = False
            elif gen is True:
                print("\033[35m[update]\033[0m Maze generated successfully" +
                      f" and saved in '{maze.output_file}'!")
                gen = False
            else:
                print()
            print("\033[0m=== Amazing ===")
            print("1. re-generate a new maze")
            print("2. show / hide the shortest path")
            print("3. rotate maze colors")
            print("4. quit")
            a = input("Choice?(1-4) ")
            if a == "1":
                gen = True
                maze.reset()
                clear_screen()
                maze.generate()
                player = Player(maze.entry)
                path = solve_maze(maze, player)
                save_path_to_output(maze, path)
            elif a == "2":
                clear_screen()
                if solver is False:
                    solver = True
                else:
                    solver = False
            elif a == "3":
                clear_screen()
                if color < 4:
                    color += 1
                else:
                    color = 0
            elif a == "4":
                clear_screen()
                game = False
            else:
                clear_screen()
                err = True

    except KeyboardInterrupt:
        # Gestisce la pressione di Ctrl+C in modo pulito
        print("\n\033[33m[Exit]\033[0m Program interrupted by user. Goodbye!")
        sys.exit(0)
