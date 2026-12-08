# Final campaign · summary

## Part 3 · exact methods, series m: mean time, runs solved in 60 s

| m | bruteforce | dynamicprogramming | bnb | mean optimum |
|---|---|---|---|---|
| 10 | 0.0003 s (5/5) | 0.0006 s (5/5) | 0.0000 s (5/5) | 6.0 |
| 20 | 0.0119 s (5/5) | 0.0073 s (5/5) | 0.0000 s (5/5) | 5.6 |
| 30 | 0.0210 s (5/5) | 0.0201 s (5/5) | 0.0001 s (5/5) | 4.8 |
| 40 | 0.0627 s (5/5) | 0.0386 s (5/5) | 0.0002 s (5/5) | 4.8 |
| 60 | 0.0216 s (5/5) | 0.0810 s (5/5) | 0.0003 s (5/5) | 3.8 |
| 80 | 0.0367 s (5/5) | 0.1184 s (5/5) | 0.0005 s (5/5) | 3.8 |
| 120 | 0.0915 s (5/5) | 0.1818 s (5/5) | 0.0019 s (5/5) | 3.4 |
| 160 | 0.0762 s (5/5) | 0.2388 s (5/5) | 0.0016 s (5/5) | 3.0 |
| 200 | 0.0727 s (5/5) | 0.2964 s (5/5) | 0.0018 s (5/5) | 3.0 |

## Part 3 · exact methods, series n: mean time, runs solved in 60 s

| n | bruteforce | dynamicprogramming | bnb | mean optimum |
|---|---|---|---|---|
| 10 | 0.0546 s (5/5) | 0.0070 s (5/5) | 0.0001 s (5/5) | 4.6 |
| 14 | 0.0414 s (5/5) | 0.0485 s (5/5) | 0.0001 s (5/5) | 5.2 |
| 18 | 0.1509 s (5/5) | 0.3015 s (5/5) | 0.0001 s (5/5) | 5.6 |
| 22 | 0.6330 s (5/5) | 0.9112 s (5/5) | 0.0002 s (5/5) | 6.8 |
| 26 | 1.0062 s (5/5) | 1.9155 s (5/5) | 0.0003 s (5/5) | 6.6 |
| 30 | 2.3482 s (5/5) | 5.9276 s (5/5) | 0.0003 s (5/5) | 7.6 |
| 40 | 14.9798 s (5/5) | 24.9466 s (5/5) | 0.0004 s (5/5) | 9.2 |
| 60 | — (4/5) | — (0/5) | 0.0006 s (5/5) | 10.6 |
| 80 | — (2/5) | — (0/5) | 0.0014 s (5/5) | 11.6 |
| 100 | — (0/5) | — (0/5) | 0.0012 s (5/5) | 13.2 |

## Part 3 · exact methods, series p: mean time, runs solved in 60 s

| p | bruteforce | dynamicprogramming | bnb | mean optimum |
|---|---|---|---|---|
| 0.08 | 0.5757 s (5/5) | 0.0173 s (5/5) | 0.0002 s (5/5) | 7.8 |
| 0.1 | 0.4305 s (5/5) | 0.0135 s (5/5) | 0.0001 s (5/5) | 7.0 |
| 0.12 | 0.0522 s (5/5) | 0.0084 s (5/5) | 0.0001 s (5/5) | 6.0 |
| 0.15 | 0.0128 s (5/5) | 0.0081 s (5/5) | 0.0001 s (5/5) | 5.2 |
| 0.2 | 0.0041 s (5/5) | 0.0096 s (5/5) | 0.0001 s (5/5) | 4.0 |
| 0.25 | 0.0014 s (5/5) | 0.0068 s (5/5) | 0.0001 s (5/5) | 3.6 |
| 0.3 | 0.0002 s (5/5) | 0.0074 s (5/5) | 0.0001 s (5/5) | 2.8 |

## Part 3 · bnb at n = m = 100 when the density varies (60 s)

