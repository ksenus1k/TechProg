from abc import ABC, abstractmethod
class BattleStrategy(ABC):
    """Базовый класс стратегии боя."""
    @abstractmethod
    def modify_attack(self, damage):
        pass
    @abstractmethod
    def modify_defense(self, defense):
        pass
class NormalStrategy(BattleStrategy):
    """Обычная тактика."""
    def modify_attack(self, damage):
        return damage
    def modify_defense(self, defense):
        return defense
class AggressiveStrategy(BattleStrategy):
    """Агрессивная тактика: больше атаки, меньше защиты."""
    def modify_attack(self, damage):
        return damage + 10
    def modify_defense(self, defense):
        return max(0, defense - 5)
class DefensiveStrategy(BattleStrategy):
    """Защитная тактика: меньше атаки, больше защиты."""
    def modify_attack(self, damage):
        return max(1, damage - 5)
    def modify_defense(self, defense):
        return defense + 10
