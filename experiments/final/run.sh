#!/bin/sh
# Final campaign: the runs missing from experiments/m4 for the 5-minute talk (PLAN.md).
# Run from the repository root:  sh experiments/final/run.sh
# Every run has the same 60 s limit. Results reused from experiments/m4/raw:
#   exp1_m_*  (n = 12: no run comes close to the limit, so 20 s or 60 s gives the same data)
#   exp2_*    (heuristics on the 26 benchmarks, 60 s, 10 seeds for greedy-random and sa)
G=generated/final
O=experiments/final/raw
mkdir -p "$O"

# ---- instances (5 seeds per point) ----
python3 -m setcover generate -n 10 14 18 22 26 30 40 60 80 100 -m 30 -p 0.15 --count 5 -o $G/series_n
python3 -m setcover generate -n 12 -m 24 -p 0.3 0.25 0.2 0.15 0.12 0.1 0.08 --count 5 -o $G/series_d
for p in 0.03 0.05 0.08 0.12 0.2 0.3 0.5; do
  python3 -m setcover generate -n 100 -m 100 -p $p --count 5 -o $G/density100/p$p
done

SMALL="E STS9 STS15 STS27 STS45 CLR10 CYC6"
{
  # Part 3: exact methods on random instances
  for a in bruteforce dynamicprogramming bnb; do
    echo "-a $a $G/series_n -t 60 -o $O/series_n_$a.csv"
    echo "-a $a $G/series_d -t 60 -o $O/series_d_$a.csv"
  done
  for p in 0.03 0.05 0.08 0.12 0.2 0.3 0.5; do
    echo "-a bnb -a greedy $G/density100/p$p -t 60 -o $O/density100_p$p.csv"
  done
  # Part 4: heuristics on the same random instances (optimum known from the exact runs)
  for s in series_d series_n; do
    echo "-a greedy -a local-search $G/$s -t 60 -o $O/heur_${s}_det.csv"
    echo "-a greedy-random -a sa $G/$s -r 10 -t 60 -o $O/heur_${s}_rand.csv"
  done
  echo "-a greedy -a local-search generated/m4/exp1_m -t 60 -o $O/heur_series_m_det.csv"
  echo "-a greedy-random -a sa generated/m4/exp1_m -r 10 -t 60 -o $O/heur_series_m_rand.csv"
  # Part 6: exact methods on the benchmarks. bnb on all 26; brute force and DP only on the
  # smallest ones (their memory grows with the search), the others count as timeouts.
  for f in E CLR CYC STS; do echo "-a bnb $f -t 60 -o $O/bench_bnb_$f.csv"; done
  for i in $SMALL; do echo "-a bruteforce -a dynamicprogramming $i -t 60 -o $O/bench_bfdp_$i.csv"; done
  echo "-a bnb-greedy CLR10 CYC6 CYC7 -t 60 -o $O/bench_bnbg.csv"
} | xargs -P 10 -L 1 sh -c 'python3 -m setcover bench "$@" > /dev/null' _
echo done
