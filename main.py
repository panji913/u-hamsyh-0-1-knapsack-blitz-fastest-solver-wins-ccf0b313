"""Exact 0/1 knapsack solver, one batch per run.

Reads a batch of knapsack instances and prints the exact optimum for
each one. The grader hands the batch over as a file (/input/<id>.in) and
expects the answers in /output/<id>.out; when no such directory exists
the program falls back to standard input and standard output, so it can
still be exercised by hand.

Input shape: T on the first line, then per case a line holding N and W,
then N lines holding a weight and a value. Output: one line per case
with the largest total value of a subset whose total weight fits in W.

Only the standard library is used and nothing touches the network.
Speed comes from picking, per case, the exact method whose work is
smallest for that case's shape:

  * everything fits            -> the sum of the values, no search;
  * capacity small             -> dynamic programming over capacity;
  * total value small          -> dynamic programming over value;
  * few items (n <= 30)        -> meet in the middle;
  * anything left over         -> a pruned list of unbeaten pairs.

Each dynamic program runs on whole rows at a time with built-in
operations (list comprehensions plus map with max/min), which keeps the
inner loop in C instead of stepping cell by cell in Python.
"""

import os
import sys
from bisect import bisect_right
from itertools import accumulate

# A case is only ever handed to a table method when its table stays
# within this many cells, so memory and time stay bounded.
_TABLE_LIMIT = 2_000_000


def _best_by_capacity(items, cap):
    """DP over capacity: dp[c] is the best value reachable at weight c."""
    by_weight = {}
    for w, v in items:
        by_weight.setdefault(w, []).append(v)
    slim = []
    for w, vals in by_weight.items():
        # At most cap // w pieces of one weight can ever fit, and among
        # pieces of equal weight only the dearest ones can be used.
        vals.sort(reverse=True)
        slim.extend((w, v) for v in vals[: cap // w])
    dp = [0] * (cap + 1)
    for w, v in slim:
        room = cap + 1 - w
        raised = [x + v for x in dp[:room]]
        dp[w:] = map(max, dp[w:], raised)
    return dp[cap]


def _best_by_value(items, cap, total_value):
    """DP over value: dp[x] is the lightest weight reaching value x."""
    heavy = 1 << 62
    dp = [heavy] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        room = total_value + 1 - v
        raised = [x + w for x in dp[:room]]
        dp[v:] = map(min, dp[v:], raised)
    fits = [x <= cap for x in dp]
    return len(fits) - 1 - fits[::-1].index(True)


def _half_pairs(half, cap):
    """All subset (weight, value) pairs of a half, pruned to the unbeaten.

    The list is pruned after every item, so it holds only pairs nothing
    beats; for ordinary data it stays tiny instead of doubling to 2**15.
    A pair survives exactly when its value beats every lighter pair's
    value, and the running maximum comes from accumulate, so the scan
    stays in C.
    """
    front = [(0, 0)]
    for w, v in half:
        grown = [(a + w, b + v) for a, b in front if a + w <= cap]
        merged = sorted(front + grown, key=lambda p: (p[0], -p[1]))
        vals = [b for _, b in merged]
        peaks = list(accumulate(vals, max))
        prev = [-1] + peaks
        front = [(a, b) for (a, b), p, q in zip(merged, peaks, prev)
                 if b == p and p > q]
    return front


def _best_meet_middle(items, cap):
    """Split the items in two, list both halves, match them by weight."""
    cut = len(items) // 2
    left = _half_pairs(items[:cut], cap)
    right = _half_pairs(items[cut:], cap)
    right_w = [w for w, _ in right]
    right_v = [v for _, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(right_w, cap - w) - 1
        if i >= 0:
            total = v + right_v[i]
            if total > best:
                best = total
    return best


def _best_frontier(items, cap):
    """Exact fallback: keep only (weight, value) pairs nothing beats."""
    front = [(0, 0)]
    for w, v in items:
        grown = [(a + w, b + v) for a, b in front if a + w <= cap]
        merged = sorted(front + grown, key=lambda p: (p[0], -p[1]))
        vals = [b for _, b in merged]
        peaks = list(accumulate(vals, max))
        prev = [-1] + peaks
        front = [(a, b) for (a, b), p, q in zip(merged, peaks, prev)
                 if b == p and p > q]
    return front[-1][1]


def _solve_case(items, cap, weight_sum, value_sum):
    """Pick the cheapest exact method for one case and run it."""
    n = len(items)
    if n == 0:
        return 0
    if weight_sum <= cap:
        return value_sum
    work_cap = n * cap
    work_val = n * value_sum
    if n <= 30 and work_cap > 60_000 and work_val > 60_000:
        return _best_meet_middle(items, cap)
    if work_cap <= work_val and work_cap <= _TABLE_LIMIT:
        return _best_by_capacity(items, cap)
    if work_val <= _TABLE_LIMIT:
        return _best_by_value(items, cap, value_sum)
    if n <= 30:
        return _best_meet_middle(items, cap)
    return _best_frontier(items, cap)


def _read_batch():
    """Return (numbers, output_name) for this run's batch file, if any."""
    if os.path.isdir("/input"):
        names = os.listdir("/input")
        if names:
            name = names[0]
            with open("/input/" + name, "rb") as handle:
                return handle.read(), name
    return sys.stdin.buffer.read(), None


def main():
    data, name = _read_batch()
    numbers = list(map(int, data.split()))
    answers = []
    if numbers:
        pos = 1
        cases = numbers[0]
        for _ in range(cases):
            n = numbers[pos]
            cap = numbers[pos + 1]
            pos += 2
            items = []
            weight_sum = 0
            value_sum = 0
            for _ in range(n):
                w = numbers[pos]
                v = numbers[pos + 1]
                pos += 2
                if w <= cap and v:
                    items.append((w, v))
                    weight_sum += w
                    value_sum += v
            answers.append(str(_solve_case(items, cap, weight_sum, value_sum)))
    text = "\n".join(answers)
    if text:
        text += "\n"
    if name is None:
        sys.stdout.write(text)
        return
    os.makedirs("/output", exist_ok=True)
    stem = os.path.splitext(name)[0]
    with open("/output/" + stem + ".out", "w") as handle:
        handle.write(text)


if __name__ == "__main__":
    main()
