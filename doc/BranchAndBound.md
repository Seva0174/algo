# Branch & Bound for Set Cover

Author: Jughurta Mehenni.

File: `setcover/algorithms/branch_and_bound.py`, two names:

- `bnb`: the basic version, which starts from all the subsets;
- `bnb-greedy`: the same algorithm with the same bound, which starts from the greedy cover (§2.5).

Run with `python3 -m setcover solve -a bnb E.1 --show` (or `-a bnb-greedy`).

## 1. The idea

Brute force (`doc/BF-Defence2_v2.0.md`) tries every combination of subsets. Branch & Bound
explores the same kind of search tree, but **cuts every branch that provably cannot beat the
best cover already found**.

- **Branch**: split a problem into smaller ones (the children of a node).
- **Bound**: estimate the best possible result inside a branch. If even this best case is not
  better than the best cover known, the branch is **pruned** without being explored.

A node of the tree is the list `chosen` of subsets already taken. `best` is the best complete
cover found so far.

## 2. The three rules of `bnb`

### 2.1 Branch on an uncovered element

Take an uncovered element `e`. **Every cover contains at least one subset that contains `e`**
(otherwise `e` stays uncovered). So there is one child per candidate `j` of `e` (the subsets of
`instance.covering[e]`): "add `j`".

- `e` is the uncovered element with the **fewest candidates**: fewer children, and an element
  with a single candidate forces the choice.
- The candidates are tried by **decreasing gain** (number of new elements they cover): a good
  cover is found early, so later branches are cut sooner.

### 2.2 Bound

Let `remaining` be the number of uncovered elements and `max_gain` the largest number of
uncovered elements that one allowed subset covers. Each added subset covers at most
`max_gain` new elements, so at least

```
LB = ceil(remaining / max_gain)
```

more subsets are needed. If `|chosen| + LB ≥ |best|`, no cover in this branch can be
**strictly smaller** than `best`: the branch is pruned. If `max_gain = 0`, the remaining
elements can no longer be covered: dead end.

### 2.3 Forbid the subsets already tried

Without care, the cover `{A, B}` would be explored twice: once in the child "add A" (then B
deeper), once in the child "add B" (then A deeper). So once the child `j` has been explored,
`j` is **forbidden** in the next children. With candidates `j1, j2, j3`:

| Child | Meaning |
|---|---|
| 1 | `j1` is in the cover |
| 2 | `j2` is in the cover, `j1` is not |
| 3 | `j3` is in the cover, `j1` and `j2` are not |

These cases are disjoint (no cover is in two children) and complete (a cover is in the child
of the first candidate it contains): every cover is explored **exactly once**. The forbidden
marks are removed when the search goes back to the parent.

### 2.4 Start

`best` = all the subsets: it is always a cover (the instance is checked to be feasible), and
the search improves it quickly. No greedy or other heuristic is needed.

### 2.5 Variant `bnb-greedy`: start from the greedy cover

`bnb-greedy` changes **only the starting cover**: `best` = the cover returned by greedy
(`setcover/algorithms/greedy.py`) instead of all the subsets. Branching, bound and forbidding
are exactly the same (in the code, the class only redefines `solution_initiale`).

- Greedy is not always optimal, but its cover is **valid** and already small. The B&B only
  needs a valid cover as a starting `best`: it is an upper bound, which the search improves if
  it can. So the variant is still **exact**.
- A smaller starting `best` makes the pruning rule `|chosen| + LB ≥ |best|` cut earlier.
- With a time limit, the result is **never worse than greedy**.

## 3. Pseudocode

```
best ← all subsets
explore(chosen, covered):
    if covered = universe:                               # leaf
        if |chosen| < |best|: best ← chosen
        return
    max_gain ← max over allowed j of |S_j \ covered|
    if max_gain = 0: return                              # dead end
    if |chosen| + ceil(remaining / max_gain) ≥ |best|: return     # pruning
    e ← uncovered element with the fewest allowed candidates
    for j in allowed candidates of e, by decreasing gain:
        explore(chosen + [j], covered ∪ S_j)
        forbid j
    allow again the subsets forbidden here
```

