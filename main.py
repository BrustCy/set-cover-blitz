# Exact minimum set cover: branch and bound with packing lower bound.
import os
import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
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
    if full in sets:
        return 1
    by_elem = [[] for _ in range(U)]
    for s in sets:
        m = s
        while m:
            b = m & -m
            by_elem[b.bit_length() - 1].append(s)
            m ^= b
    for lst in by_elem:
        lst.sort(key=lambda s: -s.bit_count())
    sizes = sorted((s.bit_count() for s in sets), reverse=True)
    prefix = [0]
    for z in sizes:
        prefix.append(prefix[-1] + z)
    # Element -> union of sets covering it, for the packing bound.
    elem_union = []
    for lst in by_elem:
        u = 0
        for s in lst:
            u |= s
        elem_union.append(u)

    def lower_bound(uncovered):
        n = uncovered.bit_count()
        # Fewest largest sets whose sizes can reach n.
        lo = 1
        while prefix[lo] < n:
            lo += 1
        # Packing: elements no two of which share a set.
        pack, m = 0, uncovered
        while m:
            b = m & -m
            pack += 1
            m &= ~elem_union[b.bit_length() - 1]
        return lo if lo > pack else pack

    # Greedy upper bound.
    uncovered, greedy = full, 0
    while uncovered:
        s = max(sets, key=lambda s: (s & uncovered).bit_count())
        uncovered &= ~s
        greedy += 1

    failed = {}
    exact_memo = {}

    def components(uncovered):
        comps = []
        rest = uncovered
        while rest:
            seed = rest & -rest
            comp, frontier = seed, seed
            while frontier:
                nxt = 0
                m = frontier
                while m:
                    b = m & -m
                    nxt |= elem_union[b.bit_length() - 1]
                    m ^= b
                frontier = nxt & rest & ~comp
                comp |= frontier
            comps.append(comp)
            rest &= ~comp
        return comps

    def exact(uncovered):
        if not uncovered:
            return 0
        if uncovered in exact_memo:
            return exact_memo[uncovered]
        comps = components(uncovered)
        if len(comps) > 1:
            ans = sum(exact(c) for c in comps)
            exact_memo[uncovered] = ans
            return ans
        # Greedy upper bound for this component.
        rest, upper = uncovered, 0
        while rest:
            s = max(sets, key=lambda s: (s & rest).bit_count())
            rest &= ~s
            upper += 1
        ans = upper
        for k in range(lower_bound(uncovered), upper):
            if can(uncovered, k):
                ans = k
                break
        exact_memo[uncovered] = ans
        return ans

    def can(uncovered, depth):
        if not uncovered:
            return True
        if depth == 0 or lower_bound(uncovered) > depth:
            return False
        if failed.get(uncovered, -1) >= depth:
            return False
        # Branch on the uncovered element with fewest covering sets.
        m, options = uncovered, None
        while m:
            b = m & -m
            opts = by_elem[b.bit_length() - 1]
            if options is None or len(opts) < len(options):
                options = opts
                if len(opts) <= 2:
                    break
            m ^= b
        # Drop options dominated within this node.
        masks = []
        for s in options:
            ms = s & uncovered
            if not any(ms | t == t for t in masks):
                masks = [t for t in masks if t | ms != ms]
                masks.append(ms)
        for ms in sorted(masks, key=lambda s: -s.bit_count()):
            if can(uncovered & ~ms, depth - 1):
                return True
        if failed.get(uncovered, -1) < depth:
            failed[uncovered] = depth
        return False

    return exact(full)

def solve_bytes(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b''
    pos = 1
    out = []
    for _ in range(nums[0]):
        U, M = nums[pos], nums[pos + 1]
        pos += 2
        sets = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            mask = 0
            for e in nums[pos:pos + k]:
                mask |= 1 << e
            pos += k
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    return ('\n'.join(out) + '\n').encode()

def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith('.in')]
    except OSError:
        names = []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), 'rb') as f:
                result = solve_bytes(f.read())
            with open(os.path.join(out_dir, name[:-3] + '.out'), 'wb') as f:
                f.write(result)
    else:
        sys.stdout.buffer.write(solve_bytes(sys.stdin.buffer.read()))

if __name__ == '__main__':
    main()
