from .core import Dice
class EnemyDecorator:
    """Базовый декоратор противника."""
    def __init__(self, enemy):
        self.enemy = enemy
    @property
    def name(self):
        return self.enemy.name
    @property
    def health(self):
        return self.enemy.health
    @health.setter
    def health(self, value):
        self.enemy.health = value
    @property
    def max_health(self):
        return self.enemy.max_health
    @property
    def attack(self):
        return self.enemy.attack
    @property
    def defense(self):
        return self.enemy.defense
    def is_alive(self):
        return self.health > 0
    def show_info(self):
        print("Противник:", self.name)
        print("Здоровье:", self.health)
        print("Атака:", self.attack)
        print("Защита:", self.defense)
    def roll_damage(self):
        return self.enemy.roll_damage()
    def receive_hit(self, damage):
        actual = min(
            self.health,
            max(1, damage - self.defense)
        )
        self.health -= actual
        return actual
class StrongEnemy(EnemyDecorator):
    """Усиление атаки противника."""
    @property
    def name(self):
        return "Сильный " + self.enemy.name
    @property
    def attack(self):
        return self.enemy.attack + 10
    def roll_damage(self):
        damage, critical = self.enemy.roll_damage()
        return damage + 10, critical
class ArmoredEnemy(EnemyDecorator):
    """Дополнительная защита противника."""
    @property
    def name(self):
        return "Бронированный " + self.enemy.name
    @property
    def defense(self):
        return self.enemy.defense + 5
class DoubleAttackEnemy(EnemyDecorator):
    """"Противник с усиленной двойной атакой."""
    @property
    def name(self):
        return "Двойной " + self.enemy.name
    def roll_damage(self):
        first_damage, first_critical = (
            self.enemy.roll_damage()
        )
        second_damage, second_critical = (
            self.enemy.roll_damage()
        )
        return (
            first_damage + second_damage,
            first_critical or second_critical
        )