## 4. Why it is exact

1. The children of a node form a **partition** of the covers below it (§2.3), so the full
   tree contains every cover, once.
2. `LB` never overestimates: `k` subsets cover at most `k · max_gain` new elements. Pruning
   only removes covers of size ≥ `|best|`.
3. So, if the search finishes, no cover smaller than `best` exists: **`best` is optimal**.

With a time limit, `ctx.check_time()` (called at each node) stops the search; the runner then
returns the best cover found (`ctx.improve()` at each new best), with status `timeout`:
it is **not proven** optimal.

## 5. Worked example

Universe `{0..6}` (the example where local search stays stuck at 3, `LocalSearch.md` §5):

```
S0 = {0,1,3,6}   S1 = {3,6}   S2 = {0,1,2,5}   S3 = {3,4}   S4 = {2,3,4,6}
```

- Root: `best` = all 5 subsets. Element 5 has a single candidate (`S2`): the choice is forced.
- Node `[S2]`: uncovered `{3,4,6}`. Element 4 has two candidates, `S4` (gain 3) and `S3`
  (gain 2). `S4` first: everything is covered, **`best = [S2, S4]`, cost 2**.
- Back in `[S2]`, `S4` is now forbidden and the next child is `S3`. Node `[S2, S3]`:
  element 6 is still uncovered, so `LB = 1`, and `2 + 1 ≥ 2`: it is pruned.
- End of the search after 4 nodes: cost 2 is **proven optimal**.

## 6. Complexity

- **Worst case: exponential**, as for every exact method on an NP-hard problem: with `f`
  candidates per element and depth `k`, up to `f^k` nodes.
- **One node**: O(nnz) (computing the gains `|S_j \ covered|`), plus the choice of `e`.
- **Memory**: O(n + m) for the sets, plus the recursion stack (depth < `|best|`).

Compared with brute force: brute force enumerates all the combinations of the `m` subsets by
increasing size; the B&B only branches on the `f` candidates of **one** element, never visits
a cover twice, and cuts with the bound.

## 7. Observed results

One run per instance (the method is deterministic), time limit 60 s:

```
python3 -m setcover bench -a bnb -a bnb-greedy -a greedy E STS9 STS15 STS27 STS45 STS81 CLR10 CYC6 CYC7 -t 60 -o results/bnb.csv
```

Status `ok` means the optimum is **proven**; on `timeout` the cost is the best cover found
within 60 s. The greedy column comes from `doc/Greedy.md` / `doc/LocalSearch.md`.

| Instance | Reference | Greedy | `bnb` cost | Status | Time | Nodes |
|---|---|---|---|---|---|---|
| E.1 | 5 (optimal) | 5 | 5 | ok ✓ | 1.3 s | 15 361 |
| E.2 | 5 (optimal) | 5 | 5 | ok ✓ | 5.1 s | 57 283 |
| E.3 | 5 (optimal) | 5 | 5 | ok ✓ | 4.0 s | 46 768 |
| E.4 | 5 (optimal) | 6 | **5** | ok ✓ | 3.4 s | 41 632 |
| E.5 | 5 (optimal) | 5 | 5 | ok ✓ | 2.3 s | 26 385 |
| STS9 | 5 (optimal) | 5 | 5 | ok ✓ | < 1 ms | 31 |
| STS15 | 9 (optimal) | 9 | 9 | ok ✓ | 1 ms | 307 |
| STS27 | 18 (optimal) | 19 | **18** | ok ✓ | 0.12 s | 19 245 |
| STS45 | 30 (optimal) | 33 | **30** | ok ✓ | 15.9 s | 1 110 024 |
| STS81 | 61 (optimal) | 65 | **61** | timeout | 60 s | 2 181 637 |
| CLR10 | 25 (bks) | 33 | **30** | timeout | 60 s | 1 091 810 |
| CYC6 | 60 (bks) | 60 | 63 | timeout | 60 s | 2 849 033 |
| CYC7 | 144 (bks) | 148 | 164 | timeout | 60 s | 1 233 531 |

