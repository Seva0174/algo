# Branch & Bound for Set Cover

File: `setcover/algorithms/branch_and_bound.py` — run with
`python3 -m setcover solve -a bnb E.1 --show`.

Two registered versions:

| Name | Lower bound used |
|---|---|
| `bnb` | max(gain bound, disjoint-elements bound) |
| `bnb-basic` | simple bound `ceil(uncovered / largest gain)` only |

Both use the same tree, the same branching rule and the same initial solution, so comparing
them measures **only the effect of the lower bound**.

## 1. The idea

Brute force (`doc/BF-Defence2_v2.0.md`) tries every combination of subsets. Branch & Bound
explores the same kind of search tree, but **cuts every branch that provably cannot beat the
best cover already found**:

> In a node, `chosen` is the set of subsets already taken. If
> `|chosen| + LB ≥ |best|`, where `LB` is a lower bound on the number of subsets still
> needed, no cover below this node can be smaller than `best`: the node is pruned.

Three ingredients: an **upper bound** (a good cover found early), a **branching rule** (how
the tree is split) and a **lower bound** (how much each branch costs at least).

## 2. Upper bound: the initial solution

Before the search, the classic greedy (`doc/Greedy.md`) builds a cover; the subsets that
became redundant are then removed (scanned from the last chosen to the first). This cover is
the initial `best`, and it is saved with `ctx.improve()`. With a time limit, the runner
returns `best` if the search does not finish, so the method is never worse than greedy.

## 3. Branching on an element

At each node, take the uncovered element `e` that has the **fewest candidate subsets**
(subsets that contain it and are not forbidden). **Any** cover must contain one of those
subsets, so there is one child per candidate `j`: "add `j`".

To avoid exploring the same solution several times, once the child `j` has been fully
explored, `j` is **forbidden** in the following children. Example with candidates
`j1, j2, j3`:

| Child | Meaning |
|---|---|
| 1 | `j1` is in the cover |
| 2 | `j2` is in the cover, `j1` is not |
| 3 | `j3` is in the cover, `j1` and `j2` are not |

These cases are disjoint and cover all possibilities, so the search stays **exact** and never
visits a solution twice. The forbidden marks are removed when the search goes back to the
parent.

Why the element with the fewest candidates? It gives the fewest children (a narrow tree), and
an element with a single candidate forces the choice with no branching at all. If an element
has **no** candidate left, the node is a dead end.

The candidates are tried by decreasing gain (number of uncovered elements they cover), so good
covers are found early and the upper bound decreases quickly.

## 4. Lower bounds

`LB` must never overestimate the number of subsets still needed, otherwise an optimal branch
could be cut. Let `r` be the number of uncovered elements and `gain[j]` the number of uncovered
elements of the allowed subset `j`.

**Simple bound** (`bnb-basic`): one subset covers at most `max gain` new elements, so at least
`ceil(r / max gain)` subsets are needed.

**Gain bound**: sort the gains in decreasing order `g1 ≥ g2 ≥ …`. With `k` subsets we cover at
most `g1 + … + gk` elements, so `LB` is the smallest `k` with `g1 + … + gk ≥ r`. It is always at
least the simple bound.

**Disjoint-elements bound**: if two uncovered elements have no candidate subset in common, no
single subset can cover both, so they need two different subsets. More generally, a set of
uncovered elements whose candidate lists are pairwise disjoint needs one subset per element.
Finding the largest such set is itself hard, so it is built greedily (elements with few
candidates first). Any such set gives a valid bound.

`bnb` uses the maximum of the gain bound and the disjoint-elements bound. The two are
complementary: the gain bound is strong when subsets are small compared to `r`; the disjoint
bound is strong when elements are covered by few subsets (sparse instances, STS).

## 5. Pseudocode

