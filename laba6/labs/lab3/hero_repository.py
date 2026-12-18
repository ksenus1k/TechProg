import json
from pathlib import Path
from .proxy import hero_to_dict, hero_from_dict

class HeroRepository:
    """Хранилище нескольких героев."""

    def __init__(self, filename="heroes.json"):
        self.filename = Path(filename)
        self._heroes = {}
        self._load()

    def _load(self):
        if not self.filename.exists():
            return

        with self.filename.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self._heroes = {
            item["name"]: hero_from_dict(item)
            for item in data
        }

    def _save(self):
        self.filename.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        data = [
            hero_to_dict(hero)
            for hero in self._heroes.values()
        ]

        with self.filename.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    def find_all(self):
        return list(self._heroes.values())

    def find_by_name(self, name):
        return self._heroes.get(name)

    def save(self, hero):
        self._heroes[hero.name] = hero
        self._save()
        return hero
