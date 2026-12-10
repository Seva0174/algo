"""Réglage du glouton aléatoire (alpha et nombre d'essais) sur les instances aléatoires.

Les paramètres sont choisis sur les séries A, B et C (instances aléatoires, optimum
prouvé par le Branch & Bound), et PAS sur les benchmarks : on ne règle pas une méthode
sur les instances qui servent ensuite à la comparer aux autres.

Lancer depuis la racine du dépôt, après experiments/final/run.sh :
    python3 experiments/final/tune_greedy_random.py
Écrit le tableau dans experiments/final/tuning_greedy_random.md.

Seule la QUALITÉ (taille de la couverture) est comparée ici : elle ne dépend pas de la
machine. Le temps d'une exécution est à peu près proportionnel au nombre d'essais.
"""

import csv
import glob
import os
import statistics
import sys

sys.path.insert(0, os.getcwd())
from setcover.algorithms import RunContext                    # noqa: E402
from setcover.algorithms.greedy_random import GreedyRandom    # noqa: E402
from setcover.io import read_instance                          # noqa: E402

ALPHAS = [0.1, 0.2, 0.3]
ESSAIS = [1, 10, 100]
GRAINES = range(10)                     # 10 graines par instance, comme dans la campagne
SERIES = {"A": "series_m", "B": "series_n", "C": "series_d"}

# 1. Optimum de chaque instance : la taille trouvée par le Branch & Bound (statut ok).
optimum = {}
for chemin in glob.glob("experiments/final/raw/series_*_bnb.csv"):
    with open(chemin) as f:
        for ligne in csv.DictReader(f):
            if ligne["status"] == "ok":
                optimum[ligne["instance"]] = int(ligne["cost"])

# 2. Pour chaque réglage, écart moyen à l'optimum sur chaque série.
resultats = []
for alpha in ALPHAS:
    for essais in ESSAIS:
        ligne = [f"{alpha:g}", str(essais)]
        tous = []
        for serie, dossier in SERIES.items():
            ecarts = []
            for fichier in sorted(glob.glob(f"generated/final/{dossier}/*.txt")):
                instance = read_instance(fichier)
                opt = optimum[instance.name]
                for graine in GRAINES:
                    algo = GreedyRandom()
                    algo.alpha = alpha
                    algo.nb_essais = essais
                    taille = len(algo.solve(instance, RunContext(seed=graine)))
                    ecarts.append((taille - opt) / opt * 100)
            tous += ecarts
            a_opt = sum(1 for e in ecarts if e == 0) / len(ecarts) * 100
            ligne.append(f"{statistics.mean(ecarts):.1f} % ({a_opt:.0f} %)")
        ligne.append(f"{statistics.mean(tous):.1f} %")
        resultats.append(ligne)
        print(" | ".join(ligne))

# 3. Tableau Markdown.
entete = ["alpha", "essais", "série A", "série B", "série C", "moyenne"]
texte = ["# Réglage du glouton aléatoire sur les séries A, B et C", "",
         "Écart moyen à l'optimum prouvé (entre parenthèses : part des exécutions à "
         "l'optimum), 10 graines par instance.", "",
         "| " + " | ".join(entete) + " |", "|" + "---|" * len(entete)]
for ligne in resultats:
    texte.append("| " + " | ".join(ligne) + " |")
with open("experiments/final/tuning_greedy_random.md", "w") as f:
    f.write("\n".join(texte) + "\n")
