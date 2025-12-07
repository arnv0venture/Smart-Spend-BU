import tkinter as tk
from tkinter import ttk, simpledialog
from tkinter import messagebox
import tracker_logic
import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.font_manager as fm

class ExpenseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Spend BU: Student Expense Tracker")
        self.geometry("950x700")
        self.resizable(False, False) 

        self.bg_dark = "#121212"
        self.bg_medium = "#1E1E1E"
        self.bg_light = "#2C2C2C"
        self.text_light = "#F0F0F0"
        self.accent_orange = "#FF9500"
        self.accent_purple = "#9B59B6"
        self.accent_red = "#E74C3C"
        self.accent_red_active = "#C0392B"
        self.grey_text = "#9E9E9E"
        self.border_color = "#444444"
        self.progress_green = "#2ECC71"
        self.progress_yellow = "#F1C40F" 

        self.configure(bg=self.bg_dark)
        
        style = ttk.Style(self)
        style.theme_use('clam')

        self.default_font = ('Helvetica Neue', 10)
        self.heading_font = ('Helvetica Neue', 12, 'bold')
        self.large_heading_font = ('Helvetica Neue', 18, 'bold')

        style.configure(".", font=self.default_font, background=self.bg_dark, foreground=self.text_light)
        style.configure("TFrame", background=self.bg_dark)
        style.configure("TLabel", background=self.bg_dark, foreground=self.text_light)
        
        style.configure("TCombobox", 
                        fieldbackground=self.bg_light, 
                        foreground=self.text_light, 
                        background=self.bg_light,
                        bordercolor=self.border_color,
                        arrowcolor=self.text_light,
                        padding=5)
        style.map("TCombobox", 
                  selectbackground=[('readonly', self.accent_orange)],
                  selectforeground=[('readonly', "white")])
        
        style.configure("TNotebook", background=self.bg_dark, borderwidth=0)
        style.configure("TNotebook.Tab", 
                        background=self.bg_medium, 
                        foreground=self.grey_text, 
                        padding=[15, 8], 
                        font=self.heading_font,
                        borderwidth=0)
        style.map("TNotebook.Tab", 
                  background=[("selected", self.bg_light)], 
                  foreground=[("selected", self.accent_orange)])
        
        style.configure("TButton", 
                        background=self.accent_orange, 
                        foreground="white", 
                        font=self.heading_font, 
                        padding=10, 
                        borderwidth=0)
        style.map("TButton", 
                  background=[('active', '#E88900')])

        style.configure("Delete.TButton", 
                        background=self.bg_light, 
                        foreground=self.accent_red, 
                        font=self.heading_font, 
                        padding=10, 
                        borderwidth=1,
                        bordercolor=self.accent_red)
        style.map("Delete.TButton", 
                  background=[('active', self.accent_red_active)], 
                  foreground=[('active', 'white')],
                  bordercolor=[('active', self.accent_red_active)])

        style.configure("Treeview", 
                        background=self.bg_medium, 
                        foreground=self.text_light, 
                        fieldbackground=self.bg_medium, 
                        borderwidth=0, 
                        rowheight=30)
        style.configure("Treeview.Heading", 
                        background=self.bg_dark, 
                        foreground=self.grey_text, 
                        font=self.heading_font, 
                        padding=5)
        style.map("Treeview.Heading", 
                  background=[('active', self.bg_medium)],
                  foreground=[('active', self.accent_orange)])
        style.map('Treeview', 
                  background=[('selected', self.accent_purple)],
                  foreground=[('selected', self.text_light)])
        
        # Style for Progress Bar
        style.configure("Horizontal.TProgressbar", background=self.progress_green, troughcolor=self.bg_light, bordercolor=self.bg_dark, lightcolor=self.progress_green, darkcolor=self.progress_green)

        self.campus_menus = tracker_logic.get_campus_menus()
        self.expenses = tracker_logic.load_expenses()
        self.monthly_budget = tracker_logic.load_budget()
        
        self.create_widgets()
        self.refresh_all_data()
        
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

    def create_widgets(self):
        
        header_frame = tk.Frame(self, bg=self.bg_dark, padx=20, pady=10)
        header_frame.pack(fill=tk.X, anchor="n")
        
        # Header Layout
        header_inner = tk.Frame(header_frame, bg=self.bg_dark)
        header_inner.pack(fill=tk.X)
        
        ttk.Label(header_inner, text="Smart Spend BU", font=self.large_heading_font, 
                  foreground=self.accent_orange, background=self.bg_dark).pack(side=tk.LEFT, pady=5)
        
        # Budget Display in Header
        self.budget_frame = tk.Frame(header_inner, bg=self.bg_dark)
        self.budget_frame.pack(side=tk.RIGHT, pady=5)
        
        self.budget_label = ttk.Label(self.budget_frame, text=f"Budget: ₹{self.monthly_budget:.0f}", font=self.heading_font, foreground=self.text_light)
        self.budget_label.pack(side=tk.LEFT, padx=(0, 10))
        
        edit_budget_btn = ttk.Button(self.budget_frame, text="Set Limit", command=self.set_budget_gui, style="TButton")
        edit_budget_btn.pack(side=tk.LEFT)

        # Progress Bar for Budget
        self.progress_frame = tk.Frame(header_frame, bg=self.bg_dark, pady=5)
        self.progress_frame.pack(fill=tk.X)
        self.budget_progress = ttk.Progressbar(self.progress_frame, orient="horizontal", length=100, mode="determinate", style="Horizontal.TProgressbar")
        self.budget_progress.pack(fill=tk.X)
        
        
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        self.add_tab = ttk.Frame(self.notebook, padding="25")
        self.view_tab = ttk.Frame(self.notebook, padding="25")
        self.menu_tab = ttk.Frame(self.notebook, padding="25")

        self.notebook.add(self.add_tab, text="Add Expense")
        self.notebook.add(self.view_tab, text="View & Analyze")
        self.notebook.add(self.menu_tab, text="Campus Menus")

        self.create_add_tab()
        self.create_view_tab()
        self.create_menu_tab()

    def check_custom_category(self, event):
        if self.category_combobox.get() == "Other":
            self.category_combobox.config(state="normal")
            self.category_combobox.delete(0, tk.END)
        else:
            self.category_combobox.config(state="readonly")
            self.focus()

    def create_add_tab(self):
        
        ttk.Label(self.add_tab, text="Add a New Transaction", 
                  font=self.large_heading_font, 
                  foreground=self.text_light).pack(pady=(0, 25), anchor="w")

        add_frame = tk.Frame(self.add_tab, bg=self.bg_medium, padx=30, pady=30)
        add_frame.pack(pady=0, padx=0, fill=tk.X, expand=False)
        
        add_frame.columnconfigure(1, weight=1)

        row_idx = 0
        
        ttk.Label(add_frame, text="Date (YYYY-MM-DD):", background=self.bg_medium, foreground=self.grey_text).grid(row=row_idx, column=0, padx=10, pady=10, sticky="w")
        date_frame = tk.Frame(add_frame, bg=self.bg_light, highlightbackground=self.border_color, highlightthickness=1)
        date_frame.grid(row=row_idx, column=1, padx=10, pady=10, sticky="ew")
        self.date_entry = tk.Entry(date_frame, bg=self.bg_light, fg=self.text_light, borderwidth=0, insertbackground=self.text_light, font=self.default_font)
        self.date_entry.pack(padx=8, pady=8, fill=tk.X, expand=True)
        self.date_entry.insert(0, datetime.date.today().isoformat())
        
        row_idx += 1
        
        ttk.Label(add_frame, text="Amount (₹):", background=self.bg_medium, foreground=self.grey_text).grid(row=row_idx, column=0, padx=10, pady=10, sticky="w")
        amount_frame = tk.Frame(add_frame, bg=self.bg_light, highlightbackground=self.border_color, highlightthickness=1)
        amount_frame.grid(row=row_idx, column=1, padx=10, pady=10, sticky="ew")
        self.amount_entry = tk.Entry(amount_frame, bg=self.bg_light, fg=self.text_light, borderwidth=0, insertbackground=self.text_light, font=self.default_font)
        self.amount_entry.pack(padx=8, pady=8, fill=tk.X, expand=True)

        row_idx += 1
        
        ttk.Label(add_frame, text="Category:", background=self.bg_medium, foreground=self.grey_text).grid(row=row_idx, column=0, padx=10, pady=10, sticky="w")
        
        existing_cats = set()
        if self.expenses:
            for exp in self.expenses:
                if "category" in exp:
                    existing_cats.add(exp["category"])

        default_cats = [
            "Food", "Chai/Coffee", "Transport (Auto/Metro)", "Recharge (Mobile/DTH)", 
            "Hostel/PG Rent", "Books & Stationery", "Utilities (Wi-Fi/Laundry)", 
            "Entertainment", "Shopping", "Education Fees", "Medical", "Personal Care", "Other"
        ]
        
        final_cats = sorted(list(set(default_cats).union(existing_cats)))

        self.category_combobox = ttk.Combobox(add_frame, values=final_cats, font=self.default_font, state="readonly")
        self.category_combobox.grid(row=row_idx, column=1, padx=10, pady=10, sticky="ew")
        self.category_combobox.set("Food")
        self.category_combobox.bind('<<ComboboxSelected>>', self.check_custom_category)

        row_idx += 1
        
        ttk.Label(add_frame, text="Description:", background=self.bg_medium, foreground=self.grey_text).grid(row=row_idx, column=0, padx=10, pady=10, sticky="w")
        desc_frame = tk.Frame(add_frame, bg=self.bg_light, highlightbackground=self.border_color, highlightthickness=1)
        desc_frame.grid(row=row_idx, column=1, padx=10, pady=10, sticky="ew")
        self.desc_entry = tk.Entry(desc_frame, bg=self.bg_light, fg=self.text_light, borderwidth=0, insertbackground=self.text_light, font=self.default_font)
        self.desc_entry.pack(padx=8, pady=8, fill=tk.X, expand=True)
        
        row_idx += 1
        
        add_button = ttk.Button(add_frame, text="Add Expense", command=self.add_expense_gui, style="TButton")
        add_button.grid(row=row_idx, column=0, columnspan=2, padx=10, pady=25, sticky="ew")

    def create_view_tab(self):
        main_paned_window = ttk.PanedWindow(self.view_tab, orient=tk.VERTICAL)
        main_paned_window.pack(fill=tk.BOTH, expand=True)

        analytics_frame = tk.Frame(main_paned_window, bg=self.bg_dark)
        list_frame = tk.Frame(main_paned_window, bg=self.bg_dark)
        
        main_paned_window.add(analytics_frame, weight=1)
        main_paned_window.add(list_frame, weight=1)

        self.create_analytics_frame(analytics_frame)
        self.create_list_frame(list_frame)

    def create_analytics_frame(self, parent_frame):
        analytics_notebook = ttk.Notebook(parent_frame, style="TNotebook")
        analytics_notebook.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.chart_frame = tk.Frame(analytics_notebook, bg=self.bg_medium, padx=10, pady=10)
        summary_text_frame = tk.Frame(analytics_notebook, bg=self.bg_medium, padx=10, pady=10)
        
        analytics_notebook.add(self.chart_frame, text="Expense Distribution")
        analytics_notebook.add(summary_text_frame, text="Detailed Summary")

        self.fig = Figure(figsize=(5, 4), dpi=100, facecolor=self.bg_medium)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(self.bg_medium)
        self.ax.tick_params(axis='x', colors=self.text_light)
        self.ax.tick_params(axis='y', colors=self.text_light)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.chart_frame)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.ax.axis("equal")

        self.summary_label = tk.Label(summary_text_frame, text="Loading summary...", font=self.default_font, 
                                        justify=tk.LEFT, background=self.bg_medium, foreground=self.text_light)
        self.summary_label.pack(anchor="nw", padx=10, pady=10)
        
    def create_list_frame(self, parent_frame):
        list_container = tk.Frame(parent_frame, bg=self.bg_medium, padx=15, pady=15)
        list_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=10)
        
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(1, weight=1)

        ttk.Label(list_container, text="All Expenses", font=self.heading_font, 
                  background=self.bg_medium, foreground=self.text_light).grid(row=0, column=0, pady=(0, 10), sticky="w")

        columns = ('date', 'category', 'amount', 'description')
        self.expense_tree = ttk.Treeview(list_container, columns=columns, show='headings', style="Treeview")
        
        self.expense_tree.heading('date', text='Date', anchor='w')
        self.expense_tree.heading('category', text='Category', anchor='w')
        self.expense_tree.heading('amount', text='Amount (₹)', anchor='e')
        self.expense_tree.heading('description', text='Description', anchor='w')
        
        self.expense_tree.column('date', width=90, anchor='w', minwidth=90)
        self.expense_tree.column('category', width=120, anchor='w', minwidth=100)
        self.expense_tree.column('amount', width=90, anchor='e', minwidth=90)
        self.expense_tree.column('description', width=250, anchor='w', minwidth=150)

        self.expense_tree.grid(row=1, column=0, sticky='nsew')
        
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.expense_tree.yview)
        scrollbar.grid(row=1, column=1, sticky='ns')
        self.expense_tree.config(yscrollcommand=scrollbar.set)
        
        self.expense_tree.tag_configure('oddrow', background=self.bg_light, foreground=self.text_light)
        self.expense_tree.tag_configure('evenrow', background=self.bg_medium, foreground=self.text_light)

        delete_button = ttk.Button(list_container, text="Delete Selected Expense", command=self.delete_expense_gui, style="Delete.TButton")
        delete_button.grid(row=2, column=0, columnspan=2, pady=10, sticky="ew", padx=0)

    def create_menu_tab(self):
        container = tk.Frame(self.menu_tab, bg=self.bg_dark)
        container.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(container, bg=self.bg_medium, width=250)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)
        
        ttk.Label(left_frame, text="Select Outlet", font=self.heading_font, 
                  background=self.bg_medium, foreground=self.accent_orange).pack(pady=15, padx=10, anchor="w")
        
        self.outlet_listbox = tk.Listbox(left_frame, bg=self.bg_light, fg=self.text_light, 
                                         font=self.default_font, borderwidth=0, highlightthickness=1,
                                         highlightbackground=self.border_color, selectbackground=self.accent_orange)
        self.outlet_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        for outlet in self.campus_menus.keys():
            self.outlet_listbox.insert(tk.END, outlet)
            
        self.outlet_listbox.bind('<<ListboxSelect>>', self.update_menu_display)
        
        right_frame = tk.Frame(container, bg=self.bg_medium)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.selected_outlet_label = ttk.Label(right_frame, text="Select an outlet to view menu", 
                                               font=self.large_heading_font, background=self.bg_medium, 
                                               foreground=self.text_light)
        self.selected_outlet_label.pack(pady=15, padx=15, anchor="w")
        
        columns = ('item', 'price')
        self.menu_tree = ttk.Treeview(right_frame, columns=columns, show='headings', style="Treeview")
        self.menu_tree.heading('item', text='Item Name', anchor='w')
        self.menu_tree.heading('price', text='Price (₹)', anchor='e')
        
        self.menu_tree.column('item', width=300, anchor='w')
        self.menu_tree.column('price', width=100, anchor='e')
        
        self.menu_tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        self.menu_tree.tag_configure('row', background=self.bg_light, foreground=self.text_light)

        self.add_menu_btn = ttk.Button(right_frame, text="Add Selected Item to Expenses", command=self.add_from_menu, style="TButton")
        self.add_menu_btn.pack(pady=10, padx=15, fill=tk.X)
    
    def update_menu_display(self, event):
        selection = self.outlet_listbox.curselection()
        if not selection:
            return
            
        outlet_name = self.outlet_listbox.get(selection[0])
        self.selected_outlet_label.config(text=outlet_name)
        
        for item in self.menu_tree.get_children():
            self.menu_tree.delete(item)
            
        menu_items = self.campus_menus.get(outlet_name, {})
        
        for item, price in menu_items.items():
            self.menu_tree.insert('', tk.END, values=(item, f"{price}"), tags=('row',))

    def add_from_menu(self):
        selected_item = self.menu_tree.focus()
        if not selected_item:
            messagebox.showerror("Error", "Please select an item from the menu first.", parent=self.menu_tab)
            return
        
        item_data = self.menu_tree.item(selected_item)
        values = item_data.get('values')
        
        if not values:
            return
            
        item_name = values[0]
        price = float(values[1])
        
        selection = self.outlet_listbox.curselection()
        if selection:
            outlet_name = self.outlet_listbox.get(selection[0])
            description = f"{item_name} ({outlet_name})"
        else:
            description = item_name
            
        today = datetime.date.today().isoformat()
        tracker_logic.add_expense(self.expenses, price, "Food", description, today)
        
        messagebox.showinfo("Success", f"Added '{description}' for ₹{price} to expenses!", parent=self.menu_tab)
        self.refresh_all_data()

    def set_budget_gui(self):
        new_budget = simpledialog.askfloat("Set Budget", "Enter monthly budget amount (₹):", parent=self)
        if new_budget is not None and new_budget > 0:
            self.monthly_budget = new_budget
            tracker_logic.save_budget(self.monthly_budget)
            self.refresh_all_data()
            messagebox.showinfo("Success", f"Monthly budget set to ₹{self.monthly_budget:.2f}", parent=self)

    
    def add_expense_gui(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be a positive number.", parent=self.add_tab)
                return
        except ValueError:
            messagebox.showerror("Error", "Invalid amount. Please enter a number.", parent=self.add_tab)
            return

        date_str = self.date_entry.get()
        try:
            datetime.date.fromisoformat(date_str)
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Please use YYYY-MM-DD.", parent=self.add_tab)
            return

        category = self.category_combobox.get()
        description = self.desc_entry.get()

        if not category or not description:
            messagebox.showerror("Error", "Category and Description cannot be empty.", parent=self.add_tab)
            return

        tracker_logic.add_expense(self.expenses, amount, category, description, date_str)
        
        current_vals = list(self.category_combobox['values'])
        if category not in current_vals:
            current_vals.append(category)
            self.category_combobox['values'] = sorted(current_vals)
        
        messagebox.showinfo("Success", "Expense added successfully!", parent=self.add_tab)
        
        self.amount_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.date.today().isoformat())
        self.category_combobox.set("Food")
        self.category_combobox.config(state="readonly")
        
        self.refresh_all_data()
        self.notebook.select(self.view_tab)

    def delete_expense_gui(self):
        selected_iid = self.expense_tree.focus()
        if not selected_iid:
            messagebox.showerror("Error", "Please select an expense from the list to delete.", parent=self.view_tab)
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this expense?", parent=self.view_tab):
            if tracker_logic.delete_expense(self.expenses, selected_iid):
                self.refresh_all_data()
                messagebox.showinfo("Success", "Expense deleted successfully.", parent=self.view_tab)
            else:
                messagebox.showerror("Error", "Could not find the expense to delete.", parent=self.view_tab)
    
    def on_tab_change(self, event):
        self.refresh_all_data()

    def refresh_all_data(self):
        self.expenses = tracker_logic.load_expenses()
        self.refresh_summary()
        self.refresh_expense_list()
        self.update_pie_chart()
        self.update_budget_display()

    def refresh_summary(self):
        summary = tracker_logic.get_summary(self.expenses)
        self.summary_label.config(text=summary)

    def update_budget_display(self):
        total_expense = sum(item['amount'] for item in self.expenses)
        self.budget_label.config(text=f"Spent: ₹{total_expense:.0f} / ₹{self.monthly_budget:.0f}")
        
        if self.monthly_budget > 0:
            percentage = (total_expense / self.monthly_budget) * 100
            self.budget_progress['value'] = min(percentage, 100)
            
            style = ttk.Style()
            if percentage > 100:
                style.configure("Horizontal.TProgressbar", background=self.accent_red)
            elif percentage > 80:
                style.configure("Horizontal.TProgressbar", background=self.progress_yellow)
            else:
                style.configure("Horizontal.TProgressbar", background=self.progress_green)
        else:
            self.budget_progress['value'] = 0

    def refresh_expense_list(self):
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        if not self.expenses:
            return
        
        for i, expense in enumerate(sorted(self.expenses, key=lambda x: x['date'], reverse=True)):
            values = (
                expense['date'],
                expense['category'],
                f"{expense['amount']:.2f}",
                expense['description']
            )
            
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.expense_tree.insert('', tk.END, values=values, iid=expense['id'], tags=(tag,))

    def update_pie_chart(self):
        self.ax.clear()
        categories, amounts = tracker_logic.get_category_data(self.expenses)
        
        if not categories:
            self.ax.text(0.5, 0.5, "No data to display", 
                         horizontalalignment='center', verticalalignment='center',
                         transform=self.ax.transAxes, color=self.grey_text, fontsize=12)
            self.ax.axis("equal")
            self.canvas.draw()
            return

        wedges, texts, autotexts = self.ax.pie(amounts, labels=categories, autopct='%1.1f%%', 
                                                startangle=90, pctdistance=0.85, 
                                                textprops={'color': self.text_light}, 
                                                wedgeprops={'linewidth': 1, 'edgecolor': self.bg_medium})
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')
        
        for text in texts:
            text.set_color(self.text_light)
            text.set_fontsize(9)
            
        self.ax.set_title("Expense Distribution by Category", color=self.text_light, fontdict={'fontsize': 12, 'fontweight': 'bold'})
        self.ax.axis("equal")
        self.fig.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    app = ExpenseApp()
    app.mainloop()