| density | bnb solved | bnb median time | bnb median nodes | mean optimum | greedy gap |
|---|---|---|---|---|---|
| 0.03 | 5/5 | 0.175 s | 12953 | 34.4 | 6.6 % |
| 0.05 | 5/5 | 6.879 s | 474466 | 22.8 | 7.1 % |
| 0.08 | 5/5 | 20.109 s | 1127558 | 15.6 | 10.0 % |
| 0.12 | 5/5 | 14.439 s | 686397 | 11.0 | 16.3 % |
| 0.2 | 5/5 | 4.563 s | 142895 | 8.0 | 10.0 % |
| 0.3 | 5/5 | 1.766 s | 46590 | 5.8 | 3.3 % |
| 0.5 | 5/5 | 0.076 s | 1259 | 3.8 | 6.7 % |

## Part 4 · heuristics on the random instances: gap to the proven optimum

Mean and standard deviation over the instances of the series (5 seeds per point) and, for greedy-random and sa, over the 10 runs per instance.

| series | algorithm | runs | mean gap | std | max gap | runs at optimum | median time | runs without proven optimum |
|---|---|---|---|---|---|---|---|---|
| series m | greedy | 45 | 5.26 % | 11.77 | 33.3 % | 82 % | 0.02 ms | 0 |
| series m | greedy-random | 450 | 12.21 % | 15.98 | 66.7 % | 60 % | 0.02 ms | 0 |
| series m | sa | 450 | 6.67 % | 13.39 | 66.7 % | 80 % | 9.24 ms | 0 |
| series m | local-search | 45 | 4.89 % | 11.67 | 33.3 % | 84 % | 0.12 ms | 0 |
| series n | greedy | 50 | 10.10 % | 9.25 | 40.0 % | 38 % | 0.01 ms | 0 |
| series n | greedy-random | 500 | 12.62 % | 10.29 | 50.0 % | 30 % | 0.03 ms | 0 |
| series n | sa | 500 | 0.62 % | 3.33 | 20.0 % | 96 % | 13.30 ms | 0 |
| series n | local-search | 50 | 9.32 % | 9.39 | 40.0 % | 42 % | 0.11 ms | 0 |
| series density | greedy | 35 | 8.36 % | 15.23 | 66.7 % | 69 % | 0.01 ms | 0 |
| series density | greedy-random | 350 | 11.43 % | 15.79 | 66.7 % | 57 % | 0.01 ms | 0 |
| series density | sa | 350 | 0.07 % | 1.34 | 25.0 % | 100 % | 6.79 ms | 0 |
| series density | local-search | 35 | 7.60 % | 15.28 | 66.7 % | 74 % | 0.05 ms | 0 |

| algorithm | median time | max time |
|---|---|---|
| greedy | 0.01 ms | 0.001 s |
| greedy-random | 0.02 ms | 0.001 s |
| sa | 9.81 ms | 0.113 s |
| local-search | 0.10 ms | 0.001 s |

## Part 5 · the benchmark families

| family | instances | n | m | density | reference |
|---|---|---|---|---|---|
| E | 5 | 50–50 | 500–500 | 20–20 % | 5 optimal, 0 bks |
| CLR | 4 | 511–4095 | 210–715 | 12–12 % | 0 optimal, 4 bks |
| CYC | 6 | 240–28160 | 192–11264 | 0.036–2.1 % | 0 optimal, 6 bks |
| STS | 11 | 12–796797 | 9–2187 | 0.14–33 % | 7 optimal, 4 bks |

## Part 6 · exact methods on the 26 benchmarks (60 s)

— = not run (too large: counted as a timeout). bnb gives its best cover on timeout.

