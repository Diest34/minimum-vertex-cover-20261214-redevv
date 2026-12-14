#!/usr/bin/env python3
"""Local tests for main.py: brute-force cross-checks and known answers.

Run: python3 test_entry.py   (prints the exact number of checks passed)
"""

import itertools
import random
import subprocess
import sys

from main import max_independent_set, solve_batch

CHECKS = 0


def check(condition, label):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(label)


def brute_cover(n, edges):
    for k in range(n + 1):
        for subset in itertools.combinations(range(n), k):
            chosen = set(subset)
            if all(u in chosen or v in chosen for u, v in edges):
                return k
    return n


def cover(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return n - max_independent_set(n, adj)


def main():
    # Sample from the brief.
    sample = (b"3\n5 5\n0 1\n1 2\n2 3\n3 4\n4 0\n"
              b"4 6\n0 1\n0 2\n0 3\n1 2\n1 3\n2 3\n"
              b"4 3\n0 1\n1 2\n2 3\n")
    check(solve_batch(sample) == "3\n3\n2\n", "brief sample")

    # Edge cases with known answers.
    check(cover(1, []) == 0, "single isolated vertex")
    check(cover(40, []) == 0, "empty graph")
    check(cover(2, [(0, 1)]) == 1, "single edge")
    check(cover(40, [(u, v) for u in range(40)
                     for v in range(u + 1, 40)]) == 39, "complete graph K40")
    check(cover(10, [(i, i + 1) for i in range(9)]) == 5, "path P10")
    check(cover(9, [(i, (i + 1) % 9) for i in range(9)]) == 5, "cycle C9")
    check(cover(10, [(i, (i + 1) % 10) for i in range(10)]) == 5, "cycle C10")
    # Petersen graph: minimum vertex cover is 6.
    petersen = ([(i, (i + 1) % 5) for i in range(5)]
                + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
                + [(i, 5 + i) for i in range(5)])
    check(cover(10, petersen) == 6, "Petersen graph")
    # Complete bipartite K(7,13): cover = smaller part.
    check(cover(20, [(u, 7 + v) for u in range(7)
                     for v in range(13)]) == 7, "K(7,13)")
    # Disjoint union: answers add up (triangle 2 + square 2 + edge 1).
    check(cover(9, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 6),
                    (6, 3), (7, 8)]) == 5, "disjoint union")
    # Duplicate edges must not change the answer.
    check(solve_batch(b"1\n3 6\n0 1\n0 1\n1 2\n1 2\n0 2\n0 2\n") == "2\n",
          "duplicate edges")

    # Brute-force cross-check on random small graphs at several densities.
    rng = random.Random(20261214)
    for trial in range(600):
        n = rng.randint(1, 14)
        p = rng.choice([0.05, 0.15, 0.3, 0.5, 0.7, 0.9])
        edges = [(u, v) for u in range(n) for v in range(u + 1, n)
                 if rng.random() < p]
        check(cover(n, edges) == brute_cover(n, edges),
              f"random graph {trial} n={n} p={p}")

    # stdin -> stdout fallback runs the same batch.
    proc = subprocess.run([sys.executable, "main.py"], input=sample,
                          capture_output=True)
    check(proc.returncode == 0 and proc.stdout == b"3\n3\n2\n",
          "stdin fallback")

    print(f"all {CHECKS} checks passed")


if __name__ == "__main__":
    main()