```
best ← greedy solution without redundant subsets
explore(chosen):
    if every element is covered:
        if |chosen| < |best|: best ← chosen
        return
    if |chosen| + LB(chosen) ≥ |best|: return           # pruning
    e ← uncovered element with the fewest allowed candidates
    for j in candidates(e), by decreasing gain:
        if |chosen| + 1 ≥ |best|: stop                   # cannot improve any more
        explore(chosen ∪ {j})
        forbid j                                         # for the next children
    allow again the subsets forbidden here
```

## 6. Worked example

Universe `{0..5}`, `S0 = {0,1,2,3}`, `S1 = {0,1,4}`, `S2 = {2,3,5}` (greedy is not optimal on
it, see `Greedy.md` §6).

- Greedy gives `{S0, S1, S2}`. `S0` is redundant (its elements are all covered by `S1` and
  `S2`), so it is removed: **the initial `best` is already `{S1, S2}`, cost 2**.
- Root: 6 uncovered elements, gains `[4, 3, 3]`, so `LB = 2` (4 + 3 ≥ 6).
  `0 + 2 ≥ 2`: the root is pruned. Optimality is proven with **one node**.

On the local search counter-example (`LocalSearch.md` §5), where greedy gives cost 3 with no
redundant subset, the root has `LB = 2 < 3`, so the tree is explored and finds `{S2, S4}`
(cost 2); every other branch is then cut by `|chosen| + 1 ≥ 2`.

## 7. Implementation details

- **Incremental state**: `nb_couvert[e]` (number of chosen subsets containing `e`) and
  `gain[j]` are updated when a subset is added or removed (`ajouter` / `retirer`), with the
  same technique as the greedy (`instance.covering[e]`). A node therefore does not rebuild
  the covered set.
- **Cost of a node**: O(nnz) to list the uncovered elements and their candidates, plus
  O(m log m) to sort the gains.
- **Recursion depth**: at most `|best| − 1` (a child is only created when
  `|chosen| + 1 < |best|`); the recursion limit is raised accordingly.
- **Time limit**: `ctx.check_time()` at every node; `ctx.improve()` at every new best cover.
- **Statistics** (CSV column `stats`): `cout_initial` (initial upper bound), `noeuds` (nodes
  explored), `elagages` (nodes pruned by the bound), `optimal_prouve = 1` when the search
  finished. On timeout `noeuds` and `elagages` are still written, `optimal_prouve` is not.
- **Infeasible instance**: `ValueError` (status `error`).
- `exact = True`.

## 8. Complexity

Worst case exponential, like every exact method for an NP-hard problem: with `f` candidates
per element and a depth `k`, the tree has up to `f^k` nodes. Compared with brute force, which
enumerates `C(m,0) + … + C(m,k*)` combinations, the B&B:

- branches on **one element** (only `f` children instead of `m` subsets);
- never visits the same solution twice (forbidden subsets);
- prunes with the bound, which is the main source of speed.

Memory: O(n + m) for the state, plus the recursion stack.

## 9. Observed results

One run per instance (the method is deterministic), time limit 60 s:

```
python3 -m setcover bench -a bnb -a bnb-basic E STS9 STS15 STS27 STS45 STS81 CLR10 CYC6 CYC7 -t 60 -o results/bnb.csv
```

"Initial" is the greedy cover without redundant subsets. A status `ok` means the optimum is
**proven**; on `timeout` the cost is the best cover found within 60 s.