Random instances (3 seeds per point, time limit 20 s), compared with the other exact methods:

| n × m, density | brute force | dynamic programming | `bnb` |
|---|---|---|---|
| 30 × 25, 0.15 | 0.2 – 0.4 s | 1.0 – 1.3 s | < 1 ms |
| 50 × 40, 0.10 | timeout | timeout | < 3 ms |
| 80 × 60, 0.10 | timeout | timeout | 0.04 – 0.35 s |
| 100 × 100, 0.05 | timeout | timeout | 0.5 – 6.9 s |

**Reading**:

- `bnb` **proves the optimum** on all E instances and on STS9 – STS45, while brute force
  already fails on STS27 and E.1. On E.4, STS27 and STS45 it is better than greedy
  (6 → 5, 19 → 18, 33 → 30).
- On E, a cover of size 5 is found almost at once: most of the time is spent **proving** that
  no cover of size 4 exists. This proof is what the bound makes possible.
- On random instances it solves in under 7 s sizes where brute force and dynamic programming
  time out after 20 s.
- When it does not finish, it is still an **anytime** method: it reaches the optimum 61 on
  STS81 (without proving it) and 30 on CLR10 (greedy 33, local search 32).
- On **CYC** it is worse than greedy within 60 s (63 vs 60 on CYC6, 164 vs 148 on CYC7): it
  starts from "all subsets" and the depth-first search improves slowly on these large sparse
  instances. `bnb-greedy` fixes this (see below).
- Timings are measured in Python on one machine and are only indicative.

### `bnb` vs `bnb-greedy` (time limit 60 s)

| Instance | Greedy | `bnb` | `bnb-greedy` | Nodes `bnb` → `bnb-greedy` |
|---|---|---|---|---|
| E.1 – E.5 | 5, 5, 5, **6**, 5 | 5 (ok, 1.3 – 5 s) | 5 (ok, same times) | E.1: 15 361 → 11 031, others −0.5 % to −2 % |
| STS9 – STS45 | 5, 9, 19, 33 | optimum (ok) | optimum (ok, same times) | STS45: 1 110 024 → 1 110 012 |
| STS81 | 65 | 61 (timeout) | 61 (timeout) | |
| CLR10 | 33 | 30 (timeout) | 30 (timeout) | |
| CYC6 | 60 | 63 (timeout) | **60** (timeout) | |
| CYC7 | 148 | 164 (timeout) | **148** (timeout) | |

**Reading**:

- When the search finishes, both versions give the same (proven) optimum in about the same
  time: the basic version finds a good cover almost at once anyway, and most of the time is
  spent proving that nothing smaller exists. The greedy start saves few nodes.
- The difference is on the instances that hit the time limit: on CYC, `bnb-greedy` is never
  worse than greedy (60 instead of 63, 148 instead of 164). Within 60 s it does not improve on
  greedy there either: a better bound would be needed for that.

## 8. References

- A. H. Land and A. G. Doig, *An automatic method of solving discrete programming problems*,
  Econometrica, 28(3), 497–520, 1960 (origin of Branch & Bound).
- E. Balas and M. C. Carrera, *A dynamic subgradient-based branch-and-bound procedure for set
  covering*, Operations Research, 44(6), 875–890, 1996.
- J. E. Beasley, *An algorithm for set covering problem*, European Journal of Operational
  Research, 31(1), 85–93, 1987 (source of the E instances).
- Wikipedia, *Branch and bound*: <https://en.wikipedia.org/wiki/Branch_and_bound>
- Wikipedia, *Set cover problem*: <https://en.wikipedia.org/wiki/Set_cover_problem>

The branching rule, the forbidding of tried subsets and the lower bounds are classic ideas for
set covering, implemented here in our own simple form (no linear programming).
