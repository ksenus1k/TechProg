from combat import Outcome
from heroes import (
    WarriorPreset,
    MagePreset,
    ArcherPreset
)
from items import create_item_registry
from locations import (
    ForestFactory,
    DungeonFactory,
    CastleFactory,
    DragonLairFactory,
    Expedition
)
from adapter import (
    PossessedWeapon,
    PossessedWeaponAdapter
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
from proxy import (
    FileSaveStorage,
    SaveProxy,
    hero_to_dict,
    hero_from_dict
)
class GameFacade:
    """Facade — единый интерфейс управления RPG."""
    def __init__(self, save_filename="save.json"):
        self.hero = None
        self.registry = create_item_registry()
        self.dragon_defeated = False
        # Observer
        self.event_manager = GameEventManager()
        self.achievements = AchievementObserver()
        self.journal = ExpeditionJournal()
        self.event_manager.subscribe(self.achievements)
        self.event_manager.subscribe(self.journal)
        # Proxy
        self.save_proxy = SaveProxy(
            FileSaveStorage(save_filename)
        )
        # Abstract Factory и Decorator
        self.expeditions = {
            "1": Expedition(
                "Мистический лес",
                ForestFactory(),
                self.event_manager
            ),
            "2": Expedition(
                "Подземелье",
                DungeonFactory(),
                self.event_manager
            ),
            "3": Expedition(
                "Заброшенный замок",
                CastleFactory(),
                self.event_manager
            ),
            "4": Expedition(
                "Логово дракона",
                DragonLairFactory(),
                self.event_manager
            )
        }
    def create_hero(self, name, hero_class):
        presets = {
            "1": WarriorPreset(),
            "2": MagePreset(),
            "3": ArcherPreset()
        }
        preset = presets.get(
            hero_class,
            WarriorPreset()
        )
        self.hero = preset.create(name)
        # Начальный предмет
        self.hero.add_item(
            self.registry.create("sword")
        )
        print("\nГерой создан!")
        self.hero.show_info()
        return self.hero
    def start_expedition(self, location_code):
        if self.hero is None:
            print("Сначала создайте героя.")
            return None
        if location_code not in self.expeditions:
            print("Неизвестная локация.")
            return None
        if (
            location_code == "4"
            and self.dragon_defeated
        ):
            print("Дракон уже побеждён!")
            return None
        expedition = self.expeditions[location_code]
        report = expedition.start(
            self.hero,
            self.registry
        )
        if (
            location_code == "4"
            and report.outcome == Outcome.VICTORY
        ):
            self.dragon_defeated = True
            print("\nПОЗДРАВЛЯЕМ!")
            print("Вы победили древнего дракона!")
            print("Главная цель игры выполнена!")
        return report
    def show_hero(self):
        if self.hero is not None:
            self.hero.show_info()
    def show_inventory(self):
        if self.hero is not None:
            self.hero.show_inventory()
    def equip_item(self, index):
        if self.hero is not None:
            self.hero.equip(index)
    def heal_hero(self):
        if self.hero is None:
            return
        if self.hero.health == self.hero.max_health:
            print("Здоровье уже полное!")
        elif self.hero.gold >= 20:
            self.hero.gold -= 20
            self.hero.heal()
        else:
            print("Недостаточно золота.")
    def enchant_item(self, index):
        if self.hero is None:
            return
        if self.hero.gold < 15:
            print("Недостаточно золота.")
            return
        if not 0 <= index < len(self.hero.inventory):
            print("Неверный номер предмета.")
            return
        item = self.hero.inventory[index]
        item.enchant("Магическое", 5)
        self.hero.gold -= 15
        print("Предмет зачарован!")
    def get_possessed_weapon(self):
        if self.hero is None:
            return
        # Adapter
        weapon = PossessedWeapon()
        adapted_weapon = PossessedWeaponAdapter(
            weapon
        )
        self.hero.add_item(adapted_weapon)
        self.event_manager.notify(
            "item_received",
            {
                "item": adapted_weapon.name,
                "rarity": adapted_weapon.rarity
            }
        )
        print("\nПолучено одержимое оружие!")
        print("Название:", adapted_weapon.name)
        print("Сила:", adapted_weapon.power)
    def change_strategy(self, strategy_code):
        if self.hero is None:
            return
        strategies = {
            "1": NormalStrategy,
            "2": AggressiveStrategy,
            "3": DefensiveStrategy
        }
        strategy_class = strategies.get(
            strategy_code
        )
        if strategy_class is None:
            print("Неверная тактика.")
            return
        self.hero.set_strategy(
            strategy_class()
        )
    def show_achievements(self):
        self.achievements.show_achievements()
    def show_journal(self):
        self.journal.show_journal()
    def save_game(self):
        if self.hero is None:
            print("Нет героя для сохранения.")
            return
        data = {
            "hero": hero_to_dict(self.hero),
            "dragon_defeated": self.dragon_defeated,
            "achievements": list(
                self.achievements.achievements
            ),
            "victories": self.achievements.victories,
            "journal": list(self.journal.entries)
        }
        try:
            self.save_proxy.save(data)
        except OSError as error:
            print("Ошибка сохранения:", error)
    def load_game(self):
        try:
            data = self.save_proxy.load()
            if data is None:
                return False
            # Сначала восстанавливаем данные
            hero = hero_from_dict(data["hero"])
            dragon_defeated = data.get(
                "dragon_defeated",
                False
            )
            achievements = list(
                data.get("achievements", [])
            )
            victories = data.get("victories", 0)
            journal = list(
                data.get("journal", [])
            )
            # Применяем загруженное состояние
            self.hero = hero
            self.dragon_defeated = dragon_defeated
            self.achievements.achievements = (
                achievements
            )
            self.achievements.victories = victories
            self.journal.entries = journal
            print("\nИгра успешно загружена!")
            self.hero.show_info()
            return True
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError
        ) as error:
            print("Ошибка загрузки:", error)
            return False
