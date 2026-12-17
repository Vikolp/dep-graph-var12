import unittest

from src.repository import dependencies, records


class RepositoryTest(unittest.TestCase):
    def test_fields(self):
        data = (b"Pre-Depends: aa\nDepends: bb:any (>= 1) | cc,\n"
                b" aa\nRecommends: dd\n")
        self.assertEqual(dependencies(next(records(data))), ["aa", "bb", "cc"])
