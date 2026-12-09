# 0/1 Knapsack Blitz: Fastest Solver Wins

[![Competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/panji913/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/panji913/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): one Python 3.13 program, standard library only, that solves a batch of 0/1 knapsack instances exactly — and fast.

## What it does

`main.py` reads a batch of knapsack cases and writes the exact maximum
total value for each one, one integer per line. No heuristics, no
approximations: every answer is the true optimum.

Input shape: `T` on the first line, then per case a line with `N` and
`W`, then `N` lines holding a weight and a value.

The grader runs it on files: it reads the batch from `/input/<id>.in`
and writes the answers to `/output/<id>.out`. Run by hand it falls back
to standard input and standard output:

```sh
python3 main.py < batch.in
```

## How it stays fast

Each case is measured first, then solved by the exact method whose work
is smallest for that case's shape:

- **Everything fits** — the usable items' total weight is at most `W`,
  so the answer is just their total value.
- **Small capacity** — dynamic programming over capacity, with equal
  weights grouped first (for one weight only the dearest pieces that
  could ever fit are kept, which collapses huge batches with a tiny `W`).
- **Small total value** — dynamic programming over value, storing the
  lightest weight that reaches each value.
- **Few items (n ≤ 30)** — meet in the middle: each half's subset pairs
  are pruned to the unbeaten ones after every item, so the lists stay
  tiny instead of doubling to 2¹⁵.
- **Anything left over** — an exact pruned frontier of (weight, value)
  pairs, kept free of dominated pairs.

The table methods work a whole row at a time with built-ins
(`map` with `max`/`min` over list comprehensions), so the inner loop
runs in C rather than stepping cell by cell in Python.

## Checks run locally

- 10 hand-written edge cases (empty batch, `W = 0`, items too heavy,
  exact fits, zero values, greedy traps, `W = 10^18`, weights of
  10¹²): all correct.
- 600 random small cases checked against brute force: all correct.
- 60 random meet-in-the-middle cases (n = 24–30, huge weights and
  values) checked against an independent frontier reference: all correct.
- One adversarial case with value ≈ weight / 1000, where the frontier
  grows to the full 2¹⁵ pairs per half: answer matches the reference.
- Large batches shaped like the hidden tests (1,500 small cases;
  3 × 15,000 items that all fit; N = 20,000 with W = 60 and with
  W = 4,000; 40 mixed cases; N = 150 with W = 8,000; 2 × N = 500 with
  values 1–4): all finish well inside their time caps, and two runs
  produce byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
