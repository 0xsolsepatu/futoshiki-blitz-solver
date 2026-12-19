# Futoshiki Blitz Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/0xsolsepatu/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/0xsolsepatu/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Python solver for batches of Futoshiki puzzles, built for the
[Futoshiki Blitz competition on make.fun](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

## How it works

`main.py` reads one batch file from `/input/<id>.in` and writes the solved
grids to `/output/<id>.out`. Run by hand with no `/input` directory, it reads
standard input and writes standard output instead, so the brief's sample
command works locally.

Each puzzle is solved with bitmask candidate domains:

- Longest inequality chains bound every cell's value window before search.
- Queue-driven propagation removes settled values from rows and columns and
  pushes inequality bounds through empty cells.
- Hidden singles in every row and column are assigned as soon as a value
  fits in only one cell.
- Search branches on the cell with the fewest candidates, breaking ties by
  inequality degree.
- A puzzle that resists plain search within a node budget gets a root
  singleton-consistency probing pass, then a fresh search.

The solver is deterministic: the same input always produces the same bytes.

## Input and output

Line 1 is `T`, the number of puzzles. Each puzzle starts with `N K`, then
`N` rows of `N` integers (`0` for empty), then `K` inequality lines
`r1 c1 r2 c2` meaning `grid[r1][c1] < grid[r2][c2]`. The output holds each
solved grid as `N` lines of space-separated integers, in input order.

## License

MIT, see `LICENSE`.
