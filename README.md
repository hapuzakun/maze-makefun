# Bitboard Maze — exact shortest path, least CPU

Python 3.13 program for grid mazes: prints the shortest 4-directional
step count from `S` to `E`, or `-1` when unreachable.

## Method
The whole grid is one Python big integer (row stride `C+2`; the padding
columns are walls, so horizontal shifts never wrap into the next row).
Each BFS layer expands the frontier with four shifts and masks it against
the open-cell mask and the visited mask — a handful of C-speed bigint
operations per layer instead of one Python step per cell. BFS layering
guarantees the first time the frontier touches `E`, the layer count is
the exact shortest distance.

## Input shapes accepted (stdin)
- `R C` header followed by `R` rows of `C` chars (`. # S E`)
- `T` batch count followed by `T` such mazes
- bare grid rows with no header

One integer is printed per maze.

## Check
`python3 test_main.py` — sample shapes plus 600 random mazes fuzzed
against a naive deque BFS. Local benchmark: 64 random 120x120 mazes
solved in ~72 ms total.
