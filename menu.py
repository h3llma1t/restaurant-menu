import json
import sys


class Dish:
    def __init__(self, id, name, category, price):
        self.id = id
        self.name = name
        self.category = category
        self.price = price


class Menu:
    def __init__(self):
        self.restaurant = ""
        self.currency = "руб."
        self.dishes = []

    def load_from_json(self, file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            print("Не удалось открыть файл", file_name)
            return False
        except json.JSONDecodeError:
            print("Ошибка в формате JSON в файле", file_name)
            return False

        if "dishes" not in data:
            print("В файле нет списка dishes")
            return False

        self.restaurant = data.get("restaurant", "Ресторан")
        self.currency = data.get("currency", "руб.")
        self.dishes = []

        for item in data["dishes"]:
            try:
                d = Dish(int(item["id"]), str(item["name"]), str(item["category"]), float(item["price"]))
            except (KeyError, ValueError, TypeError):
                print("Пропущена неправильная позиция в файле")
                continue
            if d.id > 0 and d.name != "" and d.price > 0:
                self.dishes.append(d)
            else:
                print("Пропущена неправильная позиция в файле")

        if len(self.dishes) == 0:
            print("Меню пустое")
            return False
        return True

    def show_all(self):
        print()
        print("===", self.restaurant, "===")
        categories = []
        for d in self.dishes:
            if d.category not in categories:
                categories.append(d.category)
        for c in categories:
            self.show_category(c)

    def show_category(self, category):
        found = False
        for d in self.dishes:
            if d.category.lower() == category.lower():
                if not found:
                    print()
                    print("--", d.category, "--")
                    found = True
                print(f"{d.id:3}. {d.name:<25}{d.price:8.2f} {self.currency}")
        if not found:
            print("Нет категории", category)

    def find_by_id(self, id):
        for d in self.dishes:
            if d.id == id:
                return d
        return None


class Order:
    def __init__(self):
        self.items = []

    def add(self, dish, count):
        for item in self.items:
            if item[0].id == dish.id:
                item[1] += count
                return
        self.items.append([dish, count])

    def remove(self, id):
        for item in self.items:
            if item[0].id == id:
                self.items.remove(item)
                return True
        return False

    def total(self):
        s = 0
        for item in self.items:
            s += item[0].price * item[1]
        return s

    def show(self, currency):
        if len(self.items) == 0:
            print("Заказ пустой")
            return
        print()
        print("--- Заказ ---")
        for item in self.items:
            print(f"{item[0].name:<25} x{item[1]:<3}{item[0].price * item[1]:10.2f} {currency}")
        print(f"Итого: {self.total():.2f} {currency}")


def read_int(text):
    try:
        return int(input(text))
    except ValueError:
        return -1


def main():
    file_name = "menu.json"
    if len(sys.argv) > 1:
        file_name = sys.argv[1]

    menu = Menu()
    if not menu.load_from_json(file_name):
        return

    order = Order()
    choice = -1
    while choice != 0:
        print()
        print("1. Показать меню")
        print("2. Показать категорию")
        print("3. Добавить блюдо в заказ")
        print("4. Удалить блюдо из заказа")
        print("5. Показать заказ")
        print("6. Загрузить меню заново")
        print("0. Выход")
        choice = read_int("Выбор: ")

        if choice == 1:
            menu.show_all()
        elif choice == 2:
            category = input("Название категории: ")
            menu.show_category(category)
        elif choice == 3:
            id = read_int("Номер блюда: ")
            dish = menu.find_by_id(id)
            if dish is None:
                print("Нет такого блюда")
                continue
            count = read_int("Количество: ")
            if count <= 0:
                print("Неправильное количество")
                continue
            order.add(dish, count)
            print("Добавлено:", dish.name, "x" + str(count))
        elif choice == 4:
            id = read_int("Номер блюда: ")
            if order.remove(id):
                print("Удалено")
            else:
                print("Этого блюда нет в заказе")
        elif choice == 5:
            order.show(menu.currency)
        elif choice == 6:
            if menu.load_from_json(file_name):
                print("Меню загружено заново")
        elif choice == 0:
            print("До свидания")
        else:
            print("Нет такого пункта")


main()
