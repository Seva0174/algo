# Final campaign · summary

## Part 3 · exact methods, series m: mean time, runs solved in 120 s

| m | bruteforce | dynamicprogramming | bnb | bnb-greedy | mean optimum |
|---|---|---|---|---|---|
| 10 | 0.0005 s (5/5) | 0.0013 s (5/5) | 0.0001 s (5/5) | 0.0001 s (5/5) | 6.0 |
| 20 | 0.0209 s (5/5) | 0.0126 s (5/5) | 0.0001 s (5/5) | 0.0001 s (5/5) | 5.6 |
| 30 | 0.0331 s (5/5) | 0.0425 s (5/5) | 0.0002 s (5/5) | 0.0001 s (5/5) | 4.8 |
| 40 | 0.1044 s (5/5) | 0.0841 s (5/5) | 0.0005 s (5/5) | 0.0004 s (5/5) | 4.8 |
| 60 | 0.0329 s (5/5) | 0.1731 s (5/5) | 0.0006 s (5/5) | 0.0003 s (5/5) | 3.8 |
| 80 | 0.0611 s (5/5) | 0.2493 s (5/5) | 0.0011 s (5/5) | 0.0007 s (5/5) | 3.8 |
| 120 | 0.1292 s (5/5) | 0.3726 s (5/5) | 0.0028 s (5/5) | 0.0017 s (5/5) | 3.4 |
| 160 | 0.1080 s (5/5) | 0.4982 s (5/5) | 0.0030 s (5/5) | 0.0016 s (5/5) | 3.0 |
| 200 | 0.1143 s (5/5) | 0.6271 s (5/5) | 0.0042 s (5/5) | 0.0020 s (5/5) | 3.0 |

## Part 3 · exact methods, series n: mean time, runs solved in 120 s

| n | bruteforce | dynamicprogramming | bnb | bnb-greedy | mean optimum |
|---|---|---|---|---|---|
| 10 | 0.0965 s (5/5) | 0.0160 s (5/5) | 0.0002 s (5/5) | 0.0001 s (5/5) | 4.6 |
| 14 | 0.0725 s (5/5) | 0.1143 s (5/5) | 0.0002 s (5/5) | 0.0002 s (5/5) | 5.2 |
| 18 | 0.2706 s (5/5) | 0.6922 s (5/5) | 0.0003 s (5/5) | 0.0002 s (5/5) | 5.6 |
| 22 | 1.1226 s (5/5) | 2.1809 s (5/5) | 0.0005 s (5/5) | 0.0004 s (5/5) | 6.8 |
| 26 | 1.8086 s (5/5) | 4.8099 s (5/5) | 0.0005 s (5/5) | 0.0004 s (5/5) | 6.6 |
| 30 | 4.1589 s (5/5) | 14.3998 s (5/5) | 0.0007 s (5/5) | 0.0005 s (5/5) | 7.6 |
| 40 | 27.7717 s (5/5) | 59.2131 s (5/5) | 0.0008 s (5/5) | 0.0006 s (5/5) | 9.2 |
| 60 | — (4/5) | — (0/5) | 0.0013 s (5/5) | 0.0011 s (5/5) | 10.6 |
| 80 | — (2/5) | — (0/5) | 0.0027 s (5/5) | 0.0020 s (5/5) | 11.6 |
| 100 | — (0/5) | — (0/5) | 0.0014 s (5/5) | 0.0011 s (5/5) | 13.2 |

## Part 3 · exact methods, series p: mean time, runs solved in 120 s

| p | bruteforce | dynamicprogramming | bnb | bnb-greedy | mean optimum |
|---|---|---|---|---|---|
| 0.08 | 0.8838 s (5/5) | 0.0372 s (5/5) | 0.0002 s (5/5) | 0.0002 s (5/5) | 7.8 |
| 0.1 | 0.6423 s (5/5) | 0.0255 s (5/5) | 0.0002 s (5/5) | 0.0001 s (5/5) | 7.0 |
| 0.12 | 0.0771 s (5/5) | 0.0179 s (5/5) | 0.0001 s (5/5) | 0.0001 s (5/5) | 6.0 |
| 0.15 | 0.0188 s (5/5) | 0.0165 s (5/5) | 0.0001 s (5/5) | 0.0001 s (5/5) | 5.2 |
| 0.2 | 0.0060 s (5/5) | 0.0182 s (5/5) | 0.0002 s (5/5) | 0.0001 s (5/5) | 4.0 |
| 0.25 | 0.0011 s (5/5) | 0.0153 s (5/5) | 0.0001 s (5/5) | 0.0001 s (5/5) | 3.6 |
| 0.3 | 0.0004 s (5/5) | 0.0142 s (5/5) | 0.0001 s (5/5) | 0.0001 s (5/5) | 2.8 |

