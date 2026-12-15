import os
from collections import deque


def solve(r, c, rows):
    sr = sc = er = ec = 0
    for i in range(r):
        row = rows[i]
        j = row.find("S")
        if j >= 0:
            sr, sc = i, j
        j = row.find("E")
        if j >= 0:
            er, ec = i, j
    dist = [[-1] * c for _ in range(r)]
    dist[sr][sc] = 0
    q = deque([(sr, sc)])
    while q:
        i, j = q.popleft()
        d = dist[i][j]
        if i == er and j == ec:
            return d
        for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= ni < r and 0 <= nj < c and rows[ni][nj] != "#" and dist[ni][nj] < 0:
                dist[ni][nj] = d + 1
                q.append((ni, nj))
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in os.listdir(in_dir) if f.endswith(".in")][0]
    with open(os.path.join(in_dir, name)) as f:
        lines = f.read().split("\n")
    t = int(lines[0])
    pos = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[pos].split())
        out.append(solve(r, c, lines[pos + 1:pos + 1 + r]))
        pos += 1 + r
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(map(str, out)) + "\n")


main()
