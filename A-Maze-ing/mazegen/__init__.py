"""Reusable maze generation package (`mazegen`).

Quick usage example
-------------------
Instantiate `MazeGenerator`, optionally pass custom parameters such as
grid size, entry/exit coordinates, `perfect` mode, or `seed`,
and generate a maze:

    from mazegen import MazeGenerator

    gen = MazeGenerator(
        width=20,
        height=15,
        entry=(0, 0),
        exit=(19, 14),
        perfect=True,
        seed=42,
    )
    gen.generate()

Accessing structure and solution
--------------------------------
- `gen.grid`: 2D structure representing the cells and their walls.
- `gen.solution`: string of moves (N, E, S, W) leading from entry to exit.
- `gen.solve()`: list of (x, y) cells along the shortest path.
"""

from .maze_generator import MazeGenerator

__all__ = ["MazeGenerator"]
