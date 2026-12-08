#!/bin/sh
# Experimental campaign of the 5-minute talk. Run from the repository root:
#   sh experiments/final/run.sh
#   python3 experiments/final/analyze.py
# Every run has a 60 s limit; randomized methods get 10 runs (seeds 0-9) per instance.
# Each line of the job list is one independent `bench` run; they are run 10 at a time.
#
# Note: the CSVs of series_m were recorded with a 20 s limit; no run takes more than
# 0.3 s on these instances (n = 12), so the limit never applies.
G=generated/final
O=experiments/final/raw
mkdir -p "$O"

# ---- instances (5 seeds per point) ----
python3 -m setcover generate -n 12 -m 10 20 30 40 60 80 120 160 200 -p 0.15 --count 5 -o $G/series_m
python3 -m setcover generate -n 10 14 18 22 26 30 40 60 80 100 -m 30 -p 0.15 --count 5 -o $G/series_n
python3 -m setcover generate -n 12 -m 24 -p 0.3 0.25 0.2 0.15 0.12 0.1 0.08 --count 5 -o $G/series_d
for p in 0.03 0.05 0.08 0.12 0.2 0.3 0.5; do
  python3 -m setcover generate -n 100 -m 100 -p $p --count 5 -o $G/density100/p$p
done

SMALL="E STS9 STS15 STS27 STS45 CLR10 CYC6"
{
  # Part 3: exact methods on random instances
  for a in bruteforce dynamicprogramming bnb; do
    echo "-a $a $G/series_m -t 60 -o $O/series_m_$a.csv"
    echo "-a $a $G/series_n -t 60 -o $O/series_n_$a.csv"
    echo "-a $a $G/series_d -t 60 -o $O/series_d_$a.csv"
  done
  for p in 0.03 0.05 0.08 0.12 0.2 0.3 0.5; do
    echo "-a bnb -a greedy $G/density100/p$p -t 60 -o $O/density100_p$p.csv"
  done
  # Part 4: heuristics on the same random instances (optimum known from the exact runs)
  for s in series_m series_d series_n; do
    echo "-a greedy -a local-search $G/$s -t 60 -o $O/heur_${s}_det.csv"
    echo "-a greedy-random -a sa $G/$s -r 10 -t 60 -o $O/heur_${s}_rand.csv"
  done
  # Part 6: exact methods on the benchmarks. bnb on all 26; brute force and DP only on the
  # smallest ones (their memory grows with the search), the others count as timeouts.
  for f in E CLR CYC STS; do echo "-a bnb $f -t 60 -o $O/bench_bnb_$f.csv"; done
  for i in $SMALL; do echo "-a bruteforce -a dynamicprogramming $i -t 60 -o $O/bench_bfdp_$i.csv"; done
  echo "-a bnb-greedy CLR10 CYC6 CYC7 -t 60 -o $O/bench_bnbg.csv"
  # Part 6: when bnb finds its best cover vs when it has proven it
  echo "-a bnb -a bnb-greedy E STS9 STS15 STS27 STS45 -t 60 -o $O/proof_bnb.csv"
  # Part 7: heuristics on the 26 benchmarks
  for f in E CLR CYC; do
    echo "-a greedy -a local-search $f -t 60 -o $O/heur_bench_det_$f.csv"
    echo "-a greedy-random $f -r 10 -t 60 -o $O/heur_bench_grand_$f.csv"
    echo "-a sa $f -r 10 -t 60 -o $O/heur_bench_sa_$f.csv"
  done
  echo "-a greedy -a local-search STS -t 60 -o $O/heur_bench_det_STS.csv"
  echo "-a greedy-random STS -r 10 -t 60 -o $O/heur_bench_grand_STS.csv"
  # sa takes the full 60 s on the largest STS: one job per instance so they run in parallel
  echo "-a sa STS9 STS15 STS27 STS45 STS81 STS135 STS243 STS405 -r 10 -t 60 -o $O/heur_bench_sa_STS.csv"
  for i in STS729 STS1215 STS2187; do echo "-a sa $i -r 10 -t 60 -o $O/heur_bench_sa_$i.csv"; done
} | xargs -P 10 -L 1 sh -c 'python3 -m setcover bench "$@" > /dev/null' _
echo done
