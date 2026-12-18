
from .facade import GameFacade


def create_hero_menu(game):
    print("\nСОЗДАНИЕ ГЕРОЯ")

    name = input("Введите имя героя: ").strip()

    if not name:
        name = "Артур"

    print("\nВыберите класс:")
    print("1. Воин")
    print("2. Маг")
    print("3. Следопыт")

    hero_class = input(
        "Ваш выбор: "
    ).strip()

    game.create_hero(name, hero_class)


def choose_strategy_menu(game):
    print("\nВЫБОР ТАКТИКИ")
    print("1. Обычная")
    print("2. Агрессивная")
    print("3. Защитная")

    choice = input(
        "Выберите тактику: "
    ).strip()

    game.change_strategy(choice)


def read_item_index():
    try:
        number = int(
            input("Номер предмета: ")
        )

        return number - 1

    except ValueError:
        print("Введите число.")
        return None


def show_menu():
    print("\nГЛАВНОЕ МЕНЮ")
    print("1. Экспедиция в лес")
    print("2. Экспедиция в подземелье")
    print("3. Экспедиция в замок")
    print("4. Сражение с драконом")
    print("5. Характеристики героя")
    print("6. Инвентарь")
    print("7. Экипировать предмет")
    print("8. Восстановить здоровье (20 золота)")
    print("9. Зачаровать предмет (15 золота)")
    print("10. Получить одержимое оружие")
    print("11. Достижения")
    print("12. Журнал экспедиций")
    print("13. Изменить тактику боя")
    print("14. Сохранить игру")
    print("15. Загрузить игру")
    print("0. Выход")


def start_game():
    print("RPG ПРИКЛЮЧЕНИЕ")

    # Facade
    game = GameFacade()

    create_hero_menu(game)

    while game.hero is not None:
        if game.hero.health <= 0:
            print("\nИГРА ОКОНЧЕНА!")
            print("Герой потерял всё здоровье.")
            break

        show_menu()

        choice = input(
            "\nВыберите действие: "
        ).strip()

        if choice in ("1", "2", "3", "4"):
            game.start_expedition(choice)

        elif choice == "5":
            game.show_hero()

        elif choice == "6":
            game.show_inventory()

        elif choice == "7":
            game.show_inventory()

            index = read_item_index()

            if index is not None:
                game.equip_item(index)

        elif choice == "8":
            game.heal_hero()

        elif choice == "9":
            game.show_inventory()

            index = read_item_index()

            if index is not None:
                game.enchant_item(index)

        elif choice == "10":
            game.get_possessed_weapon()

        elif choice == "11":
            game.show_achievements()

        elif choice == "12":
            game.show_journal()

        elif choice == "13":
            choose_strategy_menu(game)

        elif choice == "14":
            game.save_game()

        elif choice == "15":
            game.load_game()

        elif choice == "0":
            print("\nСпасибо за игру!")
            break

        else:
            print("Неверная команда.")


if __name__ == "__main__":
    start_game()
