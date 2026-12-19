#!/usr/bin/env python3
"""Exact shortest path in grid mazes, bit-parallel BFS.

Reads mazes from stdin in any of these shapes:
  R C            followed by R rows of C chars (. # S E)
  T              followed by T mazes, each as above
  bare rows      grid lines only, no header
Prints one integer per maze: shortest 4-directional steps S->E, or -1.

Method: the whole grid is one Python big int (stride C+2, padding columns
are walls so shifts never wrap). Each BFS layer is four shifts, three ORs
and two ANDs on that int, so a layer costs O(cells/wordsize) in C speed
instead of one Python step per cell.
"""
import sys

# byte -> b'0' for wall, b'1' for anything else (open / S / E)
_TABLE = bytes(48 if i == 35 else 49 for i in range(256))


def solve_rows(rows):
    """rows: list of bytes, each the same length, containing one S and one E."""
    R = len(rows)
    C = len(rows[0])
    stride = C + 2
    open_mask = 0
    start = target = -1
    for r, row in enumerate(rows):
        # reversed so column c lands on bit r*stride + c + 1
        bits = int(row.translate(_TABLE)[::-1], 2) if C else 0
        open_mask |= bits << (r * stride + 1)
        s = row.find(b"S")
        if s >= 0:
            start = r * stride + s + 1
        e = row.find(b"E")
        if e >= 0:
            target = r * stride + e + 1
    if start < 0 or target < 0:
        return -1
    if start == target:
        return 0
    target_bit = 1 << target
    visited = 1 << start
    frontier = visited
    dist = 0
    while frontier:
        dist += 1
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & open_mask & ~visited
        if frontier & target_bit:
            return dist
        visited |= frontier
    return -1


def parse(data):
    """Yield mazes (list of row bytes) from raw stdin bytes."""
    lines = [ln.strip() for ln in data.split(b"\n")]
    lines = [ln for ln in lines if ln]
    mazes = []
    i = 0
    n = len(lines)
    while i < n:
        parts = lines[i].split()
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            r, c = int(parts[0]), int(parts[1])
            rows = lines[i + 1 : i + 1 + r]
            if len(rows) == r and all(len(x) >= c for x in rows):
                mazes.append([x[:c] for x in rows])
                i += 1 + r
                continue
        if len(parts) == 1 and parts[0].isdigit() and i + 1 < n:
            # Possible batch count T; only trust it if a header follows.
            nxt = lines[i + 1].split()
            if len(nxt) == 2 and nxt[0].isdigit() and nxt[1].isdigit():
                i += 1
                continue
        # Bare grid: consecutive lines made only of .#SE with equal length.
        if set(lines[i]) <= set(b".#SE"):
            j = i
            width = len(lines[i])
            while j < n and len(lines[j]) == width and set(lines[j]) <= set(b".#SE"):
                j += 1
            mazes.append(lines[i:j])
            i = j
            continue
        i += 1
    return mazes


def main():
    data = sys.stdin.buffer.read()
    out = [str(solve_rows(m)) for m in parse(data)]
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
