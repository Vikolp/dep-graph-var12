import unittest

from src.graph import bfs, reverse


class GraphTest(unittest.TestCase):
    graph = {"A": ["B", "C"], "B": ["C"], "C": ["A"]}

    def test_limit(self):
        self.assertEqual(bfs(self.graph, "A", 0), {"A": []})
        self.assertEqual(bfs(self.graph, "A", 1)["C"], [])

    def test_cycle(self):
        self.assertEqual(bfs(self.graph, "A", 500), self.graph)

    def test_reverse(self):
        parents = reverse(self.graph)
        self.assertEqual(bfs(parents, "C", 1)["C"], ["A", "B"])
        self.assertEqual(reverse({"A": []}), {"A": []})
