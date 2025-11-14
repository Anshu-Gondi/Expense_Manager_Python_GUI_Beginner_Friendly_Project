"""
Expense Manager - Modern UI using customtkinter
Requirements:
    pip install customtkinter matplotlib

This is a single-file app that uses SQLite for storage and customtkinter for a modern look.
"""

import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox
import tkinter.simpledialog as sd
from datetime import datetime
import matplotlib.pyplot as plt

# -------------------- Configuration --------------------
ctk.set_appearance_mode("System")  # System, Dark, Light
ctk.set_default_color_theme("blue")  # themes: blue, dark-blue, green

DB_FILE = 'Expenses.db'

# -------------------- Database setup --------------------
connector = sqlite3.connect(DB_FILE)
cursor = connector.cursor()

cursor.execute(
    'CREATE TABLE IF NOT EXISTS Expenses (ID INTEGER PRIMARY KEY AUTOINCREMENT, DATE TEXT, CATEGORY TEXT, DESCRIPTION TEXT, AMOUNT REAL)'
)
cursor.execute(
    'CREATE TABLE IF NOT EXISTS Budgets (CATEGORY TEXT PRIMARY KEY, BUDGET_LIMIT REAL)'
)
connector.commit()

# -------------------- Helper / Business Logic --------------------

def add_expense():
    if not amount_var.get().strip() or not category_var.get().strip():
        messagebox.showerror('Error', 'Category and Amount are required!')
        return

    try:
        amt = float(amount_var.get())
    except ValueError:
        messagebox.showerror('Error', 'Amount must be numeric!')
        return

    date_value = date_var.get().strip() if date_var.get().strip() else datetime.now().strftime('%Y-%m-%d')

    cursor.execute(
        'INSERT INTO Expenses (DATE, CATEGORY, DESCRIPTION, AMOUNT) VALUES (?, ?, ?, ?)',
        (date_value, category_var.get().strip(), desc_var.get().strip(), amt)
    )
    connector.commit()

    check_budget_warning(category_var.get().strip())
    clear_fields()
    load_records()
    messagebox.showinfo('Added', 'Expense added successfully!')


def check_budget_warning(category: str):
    cursor.execute('SELECT BUDGET_LIMIT FROM Budgets WHERE CATEGORY=?', (category,))
    row = cursor.fetchone()
    if not row:
        return

    limit_value = row[0]

    cursor.execute('SELECT SUM(AMOUNT) FROM Expenses WHERE CATEGORY=?', (category,))
    spent = cursor.fetchone()[0] or 0

    if spent > limit_value:
        messagebox.showwarning('Budget Exceeded', f'You exceeded the budget for "{category}"!\nBudget: {limit_value} | Spent: {spent}')


def clear_fields():
    date_var.set('')
    category_var.set('')
    desc_var.set('')
    amount_var.set('')
    try:
        tree.selection_remove(tree.selection()[0])
    except Exception:
        pass


def load_records(search_query: str = None):
    for row in tree.get_children():
        tree.delete(row)

    if search_query:
        cursor.execute('SELECT * FROM Expenses WHERE CATEGORY LIKE ? OR DESCRIPTION LIKE ? ORDER BY DATE DESC',
                       (f'%{search_query}%', f'%{search_query}%'))
    else:
        cursor.execute('SELECT * FROM Expenses ORDER BY DATE DESC')

    for row in cursor.fetchall():
        tree.insert('', 'end', values=row)


def delete_record():
    sel = tree.selection()
    if not sel:
        messagebox.showerror('Error', 'Select an expense to delete!')
        return

    item = sel[0]
    values = tree.item(item)['values']
    if messagebox.askyesno('Confirm', f'Delete expense ID {values[0]}?'):
        cursor.execute('DELETE FROM Expenses WHERE ID=?', (values[0],))
        connector.commit()
        tree.delete(item)
        messagebox.showinfo('Deleted', 'Expense deleted successfully!')


