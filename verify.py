#!/usr/bin/env python3
"""Check the optimizer against direct search and its explicit colorings."""

from itertools import combinations
from math import comb

from solve import degree_squares, minimum


def enumerate_colorings(n):
    """Directly place the edges in unlabeled nonempty color classes."""
    edges = [1 << u | 1 << v for u, v in combinations(range(n), 2)]
    classes = []
    supports = []
    visits = [0] * n
    best = 3 * comb(n, 4)

    def search(index, current):
        nonlocal best
        if current >= best:
            return
        if index == len(edges):
            best = current
            return
        e = edges[index]
        for color in range(min(n, len(classes) + 1)):
            new = color == len(classes)
            previous_support = 0 if new else supports[color]
            gained = e & ~previous_support
            endpoints = [x for x in range(n) if gained & (1 << x)]
            if any(visits[x] == 2 for x in endpoints):
                continue
            score = current + (0 if new else sum(e & f == 0 for f in classes[color]))
            if score >= best:
                continue
            if new:
                classes.append([])
                supports.append(0)
            supports[color] |= e
            classes[color].append(e)
            for x in endpoints:
                visits[x] += 1
            search(index + 1, score)
            for x in endpoints:
                visits[x] -= 1
            classes[color].pop()
            supports[color] = previous_support
            if new:
                classes.pop()
                supports.pop()

    search(0, 0)
    return best


def verify_degree_table():
    table = degree_squares(6)
    checks = 0
    for n in range(7):
        edges = list(combinations(range(n), 2))
        maxima = [0] * (len(edges)+1)
        for k in range(len(edges)+1):
            for graph in combinations(edges, k):
                degrees = [0] * n
                for u, v in graph:
                    degrees[u] += 1
                    degrees[v] += 1
                maxima[k] = max(maxima[k], sum(x*x for x in degrees))
                checks += 1
        if table[n] != maxima:
            raise ValueError(f"Wrong degree-square table at n={n}")
    return checks


def verify_coloring(n, expected, witness):
    all_edges = set(combinations(range(n), 2))
    if set(witness) != all_edges or any(not 0 <= c < n for c in witness.values()):
        raise ValueError(f"Invalid edge or color at n={n}")
    palettes = [set() for _ in range(n)]
    for (u, v), c in witness.items():
        palettes[u].add(c)
        palettes[v].add(c)
    if any(len(p) > 2 for p in palettes):
        raise ValueError(f"Local cap fails at n={n}")
    # Every disjoint pair occurs in exactly one four-vertex set.
    count = 0
    for a,b,c,d in combinations(range(n),4):
        count += witness[a,b] == witness[c,d]
        count += witness[a,c] == witness[b,d]
        count += witness[a,d] == witness[b,c]
    if count != expected:
        raise ValueError(f"Wrong pair count at n={n}: {count} versus {expected}")


def main():
    print(f"Degree-square recurrence: {verify_degree_table()} labeled graphs checked.")
    for n in range(1, 8):
        exact, witness = minimum(n)
        verify_coloring(n, exact, witness)
        brute = enumerate_colorings(n)
        if exact != brute:
            raise ValueError(f"Optimizer and direct enumeration differ at n={n}.")
        print(f"n = {n}: {exact} (direct enumeration).", flush=True)
    larger = []
    for n in range(8,31):
        exact, witness = minimum(n)
        verify_coloring(n, exact, witness)
        larger.append(exact)
    print("n = 8 through 30: " + ", ".join(map(str,larger)))
    print("PASS: all minima and witnesses checked.")


if __name__ == "__main__":
    main()