## Part 3 · bnb and bnb-greedy at n = m = 100 when the density varies (120 s)

| density | bnb solved | bnb median time | bnb median nodes | bnb-greedy solved | bnb-greedy median time | bnb-greedy median nodes | mean optimum | greedy gap |
|---|---|---|---|---|---|---|---|---|
| 0.03 | 5/5 | 0.372 s | 12953 | 5/5 | 0.340 s | 12953 | 34.4 | 6.6 % |
| 0.05 | 5/5 | 14.084 s | 474466 | 5/5 | 13.247 s | 470520 | 22.8 | 7.1 % |
| 0.08 | 5/5 | 39.051 s | 1127558 | 5/5 | 19.935 s | 597533 | 15.6 | 10.0 % |
| 0.12 | 5/5 | 27.316 s | 686397 | 5/5 | 25.495 s | 686279 | 11.0 | 16.3 % |
| 0.2 | 5/5 | 7.560 s | 142895 | 5/5 | 7.152 s | 142640 | 8.0 | 10.0 % |
| 0.3 | 5/5 | 2.860 s | 46590 | 5/5 | 2.742 s | 46537 | 5.8 | 3.3 % |
| 0.5 | 5/5 | 0.105 s | 1259 | 5/5 | 0.099 s | 1166 | 3.8 | 6.7 % |

## Part 4 · heuristics on the random instances: gap to the proven optimum

Mean and standard deviation over the instances of the series (5 seeds per point) and, for greedy-random and sa, over the 10 runs per instance.

| series | algorithm | runs | mean gap | std | max gap | runs at optimum | median time | runs without proven optimum |
|---|---|---|---|---|---|---|---|---|
| series m | greedy | 45 | 5.26 % | 11.77 | 33.3 % | 82 % | 0.02 ms | 0 |
| series m | greedy-random | 450 | 1.04 % | 5.79 | 33.3 % | 97 % | 0.25 ms | 0 |
| series m | sa | 450 | 3.70 % | 10.49 | 33.3 % | 89 % | 13.55 ms | 0 |
| series m | local-search | 45 | 4.89 % | 11.67 | 33.3 % | 84 % | 0.16 ms | 0 |
| series n | greedy | 50 | 10.10 % | 9.25 | 40.0 % | 38 % | 0.02 ms | 0 |
| series n | greedy-random | 500 | 3.67 % | 6.25 | 25.0 % | 71 % | 0.29 ms | 0 |
| series n | sa | 500 | 0.39 % | 2.71 | 20.0 % | 98 % | 18.16 ms | 0 |
| series n | local-search | 50 | 9.32 % | 9.39 | 40.0 % | 42 % | 0.17 ms | 0 |
| series density | greedy | 35 | 8.36 % | 15.23 | 66.7 % | 69 % | 0.01 ms | 0 |
| series density | greedy-random | 350 | 0.62 % | 4.37 | 33.3 % | 98 % | 0.16 ms | 0 |
| series density | sa | 350 | 0.00 % | 0.00 | 0.0 % | 100 % | 10.45 ms | 0 |
| series density | local-search | 35 | 7.60 % | 15.28 | 66.7 % | 74 % | 0.09 ms | 0 |

| algorithm | median time | max time |
|---|---|---|
| greedy | 0.02 ms | 0.000 s |
| greedy-random | 0.23 ms | 0.001 s |
| sa | 12.83 ms | 0.060 s |
| local-search | 0.14 ms | 0.001 s |

## Part 5 · the benchmark families

| family | instances | n | m | density | reference |
|---|---|---|---|---|---|
| E | 5 | 50–50 | 500–500 | 20–20 % | 5 optimal, 0 bks |
| CLR | 4 | 511–4095 | 210–715 | 12–12 % | 0 optimal, 4 bks |
| CYC | 6 | 240–28160 | 192–11264 | 0.036–2.1 % | 0 optimal, 6 bks |
| STS | 11 | 12–796797 | 9–2187 | 0.14–33 % | 7 optimal, 4 bks |

