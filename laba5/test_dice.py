import unittest
from core import Dice

class TestDice(unittest.TestCase):
    def setUp(self):
        self.dice = Dice()
        self.dice.reseed(2026)

    def test_singleton_returns_same_instance(self):
        first = Dice()
        second = Dice()
        self.assertIs(first, second)

    def test_roll_stays_within_range(self):
        for _ in range(100):
            result = self.dice.roll(1, 6)
            self.assertGreaterEqual(result, 1)
            self.assertLessEqual(result, 6)

    def test_roll_with_equal_bounds(self):
        self.assertEqual(self.dice.roll(7, 7), 7)

    def test_chance_zero_and_one(self):
        for _ in range(100):
            self.assertFalse(self.dice.chance(0))
            self.assertTrue(self.dice.chance(1))

    def test_pick_returns_element_from_list(self):
        options = ["меч", "щит", "посох"]

        for _ in range(100):
            result = self.dice.pick(options)
            self.assertIn(result, options)

    def test_pick_single_element(self):
        item = object()
        result = self.dice.pick([item])
        self.assertIs(result, item)

    def test_reseed_reproduces_sequence(self):
        self.dice.reseed(42)
        first = [
            self.dice.roll(1, 100)
            for _ in range(10)
        ]
        self.dice.reseed(42)
        second = [
            self.dice.roll(1, 100)
            for _ in range(10)
        ]
        self.assertEqual(first, second)

if __name__ == "__main__":
    unittest.main()