| Instance | Ref | Initial | `bnb` cost | `bnb` time | `bnb` nodes | `bnb-basic` time | `bnb-basic` nodes |
|---|---|---|---|---|---|---|---|
| E.1 | 5 (optimal) | 5 | 5 ✓ | 1.0 s | 6 651 | 1.4 s | 11 031 |
| E.2 | 5 (optimal) | 5 | 5 ✓ | 2.4 s | 17 826 | 6.7 s | 57 007 |
| E.3 | 5 (optimal) | 5 | 5 ✓ | 2.3 s | 17 511 | 5.4 s | 46 585 |
| E.4 | 5 (optimal) | 6 | **5** ✓ | 2.4 s | 21 351 | 4.2 s | 41 332 |
| E.5 | 5 (optimal) | 5 | 5 ✓ | 1.8 s | 12 850 | 3.0 s | 25 927 |
| STS9 | 5 (optimal) | 5 | 5 ✓ | < 1 ms | 25 | < 1 ms | 25 |
| STS15 | 9 (optimal) | 9 | 9 ✓ | 2 ms | 237 | 2 ms | 290 |
| STS27 | 18 (optimal) | 19 | **18** ✓ | 0.13 s | 10 925 | 0.17 s | 19 546 |
| STS45 | 30 (optimal) | 33 | **30** ✓ | 9.9 s | 391 679 | 19.6 s | 1 053 494 |
| STS81 | 61 (optimal) | 65 | **61** | timeout | – | timeout | – |
| CLR10 | 25 (bks) | 32 | **30** | timeout | – | timeout | – |
| CYC6 | 60 (bks) | 60 | 60 | timeout | – | timeout | – |
| CYC7 | 144 (bks) | 144 | 144 | timeout | – | timeout | – |

✓ = optimality proven by the search.

Random instances (3 seeds per point, time limit 20 s), compared with the other exact methods:

| n × m, density | brute force | dynamic programming | `bnb-basic` | `bnb` |
|---|---|---|---|---|
| 30 × 25, 0.15 | 0.2 – 0.4 s | 1.0 – 1.3 s | < 1 ms | < 1 ms |
| 50 × 40, 0.10 | timeout | timeout | < 3 ms | < 3 ms |
| 80 × 60, 0.10 | timeout | timeout | 0.05 – 0.44 s | 0.01 – 0.09 s |
| 100 × 100, 0.05 | timeout | timeout | 0.5 – 7.3 s | 0.07 – 0.54 s |

**Reading**:

- `bnb` **proves the optimum** on all E instances and on STS9 – STS45, where brute force
  already fails at STS27 and E.1. On E.4, STS27 and STS45 it improves the greedy cover
  (6 → 5, 19 → 18, 33 → 30).
- The stronger bound **halves to thirds the number of nodes** (STS45: 392 k vs 1.05 M
  nodes, E.2: 18 k vs 57 k) and the time, even though each node costs more (sorting the
  gains, disjoint elements). On random instances the gap reaches a factor 10 – 25
  (100 × 100).
- On E, the optimum is often the initial cover: all the time is spent **proving** that no
  cover of size 4 exists. The bound is the key to that proof.
- When it does not finish, the method stays useful as an **anytime** method: it reaches the
  optimum 61 on STS81 (greedy 65) and 30 on CLR10 (greedy 33, local search 32), without
  proving it.
- On **CYC** the greedy cover is already at the best known value and the bounds are far
  below it, so the tree is too large to close: the proof is out of reach with these simple
  bounds. A linear programming relaxation would give a much stronger bound, at the price of
  a solver.
- Timings are measured in Python on one machine and are only indicative.

## 10. References

- A. H. Land and A. G. Doig, *An automatic method of solving discrete programming problems*,
  Econometrica, 28(3), 497–520, 1960 (origin of Branch & Bound).
- E. Balas and M. C. Carrera, *A dynamic subgradient-based branch-and-bound procedure for set
  covering*, Operations Research, 44(6), 875–890, 1996.
- J. E. Beasley, *An algorithm for set covering problem*, European Journal of Operational
  Research, 31(1), 85–93, 1987 (source of the E instances).
- Wikipedia, *Branch and bound*: <https://en.wikipedia.org/wiki/Branch_and_bound>
- Wikipedia, *Set cover problem*: <https://en.wikipedia.org/wiki/Set_cover_problem>

The branching rule, the forbidding of tried subsets and the two lower bounds are classic ideas
for set covering, implemented here in our own simple form (no linear programming).