## Part 6 · exact methods on the 26 benchmarks (120 s)

— = not run (too large: counted as a timeout). bnb gives its best cover on timeout.

| instance | reference | bruteforce | dynamicprogramming | bnb | bnb-greedy | greedy |
|---|---|---|---|---|---|---|
| E.1 | 5 (optimal) | timeout | timeout | 5 in 3.16 s | 5 in 2.31 s | 5 |
| E.2 | 5 (optimal) | timeout | timeout | 5 in 11.74 s | 5 in 11.29 s | 5 |
| E.3 | 5 (optimal) | timeout | timeout | 5 in 9.42 s | 5 in 9.32 s | 5 |
| E.4 | 5 (optimal) | timeout | timeout | 5 in 8.35 s | 5 in 8.16 s | 6 |
| E.5 | 5 (optimal) | timeout | timeout | 5 in 5.47 s | 5 in 5.38 s | 5 |
| CLR10 | 25 (bks) | timeout | timeout | timeout (30) | timeout (30) | 33 |
| CLR11 | 23 (bks) | — | — | timeout (29) | timeout (29) | 30 |
| CLR12 | 23 (bks) | — | — | timeout (31) | timeout (31) | 32 |
| CLR13 | 23 (bks) | — | — | timeout (31) | timeout (31) | 32 |
| CYC6 | 60 (bks) | timeout | timeout | timeout (63) | timeout (60) | 60 |
| CYC7 | 144 (bks) | — | — | timeout (164) | timeout (148) | 148 |
| CYC8 | 342 (bks) | — | — | timeout (384) | timeout (364) | 364 |
| CYC9 | 772 (bks) | — | — | timeout (902) | timeout (816) | 816 |
| CYC10 | 1798 (bks) | — | — | timeout (2100) | timeout (1928) | 1928 |
| CYC11 | 3968 (bks) | — | — | timeout (4697) | timeout (4304) | 4304 |
| STS9 | 5 (optimal) | 5 in 0.00 s | 5 in 0.00 s | 5 in 0.00 s | 5 in 0.00 s | 5 |
| STS15 | 9 (optimal) | 9 in 0.03 s | 9 in 0.31 s | 9 in 0.00 s | 9 in 0.00 s | 9 |
| STS27 | 18 (optimal) | timeout | timeout | 18 in 0.26 s | 18 in 0.27 s | 19 |
| STS45 | 30 (optimal) | timeout | timeout | 30 in 31.68 s | 30 in 32.14 s | 33 |
| STS81 | 61 (optimal) | — | — | timeout (61) | timeout (61) | 65 |
| STS135 | 103 (optimal) | — | — | timeout (108) | timeout (108) | 111 |
| STS243 | 198 (optimal) | — | — | timeout (210) | timeout (210) | 211 |
| STS405 | 335 (bks) | — | — | timeout (354) | timeout (354) | 357 |
| STS729 | 617 (bks) | — | — | timeout (658) | timeout (658) | 665 |
| STS1215 | 1063 (bks) | — | — | timeout (1118) | timeout (1118) | 1119 |
| STS2187 | 1963 (bks) | — | — | timeout (2187) | timeout (2059) | 2059 |

## Part 7 · heuristics on the 26 benchmarks (120 s, 10 seeds for greedy-random and sa)

E and STS ≤ 243: gap to the proven optimum. STS ≥ 405, CLR, CYC: gap to the best known solution (bks).

