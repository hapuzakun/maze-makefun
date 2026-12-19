import random
import subprocess
import sys
from collections import deque

from main import parse, solve_rows


def naive(rows):
    R, C = len(rows), len(rows[0])
    s = e = None
    for r in range(R):
        for c in range(C):
            if rows[r][c : c + 1] == b"S":
                s = (r, c)
            if rows[r][c : c + 1] == b"E":
                e = (r, c)
    dq = deque([(s[0], s[1], 0)])
    seen = {s}
    while dq:
        r, c, d = dq.popleft()
        if (r, c) == e:
            return d
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen \
                    and rows[nr][nc : nc + 1] != b"#":
                seen.add((nr, nc))
                dq.append((nr, nc, d + 1))
    return -1


def run_stdin(text):
    p = subprocess.run([sys.executable, "main.py"], input=text.encode(),
                       capture_output=True, check=True)
    return p.stdout.decode().strip()


# Sample shapes
assert run_stdin("4 5\nS.#..\n..#..\n.#..E\n.....\n") == "8"
assert run_stdin("3 3\nS#E\n###\n...\n") == "-1"
assert run_stdin("2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n") == "8\n-1"
assert run_stdin("S.E\n...\n") == "2"
assert run_stdin("1 2\nSE\n") == "1"
assert run_stdin("2 2\nS#\n#E\n") == "-1"

# Fuzz vs naive BFS
rng = random.Random(20261220)
for trial in range(600):
    R = rng.randint(1, 30)
    C = rng.randint(1, 30)
    if R * C < 2:
        continue
    cells = [b"#" if rng.random() < 0.3 else b"." for _ in range(R * C)]
    a, b = rng.sample(range(R * C), 2)
    cells[a], cells[b] = b"S", b"E"
    rows = [b"".join(cells[r * C:(r + 1) * C]) for r in range(R)]
    got, want = solve_rows(rows), naive(rows)
    assert got == want, (trial, rows, got, want)

print("all tests passed")
