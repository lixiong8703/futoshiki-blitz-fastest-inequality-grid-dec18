# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/lixiong8703/futoshiki-blitz-fastest-inequality-grid-dec18/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/lixiong8703/futoshiki-blitz-fastest-inequality-grid-dec18/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

`main.py` solves batches of Futoshiki puzzles (T up to 32, N 4..8) from `/input/<id>.in` to `/output/<id>.out` using bitmask candidate domains, inequality bound propagation through empty cells, singleton peer elimination, hidden singles, and smallest-domain search.

Verified locally against the kit's public examples (byte-exact, two runs
identical) and against self-built harder tests: generated batches at the
top of the size range, fuzz cases checked against an independent reference
implementation, and edge cases from the brief. English task, English repo;
no network, no dependencies beyond the standard library.

## License

MIT, see `LICENSE`.
