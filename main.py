import os
import sys

sys.setrecursionlimit(10000)

_PEERS = {}
_UNITS = {}


def _layout(n):
    peers = _PEERS.get(n)
    if peers is None:
        peers = []
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        for r in range(n):
            for c in range(n):
                cell_peers = [r * n + cc for cc in range(n) if cc != c]
                cell_peers += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(cell_peers))
        _PEERS[n] = peers
        _UNITS[n] = units
    return peers, _UNITS[n]


class _Budget(Exception):
    pass


def solve_one(n, givens, cons):
    m = n * n
    full = (1 << n) - 1
    peers, units = _layout(n)
    up = [[] for _ in range(m)]
    down = [[] for _ in range(m)]
    degree = [0] * m
    for a, b in cons:
        up[a].append(b)
        down[b].append(a)
        degree[a] += 1
        degree[b] += 1

    # Longest inequality chains give each cell a value window up front:
    # a cell below a chain of length L cannot hold a value <= L, and a
    # cell above a chain of length L cannot hold a value > n - L.
    lo = [1] * m
    hi = [n] * m
    for _ in range(n):
        moved = False
        for a, b in cons:
            if lo[b] <= lo[a]:
                lo[b] = lo[a] + 1
                moved = True
            if hi[a] >= hi[b]:
                hi[a] = hi[b] - 1
                moved = True
        if not moved:
            break

    dom = [((1 << hi[i]) - (1 << (lo[i] - 1))) & full for i in range(m)]
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    start = [i for i in range(m) if dom[i] != full]

    def propagate(d, stack):
        inq = bytearray(m)
        for i in stack:
            inq[i] = 1
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                di = d[i]
                if di == 0:
                    return False
                if di & (di - 1) == 0:
                    for p in peers[i]:
                        dp = d[p]
                        if dp & di:
                            dp &= ~di
                            if dp == 0:
                                return False
                            d[p] = dp
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                ups = up[i]
                if ups:
                    # Every cell above i must exceed i's smallest value.
                    keep = full ^ ((1 << (di & -di).bit_length()) - 1)
                    for p in ups:
                        dp = d[p]
                        ndp = dp & keep
                        if ndp != dp:
                            if ndp == 0:
                                return False
                            d[p] = ndp
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                downs = down[i]
                if downs:
                    # Every cell below i must stay under i's largest value.
                    keep = (1 << (di.bit_length() - 1)) - 1
                    for p in downs:
                        dp = d[p]
                        ndp = dp & keep
                        if ndp != dp:
                            if ndp == 0:
                                return False
                            d[p] = ndp
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
            # Hidden singles: a value that fits in only one cell of a row
            # or column belongs to that cell. A value that fits nowhere
            # in a unit is a contradiction.
            changed = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    di = d[i]
                    twice |= once & di
                    once |= di
                if once != full:
                    return False
                hidden = once & ~twice
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for i in unit:
                        if d[i] & bit:
                            if d[i] != bit:
                                d[i] = bit
                                if not inq[i]:
                                    inq[i] = 1
                                    stack.append(i)
                                changed = True
                            break
            if not changed:
                return True

    def search(d, budget):
        best = -1
        best_dom = 0
        best_cnt = n + 1
        best_deg = -1
        for i in range(m):
            di = d[i]
            cnt = di.bit_count()
            if 1 < cnt < best_cnt or (cnt == best_cnt and degree[i] > best_deg):
                best = i
                best_dom = di
                best_cnt = cnt
                best_deg = degree[i]
        if best < 0:
            return d
        if budget is not None:
            budget[0] -= 1
            if budget[0] < 0:
                raise _Budget
        rest = best_dom
        while rest:
            bit = rest & -rest
            rest ^= bit
            nd = d[:]
            nd[best] = bit
            if propagate(nd, [best]):
                found = search(nd, budget)
                if found is not None:
                    return found
        return None

    def probe(d):
        # Singleton consistency at the root: a candidate value whose
        # assignment propagates to a contradiction cannot be the answer.
        # Repeat to a fixed point because each removal can expose more.
        changed = True
        while changed:
            changed = False
            for i in range(m):
                di = d[i]
                if di & (di - 1) == 0:
                    continue
                rest = di
                while rest:
                    bit = rest & -rest
                    rest ^= bit
                    nd = d[:]
                    nd[i] = bit
                    if not propagate(nd, [i]):
                        d[i] &= ~bit
                        if d[i] == 0:
                            return False
                        if not propagate(d, [i]):
                            return False
                        changed = True
                        if d[i] & (d[i] - 1) == 0:
                            break
        return True

    if not propagate(dom, start):
        return None
    try:
        return search(dom, [250])
    except _Budget:
        # A puzzle that resists plain search gets the stronger root
        # probing pass, then a fresh unlimited search on what remains.
        if not probe(dom):
            return None
        return search(dom, None)


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        givens = nums[pos:pos + m]
        pos += m
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        solved = solve_one(n, givens, cons)
        for r in range(n):
            row = solved[r * n:(r + 1) * n]
            out_lines.append(" ".join(str(bit.bit_length()) for bit in row))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    in_dir = "/input"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve_all(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
