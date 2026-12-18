"""Futoshiki Blitz solver: bitmask domains + bound propagation + MRV search.

Reads a batch of puzzles from /input/<id>.in (MAKEFUN_INPUT_DIR overrides,
stdin as a local fallback) and writes the solved grids to /output/<id>.out.
Each cell keeps a bitmask of candidate values. Propagation carries
inequality bounds through empty cells (a < b caps a below b's maximum and
floors b above a's minimum), removes singleton values from row/column peers,
and places hidden singles; search branches on the smallest domain left.
"""
import os
import sys

# Per-size tables, built once: for value v (1..8) the masks of values below
# and above v, plus popcounts for every byte.
POP = [bin(i).count("1") for i in range(256)]
LESS = [0] * 9
GREATER = [0] * 9
for _v in range(1, 9):
    LESS[_v] = (1 << (_v - 1)) - 1
    GREATER[_v] = 0xFF ^ ((1 << _v) - 1)
BITVAL = [0] * 256
for _v in range(1, 9):
    BITVAL[1 << (_v - 1)] = _v
# Lowest / highest set bit value of a domain mask.
LOW = [0] * 256
HIGH = [0] * 256
for _m in range(1, 256):
    _b = _m & -_m
    LOW[_m] = BITVAL[_b]
    HIGH[_m] = _m.bit_length()


def solve(n, givens, ineq):
    """Return the solved grid as a list of n*n values."""
    cells = n * n
    full = (1 << n) - 1
    dom = [full] * cells
    peers = [[] for _ in range(cells)]
    for r in range(n):
        for c in range(n):
            i = r * n + c
            p = peers[i]
            for cc in range(n):
                if cc != c:
                    p.append(r * n + cc)
            for rr in range(n):
                if rr != r:
                    p.append(rr * n + c)
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    less_than = [[] for _ in range(cells)]   # cells this cell must be below
    greater_than = [[] for _ in range(cells)]
    for a, b in ineq:
        less_than[a].append(b)
        greater_than[b].append(a)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)

    def propagate(dom, stack):
        """Shrink domains in place; False on contradiction.

        stack holds cells whose domain just changed.
        """
        in_stack = [False] * cells
        for i in stack:
            in_stack[i] = True
        while stack:
            i = stack.pop()
            in_stack[i] = False
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                nd_peer = ~d
                for p in peers[i]:
                    pd = dom[p]
                    if pd & d:
                        pd &= nd_peer
                        if pd == 0:
                            return False
                        dom[p] = pd
                        if not in_stack[p]:
                            stack.append(p)
                            in_stack[p] = True
            lo = LOW[d]
            hi = HIGH[d]
            # i < b  =>  b > lo(i);  a < i  =>  a < hi(i)
            for b in less_than[i]:
                bd = dom[b] & GREATER[lo]
                if bd != dom[b]:
                    if bd == 0:
                        return False
                    dom[b] = bd
                    if not in_stack[b]:
                        stack.append(b)
                        in_stack[b] = True
            for a in greater_than[i]:
                ad = dom[a] & LESS[hi]
                if ad != dom[a]:
                    if ad == 0:
                        return False
                    dom[a] = ad
                    if not in_stack[a]:
                        stack.append(a)
                        in_stack[a] = True
        return True

    def hidden_singles(dom):
        """Place values that fit in one cell of a unit; True if any placed."""
        placed = False
        for unit in units:
            seen_once = 0
            seen_more = 0
            for i in unit:
                d = dom[i]
                seen_more |= seen_once & d
                seen_once |= d
            singles = seen_once & ~seen_more
            while singles:
                bit = singles & -singles
                singles ^= bit
                for i in unit:
                    if dom[i] & bit and dom[i] != bit:
                        dom[i] = bit
                        placed = True
                        break
        return placed

    def search(dom):
        # Propagate to a fixpoint, alternating bound/singleton propagation
        # with hidden singles.
        stack = list(range(cells))
        while True:
            if not propagate(dom, stack):
                return None
            if not hidden_singles(dom):
                break
            stack = list(range(cells))
        # Branch on the smallest domain with more than one value.
        best = -1
        best_size = 9
        for i in range(cells):
            size = dom[i].bit_count()
            if 1 < size < best_size:
                best_size = size
                best = i
                if size == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            got = search(child)
            if got is not None:
                return got
        return None

    solved = search(dom)
    return [BITVAL[d] for d in solved]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
        name = "stdin.in"
    nums = list(map(int, data.split()))
    pos = 0
    out_lines = []
    if nums:
        t = nums[0]
        pos = 1
        for _ in range(t):
            n, k = nums[pos], nums[pos + 1]
            pos += 2
            givens = nums[pos:pos + n * n]
            pos += n * n
            ineq = []
            for _ in range(k):
                r1, c1, r2, c2 = nums[pos:pos + 4]
                pos += 4
                ineq.append((r1 * n + c1, r2 * n + c2))
            grid = solve(n, givens, ineq)
            for r in range(n):
                out_lines.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    text = "\n".join(out_lines)
    if text:
        text += "\n"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
