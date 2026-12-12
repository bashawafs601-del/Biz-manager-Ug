import sqlite3
from datetime import datetime, date

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup

Window.clearcolor = (0.95, 0.97, 0.99, 1)


def money(amount):
    return "UGX {:,.0f}".format(amount or 0)


class BizManager(App):

    def build(self):

        self.title = "BizManager UG"

        self.db = sqlite3.connect("bizmanager.db")
        self.db.row_factory = sqlite3.Row

        self.create_database()

        main = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=8
        )

        title = Label(
            text="[b]BIZMANAGER UG[/b]\nSmart Business Assistant",
            markup=True,
            font_size="22sp",
            color=(0.05, 0.2, 0.4, 1),
            size_hint_y=None,
            height=75
        )

        main.add_widget(title)

        nav = GridLayout(
            cols=3,
            spacing=5,
            size_hint_y=None,
            height=110
        )

        buttons = [
            ("Dashboard", self.dashboard),
            ("Products", self.products),
            ("Record Sale", self.sales),
            ("Expenses", self.expenses),
            ("Debts", self.debts),
            ("Reports", self.reports)
        ]

        for name, function in buttons:

            btn = Button(
                text=name,
                font_size="14sp",
                background_normal="",
                background_color=(0.1, 0.35, 0.6, 1)
            )

            btn.bind(
                on_release=lambda x, f=function: f()
            )

            nav.add_widget(btn)

        main.add_widget(nav)

        self.content = BoxLayout(
            orientation="vertical"
        )

        main.add_widget(self.content)

        self.dashboard()

        return main

    def create_database(self):

        c = self.db.cursor()

        c.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            buying REAL,
            selling REAL,
            quantity INTEGER
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT,
            quantity INTEGER,
            total REAL,
            profit REAL,
            date TEXT
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT,
            amount REAL,
            date TEXT
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS debts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT,
            amount REAL,
            paid REAL DEFAULT 0
        )
        """)

        self.db.commit()

    def page(self, heading):

        self.content.clear_widgets()

        scroll = ScrollView()

        self.body = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=10,
            size_hint_y=None
        )

        self.body.bind(
            minimum_height=self.body.setter("height")
        )

        scroll.add_widget(self.body)

        self.content.add_widget(scroll)

        self.label(heading, 45, True)

    def label(self, text, height=45, bold=False):

        lbl = Label(
            text=f"[b]{text}[/b]" if bold else text,
            markup=True,
            size_hint_y=None,
            height=dp(height),
            color=(0.1, 0.15, 0.2, 1)
        )

        self.body.add_widget(lbl)

    def field(self, hint):

        box = TextInput(
            hint_text=hint,
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )

        self.body.add_widget(box)

        return box

    def button(self, text, function):

        btn = Button(
            text=text,
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=(0.1, 0.4, 0.65, 1)
        )

        btn.bind(on_release=lambda x: function())

        self.body.add_widget(btn)

    def message(self, text):

        box = BoxLayout(
            orientation="vertical",
            padding=10
        )

        box.add_widget(Label(text=text))

        close = Button(
            text="OK",
            size_hint_y=None,
            height=45
        )

        box.add_widget(close)

        popup = Popup(
            title="BizManager UG",
            content=box,
            size_hint=(0.85, 0.4)
        )

        close.bind(on_release=popup.dismiss)

        popup.open()

    # DASHBOARD

    def dashboard(self):

        self.page("BUSINESS DASHBOARD")

        today = date.today().isoformat()

        sales = self.db.execute(
            "SELECT SUM(total) FROM sales WHERE date LIKE ?",
            (today + "%",)
        ).fetchone()[0] or 0

        profit = self.db.execute(
            "SELECT SUM(profit) FROM sales WHERE date LIKE ?",
            (today + "%",)
        ).fetchone()[0] or 0

        expenses = self.db.execute(
            "SELECT SUM(amount) FROM expenses WHERE date LIKE ?",
            (today + "%",)
        ).fetchone()[0] or 0

        stock = self.db.execute(
            "SELECT SUM(quantity) FROM products"
        ).fetchone()[0] or 0

        debt = self.db.execute(
            "SELECT SUM(amount-paid) FROM debts"
        ).fetchone()[0] or 0

        self.label("Today's Sales: " + money(sales), 55)
        self.label("Today's Gross Profit: " + money(profit), 55)
        self.label("Today's Expenses: " + money(expenses), 55)

        self.label(
            "Estimated Profit After Expenses: "
            + money(profit - expenses),
            65
        )

        self.label("Total Stock Units: " + str(stock), 55)

        self.label("Outstanding Debts: " + money(debt), 55)

    # PRODUCTS

    def products(self):

        self.page("PRODUCT MANAGEMENT")

        name = self.field("Product name")

        buying = self.field("Buying price (UGX)")

        selling = self.field("Selling price (UGX)")

        quantity = self.field("Stock quantity")

        def save():

            try:

                n = name.text.strip()
                b = float(buying.text)
                s = float(selling.text)
                q = int(quantity.text)

                if not n or b < 0 or s < 0 or q < 0:
                    raise ValueError()

                self.db.execute("""
                INSERT INTO products(name,buying,selling,quantity)
                VALUES(?,?,?,?)
                """, (n, b, s, q))

                self.db.commit()

                self.message("Product added successfully!")

                self.products()

            except sqlite3.IntegrityError:

                self.message("This product already exists.")

            except:

                self.message("Please enter valid product information.")

        self.button("SAVE PRODUCT", save)

        self.label("AVAILABLE PRODUCTS", 45, True)

        rows = self.db.execute(
            "SELECT * FROM products ORDER BY name"
        ).fetchall()

        for p in rows:

            self.label(
                f"{p['name']} | Stock: {p['quantity']} | "
                f"Selling: {money(p['selling'])}",
                55
            )

    # SALES

    def sales(self):

        self.page("RECORD A SALE")

        products = self.db.execute(
            "SELECT * FROM products ORDER BY name"
        ).fetchall()

        if not products:

            self.label("Please add products first.")
            return

        names = [p["name"] for p in products]

        choice = Spinner(
            text="Select product",
            values=names,
            size_hint_y=None,
            height=48
        )

        self.body.add_widget(choice)

        quantity = self.field("Quantity sold")

        def save():

            try:

                if choice.text not in names:
                    raise ValueError()

                q = int(quantity.text)

                if q <= 0:
                    raise ValueError()

                product = self.db.execute(
                    "SELECT * FROM products WHERE name=?",
                    (choice.text,)
                ).fetchone()

                if q > product["quantity"]:
                    self.message("Insufficient stock!")
                    return

                total = q * product["selling"]

                profit = q * (
                    product["selling"] - product["buying"]
                )

                now = datetime.now().isoformat(
                    timespec="seconds"
                )

                self.db.execute("""
                INSERT INTO sales(product,quantity,total,profit,date)
                VALUES(?,?,?,?,?)
                """, (
                    choice.text,
                    q,
                    total,
                    profit,
                    now
                ))

                self.db.execute("""
                UPDATE products
                SET quantity=quantity-?
                WHERE name=?
                """, (q, choice.text))

                self.db.commit()

                self.message(
                    "SALE SUCCESSFUL!\n\n"
                    "Total: " + money(total) +
                    "\nProfit: " + money(profit)
                )

                self.sales()

            except:

                self.message("Please check your entries.")

        self.button("SAVE SALE", save)

    # EXPENSES

    def expenses(self):

        self.page("BUSINESS EXPENSES")

        description = self.field("Expense description")

        amount = self.field("Amount (UGX)")

        def save():

            try:

                d = description.text.strip()
                a = float(amount.text)

                if not d or a <= 0:
                    raise ValueError()

                self.db.execute("""
                INSERT INTO expenses(description,amount,date)
                VALUES(?,?,?)
                """, (
                    d,
                    a,
                    datetime.now().isoformat()
                ))

                self.db.commit()

                self.message("Expense saved successfully!")

                self.expenses()

            except:

                self.message("Enter valid expense details.")

        self.button("SAVE EXPENSE", save)

        self.label("RECENT EXPENSES", 45, True)

        rows = self.db.execute(
            "SELECT * FROM expenses ORDER BY id DESC LIMIT 10"
        ).fetchall()

        for r in rows:

            self.label(
                r["description"] + " - " + money(r["amount"]),
                45
            )

    # CUSTOMER DEBTS

    def debts(self):

        self.page("CUSTOMER DEBTS")

        customer = self.field("Customer name")

        amount = self.field("Amount owed (UGX)")

        def save():

            try:

                c = customer.text.strip()
                a = float(amount.text)

                if not c or a <= 0:
                    raise ValueError()

                self.db.execute("""
                INSERT INTO debts(customer,amount,paid)
                VALUES(?,?,0)
                """, (c, a))

                self.db.commit()

                self.message("Customer debt recorded!")

                self.debts()

            except:

                self.message("Enter valid customer information.")

        self.button("SAVE DEBT", save)

        self.label("OUTSTANDING DEBTS", 45, True)

        rows = self.db.execute(
            "SELECT * FROM debts WHERE amount>paid"
        ).fetchall()

        for r in rows:

            self.label(
                f"{r['customer']} owes "
                f"{money(r['amount'] - r['paid'])}",
                50
            )

            payment = self.field(
                "Payment received from " + r["customer"]
            )

            def record_payment(debt_id=r["id"],
                               outstanding=r["amount"]-r["paid"],
                               field=payment):

                try:

                    p = float(field.text)

                    if p <= 0 or p > outstanding:
                        raise ValueError()

                    self.db.execute(
                        "UPDATE debts SET paid=paid+? WHERE id=?",
                        (p, debt_id)
                    )

                    self.db.commit()

                    self.message("Payment recorded!")

                    self.debts()

                except:

                    self.message("Invalid payment amount.")

            self.button("RECORD PAYMENT", record_payment)

    # REPORTS

    def reports(self):

        self.page("MONTHLY BUSINESS REPORT")

        start = date.today().replace(day=1).isoformat()

        sales = self.db.execute(
            "SELECT SUM(total) FROM sales WHERE date>=?",
            (start,)
        ).fetchone()[0] or 0

        profit = self.db.execute(
            "SELECT SUM(profit) FROM sales WHERE date>=?",
            (start,)
        ).fetchone()[0] or 0

        expenses = self.db.execute(
            "SELECT SUM(amount) FROM expenses WHERE date>=?",
            (start,)
        ).fetchone()[0] or 0

        self.label("Total Sales: " + money(sales), 55)

        self.label("Gross Profit: " + money(profit), 55)

        self.label("Total Expenses: " + money(expenses), 55)

        self.label(
            "Estimated Net Profit: " + money(profit-expenses),
            65
        )

        self.label(
            "Report period: " + start + " to " +
            date.today().isoformat(),
            55
        )

    def on_stop(self):

        self.db.close()


if __name__ == "__main__":

    BizManager().run()
