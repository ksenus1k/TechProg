from abc import ABC, abstractmethod
from .enemies import (
    GoblinFactory,
    SkeletonFactory,
    OrcFactory,
    DragonFactory
)
from .decorator import (
    StrongEnemy,
    ArmoredEnemy,
    DoubleAttackEnemy
)
# Abstract Factory
class LocationFactory(ABC):
    @abstractmethod
    def create_enemy(self):
        pass
    @abstractmethod
    def create_reward(self, registry):
        pass
class ForestFactory(LocationFactory):
    def create_enemy(self):
        return GoblinFactory().create_enemy()
    def create_reward(self, registry):
        return registry.create("amulet")
class DungeonFactory(LocationFactory):
    def create_enemy(self):
        enemy = SkeletonFactory().create_enemy()
        return StrongEnemy(enemy)
    def create_reward(self, registry):
        return registry.create("magic_sword")
class CastleFactory(LocationFactory):
    def create_enemy(self):
        enemy = OrcFactory().create_enemy()
        return ArmoredEnemy(StrongEnemy(enemy))
    def create_reward(self, registry):
        return registry.create("armor")
class DragonLairFactory(LocationFactory):
    def create_enemy(self):
        enemy = DragonFactory().create_enemy()
        return DoubleAttackEnemy(enemy)
    def create_reward(self, registry):
        return registry.create("dragon_sword")
class Expedition:
    def __init__(self, name, factory, event_manager=None):
        self.name = name
        self.factory = factory
        self.event_manager = event_manager
    def notify(self, event, data=None):
        if self.event_manager is not None:
            self.event_manager.notify(event, data or {})
    def start(self, hero, registry):
        from .combat import Battle, Outcome
        from .core import Dice
        print(f"\nЭкспедиция: {self.name}")
        # Observer: начало экспедиции
        self.notify(
            "expedition_started",
            {"location": self.name}
        )
        enemy = self.factory.create_enemy()
        enemy.show_info()
        report = Battle(hero, enemy).run()
        if report.outcome == Outcome.VICTORY:
            # Observer: победа
            self.notify(
                "victory",
                {"enemy": enemy.name}
            )
            gold = Dice().roll(10, 30)
            experience = 15
            if isinstance(self.factory, DragonLairFactory):
                gold = 100
                experience = 50
                self.notify(
                    "dragon_defeated",
                    {"enemy": enemy.name}
                )
            hero.gold += gold
            hero.add_experience(experience)
            reward = self.factory.create_reward(registry)
            hero.add_item(reward)
            # Observer: получение предмета
            self.notify(
                "item_received",
                {
                    "item": reward.name,
                    "rarity": reward.rarity
                }
            )
            print("\nНАГРАДЫ")
            print("Золото:", gold)
            print("Опыт:", experience)
            print("Предмет:", reward.name)
        else:
            # Observer: поражение
            self.notify(
                "defeat",
                {"enemy": enemy.name}
            )
        return report
