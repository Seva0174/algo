"""Branch & Bound exact pour le Set Cover (unicost).
   Par Jughurta Mehenni.

Principe : on explore un arbre de recherche (comme la force brute), mais on
coupe (« élague ») toute branche dont on peut PROUVER qu'elle ne fera pas mieux
que la meilleure solution déjà trouvée.

1. Borne supérieure initiale (UB)
   On part de la solution du glouton, débarrassée de ses sous-ensembles
   redondants. ``meilleure`` contient toujours la meilleure couverture connue.

2. Branchement (sur un élément)
   Dans un nœud, ``choisis`` est la liste des sous-ensembles déjà pris.
   On prend l'élément non couvert e qui a le MOINS de sous-ensembles
   candidats. Toute couverture doit contenir un sous-ensemble qui contient e,
   donc on crée un fils par candidat j (« on ajoute j »).
   Pour ne pas explorer deux fois la même solution, après avoir exploré le
   fils j on INTERDIT j dans les fils suivants (j a déjà été essayé).
   Les candidats sont essayés du plus grand gain au plus petit, pour trouver
   vite de bonnes solutions.

3. Borne inférieure (LB) et élagage
   LB = nombre minimal de sous-ensembles qu'il faut ENCORE ajouter.
   Si  len(choisis) + LB >= len(meilleure), la branche est coupée.
   Deux bornes, on garde la plus grande :
     a) borne des gains : on trie les gains (nombre d'éléments non couverts
        de chaque sous-ensemble autorisé) par ordre décroissant ; il faut au
        moins autant de sous-ensembles que de plus grands gains nécessaires
        pour atteindre le nombre d'éléments non couverts ;
     b) borne des éléments disjoints : si des éléments non couverts n'ont
        aucun candidat en commun, chacun demande un sous-ensemble différent.
        On en construit un ensemble de façon gloutonne.

Variante « bnb-basic » : même arbre, mais seulement la borne simple
ceil(non couverts / plus grand gain). Elle sert à mesurer l'effet des bornes.

L'algorithme est EXACT : si l'exploration se termine, ``meilleure`` est
optimale (stat ``optimal_prouve = 1``). En cas de limite de temps, le runner
renvoie la meilleure solution trouvée (statut ``timeout``).

Complexité : exponentielle dans le pire cas (arbre de taille O(f^k), f =
nombre de candidats d'un élément, k = profondeur), chaque nœud coûtant
O(nnz + m log m). En pratique l'élagage réduit fortement l'arbre.

Lancer :
    python3 -m setcover solve -a bnb E.1 --show
"""

import sys

from .base import Algorithm, register
from .greedy import Greedy


