import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    # Drop empty and dominated sets; dedupe.
    uniq = []
    seen = set()
    for s in sets:
        if s and s not in seen:
            seen.add(s)
            uniq.append(s)
    sets = [s for s in uniq if not any(s != t and s | t == t for t in uniq)]
    cover_all = 0
    for s in sets:
        cover_all |= s
    if cover_all != full:
        return -1
    # Sets covering each element, largest first.
    by_elem = [[] for _ in range(U)]
    for s in sets:
        m = s
        while m:
            b = m & -m
            by_elem[b.bit_length() - 1].append(s)
            m ^= b
    for lst in by_elem:
        lst.sort(key=lambda s: -bin(s).count('1'))
    max_size = max(bin(s).count('1') for s in sets)

    # Greedy upper bound.
    uncovered, greedy = full, 0
    while uncovered:
        s = max(sets, key=lambda s: bin(s & uncovered).count('1'))
        uncovered &= ~s
        greedy += 1
    best = [greedy]

    def dfs(uncovered, chosen):
        if not uncovered:
            if chosen < best[0]:
                best[0] = chosen
            return
        # Lower bound: even the largest set covers at most max_size new.
        remaining = bin(uncovered).count('1')
        if chosen + (remaining + max_size - 1) // max_size >= best[0]:
            return
        # Branch on the uncovered element with fewest covering sets.
        m, pick, pick_options = uncovered, -1, None
        while m:
            b = m & -m
            e = b.bit_length() - 1
            opts = by_elem[e]
            if pick_options is None or len(opts) < len(pick_options):
                pick, pick_options = e, opts
                if len(opts) <= 2:
                    break
            m ^= b
        # Try sets covering the most still-uncovered elements first.
        for s in sorted(pick_options, key=lambda s: -bin(s & uncovered).count('1')):
            dfs(uncovered & ~s, chosen + 1)

    dfs(full, 0)
    return best[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        U = next(it); M = next(it)
        sets = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
