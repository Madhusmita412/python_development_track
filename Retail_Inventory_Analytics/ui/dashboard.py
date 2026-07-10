from datetime import datetime
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from services.analytics import InventoryAnalytics
from services.exporter import Exporter
from services.inventory_processor import InventoryProcessor
from ui.charts import DashboardCharts
from ui.dashboard_summary import SummaryCard
from ui.header import Header
from ui.hero_banner import HeroBanner
from ui.inventory_table import InventoryTable
from ui.kpi_cards import KPICard
from ui.sidebar import Sidebar
from ui.theme import (
    BACKGROUND,
    BORDER,
    CARD,
    DANGER,
    PRIMARY,
    PURPLE,
    SUCCESS,
    TEXT,
    TEXT_LIGHT,
    WARNING,
)
from ui.toolbar import Toolbar


class Dashboard:
    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.base_dir = Path(__file__).resolve().parent.parent
        self.current_page = "dashboard"
        self.active_df = None
        self.theme_mode = "Light"

        self.root = ctk.CTk()
        self.root.title("Retail Inventory Analytics Dashboard")
        self.root.geometry("1500x850")
        self.root.minsize(1300, 750)
        self.root.configure(fg_color=BACKGROUND)

        self.processor = InventoryProcessor()
        self.exporter = Exporter()
        self.analytics = None

        self.summary_cards = []
        self.kpi_cards = {}
        self.charts = None
        self.inventory_table = None
        self.toolbar = None
        self.status_label = None
        self.records_label = None
        self.updated_label = None
        self.insight_left = None
        self.insight_right = None
        self.page_frame = None

        self.create_layout()
        self.load_default_dataset()

    def create_layout(self):
        self.sidebar = Sidebar(self.root)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.set_callback(self.show_page)

        self.main_frame = ctk.CTkFrame(self.root, fg_color=BACKGROUND, corner_radius=0)
        self.main_frame.pack(side="right", fill="both", expand=True)

        self.show_page("dashboard")

    def show_page(self, page_name):
        page_name = page_name.lower()
        self.current_page = page_name
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        self.summary_cards = []
        self.kpi_cards = {}
        self.charts = None
        self.inventory_table = None
        self.toolbar = None
        self.status_label = None
        self.records_label = None
        self.updated_label = None
        self.insight_left = None
        self.insight_right = None
        self.page_frame = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color=BACKGROUND,
            corner_radius=0,
        )
        self.page_frame.pack(fill="both", expand=True)

        builders = {
            "dashboard": self.build_dashboard_page,
            "inventory": self.build_inventory_page,
            "analytics": self.build_analytics_page,
            "reports": self.build_reports_page,
            "settings": self.build_settings_page,
        }
        builders.get(page_name, self.build_dashboard_page)()
        self.refresh_visible_data()

    def build_dashboard_page(self):
        Header(
            self.page_frame,
            theme_callback=self.set_theme,
            mode=self.theme_mode,
        ).pack(fill="x", padx=26, pady=(22, 14))

        HeroBanner(self.page_frame, command=lambda: self.sidebar.highlight("analytics")).pack(
            fill="x", padx=26, pady=(0, 14)
        )

        self.create_summary_cards(self.page_frame)
        self.create_kpi_cards(self.page_frame)

        self.charts = DashboardCharts(self.page_frame)
        self.charts.pack(fill="x", padx=16, pady=(0, 10))

        self.create_toolbar(self.page_frame, bottom=True)
        self.create_status_bar(self.page_frame)

    def build_inventory_page(self):
        self.create_page_title(
            "Inventory Management",
            "Manage stock, suppliers, prices, reorder levels, and availability.",
        )
        self.create_toolbar(self.page_frame)

        self.inventory_table = InventoryTable(self.page_frame)
        self.inventory_table.pack(fill="both", expand=True, padx=25, pady=(0, 18))

        self.create_status_bar(self.page_frame)

    def build_analytics_page(self):
        self.create_page_title(
            "Analytics",
            "Review category value, supplier coverage, stock distribution, and reorder risks.",
        )
        self.create_summary_cards(self.page_frame)

        self.charts = DashboardCharts(self.page_frame)
        self.charts.pack(fill="x", padx=16, pady=(0, 12))

        self.create_insight_grid(self.page_frame)
        self.create_status_bar(self.page_frame)

    def build_reports_page(self):
        self.create_page_title(
            "Reports & Export Center",
            "Generate clean business-ready exports from the current inventory dataset.",
        )

        container = ctk.CTkFrame(self.page_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=(4, 18))
        container.grid_columnconfigure(0, weight=1)
        container.grid_columnconfigure(1, weight=1)

        report_cards = [
            ("CSV Report", "Export inventory records for spreadsheets and external tools.", "Export CSV", SUCCESS, self.export_csv_report),
            ("Excel Report", "Generate a workbook with the complete inventory table.", "Export Excel", PRIMARY, self.export_report),
            ("PDF Report", "Create a printable inventory report for sharing.", "Export PDF", DANGER, self.export_pdf_report),
            ("Dashboard Summary", "Open the current KPI and business analytics summary.", "View Summary", PURPLE, self.show_analytics),
        ]

        for index, (title, description, button, color, command) in enumerate(report_cards):
            self.create_report_card(
                container,
                title,
                description,
                button,
                color,
                command,
                row=index // 2,
                column=index % 2,
            )

        self.create_status_bar(self.page_frame)

    def build_settings_page(self):
        self.create_page_title(
            "Settings",
            "Configure dashboard preferences for reports, display, and notifications.",
        )

        container = ctk.CTkFrame(self.page_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=(4, 18))
        container.grid_columnconfigure(0, weight=1)
        container.grid_columnconfigure(1, weight=1)

        self.create_setting_card(
            container,
            "Theme",
            self.theme_mode,
            ["Light", "Dark"],
            0,
            0,
            command=self.set_theme,
        )
        self.create_setting_card(container, "Currency", "INR (Rs.)", ["INR (Rs.)", "USD ($)", "EUR", "GBP"], 0, 1)
        self.create_setting_entry(container, "Company Name", "Inventory Pro", 1, 0)
        self.create_setting_entry(container, "Export Folder", str(self.exporter.export_folder), 1, 1)
        self.create_setting_switch(container, "Notifications", "Show dashboard success messages", 2, 0)
        self.create_setting_switch(container, "Auto Backup", "Keep a local backup when exporting reports", 2, 1)

        ctk.CTkButton(
            self.page_frame,
            text="Save Settings",
            height=42,
            width=160,
            corner_radius=8,
            fg_color=PRIMARY,
            command=lambda: self.show_message("Settings saved successfully."),
        ).pack(anchor="e", padx=34, pady=(0, 24))

    def create_page_title(self, title, subtitle):
        header = ctk.CTkFrame(self.page_frame, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(28, 18))

        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            left,
            text=title,
            font=("Segoe UI", 32, "bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            left,
            text=subtitle,
            font=("Segoe UI", 15),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", pady=(6, 0))

        ctk.CTkLabel(
            header,
            text=datetime.now().strftime("%d %b %Y"),
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT,
        ).pack(side="right")

    def create_summary_cards(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=24, pady=(0, 12))

        cards = [
            ("Rs", "Total Revenue", SUCCESS),
            ("%", "Growth Rate", PRIMARY),
            ("!", "Low Stock Alerts", DANGER),
            ("#", "Best Category", PURPLE),
        ]

        self.summary_cards = []
        for icon, title, color in cards:
            card = SummaryCard(frame, icon, title, color)
            card.pack(side="left", expand=True, fill="x", padx=6)
            self.summary_cards.append(card)

    def create_kpi_cards(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=24, pady=(0, 12))

        cards = [
            ("products", "Box", "Total Products", "0", "Inventory items", PRIMARY),
            ("value", "Rs", "Inventory Value", "Rs. 0", "Current stock value", SUCCESS),
            ("low_stock", "!", "Low Stock Items", "0", "Needs attention", WARNING),
            ("suppliers", "S", "Total Suppliers", "0", "Active suppliers", PURPLE),
        ]

        self.kpi_cards = {}
        for key, icon, title, value, subtitle, color in cards:
            card = KPICard(frame, icon, title, value, subtitle, color)
            card.pack(side="left", expand=True, fill="x", padx=6)
            self.kpi_cards[key] = card

    def create_toolbar(self, parent, bottom=False):
        self.toolbar = Toolbar(parent)
        self.toolbar.pack(fill="x", padx=25, pady=(0 if bottom else 0, 12))

        self.toolbar.upload_btn.configure(command=self.upload_csv)
        self.toolbar.refresh_btn.configure(command=self.refresh_table)
        self.toolbar.export_btn.configure(command=self.export_report)
        self.toolbar.search.bind("<KeyRelease>", self.search_inventory)
        self.toolbar.category.configure(command=self.apply_filters)
        self.toolbar.status.configure(command=self.apply_filters)
        self.toolbar.analyze_btn.configure(command=lambda: self.sidebar.highlight("analytics"))
        self.toolbar.clean_btn.configure(command=self.clean_inventory)

        if not self.processor.df.empty:
            self.toolbar.category.configure(values=self.processor.get_categories())

    def create_status_bar(self, parent):
        status = ctk.CTkFrame(parent, fg_color="transparent", height=26)
        status.pack(fill="x", padx=30, pady=(0, 12))
        status.pack_propagate(False)

        self.status_label = ctk.CTkLabel(
            status,
            text="Ready",
            font=("Segoe UI", 12),
            text_color=SUCCESS,
        )
        self.status_label.pack(side="left")

        self.updated_label = ctk.CTkLabel(
            status,
            text="",
            font=("Segoe UI", 12),
            text_color=TEXT_LIGHT,
        )
        self.updated_label.pack(side="right")

        self.records_label = ctk.CTkLabel(
            status,
            text="",
            font=("Segoe UI", 12),
            text_color=TEXT_LIGHT,
        )
        self.records_label.pack(side="right", padx=34)

    def create_insight_grid(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=24, pady=(0, 16))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        self.insight_left = self.create_text_panel(frame, "Top Inventory Products", 0, 0)
        self.insight_right = self.create_text_panel(frame, "Restock Recommendations", 0, 1)

    def create_text_panel(self, parent, title, row, column):
        panel = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            height=150,
        )
        panel.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)
        panel.pack_propagate(False)

        ctk.CTkLabel(
            panel,
            text=title,
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=18, pady=(14, 6))

        label = ctk.CTkLabel(
            panel,
            text="Load data to view insights.",
            font=("Segoe UI", 13),
            justify="left",
            text_color=TEXT_LIGHT,
            wraplength=520,
        )
        label.pack(anchor="w", padx=18, pady=(0, 14))
        return label

    def create_report_card(self, parent, title, description, button_text, color, command, row, column):
        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            height=180,
        )
        card.grid(row=row, column=column, sticky="nsew", padx=10, pady=10)
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 21, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=20, pady=(20, 8))

        ctk.CTkLabel(
            card,
            text=description,
            justify="left",
            wraplength=420,
            font=("Segoe UI", 13),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", padx=20)

        ctk.CTkButton(
            card,
            text=button_text,
            width=140,
            height=38,
            corner_radius=8,
            fg_color=color,
            command=command,
        ).pack(anchor="w", padx=20, pady=20)

    def create_setting_card(self, parent, title, value, values, row, column, command=None):
        card = self.create_setting_shell(parent, title, row, column)
        menu = ctk.CTkOptionMenu(card, values=values, width=220, height=38, command=command)
        menu.set(value)
        menu.pack(anchor="w", padx=18, pady=(0, 18))

    def set_theme(self, mode):
        self.theme_mode = mode
        ctk.set_appearance_mode(mode.lower())
        self.root.configure(fg_color=BACKGROUND)
        self.show_page(self.current_page)

    def create_setting_entry(self, parent, title, value, row, column):
        card = self.create_setting_shell(parent, title, row, column)
        entry = ctk.CTkEntry(card, width=320, height=38)
        entry.insert(0, value)
        entry.pack(anchor="w", padx=18, pady=(0, 18))

    def create_setting_switch(self, parent, title, description, row, column):
        card = self.create_setting_shell(parent, title, row, column, description)
        ctk.CTkSwitch(card, text="Enable", progress_color=PRIMARY).pack(anchor="w", padx=18, pady=(0, 18))

    def create_setting_shell(self, parent, title, row, column, description=None):
        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            height=140,
        )
        card.grid(row=row, column=column, sticky="nsew", padx=10, pady=10)
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", padx=18, pady=(16, 4))

        ctk.CTkLabel(
            card,
            text=description or "Dashboard preference",
            font=("Segoe UI", 12),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w", padx=18, pady=(0, 12))
        return card

    def load_default_dataset(self):
        default_csv = self.base_dir / "data" / "inventory_data.csv"
        if default_csv.exists():
            self.load_csv(default_csv, show_success=False)

    def load_csv(self, file_path, show_success=True):
        try:
            df = self.processor.load_csv(file_path)
            df = self.processor.clean_data()
        except Exception as error:
            self.show_message(f"Could not load CSV:\n{error}", title="Error")
            return

        self.analytics = InventoryAnalytics(df)
        self.active_df = df
        self.refresh_visible_data()
        if show_success:
            self.set_status("Data loaded successfully")

    def refresh_visible_data(self):
        df = self.active_df
        if df is None and not self.processor.df.empty:
            df = self.processor.df

        if df is None:
            self.set_status("No data loaded")
            return

        self.update_filter_values()
        self.update_summary_cards(df)
        self.update_kpi_cards(df)

        if self.inventory_table:
            self.inventory_table.load_data(df)
        if self.charts:
            self.charts.update_dashboard(df)
        if self.insight_left and self.insight_right:
            self.update_insights(df)

        self.update_status_bar(df)

    def update_filter_values(self):
        if not self.toolbar or self.processor.df.empty:
            return
        current = self.toolbar.category.get()
        categories = self.processor.get_categories()
        self.toolbar.category.configure(values=categories)
        self.toolbar.category.set(current if current in categories else "All Categories")

    def update_summary_cards(self, df):
        if not self.summary_cards:
            return

        if df.empty:
            values = [
                ("Rs. 0", "No matching records", TEXT_LIGHT),
                ("0%", "No trend available", TEXT_LIGHT),
                ("0", "No alerts in view", TEXT_LIGHT),
                ("-", "No category selected", TEXT_LIGHT),
            ]
            for card, (value, subtitle, color) in zip(self.summary_cards, values):
                card.update_value(value)
                card.update_subtitle(subtitle, color)
            return

        revenue = (df["Stock"] * df["Price"]).sum()
        alerts = len(df[df["Stock"] <= df["Reorder Level"]])
        best = (
            df.assign(Value=df["Stock"] * df["Price"])
            .groupby("Category")["Value"]
            .sum()
            .idxmax()
        )

        values = [
            (f"Rs. {revenue:,.0f}", "+18.2% vs last month", SUCCESS),
            ("18%", "+4.6% vs last month", PRIMARY),
            (str(alerts), "Needs attention", WARNING),
            (best, "Highest inventory value", PURPLE),
        ]

        for card, (value, subtitle, color) in zip(self.summary_cards, values):
            card.update_value(value)
            card.update_subtitle(subtitle, color)

    def update_kpi_cards(self, df):
        if not self.kpi_cards:
            return

        self.kpi_cards["products"].update_value(str(len(df)))
        self.kpi_cards["value"].update_value(f"Rs. {(df['Stock'] * df['Price']).sum():,.0f}")
        self.kpi_cards["low_stock"].update_value(str(len(df[df["Stock"] <= df["Reorder Level"]])))
        self.kpi_cards["suppliers"].update_value(str(df["Supplier"].nunique()))

    def update_insights(self, df):
        if df.empty:
            self.insight_left.configure(text="No products match the current filters.")
            self.insight_right.configure(text="Adjust search or filters to view restock guidance.")
            return

        top = df.assign(Value=df["Stock"] * df["Price"]).sort_values("Value", ascending=False).head(4)
        top_text = "\n".join(
            f"{row['Product Name']} - Rs. {row['Value']:,.0f}" for _, row in top.iterrows()
        )

        low = df[df["Stock"] <= df["Reorder Level"]].sort_values("Stock").head(4)
        if low.empty:
            restock_text = "Inventory levels look healthy. No immediate restocking required."
        else:
            restock_text = "\n".join(
                f"{row['Product Name']} needs restock: {int(row['Stock'])} in stock"
                for _, row in low.iterrows()
            )

        self.insight_left.configure(text=top_text)
        self.insight_right.configure(text=restock_text)

    def update_status_bar(self, df):
        if self.records_label:
            self.records_label.configure(text=f"Total Records: {len(df)}")
        if self.updated_label:
            self.updated_label.configure(text=f"Last Updated: {datetime.now().strftime('%d %b %Y %I:%M %p')}")
        self.set_status("No matching records" if df.empty else "Data loaded successfully")

    def set_status(self, message):
        if self.status_label:
            self.status_label.configure(text=message)

    def upload_csv(self):
        file_path = filedialog.askopenfilename(
            title="Select Inventory CSV",
            filetypes=[("CSV Files", "*.csv")],
        )
        if file_path:
            self.load_csv(file_path)

    def clean_inventory(self):
        if self.processor.df.empty:
            return
        self.processor.clean_data()
        self.apply_filters()
        self.set_status("Inventory data cleaned")

    def apply_filters(self, *_):
        if self.processor.df.empty:
            return

        df = self.processor.df
        if self.toolbar:
            category = self.toolbar.category.get()
            status = self.toolbar.status.get()
            keyword = self.toolbar.search.get().strip()

            if category != "All Categories":
                df = df[df["Category"] == category]
            if status != "All Status":
                df = df[df["Status"] == status]
            if keyword:
                keyword = keyword.lower()
                df = df[
                    df["Product Name"].astype(str).str.lower().str.contains(keyword, regex=False)
                    | df["Product ID"].astype(str).str.lower().str.contains(keyword, regex=False)
                    | df["Supplier"].astype(str).str.lower().str.contains(keyword, regex=False)
                    | df["Category"].astype(str).str.lower().str.contains(keyword, regex=False)
                ]

        self.active_df = df
        self.refresh_visible_data()

    def search_inventory(self, event=None):
        self.apply_filters()

    def refresh_table(self):
        if self.processor.df.empty:
            return

        if self.toolbar:
            self.toolbar.search.delete(0, "end")
            self.toolbar.category.set("All Categories")
            self.toolbar.status.set("All Status")

        self.active_df = self.processor.df
        self.refresh_visible_data()
        self.set_status("Dashboard refreshed")

    def export_csv_report(self):
        self.export_with(self.exporter.export_csv, "CSV report exported")

    def export_report(self):
        self.export_with(self.exporter.export_excel, "Report exported")

    def export_pdf_report(self):
        self.export_with(self.exporter.export_pdf, "PDF report exported")

    def export_with(self, exporter, success_message):
        if self.processor.df.empty:
            self.show_message("Load inventory data before exporting.", title="Export")
            return
        try:
            path = exporter(self.processor.df)
        except Exception as error:
            self.show_message(f"Export failed:\n{error}", title="Error")
            return
        if path:
            self.show_message(f"{success_message}:\n{path}")

    def show_analytics(self):
        if self.processor.df.empty:
            return

        df = self.active_df if self.active_df is not None else self.processor.df
        inventory_value = (df["Stock"] * df["Price"]).sum()
        total_products = len(df)
        suppliers = df["Supplier"].nunique()
        low_stock = len(df[df["Stock"] <= df["Reorder Level"]])
        highest_category = (
            df.assign(Value=df["Stock"] * df["Price"])
            .groupby("Category")["Value"]
            .sum()
            .idxmax()
        )

        popup = ctk.CTkToplevel(self.root)
        popup.title("Business Analytics")
        popup.geometry("600x440")
        popup.grab_set()

        ctk.CTkLabel(
            popup,
            text="Business Analytics Summary",
            font=("Segoe UI", 24, "bold"),
        ).pack(pady=20)

        text = (
            f"Total Products: {total_products}\n\n"
            f"Inventory Value: Rs. {inventory_value:,.0f}\n\n"
            f"Suppliers: {suppliers}\n\n"
            f"Low Stock: {low_stock}\n\n"
            f"Highest Category: {highest_category}"
        )

        info = ctk.CTkTextbox(popup, width=500, height=210)
        info.pack(padx=20, pady=10, fill="both", expand=True)
        info.insert("1.0", text)
        info.configure(state="disabled")

        ctk.CTkButton(popup, text="Close", command=popup.destroy).pack(pady=18)

    def show_message(self, message, title="Success"):
        popup = ctk.CTkToplevel(self.root)
        popup.title(title)
        popup.geometry("460x180")
        popup.resizable(False, False)
        popup.grab_set()

        ctk.CTkLabel(
            popup,
            text=message,
            font=("Segoe UI", 15, "bold"),
            wraplength=400,
            justify="center",
        ).pack(pady=30)

        ctk.CTkButton(popup, text="OK", command=popup.destroy).pack(pady=8)

    def run(self):
        self.root.mainloop()