@register
class BranchAndBound(Algorithm):
    name = "bnb"
    exact = True
    borne_forte = True          # False dans la variante "bnb-basic"

    def solve(self, instance, ctx):
        if not instance.is_feasible():
            raise ValueError("instance infaisable : éléments impossibles à couvrir")
        self.instance = instance
        self.ctx = ctx

        # ---------- 1. borne supérieure initiale : glouton sans redondance ----------
        self.meilleure = solution_initiale(instance, ctx)
        ctx.improve(self.meilleure)
        ctx.stats["cout_initial"] = len(self.meilleure)

        # ---------- état du nœud courant (mis à jour en ajoutant / retirant) ----------
        # nb_couvert[e] = nombre de sous-ensembles choisis qui contiennent e
        self.nb_couvert = [0] * instance.n
        self.nb_non_couverts = instance.n
        # gain[j] = nombre d'éléments NON couverts dans le sous-ensemble j
        self.gain = [len(s) for s in instance.subsets]
        # interdit[j] = True si j a déjà été essayé par un frère (voir 2.)
        self.interdit = [False] * instance.m
        self.choisis = []
        self.noeuds = 0
        self.elagages = 0

        # La profondeur de l'arbre est < len(meilleure) (voir explorer).
        sys.setrecursionlimit(max(sys.getrecursionlimit(), len(self.meilleure) + 200))

        try:
            self.explorer()
        finally:
            # écrit aussi en cas de limite de temps (TimeLimitExceeded)
            ctx.stats["noeuds"] = self.noeuds
            ctx.stats["elagages"] = self.elagages
        ctx.stats["optimal_prouve"] = 1     # seulement si l'exploration est allée au bout
        return self.meilleure

    # ------------------------------------------------------------------ #
    # Ajout / retrait d'un sous-ensemble (mise à jour incrémentale)
    # ------------------------------------------------------------------ #
    def ajouter(self, j):
        self.choisis.append(j)
        for e in self.instance.subsets[j]:
            self.nb_couvert[e] += 1
            if self.nb_couvert[e] == 1:          # e vient d'être couvert
                self.nb_non_couverts -= 1
                for k in self.instance.covering[e]:
                    self.gain[k] -= 1

    def retirer(self, j):
        self.choisis.pop()
        for e in self.instance.subsets[j]:
            self.nb_couvert[e] -= 1
            if self.nb_couvert[e] == 0:          # e redevient non couvert
                self.nb_non_couverts += 1
                for k in self.instance.covering[e]:
                    self.gain[k] += 1

    # ------------------------------------------------------------------ #
    # Exploration récursive de l'arbre
    # ------------------------------------------------------------------ #
    def explorer(self):
        self.ctx.check_time()
        self.noeuds += 1

        # feuille : tout est couvert -> nouvelle meilleure solution ?
        if self.nb_non_couverts == 0:
            if len(self.choisis) < len(self.meilleure):
                self.meilleure = list(self.choisis)
                self.ctx.improve(self.meilleure)
            return

        # éléments non couverts et leurs candidats (sous-ensembles non interdits)
        elements = self.candidats_par_element()

        # élagage par la borne inférieure
        if len(self.choisis) + self.borne_inf(elements) >= len(self.meilleure):
            self.elagages += 1
            return

        # branchement sur l'élément qui a le moins de candidats
        e, candidats = min(elements, key=lambda paire: len(paire[1]))
        candidats.sort(key=lambda j: -self.gain[j])

        essayes = []
        for j in candidats:
            # Il faut au moins 1 sous-ensemble de plus : inutile de continuer
            # si cela ne peut plus battre la meilleure solution (qui a pu changer).
            if len(self.choisis) + 1 >= len(self.meilleure):
                break
            self.ajouter(j)
            self.explorer()
            self.retirer(j)
            self.interdit[j] = True              # les frères suivants n'utilisent plus j
            essayes.append(j)

        for j in essayes:                        # on rend l'état du nœud parent
            self.interdit[j] = False

    def candidats_par_element(self):
        """Liste des (e, candidats de e) pour chaque élément e non couvert."""
        elements = []
        for e in range(self.instance.n):
            if self.nb_couvert[e] == 0:
                candidats = [j for j in self.instance.covering[e] if not self.interdit[j]]
                elements.append((e, candidats))
        return elements

    # ------------------------------------------------------------------ #
    # Bornes inférieures
    # ------------------------------------------------------------------ #
    def borne_inf(self, elements):
        """Nombre minimal de sous-ensembles à ajouter pour tout couvrir.

        Renvoie l'infini si un élément n'a plus aucun candidat (branche morte).
        """
        for e, candidats in elements:
            if not candidats:
                return float("inf")

        gains = [self.gain[j] for j in range(self.instance.m)
                 if not self.interdit[j] and self.gain[j] > 0]
        if not self.borne_forte:
            # ceil(non couverts / plus grand gain), en entiers
            return -(-self.nb_non_couverts // max(gains))
        return max(self.borne_gains(gains), self.borne_disjoints(elements))

    def borne_gains(self, gains):
        """Combien de plus grands gains faut-il additionner pour couvrir le reste ?"""
        gains.sort(reverse=True)
        total = 0
        for k, g in enumerate(gains):
            total += g
            if total >= self.nb_non_couverts:
                return k + 1
        return float("inf")                      # même tous ensemble ne suffisent pas

    def borne_disjoints(self, elements):
        """Nombre d'éléments non couverts deux à deux sans candidat commun."""
        utilise = set()                          # candidats des éléments déjà retenus
        compte = 0
        # les éléments avec peu de candidats en premier : ils « bloquent » moins
        for e, candidats in sorted(elements, key=lambda paire: len(paire[1])):
            if utilise.isdisjoint(candidats):
                compte += 1
                utilise.update(candidats)
        return compte


@register
class BranchAndBoundBasic(BranchAndBound):
    """Même B&B, avec seulement la borne simple ceil(non couverts / gain max)."""
    name = "bnb-basic"
    borne_forte = False


def solution_initiale(instance, ctx):
    """Glouton, puis retrait des sous-ensembles devenus redondants."""
    selection = Greedy().solve(instance, ctx)
    ctx.stats.pop("iterations", None)            # compteur du glouton, pas du B&B

    nb_couvert = [0] * instance.n
    for j in selection:
        for e in instance.subsets[j]:
            nb_couvert[e] += 1
    # on parcourt à l'envers : les derniers choix du glouton sont souvent les moins utiles
    resultat = list(selection)
    for j in reversed(selection):
        if all(nb_couvert[e] >= 2 for e in instance.subsets[j]):
            resultat.remove(j)
            for e in instance.subsets[j]:
                nb_couvert[e] -= 1
    return resultat
