#!/bin/sh
# M4 campaign: experiments 1, 2, 4 and 5. Run from the repository root:
#   sh experiments/m4/run.sh
# Each line of JOBS is one independent `bench` run; they are run 10 at a time.
set -e
G=generated/m4
O=experiments/m4/raw
mkdir -p "$O"

# ---- instances (OR-Library format, 5 seeds per point) ----
python3 -m setcover generate -n 12 -m 10 20 30 40 60 80 120 160 200 -p 0.15 --count 5 -o $G/exp1_m
python3 -m setcover generate -n 10 14 18 22 26 30 40 60 80 100 -m 30 -p 0.15 --count 5 -o $G/exp1_n
for k in 50 100 150 200 300 400; do python3 -m setcover generate -n $k -m $k -p 0.05 --count 5 -o $G/exp1_bnb; done
python3 -m setcover generate -n 100 -m 100 -p 0.03 0.05 0.08 0.12 0.2 0.3 0.5 --count 5 -o $G/exp4

EXACT="bruteforce dynamicprogramming bnb bnb-greedy"
{
  # Exp 1: scaling of the exact methods (20 s limit)
  for a in $EXACT; do echo "-a $a $G/exp1_m -t 20 -o $O/exp1_m_$a.csv"; done
  for a in $EXACT; do echo "-a $a $G/exp1_n -t 20 -o $O/exp1_n_$a.csv"; done
  for a in bnb bnb-greedy; do echo "-a $a $G/exp1_bnb -t 30 -o $O/exp1_bnb_$a.csv"; done
  # Exp 2: heuristics on the 26 USCP benchmarks (60 s limit)
  for f in E CLR CYC STS; do
    echo "-a greedy -a local-search $f -t 60 -o $O/exp2_det_$f.csv"
    echo "-a greedy-random $f -r 10 -t 60 -o $O/exp2_grand_$f.csv"
    echo "-a sa $f -r 10 -t 60 -o $O/exp2_sa_$f.csv"
  done
  # Exp 4: effect of density (30 s limit)
  echo "-a bnb -a bnb-greedy -a greedy $G/exp4 -t 30 -o $O/exp4.csv"
  # Exp 5: time to find the best cover vs time to prove it (60 s limit)
  echo "-a bnb -a bnb-greedy E STS9 STS15 STS27 STS45 -t 60 -o $O/exp5.csv"
} | xargs -P 10 -L 1 sh -c 'python3 -m setcover bench "$@" > /dev/null' _
echo done
# Note: on 7 Dec the sa runs on STS729, STS1215 and STS2187 (60 s each, 10 seeds) were
# split into three parallel jobs to save time:
#   python3 -m setcover bench -a sa STS729 -r 10 -t 60 -o experiments/m4/raw/exp2_sa_STS729.csv
#   (same for STS1215 and STS2187)
