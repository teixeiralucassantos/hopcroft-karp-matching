import random

from hopcroft_karp_matching import HopcroftKarpMatching


def _brute_force_max_matching_size(edges):
    best = 0

    def backtrack(i, used_left, used_right, count):
        nonlocal best
        if i == len(edges):
            best = max(best, count)
            return
        u, v = edges[i]
        backtrack(i + 1, used_left, used_right, count)
        if u not in used_left and v not in used_right:
            backtrack(i + 1, used_left | {u}, used_right | {v}, count + 1)

    backtrack(0, frozenset(), frozenset(), 0)
    return best


def _is_valid_matching(matching, edges_set):
    left_seen = set()
    right_seen = set()
    for l, r in matching.items():
        if (l, r) not in edges_set:
            return False
        if l in left_seen or r in right_seen:
            return False
        left_seen.add(l)
        right_seen.add(r)
    return True


class TestHopcroftKarpMatching:
    def test_a_perfect_matching_is_found(self):
        hk = HopcroftKarpMatching(3, 3)
        hk.add_edge(0, 0)
        hk.add_edge(0, 1)
        hk.add_edge(1, 0)
        hk.add_edge(2, 2)
        matching = hk.max_matching()
        assert len(matching) == 3
        assert _is_valid_matching(matching, {(0, 0), (0, 1), (1, 0), (2, 2)})

    def test_no_edges_gives_an_empty_matching(self):
        hk = HopcroftKarpMatching(3, 3)
        assert hk.max_matching() == {}

    def test_two_left_nodes_competing_for_one_right_node(self):
        hk = HopcroftKarpMatching(2, 1)
        hk.add_edge(0, 0)
        hk.add_edge(1, 0)
        matching = hk.max_matching()
        assert len(matching) == 1

    def test_a_disjoint_set_of_edges_matches_them_all(self):
        hk = HopcroftKarpMatching(3, 3)
        hk.add_edge(0, 0)
        hk.add_edge(1, 1)
        hk.add_edge(2, 2)
        matching = hk.max_matching()
        assert matching == {0: 0, 1: 1, 2: 2}

    def test_augmenting_requires_reassigning_an_existing_match(self):
        """Node 0 on the left can only reach right node 0, which
        is also node 1's only option besides right node 1 - so
        finding the maximum matching requires reassigning node 1
        away from right node 0 to make room, not just a single
        greedy pass."""
        hk = HopcroftKarpMatching(2, 2)
        hk.add_edge(0, 0)
        hk.add_edge(1, 0)
        hk.add_edge(1, 1)
        matching = hk.max_matching()
        assert len(matching) == 2
        assert matching[0] == 0
        assert matching[1] == 1

    def test_more_left_nodes_than_right_nodes_cannot_fully_match(self):
        hk = HopcroftKarpMatching(3, 1)
        hk.add_edge(0, 0)
        hk.add_edge(1, 0)
        hk.add_edge(2, 0)
        matching = hk.max_matching()
        assert len(matching) == 1


class TestRandomStressAgainstBruteForce:
    def test_many_random_graphs_match_brute_force_matching_size(self):
        """The core correctness property: the matching returned
        must be valid (every edge real, no node reused) and its
        size must equal the true maximum found by brute-force
        search, across many random small bipartite graphs - this
        is exactly what would catch a bug in the BFS layering or
        the layered-DFS augmentation."""
        rng = random.Random(1)
        for _ in range(100):
            left_size = rng.randint(1, 6)
            right_size = rng.randint(1, 6)
            possible = [(l, r) for l in range(left_size) for r in range(right_size)]
            rng.shuffle(possible)
            edges = possible[: rng.randint(0, len(possible))]
            edges_set = set(edges)

            hk = HopcroftKarpMatching(left_size, right_size)
            for l, r in edges:
                hk.add_edge(l, r)
            matching = hk.max_matching()

            assert _is_valid_matching(matching, edges_set)
            assert len(matching) == _brute_force_max_matching_size(edges)
