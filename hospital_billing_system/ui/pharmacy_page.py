import tkinter as tk
from tkinter import ttk, messagebox


class PharmacyPage(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=15)
        self.pack(fill="both", expand=True)

        self._build_header()
        self._build_stats()
        self._build_actions()
        self._build_inventory()
        self._build_bottom()

    def _build_header(self):
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 15))

        left = ttk.Frame(header)
        left.pack(side="left", fill="x", expand=True)

        ttk.Label(
            left,
            text="💊 Pharmacy Management",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w")

        ttk.Label(
            left,
            text="Manage medicines, suppliers, inventory, expiry tracking and pharmacy billing.",
            font=("Segoe UI", 10),
            foreground="gray"
        ).pack(anchor="w", pady=(2, 0))

        right = ttk.Frame(header)
        right.pack(side="right")

        ttk.Button(
            right,
            text="➕ Add Medicine",
            command=lambda: self.placeholder("Add Medicine")
        ).pack(side="left", padx=5)

        ttk.Button(
            right,
            text="🔄 Refresh",
            command=lambda: self.placeholder("Refresh")
        ).pack(side="left", padx=5)

        ttk.Button(
            right,
            text="📤 Export",
            command=lambda: self.placeholder("Export")
        ).pack(side="left", padx=5)

    def _build_stats(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x", pady=(0, 15))

        cards = [
            ("💊 Total Medicines", "458"),
            ("⚠ Low Stock", "12"),
            ("⏰ Expiring Soon", "9"),
            ("💰 Today's Sales", "₹18,450"),
        ]

        for title, value in cards:
            card = ttk.LabelFrame(frame, text=title, padding=15)
            card.pack(side="left", fill="both", expand=True, padx=8)

            ttk.Label(
                card,
                text=value,
                font=("Segoe UI", 24, "bold")
            ).pack()

            ttk.Label(
                card,
                text="Live Dashboard",
                foreground="gray"
            ).pack(pady=(5, 0))

    def _build_actions(self):
        outer = ttk.Frame(self)
        outer.pack(fill="x", pady=10)

        search = ttk.Frame(outer)
        search.pack(fill="x")

        ttk.Label(search, text="Search").pack(side="left")

        self.search_var = tk.StringVar()
        ttk.Entry(search, textvariable=self.search_var, width=40).pack(side="left", padx=5)

        ttk.Button(search, text="Search").pack(side="left")

        btns = ttk.Frame(outer)
        btns.pack(fill="x", pady=10)

        actions = [
            "➕ Add Medicine",
            "✏ Edit",
            "🗑 Delete",
            "📦 Update Stock",
            "🚚 Suppliers",
            "🧾 Generate Bill",
            "📄 Export Report",
        ]
        for a in actions:
            ttk.Button(
                btns,
                text=a,
                command=lambda x=a: self.placeholder(x)
            ).pack(side="left", padx=5)

    def _build_inventory(self):
        frame = ttk.LabelFrame(self, text="Medicine Inventory")
        frame.pack(fill="both", expand=True, pady=10)

        cols = (
            "Code",
            "Medicine",
            "Category",
            "Batch",
            "Supplier",
            "Quantity",
            "Price",
            "Expiry",
            "Status",
        )

        self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        self.tree.tag_configure("ok", foreground="green")
        self.tree.tag_configure("low", foreground="orange")
        self.tree.tag_configure("critical", foreground="red")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor="center")

        self.tree.pack(fill="both", expand=True)

        sample = [
            ("MED001", "Paracetamol", "Tablet", "B1001", "PharmaCare Distributors", 450, "25", "12-09-2026", "In Stock"),
            ("MED002", "Cetirizine", "Tablet", "B1002", "PharmaCare Distributors", 20, "35", "28-07-2026", "Low Stock"),
            ("MED003", "Amoxicillin", "Capsule", "B1003", "PharmaCare Distributors", 60, "120", "18-08-2026", "Available"),
            ("MED004", "Vitamin C", "Tablet", "B1004", "PharmaCare Distributors", 8, "80", "16-07-2026", "Critical"),
        ]

        for row in sample:

            status = row[-1]

            if status == "In Stock":
                tag = "ok"
            elif status == "Low Stock":
                tag = "low"
            else:
                tag = "critical"

            self.tree.insert("", "end", values=row, tags=(tag,))

    def _build_bottom(self):
        bottom = ttk.Frame(self)
        bottom.pack(fill="x", pady=10)

        left = ttk.LabelFrame(bottom, text="Expiry Alerts")
        left.pack(side="left", fill="both", expand=True, padx=5)

        expiry = tk.Listbox(left, height=8)
        expiry.pack(fill="both", expand=True)

        for i in [
            "Insulin - 5 days",
            "Vitamin D - 8 days",
            "Cough Syrup - 10 days"
        ]:
            expiry.insert("end", i)

        right = ttk.LabelFrame(bottom, text="Recent Pharmacy Sales")
        right.pack(side="left", fill="both", expand=True, padx=5)

        sales = tk.Listbox(right, height=8)
        sales.pack(fill="both", expand=True)

        for i in [
            "INV1001 - ₹540",
            "INV1002 - ₹1250",
            "INV1003 - ₹340",
            "INV1004 - ₹980"
        ]:
            sales.insert("end", i)

    def placeholder(self, action):
        messagebox.showinfo("Action", f"{action} clicked.\nConnect this button to your existing services.")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("MediCore ERP - Pharmacy")
    root.geometry("1300x800")
    PharmacyPage(root)
    root.mainloop()
