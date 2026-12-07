"""Branch & Bound exact pour le Set Cover (unicost) — version simple.
   Par Jughurta Mehenni.

Principe : comme la force brute, on explore un arbre de recherche, mais on
coupe (« élague ») les branches dont on peut PROUVER qu'elles ne feront pas
mieux que la meilleure solution déjà trouvée. Trois idées :

1. Brancher
   Un nœud = la liste ``choisis`` des sous-ensembles déjà pris.
   On prend un élément e non couvert. Toute couverture contient forcément un
   sous-ensemble qui contient e, donc on essaie chacun d'eux : un fils par
   sous-ensemble j de ``instance.covering[e]``.
   On choisit l'élément qui a le moins de candidats (moins de fils), et on
   essaie d'abord les candidats qui couvrent le plus de nouveaux éléments
   (on trouve vite une bonne solution, ce qui permet de couper plus tôt).

2. Borner
   Il reste ``restants`` éléments non couverts et un sous-ensemble en couvre
   au plus ``gain_max`` de nouveaux, donc il faut ENCORE au moins
   ceil(restants / gain_max) sous-ensembles. Si
       len(choisis) + ceil(restants / gain_max) >= len(meilleure),
   aucune solution de cette branche ne battra ``meilleure`` : on coupe.

3. Interdire
   Après avoir exploré le fils « on prend j », on interdit j dans les fils
   suivants : sans cela, la même solution serait explorée plusieurs fois
   (par exemple {A, B} une fois par A puis une fois par B).

Départ : ``meilleure`` = tous les sous-ensembles (toujours une couverture).
Variante ``bnb-greedy`` (en bas du fichier) : même algorithme, même borne,
mais on part de la solution du glouton, ce qui permet de couper plus tôt.
L'algorithme est EXACT : si l'exploration se termine, ``meilleure`` est
optimale. En cas de limite de temps, le runner renvoie la meilleure solution
trouvée (statut ``timeout``, optimalité non prouvée).

Complexité : exponentielle dans le pire cas ; chaque nœud coûte O(nnz)
(calcul des gains). L'élagage réduit fortement l'arbre en pratique.

Lancer :
    python3 -m setcover solve -a bnb E.1 --show
    python3 -m setcover solve -a bnb-greedy E.1 --show
"""

import sys

from .base import Algorithm, register
from .greedy import Greedy


@register
class BranchAndBound(Algorithm):
    name = "bnb"
    exact = True

    def solve(self, instance, ctx):
        if not instance.is_feasible():
            raise ValueError("instance infaisable : éléments impossibles à couvrir")
        self.instance = instance
        self.ctx = ctx
        self.univers = set(range(instance.n))
        self.meilleure = self.solution_initiale(instance, ctx)
        ctx.improve(self.meilleure)                  # renvoyée si le temps est écoulé
        ctx.stats["t_meilleure"] = round(ctx.elapsed(), 4)   # quand la meilleure a été trouvée
        self.interdit = set()                        # sous-ensembles déjà essayés par un frère
        self.noeuds = 0

        # profondeur de l'arbre < len(meilleure) : on relève la limite de Python
        sys.setrecursionlimit(max(sys.getrecursionlimit(), instance.m + 200))

        try:
            self.explorer([], set())
        finally:
            ctx.stats["noeuds"] = self.noeuds        # écrit aussi en cas de timeout
        return self.meilleure

    def solution_initiale(self, instance, ctx):
        """Première couverture connue : tout prendre couvre toujours tout."""
        return list(range(instance.m))

    def explorer(self, choisis, couverts):
        """choisis = sous-ensembles pris ; couverts = éléments qu'ils couvrent."""
        self.ctx.check_time()
        self.noeuds += 1

        # 1. Feuille : tout est couvert -> nouvelle meilleure solution ?
        if couverts == self.univers:
            if len(choisis) < len(self.meilleure):
                self.meilleure = list(choisis)
                self.ctx.improve(self.meilleure)
                self.ctx.stats["t_meilleure"] = round(self.ctx.elapsed(), 4)
            return

        # 2. Borne : il faut encore au moins ceil(restants / gain_max) sous-ensembles
        restants = self.instance.n - len(couverts)
        gain_max = 0
        for j in range(self.instance.m):
            if j not in self.interdit:
                gain_max = max(gain_max, len(self.instance.subsets[j] - couverts))
        if gain_max == 0:
            return                                   # le reste ne peut plus être couvert
        borne = (restants + gain_max - 1) // gain_max   # division arrondie au-dessus
        if len(choisis) + borne >= len(self.meilleure):
            return                                   # élagage

        # 3. Branchement sur l'élément non couvert qui a le MOINS de candidats
        #    (moins de fils ; un seul candidat = choix forcé)
        e = min(self.univers - couverts, key=self.nb_candidats)
        candidats = [j for j in self.instance.covering[e] if j not in self.interdit]
        # on essaie d'abord ceux qui couvrent le plus de nouveaux éléments :
        # on trouve vite une bonne solution, donc on coupe plus ensuite
        candidats.sort(key=lambda j: len(self.instance.subsets[j] - couverts), reverse=True)

        essayes = []
        for j in candidats:
            choisis.append(j)
            self.explorer(choisis, couverts | self.instance.subsets[j])
            choisis.pop()
            self.interdit.add(j)                     # les frères suivants ne prennent plus j
            essayes.append(j)
        for j in essayes:                            # on rend l'état du parent
            self.interdit.discard(j)

    def nb_candidats(self, e):
        """Nombre de sous-ensembles non interdits qui contiennent l'élément e."""
        compte = 0
        for j in self.instance.covering[e]:
            if j not in self.interdit:
                compte += 1
        return compte


@register
class BranchAndBoundGreedy(BranchAndBound):
    """Même Branch & Bound, même borne ; seule la solution de départ change.

    On part de la couverture du glouton au lieu de « tous les sous-ensembles ».
    Elle n'est pas forcément optimale, mais elle est valide et déjà petite :
    la règle d'élagage coupe donc plus tôt, et en cas de limite de temps le
    résultat n'est jamais pire que celui du glouton. L'algorithme reste exact.
    """
    name = "bnb-greedy"

    def solution_initiale(self, instance, ctx):
        return Greedy().solve(instance, ctx)
