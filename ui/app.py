import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date

from config import DB_PATH
from database.connection import connect
from database.setup import backup_database
from services.auth_service import login, change_password
from services.erp_service import ERPService
from services.report_service import ReportService
from utils.exceptions import ERPError


COLORS = {
    "sidebar": "#14213D",
    "sidebar_light": "#1E2D50",
    "sidebar_text": "#C9D4E7",
    "canvas": "#F4F7FB",
    "panel": "#FFFFFF",
    "primary": "#4F46E5",
    "primary_hover": "#4338CA",
    "text": "#172033",
    "muted": "#667085",
    "line": "#E4E9F2",
    "success": "#16866A",
    "success_bg": "#E8F7F1",
    "warning": "#B7791F",
    "warning_bg": "#FFF4D6",
    "danger": "#C43D4B",
    "danger_bg": "#FDEBEC",
    "blue_bg": "#EEF2FF",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nexus ERP - Your Business Workspace")
        self.geometry("1280x820")
        self.minsize(1040, 680)
        self.configure(bg=COLORS["canvas"])
        self.withdraw()
        self.current_user = None
        self.service = ERPService(DB_PATH, None)
        self.reports = ReportService(DB_PATH)
        self.nav_buttons = {}
        self.configure_styles()
        self.show_login()
        self.update_idletasks()
        self.deiconify()
        self.lift()
        self.focus_force()
        self.after(100, self.lift)

    def configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=COLORS["canvas"])
        style.configure("Card.TFrame", background=COLORS["panel"])
        style.configure("TLabel", background=COLORS["canvas"], foreground=COLORS["text"],
                        font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=COLORS["canvas"], foreground=COLORS["text"],
                        font=("Segoe UI", 24, "bold"))
        style.configure("Muted.TLabel", background=COLORS["canvas"], foreground=COLORS["muted"],
                        font=("Segoe UI", 10))
        style.configure("Treeview", background="white", fieldbackground="white",
                        foreground=COLORS["text"], rowheight=34,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#F8FAFC", foreground=COLORS["text"],
                        font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#E8EAFE")],
                  foreground=[("selected", COLORS["text"])])
        style.configure("TSeparator", background=COLORS["line"])
        style.configure("TCombobox", fieldbackground="white", background="white",
                        padding=7)

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def rounded_button(self, parent, text, command, background=None, foreground="white",
                       width=None, small=False):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=background or COLORS["primary"],
            fg=foreground,
            activebackground=COLORS["primary_hover"] if not background else background,
            activeforeground=foreground,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=16 if not small else 10,
            pady=11 if not small else 7,
            font=("Segoe UI", 10 if not small else 9, "bold"),
        )
        if width:
            button.configure(width=width)
        return button

    def show_login(self):
        self.clear()
        self.current_user = None

        root = tk.Frame(self, bg=COLORS["canvas"])
        root.pack(fill="both", expand=True)
        card = tk.Frame(root, bg="white", width=900, height=530)
        card.pack(expand=True)
        card.pack_propagate(False)

        brand = tk.Frame(card, bg=COLORS["sidebar"], width=450)
        brand.pack(side="left", fill="both", expand=True)

        logo = tk.Canvas(brand, width=68, height=68, bg=COLORS["sidebar"], highlightthickness=0)
        logo.pack(pady=(48, 20), anchor="w", padx=46)
        logo.create_oval(4, 4, 64, 64, fill="#6C63FF", outline="#6C63FF")
        logo.create_text(34, 34, text="N", fill="white", font=("Segoe UI", 24, "bold"))

        tk.Label(brand, text="Nexus ERP", bg=COLORS["sidebar"], fg="white",
                 font=("Segoe UI", 28, "bold")).pack(anchor="w", padx=46)
        tk.Label(brand, text="Everything your business needs,\nall in one clear workspace.",
                 bg=COLORS["sidebar"], fg="#CBD5E1", justify="left",
                 font=("Segoe UI", 13)).pack(anchor="w", padx=46, pady=(18, 20))

        features = tk.Frame(brand, bg=COLORS["sidebar"])
        features.pack(anchor="w", padx=46)
        for text in ("People", "Sales", "Inventory", "Reports"):
            pill = tk.Frame(features, bg=COLORS["sidebar_light"])
            pill.pack(side="left", padx=(0, 7), pady=4)
            tk.Label(pill, text=text, bg=COLORS["sidebar_light"], fg="#E8EEFA",
                     font=("Segoe UI", 9), padx=9, pady=7).pack()

        form = tk.Frame(card, bg="white", width=450)
        form.pack(side="left", fill="both", expand=True)
        tk.Label(form, text="Welcome back", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=58, pady=(70, 4))
        tk.Label(form, text="Sign in to open your workspace",
                 bg="white", fg=COLORS["muted"], font=("Segoe UI", 11)).pack(anchor="w", padx=58)

        tk.Label(form, text="Username", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=58, pady=(35, 6))
        username = tk.Entry(form, font=("Segoe UI", 12), relief="solid", bd=1,
                            highlightthickness=1, highlightbackground=COLORS["line"], width=30)
        username.pack(anchor="w", padx=58, ipady=10)

        tk.Label(form, text="Password", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=58, pady=(18, 6))
        password = tk.Entry(form, font=("Segoe UI", 12), relief="solid", bd=1,
                            show="*", highlightthickness=1, highlightbackground=COLORS["line"], width=30)
        password.pack(anchor="w", padx=58, ipady=10)

        error = tk.Label(form, text="", bg="white", fg=COLORS["danger"],
                         font=("Segoe UI", 9), wraplength=300)
        error.pack(anchor="w", padx=58, pady=(8, 0))

        def submit(event=None):
            if not username.get().strip() or not password.get():
                error.configure(text="Enter both username and password.")
                return
            try:
                self.current_user = login(username.get().strip(), password.get())
                self.service = ERPService(DB_PATH, self.current_user)
                self.show_main()
            except ERPError as exc:
                error.configure(text=str(exc))
                password.delete(0, tk.END)
                password.focus_set()

        sign_in = self.rounded_button(form, "Sign in", submit, width=25)
        sign_in.pack(anchor="w", padx=58, pady=(12, 12))

        hint = tk.Frame(form, bg="#F8FAFC", width=300, height=48)
        hint.pack(anchor="w", padx=58)
        hint.pack_propagate(False)
        tk.Label(hint, text="Demo login", bg="#F8FAFC", fg=COLORS["muted"],
                 font=("Segoe UI", 9, "bold")).place(x=12, y=7)
        tk.Label(hint, text="admin  /  admin123", bg="#F8FAFC", fg=COLORS["text"],
                 font=("Segoe UI", 10)).place(x=12, y=24)

        username.bind("<Return>", lambda event: password.focus_set())
        password.bind("<Return>", submit)
        username.focus_set()
        self.update_idletasks()

    def show_main(self):
        self.clear()
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = tk.Frame(self, bg=COLORS["sidebar"], width=235)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = tk.Frame(sidebar, bg=COLORS["sidebar"])
        brand.pack(fill="x", padx=20, pady=(24, 22))
        tk.Label(brand, text="N", bg="#6C63FF", fg="white", width=2,
                 font=("Segoe UI", 14, "bold"), pady=5).pack(side="left")
        tk.Label(brand, text=" Nexus ERP", bg=COLORS["sidebar"], fg="white",
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=8)

        nav_items = [
            ("01", "Dashboard", self.show_dashboard),
            ("02", "Employees", lambda: self.show_table_page("employees")),
            ("03", "Customers", lambda: self.show_table_page("customers")),
            ("04", "Products", lambda: self.show_table_page("products")),
            ("05", "Create Sale", self.show_sales),
            ("06", "Payroll", self.show_payroll),
            ("07", "Reports", self.show_reports),
        ]
        for number, label, command in nav_items:
            button = tk.Button(
                sidebar, text=f"  {number}   {label}", command=command,
                bg=COLORS["sidebar"], fg=COLORS["sidebar_text"],
                activebackground=COLORS["sidebar_light"], activeforeground="white",
                relief="flat", bd=0, anchor="w", padx=16, pady=10,
                cursor="hand2", font=("Segoe UI", 10),
            )
            button.pack(fill="x", padx=10, pady=1)
            self.nav_buttons[label] = button

        separator = tk.Frame(sidebar, bg="#31415F", height=1)
        separator.pack(fill="x", padx=20, pady=18)

        for label, command in (
            ("Backup database", self.backup),
            ("Change password", self.change_password),
            ("Logout", self.show_login),
        ):
            tk.Button(sidebar, text=f"  {label}", command=command,
                      bg=COLORS["sidebar"], fg=COLORS["sidebar_text"],
                      activebackground=COLORS["sidebar_light"], activeforeground="white",
                      relief="flat", bd=0, anchor="w", padx=16, pady=9,
                      cursor="hand2", font=("Segoe UI", 9)).pack(fill="x", padx=10, pady=1)

        profile = tk.Frame(sidebar, bg=COLORS["sidebar_light"])
        profile.pack(side="bottom", fill="x", padx=12, pady=12)
        tk.Label(profile, text=self.current_user["username"][0].upper(),
                 bg="#6C63FF", fg="white", width=3, font=("Segoe UI", 11, "bold"),
                 pady=7).pack(side="left", padx=(10, 8), pady=10)
        tk.Label(profile,
                 text=f"{self.current_user['username']}\n{self.current_user['role']}",
                 bg=COLORS["sidebar_light"], fg="white", justify="left",
                 font=("Segoe UI", 9)).pack(side="left", pady=10)

        self.content = tk.Frame(self, bg=COLORS["canvas"])
        self.content.grid(row=0, column=1, sticky="nsew")
        self.show_dashboard()

    def set_active_nav(self, label):
        for name, button in self.nav_buttons.items():
            button.configure(
                bg=COLORS["sidebar_light"] if name == label else COLORS["sidebar"],
                fg="white" if name == label else COLORS["sidebar_text"],
            )

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def page_header(self, title, subtitle=None):
        header = tk.Frame(self.content, bg=COLORS["canvas"])
        header.pack(fill="x", padx=32, pady=(24, 14))
        tk.Label(header, text=title, bg=COLORS["canvas"], fg=COLORS["text"],
                 font=("Segoe UI", 23, "bold")).pack(side="left", anchor="w")
        if subtitle:
            tk.Label(header, text=subtitle, bg=COLORS["canvas"], fg=COLORS["muted"],
                     font=("Segoe UI", 9)).pack(side="left", padx=12, pady=(8, 0))
        return header

    def toast(self, message, success=True):
        toast = tk.Frame(self, bg=COLORS["success"] if success else COLORS["danger"])
        toast.place(relx=0.5, rely=0.94, anchor="center")
        tk.Label(toast, text=message, bg=COLORS["success"] if success else COLORS["danger"],
                 fg="white", font=("Segoe UI", 10, "bold"), padx=18, pady=10).pack()
        self.after(2800, toast.destroy)

    def show_dashboard(self):
        self.clear_content()
        self.set_active_nav("Dashboard")
        self.page_header("Business Dashboard", "A clear view of today's operations")
        values = self.reports.dashboard()

        cards = [
            ("Employees", values["employees"], "TEAM", COLORS["blue_bg"], "#4F46E5"),
            ("Customers", values["customers"], "CUSTOMERS", "#ECFDF5", "#16866A"),
            ("Products", values["products"], "STOCK", "#FFF7ED", "#C77800"),
            ("Sales", f"Rs. {values['sales']:,.0f}", "REVENUE", "#EEF2FF", "#4F46E5"),
            ("Inventory Value", f"Rs. {values['inventory_value']:,.0f}", "ASSETS", "#FDF2F8", "#BE3B7A"),
            ("Outstanding", f"Rs. {values['outstanding']:,.0f}", "DUE", "#FDECEC", "#C43D4B"),
        ]
        grid = tk.Frame(self.content, bg=COLORS["canvas"])
        grid.pack(fill="x", padx=24)
        for index, (label, value, tag, bg, accent) in enumerate(cards):
            card = tk.Frame(grid, bg="white", highlightthickness=1,
                            highlightbackground=COLORS["line"])
            card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=8, pady=8)
            card.grid_columnconfigure(0, weight=1)
            tk.Label(card, text=tag, bg=bg, fg=accent, padx=9, pady=5,
                     font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w",
                                                        padx=16, pady=(14, 8))
            tk.Label(card, text=str(value), bg="white", fg=COLORS["text"],
                     font=("Segoe UI", 18, "bold")).grid(row=1, column=0, sticky="w",
                                                         padx=16, pady=(2, 2))
            tk.Label(card, text=label, bg="white", fg=COLORS["muted"],
                     font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w",
                                               padx=16, pady=(0, 14))
        for column in range(3):
            grid.grid_columnconfigure(column, weight=1)

        alerts = tk.Frame(self.content, bg=COLORS["canvas"])
        alerts.pack(fill="x", padx=32, pady=(14, 8))
        low_count = len(self.reports.low_stock())
        overdue_count = len(self.reports.overdue_payments())
        for text, background, foreground in (
            (f"{low_count} products need restocking", COLORS["warning_bg"], COLORS["warning"]),
            (f"{overdue_count} overdue invoices", COLORS["danger_bg"], COLORS["danger"]),
        ):
            tk.Label(alerts, text=text, bg=background, fg=foreground,
                     font=("Segoe UI", 9, "bold"), padx=12, pady=8).pack(side="left", padx=(0, 8))

        quick = tk.Frame(self.content, bg="white", highlightthickness=1,
                         highlightbackground=COLORS["line"])
        quick.pack(fill="x", padx=32, pady=(14, 24))
        tk.Label(quick, text="Quick actions", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=18, pady=(14, 8))
        row = tk.Frame(quick, bg="white")
        row.pack(anchor="w", padx=10, pady=(0, 14))
        self.rounded_button(row, "+ Add customer",
                            lambda: self.open_add_form("customers"), small=True).pack(side="left", padx=8)
        self.rounded_button(row, "+ Add product",
                            lambda: self.open_add_form("products"), small=True).pack(side="left", padx=8)
        self.rounded_button(row, "Create sale", self.show_sales,
                            background="#16866A", small=True).pack(side="left", padx=8)
        self.rounded_button(row, "View reports", self.show_reports,
                            background="#475569", small=True).pack(side="left", padx=8)

    def show_table_page(self, table):
        self.clear_content()
        titles = {"employees": "Employees", "customers": "Customers", "products": "Products"}
        self.set_active_nav(titles[table])
        header = self.page_header(titles[table], "Search, review, and add records")
        self.rounded_button(header, "+  Add record",
                            lambda: self.open_add_form(table), small=True).pack(side="right")

        toolbar = tk.Frame(self.content, bg="white", highlightthickness=1,
                           highlightbackground=COLORS["line"])
        toolbar.pack(fill="x", padx=32, pady=(0, 10))
        tk.Label(toolbar, text="Search", bg="white", fg=COLORS["muted"],
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(14, 8), pady=10)
        search = tk.Entry(toolbar, font=("Segoe UI", 10), relief="solid", bd=1,
                          highlightthickness=1, highlightbackground=COLORS["line"])
        search.pack(side="left", pady=10, ipady=5, ipadx=8)

        panel = tk.Frame(self.content, bg="white", highlightthickness=1,
                         highlightbackground=COLORS["line"])
        panel.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        tree = ttk.Treeview(panel, show="headings")
        vertical = ttk.Scrollbar(panel, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(panel, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        panel.grid_rowconfigure(0, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        def load(event=None):
            try:
                rows = self.service.list_records(table, 500, search.get().strip() or None)
            except ERPError as exc:
                self.toast(str(exc), False)
                return
            tree.delete(*tree.get_children())
            if not rows:
                tree["columns"] = ("message",)
                tree.heading("message", text="No results")
                tree.column("message", width=400)
                tree.insert("", "end", values=("No matching records found",))
                return
            columns = list(rows[0].keys())
            tree["columns"] = columns
            for column in columns:
                heading = column.replace("_", " ").title()
                tree.heading(column, text=heading)
                tree.column(column, width=max(110, min(190, len(heading) * 12)),
                            stretch=True, anchor="w")
            for row in rows:
                tree.insert("", "end", values=[row[column] for column in columns])

        search.bind("<KeyRelease>", load)
        load()

    def open_add_form(self, table):
        dialog = tk.Toplevel(self)
        dialog.title("Add a record")
        dialog.geometry("480x520")
        dialog.minsize(460, 500)
        dialog.configure(bg="white")
        dialog.transient(self)
        dialog.grab_set()

        tk.Label(dialog, text="Add new record", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=32, pady=(24, 4))
        tk.Label(dialog, text="Complete the fields below. A red asterisk means required.",
                 bg="white", fg=COLORS["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=32)

        if table == "customers":
            specs = [("Code *", "CUS-"), ("Name *", ""), ("Category", ""),
                     ("Phone", ""), ("Email", ""), ("Address", "")]
        elif table == "employees":
            specs = [("Code *", "EMP-"), ("Name *", ""), ("Department ID *", ""),
                     ("Designation *", ""), ("Base salary *", ""), ("Performance score", "0")]
        else:
            specs = [("SKU *", "PRD-"), ("Name *", ""), ("Category ID *", ""),
                     ("Supplier ID *", ""), ("Unit price *", ""), ("Unit cost *", ""),
                     ("Quantity", "0"), ("Minimum stock", "0")]

        fields = {}
        form = tk.Frame(dialog, bg="white")
        form.pack(fill="both", expand=True, padx=32, pady=12)
        for index, (label, default) in enumerate(specs):
            tk.Label(form, text=label, bg="white", fg=COLORS["text"],
                     font=("Segoe UI", 9, "bold")).grid(row=index, column=0, sticky="w", pady=5)
            entry = tk.Entry(form, font=("Segoe UI", 10), relief="solid", bd=1,
                             highlightthickness=1, highlightbackground=COLORS["line"])
            entry.grid(row=index, column=1, sticky="ew", padx=(18, 0), pady=5, ipady=5)
            entry.insert(0, default)
            fields[label] = entry
        form.grid_columnconfigure(1, weight=1)

        actions = tk.Frame(dialog, bg="white")
        actions.pack(fill="x", padx=32, pady=(5, 24))

        def save():
            values = {label: entry.get().strip() for label, entry in fields.items()}
            try:
                if table == "customers":
                    self.service.add_customer(values["Code *"], values["Name *"], values["Category"],
                                              values["Phone"], values["Email"], values["Address"])
                elif table == "employees":
                    self.service.add_employee(values["Code *"], values["Name *"],
                                              int(values["Department ID *"]),
                                              values["Designation *"], float(values["Base salary *"]),
                                              float(values["Performance score"]))
                else:
                    self.service.add_product(values["SKU *"], values["Name *"],
                                             int(values["Category ID *"]), int(values["Supplier ID *"]),
                                             float(values["Unit price *"]), float(values["Unit cost *"]),
                                             int(values["Quantity"]), int(values["Minimum stock"]))
                dialog.destroy()
                self.show_table_page(table)
                self.toast("Record saved successfully")
            except (ERPError, ValueError) as exc:
                messagebox.showerror("Please check the details", str(exc), parent=dialog)

        tk.Button(actions, text="Cancel", command=dialog.destroy, bg="#F1F5F9",
                  fg=COLORS["text"], relief="flat", padx=16, pady=9,
                  font=("Segoe UI", 9, "bold")).pack(side="left")
        self.rounded_button(actions, "Save record", save, small=True).pack(side="right")

    def choices(self, sql):
        db = connect(DB_PATH)
        try:
            return [(row["id"], row["name"]) for row in db.execute(sql).fetchall()]
        finally:
            db.close()

    def show_sales(self):
        self.clear_content()
        self.set_active_nav("Create Sale")
        self.page_header("Create a Sale", "Step 1: choose customer and products")

        panel = tk.Frame(self.content, bg="white", highlightthickness=1,
                         highlightbackground=COLORS["line"])
        panel.pack(fill="x", padx=32, pady=10)

        customers = self.choices("SELECT id,name FROM customers ORDER BY name")
        products = self.choices("SELECT id,name FROM products WHERE status='Active' ORDER BY name")
        tk.Label(panel, text="Customer", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, padx=18, pady=(16, 4), sticky="w")
        customer = ttk.Combobox(panel, state="readonly", width=34)
        customer["values"] = [f"{name}  (ID {record_id})" for record_id, name in customers]
        customer.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="w")

        tk.Label(panel, text="Product", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=1, padx=18, pady=(16, 4), sticky="w")
        product = ttk.Combobox(panel, state="readonly", width=34)
        product["values"] = [f"{name}  (ID {record_id})" for record_id, name in products]
        product.grid(row=1, column=1, padx=18, pady=(0, 16), sticky="w")

        tk.Label(panel, text="Quantity", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=2, padx=18, pady=(16, 4), sticky="w")
        quantity = tk.Entry(panel, width=10, font=("Segoe UI", 10), relief="solid", bd=1)
        quantity.insert(0, "1")
        quantity.grid(row=1, column=2, padx=18, pady=(0, 16), ipady=5)

        discount = tk.Entry(panel, width=10)
        tax = tk.Entry(panel, width=10)
        discount.insert(0, "0")
        tax.insert(0, "0")
        tk.Label(panel, text="Discount %", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=2, column=0, padx=18, pady=(0, 4), sticky="w")
        discount.grid(row=3, column=0, padx=18, pady=(0, 16), sticky="w", ipady=5)
        tk.Label(panel, text="Tax %", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=2, column=1, padx=18, pady=(0, 4), sticky="w")
        tax.grid(row=3, column=1, padx=18, pady=(0, 16), sticky="w", ipady=5)

        result = tk.Label(panel, text="", bg="white", fg=COLORS["success"],
                          font=("Segoe UI", 10, "bold"))
        result.grid(row=4, column=0, columnspan=3, pady=(2, 14), padx=18, sticky="w")

        def complete():
            try:
                if not customer.get() or not product.get():
                    raise ERPError("Choose a customer and product.")
                customer_id = int(customer.get().rsplit("ID ", 1)[1].rstrip(")"))
                product_id = int(product.get().rsplit("ID ", 1)[1].rstrip(")"))
                data = self.service.create_sale(
                    customer_id,
                    [(product_id, int(quantity.get()))],
                    float(discount.get()),
                    float(tax.get()),
                )
                result.configure(
                    text=f"Success: Order {data['order_id']}  |  Invoice {data['invoice_id']}  |  Rs. {data['total']:,.2f}"
                )
                self.toast("Sale completed successfully")
            except (ERPError, ValueError) as exc:
                messagebox.showerror("Could not complete sale", str(exc))

        self.rounded_button(panel, "Complete sale", complete).grid(
            row=3, column=2, padx=18, pady=(0, 16), sticky="w"
        )

    def show_payroll(self):
        self.clear_content()
        self.set_active_nav("Payroll")
        self.page_header("Payroll", "Generate a monthly payslip")
        panel = tk.Frame(self.content, bg="white", highlightthickness=1,
                         highlightbackground=COLORS["line"])
        panel.pack(fill="x", padx=32, pady=12)

        employees = self.choices("SELECT id,name FROM employees WHERE status='Active' ORDER BY name")
        tk.Label(panel, text="Employee", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, padx=18, pady=(16, 4), sticky="w")
        employee = ttk.Combobox(panel, state="readonly", width=36)
        employee["values"] = [f"{name}  (ID {record_id})" for record_id, name in employees]
        employee.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="w")

        tk.Label(panel, text="Pay month", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=1, padx=18, pady=(16, 4), sticky="w")
        month = tk.Entry(panel, width=16, font=("Segoe UI", 10), relief="solid", bd=1)
        month.insert(0, date.today().strftime("%Y-%m"))
        month.grid(row=1, column=1, padx=18, pady=(0, 16), ipady=5, sticky="w")

        output = tk.Label(panel, text="", bg="white", fg=COLORS["success"],
                          font=("Segoe UI", 11, "bold"))
        output.grid(row=2, column=0, columnspan=3, padx=18, pady=(0, 16), sticky="w")

        def generate():
            try:
                if not employee.get():
                    raise ERPError("Choose an employee.")
                employee_id = int(employee.get().rsplit("ID ", 1)[1].rstrip(")"))
                data = self.service.generate_payroll(employee_id, month.get())
                output.configure(
                    text=f"Net salary: Rs. {data['net']:,.2f}  |  Payable days: "
                         f"{data['payable_days']}  |  Deductions: Rs. {data['deductions']:,.2f}"
                )
                self.toast("Payslip generated successfully")
            except (ERPError, ValueError) as exc:
                messagebox.showerror("Could not generate payroll", str(exc))

        self.rounded_button(panel, "Generate payslip", generate).grid(
            row=1, column=2, padx=18, pady=(0, 16), sticky="w"
        )

    def show_reports(self):
        self.clear_content()
        self.set_active_nav("Reports")
        self.page_header("Business Reports", "Choose a report to explore")
        options = [
            ("Top customers", self.reports.top_customers),
            ("Category revenue", self.reports.category_revenue),
            ("Monthly growth", self.reports.monthly_sales_growth),
            ("Low stock", self.reports.low_stock),
            ("Department payroll", self.reports.department_payroll),
            ("Project utilization", self.reports.project_budget_utilization),
            ("Overdue payments", self.reports.overdue_payments),
            ("Profit and loss", self.reports.profit_loss),
            ("Projects over budget", self.reports.projects_over_budget),
        ]
        left = tk.Frame(self.content, bg="white", highlightthickness=1,
                        highlightbackground=COLORS["line"])
        left.pack(side="left", fill="y", padx=(32, 8), pady=(8, 24), ipadx=8)
        right = tk.Frame(self.content, bg="white", highlightthickness=1,
                         highlightbackground=COLORS["line"])
        right.pack(side="left", fill="both", expand=True, padx=(8, 32), pady=(8, 24))

        tree = ttk.Treeview(right, show="headings")
        yscroll = ttk.Scrollbar(right, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=yscroll.set)
        tree.pack(side="left", fill="both", expand=True)
        yscroll.pack(side="right", fill="y")

        def run_report(name, function):
            rows = function()
            tree.delete(*tree.get_children())
            if not rows:
                tree["columns"] = ("message",)
                tree.heading("message", text=name)
                tree.column("message", width=500)
                tree.insert("", "end", values=("No matching records found",))
                return
            columns = list(rows[0].keys())
            tree["columns"] = columns
            for column in columns:
                heading = column.replace("_", " ").title()
                tree.heading(column, text=heading)
                tree.column(column, width=max(130, len(heading) * 12), stretch=True)
            for row in rows:
                tree.insert("", "end", values=[row[column] for column in columns])

        for name, function in options:
            button = tk.Button(
                left, text=name, command=lambda n=name, f=function: run_report(n, f),
                bg="white", fg=COLORS["text"], activebackground=COLORS["blue_bg"],
                activeforeground=COLORS["primary"], relief="flat", anchor="w",
                padx=12, pady=8, cursor="hand2", font=("Segoe UI", 9),
            )
            button.pack(fill="x", padx=8, pady=2)
        run_report(*options[0])

    def backup(self):
        if not messagebox.askyesno("Backup database",
                                   "Create a backup copy of the current database?",
                                   parent=self):
            return
        try:
            path = backup_database()
            self.toast("Database backup created")
            messagebox.showinfo("Backup created", f"Saved at:\n{path}", parent=self)
        except Exception as exc:
            messagebox.showerror("Backup failed", str(exc), parent=self)

    def change_password(self):
        old = simpledialog.askstring("Change password", "Current password:",
                                     show="*", parent=self)
        if old is None:
            return
        new = simpledialog.askstring("Change password", "New password:",
                                     show="*", parent=self)
        if new is None:
            return
        try:
            change_password(self.current_user["id"], old, new)
            self.toast("Password changed successfully")
        except ERPError as exc:
            messagebox.showerror("Password change failed", str(exc), parent=self)
