import os


class _Fail(Exception):
    pass


_TABLES = {}


def _tables(n):
    t = _TABLES.get(n)
    if t is not None:
        return t
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    peers = []
    cell_units = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + x for x in range(n) if x != c]
                + [x * n + c for x in range(n) if x != r]
            ))
            cell_units.append((r, n + c))
    full = (1 << n) - 1
    lt_mask = [0] * (n + 2)
    gt_mask = [0] * (n + 2)
    for k in range(n + 2):
        if k >= 1:
            lt_mask[k] = (1 << (k - 1)) - 1
        if k <= n:
            gt_mask[k] = full ^ ((1 << k) - 1)
    t = (peers, units, cell_units, full, lt_mask, gt_mask)
    _TABLES[n] = t
    return t


def _solve(n, grid, ineq):
    peers, units, cell_units, full, lt_mask, gt_mask = _tables(n)
    m = n * n
    up = [[] for _ in range(m)]    # cells that must be greater than i
    down = [[] for _ in range(m)]  # cells that must be smaller than i
    for a, b in ineq:
        up[a].append(b)
        down[b].append(a)
    up = [tuple(x) for x in up]
    down = [tuple(x) for x in down]
    dom0 = [(1 << (v - 1)) if v else full for v in grid]

    def settle(dom, init, root):
        inq = bytearray(m)
        queue = []
        for i in init:
            if not inq[i]:
                inq[i] = 1
                queue.append(i)
        dirty = bytearray(2 * n)
        dirty_list = []

        def mark_dirty(i, _cu=cell_units, _dirty=dirty,
                       _append=dirty_list.append):
            u, w = _cu[i]
            if not _dirty[u]:
                _dirty[u] = 1
                _append(u)
            if not _dirty[w]:
                _dirty[w] = 1
                _append(w)

        if root:
            for u in range(2 * n):
                dirty[u] = 1
                dirty_list.append(u)
        else:
            for i in init:
                mark_dirty(i)
        single_done = bytearray(m)
        head = 0
        while True:
            while head < len(queue):
                i = queue[head]
                head += 1
                inq[i] = 0
                d = dom[i]
                if up[i]:
                    mask = gt_mask[(d & -d).bit_length()]
                    for j in up[i]:
                        nd = dom[j] & mask
                        if nd != dom[j]:
                            if not nd:
                                raise _Fail
                            dom[j] = nd
                            if not inq[j]:
                                inq[j] = 1
                                queue.append(j)
                            mark_dirty(j)
                if down[i]:
                    mask = lt_mask[d.bit_length()]
                    for j in down[i]:
                        nd = dom[j] & mask
                        if nd != dom[j]:
                            if not nd:
                                raise _Fail
                            dom[j] = nd
                            if not inq[j]:
                                inq[j] = 1
                                queue.append(j)
                            mark_dirty(j)
                if d & (d - 1) == 0 and not single_done[i]:
                    single_done[i] = 1
                    keep = ~d
                    for j in peers[i]:
                        nd = dom[j] & keep
                        if nd != dom[j]:
                            if not nd:
                                raise _Fail
                            dom[j] = nd
                            if not inq[j]:
                                inq[j] = 1
                                queue.append(j)
                            mark_dirty(j)
            if not dirty_list:
                return
            units_now = dirty_list[:]
            del dirty_list[:]
            for u in units_now:
                dirty[u] = 0
                once = 0
                twice = 0
                for c in units[u]:
                    d = dom[c]
                    twice |= once & d
                    once |= d
                if once != full:
                    raise _Fail
                hidden = once & ~twice
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for c in units[u]:
                        if dom[c] & bit:
                            if dom[c] != bit:
                                if dom[c] & (dom[c] - 1) == 0:
                                    raise _Fail
                                dom[c] = bit
                                if not inq[c]:
                                    inq[c] = 1
                                    queue.append(c)
                                mark_dirty(c)
                            break

    def search(dom, init, root):
        try:
            settle(dom, init, root)
        except _Fail:
            return None
        best_pc = 99
        cands = []
        for i in range(m):
            pc = dom[i].bit_count()
            if pc > 1:
                if pc < best_pc:
                    best_pc = pc
                    cands = [i]
                elif pc == best_pc:
                    cands.append(i)
        if not cands:
            return dom
        if len(cands) == 1:
            best = cands[0]
        else:
            best = cands[0]
            best_deg = -1
            for i in cands:
                deg = 0
                for j in peers[i]:
                    if dom[j].bit_count() > 1:
                        deg += 1
                for j in up[i]:
                    if dom[j].bit_count() > 1:
                        deg += 2
                for j in down[i]:
                    if dom[j].bit_count() > 1:
                        deg += 2
                if deg > best_deg:
                    best_deg = deg
                    best = i
        d = dom[best]
        vals = []
        while d:
            bit = d & -d
            d ^= bit
            vals.append(bit)
        if len(down[best]) > len(up[best]):
            vals.reverse()
        for bit in vals:
            child = dom[:]
            child[best] = bit
            r = search(child, (best,), False)
            if r is not None:
                return r
        return None

    sol = search(dom0, range(m), True)
    return [d.bit_length() for d in sol]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for fn in os.listdir(in_dir):
        if fn.endswith(".in"):
            name = fn
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = list(map(int, f.read().split()))
    pos = 1
    t = data[0]
    digits = " 12345678"
    out_lines = []
    for _ in range(t):
        n = data[pos]
        k = data[pos + 1]
        pos += 2
        m = n * n
        grid = data[pos:pos + m]
        pos += m
        ineq = []
        ineq_append = ineq.append
        for _ in range(k):
            r1 = data[pos]
            c1 = data[pos + 1]
            r2 = data[pos + 2]
            c2 = data[pos + 3]
            pos += 4
            ineq_append((r1 * n + c1, r2 * n + c2))
        sol = _solve(n, grid, ineq)
        digit_of = digits.__getitem__
        for r in range(n):
            out_lines.append(" ".join(map(digit_of, sol[r * n:(r + 1) * n])))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(("\n".join(out_lines) + "\n").encode())
    os._exit(0)


if __name__ == "__main__":
    main()
