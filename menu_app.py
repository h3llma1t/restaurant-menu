import json
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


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
        self.message = ""

    def load_from_json(self, file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            self.message = "Не удалось открыть файл " + file_name
            return False
        except json.JSONDecodeError:
            self.message = "Ошибка в формате JSON в файле " + file_name
            return False

        if "dishes" not in data:
            self.message = "В файле нет списка dishes"
            return False

        dishes = []
        skipped = 0
        for item in data["dishes"]:
            try:
                d = Dish(int(item["id"]), str(item["name"]), str(item["category"]), float(item["price"]))
            except (KeyError, ValueError, TypeError):
                skipped += 1
                continue
            if d.id > 0 and d.name != "" and d.price > 0:
                dishes.append(d)
            else:
                skipped += 1

        if len(dishes) == 0:
            self.message = "Меню пустое"
            return False

        self.restaurant = data.get("restaurant", "Ресторан")
        self.currency = data.get("currency", "руб.")
        self.dishes = dishes
        self.message = ""
        if skipped > 0:
            self.message = "Пропущено неправильных позиций: " + str(skipped)
        return True

    def categories(self):
        result = []
        for d in self.dishes:
            if d.category not in result:
                result.append(d.category)
        return result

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

    def clear(self):
        self.items = []

    def total(self):
        s = 0
        for item in self.items:
            s += item[0].price * item[1]
        return s


class App:
    def __init__(self, root):
        self.root = root
        self.menu = Menu()
        self.order = Order()
        if getattr(sys, "frozen", False):
            folder = os.path.dirname(sys.executable)
        else:
            folder = os.path.dirname(os.path.abspath(__file__))
        self.file_name = os.path.join(folder, "menu.json")

        root.title("Электронное меню ресторана")
        root.geometry("900x520")
        root.minsize(760, 420)

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        self.title_label = ttk.Label(top, text="", font=("Arial", 16, "bold"))
        self.title_label.pack(side="left")
        ttk.Button(top, text="Открыть JSON...", command=self.open_file).pack(side="right")
        ttk.Button(top, text="Обновить меню", command=self.reload).pack(side="right", padx=5)

        main = ttk.Frame(root, padding=(10, 0, 10, 10))
        main.pack(fill="both", expand=True)

        left = ttk.LabelFrame(main, text="Меню", padding=8)
        left.pack(side="left", fill="both", expand=True)

        filter_row = ttk.Frame(left)
        filter_row.pack(fill="x", pady=(0, 6))
        ttk.Label(filter_row, text="Категория:").pack(side="left")
        self.category_box = ttk.Combobox(filter_row, state="readonly", width=20)
        self.category_box.pack(side="left", padx=5)
        self.category_box.bind("<<ComboboxSelected>>", lambda e: self.show_menu())
        ttk.Label(filter_row, text="Поиск:").pack(side="left", padx=(10, 0))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.show_menu())
        ttk.Entry(filter_row, textvariable=self.search_var, width=18).pack(side="left", padx=5)

        self.menu_table = ttk.Treeview(left, columns=("id", "name", "category", "price"), show="headings", height=12)
        self.menu_table.heading("id", text="№")
        self.menu_table.heading("name", text="Блюдо")
        self.menu_table.heading("category", text="Категория")
        self.menu_table.heading("price", text="Цена")
        self.menu_table.column("id", width=40, anchor="center")
        self.menu_table.column("name", width=200)
        self.menu_table.column("category", width=130)
        self.menu_table.column("price", width=90, anchor="e")
        self.menu_table.pack(fill="both", expand=True)
        self.menu_table.bind("<Double-1>", lambda e: self.add_to_order())

        add_row = ttk.Frame(left)
        add_row.pack(fill="x", pady=(6, 0))
        ttk.Label(add_row, text="Количество:").pack(side="left")
        self.count_box = ttk.Spinbox(add_row, from_=1, to=50, width=5)
        self.count_box.set(1)
        self.count_box.pack(side="left", padx=5)
        ttk.Button(add_row, text="Добавить в заказ", command=self.add_to_order).pack(side="left", padx=5)

        right = ttk.LabelFrame(main, text="Заказ", padding=8)
        right.pack(side="right", fill="both", padx=(10, 0))

        self.order_table = ttk.Treeview(right, columns=("name", "count", "sum"), show="headings", height=12)
        self.order_table.heading("name", text="Блюдо")
        self.order_table.heading("count", text="Кол-во")
        self.order_table.heading("sum", text="Сумма")
        self.order_table.column("name", width=170)
        self.order_table.column("count", width=60, anchor="center")
        self.order_table.column("sum", width=100, anchor="e")
        self.order_table.pack(fill="both", expand=True)

        self.total_label = ttk.Label(right, text="", font=("Arial", 13, "bold"))
        self.total_label.pack(anchor="e", pady=6)

        buttons = ttk.Frame(right)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Удалить", command=self.remove_from_order).pack(side="left")
        ttk.Button(buttons, text="Очистить", command=self.clear_order).pack(side="left", padx=5)
        ttk.Button(buttons, text="Оформить заказ", command=self.checkout).pack(side="right")

        self.load(self.file_name)

    def load(self, file_name):
        if not self.menu.load_from_json(file_name):
            messagebox.showerror("Ошибка", self.menu.message)
            return
        if self.menu.message != "":
            messagebox.showwarning("Внимание", self.menu.message)
        self.file_name = file_name
        self.title_label.config(text=self.menu.restaurant)
        self.category_box["values"] = ["Все"] + self.menu.categories()
        self.category_box.set("Все")
        self.show_menu()
        self.show_order()

    def reload(self):
        self.load(self.file_name)

    def open_file(self):
        name = filedialog.askopenfilename(title="Выберите файл меню", filetypes=[("JSON", "*.json"), ("Все файлы", "*.*")])
        if name != "":
            self.load(name)

    def money(self, value):
        return f"{value:.2f} {self.menu.currency}"

    def show_menu(self):
        for row in self.menu_table.get_children():
            self.menu_table.delete(row)
        category = self.category_box.get()
        text = self.search_var.get().lower()
        for d in self.menu.dishes:
            if category != "Все" and d.category != category:
                continue
            if text != "" and text not in d.name.lower():
                continue
            self.menu_table.insert("", "end", iid=str(d.id), values=(d.id, d.name, d.category, self.money(d.price)))

    def show_order(self):
        for row in self.order_table.get_children():
            self.order_table.delete(row)
        for item in self.order.items:
            self.order_table.insert("", "end", iid=str(item[0].id), values=(item[0].name, item[1], self.money(item[0].price * item[1])))
        self.total_label.config(text="Итого: " + self.money(self.order.total()))

    def add_to_order(self):
        selected = self.menu_table.selection()
        if len(selected) == 0:
            messagebox.showinfo("Меню", "Сначала выберите блюдо")
            return
        try:
            count = int(self.count_box.get())
        except ValueError:
            count = 0
        if count <= 0:
            messagebox.showwarning("Меню", "Неправильное количество")
            return
        dish = self.menu.find_by_id(int(selected[0]))
        if dish is not None:
            self.order.add(dish, count)
            self.show_order()

    def remove_from_order(self):
        selected = self.order_table.selection()
        if len(selected) == 0:
            messagebox.showinfo("Заказ", "Выберите блюдо в заказе")
            return
        self.order.remove(int(selected[0]))
        self.show_order()

    def clear_order(self):
        self.order.clear()
        self.show_order()

    def checkout(self):
        if len(self.order.items) == 0:
            messagebox.showinfo("Заказ", "Заказ пустой")
            return
        text = ""
        for item in self.order.items:
            text += f"{item[0].name} x{item[1]} = {self.money(item[0].price * item[1])}\n"
        text += "\nИтого: " + self.money(self.order.total())
        if messagebox.askyesno("Оформить заказ", text + "\n\nПодтвердить заказ?"):
            messagebox.showinfo("Заказ", "Заказ принят. Спасибо!")
            self.clear_order()


root = tk.Tk()
App(root)
root.mainloop()
