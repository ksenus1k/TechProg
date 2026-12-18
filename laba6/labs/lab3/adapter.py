
from .items import Item


# Сторонний класс оружия
class PossessedWeapon:

    def __init__(
        self,
        title="Одержимый клинок",
        damage=25
    ):
        self.title = title
        self.damage = damage

    def get_damage(self):
        return self.damage


# Adapter
class PossessedWeaponAdapter(Item):

    def __init__(self, weapon):
        self.weapon = weapon

        super().__init__(
            name=weapon.title,
            power=weapon.get_damage(),
            rarity="Редкий",
            item_type="Оружие"
        )
