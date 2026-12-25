"""Exact minimum set cover for a batch of instances.

Method (written for this bounty):
  * subsets are held as Python int bitmasks over the universe;
  * empty, duplicate and dominated subsets (a subset of another subset,
    which can always be swapped for the larger one) are discarded;
  * elements are relabelled by increasing frequency, so the lowest set
    bit of an uncovered mask is always a rarest uncovered element;
  * a greedy cover gives an upper bound, and two lower bounds (the
    largest subsets' sizes, and a packing of elements no two of which
    share a subset) give a starting point;
  * a depth-first decision search then tries to cover with that many
    subsets, one more, and so on, branching on the rarest uncovered
    element over the subsets that contain it.  Nodes are pruned by the
    packing bound (recomputed on the uncovered mask, with early exit),
    by a size bound, and by remembering uncovered masks already shown
    impossible with at least as many subsets left at shallow depths.

Input/output follow the grader: the single file in /input is read and
the answers are written to the matching file in /output.  With no
/input directory the program falls back to stdin/stdout for local use.
"""

import os
import sys

sys.setrecursionlimit(10000)


def solve_one(u, masks):
    full = (1 << u) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1

    # Drop empty/duplicate subsets, then dominated ones.  Sorting by
    # decreasing size means a subset only needs checking against the
    # larger subsets already kept.
    uniq = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    kept = []
    for m in uniq:
        dominated = False
        for k in kept:
            if m & ~k == 0:
                dominated = True
                break
        if not dominated:
            kept.append(m)
    if kept[0] == full:
        return 1

    # Relabel elements rarest-first: rarest element becomes bit 0.
    freq = [0] * u
    for m in kept:
        mm = m
        while mm:
            b = mm & -mm
            freq[b.bit_length() - 1] += 1
            mm ^= b
    order = sorted(range(u), key=lambda e: freq[e])
    new_bit = [0] * u
    for new, old in enumerate(order):
        new_bit[old] = 1 << new
    masks = []
    for m in kept:
        nm = 0
        mm = m
        while mm:
            b = mm & -mm
            nm |= new_bit[b.bit_length() - 1]
            mm ^= b
        masks.append(nm)

    # Candidates per element (largest subsets first, as masks is sorted
    # that way) and, per element, every element sharing a subset with it.
    cand = [[] for _ in range(u)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            cand[b.bit_length() - 1].append(m)
            mm ^= b
    conflict = [0] * u
    for e in range(u):
        c = 0
        for m in cand[e]:
            c |= m
        conflict[e] = c

    # Greedy upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        best_gain = -1
        best_m = 0
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > best_gain:
                best_gain = g
                best_m = m
        uncovered &= ~best_m
        ub += 1

    max_size = masks[0].bit_count()

    # Lower bound 1: fewest of the largest subsets whose sizes reach u.
    total = 0
    lb = 0
    for m in masks:
        total += m.bit_count()
        lb += 1
        if total >= u:
            break
    # Lower bound 2: packing of pairwise non-co-coverable elements,
    # rarest first (the lowest set bit is the rarest remaining).
    packing = 0
    rest = full
    while rest:
        e = (rest & -rest).bit_length() - 1
        packing += 1
        rest &= ~conflict[e]
    if packing > lb:
        lb = packing
    if lb >= ub:
        return ub

    failed = {}

    def dfs(uncovered, remaining):
        if not uncovered:
            return True
        if remaining == 0:
            return False
        use_memo = remaining >= 4
        if use_memo and failed.get(uncovered, -1) >= remaining:
            return False
        if uncovered.bit_count() > remaining * max_size:
            return False
        # Packing bound on the uncovered elements, with early exit.
        cnt = 0
        rest = uncovered
        while rest:
            e = (rest & -rest).bit_length() - 1
            cnt += 1
            if cnt > remaining:
                return False
            rest &= ~conflict[e]
        # Branch on the rarest uncovered element (lowest set bit).
        be = (uncovered & -uncovered).bit_length() - 1
        if remaining == 1:
            for m in cand[be]:
                if m & uncovered == uncovered:
                    return True
            return False
        for m in cand[be]:
            if dfs(uncovered & ~m, remaining - 1):
                return True
        if use_memo and remaining > failed.get(uncovered, -1):
            failed[uncovered] = remaining
        return False

    for limit in range(lb, ub):
        if dfs(full, limit):
            return limit
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        u = nums[pos]
        mcount = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(mcount):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        out.append(str(solve_one(u, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
