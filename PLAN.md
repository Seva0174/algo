# 5-minute presentation plan: comparing the algorithms (target 14/20)

The brief asks for a 5-minute presentation of **results**, not a re-explanation of the
algorithms seen in class. This plan targets the 14/20 level of the grading scale.

## What 14/20 requires, and where the talk shows it

| Requirement (brief, grading scale) | Where |
|---|---|
| Brute force, branch and bound, greedy and DP implemented | part 1 |
| Each member implements a different method; the number of methods exceeds the group size (12/20) | part 1: 7 methods for 5 members |
| Two additional methods (14/20) | part 1: randomized greedy, local search, simulated annealing |
| Rigorous evaluation on generated instances | parts 3 and 4 |
| A **larger part** of the benchmark collection evaluated (14/20) | parts 5, 6 and 7: all 26 instances |
| Optimal and best-known references kept apart | parts 5 and 7 |
| Experimental setup clearly **justified** (14/20) | part 2 |
| Results thoroughly analyzed and discussed (14/20) | every chart has a takeaway; part 8 |
| Error bars when results are run several times (checklist, item 6) | parts 4 and 7 |

Code and report quality (also part of 14/20) are judged on the archive, not on the slides.

## Timing

| Time | Part | Chart |
|---|---|---|
| 0:00 – 0:20 | 1. Problem and the 7 methods | – |
| 0:20 – 0:50 | 2. Experimental setup | – |
| 0:50 – 1:50 | 3. Random instances: exact algorithms | time vs *m*, vs *n*, vs density (log scale) |
| 1:50 – 2:20 | 4. Random instances: heuristics | gap to the true optimum, with error bars |
| 2:20 – 2:40 | 5. The benchmark set | table of families |
| 2:40 – 3:20 | 6. Benchmarks: exact algorithms | which instances each one solves in 60 s |
| 3:20 – 4:20 | 7. Benchmarks: heuristics | gap per family (optimal vs bks), time |
| 4:20 – 5:00 | 8. Conclusion: strong and weak points of each method | summary table |

## 1. Problem and the 7 methods (0:00 – 0:20)

One slide, no re-explanation of the methods seen in class. Unicost Set Cover in one
sentence, then the 7 methods, with the member who wrote each one:
- exact: brute force, dynamic programming (DP), branch and bound (`bnb`);
- heuristics: greedy, randomized greedy, local search, simulated annealing (`sa`).

7 methods for 5 members: the requirement "two additional methods" is met.

## 2. Experimental setup (0:20 – 0:50)

One slide that states **and justifies** every choice:
- **Random generator**: *n* elements, *m* subsets, density *p* (probability that an
  element belongs to a subset). One parameter varies at a time, so each curve has a
  single cause.
- **5 instances per point** (seeds 0 to 4), averaged: one random instance can be unusually
  easy or hard.
- **Randomized algorithms** (`greedy-random`, `sa`): 10 runs (seeds 0 to 9) per instance,
  mean and standard deviation.
- **Same 60 s limit for every algorithm**: keeps the comparison fair and the whole campaign
  under about 3 hours.
- **Same machine, Python only**, same runner for every algorithm: timing, solution
  check and gap are computed the same way for all.
- **References**: the optimum when it is proven (`optimal`), otherwise the best known
  solution (`bks`).

## 3. Random instances: exact algorithms (0:50 – 1:50)

They all find the optimum, so we compare **running time** only. Two slides.

**Slide A: series *m* and *n*.**
- Series A: *m* (number of subsets) varies, *n* and density fixed.
- Series B: *n* (number of elements) varies, *m* and density fixed.
- Data already exists: `experiments/sheets_temps_selon_m.csv` and
  `experiments/sheets_temps_selon_n.csv`.
- Message: DP grows with *n* (up to 2^n states), and `bnb` stays far ahead thanks to
  pruning.

**Slide B: series density.**
- Series C: density varies, *n* = 12 and *m* = 24 fixed, density from 0.3 down to 0.08.
- Message: brute force tries combinations by increasing size and stops at the first
  cover, so its cost depends on the **size k of the optimum** (about C(m, ≤ k)
  combinations), not on 2^m. With density 0.2 the optimum is small (3 to 6), so brute
  force looks faster than DP. When density drops, subsets get smaller, the optimum grows,
  and brute force explodes while DP stays stable. First measurements:

  | Instance | Optimum | Brute force | DP |
  |---|---|---|---|
  | *n* = 15, *m* = 10, density 0.20 | 6 | 0.9 ms | 2.9 ms |
  | *n* = 12, *m* = 24, density 0.10 | 10 | 4,449 ms | 43 ms |
  | *n* = 12, *m* = 28, density 0.08 | 9 | 6,039 ms | 28 ms |

