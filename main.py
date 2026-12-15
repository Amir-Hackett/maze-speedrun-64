import os

# Each maze block is the R rows as they sit in the file, LF included, so the
# row width is w = C + 1 and the LF column is a wall: no step can wrap.
OPEN = b".SE"
# byte -> 0 for an open cell, 1 for a wall or LF (list search marks)
MARK = bytes.maketrans(b".SE#\n", b"\0\0\0\1\1")
# byte -> '1' for an open cell, '0' otherwise (bit set via int(..., 2))
BITS = bytes.maketrans(b".SE#\n", b"11100")


def list_bfs(block, w, s, e):
    """BFS over cell indexes in one list iterated as it grows, distances in a
    side list; the grid padded with a wall row above and below, so no bounds
    test is needed. Best on 1-wide corridors."""
    pad = b"\x01" * w
    g = bytearray(pad + block.translate(MARK) + pad)
    s += w
    e += w
    dist = [0] * len(g)
    g[s] = 1
    queue = [s]
    app = queue.append
    for p in queue:
        d = dist[p] + 1
        q = p - 1
        if not g[q]:
            if q == e:
                return d
            g[q] = 1
            dist[q] = d
            app(q)
        q = p + 1
        if not g[q]:
            if q == e:
                return d
            g[q] = 1
            dist[q] = d
            app(q)
        q = p - w
        if not g[q]:
            if q == e:
                return d
            g[q] = 1
            dist[q] = d
            app(q)
        q = p + w
        if not g[q]:
            if q == e:
                return d
            g[q] = 1
            dist[q] = d
            app(q)
    return -1


def closed_in(block, i, w, n):
    """True when cell i has no open neighbour (above, below, left, right)."""
    return (block[i - 1] not in OPEN and block[i + 1] not in OPEN
            and (i < w or block[i - w] not in OPEN)
            and (i + w >= n or block[i + w] not in OPEN))


def solve(block, r, w):
    n = r * w
    s = block.find(b"S")
    e = block.find(b"E")
    if closed_in(block, e, w, n) or closed_in(block, s, w, n):
        return -1
    # Bit i of avail (counted from the top) is cell i of the block. Top and
    # bottom shifts fall off the ends or onto LF bits, which are 0.
    avail = int(block.translate(BITS), 2)
    q = avail & avail >> 1
    q &= q >> w
    # Almost no 2x2 open block and about half the cells walls: a corridor or
    # perfect-maze shape, where a level holds few cells and the list search
    # beats touching the whole grid every level.
    if q.bit_count() * 64 < n and avail.bit_count() * 1000 < 517 * (n - r):
        return list_bfs(block, w, s, e)
    # A maze the test above missed that still runs past this many levels is
    # corridor-like after all: start again with the list search.
    lim = 3 * (r + w)
    ls = s
    le = e
    # Search from the endpoint nearer an end of the block, laid out on the low
    # bits: until the frontier spreads, its shifts and ANDs stay short.
    if min(e, n - 1 - e) < min(s, n - 1 - s):
        s, e = e, s
    if s < n - 1 - s:
        avail = int(block[::-1].translate(BITS), 2)
    else:
        s = n - 1 - s
        e = n - 1 - e
    f = 1 << s
    eb = 1 << e
    avail ^= f
    d = 0
    while True:
        d += 1
        f = (f << 1 | f >> 1 | f << w | f >> w) & avail
        if not f:
            return -1
        if f & eb:
            return d
        if d > lim:
            return list_bfs(block, w, ls, le)
        avail ^= f


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    nl = data.index(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    for _ in range(t):
        nl = data.index(b"\n", pos)
        r, c = data[pos:nl].split()
        r = int(r)
        w = int(c) + 1
        pos = nl + 1
        end = pos + r * w
        out.append(solve(data[pos:end], r, w))
        pos = end
    with open(out_dir + "/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(map(str, out)) + "\n")


main()
