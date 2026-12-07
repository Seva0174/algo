"""Tests du Branch & Bound. Lancer depuis la racine du dépôt :

    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from setcover import Instance, generate, get_algorithm, run
from setcover import benchmarks
from test_base import SMALL, brute_force_optimum

VARIANTES = ["bnb", "bnb-greedy"]


class TestBranchAndBound(unittest.TestCase):
    def test_small(self):
        for nom in VARIANTES:
            res = run(get_algorithm(nom), SMALL)
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["cost"], 2)

    def test_beats_greedy(self):
        # Le glouton prend S0 puis S1 et S2 (coût 3) ; l'optimum est S1 + S2.
        inst = Instance(6, [{0, 1, 2, 3}, {0, 1, 4}, {2, 3, 5}])
        for nom in VARIANTES:
            res = run(get_algorithm(nom), inst)
            self.assertEqual(res["cost"], 2)

    def test_local_optimum_example(self):
        # Exemple où la recherche locale reste bloquée à 3 (doc/LocalSearch.md).
        inst = Instance(7, [{0, 1, 3, 6}, {3, 6}, {0, 1, 2, 5}, {3, 4}, {2, 3, 4, 6}])
        for nom in VARIANTES:
            res = run(get_algorithm(nom), inst)
            self.assertEqual(res["cost"], 2)

    def test_equals_brute_force_on_random(self):
        # même optimum que l'énumération sur des instances aléatoires variées
        for seed in range(30):
            for n, m, p in [(12, 10, 0.25), (15, 14, 0.2), (10, 16, 0.3)]:
                inst = generate(n, m, p, seed=seed)
                opt = brute_force_optimum(inst)
                for nom in VARIANTES:
                    res = run(get_algorithm(nom), inst)
                    self.assertEqual(res["status"], "ok")
                    self.assertEqual(res["cost"], opt, f"{nom} {inst.name}")

    def test_proves_optimum_on_benchmarks(self):
        for name in ["STS9", "STS15", "STS27", "E.1"]:
            b = benchmarks.find(name)
            for nom in VARIANTES:
                res = run(get_algorithm(nom), b.load(), time_limit=60)
                self.assertEqual(res["status"], "ok", f"{nom} {name}")
                self.assertEqual(res["cost"], b.known, f"{nom} {name}")

    def test_timeout_returns_incumbent(self):
        b = benchmarks.find("CLR10")
        for nom in VARIANTES:
            res = run(get_algorithm(nom), b.load(), time_limit=0.5)
            self.assertEqual(res["status"], "timeout")
            self.assertTrue(res["feasible"])            # meilleure solution trouvée
            self.assertIn("noeuds", res["stats"])

    def test_infeasible_instance(self):
        for nom in VARIANTES:
            res = run(get_algorithm(nom), Instance(3, [{0}, {1}]))
            self.assertEqual(res["status"], "error")


if __name__ == "__main__":
    unittest.main()
