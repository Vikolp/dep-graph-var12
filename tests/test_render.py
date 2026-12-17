import io
import unittest
from contextlib import redirect_stdout
from xml.etree import ElementTree

from src.render import plantuml, svg, tree


class RenderTest(unittest.TestCase):
    graph = {"A": ["B", "C"], "B": ["A", "C"], "C": []}

    def test_tree(self):
        with redirect_stdout(io.StringIO()) as output:
            tree(self.graph)
        self.assertIn("A [цикл]", output.getvalue())
        self.assertIn("C [повтор]", output.getvalue())

    def test_edges(self):
        xml = ElementTree.fromstring(svg(self.graph))
        edges = xml.findall(".//*[@marker-end]")
        self.assertEqual(len(edges), 4)
        self.assertIn("p1 --> p0", plantuml(self.graph))
        self.assertEqual(plantuml(self.graph).count("-->"), len(edges))
