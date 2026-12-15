# Simulated Annealing for Set Cover

Code: `setcover/algorithms/simulated_annealing.py` (algorithm name `sa`).

## 1. The idea

Local search stops at the first **local optimum**: no small change improves the solution,
so it stays there, even if a better solution exists further away.

**Simulated annealing** (Kirkpatrick et al., 1983) also makes small changes, but it
**sometimes accepts a worse solution**, to leave a local optimum and explore elsewhere:

> Change the current solution at random. If the new one is not worse, keep it.
> If it is worse, keep it anyway with a probability that depends on a **temperature**.
> Lower the temperature little by little: at the end, worse solutions are almost never
> accepted.

The name comes from metallurgy: a metal cooled slowly arranges itself better than a metal
cooled abruptly.

For Set Cover:

| | |
|---|---|
| Solution | a set of chosen subsets that covers every element |
| Cost | number of chosen subsets (smaller is better) |
| Initial solution | the greedy solution, redundant subsets removed |
| Move | remove a subset (55%), add one (30%) or swap one for another (15%) |
| After each move | greedy **repair**, then removal of the **redundant** subsets |
| Acceptance | always if the cost does not grow, else with probability `exp(-delta / T)` |
| Cooling | `T ← 0.995 × T` at each iteration |
| Stop | when `T < 0.05` (or the time limit) |
| Returned solution | the **best** cover seen during the whole run |

## 2. The building blocks

**Repair.** A move can leave elements uncovered (after a removal). For each uncovered
element, we add the subset that contains it and covers the largest number of uncovered
elements. The candidate is a cover again.

**Removal of redundant subsets.** A subset is redundant when all its elements are also
covered by other chosen subsets. We remove them one at a time, by increasing index, until
none is left. A move that adds a subset is therefore useful only if it lets other subsets
become redundant.

**Acceptance (Metropolis rule).** With `delta = cost(candidate) − cost(current)`:

| delta | T = 1.5 (start) | T = 0.5 | T = 0.1 (end) |
|---|---|---|---|
| ≤ 0 | accepted | accepted | accepted |
| +1 | 51% | 14% | 0.005% |
| +2 | 26% | 2% | ≈ 0 |

At the start the search moves freely; at the end it behaves like a local search.

## 3. Pseudocode

```
simulated_annealing():
    current ← remove_redundant(greedy())
    best ← current
    T ← max(1, |current| / 2)
    while T > 0.05:
        candidate ← random_move(current)          # remove 55%, add 30%, swap 15%
        candidate ← remove_redundant(repair(candidate))
        delta ← |candidate| − |current|
        if delta ≤ 0 or random() < exp(−delta / T):
            current ← candidate
        if |current| < |best|:
            best ← current
        T ← 0.995 × T
    return best
```

## 4. Worked example

The example of the report: six elements, `S1 = {1, 2, 3}`, `S2 = {4, 5}`, `S3 = {3, 6}`,
`S4 = {2, 5}`, `S5 = {5, 6}`, optimum = 3.

1. Greedy gives `{S1, S2, S3}` (no redundant subset): cost 3, `T = max(1, 3/2) = 1.5`.
2. Suppose the move is **add S5**: `{S1, S2, S3, S5}`, which is still a cover.
3. Redundant subsets, by increasing index:
   - S1: element 1 is only in S1 → kept;
   - S2: element 4 is only in S2 → kept;
   - S3: element 3 is also in S1, element 6 is also in S5 → **removed**;
   - S5: element 6 is now only in S5 → kept.
4. Candidate `{S1, S2, S5}`, cost 3, `delta = 0` → accepted.

The search moved to another optimal cover of the same size: annealing can walk across
solutions of equal cost. On this instance no cover is smaller than 3, so the best cover
stays the first one, `{S1, S2, S3}`, which is already optimal (seeds 0 and 1, 679 iterations).

## 5. Parameters and running time

The number of iterations depends only on the size `k` of the greedy cover:
`ln(0.05 / T0) / ln(0.995)` with `T0 = max(1, k/2)`. For example 679 iterations for
`k = 3`, 781 for `k = 5` (instances E). Each iteration costs a repair and a removal of
redundant subsets, so the run is much slower than greedy on large instances (it reaches
the time limit on STS1215 and STS2187).

The parameters were **not tuned**; they are justified in the parameter table of the report
(section "Experimental protocol").

## 6. Results (see the report, section "Results")

- Random instances (optimum known): it finds the optimum in 89 to 100% of the runs,
  median time 12.8 ms per run.
- Benchmarks: the smallest mean gap of all the heuristics on the five groups of instances
  (E 2.0%, STS ≤ 243 1.2%, STS ≥ 405 3.9%, CLR 22.1%, CYC 3.8%); keeping the best of its
  10 runs, it finds the optimum of the 5 E instances.
- Weak point: time. 0.2 s on E, a few seconds on CLR and CYC, the full 120 s on the two
  largest STS instances.

## 7. How to run it

```bash
python3 -m setcover solve -a sa E.1 --seed 3          # one run, seed 3
python3 -m setcover bench -a sa E -t 120 -o results/sa_E.csv
```

The algorithm is randomized: the same seed always gives the same result.
