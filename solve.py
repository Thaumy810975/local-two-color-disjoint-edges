#!/usr/bin/env python3
"""Exact minimum for the two-color-per-vertex case of MathOverflow 455668."""

from argparse import ArgumentParser
from functools import cache
from itertools import combinations
from json import dumps


def choose2(n):
    return n * (n - 1) // 2


def degree_squares(n):
    """Largest sum of squared degrees at each (vertex count, edge count)."""
    table = [[0]]
    for size in range(1, n + 1):
        previous = table[-1]
        row = []
        for edges in range(choose2(size) + 1):
            isolate = previous[edges] if edges < len(previous) else -1
            rest = edges - (size - 1)
            universal = previous[rest] + 4*rest + size*(size-1) if rest >= 0 else -1
            row.append(max(isolate, universal))
        table.append(row)
    return table


def realizing_edges(vertices, edges, table):
    """Recover a graph attaining the indicated sum of squared degrees."""
    chosen = set()
    while vertices:
        size = len(vertices)
        last = vertices[-1]
        vertices = vertices[:-1]
        if edges < len(table[size - 1]) and table[size][edges] == table[size - 1][edges]:
            continue
        chosen.update((v, last) for v in vertices)
        edges -= size - 1
    return chosen


def common_palette(n, table):
    """Minimum when all vertex palettes share one color."""
    costs = [[0]]
    steps = [[]]
    for used in range(1, n + 1):
        best = [None] * (choose2(used) + 1)
        previous_group = [None] * len(best)
        for size in range(1, used + 1):
            for edges, squares in enumerate(table[size]):
                weight = edges*edges + 2*edges - 2*squares
                for old_edges, old_cost in enumerate(costs[used - size]):
                    k = old_edges + edges
                    value = old_cost + weight
                    if best[k] is None or value < best[k]:
                        best[k] = value
                        previous_group[k] = (size, edges)
        costs.append(best)
        steps.append(previous_group)

    total_pairs = 3 * (n * (n-1) * (n-2) * (n-3) // 24) if n >= 4 else 0
    partners = choose2(n - 2) if n >= 2 else 0
    score, k = min((total_pairs - partners*k + (k*k + weight)//2, k)
                   for k, weight in enumerate(costs[n]))
    groups = []
    used = n
    while used:
        size, edges = steps[used][k]
        groups.append((size, edges))
        used -= size
        k -= edges
    return score, groups


def incident_pair_sums(size, first, second, table):
    """Maximum number of adjacent same-color pairs centered in this group."""
    total_second = second + size - 1
    base = size * (choose2(first) + choose2(total_second))
    return [base + 2*i*(first-total_second) + squares
            for i, squares in enumerate(table[size])]


def three_palettes(n, table):
    """Minimum for the palettes {0,1}, {0,2}, {1,2}, all present."""
    @cache
    def best_last(size, linear):
        return min((z*z - squares + linear*z, z) for z, squares in enumerate(table[size]))

    best = None
    for p in range(1, n // 3 + 1):
        for q in range(p, (n - p) // 2 + 1):
            r = n - p - q
            internal_x = incident_pair_sums(p, q, r, table)
            internal_y = incident_pair_sums(q, p, r, table)
            base_z = r * (choose2(p) + choose2(q + r - 1))
            linear_z = 2 * (p - q - r + 1)
            cross_a = p*q
            cross_b = p*r + choose2(p)
            cross_c = q*r + choose2(q) + choose2(r)
            for x, adj_x in enumerate(internal_x):
                for y, adj_y in enumerate(internal_y):
                    edges_b = cross_b - x
                    edges_c = cross_c - y
                    rest, z = best_last(r, edges_b - edges_c - linear_z)
                    score = (choose2(cross_a + x + y) + choose2(edges_b) + choose2(edges_c)
                             - adj_x - adj_y - base_z + rest)
                    if best is None or score < best[0]:
                        best = (score, ((p, x), (q, y), (r, z)))
    return best


def minimum(n):
    """Return the exact value and a coloring of all unordered edges."""
    if n < 1:
        raise ValueError("n must be positive")
    table = degree_squares(n)
    score, common_groups = common_palette(n, table)
    triangle = three_palettes(n, table)
    if triangle is None or score <= triangle[0]:
        coloring = {edge: 0 for edge in combinations(range(n), 2)}
        start = 0
        for color, (size, edges) in enumerate(common_groups, 1):
            group = range(start, start + size)
            for edge in realizing_edges(group, edges, table):
                coloring[edge] = color
            start += size
        return score, coloring

    score, group_parameters = triangle
    groups = []
    coloring = {}
    start = 0
    for (size, edges), (first, second) in zip(group_parameters, ((0, 1), (0, 2), (1, 2))):
        group = range(start, start + size)
        groups.append(group)
        preferred = realizing_edges(group, edges, table)
        for edge in combinations(group, 2):
            coloring[edge] = first if edge in preferred else second
        start += size
    for (left, right), color in zip(combinations(groups, 2), (0, 1, 2)):
        coloring.update(((u, v), color) for u in left for v in right)
    return score, coloring


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("n", type=int, help="number of vertices")
    cli.add_argument("--witness", action="store_true", help="print a JSON edge coloring")
    args = cli.parse_args()
    if args.n < 1:
        cli.error("n must be positive")
    score, coloring = minimum(args.n)
    if args.witness:
        print(dumps({"vertices": args.n, "minimum": score,
                     "edges": [[u+1, v+1, c] for (u,v), c in sorted(coloring.items())]}))
    else:
        print(score)


if __name__ == "__main__":
    main()
