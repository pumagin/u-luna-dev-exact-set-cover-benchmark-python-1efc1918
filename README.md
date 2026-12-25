# Exact Set Cover Benchmark (Python)

[![make.fun bounty](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![make.fun rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/pumagin/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![make.fun reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/pumagin/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover for a batch of instances (universe up to 40
elements, up to 64 subsets per instance), written in pure Python 3.13
standard library. `main.py` reads the single input file in `/input` and
writes one answer per instance (the fewest subsets covering the
universe, or `-1` if impossible) to the matching file in `/output`.

## Method

Subsets are held as integer bitmasks. Empty, duplicate and dominated
subsets (a subset of another subset, which can always be swapped for
the larger one) are discarded, and elements are relabelled by
increasing frequency so the lowest set bit of an uncovered mask is a
rarest uncovered element. A greedy cover gives an upper bound; the
largest subsets' sizes and a packing of elements no two of which
share a subset give lower bounds. A depth-first decision search then
tries to cover with that many subsets, one more, and so on, branching
on the rarest uncovered element over the subsets containing it, with
packing/size pruning and a memo of uncovered masks already shown
impossible at shallow depths.

Verified byte-for-byte against all four public examples in the kit,
and against brute force on thousands of small random instances.
