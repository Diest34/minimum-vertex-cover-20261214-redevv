# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Diest34/minimum-vertex-cover-20261214-redevv/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Diest34/minimum-vertex-cover-20261214-redevv/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

An exact solver for the minimum vertex cover size of up to 64 undirected
graphs (1–40 vertices each), written for the
[make.fun bounty of the same name](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).
Least CPU time among exact solvers wins, so the program is built to be
fast as well as correct.

## How it works

`main.py` (Python 3, standard library only, no network, deterministic)
reads the batch from `/input/<id>.in` and writes one integer per graph —
the minimum vertex cover size, in input order — to `/output/<id>.out`.
With no `/input` directory it falls back to stdin → stdout for local use.

A minimum vertex cover is the complement of a maximum independent set
(MIS), so each graph is solved as MIS and answered as `N - MIS`:

1. **Kernelisation.** A vertex of degree 0 or 1 always belongs to some
   maximum independent set. Such vertices are taken greedily with a
   queue — each taken vertex and its neighbour leave the graph — until
   every remaining vertex has degree at least 2. Trees, paths and other
   sparse structure collapse almost entirely in this step.
2. **Branch and bound on the core.** The remaining graph is solved
   exactly as a maximum clique problem on the complement graph (a clique
   there is an independent set here), Tomita-style: candidate sets are
   Python-int bitmasks, each search node greedily colours its candidates,
   and the colour numbers bound how much the current clique can still
   grow, pruning every branch that cannot beat the incumbent.

## Run it

```sh
python3 main.py < sample.txt   # local stdin/stdout fallback
python3 test_entry.py          # local test suite
```

In grading, the program is run once per test case and reads
`/input/<id>.in`, writing `/output/<id>.out`.

## Verification

- Brief sample: `3 / 3 / 2`, as expected.
- All three public kit examples reproduced exactly (the 38-graph random
  regular practice batch included), each well inside its time cap.
- `test_entry.py`: known-answer edge cases (empty graph, K40, paths,
  cycles, Petersen graph, K(7,13), disjoint unions, duplicate edges)
  plus 600 random small graphs cross-checked against brute force.

## Referral

Built with [make.fun](https://make.fun) — referral code `y12bs3e6`.

## License

MIT — see [LICENSE](LICENSE).
