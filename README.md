# hopcroft-karp-matching

Hopcroft-Karp maximum bipartite matching - built entirely from
scratch - finding the largest possible matching between two
disjoint sets of nodes in O(E * sqrt(V)), rather than the O(V * E)
a repeated single-augmenting-path approach would take.

## Decisions worth knowing

- **Each phase has two steps**: a BFS from every unmatched left
  node at once, layering nodes by alternating unmatched (left to
  right) and matched (right to left) edges until an unmatched
  right node is reached; then a DFS from every unmatched left node
  that only ever moves to the *next* layer.
- **The layered restriction on the DFS is what makes a whole
  batch of augmenting paths safe to apply at once**: every path
  found in a phase has exactly the shortest possible length for
  that phase, which makes them automatically vertex-disjoint.
- **The O(sqrt(V)) phase bound** comes from a classical theorem:
  each phase's shortest augmenting path length strictly increases,
  so after sqrt(V) phases, any remaining augmenting paths must be
  long enough that there are at most sqrt(V) of them left.

## Usage

```python
from hopcroft_karp_matching import HopcroftKarpMatching

matcher = HopcroftKarpMatching(4, 4)   # 4 left nodes, 4 right nodes
matcher.add_edge(0, 1)
matcher.add_edge(1, 1)
matcher.add_edge(1, 2)
# ...

matcher.max_matching()   # {0: 1, 1: 2, ...} - left node -> matched right node
```

## Tests

`pytest` (7 tests) plus an end-to-end demo: a worker-to-task
assignment scenario (each worker limited to certain tasks by
skill), a dedicated test requiring an existing match to be
reassigned to reach the true maximum (not just a single greedy
pass), and 100 random bipartite graphs matched against brute-force
search.

- `test_many_random_graphs_match_brute_force_matching_size` is
  the strongest available correctness check - confirming the
  matching returned is always valid (every edge real, no node
  reused) and its size always equals the true maximum found by
  brute-force search, across many random graphs, which is exactly
  what would catch a bug in the BFS layering or the layered-DFS
  augmentation.

## Known limitations

- Brute-force verification in tests is exponential in edge count,
  so it is only used on small graphs (up to 36 possible edges) - it
  is not itself part of the production algorithm.
- Only unweighted bipartite matching is supported; weighted
  bipartite matching (the assignment problem) needs a different
  algorithm (such as the Hungarian algorithm).
