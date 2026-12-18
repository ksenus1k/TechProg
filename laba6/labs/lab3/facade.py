from .merchant import Merchant
from .core import Dice, UnknownCodeError
from .combat import Outcome
from .heroes import (
    WarriorPreset,
    MagePreset,
    ArcherPreset
)
from .items import create_item_registry
from .locations import (
    ForestFactory,
    DungeonFactory,
    CastleFactory,
    DragonLairFactory,
    Expedition
)
from .adapter import (
    PossessedWeapon,
    PossessedWeaponAdapter
)
from .strategy import (
    NormalStrategy,
    AggressiveStrategy,
    DefensiveStrategy
)
from .observer import (
    GameEventManager,
    AchievementObserver,
    ExpeditionJournal
)
from .proxy import (
    FileSaveStorage,
    SaveProxy,
    hero_to_dict,
    hero_from_dict
)

from .hero_repository import HeroRepository
from .game_errors import (
    HeroNotFoundError,
    HeroAlreadyExistsError
)

class GameFacade:
    """Facade — единый интерфейс управления RPG."""
    def __init__(self, save_filename="save.json", heroes_filename="heroes.json"):
        self.hero = None
        self.heroes_repository = HeroRepository(heroes_filename)
        self.registry = create_item_registry()
        self._merchant = Merchant(self.registry)
        self.reports = {}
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
    hero_classes={'warrior':('Воин',120),'mage':('Маг',85),'ranger':('Следопыт',100)}
    location_catalog=[('forest','Мистический лес',1),('crypt','Подземелье',2),('haunted-manor','Заброшенный замок',3),('dragon-lair','Логово дракона',4)]

    def starter_kit(self, code):
        kits = {"warrior": ("starter-sword", "leather-armor"), "mage": ("starter-staff", "linen-robe"), "ranger": ("starter-bow", "leather-armor")}
        return [self.registry.create(k) for k in kits[code]]

    @property
    def heroes(self):
        return self.heroes_repository.find_all()

    def get_hero(self, name):
        hero = self.heroes_repository.find_by_name(name)
        if hero is None:
            raise HeroNotFoundError(name)
        return hero

    def create_hero(self, name, hero_class):
        if not name or not name.strip():
            raise ValueError("У героя должно быть имя")
        if len(name) > 20:
            raise ValueError("Имя героя не может быть длиннее 20 символов")
        if self.heroes_repository.find_by_name(name) is not None:
            raise HeroAlreadyExistsError(name)
        presets = {
            "1": WarriorPreset(),
            "2": MagePreset(),
            "3": ArcherPreset(),
            "warrior": WarriorPreset(),
            "mage": MagePreset(),
            "ranger": ArcherPreset()
        }
        if hero_class not in presets:
            raise UnknownCodeError("Класс героя", hero_class)
        hero = presets[hero_class].create(name)
        code = {"1":"warrior", "2":"mage", "3":"ranger"}.get(hero_class, hero_class)
        hero.equipment["Оружие"], hero.equipment["Броня"] = self.starter_kit(code)
        self.heroes_repository.save(hero)
        self.hero = hero
        print("\nГерой создан!")
        self.hero.show_info()
        return hero

    def select_hero(self, name):
        self.hero = self.get_hero(name)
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

    def buy(self,name,code):
        hero=self.get_hero(name)
        item=self._merchant.buy(hero,code)
        self.heroes_repository.save(hero)
        return item

    def sell(self,name,index):
        hero=self.get_hero(name)
        item=self._merchant.sell(hero,index)
        self.heroes_repository.save(hero)
        return item

    def equip_for(self,name,index):
        hero=self.get_hero(name)
        if not 0<=index<len(hero.inventory): raise ValueError('Неверный индекс')
        item=hero.inventory[index]
        hero.equip(index)
        self.heroes_repository.save(hero)
        return item

    def expedition_for(self,name,location,tactic):
        hero=self.get_hero(name)
        locations={'forest':'1','crypt':'2','haunted-manor':'3','dragon-lair':'4'}
        tactics={'balanced':'1','aggressive':'2','cautious':'3'}
        if location not in locations: raise UnknownCodeError('Локация',location)
        if tactic not in tactics: raise UnknownCodeError('Тактика',tactic)
        self.hero=hero
        self.change_strategy(tactics[tactic])
        hero.health=hero.max_health
        seed=Dice().next_seed(); Dice().reseed(seed)
        before=(hero.gold,hero.experience,hero.level,len(hero.inventory))
        self.achievements.achievements=list(getattr(hero,"achievements",[]))
        self.achievements.victories=getattr(hero,"victories",0)
        report=self.expeditions[locations[location]].start(hero,self.registry)
        hero.achievements=list(self.achievements.achievements)
        hero.victories=self.achievements.victories
        self.heroes_repository.save(hero)
        result=(seed,location,tactic,report,hero.gold-before[0],hero.experience-before[1]+sum(i*100 for i in range(before[2],hero.level)),hero.level-before[2],hero.inventory[before[3]:])
        self.reports.setdefault(name,[]).append(result)
        return result
