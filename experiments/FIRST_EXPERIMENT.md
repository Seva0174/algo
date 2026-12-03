# First experiment (M2): running time on small instances

This note describes the first timing experiment of the project, run on 3 December 2026.
It covers only **small random instances**. The large benchmarks (OR-Library, Steiner
triple systems) are part of the later M4 campaign (`experiments/m4/`).

## Goal

Measure how the running time of each algorithm grows when the instance grows, and check
that every algorithm returns a valid cover.

## Method

Two series of random instances, where **one parameter changes at a time**, so that a
change in time can be attributed to that parameter.

| Series | Fixed | Varies | Instances |
|---|---|---|---|
| m varies | n = 15, density 0.2 | m = 10, 12, ..., 22 | 7 sizes x 3 seeds = 21 |
| n varies | m = 12, density 0.25 | n = 6, 8, ..., 18 | 7 sizes x 3 seeds = 21 |

(n = size of the universe, m = number of subsets, density = probability that an element
belongs to a subset.) Each size has 3 instances generated with different seeds, so the
result does not depend on one particular instance.

All 8 algorithms were run on every instance: `bruteforce`, `dynamicprogramming`, `bnb`,
`bnb-basic`, `greedy`, `greedy-random`, `sa`, `local-search`. Each run was repeated 3
times (`-r 3`) and the time limit was 60 s. That gives 21 x 8 x 3 = 504 runs per series,
1008 in total. Randomised algorithms used seeds 0, 1 and 2 (one per repetition).

Machine: Ryzen 5 5600H (6 cores), 16 GB RAM, Linux, Python 3.12.3.

## Commands

```bash
python3 -m setcover generate -n 15 -m 10 12 14 16 18 20 22 -p 0.2 --count 3 -o generated/serie_m
python3 -m setcover generate -n 6 8 10 12 14 16 18 -m 12 -p 0.25 --count 3 -o generated/serie_n

python3 -m setcover bench -a bruteforce -a dynamicprogramming -a bnb -a bnb-basic \
        -a greedy -a greedy-random -a sa -a local-search \
        generated/serie_m -r 3 -t 60 -o experiments/vitesse_m.csv
# same command with generated/serie_n and experiments/vitesse_n.csv

python3 -m setcover analyze experiments/vitesse_m.csv -o experiments/analyse_vitesse_m
python3 -m setcover analyze experiments/vitesse_n.csv -o experiments/analyse_vitesse_n
```

## Files

| Path | Content |
|---|---|
| `generated/serie_m/`, `generated/serie_n/` | the 42 instances (OR-Library format) |
| `experiments/vitesse_m.csv`, `vitesse_n.csv` | raw results, one row per run |
| `experiments/analyse_vitesse_m/`, `analyse_vitesse_n/` | summary tables and SVG charts |

The charts of mean time for `bruteforce`, `dynamicprogramming`, `bnb` and `greedy` were
also rebuilt in Google Sheets from the raw CSV files, using `AVERAGEIFS` formulas.

## Results

All 1008 runs finished well under the time limit (less than 0.1 s each) and returned a
valid cover. No run timed out.

Mean running time:

| Algorithm | m = 10 | m = 22 | n = 6 | n = 18 |
|---|---|---|---|---|
| bruteforce | 0.75 ms | 25.8 ms (x35) | 0.27 ms | 1.1 ms (x4) |
| dynamicprogramming | 3.0 ms | 68 ms (x23) | 0.56 ms | 7.2 ms (x13) |
| bnb | 0.07 ms | 0.21 ms | 0.05 ms | 0.12 ms |
| greedy | 0.02 ms | 0.02 ms | 0.01 ms | 0.02 ms |

Solution quality, mean gap to the optimum on the "m varies" series (63 runs per
algorithm). The four exact algorithms always reach the optimum (gap 0 %).

| Algorithm | Mean gap | Max gap |
|---|---|---|
| sa | 0.8 % | 25 % |
| local-search | 1.7 % | 20 % |
| greedy | 3.9 % | 25 % |
| greedy-random | 5.4 % | 25 % |

## Observations

- The brute force slows down as m grows (x35 between m = 10 and m = 22), as expected from
  its 2^m search space. The curve is not smooth: it stops as soon as it reaches the size
  of the optimum, so the time depends on the instance, not only on m.
- The dynamic programming also slows down with m (x23), more than with n (x13). Its cost
  is about O(2^n * m * n), and with such small n the factor m weighs more than 2^n.
- On these small instances the dynamic programming is slower than the brute force.
  We have not yet checked whether this reverses on large instances (small n, large m);
  the M4 series A and B are meant to test it.
- Branch and bound stays below 1 ms thanks to pruning. Greedy time is almost constant.

## Limits

- The instances are too small to show the exponential growth: every run lasts less than
  0.1 s, so the timings are close to the measurement noise and `bnb` and `bnb-basic`
  cannot be told apart.
- Only random instances were used, with 3 per size. No conclusion about large instances
  or about the benchmark families should be drawn from this experiment.
- The quality gaps are measured against the optimum computed by the exact algorithms on
  the same instances, which is possible only because the instances are small.
