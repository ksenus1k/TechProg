from abc import ABC, abstractmethod
# Базовый обработчик урона
class DamageHandler(ABC):
    def __init__(self):
        self.next_handler = None
    def set_next(self, handler):
        self.next_handler = handler
        return handler
    def handle(self, damage, defender):
        damage = self.process(damage, defender)
        if self.next_handler is not None:
            return self.next_handler.handle(
                damage, defender
            )
        return max(1, damage)
    @abstractmethod
    def process(self, damage, defender):
        pass
# Первый обработчик: броня
class ArmorHandler(DamageHandler):
    def process(self, damage, defender):
        defense = defender.defense
        # Учитываем Strategy для героя
        if hasattr(defender, "strategy"):
            defense = (
                defender.strategy.modify_defense(
                    defense
                )
            )
        result = max(1, damage - defense)
        print(
            f"Броня: {damage} -> {result}"
        )
        return result
# Второй обработчик: магический щит
class MagicShieldHandler(DamageHandler):
    def process(self, damage, defender):
        shield = getattr(
            defender,
            "magic_shield",
            0
        )
        if shield > 0:
            absorbed = min(damage, shield)
            damage -= absorbed
            defender.magic_shield -= absorbed
            print(
                f"Магический щит поглотил "
                f"{absorbed} урона"
            )
        return damage
# Третий обработчик: сопротивление
class ResistanceHandler(DamageHandler):
    def process(self, damage, defender):
        resistance = getattr(
            defender,
            "resistance",
            0
        )
        resistance = max(
            0,
            min(resistance, 1)
        )
        result = int(
            damage * (1 - resistance)
        )
        if resistance > 0:
            print(
                f"Сопротивление: "
                f"{damage} -> {result}"
            )
        return result
# Создание цепочки обработчиков
def create_damage_chain():
    armor = ArmorHandler()
    shield = MagicShieldHandler()
    resistance = ResistanceHandler()
    armor.set_next(shield).set_next(
        resistance
    )
    return armor
