"""Vérification croisée de tous les algorithmes. Lancer depuis la racine du dépôt :

    python3 -m unittest discover -s tests -p test_exact.py -v

Ce qu'on vérifie :
  1. les algorithmes EXACTS trouvent tous le même coût, égal à l'optimum ;
  2. les HEURISTIQUES ne trouvent jamais un coût plus petit que l'optimum
     (sinon l'optimum ou la solution serait faux) ;
  3. chaque solution est valide (statut "ok" : le runner a vérifié la couverture).

On compare le COÛT (nombre de sous-ensembles), pas la liste des sous-ensembles :
une instance peut avoir plusieurs solutions optimales différentes.

L'optimum de référence est calculé par brute_force_optimum (test_base.py),
une énumération écrite indépendamment des algorithmes testés.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from setcover import generate, get_algorithm, run
from setcover import benchmarks
from test_base import brute_force_optimum

EXACTS = ["bruteforce", "dynamicprogramming", "bnb", "bnb-greedy"]
HEURISTIQUES = ["greedy", "greedy-random", "sa", "local-search"]

# (n, m, densité) : petites tailles, car la force brute est en 2^m et la DP en 2^n
TAILLES = [(8, 8, 0.3), (10, 10, 0.25), (12, 10, 0.2)]
NB_GRAINES = 10


def petites_instances():
    """Renvoie la liste des instances aléatoires utilisées par les tests."""
    instances = []
    for n, m, densite in TAILLES:
        for graine in range(NB_GRAINES):
            instances.append(generate(n, m, densite, seed=graine))
    return instances


class TestExactsMemeOptimum(unittest.TestCase):
    def test_instances_aleatoires(self):
        for inst in petites_instances():
            optimum = brute_force_optimum(inst)
            for nom in EXACTS:
                res = run(get_algorithm(nom), inst)
                self.assertEqual(res["status"], "ok", f"{nom} {inst.name}")
                self.assertEqual(res["cost"], optimum, f"{nom} {inst.name}")

    def test_benchmarks_optimum_connu(self):
        # the 2 smallest benchmarks with a proven optimum: even brute force finishes
        for nom_benchmark in ["STS9", "STS15"]:   
            b = benchmarks.find(nom_benchmark)
            inst = b.load()
            for nom in EXACTS:
                res = run(get_algorithm(nom), inst, time_limit=60)
                self.assertEqual(res["status"], "ok", f"{nom} {nom_benchmark}")
                self.assertEqual(res["cost"], b.known, f"{nom} {nom_benchmark}")


class TestHeuristiquesJamaisSousOptimum(unittest.TestCase):
    def test_instances_aleatoires(self):
        for inst in petites_instances():
            optimum = brute_force_optimum(inst)
            for nom in HEURISTIQUES:
                res = run(get_algorithm(nom), inst, seed=0)
                self.assertEqual(res["status"], "ok", f"{nom} {inst.name}")
                self.assertGreaterEqual(res["cost"], optimum, f"{nom} {inst.name}")

    def test_benchmarks_optimum_connu(self):
        # the 2 smallest benchmarks with a proven optimum: even brute force finishes
        for nom_benchmark in ["STS9", "STS15"]:
            b = benchmarks.find(nom_benchmark)
            inst = b.load()
            for nom in HEURISTIQUES:
                res = run(get_algorithm(nom), inst, seed=0, time_limit=60)
                self.assertEqual(res["status"], "ok", f"{nom} {nom_benchmark}")
                self.assertGreaterEqual(res["cost"], b.known, f"{nom} {nom_benchmark}")


if __name__ == "__main__":
    unittest.main()
