import json
import datetime
import uuid

FILENAME = "student_expenses.json"
BUDGET_FILE = "user_budget.json"

def load_expenses():
    try:
        with open(FILENAME, 'r') as f:
            expenses = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        expenses = []
    
    needs_saving = False
    for expense in expenses:
        if 'id' not in expense:
            expense['id'] = str(uuid.uuid4())
            needs_saving = True
    
    if needs_saving:
        save_expenses(expenses)
        
    return expenses

def save_expenses(expenses):
    with open(FILENAME, 'w') as f:
        json.dump(expenses, f, indent=4)

def load_budget():
    try:
        with open(BUDGET_FILE, 'r') as f:
            data = json.load(f)
            return data.get("monthly_budget", 0.0)
    except (FileNotFoundError, json.JSONDecodeError):
        return 0.0

def save_budget(amount):
    with open(BUDGET_FILE, 'w') as f:
        json.dump({"monthly_budget": amount}, f)

def add_expense(expenses, amount, category, description, date_str):
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError:
        date_str = datetime.date.today().isoformat()
    
    expense = {
        "id": str(uuid.uuid4()),
        "date": date_str,
        "amount": amount,
        "category": category,
        "description": description
    }
    expenses.append(expense)
    save_expenses(expenses)
    return expense

def delete_expense(expenses, expense_id):
    expense_to_delete = next((exp for exp in expenses if exp['id'] == expense_id), None)
    if expense_to_delete:
        expenses.remove(expense_to_delete)
        save_expenses(expenses)
        return True
    return False

def get_summary(expenses):
    if not expenses:
        return "Total: ₹0.00\n\nNo expenses found."

    total = sum(item['amount'] for item in expenses)
    
    # 1. Summary by Category
    by_category = {}
    for expense in expenses:
        cat = expense["category"]
        by_category[cat] = by_category.get(cat, 0) + expense["amount"]

    # 2. Summary by Outlet (Parsing description)
    by_outlet = {}
    campus_menus = get_campus_menus()
    known_outlets = campus_menus.keys()

    for expense in expenses:
        desc = expense["description"]
        amount = expense["amount"]
        found_outlet = False
        
        # Check if any known outlet name is in the description
        for outlet in known_outlets:
            if f"({outlet})" in desc:
                by_outlet[outlet] = by_outlet.get(outlet, 0) + amount
                found_outlet = True
                break
        
        if not found_outlet:
            by_outlet["Other / Manual"] = by_outlet.get("Other / Manual", 0) + amount

    summary_str = f"=== GRAND TOTAL: ₹{total:.2f} ===\n\n"
    
    summary_str += "--- By Category ---\n"
    for cat, amt in by_category.items():
        summary_str += f"{cat}: ₹{amt:.2f}\n"
    
    summary_str += "\n--- By Outlet (Campus) ---\n"
    for outlet, amt in by_outlet.items():
        summary_str += f"{outlet}: ₹{amt:.2f}\n"
    
    return summary_str

def get_category_data(expenses):
    by_category = {}
    for expense in expenses:
        category = expense["category"]
        if category in by_category:
            by_category[category] += expense["amount"]
        else:
            by_category[category] = expense["amount"]
    
    categories = list(by_category.keys())
    amounts = list(by_category.values())
    
    return categories, amounts

def get_campus_menus():
    return {
        "Snapeats": {
            "Veg Burger": 59,
            "Cheese Burger": 69,
            "Peppy Paneer Burger": 109,
            "Chicken Burger": 129,
            "Veg Sandwich": 69,
            "Cheese Sandwich": 99,
            "Paneer Tikka Sandwich": 99,
            "Chicken Tikka Sandwich": 129,
            "Seekh Kebab Sandwich": 129,
            "Cappuccino": 49,
            "Hot Coffee": 49,
            "Hot Chocolate": 59,
            "Adrak Chai": 20,
            "Masala Chai": 20,
            "Classic Salted Fries": 80,
            "Peri Peri Fries": 99,
            "Potato Wedges": 99,
            "Chicken Tikka Roll": 149,
            "Chicken Kebab Roll": 129,
            "Cold Coffee": 85,
            "Hazel Frappe": 85,
            "Oreo Frappe": 85,
            "Kitkat Shake": 85,
            "Green Apple Soda": 85,
            "Mint Mojito": 85
        },
        "Nescafe": {
            "Double Maggi": 45,
            "Butter Maggi": 50,
            "Cheese Maggi": 60,
            "Atta Masala Maggi": 55,
            "Peri Peri Maggi": 55,
            "Butter Double Masala Maggi": 60,
            "Espresso": 20,
            "Cappuccino": 30,
            "Cafe Latte": 30,
            "Cafe Mocha": 35,
            "Hot Chocolate": 35,
            "Lemon Ice Tea": 40,
            "Masala Lemon Ice Tea": 45,
            "Frappe": 55,
            "Frappe Mocha": 60,
            "Kit Kat Frappe": 75,
            "Munch Nuts Frappe": 75
        },
        "Calcutta's Chef": {
            "Veg Mini Meal": 160,
            "Non Veg Mini Meal": 190,
            "Veg Rice & Noodle Bowl": 180,
            "Chicken Rice & Noodle Bowl": 210,
            "Butter Chicken Rice": 220,
            "Veg Momos (Steamed)": 120,
            "Veg Momos (Fried)": 130,
            "Chicken Momos (Steamed)": 140,
            "Chicken Momos (Fried)": 150,
            "Chicken Biryani": 220,
            "Tandoori Roti": 20,
            "Butter Naan": 40,
            "Garlic Naan": 50,
            "Chicken Roll": 100,
            "Paneer Roll": 90
        },
        "Southern Stories": {
            "Plain Dosa": 70,
            "Masala Dosa": 80,
            "Rava Dosa": 90,
            "Onion Masala Dosa": 100,
            "Podi Butter Masala Dosa": 100,
            "Mysore Masala Dosa": 100,
            "Cheese Paneer Dosa": 120,
            "Tomato Onion Uttapam": 100,
            "Paneer Uttapam": 120,
            "Idli Sambhar": 70,
            "Vada Sambhar": 85,
            "Dahi Vada": 85,
            "Lemon Rice": 75,
            "Curd Rice": 90,
            "Hyderabadi Veg Rice": 150,
            "Filter Coffee": 40
        },
        "Campus Canteen (Yellow Menu)": {
            "Veg Fried Rice": 100,
            "Chicken Fried Rice": 140,
            "Veg Noodles": 90,
            "Chicken Hakka Noodles": 150,
            "Veg Steam Momos": 90,
            "Chicken Steam Momos": 110,
            "Chilli Paneer Burger": 84,
            "Chilli Chicken Burger": 95,
            "Veg Wrap": 70,
            "Paneer Wrap": 90,
            "Chicken Wrap": 120,
            "Vanilla Shake": 90,
            "Strawberry Shake": 90,
            "Chocolate Shake": 110,
            "Oreo Shake": 110,
            "Brownie Sundae": 150,
            "Hot Chocolate Fudge": 130
        }
    }