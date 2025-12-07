import tracker_logic
import datetime

def show_menu():
    print("\n--- Student Expense Tracker ---")
    print("1. Add a new expense")
    print("2. View all expenses")
    print("3. View expense summary")
    print("4. Exit")
    return input("Choose an option (1-4): ")
def show_menu():
    print("\n--- Student Expense Tracker ---")
    print("1. Add a new expense")
    print("2. View all expenses")
    print("3. View expense summary")
    print("4. Delete an expense")
    print("5. Exit")
    return input("Choose an option (1-5): ")

def get_expense_details():
    while True:
        try:
            amount = float(input("Enter amount (₹): "))
            if amount <= 0:
                print("Amount must be positive.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a number.")
    
    date_input = input("Enter date (YYYY-MM-DD) or leave blank for today: ")
    if not date_input:
        date_str = datetime.date.today().isoformat()
    else:
        try:
            datetime.date.fromisoformat(date_input)
            date_str = date_input
        except ValueError:
            print("Invalid date format, using today's date.")
            date_str = datetime.date.today().isoformat()

    category = input("Enter category (e.g., Food, Transport, Books): ")
    description = input("Enter a brief description: ")
    return amount, category, description, date_str

def view_all_expenses(expenses):
    if not expenses:
        print("\nNo expenses found.")
        return

    print("\n--- All Expenses ---")
    for i, expense in enumerate(expenses, 1):
        print(f"{i}. {expense['date']} - ₹{expense['amount']:.2f} [{expense['category']}] - {expense['description']}")

def delete_expense_cli(expenses):
    view_all_expenses(expenses)
    if not expenses:
        print("No expenses to delete.")
        return
    
    while True:
        try:
            num_to_delete = int(input("Enter the number of the expense to delete (0 to cancel): "))
            if num_to_delete == 0:
                return
            if 1 <= num_to_delete <= len(expenses):
                index = num_to_delete - 1
                expense_id_to_delete = expenses[index]['id']
                
                deleted = tracker_logic.delete_expense(expenses, expense_id_to_delete)
                if deleted:
                    print("Expense deleted successfully.")
                else:
                    print("Error: Could not find expense to delete.")
                break
            else:
                print(f"Invalid number. Please enter a number between 1 and {len(expenses)}.")
        except ValueError:
            print("Invalid input. Please enter a number.")

def main():
    expenses = tracker_logic.load_expenses()

    while True:
        choice = show_menu()

        if choice == '1':
            amount, category, description, date_str = get_expense_details()
            new_expense = tracker_logic.add_expense(expenses, amount, category, description, date_str)
            print(f"\nSuccessfully added expense: ₹{new_expense['amount']:.2f} for {new_expense['category']}")
        
        elif choice == '2':
            view_all_expenses(expenses)

        elif choice == '3':
            summary = tracker_logic.get_summary(expenses)
            print("\n--- Expense Summary ---")
            print(summary)
        
        elif choice == '4':
            delete_expense_cli(expenses)
        
        elif choice == '5':
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()