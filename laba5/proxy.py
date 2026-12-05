import json
import os
from copy import deepcopy
# Интерфейс хранилища
class SaveStorage:
    def save(self, data):
        raise NotImplementedError
    def load(self):
        raise NotImplementedError
# Реальное хранилище
class FileSaveStorage(SaveStorage):
    def __init__(self, filename="save.json"):
        self.filename = filename
    def save(self, data):
        with open(
            self.filename,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )
        print("Игра сохранена в файл!")
    def load(self):
        if not os.path.exists(self.filename):
            print("Сохранение не найдено.")
            return None
        with open(
            self.filename,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)
        print("Игра загружена из файла!")
        return data
# Proxy — заместитель хранилища
class SaveProxy(SaveStorage):
    def __init__(self, storage):
        self.storage = storage
        self.cache = None
    def save(self, data):
        self.storage.save(data)
        # Обновляем кэш после успешного сохранения
        self.cache = deepcopy(data)
        print("Кэш сохранения обновлён.")
    def load(self):
        if self.cache is not None:
            print("Данные загружены из кэша!")
            return deepcopy(self.cache)
        data = self.storage.load()
        if data is not None:
            self.cache = deepcopy(data)
        return deepcopy(data)
    def clear_cache(self):
        self.cache = None
        print("Кэш очищен.")
# Преобразование героя в словарь
def hero_to_dict(hero):
    return {
        "name": hero.name,
        "hero_class": hero.hero_class,
        "health": hero.health,
        "max_health": hero.max_health,
        "base_attack": hero.base_attack,
        "base_defense": hero.base_defense,
        "level": hero.level,
        "experience": hero.experience,
        "gold": hero.gold,
        "strategy": type(hero.strategy).__name__,
        "inventory": [
            item_to_dict(item)
            for item in hero.inventory
        ],
        "equipment": {
            kind: (
                item_to_dict(item)
                if item is not None
                else None
            )
            for kind, item in hero.equipment.items()
        }
    }
# Преобразование предмета в словарь
def item_to_dict(item):
    return {
        "name": item.name,
        "power": item.power,
        "rarity": item.rarity,
        "item_type": item.item_type,
        "enchantments": item.enchantments
    }
# Восстановление предмета
def item_from_dict(data):
    from items import Item
    item = Item(
        data["name"],
        data["power"],
        data["rarity"],
        data["item_type"]
    )
    item.enchantments = [
        tuple(value)
        for value in data.get("enchantments", [])
    ]
    return item
# Восстановление героя
def hero_from_dict(data):
    from heroes import Hero
    from strategy import (
        NormalStrategy,
        AggressiveStrategy,
        DefensiveStrategy
    )
    hero = Hero(
        data["name"],
        data["hero_class"],
        data["max_health"],
        data["base_attack"],
        data["base_defense"]
    )
    hero.health = data["health"]
    hero.level = data["level"]
    hero.experience = data["experience"]
    hero.gold = data["gold"]
    hero.inventory = [
        item_from_dict(item)
        for item in data.get("inventory", [])
    ]
    hero.equipment = {
        kind: (
            item_from_dict(item)
            if item is not None
            else None
        )
        for kind, item in data.get(
            "equipment", {}
        ).items()
    }
    strategies = {
        "NormalStrategy": NormalStrategy,
        "AggressiveStrategy": AggressiveStrategy,
        "DefensiveStrategy": DefensiveStrategy
    }
    strategy_name = data.get(
        "strategy",
        "NormalStrategy"
    )
    strategy_class = strategies.get(
        strategy_name,
        NormalStrategy
    )
    hero.strategy = strategy_class()
    return hero
