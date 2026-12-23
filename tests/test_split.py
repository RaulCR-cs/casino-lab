import contextlib
import io
import runpy
import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import bankroll
import everything

SPLITTERS = ("bankroll", "counting", "everything", "indexes", "penetration", "wonging")


ROOT = Path(__file__).resolve().parents[1]


class Stop(Exception):
    pass


def asked_for(name, rounds):
    """the round counts a script hands its first pool of workers"""
    seen = []

    class FakePool:
        def __init__(self, *a):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def map(self, fn, jobs):
            seen.extend(job[0] for job in jobs)
            raise Stop

    with mock.patch("multiprocessing.Pool", FakePool), mock.patch.object(sys, "argv", [name, str(rounds)]), \
            contextlib.redirect_stdout(io.StringIO()):
        try:
            runpy.run_path(str(ROOT / f"{name}.py"), run_name="__main__")
        except Stop:
            pass
    return seen


class Split(unittest.TestCase):
    def test_workers_get_every_round(self):
        for name in SPLITTERS:
            with self.subTest(name):
                self.assertEqual(sum(asked_for(name, 100_001)), 100_001)

    def test_ruin_plays_the_last_part_chunk(self):
        lose = np.zeros(everything.SIZE)
        lose[everything.slot(-1)] = 1
        got = everything.ruin(lose, (1001,), np.random.default_rng(0), paths=5, rounds=1001)
        self.assertEqual(got, {1001: 1.0})

    def test_bankroll_ruin_plays_the_last_part_chunk(self):
        with mock.patch.object(bankroll, "ROUNDS", 5001):
            got, _ = bankroll.ruin(np.array([-1.0]), (5001,), np.random.default_rng(0))
        self.assertEqual(got, {5001: 1.0})


if __name__ == "__main__":
    unittest.main()
