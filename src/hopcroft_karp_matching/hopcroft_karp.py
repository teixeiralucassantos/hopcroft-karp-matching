"""Hopcroft-Karp maximum bipartite matching - built from scratch -
finding the largest possible matching between two disjoint sets of
nodes (left and right) connected by edges, in O(E * sqrt(V))
rather than the O(V * E) a repeated single-augmenting-path approach
(the Hungarian-style algorithm) would take.

## Phases: BFS layering, then a batch of augmenting paths

Each phase does two things:

1. **BFS from every unmatched left node at once**, building
   layers by alternating between unmatched edges (left to right)
   and matched edges (right to left), stopping as soon as any
   unmatched right node is reached. This finds the length of the
   *shortest* augmenting path and records, for every node, which
   layer it belongs to - the key structure that lets phase 2 find
   several augmenting paths at once instead of just one.
2. **DFS from every unmatched left node**, but only ever moving to
   a node in the *next* layer (the "layered" restriction) - this
   guarantees every augmenting path found in this phase has
   exactly the same (shortest) length, so the paths found are
   automatically vertex-disjoint and can all be applied without
   conflicting with each other.

A classical theorem bounds the number of phases at O(sqrt(V)):
each phase's shortest augmenting path length strictly increases,
and after sqrt(V) phases the remaining augmenting paths (if any)
must be long enough that there are at most sqrt(V) of them left -
combined with each phase costing O(E) (one BFS plus one DFS over
the whole graph), that gives the O(E * sqrt(V)) bound.
"""

from __future__ import annotations

from collections import deque

__all__ = ["HopcroftKarpMatching"]

_UNMATCHED = -1


class HopcroftKarpMatching:
    """A bipartite graph with `left_size` nodes on the left (0 to
    `left_size - 1`) and `right_size` nodes on the right, built up
    by adding edges and solved via `max_matching`."""

    def __init__(self, left_size: int, right_size: int) -> None:
        self._left_size = left_size
        self._right_size = right_size
        self._adjacency: list[list[int]] = [[] for _ in range(left_size)]

    def add_edge(self, left_node: int, right_node: int) -> None:
        self._adjacency[left_node].append(right_node)

    def max_matching(self) -> dict[int, int]:
        """Returns the maximum matching as a dict mapping each
        matched left node to its matched right node."""
        match_right = [_UNMATCHED] * self._right_size
        match_left = [_UNMATCHED] * self._left_size

        while True:
            layer = self._bfs_layer(match_left, match_right)
            if layer is None:
                break
            for left_node in range(self._left_size):
                if match_left[left_node] == _UNMATCHED:
                    self._dfs_augment(left_node, match_left, match_right, layer, set())

        return {left: right for left, right in enumerate(match_left) if right != _UNMATCHED}

    def _bfs_layer(self, match_left: list[int], match_right: list[int]) -> "dict[int, int] | None":
        layer: dict[int, int] = {}
        queue: deque[int] = deque()

        for left_node in range(self._left_size):
            if match_left[left_node] == _UNMATCHED:
                layer[left_node] = 0
                queue.append(left_node)

        found_augmenting_path = False
        target_layer = None

        while queue:
            left_node = queue.popleft()
            if target_layer is not None and layer[left_node] >= target_layer:
                continue

            for right_node in self._adjacency[left_node]:
                next_left = match_right[right_node]
                if next_left == _UNMATCHED:
                    found_augmenting_path = True
                    target_layer = layer[left_node]
                elif next_left not in layer:
                    layer[next_left] = layer[left_node] + 1
                    queue.append(next_left)

        return layer if found_augmenting_path else None

    def _dfs_augment(
        self,
        left_node: int,
        match_left: list[int],
        match_right: list[int],
        layer: dict[int, int],
        visited: set[int],
    ) -> bool:
        if left_node in visited:
            return False
        visited.add(left_node)

        for right_node in self._adjacency[left_node]:
            next_left = match_right[right_node]
            if next_left == _UNMATCHED:
                match_left[left_node] = right_node
                match_right[right_node] = left_node
                return True
            if layer.get(next_left) == layer[left_node] + 1:
                if self._dfs_augment(next_left, match_left, match_right, layer, visited):
                    match_left[left_node] = right_node
                    match_right[right_node] = left_node
                    return True

        return False
