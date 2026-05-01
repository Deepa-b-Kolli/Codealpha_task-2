import customtkinter as ctk
from tkinter import messagebox
import csv, os

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class StockApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📈 Stock Portfolio Tracker")
        self.root.geometry("1000x650")

        self.portfolio = {}
        self.selected_stock = None
        self.edit_mode = False
        self.ignore_next_click = False  # 🔥 FIX FLAG

        self.build_ui()
        self.load_data()
        self.refresh_table()

        self.root.bind("<Button-1>", self.on_click)

    
    def build_ui(self):
        title = ctk.CTkLabel(self.root, text="📊 Stock Portfolio Dashboard",
                             font=("Segoe UI", 26, "bold"))
        title.pack(pady=20)

        card = ctk.CTkFrame(self.root, corner_radius=15)
        card.pack(padx=30, pady=10, fill="x")

        self.stock_entry = ctk.CTkEntry(card, placeholder_text="Stock Name")
        self.stock_entry.grid(row=0, column=0, padx=10, pady=15)

        self.qty_entry = ctk.CTkEntry(card, placeholder_text="Quantity")
        self.qty_entry.grid(row=0, column=1, padx=10)

        self.price_entry = ctk.CTkEntry(card, placeholder_text="Price")
        self.price_entry.grid(row=0, column=2, padx=10)

        self.add_btn = ctk.CTkButton(card, text="➕ Add", command=self.add_stock)
        self.add_btn.grid(row=0, column=3, padx=10)

        self.edit_btn = ctk.CTkButton(card, text="✏️ Edit", command=self.edit_stock)
        self.edit_btn.grid(row=0, column=4, padx=10)

        self.delete_btn = ctk.CTkButton(card, text="❌ Delete",
                                       fg_color="#ef4444",
                                       command=self.delete_stock)
        self.delete_btn.grid(row=0, column=5, padx=10)

        self.cancel_btn = ctk.CTkButton(card, text="Cancel",
                                       fg_color="#9ca3af",
                                       command=self.reset_selection)
        self.cancel_btn.grid(row=0, column=6, padx=10)

        self.table_frame = ctk.CTkFrame(self.root, corner_radius=15)
        self.table_frame.pack(padx=30, pady=20, fill="both", expand=True)

        bottom = ctk.CTkFrame(self.root, fg_color="transparent")
        bottom.pack(pady=10)

        self.save_btn = ctk.CTkButton(bottom, text="💾 Save", command=self.save_data)
        self.save_btn.grid(row=0, column=0, padx=15)

        self.summary_btn = ctk.CTkButton(bottom, text="📊 Summary",
                                         fg_color="#f59e0b",
                                         command=self.show_summary)
        self.summary_btn.grid(row=0, column=1, padx=15)

        self.status = ctk.CTkLabel(self.root, text="💰 Total Investment: 0",
                                   font=("Segoe UI", 14, "bold"))
        self.status.pack(pady=10)

    
    def on_click(self, event):
        if self.ignore_next_click:
            self.ignore_next_click = False
            return

        widget = event.widget

        
        if "entry" in str(widget).lower():
            return

        self.reset_selection()

    def reset_selection(self):
        if not self.edit_mode:
            return

        self.selected_stock = None
        self.edit_mode = False
        self.add_btn.configure(state="normal")

        self.stock_entry.delete(0, "end")
        self.qty_entry.delete(0, "end")
        self.price_entry.delete(0, "end")

    
    def refresh_table(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        if not self.portfolio:
            ctk.CTkLabel(self.table_frame, text="📭 No stocks added yet",
                         font=("Segoe UI", 16)).pack(pady=40)
            self.update_buttons()
            self.status.configure(text="💰 Total Investment: 0")
            return

        total = 0

        for stock, data in self.portfolio.items():
            value = data["qty"] * data["price"]
            total += value

            row = ctk.CTkFrame(self.table_frame)
            row.pack(fill="x", padx=10, pady=5)

            ctk.CTkLabel(row, text=stock, width=120).pack(side="left")
            ctk.CTkLabel(row, text=data["qty"], width=80).pack(side="left")
            ctk.CTkLabel(row, text=data["price"], width=100).pack(side="left")
            ctk.CTkLabel(row, text=value, width=120).pack(side="left")

            btn = ctk.CTkButton(row, text="Select", width=80,
                                command=lambda s=stock: self.select_stock(s))
            btn.pack(side="right", padx=5)

        self.status.configure(text=f"💰 Total Investment: {total}")
        self.update_buttons()

    def select_stock(self, stock):
        data = self.portfolio[stock]

        self.selected_stock = stock
        self.edit_mode = True
        self.add_btn.configure(state="disabled")

        # 🔥 Prevent instant deselect
        self.ignore_next_click = True

        self.stock_entry.delete(0, "end")
        self.stock_entry.insert(0, stock)

        self.qty_entry.delete(0, "end")
        self.qty_entry.insert(0, data["qty"])

        self.price_entry.delete(0, "end")
        self.price_entry.insert(0, data["price"])

   
    def add_stock(self):
        if self.edit_mode:
            messagebox.showwarning("Warning", "Finish editing first")
            return

        try:
            stock = self.stock_entry.get().upper().strip()
            qty = int(self.qty_entry.get())
            price = float(self.price_entry.get())
        except:
            messagebox.showerror("Error", "Invalid input")
            return

        self.portfolio[stock] = {"qty": qty, "price": price}
        self.reset_selection()
        self.refresh_table()

    def edit_stock(self):
        if not self.selected_stock:
            messagebox.showwarning("Warning", "Select stock first")
            return

        try:
            new_stock = self.stock_entry.get().upper().strip()
            qty = int(self.qty_entry.get())
            price = float(self.price_entry.get())
        except:
            messagebox.showerror("Error", "Invalid input")
            return

        old = self.portfolio[self.selected_stock]

        if (self.selected_stock == new_stock and
            old["qty"] == qty and
            old["price"] == price):
            messagebox.showinfo("Info", "No changes detected")
            return

        del self.portfolio[self.selected_stock]
        self.portfolio[new_stock] = {"qty": qty, "price": price}

        self.reset_selection()
        self.save_data(silent=True)
        self.refresh_table()

        messagebox.showinfo("Success", "Stock updated")

    def delete_stock(self):
        if not self.selected_stock:
            messagebox.showwarning("Warning", "Select stock first")
            return

        del self.portfolio[self.selected_stock]

        self.reset_selection()
        self.save_data(silent=True)
        self.refresh_table()

    def show_summary(self):
        if not self.portfolio:
            messagebox.showwarning("Warning", "Portfolio is empty")
            return

        high = max(self.portfolio, key=lambda s: self.portfolio[s]["qty"] * self.portfolio[s]["price"])
        low = min(self.portfolio, key=lambda s: self.portfolio[s]["qty"] * self.portfolio[s]["price"])

        messagebox.showinfo("Summary", f"📈 Highest: {high}\n📉 Lowest: {low}")

    def update_buttons(self):
        state = "normal" if self.portfolio else "disabled"
        self.save_btn.configure(state=state)
        self.summary_btn.configure(state=state)

    
    def load_data(self):
        if not os.path.exists("portfolio.csv"):
            return

        with open("portfolio.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.portfolio[row["Stock"]] = {
                    "qty": int(row["Quantity"]),
                    "price": float(row["Price"])
                }

    def save_data(self, silent=False):
        if not self.portfolio:
            if not silent:
                messagebox.showwarning("Warning", "No data to save")
            return

        with open("portfolio.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Stock", "Quantity", "Price"])
            for s, d in self.portfolio.items():
                writer.writerow([s, d["qty"], d["price"]])

        if not silent:
            messagebox.showinfo("Saved", "Portfolio saved successfully")


if __name__ == "__main__":
    root = ctk.CTk()
    app = StockApp(root)
    root.mainloop()