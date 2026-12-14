#!/usr/bin/env python3
"""Exact minimum vertex cover sizes for a batch of undirected graphs.

Reads one batch file from /input/<id>.in and writes one integer per graph
(the size of a minimum vertex cover) to /output/<id>.out.  If there is no
/input directory (local use), the batch is read from stdin and the answers
are written to stdout.

Input format: line 1 is T (1..64).  Each graph starts with "N M"
(1 <= N <= 40) followed by M lines "u v" describing undirected edges.

Method
------
A minimum vertex cover is the complement of a maximum independent set
(MIS), so the solver computes the MIS size and answers N - MIS.

1. Kernelisation: a vertex of degree 0 or 1 can always be taken into some
   maximum independent set (for a leaf, swap its neighbour out if needed).
   Such vertices are taken greedily with a queue, removing each taken
   vertex and its neighbour, until every remaining vertex has degree >= 2
   in the remaining graph (the "core").  This collapses trees, paths and
   other sparse structure almost entirely.
2. The core is solved exactly as a maximum clique problem on the
   complement graph (a clique there is an independent set here) with a
   Tomita-style branch and bound: candidates are kept as Python-int
   bitmasks, each node greedily colours the candidate set, and the colour
   numbers bound how much the current clique can still grow, pruning any
   branch that cannot beat the best independent set found so far.

Python 3 standard library only, no network, deterministic output.
"""

import os
import sys

sys.setrecursionlimit(10000)


def kernelise(n, adj):
    """Take every degree-0/1 vertex into the independent set.

    Returns (taken, core_mask): how many vertices were taken, and the
    bitmask of vertices still undecided.  Taking a leaf v (and removing
    its only neighbour) is always safe for a maximum independent set.
    """
    deg = [adj[v].bit_count() for v in range(n)]
    alive = (1 << n) - 1
    taken = 0
    stack = [v for v in range(n) if deg[v] <= 1]
    while stack:
        v = stack.pop()
        if not (alive >> v) & 1 or deg[v] > 1:
            continue
        taken += 1
        removed = (1 << v) | (adj[v] & alive)
        alive &= ~removed
        # Every still-alive neighbour of a removed vertex loses a degree.
        r = removed
        while r:
            lsb = r & -r
            u = lsb.bit_length() - 1
            r ^= lsb
            nb = adj[u] & alive
            while nb:
                l2 = nb & -nb
                w = l2.bit_length() - 1
                nb ^= l2
                deg[w] -= 1
                if deg[w] <= 1:
                    stack.append(w)
    return taken, alive


def max_independent_set(n, adj):
    """Exact size of a maximum independent set of the graph (n, adj)."""
    taken, core = kernelise(n, adj)
    if not core:
        return taken

    full = (1 << n) - 1
    # Complement adjacency: a clique in the complement is an independent
    # set in the original graph.
    cadj = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    best = [taken]

    def expand(candidates, size):
        # Greedy colouring of the candidates in the complement graph.
        # verts[i] received colour colors[i]; colours are non-decreasing,
        # so size + colors[i] bounds any clique using only verts[0..i].
        verts = []
        colors = []
        colour = 0
        rest = candidates
        while rest:
            colour += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                verts.append(v)
                colors.append(colour)
                rest &= ~lsb
                avail &= ~lsb
                avail &= ~cadj[v]  # same colour => non-adjacent in complement
        for i in range(len(verts) - 1, -1, -1):
            if size + colors[i] <= best[0]:
                return  # no earlier vertex can beat the incumbent either
            v = verts[i]
            new_candidates = candidates & cadj[v]
            if new_candidates:
                expand(new_candidates, size + 1)
            elif size + 1 > best[0]:
                best[0] = size + 1
            candidates &= ~(1 << v)

    expand(core, taken)
    return best[0]


def solve_batch(data):
    """Solve one batch (bytes) and return the answer text."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if u != v:  # spec promises u != v; ignore a stray self-loop
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        answers.append(str(n - max_independent_set(n, adj)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = "/input"
    names = []
    if os.path.isdir(input_dir):
        names = sorted(name for name in os.listdir(input_dir)
                       if name.endswith(".in"))
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open(os.path.join(input_dir, name), "rb") as fh:
                result = solve_batch(fh.read())
            out_path = os.path.join("/output", name[:-3] + ".out")
            with open(out_path, "w") as fh:
                fh.write(result)
    else:
        # Local fallback: stdin -> stdout (grading always provides /input).
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