- This is the **crossover** between brute force and DP, which series A and B do not show.
- Command (still to run):

  ```bash
  for d in 0.3 0.25 0.2 0.15 0.12 0.1 0.08; do
    python3 -m setcover bench -a bruteforce -a dynamicprogramming -a bnb \
      --random 12 24 $d --count 5 -t 60 -o experiments/vitesse_densite.csv
  done
  ```

## 4. Random instances: heuristics (1:50 – 2:20)

The optimum is known here (computed by the exact algorithms), so the gap is a **true gap
to the optimum**: a strong point to mention.
- Bar chart: average gap (%) per heuristic over the three series, **with error bars**
  (standard deviation over the instances, and over the 10 seeds for the randomized ones).
- Running times next to the bars: all heuristics are fast, quality is what differs.

## 5. The benchmark set (2:20 – 2:40)

One table: we evaluate **all 26 unweighted instances** registered in the project, which is
the "larger part of the collection" asked for 14/20.

| Family | Instances | Reference |
|---|---|---|
| E | E.1 – E.5 (5) | 5 optimal |
| CLR | CLR10 – CLR13 (4) | 4 bks |
| CYC | CYC6 – CYC11 (6) | 6 bks |
| STS | STS9 – STS2187 (11) | 7 optimal, 4 bks |
| **Total** | **26** | **12 optimal, 14 bks** |

Add *n*, *m* and density per family (from the brief's Table 1, and the STS files for
STS), to show that the families have different structures.

## 6. Benchmarks: exact algorithms (2:40 – 3:20)

This replaces the "feasibility limit" on random instances: it is measured directly on
real instances.
- Table: for each exact algorithm, the instances it solves within 60 s, and the time.
- Expected shape: brute force and DP only STS9 and STS15; `bnb` also E.1 – E.5 and STS
  up to [__]; everything else times out.
- `bnb` returns its best solution when time runs out. Show it next to the heuristics on
  the instances where it times out. Already measured (30 s limit):
  - E.1: optimum 5 proven in 2.5 s; STS45: optimum 30 proven in 25 s;
  - CLR10 and CYC6: timeout, with 30 and 63.
- Interesting fact: on CYC6, greedy finds 60 in 1 ms, while `bnb` only has 63 after 30 s.

## 7. Benchmarks: heuristics (3:20 – 4:20)

- Chart: average gap per family and per heuristic, **with error bars** for the randomized
  ones. Two separate panels, or two colours: instances with a proven optimum (`optimal`)
  and instances with only a best known value (`bks`). The brief requires this split.
- A gap of 0 % on a `bks` instance means "as good as the best known", not "optimal".
- Running time per family on a second chart, or as numbers on the bars.
- Analysis to say aloud: which heuristic is best on which family, and how much time the
  improvement of `sa` and local search costs compared with greedy.

## 8. Conclusion: strong and weak points of each method (4:20 – 5:00)

Summary table, one row per method: **strong point**, **weak point**, **use it when**. For
example:
- `bnb`: proven optimum on small and medium instances (E, small STS); times out on CLR
  and CYC.
- brute force / DP: simple and exact, but only for tiny instances; brute force suffers
  when the optimum is large, DP when *n* is large.
- greedy: milliseconds, sometimes reaches the best known value (CYC6), sometimes far off
  (CLR10: +32 %).
- `sa`: best quality among the heuristics, but much slower than greedy.

## Before producing the numbers

- `experiments/m4/lancer.sh` still calls `bnb-basic`, which no longer exists. Because of
  `set -e`, it **stops at the first command**. Remove `bnb-basic` from the `EXACTS`
  variable.
- The benchmark campaign must cover **all 26 instances** with all 7 methods, 60 s limit,
  10 seeds for `greedy-random` and `sa`. Brute force and DP can be limited to the
  instances where they have a chance (STS9, STS15, E), and the others counted as timeout.
- Check whether brute force and DP return a partial solution on timeout; if not, their
  timeout points have no cost and only count in part 6.
- Check that `python3 -m setcover analyze` draws error bars; if not, add them (checklist,
  item 6).
- Copy every CSV used in the slides from `results/` to `experiments/` (`results/` is
  git-ignored).
