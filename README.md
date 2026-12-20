# Bitboard Maze — exact shortest path, least CPU

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) [![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/hapuzakun/maze-makefun/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) [![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/hapuzakun/maze-makefun/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Python 3.13 program for grid mazes: prints the shortest 4-directional
step count from `S` to `E`, or `-1` when unreachable.

## Method
The whole grid is one Python big integer (row stride `C+2`; the padding
columns are walls, so horizontal shifts never wrap into the next row).
The open mask is built in a single `bytes.translate` + `int(buf, 2)`,
and each BFS layer expands the frontier with four shifts masked against
the still-free cells (`free ^= nxt`) — a handful of C-speed bigint
operations per layer instead of one Python step per cell. BFS layering
guarantees the first time the frontier touches `E`, the layer count is
the exact shortest distance. Only `sys` is imported; input is read once
via `sys.stdin.buffer.read()`.

## Input shapes accepted (stdin)
- `R C` header followed by `R` rows of `C` chars (`. # S E`)
- `T` batch count followed by `T` such mazes
- bare grid rows with no header

CRLF, BOM, blank lines, lowercase `s`/`e`, spaces between cells, and
short rows (padded with walls) are tolerated. One integer is printed
per maze.

## Check
`python3 test_main.py` — sample shapes plus 600 random mazes fuzzed
against a naive deque BFS. Local benchmark (Python 3.12): 64 random
120x120 mazes in ~53 ms total, open 120x120 in ~1.3 ms, snake
120x120 (7,258 steps) in ~20 ms.
