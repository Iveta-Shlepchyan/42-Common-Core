from mazegen import MazeGenerator


def audit(g: MazeGenerator) -> dict:
    h, w, grid = g.height, g.width, g.grid
    dirs = "NESW"
    cells = {(r, c) for r in range(h) for c in range(w)
             if not all(grid[r][c][d] == 2 for d in dirs)}

    edges = sum((grid[r][c]["E"] == 0) + (grid[r][c]["S"] == 0)
                for r, c in cells)
    loops = edges - len(cells) + 1      # valid once connected

    # connectivity from entry
    start = (g.entry[1], g.entry[0])
    seen, stack = {start}, [start]
    moves = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}
    while stack:
        r, c = stack.pop()
        for d, (dr, dc) in moves.items():
            n = (r + dr, c + dc)
            if grid[r][c][d] == 0 and n not in seen:
                seen.add(n)
                stack.append(n)

    dead_ends = sum(
        sum(grid[r][c][d] == 0 for d in dirs) == 1 for r, c in cells)

    open3x3 = 0
    for r in range(h - 2):
        for c in range(w - 2):
            if all((j == 2 or grid[r + i][c + j]["E"] == 0) and
                   (i == 2 or grid[r + i][c + j]["S"] == 0)
                   for i in range(3) for j in range(3)):
                open3x3 += 1

    special = [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1),
               (h // 2, w // 2)]
    return {
        "connected": seen == cells,
        "loops": loops,
        "dead_ends": dead_ends,
        "open_3x3": open3x3,
        "corners_center_open": all(p in cells for p in special),
    }


worst_loops, worst_dead = 999, 0
for perfect in (True, False):
    for seed in range(300):
        g = MazeGenerator(width=20, height=15, entry=(0, 0),
                          exit=(19, 14), perfect=perfect, seed=seed)
        g.generate()
        a = audit(g)
        assert a["connected"] and a["open_3x3"] == 0, (perfect, seed, a)
        if perfect:
            assert a["loops"] == 0 and a["dead_ends"] >= 0, (seed, a)
        else:
            assert a["loops"] >= 2 and a["corners_center_open"], (seed, a)
            worst_loops = min(worst_loops, a["loops"])
            worst_dead = max(worst_dead, a["dead_ends"])
print("OK. non-perfect: min loops", worst_loops, "max dead ends", worst_dead)