import unittest

from src.repository import dependencies, records


class RepositoryTest(unittest.TestCase):
    def test_fields(self):
        data = (b"Pre-Depends: aa\nDepends: bb:any (>= 1) | cc,\n"
                b" aa\nRecommends: dd\n")
        self.assertEqual(dependencies(next(records(data))), ["aa", "bb", "cc"])

    def test_version(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        from src.repository import ubuntu

        args = SimpleNamespace(package="aa", version="2", offline=True,
                               repo="https://example.org/Packages")
        data = (b"Package: aa\nVersion: 1\nDepends: bb\n\n"
                b"Package: aa\nVersion: 2\nDepends: cc\n")
        with patch("src.repository.download", return_value=data):
            self.assertEqual(ubuntu(args)["aa"], ["cc"])
            args.version = "3"
            with self.assertRaises(ValueError):
                ubuntu(args)
