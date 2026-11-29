# Local Search (Hill Climbing) for Set Cover

## 1. The idea

Greedy builds a solution and never goes back. **Local search** starts from a complete
solution and tries to **improve it with small changes**:

> Look at the solutions that are "close" to the current one (its **neighbors**).
> If one of them is better, move to it. Repeat until no neighbor is better.

The solution where the search stops is a **local optimum**: no small change can improve it.
It is not always the **global optimum** (the best solution overall). This is the main weakness
of hill climbing. Simulated annealing (`sa`) is one way to escape local optima.

For Set Cover:

| | |
|---|---|
| Solution | a set of chosen subsets that covers every element |
| Cost | number of chosen subsets (smaller is better) |
| Initial solution | the greedy solution |
| Neighbor | remove one chosen subset, then **repair** the solution with greedy |
| Move rule | **best improvement**: check all neighbors, move to the smallest one |
| Stop | when no neighbor is strictly smaller (local optimum) |

## 2. Greedy repair

When a subset is removed, some elements may become uncovered. The repair adds subsets with
the greedy rule until every element is covered again:

> While some elements are uncovered, add the subset that covers **the largest number of
> uncovered elements** (ties: smallest index).

This is the same rule as `greedy.py`, but it can start from **any partial solution**, not only
from the empty set. Called on the empty set, it gives exactly the greedy solution.

## 3. Pseudocode

```
greedy_repair(selected):
    covered ← union of the subsets in selected
    while covered ≠ universe:
        j* ← argmax_{j ∉ selected} |S_j \ covered|     # ties: smallest index
        if the gain of j* is 0: return FAIL             # infeasible
        add j* to selected, covered ← covered ∪ S_j*
    return selected

hill_climbing():
    current ← greedy_repair(∅)
    loop:
        best ← none
        for each r in current:                          # all neighbors
            neighbor ← greedy_repair(current \ {r})
            if |neighbor| < |current| and (best is none or |neighbor| < |best|):
                best ← neighbor
        if best is none: return current                 # local optimum
        current ← best
```

## 4. Worked example (an improvement)

This is the example of `Greedy.md` (section 6), where greedy is not optimal.
Universe `{0..5}`:

```
S0 = {0,1,2,3}     S1 = {0,1,4}     S2 = {2,3,5}
```

Greedy gives `{S0, S1, S2}`, cost 3. The neighbors are:

| Removed | Uncovered after removal | Repair adds | Neighbor | Cost |
|---|---|---|---|---|
| `S0` | none | nothing | `{S1, S2}` | **2** |
| `S1` | 4 | `S1` (only subset with 4) | `{S0, S1, S2}` | 3 |
| `S2` | 5 | `S2` (only subset with 5) | `{S0, S1, S2}` | 3 |

The best neighbor has cost 2, so the search moves to `{S1, S2}`. In the next round, every
neighbor has cost 2 again, so the search stops. Here hill climbing finds the optimum.

## 5. Limitation: it stops at a local optimum

Universe `{0..6}`:

```
S0 = {0,1,3,6}   S1 = {3,6}   S2 = {0,1,2,5}   S3 = {3,4}   S4 = {2,3,4,6}
```

Greedy gives `{S0, S2, S3}`, cost 3. The optimum is `{S2, S4}`, cost 2.

| Removed | Uncovered after removal | Repair adds | Cost |
|---|---|---|---|
| `S0` | 6 | `S0` (tie with `S1`, `S4`, smallest index) | 3 |
| `S2` | 2, 5 | `S2` (gain 2) | 3 |
| `S3` | 4 | `S3` (tie with `S4`, smallest index) | 3 |

No neighbor is smaller, so the search stops at cost 3. To reach the optimum, we would need to
remove **two** subsets (`S0` and `S3`) and add one (`S4`). This move is not in the neighborhood.

**General reason.** When a subset `r` is removed:

- if `r` is **redundant** (all its elements are covered by other chosen subsets), nothing is
  added and the cost decreases by 1;
- otherwise, at least one subset is added, so the cost **stays the same or increases**.

So the only possible improvement is **removing a redundant subset**. In practice, the result
is "greedy + removal of redundant subsets". Also, the search only accepts strictly smaller
neighbors, so it cannot move between solutions of the same cost.

Possible extensions: a larger neighborhood (remove 2, add 1), accepting moves of equal cost
with a tabu list, or random restarts (Iterated Local Search).

## 6. Complexity

Let `nnz` be the sum of the subset sizes, `m` the number of subsets and `C` the current solution.

- **One repair**: each added subset needs a scan of all subsets, computing
  `|S_j \ covered|`, so **O(nnz)** per added subset.
- **Initial solution**: `k` added subsets, so **O(k · nnz)**.
- **One round** (all neighbors): `|C|` repairs. Usually each repair adds 0 or 1 subset, so
  about **O(|C| · nnz)**.
- **Number of rounds**: each move removes at least one subset, so at most `|C₀|` rounds
  (`C₀` = greedy solution).

Total: polynomial, about **O(|C₀|² · nnz)** in the worst case. Memory: **O(n + m)** besides
the instance.