def update_record():
    sel = tree.selection()
    if not sel:
        messagebox.showerror('Error', 'Select a record to update!')
        return

    values = tree.item(sel[0])['values']

    edit_win = ctk.CTkToplevel(app)
    edit_win.title('Update Expense')
    edit_win.geometry('380x320')

    up_date = ctk.StringVar(value=values[1])
    up_category = ctk.StringVar(value=values[2])
    up_desc = ctk.StringVar(value=values[3])
    up_amount = ctk.StringVar(value=str(values[4]))

    ctk.CTkLabel(edit_win, text='Date (YYYY-MM-DD)').pack(pady=(12, 2))
    ctk.CTkEntry(edit_win, textvariable=up_date).pack(fill='x', padx=12)

    ctk.CTkLabel(edit_win, text='Category').pack(pady=(8, 2))
    ctk.CTkEntry(edit_win, textvariable=up_category).pack(fill='x', padx=12)

    ctk.CTkLabel(edit_win, text='Description').pack(pady=(8, 2))
    ctk.CTkEntry(edit_win, textvariable=up_desc).pack(fill='x', padx=12)

    ctk.CTkLabel(edit_win, text='Amount').pack(pady=(8, 2))
    ctk.CTkEntry(edit_win, textvariable=up_amount).pack(fill='x', padx=12)

    def save_update():
        try:
            new_amt = float(up_amount.get())
        except ValueError:
            messagebox.showerror('Error', 'Amount must be numeric!')
            return

        cursor.execute(
            'UPDATE Expenses SET DATE=?, CATEGORY=?, DESCRIPTION=?, AMOUNT=? WHERE ID=?',
            (up_date.get().strip(), up_category.get().strip(), up_desc.get().strip(), new_amt, values[0])
        )
        connector.commit()
        load_records()
        edit_win.destroy()
        messagebox.showinfo('Updated', 'Record updated successfully!')

    ctk.CTkButton(edit_win, text='Save Changes', command=save_update).pack(pady=12)


# -------------------- Reports & Graphs --------------------

def show_monthly_report():
    cursor.execute("SELECT substr(DATE,1,7) AS Month, SUM(AMOUNT) FROM Expenses GROUP BY Month ORDER BY Month DESC")
    data = cursor.fetchall()

    report_lines = ["Monthly Expense Report", "----------------------"]
    for month, total in data:
        report_lines.append(f"{month} : ₹{total}")

    messagebox.showinfo('Monthly Report', '\n'.join(report_lines))


def show_expense_graph():
    cursor.execute('SELECT CATEGORY, SUM(AMOUNT) FROM Expenses GROUP BY CATEGORY')
    data = cursor.fetchall()
    if not data:
        messagebox.showinfo('No data', 'No expenses to plot.')
        return

    categories = [d[0] for d in data]
    amounts = [d[1] for d in data]

    plt.figure(figsize=(7,4))
    plt.bar(categories, amounts)
    plt.title('Expenses by Category')
    plt.xlabel('Categories')
    plt.ylabel('Total Spent')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


# -------------------- Budgets & Search --------------------

def set_budget():
    cat = sd.askstring('Budget Category', 'Enter category name:')
    if not cat:
        return
    limit = sd.askfloat('Budget Limit', 'Enter limit amount:')
    if limit is None:
        return

    cursor.execute('INSERT OR REPLACE INTO Budgets (CATEGORY,BUDGET_LIMIT) VALUES (?,?)', (cat.strip(), limit))
    connector.commit()
    messagebox.showinfo('Success', 'Budget Set!')


def search_expenses():
    q = sd.askstring('Search', 'Enter keyword (category or description):')
    if q is not None:
        load_records(q.strip())


# -------------------- Application UI --------------------
app = ctk.CTk()
app.title('Expense Manager (Modern)')
app.geometry('1100x650')

# Grid layout
app.grid_columnconfigure(0, weight=1)
app.grid_columnconfigure(1, weight=3)
app.grid_rowconfigure(0, weight=1)

# Left panel (form & actions)
left_panel = ctk.CTkFrame(master=app, corner_radius=8)
left_panel.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)

