import customtkinter as ctk
from tkinter import ttk

from ui.theme import BORDER, CARD, PRIMARY, PRIMARY_HOVER, TEXT, TEXT_LIGHT


class InventoryTable(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
        )

        self.configure(height=500)
        self.create_table()

    def theme_color(self, color):
        if isinstance(color, tuple):
            return color[1] if ctk.get_appearance_mode() == "Dark" else color[0]
        return color

    def create_table(self):
        ctk.CTkLabel(
            self,
            text="Inventory Management",
            font=("Segoe UI", 24, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=20, pady=(20, 8))

        ctk.CTkLabel(
            self,
            text="Monitor inventory levels, suppliers, prices, and stock availability.",
            font=("Segoe UI", 13),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", padx=20, pady=(0, 15))

        table_frame = ctk.CTkFrame(self, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=self.theme_color(CARD),
            foreground=self.theme_color(TEXT),
            fieldbackground=self.theme_color(CARD),
            rowheight=40,
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 11),
        )
        style.configure(
            "Treeview.Heading",
            background=PRIMARY,
            foreground="white",
            relief="flat",
            font=("Segoe UI", 12, "bold"),
        )
        style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", self.theme_color(TEXT))],
        )
        style.map("Treeview.Heading", background=[("active", PRIMARY_HOVER)])

        columns = (
            "Product ID",
            "Product Name",
            "Category",
            "Supplier",
            "Stock",
            "Price",
            "Reorder Level",
            "Status",
        )

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        widths = {
            "Product ID": 110,
            "Product Name": 180,
            "Category": 145,
            "Supplier": 145,
            "Stock": 90,
            "Price": 120,
            "Reorder Level": 130,
            "Status": 125,
        }

        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=widths[column], anchor="center")

        vertical_scroll = ctk.CTkScrollbar(
            table_frame,
            orientation="vertical",
            command=self.tree.yview,
        )
        horizontal_scroll = ctk.CTkScrollbar(
            table_frame,
            orientation="horizontal",
            command=self.tree.xview,
        )

        self.tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

    def load_data(self, dataframe):
        self.clear_table()

        if dataframe.empty:
            return

        for index, (_, row) in enumerate(dataframe.iterrows()):
            tag = "even" if index % 2 == 0 else "odd"
            self.tree.insert(
                "",
                "end",
                values=(
                    row["Product ID"],
                    row["Product Name"],
                    row["Category"],
                    row["Supplier"],
                    int(row["Stock"]),
                    f"Rs. {row['Price']:,.2f}",
                    int(row["Reorder Level"]),
                    row["Status"],
                ),
                tags=(tag,),
            )

        self.tree.tag_configure("even", background=self.theme_color(CARD))
        self.tree.tag_configure(
            "odd",
            background="#F8FAFC" if ctk.get_appearance_mode() == "Light" else "#243349",
        )

    def clear_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
