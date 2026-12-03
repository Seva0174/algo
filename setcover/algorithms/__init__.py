"""Tous les algorithmes disponibles.

Chaque nouveau module d'algorithme doit être importé ici pour que son
``@register`` soit exécuté.
"""

from .base import (REGISTRY, Algorithm, RunContext, TimeLimitExceeded,
                    available, get_algorithm, register)
from . import example  # enregistre "example"
from . import bruteforce  # enregistre "bruteforce"
from . import greedy  # enregistre "greedy"
from . import simulated_annealing  # enregistre "sa"
from . import greedy_random  # enregistre "greedy-random"
from . import branch_and_bound  # enregistre "bnb" et "bnb-basic"
from . import dynamicprogramming  # enregistre "dynamicprogramming"
from . import dynamicprogramming_V1  # enregistre "dynamicprogramming_v1"
from . import local_search  # enregistre "local-search"

__all__ = ["Algorithm", "RunContext", "TimeLimitExceeded", "register",
           "get_algorithm", "available", "REGISTRY"]