| instance | reference | bruteforce | dynamicprogramming | bnb | bnb-greedy | greedy |
|---|---|---|---|---|---|---|
| E.1 | 5 (optimal) | timeout | timeout | 5 in 1.67 s | — | 5 |
| E.2 | 5 (optimal) | timeout | timeout | 5 in 6.34 s | — | 5 |
| E.3 | 5 (optimal) | timeout | timeout | 5 in 5.07 s | — | 5 |
| E.4 | 5 (optimal) | timeout | timeout | 5 in 4.31 s | — | 6 |
| E.5 | 5 (optimal) | timeout | timeout | 5 in 2.95 s | — | 5 |
| CLR10 | 25 (bks) | timeout | timeout | timeout (30) | timeout (30) | 33 |
| CLR11 | 23 (bks) | — | — | timeout (29) | — | 30 |
| CLR12 | 23 (bks) | — | — | timeout (31) | — | 32 |
| CLR13 | 23 (bks) | — | — | timeout (31) | — | 32 |
| CYC6 | 60 (bks) | timeout | timeout | timeout (63) | timeout (60) | 60 |
| CYC7 | 144 (bks) | — | — | timeout (164) | timeout (148) | 148 |
| CYC8 | 342 (bks) | — | — | timeout (384) | — | 364 |
| CYC9 | 772 (bks) | — | — | timeout (902) | — | 816 |
| CYC10 | 1798 (bks) | — | — | timeout (2100) | — | 1928 |
| CYC11 | 3968 (bks) | — | — | timeout (4697) | — | 4304 |
| STS9 | 5 (optimal) | 5 in 0.00 s | 5 in 0.00 s | 5 in 0.00 s | — | 5 |
| STS15 | 9 (optimal) | 9 in 0.01 s | 9 in 0.14 s | 9 in 0.00 s | — | 9 |
| STS27 | 18 (optimal) | timeout | timeout | 18 in 0.17 s | — | 19 |
| STS45 | 30 (optimal) | timeout | timeout | 30 in 19.41 s | — | 33 |
| STS81 | 61 (optimal) | — | — | timeout (61) | — | 65 |
| STS135 | 103 (optimal) | — | — | timeout (108) | — | 111 |
| STS243 | 198 (optimal) | — | — | timeout (210) | — | 211 |
| STS405 | 335 (bks) | — | — | timeout (354) | — | 357 |
| STS729 | 617 (bks) | — | — | timeout (658) | — | 665 |
| STS1215 | 1063 (bks) | — | — | timeout (1118) | — | 1119 |
| STS2187 | 1963 (bks) | — | — | timeout (2187) | — | 2059 |

## Part 7 · heuristics on the 26 benchmarks (60 s, 10 seeds for greedy-random and sa)

E and STS ≤ 243: gap to the proven optimum. STS ≥ 405, CLR, CYC: gap to the best known solution (bks).

| group | algorithm | instances | mean gap | std | runs at reference | median time | max time | timeouts |
|---|---|---|---|---|---|---|---|---|
| E | greedy | 5 | 4.0 % | 8.9 | 80 % | 0.000 s | 0.0 s | 0 |
| E | greedy-random | 5 | 30.0 % | 10.9 | 2 % | 0.000 s | 0.0 s | 0 |
| E | sa | 5 | 8.0 % | 9.9 | 60 % | 0.123 s | 0.2 s | 0 |
| E | local-search | 5 | 4.0 % | 8.9 | 80 % | 0.002 s | 0.0 s | 0 |
| STS ≤ 243 | greedy | 7 | 5.2 % | 3.8 | 29 % | 0.000 s | 0.0 s | 0 |
| STS ≤ 243 | greedy-random | 7 | 5.0 % | 3.7 | 29 % | 0.000 s | 0.0 s | 0 |
| STS ≤ 243 | sa | 7 | 1.3 % | 1.6 | 54 % | 0.146 s | 6.9 s | 0 |
| STS ≤ 243 | local-search | 7 | 5.2 % | 3.8 | 29 % | 0.001 s | 0.1 s | 0 |
| STS ≥ 405 | greedy | 4 | 6.1 % | 1.3 | 0 % | 0.064 s | 0.3 s | 0 |
| STS ≥ 405 | greedy-random | 4 | 6.2 % | 1.0 | 0 % | 0.144 s | 0.6 s | 0 |
| STS ≥ 405 | sa | 4 | 4.0 % | 0.8 | 0 % | 60.032 s | 60.9 s | 30 |
| STS ≥ 405 | local-search | 4 | 6.1 % | 1.3 | 0 % | 11.415 s | 60.0 s | 1 |
| CLR | greedy | 4 | 35.2 % | 4.6 | 0 % | 0.003 s | 0.0 s | 0 |
| CLR | greedy-random | 4 | 43.6 % | 9.5 | 0 % | 0.004 s | 0.0 s | 0 |
| CLR | sa | 4 | 22.9 % | 9.6 | 2 % | 2.830 s | 16.2 s | 0 |
| CLR | local-search | 4 | 33.1 % | 4.9 | 0 % | 0.048 s | 0.2 s | 0 |
| CYC | greedy | 6 | 5.1 % | 3.1 | 17 % | 0.025 s | 0.9 s | 0 |
| CYC | greedy-random | 6 | 21.8 % | 3.5 | 0 % | 0.064 s | 3.0 s | 0 |
| CYC | sa | 6 | 4.3 % | 3.4 | 33 % | 2.467 s | 26.6 s | 0 |
| CYC | local-search | 6 | 3.9 % | 3.5 | 33 % | 1.105 s | 60.0 s | 1 |

