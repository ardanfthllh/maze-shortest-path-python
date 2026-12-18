# maze-shortest-path-python

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/ardanfthllh/maze-shortest-path-python/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/ardanfthllh/maze-shortest-path-python/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest Python 3.13 maze shortest-path solver for the make.fun bounty
`u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447`.

The input file holds several mazes separated by one empty line. Each maze
is a rectangular grid of `#` walls, `.` open cells, one `S` start and one
`E` exit. For every maze the program writes the number of moves in a
shortest 4-directional path from `S` to `E`, or `-1` when `E` is
unreachable, one answer per line in file order.

## How it works

`main.py` (Python 3.13, standard library only) reads the single `.in`
file from `MAKEFUN_INPUT_DIR` (falling back to `/input`) and writes the
matching `.out` file to `MAKEFUN_OUTPUT_DIR` (falling back to `/output`).

The search is a bucket A\* (Dial's algorithm) with a Manhattan heuristic.
With unit edge costs, a successor's `f = g + h` is either the parent's
`f` (stepping toward `E`) or `f + 2` (stepping away), so two stacks
replace a heap entirely: one holds the smallest live `f`, the other
`f + 2`. Toward steps are pushed last-pushed-first, which plunges the
search toward the exit instead of spreading over every equally good
frontier cell — an open grid costs roughly the path length, not its
area, while a perfect maze still only expands cells whose `f` beats the
optimal route.

The whole file is kept as one mutable `bytearray`. Closed cells are
overwritten with `#`, so the wall test and the closed test are a single
byte comparison. Newline and separator bytes are also turned into `#`
and the buffer carries a `#` sentinel at both ends, so stepping off the
left or right edge of a row lands on a wall byte and needs no column
bound check. Queued cells are packed as `pos<<11 | col`, making every
neighbour key one integer addition with no division in the hot loop.

## Verification

- All three public examples from the kit (`ex1-brief`, `ex2-edges`,
  `p1-practice`) reproduce the reference output byte for byte.
- 1,830 random mazes (1-row/1-column grids, wall shares from 0% to 70%,
  several mazes per file) match a slow reference BFS exactly, as do
  large synthetic open, lattice, perfect-maze, serpentine, looped and
  no-path grids of about 300,000 cells.
- The largest public example (`p1-practice`, 276 KB, 6 mazes) runs in
  about 62 ms wall time locally including interpreter start.
