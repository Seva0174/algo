#!/bin/sh
# Complément du 10 décembre : lance seulement les exécutions de bnb-greedy ajoutées à
# run.sh (séries A à D et les 26 benchmarks), sans relancer le reste de la campagne.
# Mêmes réglages que run.sh. Lancer depuis la racine du dépôt :
#   sh experiments/final/run_bnbg.sh
#   python3 experiments/final/analyze.py
# Avant : brancher le chargeur (mêmes conditions que la campagne principale).
LIMIT=120
JOBS=5
G=generated/final
O=experiments/final/raw

# Ancien fichier (bnb-greedy sur CLR10, CYC6, CYC7 seulement) : remplacé par bench_bnbg_*.csv
rm -f $O/bench_bnbg.csv
# `bench` ajoute à la fin des CSV : on supprime ceux de bnb-greedy s'ils existent déjà
rm -f $O/series_*_bnb-greedy.csv $O/density100_bnbg_*.csv $O/bench_bnbg_*.csv

{
  for s in series_m series_n series_d; do
    echo "-a bnb-greedy $G/$s -t $LIMIT -o $O/${s}_bnb-greedy.csv"
  done
  for p in 0.03 0.05 0.08 0.12 0.2 0.3 0.5; do
    echo "-a bnb-greedy $G/density100/p$p -t $LIMIT -o $O/density100_bnbg_p$p.csv"
  done
  for f in E CLR CYC STS; do
    echo "-a bnb-greedy $f -t $LIMIT -o $O/bench_bnbg_$f.csv"
  done
} | xargs -P $JOBS -L 1 sh -c 'python3 -m setcover bench "$@" > /dev/null' _
echo done
