import unittest
from types import SimpleNamespace
from chain import create_damage_chain

class TestDamageChain(unittest.TestCase):
    def test_damage_passes_through_all_handlers(self):
        defender = SimpleNamespace(
            defense=5,
            magic_shield=10,
            resistance=0.5
        )

        chain = create_damage_chain()
        result = chain.handle(30, defender)
        self.assertEqual(result, 7)
        self.assertEqual(defender.magic_shield, 0)

    def test_chain_keeps_at_least_one_damage(self):
        defender = SimpleNamespace(
            defense=100,
            magic_shield=0,
            resistance=0
        )

        chain = create_damage_chain()
        result = chain.handle(10, defender)
        self.assertEqual(result, 1)

if __name__ == "__main__":
    unittest.main()