Median time over the 26 instances:

| algorithm | median time | max time |
|---|---|---|
| greedy | 0.001 s | 0.9 s |
| greedy-random | 0.002 s | 3.0 s |
| sa | 0.911 s | 60.9 s |
| local-search | 0.020 s | 60.0 s |

## Part 6 · bnb: time to find the best cover vs time to prove it (60 s)

| instance | algorithm | status | cost | best found at | total time | share of time spent proving | nodes |
|---|---|---|---|---|---|---|---|
| E.1 | bnb | ok | 5 | 0.3407 s | 1.741 s | 80.4 % | 15361 |
| E.1 | bnb-greedy | ok | 5 | 0.0002 s | 1.367 s | 100.0 % | 11031 |
| E.2 | bnb | ok | 5 | 0.0011 s | 6.685 s | 100.0 % | 57283 |
| E.2 | bnb-greedy | ok | 5 | 0.0002 s | 6.268 s | 100.0 % | 57007 |
| E.3 | bnb | ok | 5 | 0.0010 s | 4.706 s | 100.0 % | 46768 |
| E.3 | bnb-greedy | ok | 5 | 0.0004 s | 4.734 s | 100.0 % | 46585 |
| E.4 | bnb | ok | 5 | 1.1231 s | 4.000 s | 71.9 % | 41632 |
| E.4 | bnb-greedy | ok | 5 | 1.0897 s | 4.006 s | 72.8 % | 41420 |
| E.5 | bnb | ok | 5 | 0.0071 s | 2.874 s | 99.8 % | 26385 |
| E.5 | bnb-greedy | ok | 5 | 0.0002 s | 2.645 s | 100.0 % | 25927 |
| STS9 | bnb | ok | 5 | 0.0000 s | 0.000 s | 100.0 % | 31 |
| STS9 | bnb-greedy | ok | 5 | 0.0000 s | 0.000 s | 100.0 % | 25 |
| STS15 | bnb | ok | 9 | 0.0001 s | 0.001 s | 92.5 % | 307 |
| STS15 | bnb-greedy | ok | 9 | 0.0000 s | 0.001 s | 100.0 % | 298 |
| STS27 | bnb | ok | 18 | 0.0003 s | 0.140 s | 99.8 % | 19245 |
| STS27 | bnb-greedy | ok | 18 | 0.0003 s | 0.143 s | 99.8 % | 19245 |
| STS45 | bnb | ok | 30 | 5.1383 s | 18.321 s | 72.0 % | 1110024 |
| STS45 | bnb-greedy | ok | 30 | 5.4085 s | 19.365 s | 72.1 % | 1110012 |