ctk.CTkLabel(left_panel, text='Expense Manager', font=ctk.CTkFont(size=20, weight='bold')).pack(pady=(12,8))

# Variables
date_var = ctk.StringVar()
category_var = ctk.StringVar()
desc_var = ctk.StringVar()
amount_var = ctk.StringVar()

# Inputs
ctk.CTkLabel(left_panel, text='Date (YYYY-MM-DD)').pack(anchor='w', padx=12, pady=(6,0))
ctk.CTkEntry(left_panel, textvariable=date_var).pack(fill='x', padx=12, pady=4)

ctk.CTkLabel(left_panel, text='Category').pack(anchor='w', padx=12, pady=(6,0))
ctk.CTkEntry(left_panel, textvariable=category_var).pack(fill='x', padx=12, pady=4)

ctk.CTkLabel(left_panel, text='Description').pack(anchor='w', padx=12, pady=(6,0))
ctk.CTkEntry(left_panel, textvariable=desc_var).pack(fill='x', padx=12, pady=4)

ctk.CTkLabel(left_panel, text='Amount').pack(anchor='w', padx=12, pady=(6,0))
ctk.CTkEntry(left_panel, textvariable=amount_var).pack(fill='x', padx=12, pady=4)

# Buttons
btn_frame = ctk.CTkFrame(left_panel, fg_color='transparent')
btn_frame.pack(pady=12, fill='x', padx=8)

ctk.CTkButton(btn_frame, text='Add Expense', command=add_expense).pack(fill='x', padx=8, pady=(4,6))
ctk.CTkButton(btn_frame, text='Clear Fields', command=clear_fields).pack(fill='x', padx=8, pady=6)
ctk.CTkButton(btn_frame, text='Search', command=search_expenses).pack(fill='x', padx=8, pady=6)
ctk.CTkButton(btn_frame, text='Set Budget', command=set_budget).pack(fill='x', padx=8, pady=6)
ctk.CTkButton(btn_frame, text='Monthly Report', command=show_monthly_report).pack(fill='x', padx=8, pady=6)
ctk.CTkButton(btn_frame, text='Expense Graph', command=show_expense_graph).pack(fill='x', padx=8, pady=(6,12))

# Right panel (records)
right_panel = ctk.CTkFrame(master=app, corner_radius=8)
right_panel.grid(row=0, column=1, sticky='nsew', padx=12, pady=12)
right_panel.grid_rowconfigure(1, weight=1)

ctk.CTkLabel(right_panel, text='Expense Records', font=ctk.CTkFont(size=18, weight='bold')).grid(row=0, column=0, sticky='w', padx=12, pady=8)

# Treeview inside a Frame so it can expand
tree_frame = ctk.CTkFrame(right_panel, fg_color='transparent')
tree_frame.grid(row=1, column=0, sticky='nsew', padx=12, pady=(0,12))

columns = ('ID', 'Date', 'Category', 'Description', 'Amount')
style = ttk.Style()
# Use default theme but increase rowheight
style.configure('Treeview', rowheight=24)

tree = ttk.Treeview(tree_frame, columns=columns, show='headings', selectmode='browse')
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120, anchor='center')

# Scrollbars
vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)

tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

tree.grid(row=0, column=0, sticky='nsew')
vsb.grid(row=0, column=1, sticky='ns')
hsb.grid(row=1, column=0, sticky='ew')

tree_frame.grid_rowconfigure(0, weight=1)
tree_frame.grid_columnconfigure(0, weight=1)

# Action buttons
action_frame = ctk.CTkFrame(right_panel, fg_color='transparent')
action_frame.grid(row=2, column=0, sticky='ew', padx=12, pady=(0,12))

ctk.CTkButton(action_frame, text='Delete Expense', fg_color='#ff6b6b', command=delete_record).pack(side='left', padx=8, pady=6)
ctk.CTkButton(action_frame, text='Update Expense', fg_color='#4da6ff', command=update_record).pack(side='left', padx=8, pady=6)

# Load initial records
load_records()

# Run app
app.mainloop()
