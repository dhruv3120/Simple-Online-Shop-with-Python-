import tkinter as tk
from tkinter import messagebox
import sqlite3

# ---------------------------
# Database Setup
# ---------------------------
def setup_database():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS purchases (
            username TEXT,
            item TEXT,
            quantity INTEGER,
            price REAL
        )
    ''')
    conn.commit()
    conn.close()

# ---------------------------
# Shopping Window
# ---------------------------
def open_shopping_window(user):
    shopping_window = tk.Toplevel(root)
    shopping_window.title("🛍️ Shopping Page")
    shopping_window.geometry("400x500")
    shopping_window.configure(bg="#f0f8ff")

    tk.Label(shopping_window, text=f"Welcome, {user}", font=('Arial', 14, 'bold'), bg="#f0f8ff").pack(pady=10)

    products = [("Laptop", 1000), ("Phone", 600), ("Headphones", 150)]
    cart = []

    item_frames = []

    def add_to_cart(item, price, qty_entry):
        try:
            qty = int(qty_entry.get())
            if qty <= 0:
                raise ValueError
            cart.append((item, price, qty))
            messagebox.showinfo("Cart", f"{qty} x {item} added to cart!")
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Please enter a valid quantity.")

    def checkout():
        if not cart:
            messagebox.showinfo("Cart Empty", "Your cart is empty.")
            return
        total = sum(price * qty for _, price, qty in cart)
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        for item, price, qty in cart:
            c.execute("INSERT INTO purchases (username, item, quantity, price) VALUES (?, ?, ?, ?)", (user, item, qty, price))
        conn.commit()
        conn.close()
        messagebox.showinfo("Checkout", f"Thank you for your purchase! Total: ${total}")
        cart.clear()

    def view_history():
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT item, quantity, price FROM purchases WHERE username = ?", (user,))
        rows = c.fetchall()
        conn.close()
        history = tk.Toplevel(shopping_window)
        history.title("Purchase History")
        history.geometry("350x300")
        for item, qty, price in rows:
            tk.Label(history, text=f"{qty} x {item} @ ${price:.2f}").pack()

    def export_report():
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT item, quantity, price FROM purchases WHERE username = ?", (user,))
        rows = c.fetchall()
        conn.close()
        filename = f"{user}_purchase_report.txt"
        with open(filename, "w") as f:
            f.write(f"Purchase report for {user}\n\n")
            for item, qty, price in rows:
                f.write(f"{qty} x {item} @ ${price:.2f} = ${qty * price:.2f}\n")
        messagebox.showinfo("Exported", f"Report saved to {filename}")

    for item, price in products:
        frame = tk.Frame(shopping_window, bg="#f0f8ff")
        frame.pack(pady=5)
        tk.Label(frame, text=f"{item} - ${price}", bg="#f0f8ff").pack(side="left", padx=10)
        qty_entry = tk.Entry(frame, width=5)
        qty_entry.insert(0, "1")
        qty_entry.pack(side="left")
        tk.Button(frame, text="Add to Cart", command=lambda i=item, p=price, q=qty_entry: add_to_cart(i, p, q)).pack(side="left")
        item_frames.append((frame, qty_entry))

    tk.Button(shopping_window, text="Checkout", command=checkout, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(shopping_window, text="View My History", command=view_history).pack(pady=5)
    tk.Button(shopping_window, text="Export My Report", command=export_report).pack(pady=5)

# ---------------------------
# Admin View
# ---------------------------
def open_admin_view():
    admin_window = tk.Toplevel(root)
    admin_window.title("Admin - All Purchases")
    admin_window.geometry("400x400")
    admin_window.configure(bg="#fff0f5")

    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT username, item, quantity, price FROM purchases")
    rows = c.fetchall()
    conn.close()

    tk.Label(admin_window, text="All Purchases", font=('Arial', 14, 'bold'), bg="#fff0f5").pack(pady=10)
    for row in rows:
        username, item, qty, price = row
        tk.Label(admin_window, text=f"{username} bought {qty} x {item} @ ${price:.2f}", bg="#fff0f5").pack(anchor='w')

# ---------------------------
# Registration Function
# ---------------------------
def register():
    def submit_registration():
        user = username_entry.get()
        pw = password_entry.get()
        pw_confirm = confirm_password_entry.get()

        if not user or not pw or not pw_confirm:
            messagebox.showerror("Registration Error", "All fields are required.")
            return

        if pw != pw_confirm:
            messagebox.showerror("Registration Error", "Passwords do not match.")
            return

        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        try:
            c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (user, pw))
            conn.commit()
            messagebox.showinfo("Registration Success", "Account created successfully!")
            register_window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Registration Error", "Username already exists.")
        finally:
            conn.close()

    register_window = tk.Toplevel(root)
    register_window.title("Register")
    register_window.geometry("300x250")
    register_window.configure(bg="#e6f7ff")

    tk.Label(register_window, text="Username:", bg="#e6f7ff").pack(pady=5)
    username_entry = tk.Entry(register_window)
    username_entry.pack(pady=5)

    tk.Label(register_window, text="Password:", bg="#e6f7ff").pack(pady=5)
    password_entry = tk.Entry(register_window, show="*")
    password_entry.pack(pady=5)

    tk.Label(register_window, text="Confirm Password:", bg="#e6f7ff").pack(pady=5)
    confirm_password_entry = tk.Entry(register_window, show="*")
    confirm_password_entry.pack(pady=5)

    tk.Button(register_window, text="Register", command=submit_registration).pack(pady=20)

# ---------------------------
# Login Function
# ---------------------------
def login():
    user = username_entry.get()
    pw = password_entry.get()

    if user == "admin" and pw == "admin123":
        open_admin_view()
        return

    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username = ? AND password = ?', (user, pw))
    result = c.fetchone()
    conn.close()

    if result:
        messagebox.showinfo("Login", f"Welcome, {user}!")
        open_shopping_window(user)
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

# ---------------------------
# GUI Setup
# ---------------------------
setup_database()

root = tk.Tk()
root.title("Login Page")
root.geometry("320x240")
root.resizable(False, False)
root.configure(bg="#e0f7fa")

tk.Label(root, text="🛒 Shop Login", font=("Arial", 16, "bold"), bg="#e0f7fa").pack(pady=10)

tk.Label(root, text="Username:", bg="#e0f7fa").pack()
username_entry = tk.Entry(root)
username_entry.pack(pady=5)

tk.Label(root, text="Password:", bg="#e0f7fa").pack()
password_entry = tk.Entry(root, show="*")
password_entry.pack(pady=5)

tk.Button(root, text="Login", command=login, bg="#0288d1", fg="white").pack(pady=10)
tk.Button(root, text="Register", command=register).pack()

root.mainloop()
