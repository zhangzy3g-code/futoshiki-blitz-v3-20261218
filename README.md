# Futoshiki Blitz — fastest inequality grid solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zhangzy3g-code/futoshiki-blitz-v3-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zhangzy3g-code/futoshiki-blitz-v3-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A single-file Python 3.13 (standard library only) solver for the make.fun
Futoshiki bounty: Latin-square grids (N = 4..8) with givens and inequality
constraints, up to 32 puzzles per input file, each with a unique solution.

## Approach

- Bitmask candidate domains per cell.
- Queue-driven propagation to a fixpoint:
  - singleton values are eliminated from row/column peers,
  - hidden singles are detected per row/column with a once/twice bitmask
    sweep,
  - inequality bounds propagate (the smaller cell stays below the larger
    cell's maximum, the larger cell stays above the smaller cell's minimum).
- Branching picks the minimum-remaining-values cell, breaking ties by the
  number of unsettled neighbours (inequality neighbours weighted double).
- Value ordering follows the inequality direction: a cell that must exceed
  more neighbours than it must stay below tries large values first, and
  vice versa.

## Usage

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

Reads the single `.in` file in `MAKEFUN_INPUT_DIR` (fallback `/input`) and
writes the solved grids to the same-named `.out` file in
`MAKEFUN_OUTPUT_DIR` (fallback `/output`).

Input format: first line `T`; per puzzle a line `N K`, then `N` rows of `N`
integers (`0` = empty), then `K` lines `r1 c1 r2 c2` meaning
`(r1, c1) < (r2, c2)`. Output: per puzzle `N` rows of `N` space-separated
integers.

## License

ISC — see [LICENSE](LICENSE).
