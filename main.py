#!/usr/bin/env python3
"""Exact minimum vertex cover sizes for a batch of undirected graphs.

Contract
--------
Grading mode: every file /input/<id>.in holds one batch and the answers
(one integer per graph: the size of a minimum vertex cover) go to
/output/<id>.out.  Local mode (no /input directory): the batch is read
from stdin and the answers are written to stdout.

Batch format: the first integer is T (1..64), the number of graphs.
Each graph then starts with "N M" (1 <= N <= 40) followed by M lines
"u v" describing undirected edges.

Approach
--------
A minimum vertex cover is the complement of a maximum independent set
(MIS), so the solver computes the MIS size and answers N - MIS.

Phase 1, kernelisation.  A vertex of degree 0 or 1 can always belong to
some maximum independent set (for a leaf, swap its neighbour out if the
neighbour was taken instead).  Such vertices are taken greedily from a
work stack; taking one removes it and its neighbour from the graph.
When no vertex of degree <= 1 remains, what is left is the "core",
where every vertex has degree at least 2.  Trees, paths and other
sparse structure collapse almost entirely in this phase.

Phase 2, exact search on the core.  An independent set in the original
graph is a clique in the complement graph, so the core is solved as a
maximum clique problem with a Tomita-style branch and bound:

* candidate sets are Python-int bitmasks, so intersection is one AND;
* each search node greedily colours its candidates in the complement
  graph, and the colour numbers bound how large a clique through the
  early vertices could still become;
* any branch whose bound cannot beat the incumbent independent set is
  pruned without exploring it.

Standard library only, no network access, deterministic output.
"""

import os
import sys

sys.setrecursionlimit(10000)


def _bits(mask):
    """Yield the indices of the set bits of mask, lowest first."""
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask ^= lowest


def kernelise(n, adj):
    """Take every degree-0/1 vertex into the independent set.

    adj[v] is the neighbour bitmask of v.  Returns (taken, core_mask):
    the number of vertices taken greedily, and the bitmask of vertices
    still undecided (the core).  Taking a leaf v together with removing
    its only neighbour is always safe for a maximum independent set, so
    the greedy choices never need to be revisited.
    """
    degree = [adj[v].bit_count() for v in range(n)]
    alive = (1 << n) - 1
    taken = 0
    stack = [v for v in range(n) if degree[v] <= 1]
    while stack:
        v = stack.pop()
        if not (alive >> v) & 1 or degree[v] > 1:
            continue  # already removed, or no longer low-degree
        taken += 1
        removed = (1 << v) | (adj[v] & alive)
        alive &= ~removed
        # Each surviving neighbour of a removed vertex loses one degree
        # and may itself become takeable.
        for u in _bits(removed):
            for w in _bits(adj[u] & alive):
                degree[w] -= 1
                if degree[w] <= 1:
                    stack.append(w)
    return taken, alive


def _colour_sort(candidates, cadj):
    """Greedily colour candidates in the complement graph.

    Returns (verts, colours) with colours non-decreasing: verts[i] got
    colour colours[i], and same-colour vertices are pairwise
    non-adjacent in the complement, so a clique using only verts[0..i]
    has at most colours[i] vertices.  That is the branch-and-bound
    bound used by the search.
    """
    verts = []
    colours = []
    colour = 0
    rest = candidates
    while rest:
        colour += 1
        avail = rest
        while avail:
            lowest = avail & -avail
            v = lowest.bit_length() - 1
            verts.append(v)
            colours.append(colour)
            rest &= ~lowest
            avail &= ~lowest
            avail &= ~cadj[v]  # neighbours of v need a later colour
    return verts, colours


def max_independent_set(n, adj):
    """Exact size of a maximum independent set of the graph (n, adj)."""
    taken, core = kernelise(n, adj)
    if not core:
        return taken

    full = (1 << n) - 1
    # Complement adjacency (excluding self): cliques here are exactly
    # the independent sets of the original graph.
    cadj = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    best = taken

    def expand(candidates, size):
        nonlocal best
        verts, colours = _colour_sort(candidates, cadj)
        # Walk from the largest colour bound downwards; once the bound
        # cannot beat the incumbent, no earlier vertex can either.
        for i in range(len(verts) - 1, -1, -1):
            if size + colours[i] <= best:
                return
            v = verts[i]
            narrowed = candidates & cadj[v]
            if narrowed:
                expand(narrowed, size + 1)
            elif size + 1 > best:
                best = size + 1
            candidates &= ~(1 << v)

    expand(core, taken)
    return best


def solve_batch(data):
    """Solve one batch (bytes) and return the answer text."""
    numbers = list(map(int, data.split()))
    if not numbers:
        return ""
    pos = 0
    graph_count = numbers[pos]
    pos += 1
    answers = []
    for _ in range(graph_count):
        n = numbers[pos]
        m = numbers[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = numbers[pos]
            v = numbers[pos + 1]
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
