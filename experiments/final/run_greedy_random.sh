#!/bin/sh
# Complément du 10 décembre : relance seulement le glouton aléatoire, avec ses nouveaux
# paramètres (alpha = 0,2 et 10 essais, choisis par tune_greedy_random.py sur les séries
# aléatoires). Mêmes réglages que run.sh. Lancer depuis la racine du dépôt :
#   sh experiments/final/run_greedy_random.sh
#   python3 experiments/final/analyze.py
# Avant : brancher le chargeur (mêmes conditions que la campagne principale).
# Les anciens résultats (alpha = 0,3, 1 essai) sont dans raw_old_greedy_random_alpha0.3/.
LIMIT=120
JOBS=5
G=generated/final
O=experiments/final/raw

# `bench` ajoute à la fin des CSV : on supprime ceux du glouton aléatoire s'ils existent
rm -f $O/heur_series_*_grand.csv $O/heur_bench_grand_*.csv

{
  for s in series_m series_d series_n; do
    echo "-a greedy-random $G/$s -r 10 -t $LIMIT -o $O/heur_${s}_grand.csv"
  done
  for f in E CLR CYC STS; do
    echo "-a greedy-random $f -r 10 -t $LIMIT -o $O/heur_bench_grand_$f.csv"
  done
} | xargs -P $JOBS -L 1 sh -c 'python3 -m setcover bench "$@" > /dev/null' _
echo done
