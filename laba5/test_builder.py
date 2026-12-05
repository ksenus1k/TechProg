import unittest
from heroes import HeroBuilder

class TestBuilder(unittest.TestCase):
    def test_builder_creates_hero_with_all_parameters(self):
        hero = (
            HeroBuilder()
            .set_name("Ксения")
            .set_class("Воин")
            .set_health(150)
            .set_attack(25)
            .set_defense(15)
            .build()
        )

        self.assertEqual(hero.name, "Ксения")
        self.assertEqual(hero.hero_class, "Воин")
        self.assertEqual(hero.health, 150)
        self.assertEqual(hero.max_health, 150)
        self.assertEqual(hero.base_attack, 25)
        self.assertEqual(hero.base_defense, 15)

    def test_builder_returns_independent_heroes(self):
        builder = HeroBuilder().set_name("Артур")
        first_hero = builder.build()
        second_hero = builder.set_name("Маг").build()
        self.assertIsNot(first_hero, second_hero)
        self.assertEqual(first_hero.name, "Артур")
        self.assertEqual(second_hero.name, "Маг")

if __name__ == "__main__":
    unittest.main()
