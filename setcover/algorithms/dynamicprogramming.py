"""Minimum Set Cover using Dynamic Programming
   By Jayden Tan
   This implementation uses a recursive approach with memoization to find the minimum set cover.
   The algorithm explores all possible combinations of subsets to find the optimal solution.
"""
# python3 -m setcover solve -a dynamicprogramming STS9 --show

from .base import Algorithm, register


@register
class DynamicProgrammingSetCover(Algorithm):
    name = "dynamicprogramming"     # name used to identify the algorithm in the command line interface
    exact = True                    # exact = True indicates that this algorithm finds the optimal solution.

    def solve(self, instance, ctx):
        universe = set(range(instance.n))   # all the elements that need to be covered
        subsets = instance.subsets          # the available subsets (a list of sets)

        # memo remembers the answer already computed for each situation.
        # A situation is "the set of elements covered so far". A dict key must not change,
        # so we turn the set into a sorted tuple, e.g. {3, 1, 2} -> (1, 2, 3).
        memo = {}

        def dp(covered):
            """Minimum number of subsets still needed to cover everything, given 'covered'."""
            ctx.check_time()
            if covered == universe:         # all elements are covered, no more subsets are needed.
                return 0

            key = tuple(sorted(covered))
            if key in memo:                 # already computed: reuse the answer
                return memo[key]

            best = float("inf")             # worst case: no valid cover found
            for s in subsets:
                if not s <= covered:        # s brings at least one new element
                    best = min(best, 1 + dp(covered | s))

            memo[key] = best                # remember the answer for next time
            return best

        optimum = dp(set())                 # start with nothing covered
        if optimum == float("inf"):
            raise ValueError("No valid cover exists for the given instance.")

        # rebuild the solution: at each step, pick a subset that keeps us on an optimal path
        selected, covered = [], set()
        while covered != universe:
            for j, s in enumerate(subsets):
                if not s <= covered and 1 + dp(covered | s) == dp(covered):
                    selected.append(j)
                    covered = covered | s
                    break

        ctx.stats["dp_states"] = len(memo)
        ctx.stats["optimal_size"] = optimum
        return selected