| group | algorithm | instances | mean gap | std | runs at reference | median time | max time | timeouts |
|---|---|---|---|---|---|---|---|---|
| E | greedy | 5 | 4.0 % | 8.9 | 80 % | 0.000 s | 0.0 s | 0 |
| E | greedy-random | 5 | 8.0 % | 9.9 | 60 % | 0.004 s | 0.0 s | 0 |
| E | sa | 5 | 2.0 % | 6.1 | 90 % | 0.176 s | 0.3 s | 0 |
| E | local-search | 5 | 4.0 % | 8.9 | 80 % | 0.002 s | 0.0 s | 0 |
| STS ≤ 243 | greedy | 7 | 5.2 % | 3.8 | 29 % | 0.000 s | 0.0 s | 0 |
| STS ≤ 243 | greedy-random | 7 | 3.4 % | 2.4 | 30 % | 0.002 s | 0.1 s | 0 |
| STS ≤ 243 | sa | 7 | 1.2 % | 1.5 | 57 % | 0.169 s | 7.7 s | 0 |
| STS ≤ 243 | local-search | 7 | 5.2 % | 3.8 | 29 % | 0.002 s | 0.2 s | 0 |
| STS ≥ 405 | greedy | 4 | 6.1 % | 1.3 | 0 % | 0.093 s | 0.5 s | 0 |
| STS ≥ 405 | greedy-random | 4 | 5.2 % | 0.9 | 0 % | 1.488 s | 8.7 s | 0 |
| STS ≥ 405 | sa | 4 | 3.9 % | 0.8 | 0 % | 119.710 s | 120.4 s | 20 |
| STS ≥ 405 | local-search | 4 | 6.1 % | 1.3 | 0 % | 22.565 s | 120.0 s | 1 |
| CLR | greedy | 4 | 35.2 % | 4.6 | 0 % | 0.003 s | 0.0 s | 0 |
| CLR | greedy-random | 4 | 31.3 % | 6.1 | 0 % | 0.033 s | 0.2 s | 0 |
| CLR | sa | 4 | 22.1 % | 9.1 | 2 % | 3.067 s | 19.1 s | 0 |
| CLR | local-search | 4 | 33.1 % | 4.9 | 0 % | 0.075 s | 0.2 s | 0 |
| CYC | greedy | 6 | 5.1 % | 3.1 | 17 % | 0.038 s | 1.6 s | 0 |
| CYC | greedy-random | 6 | 17.8 % | 3.6 | 0 % | 1.025 s | 41.3 s | 0 |
| CYC | sa | 6 | 3.8 % | 3.1 | 33 % | 2.972 s | 45.6 s | 0 |
| CYC | local-search | 6 | 3.9 % | 3.5 | 33 % | 1.808 s | 120.0 s | 1 |

Median time over the 26 instances:

| algorithm | median time | max time |
|---|---|---|
| greedy | 0.002 s | 1.6 s |
| greedy-random | 0.019 s | 41.3 s |
| sa | 1.073 s | 120.4 s |
| local-search | 0.035 s | 120.0 s |

## Part 6 · bnb: time to find the best cover vs time to prove it (120 s)

| instance | algorithm | status | cost | best found at | total time | share of time spent proving | nodes |
|---|---|---|---|---|---|---|---|
| E.1 | bnb | ok | 5 | 0.6549 s | 3.072 s | 78.7 % | 15361 |
| E.1 | bnb-greedy | ok | 5 | 0.0003 s | 2.371 s | 100.0 % | 11031 |
| E.2 | bnb | ok | 5 | 0.0018 s | 11.686 s | 100.0 % | 57283 |
| E.2 | bnb-greedy | ok | 5 | 0.0003 s | 11.803 s | 100.0 % | 57007 |
| E.3 | bnb | ok | 5 | 0.0017 s | 9.484 s | 100.0 % | 46768 |
| E.3 | bnb-greedy | ok | 5 | 0.0003 s | 9.468 s | 100.0 % | 46585 |
| E.4 | bnb | ok | 5 | 2.4699 s | 8.141 s | 69.7 % | 41632 |
| E.4 | bnb-greedy | ok | 5 | 2.4854 s | 8.165 s | 69.6 % | 41420 |
| E.5 | bnb | ok | 5 | 0.0160 s | 5.394 s | 99.7 % | 26385 |
| E.5 | bnb-greedy | ok | 5 | 0.0003 s | 5.328 s | 100.0 % | 25927 |
| STS9 | bnb | ok | 5 | 0.0002 s | 0.000 s | 45.4 % | 31 |
| STS9 | bnb-greedy | ok | 5 | 0.0000 s | 0.000 s | 100.0 % | 25 |
| STS15 | bnb | ok | 9 | 0.0001 s | 0.002 s | 95.9 % | 307 |
| STS15 | bnb-greedy | ok | 9 | 0.0000 s | 0.002 s | 100.0 % | 298 |
| STS27 | bnb | ok | 18 | 0.0005 s | 0.260 s | 99.8 % | 19245 |
| STS27 | bnb-greedy | ok | 18 | 0.0005 s | 0.260 s | 99.8 % | 19245 |
| STS45 | bnb | ok | 30 | 8.8681 s | 31.094 s | 71.5 % | 1110024 |
| STS45 | bnb-greedy | ok | 30 | 8.9476 s | 31.246 s | 71.4 % | 1110012 |

