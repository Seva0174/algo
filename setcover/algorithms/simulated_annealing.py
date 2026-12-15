"""Simulated annealing for the unicost Set Cover Problem.

Starts from the greedy cover (redundant subsets removed), then repeats random moves
(remove 55%, add 30%, swap 15%), each followed by a greedy repair and the removal of
redundant subsets. A larger cover is accepted with probability exp(-delta / T); the
temperature T starts at max(1, |greedy| / 2), is multiplied by 0.995 at each iteration
and the run stops when T < 0.05. The best cover seen during the run is returned.
See doc/SimulatedAnnealing.md and section "Simulated annealing" of the report.
"""

import math

from .base import Algorithm, register


@register
class SimulatedAnnealing(Algorithm):
    name = "sa"
    exact = False

    def solve(self, instance, ctx):
        if not instance.is_feasible():
            raise ValueError("infeasible instance: some elements cannot be covered")

        # Initial solution: greedy cover (largest number of uncovered elements,
        # ties: smallest index), then removal of the subsets that became redundant.
        gains = [len(s) for s in instance.subsets]
        covered = [False] * instance.n
        uncovered = instance.n
        selected = set()

        while uncovered:
            ctx.check_time()
            best = max(range(instance.m), key=lambda j: (gains[j], -j))
            if gains[best] <= 0:
                break
            selected.add(best)
            for e in instance.subsets[best]:
                if not covered[e]:
                    covered[e] = True
                    uncovered -= 1
                    for j in instance.covering[e]:
                        gains[j] -= 1

        selected = self._remove_redundant(instance, selected)
        self._record_if_feasible(instance, selected, ctx)

        # A single subset is already optimal: nothing to improve.
        if len(selected) == 1:
            ctx.stats.update({"iterations": 0, "accepted": 0, "initial_cost": 1,
                              "final_cost": 1})
            return sorted(selected)

        # Cooling schedule (see the parameter table of the report).
        temperature = max(1.0, len(selected) * 0.5)
        final_temperature = 0.05
        cooling = 0.995
        iterations = 0
        accepted = 0
        current = set(selected)
        current_cost = len(current)

        while temperature > final_temperature:
            ctx.check_time()
            iterations += 1

            candidate = set(current)
            move = ctx.rng.random()

            if move < 0.55:
                # Remove a chosen subset (the repair below fixes the cover if needed).
                removable = list(candidate)
                if not removable:
                    continue
                candidate.remove(ctx.rng.choice(removable))
            elif move < 0.85:
                # Add a subset that is not chosen yet.
                absent = [j for j in range(instance.m) if j not in candidate]
                if absent:
                    candidate.add(ctx.rng.choice(absent))
            else:
                # Swap: remove a chosen subset, then add one that is not chosen.
                if candidate:
                    candidate.remove(ctx.rng.choice(list(candidate)))
                absent = [j for j in range(instance.m) if j not in candidate]
                if absent:
                    candidate.add(ctx.rng.choice(absent))

            # Make the candidate a cover again, then drop the useless subsets.
            candidate = self._repair(instance, candidate, ctx)
            candidate = self._remove_redundant(instance, candidate)

            candidate_cost = len(candidate)
            # Metropolis rule: a cover that is not larger is always accepted,
            # a larger one with probability exp(-delta / temperature).
            delta = candidate_cost - current_cost
            if delta <= 0 or ctx.rng.random() < self._acceptance(delta, temperature):
                current = candidate
                current_cost = candidate_cost
                accepted += 1

            # Keep track of the best cover found so far.
            if current_cost < len(ctx.best) if ctx.best is not None else True:
                self._record_if_feasible(instance, current, ctx)

            temperature *= cooling

        # Return the BEST cover seen during the run (stored with ctx.improve),
        # not the current one: at the end of the cooling, the current cover can be
        # worse than a cover found earlier.
        best = ctx.best
        ctx.stats.update({"iterations": iterations, "accepted": accepted,
                          "initial_cost": len(selected), "final_cost": len(current),
                          "best_cost": len(best)})
        return sorted(best)

    @staticmethod
    def _repair(instance, selected, ctx):
        """For each uncovered element, add the subset that contains it and covers the
        most uncovered elements. Modifies and returns `selected`."""
        count = [0] * instance.n
        for j in selected:
            for e in instance.subsets[j]:
                count[e] += 1

        missing = [e for e in range(instance.n) if count[e] == 0]
        for e in missing:
            ctx.check_time()
            choices = instance.covering[e]
            if not choices:
                raise ValueError("infeasible instance: an element cannot be covered")
            j = max(choices, key=lambda k: sum(1 for x in instance.subsets[k] if count[x] == 0))
            if j not in selected:
                selected.add(j)
                for x in instance.subsets[j]:
                    count[x] += 1
        return selected

    @staticmethod
    def _remove_redundant(instance, selected):
        """Remove, one at a time and by increasing index, the subsets whose elements
        are all covered at least twice, until none is left."""
        result = set(selected)
        while True:
            count = [0] * instance.n
            for j in result:
                for e in instance.subsets[j]:
                    count[e] += 1

            redundant = None
            for j in sorted(result):
                if all(count[e] >= 2 for e in instance.subsets[j]):
                    redundant = j
                    break
            if redundant is None:
                return result
            result.remove(redundant)

    @staticmethod
    def _acceptance(delta, temperature):
        """Probability of accepting a cover that is `delta` subsets larger."""
        if delta <= 0:
            return 1.0
        if temperature <= 0:
            return 0.0
        # We minimize: the energy is the cost, so a larger cover is less likely.
        try:
            return math.exp(-delta / temperature)
        except OverflowError:
            return 0.0

    @staticmethod
    def _record_if_feasible(instance, selected, ctx):
        """Give the cover to the runner (ctx.improve) if every element is covered."""
        count = [0] * instance.n
        for j in selected:
            for e in instance.subsets[j]:
                count[e] += 1
        if all(v > 0 for v in count):
            ctx.improve(sorted(selected))
