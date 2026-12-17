import unittest

from src.graph import bfs


class GraphTest(unittest.TestCase):
    graph = {"A": ["B", "C"], "B": ["C"], "C": ["A"]}

    def test_limit(self):
        self.assertEqual(bfs(self.graph, "A", 0), {"A": []})
        self.assertEqual(bfs(self.graph, "A", 1)["C"], [])

    def test_cycle(self):
        self.assertEqual(bfs(self.graph, "A", 500), self.graph)