Note: `greedy.py` builds the same initial solution in O(nnz + k·m), because it keeps the gains
up to date instead of recomputing them. Our repair recomputes `|S_j \ covered|` at every step,
so it is slower on large instances (CYC11, large STS).

## 7. Implementation details

- **Initial solution**: `_greedy_repair(instance, set(), ctx)`, identical to the greedy
  solution of `greedy.py` (same rule, same tie-breaking).
- **Ties**: the comparison is strict (`gain > best_gain`), so the smallest index is kept.
  No randomness: the result is **deterministic** and does not depend on the seed.
- **Anytime**: the greedy solution is saved with `ctx.improve()`, and each improvement too.
  If the time limit is reached, the runner returns the best solution saved so far
  (status `timeout`).
- **Time limit**: `ctx.check_time()` is called in every loop.
- **Infeasible instance**: `instance.is_feasible()` is checked first; the method returns `[]`.
- **Statistics** (CSV columns): `initial_cost` (greedy cost), `neighbors_checked`,
  `improvements` (number of moves).
- `exact = False`: the method does not guarantee the optimum.

## 8. Observed results

All benchmarks, time limit 60 s, one run (the method is deterministic). Gap with respect to
the optimum ("optimal") or the best known solution ("bks"). The greedy column comes from
`greedy.py` on the same machine.

```
python3 -m setcover bench -a local-search -t 60 E CLR CYC STS -o results/local_search.csv
python3 -m setcover bench -a greedy E CLR CYC STS -o results/greedy_ref.csv
```

| Instance | Reference | Greedy | Local search | Gap | Time |
|---|---|---|---|---|---|
| E.1 – E.3, E.5 | 5 (optimal) | 5 | 5 | 0 % | ~2 ms |
| E.4 | 5 (optimal) | 6 | 6 | +20 % | ~2 ms |
| CLR10 | 25 (bks) | 33 | **32** | +28 % | ~12 ms |
| CLR11 | 23 (bks) | 30 | 30 | +30 % | ~30 ms |
| CLR12 | 23 (bks) | 32 | **31** | +35 % | ~0.1 s |
| CLR13 | 23 (bks) | 32 | 32 | +39 % | ~0.2 s |
| CYC6 | 60 (bks) | 60 | 60 | 0 % | ~9 ms |
| CYC7 | 144 (bks) | 148 | **144** | 0 % | ~0.1 s |
| CYC8 | 342 (bks) | 364 | **352** | +2.9 % | ~1.6 s |
| CYC9 | 772 (bks) | 816 | 816 | +5.7 % | ~1.1 s |
| CYC10 | 1798 (bks) | 1928 | **1916** | +6.6 % | ~40 s |
| CYC11 | 3968 (bks) | 4304 | **4302** | +8.4 % | timeout (60 s) |
| STS9, STS15 | 5, 9 (optimal) | 5, 9 | 5, 9 | 0 % | < 1 ms |
| STS27 | 18 (optimal) | 19 | 19 | +5.6 % | ~1 ms |
| STS45 | 30 (optimal) | 33 | 33 | +10 % | ~4 ms |
| STS81 | 61 (optimal) | 65 | 65 | +6.6 % | ~16 ms |
| STS135 | 103 (optimal) | 111 | 111 | +7.8 % | ~0.1 s |
| STS243 | 198 (optimal) | 211 | 211 | +6.6 % | ~0.6 s |
| STS405 | 335 (bks) | 357 | 357 | +6.6 % | ~2 s |
| STS729 | 617 (bks) | 665 | 665 | +7.8 % | ~6 s |
| STS1215 | 1063 (bks) | 1119 | 1119 | +5.3 % | ~29 s |
| STS2187 | 1963 (bks) | 2059 | – | – | timeout (60 s), no solution |

**Reading**:

- Local search is **never worse** than greedy, because it starts from the greedy solution and
  only accepts improvements.
- It improves greedy on **CYC** (up to −12 subsets on CYC8, and the best known value on CYC7)
  and a little on **CLR** (−1 on CLR10 and CLR12). These greedy solutions contain redundant
  subsets.
- On **E** and **STS**, there is no gain: the greedy solutions have no redundant subset, so
  they are already local optima for this neighborhood (see section 5).
- It is much **slower** than greedy (CYC10: 40 s vs 0.25 s), because each round runs one
  greedy repair per chosen subset. On CYC11 the time limit is reached during the search, and
  the best solution found so far is returned. On STS2187, even the initial greedy solution
  is not finished after 60 s, so no solution is returned (section 6 explains why our repair is
  slower than `greedy.py`).
- Timings are measured in Python and are only indicative.

## 9. References

- E. Aarts and J. K. Lenstra (eds.), *Local Search in Combinatorial Optimization*,
  Wiley, 1997.
- H. H. Hoos and T. Stützle, *Stochastic Local Search: Foundations and Applications*,
  Morgan Kaufmann, 2004 (hill climbing, iterated local search).
- Wikipedia, *Hill climbing*: <https://en.wikipedia.org/wiki/Hill_climbing>
- Wikipedia, *Set cover problem*: <https://en.wikipedia.org/wiki/Set_cover_problem>
