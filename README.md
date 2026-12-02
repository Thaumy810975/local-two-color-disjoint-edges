# Disjoint pairs in locally colored complete graphs

## Problem Statement

Group the edges of $K_n$ into $n$ labeled groups, allowing empty groups. Each vertex must meet edges of at most $m$ groups. Let $F_m(n)$ be the minimum number of unordered pairs of disjoint edges assigned to the same group. [Original problem by Fabius Wiesner, MathOverflow 455668](https://mathoverflow.net/questions/455668/simpler-lower-bound-for-couples-of-disjoint-sets).

## Main Result

For $m=2$, an exact recurrence computes $F_2(n)$ and an optimal coloring in $O(n^6)$ arithmetic operations. Its leading term is $F_2(n)=n^4/24+O(n^3)$. On five vertices, the conjectured lower bound is 3 but the true minimum is 2. Three groups suffice: `{12,13}`, `{14,15,45}`, and `{23,24,25,34,35}`.

[中文证明](中文证明.md) · [English paper (PDF)](proof.pdf) · [LaTeX source](proof.tex)

## How to Verify

Use Python 3.9 or later. The first command checks the five-vertex example without importing the optimizer. The second reproduces [certificate.txt](certificate.txt).

```sh
python3 verify_counterexample.py
python3 verify.py
python3 solve.py 20
```

Expected final outputs are `PASS: each vertex sees two colors, and exactly two pairs occur.`, `PASS: all minima and witnesses checked.`, and `4182`, respectively. Use `python3 solve.py 20 --witness` to get the corresponding coloring, or replace `20` with another positive integer. Run `tectonic proof.tex` to rebuild the PDF.

## Proof Overview

Vertex palettes either share a common color or consist of three pairwise-intersecting two-color types. For given group sizes and edge counts, maximizing the squared degree sum in each group gives the exact minimum. A recurrence that inserts isolated or universal vertices computes that sum and reconstructs the optimizer. Color support counts also give a lower bound for arbitrary $m$.

## AI Assistance Disclosure

Zhang Weizhi directed the investigation. OpenAI Codex developed the counting argument and algorithms, wrote and ran the software, and drafted the materials. The argument and code are supplied for independent review. No independent human review has been recorded.

## License

Code is available under the [MIT License](LICENSE). The paper and documentation are available under [CC BY 4.0](LICENSE-CC-BY-4.0.txt).
