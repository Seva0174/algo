"""Local search (hill climbing) for the Set Cover problem.

Idea:
  * Start from the greedy solution.
  * Neighborhood: remove one selected subset, then repair the solution
    with greedy (add the subset that covers the most uncovered elements,
    until every element is covered).
  * Best improvement: check all neighbors and move to the smallest one,
    only if it is strictly smaller than the current solution.
  * Stop when no neighbor is better (local optimum).

Not an exact algorithm: it can stop at a local optimum.
Deterministic: no randomness, ties are broken by the smallest index.

Run (from the project root, the folder that contains setcover/):
    python -m setcover solve -a local-search E.1 --show
"""

from __future__ import annotations

from ..instance import Instance
from .base import Algorithm, RunContext, register


def _greedy_repair(
    instance: Instance,
    selected: set[int],
    ctx: RunContext,
) -> set[int] | None:
    """Start from the selected subsets and cover all elements with greedy."""

    selected = set(selected)
    covered: set[int] = set()

    # Collect the elements already covered by the selected subsets
    for j in selected:
        covered.update(instance.subsets[j])

    # Add subsets until every element is covered
    while len(covered) < instance.n:
        ctx.check_time()

        best_j = None
        best_gain = 0

        for j, subset in enumerate(instance.subsets):
            ctx.check_time()

            if j in selected:
                continue

            # Number of new elements this subset would cover
            gain = len(subset - covered)

            # Strict ">": in case of a tie, keep the smallest index
            if gain > best_gain:
                best_gain = gain
                best_j = j

        # No subset can cover a new element
        if best_j is None:
            return None

        selected.add(best_j)
        covered.update(instance.subsets[best_j])

    return selected


@register
class HillClimbing(Algorithm):
    name = "local-search"
    exact = False

    def solve(self, instance: Instance, ctx: RunContext) -> list[int]:
        # Some elements cannot be covered at all
        if not instance.is_feasible():
            return []

        # Initial solution: greedy
        current = _greedy_repair(instance, set(), ctx)
        if current is None:
            return []

        # Record it, so a valid solution is returned even on time limit
        ctx.improve(sorted(current))

        ctx.stats["initial_cost"] = len(current)
        ctx.stats["neighbors_checked"] = 0
        ctx.stats["improvements"] = 0

        while True:
            ctx.check_time()

            best_neighbor = None

            # Remove each selected subset in turn to build the neighbors
            for removed in sorted(current):
                ctx.check_time()
                ctx.stats["neighbors_checked"] += 1

                trial_start = current - {removed}
                neighbor = _greedy_repair(instance, trial_start, ctx)

                if neighbor is None:
                    continue

                # Keep the smallest neighbor that is better than the current one
                if len(neighbor) < len(current):
                    if (
                        best_neighbor is None
                        or len(neighbor) < len(best_neighbor)
                    ):
                        best_neighbor = neighbor

            # No better neighbor: local optimum
            if best_neighbor is None:
                break

            # Move to the best neighbor
            current = best_neighbor
            ctx.stats["improvements"] += 1
            ctx.improve(sorted(current))

        # Return the selected subset indices to the framework
        return sorted(current)
