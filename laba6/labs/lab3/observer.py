from abc import ABC, abstractmethod
from datetime import datetime
# Observer — интерфейс наблюдателя
class Observer(ABC):
    @abstractmethod
    def update(self, event, data):
        pass
# Subject — источник событий
class GameEventManager:
    def __init__(self):
        self.observers = []
    def subscribe(self, observer):
        if observer not in self.observers:
            self.observers.append(observer)
    def unsubscribe(self, observer):
        if observer in self.observers:
            self.observers.remove(observer)
    def notify(self, event, data=None):
        if data is None:
            data = {}
        for observer in self.observers:
            observer.update(event, data)
# Наблюдатель за достижениями
class AchievementObserver(Observer):
    def __init__(self):
        self.achievements = []
        self.victories = 0
    def unlock(self, achievement):
        if achievement not in self.achievements:
            self.achievements.append(achievement)
            print("\nДОСТИЖЕНИЕ:", achievement)
    def update(self, event, data):
        if event == "victory":
            self.victories += 1
            if self.victories == 1:
                self.unlock("Первая победа")
            if self.victories >= 5:
                self.unlock("Опытный воин")
        elif event == "dragon_defeated":
            self.unlock("Победитель дракона")
        elif event == "item_received":
            if data.get("rarity") == "Легендарный":
                self.unlock("Легендарная находка")
    def show_achievements(self):
        print("\nДОСТИЖЕНИЯ")
        if not self.achievements:
            print("Пока нет достижений.")
        for index, achievement in enumerate(
            self.achievements, 1
        ):
            print(f"{index}. {achievement}")
# Наблюдатель — журнал экспедиций
class ExpeditionJournal(Observer):
    def __init__(self):
        self.entries = []
    def update(self, event, data):
        timestamp = datetime.now().strftime(
            "%d.%m.%Y %H:%M"
        )
        if event == "expedition_started":
            message = (
                f"Началась экспедиция: "
                f"{data.get('location', 'Неизвестно')}"
            )
        elif event == "victory":
            message = (
                f"Победа над: "
                f"{data.get('enemy', 'Неизвестно')}"
            )
        elif event == "defeat":
            message = (
                f"Поражение от: "
                f"{data.get('enemy', 'Неизвестно')}"
            )
        elif event == "dragon_defeated":
            message = "Побеждён древний дракон!"
        elif event == "item_received":
            message = (
                f"Получен предмет: "
                f"{data.get('item', 'Неизвестно')}"
            )
        else:
            message = f"Событие: {event}"
        self.entries.append(
            f"[{timestamp}] {message}"
        )
    def show_journal(self):
        print("\nЖУРНАЛ ЭКСПЕДИЦИЙ")
        if not self.entries:
            print("Журнал пока пуст.")
        for entry in self.entries:
            print(entry)
