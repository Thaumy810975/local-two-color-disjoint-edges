#!/usr/bin/env python3
"""Independently check the five-vertex counterexample to the proposed bound."""

from itertools import combinations

vertices = set(range(1, 6))
groups = (
    {(1, 2), (1, 3)},
    {(1, 4), (1, 5), (4, 5)},
    {(2, 3), (2, 4), (2, 5), (3, 4), (3, 5)},
    set(),
    set(),
)
edges = set(combinations(sorted(vertices), 2))
if set.union(*groups) != edges or sum(map(len, groups)) != len(edges):
    raise ValueError("The five groups do not partition the edges")
palette_sizes = [sum(any(v in edge for edge in group) for group in groups)
                 for v in sorted(vertices)]
if max(palette_sizes) != 2:
    raise ValueError(f"Unexpected palette sizes: {palette_sizes}")
pairs = {frozenset((a, b)) for group in groups for a, b in combinations(group, 2)
         if len(set(a + b)) == 4}
expected = {frozenset(((2, 4), (3, 5))), frozenset(((2, 5), (3, 4)))}
if pairs != expected:
    raise ValueError(f"Wrong same-color disjoint pairs: {pairs}")
print("PASS: each vertex sees two colors, and exactly two pairs occur.")
