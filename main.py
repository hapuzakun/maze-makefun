#!/usr/bin/env python3
"""Exact shortest path in grid mazes, bit-parallel BFS.

Input shapes (stdin): "R C" header + R rows, "T" batch of such mazes,
or bare grid rows. Cells: . # S E (s/e and spaces between cells also
accepted, CRLF/BOM/blank lines tolerated, short rows padded with walls).
Output: one integer per maze, shortest 4-directional steps S->E, or -1.

Method: the whole grid is one Python bigint (stride C+2, padding columns
are walls so shifts never wrap). The open mask is built in one
bytes.translate + int(buf, 2); each BFS layer is four shifts masked
against the still-free cells, all C-speed bigint work.
"""
import sys

# Bitboard idea: one bigint holds every cell, so one BFS layer is just
# four bigint shifts (left/right/up/down) ANDed with the free-cell mask.
# Padding columns of walls on both sides stop horizontal shifts from
# wrapping into the neighbouring row. Visited cells are removed from
# the free mask with XOR, so each cell is expanded exactly once and the
# layer count when the frontier first touches E is the exact distance.

# byte -> b'0' for wall, b'1' for open / S / E
_TABLE = bytes(48 if i == 35 else 49 for i in range(256))
_CELLS = frozenset(b".#SEse")


def _clean(line):
    """Grid line with spaces/tabs between cells removed, s/e uppercased."""
    return line.replace(b" ", b"").replace(b"\t", b"").upper()


def solve_rows(rows):
    """rows: list of bytes (any lengths); shortest S->E steps or -1."""
    rows = [_clean(r) for r in rows]
    R = len(rows)
    if not R:
        return -1
    C = max(len(r) for r in rows)
    if not C:
        return -1
    rows = [r.ljust(C, b"#") for r in rows]
    stride = C + 2
    start = target = -1
    for r, row in enumerate(rows):
        s = row.find(b"S")
        if s >= 0 and start < 0:
            start = r * stride + s + 1
        e = row.find(b"E")
        if e >= 0 and target < 0:
            target = r * stride + e + 1
    if start < 0 or target < 0:
        return -1
    if start == target:
        return 0
    # One bigint: highest row first, each row pad + reversed cells + pad,
    # so cell (r, c) lands on bit r*stride + c + 1.
    buf = b"".join(
        b"0" + rows[r].translate(_TABLE)[::-1] + b"0"
        for r in range(R - 1, -1, -1)
    )
    free = int(buf, 2) ^ (1 << start)
    target_bit = 1 << target
    frontier = 1 << start
    dist = 0
    while frontier:
        nxt = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & free
        dist += 1
        if nxt & target_bit:
            return dist
        free ^= nxt
        frontier = nxt
    return -1


def parse(data):
    """Yield mazes (list of row bytes) from raw stdin bytes."""
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    lines = [ln.strip() for ln in data.splitlines()]
    lines = [ln for ln in lines if ln]
    mazes = []
    i, n = 0, len(lines)
    while i < n:
        parts = lines[i].split()
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            r, c = int(parts[0]), int(parts[1])
            rows = lines[i + 1 : i + 1 + r]
            if len(rows) == r and r > 0:
                mazes.append([_clean(x)[:c].ljust(c, b"#") for x in rows])
                i += 1 + r
                continue
        if len(parts) == 1 and parts[0].isdigit() and i + 1 < n:
            # Batch count T: trust it only if a header follows.
            nxt = lines[i + 1].split()
            if len(nxt) == 2 and nxt[0].isdigit() and nxt[1].isdigit():
                i += 1
                continue
        cleaned = _clean(lines[i])
        if cleaned and set(cleaned) <= _CELLS:
            j = i
            while j < n:
                row = _clean(lines[j])
                if not row or not set(row) <= _CELLS:
                    break
                j += 1
            mazes.append(lines[i:j])
            i = j
            continue
        i += 1
    return mazes


def main():
    read = sys.stdin.buffer.read
    write = sys.stdout.write
    solve = solve_rows
    out = [str(solve(m)) for m in parse(read())]
    write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
