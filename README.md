# road-networks-20261218

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/aangerk/road-networks-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/aangerk/road-networks-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest multi-source shortest paths in Python 3.13 (standard library only)
for the make.fun bounty "32 Road Networks: Fastest Python Shortest Paths":
https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

Each test holds up to 32 directed weighted maps (N ≤ 5000 nodes,
M ≤ 25000 roads, S ≤ 10 start hubs, weights 0..10^6). For every map the
program writes one line: how many nodes are reachable from the nearest
hub, and the sum of their shortest distances.

## Approach

The algorithm is chosen per map by its largest road length:

- **M = 0** — the answer is the hub count and sum 0, no search at all.
- **All weights 0** — plain stack DFS reachability, sum 0.
- **Max weight ≤ 64** — Dial's algorithm with circular buckets of width
  `max_w + 1`; a bitmask of non-empty buckets jumps straight over empty
  stretches, so a long thin chain costs no bucket scanning.
- **Otherwise** — Dijkstra over a binary heap, stopping as soon as every
  node has settled.

Speed details, all measured locally:

- Edges are packed into single ints (`v << 20 | w`) and heap entries into
  single ints (`d << 13 | u`), so the hot loops move small ints instead
  of tuples.
- `_heapq` (the C module) is imported directly, avoiding the compile cost
  of `heapq.py` on every run in the read-only sandbox.
- Input is decoded before splitting: `str.split` + `int(str)` measured
  ~2.4× faster than splitting bytes on a 240k-integer input.
- Reachable count and distance sum accumulate as each node settles, so
  there is no final scan of the distance array.
- Exact integer arithmetic throughout; distance sums pass 2^32 and are
  printed in plain decimal, one space between the two numbers.

Self-loops, parallel roads (the lightest wins), zero-weight roads and
cycles, one-way roads, and unreachable nodes are all handled.

## Run it

```sh
python3 main.py
```

Reads the only `/input/<id>.in` and writes `/output/<id>.out` (stdin is
empty and stdout is not read, per the rules). For local testing,
`python3 main.py <input> <output>` reads and writes explicit files
instead. Deterministic: pure computation, no network, no randomness, no
clock — running it twice writes the same bytes.

## Tests

- Public sample: `5 11`, exact.
- Hand-made edge cases (M = 0, single node, all-zero weights with a
  cycle, self-loop, parallel roads, unreachable nodes, a 5000-node
  chain of 10^6-weight roads whose sum passes 10^13) against an
  independent Bellman–Ford reference: all pass.
- 480 randomized multi-map cases across eight weight regimes (all-zero,
  0/1, ≤5, ≤64, ≤65, ≤1000, ≤10^6, near-10^6) against Bellman–Ford:
  all pass.
- Timing on hidden-test-sized shapes (~80,000 roads per test) is
  recorded in `STATUS.md`; every shape runs well inside the 0.75 s cap
  locally.

## License

MIT — see LICENSE.
