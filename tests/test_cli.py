import io
import unittest
from contextlib import redirect_stderr

from src.main import options


class OptionsTest(unittest.TestCase):
    def test_errors(self):
        base = "--package hello --version 1".split()
        for bad in ("--package !", "--repo xyz", "--test=no",
                    "--version xyz", "--ascii=no", "--depth -1"):
            with self.subTest(bad=bad), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    options(base + bad.split())
