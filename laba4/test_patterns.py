
import unittest
import tempfile
import os

from core import Dice, UnknownCodeError
from heroes import HeroBuilder, WarriorPreset
from enemies import GoblinFactory, DragonFactory
from items import create_item_registry
from locations import ForestFactory

from adapter import (
    PossessedWeapon,
    PossessedWeaponAdapter
)

from decorator import (
    StrongEnemy,
    ArmoredEnemy,
    DoubleAttackEnemy
)

from proxy import (
    FileSaveStorage,
    SaveProxy,
    hero_to_dict,
    hero_from_dict
)

from strategy import (
    NormalStrategy,
    AggressiveStrategy,
    DefensiveStrategy
)

from observer import (
    GameEventManager,
    AchievementObserver,
    ExpeditionJournal
)

from chain import (
    ArmorHandler,
    MagicShieldHandler,
    ResistanceHandler,
    create_damage_chain
)

from facade import GameFacade


class TestPatterns(unittest.TestCase):

    # ==================================
    # ЛАБОРАТОРНАЯ № 3
    # ==================================

    # 1. Singleton
    def test_singleton(self):
        self.assertIs(Dice(), Dice())

    def test_dice_reseed(self):
        dice = Dice()

        dice.reseed(42)
        first = dice.roll(1, 100)

        dice.reseed(42)
        second = dice.roll(1, 100)

        self.assertEqual(first, second)

    # 2. Builder
    def test_builder(self):
        hero = (
            HeroBuilder()
            .set_name("Тест")
            .set_health(150)
            .set_attack(25)
            .build()
        )

        self.assertEqual(hero.name, "Тест")
        self.assertEqual(hero.max_health, 150)
        self.assertEqual(hero.attack, 25)

    # 3. Factory Method
    def test_factory_method(self):
        goblin = GoblinFactory().create_enemy()
        dragon = DragonFactory().create_enemy()

        self.assertEqual(goblin.name, "Гоблин")
        self.assertEqual(
            dragon.name,
            "Древний дракон"
        )

        self.assertIsNot(
            goblin,
            GoblinFactory().create_enemy()
        )

    # 4. Abstract Factory
    def test_abstract_factory(self):
        registry = create_item_registry()
        factory = ForestFactory()

        enemy = factory.create_enemy()
        reward = factory.create_reward(registry)

        self.assertEqual(enemy.name, "Гоблин")
        self.assertEqual(
            reward.name,
            "Лесной амулет"
        )

    # 5. Prototype
    def test_prototype(self):
        registry = create_item_registry()

        first = registry.create("sword")
        second = registry.create("sword")

        second.enchant("Магическое", 5)

        self.assertIsNot(first, second)
        self.assertEqual(first.power, 10)
        self.assertEqual(second.power, 15)

    def test_unknown_item(self):
        registry = create_item_registry()

        with self.assertRaises(UnknownCodeError):
            registry.create("unknown")

    # ==================================
    # ЛАБОРАТОРНАЯ № 4
    # ==================================

    # 6. Adapter
    def test_adapter(self):
        weapon = PossessedWeapon(
            "Проклятый меч",
            30
        )

        adapter = PossessedWeaponAdapter(
            weapon
        )

        self.assertEqual(
            adapter.name,
            "Проклятый меч"
        )
        self.assertEqual(adapter.power, 30)
        self.assertEqual(
            adapter.item_type,
            "Оружие"
        )

    # 7. Decorator
    def test_strong_enemy(self):
        goblin = GoblinFactory().create_enemy()
        original_attack = goblin.attack

        strong = StrongEnemy(goblin)

        self.assertEqual(
            strong.attack,
            original_attack + 10
        )

    def test_armored_enemy(self):
        goblin = GoblinFactory().create_enemy()
        original_defense = goblin.defense

        armored = ArmoredEnemy(goblin)

        self.assertEqual(
            armored.defense,
            original_defense + 5
        )

    def test_double_attack_enemy(self):
        dragon = DragonFactory().create_enemy()
        decorated = DoubleAttackEnemy(dragon)

        damage, critical = decorated.roll_damage()

        self.assertGreater(damage, 0)
        self.assertIsInstance(critical, bool)

    def test_decorator_combination(self):
        goblin = GoblinFactory().create_enemy()

        decorated = ArmoredEnemy(
            StrongEnemy(goblin)
        )

        self.assertEqual(
            decorated.attack,
            goblin.attack + 10
        )
        self.assertEqual(
            decorated.defense,
            goblin.defense + 5
        )

    # 8. Proxy
    def test_proxy_save_load(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "test_save.json"
            )

            proxy = SaveProxy(
                FileSaveStorage(filename)
            )

            data = {
                "name": "Артур",
                "gold": 100
            }

            proxy.save(data)
            loaded = proxy.load()

            self.assertEqual(loaded, data)
            self.assertTrue(
                os.path.exists(filename)
            )

    def test_proxy_cache(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "test_save.json"
            )

            proxy = SaveProxy(
                FileSaveStorage(filename)
            )

            proxy.save({"gold": 100})

            first = proxy.load()
            first["gold"] = 999

            second = proxy.load()

            self.assertEqual(
                second["gold"],
                100
            )

            proxy.clear_cache()

            third = proxy.load()

            self.assertEqual(
                third["gold"],
                100
            )

    def test_hero_serialization(self):
        hero = WarriorPreset().create("Артур")
        hero.gold = 150

        data = hero_to_dict(hero)
        restored = hero_from_dict(data)

        self.assertEqual(
            restored.name,
            hero.name
        )
        self.assertEqual(
            restored.gold,
            150
        )
        self.assertEqual(
            restored.health,
            hero.health
        )

    # 9. Strategy
    def test_normal_strategy(self):
        strategy = NormalStrategy()

        self.assertEqual(
            strategy.modify_attack(20),
            20
        )
        self.assertEqual(
            strategy.modify_defense(10),
            10
        )

    def test_aggressive_strategy(self):
        strategy = AggressiveStrategy()

        self.assertEqual(
            strategy.modify_attack(20),
            30
        )
        self.assertEqual(
            strategy.modify_defense(10),
            5
        )

    def test_defensive_strategy(self):
        strategy = DefensiveStrategy()

        self.assertEqual(
            strategy.modify_attack(20),
            15
        )
        self.assertEqual(
            strategy.modify_defense(10),
            20
        )

    def test_change_strategy(self):
        hero = WarriorPreset().create("Артур")

        hero.set_strategy(
            AggressiveStrategy()
        )

        self.assertIsInstance(
            hero.strategy,
            AggressiveStrategy
        )

    # 10. Observer
    def test_observer_achievement(self):
        manager = GameEventManager()
        achievements = AchievementObserver()

        manager.subscribe(achievements)

        manager.notify(
            "victory",
            {"enemy": "Гоблин"}
        )

        self.assertIn(
            "Первая победа",
            achievements.achievements
        )

    def test_observer_dragon(self):
        manager = GameEventManager()
        achievements = AchievementObserver()

        manager.subscribe(achievements)

        manager.notify(
            "dragon_defeated",
            {"enemy": "Дракон"}
        )

        self.assertIn(
            "Победитель дракона",
            achievements.achievements
        )

    def test_observer_journal(self):
        manager = GameEventManager()
        journal = ExpeditionJournal()

        manager.subscribe(journal)

        manager.notify(
            "expedition_started",
            {"location": "Лес"}
        )

        self.assertEqual(
            len(journal.entries),
            1
        )
        self.assertIn(
            "Лес",
            journal.entries[0]
        )

    def test_observer_unsubscribe(self):
        manager = GameEventManager()
        achievements = AchievementObserver()

        manager.subscribe(achievements)
        manager.unsubscribe(achievements)

        manager.notify(
            "victory",
            {"enemy": "Гоблин"}
        )

        self.assertEqual(
            achievements.victories,
            0
        )

    # 11. Chain of Responsibility
    def test_armor_handler(self):
        hero = WarriorPreset().create("Артур")
        handler = ArmorHandler()

        result = handler.handle(30, hero)

        self.assertEqual(
            result,
            max(1, 30 - hero.defense)
        )

    def test_magic_shield_handler(self):
        hero = WarriorPreset().create("Артур")
        hero.magic_shield = 10

        handler = MagicShieldHandler()
        result = handler.handle(25, hero)

        self.assertEqual(result, 15)
        self.assertEqual(
            hero.magic_shield,
            0
        )

    def test_resistance_handler(self):
        hero = WarriorPreset().create("Артур")
        hero.resistance = 0.5

        handler = ResistanceHandler()
        result = handler.handle(20, hero)

        self.assertEqual(result, 10)

    def test_damage_chain(self):
        hero = WarriorPreset().create("Артур")
        hero.magic_shield = 5
        hero.resistance = 0.5

        chain = create_damage_chain()

        result = chain.handle(30, hero)

        after_armor = max(
            1,
            30 - hero.defense
        )

        after_shield = max(
            0,
            after_armor - 5
        )

        expected = max(
            1,
            int(after_shield * 0.5)
        )

        self.assertEqual(
            result,
            expected
        )

    # 12. Facade
    def test_facade_create_hero(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "save.json"
            )

            game = GameFacade(filename)

            hero = game.create_hero(
                "Артур",
                "1"
            )

            self.assertEqual(
                hero.name,
                "Артур"
            )
            self.assertIs(
                game.hero,
                hero
            )
            self.assertEqual(
                len(hero.inventory),
                1
            )

    def test_facade_strategy(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "save.json"
            )

            game = GameFacade(filename)
            game.create_hero("Артур", "1")

            game.change_strategy("2")

            self.assertIsInstance(
                game.hero.strategy,
                AggressiveStrategy
            )

    def test_facade_save_load(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(
                folder,
                "save.json"
            )

            game = GameFacade(filename)
            game.create_hero("Артур", "1")

            game.hero.gold = 100
            game.save_game()

            game.hero.gold = 500
            game.load_game()

            self.assertEqual(
                game.hero.gold,
                100
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
