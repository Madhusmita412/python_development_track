from __future__ import annotations

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.table import table

from database.schema import Schema
from database.seed import Seeder
from services.auth import AuthService
from services.billing_service import BillingService
from services.doctor_service import DoctorService
from services.patient_service import PatientService
from services.report_service import ReportService
from utils.constants import BillItemType, Gender, PaymentMethod
from utils.formatters import format_currency
from utils.validators import ValidationError
from tkinter import filedialog
import shutil
import os
import sys
import subprocess

try:
    from PIL import Image, ImageTk
except ModuleNotFoundError:
    Image = None
    ImageTk = None


ROOT_DIR = Path(__file__).parent
ASSET_DIR = ROOT_DIR / "assets"

LIGHT_COLORS = {
    "bg": "#F6F8FB",
    "surface": "#FFFFFF",
    "surface_soft": "#F1F5F9",
    "sidebar": "#101828",
    "sidebar_hover": "#1D2939",
    "primary": "#2563EB",
    "primary_soft": "#DBEAFE",
    "success": "#10B981",
    "success_soft": "#D1FAE5",
    "warning": "#F59E0B",
    "warning_soft": "#FEF3C7",
    "danger": "#EF4444",
    "danger_soft": "#FEE2E2",
    "text": "#111827",
    "muted": "#64748B",
    "border": "#E5E7EB",
    "shadow": "#EEF2F7",
    "sidebar_text": "#CBD5E1",
    "sidebar_brand_muted": "#98A2B3",
    "search_bg": "#F8FAFC",
    "input_bg": "#F8FAFC",
    "text_on_primary": "#FFFFFF",
    "table_even": "#FFFFFF",
    "table_odd": "#F8FAFC",
    "header_bg": "#F1F5F9",
}

DARK_COLORS = {
    "bg": "#0B1220",
    "surface": "#111827",
    "surface_soft": "#1F2937",
    "sidebar": "#030712",
    "sidebar_hover": "#1F2937",
    "primary": "#3B82F6",
    "primary_soft": "#1E3A8A",
    "success": "#34D399",
    "success_soft": "#064E3B",
    "warning": "#FBBF24",
    "warning_soft": "#78350F",
    "danger": "#F87171",
    "danger_soft": "#7F1D1D",
    "text": "#E5E7EB",
    "muted": "#94A3B8",
    "border": "#374151",
    "shadow": "#0F172A",
    "sidebar_text": "#CBD5E1",
    "sidebar_brand_muted": "#94A3B8",
    "search_bg": "#0F172A",
    "input_bg": "#0F172A",
    "text_on_primary": "#FFFFFF",
    "table_even": "#111827",
    "table_odd": "#0F172A",
    "header_bg": "#1F2937",
}

COLORS = LIGHT_COLORS.copy()

FONT = "Segoe UI"


class Card(tk.Frame):
    def __init__(self, parent, padding=18, bg=COLORS["surface"], **kwargs):
        super().__init__(parent, bg=COLORS["bg"], **kwargs)
        self.body = tk.Frame(
            self,
            bg=bg,
            padx=padding,
            pady=padding,
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        self.body.pack(fill="both", expand=True)


class AppButton(tk.Button):
    def __init__(self, parent, text, command=None, variant="primary", **kwargs):
        palette = {
            "primary": (COLORS["primary"], "#FFFFFF", "#1D4ED8"),
            "secondary": (COLORS["surface"], COLORS["text"], COLORS["surface_soft"]),
            "danger": (COLORS["danger"], "#FFFFFF", "#DC2626"),
        }[variant]
        super().__init__(
            parent,
            text=text,
            command=command or (lambda: None),
            bg=palette[0],
            fg=palette[1],
            activebackground=palette[2],
            activeforeground=palette[1],
            relief="flat",
            bd=0,
            padx=18,
            pady=10,
            cursor="hand2",
            font=(FONT, 10, "bold"),
            **kwargs,
        )
        self.default_bg = palette[0]
        self.hover_bg = palette[2]
        self.bind("<Enter>", lambda _event: self.configure(bg=self.hover_bg))
        self.bind("<Leave>", lambda _event: self.configure(bg=self.default_bg))


class StatCard(Card):
    def __init__(self, parent, title, value, subtitle, badge, color, trend):
        super().__init__(parent, padding=15, height=122)
        self.pack_propagate(False)
        self.body.columnconfigure(0, weight=1)
        top = tk.Frame(self.body, bg=COLORS["surface"])
        top.grid(row=0, column=0, sticky="ew")
        tk.Label(top, text=title, bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 9, "bold")).pack(side="left")
        tk.Label(top, text=trend, bg=COLORS["surface"], fg=color, font=(FONT, 9, "bold")).pack(side="right")
        middle = tk.Frame(self.body, bg=COLORS["surface"])
        middle.grid(row=1, column=0, sticky="ew", pady=(10, 4))
        tk.Label(middle, text=value, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 23, "bold")).pack(side="left")
        tk.Label(middle, text=badge, bg=color, fg="#FFFFFF", font=(FONT, 8, "bold"), padx=9, pady=5).pack(side="right")
        tk.Label(self.body, text=subtitle, bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 9)).grid(row=2, column=0, sticky="w")


class ModernTable(Card):
    def __init__(self, parent, columns, rows, title=None, height=9):
        super().__init__(parent, padding=0)
        if title:
            header = tk.Frame(self.body, bg=COLORS["surface"], padx=18, pady=14)
            header.pack(fill="x")
            tk.Label(header, text=title, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 13, "bold")).pack(side="left")

        style = ttk.Style()
        style.configure("Modern.Treeview", rowheight=34, font=(FONT, 10), background=COLORS["table_even"], fieldbackground=COLORS["table_even"], foreground=COLORS["text"], borderwidth=0)
        style.configure("Modern.Treeview.Heading", font=(FONT, 10, "bold"), background=COLORS["header_bg"], foreground=COLORS["text"], relief="flat")
        style.map("Modern.Treeview", background=[("selected", COLORS["primary"])], foreground=[("selected", COLORS["text_on_primary"])])

        self.tree = ttk.Treeview(self.body, columns=columns, show="headings", height=height, style="Modern.Treeview")
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=140, anchor="w")
        self.tree.tag_configure("even", background=COLORS["table_even"], foreground=COLORS["text"])
        self.tree.tag_configure("odd", background=COLORS["table_odd"], foreground=COLORS["text"])
        self.set_rows(rows)
        self.tree.pack(fill="both", expand=True, padx=1, pady=(0, 1))

    def set_rows(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for index, row in enumerate(rows):
            self.tree.insert("", "end", values=row, tags=("even" if index % 2 == 0 else "odd",))


class ChartCard(Card):
    def __init__(self, parent, title, subtitle, chart_type, data):
        super().__init__(parent, padding=16, height=250)
        self.pack_propagate(False)
        tk.Label(self.body, text=title, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 13, "bold")).pack(anchor="w")
        tk.Label(self.body, text=subtitle, bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 9)).pack(anchor="w", pady=(2, 8))

        fig = Figure(figsize=(4.6, 1.9), dpi=100, facecolor=COLORS["surface"])
        axis = fig.add_subplot(111)
        axis.set_facecolor(COLORS["surface"])
        for spine in axis.spines.values():
            spine.set_visible(False)
        axis.tick_params(colors=COLORS["muted"], labelsize=8)
        axis.grid(axis="y", color=COLORS["border"], linewidth=0.8)

        labels, values = zip(*data) if data else ([], [])
        if chart_type == "bar":
            axis.bar(labels, values, color=COLORS["primary"], alpha=0.88, width=0.55)
        elif chart_type == "line":
            axis.plot(labels, values, color=COLORS["success"], linewidth=2.5, marker="o")
            axis.fill_between(labels, values, color=COLORS["success"], alpha=0.12)
        else:
            axis.pie(values, labels=labels, colors=[COLORS["primary"], COLORS["success"], COLORS["warning"], "#7C3AED"], textprops={"fontsize": 8, "color": COLORS["text"]})
        fig.tight_layout(pad=1.2)

        canvas = FigureCanvasTkAgg(fig, master=self.body)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)


class Sidebar(tk.Frame):
    def __init__(self, parent, controller, current_user):
        super().__init__(parent, bg=COLORS["sidebar"], width=246)
        self.controller = controller
        self.current_user = current_user
        self.role = current_user["role_name"]
        self.buttons = {}
        self.pack_propagate(False)
        self._build()

    def _build(self):
        brand = tk.Frame(self, bg=COLORS["sidebar"])
        brand.pack(fill="x", padx=22, pady=(22, 18))
        logo = self.controller.image("logo.png.png", (44, 28))
        if logo:
            tk.Label(brand, image=logo, bg=COLORS["sidebar"]).pack(anchor="w", pady=(0, 10))
        tk.Label(brand, text="MediCore ERP", bg=COLORS["sidebar"], fg="#FFFFFF", font=(FONT, 17, "bold")).pack(anchor="w")
        tk.Label(brand, text="Hospital Management Suite", bg=COLORS["sidebar"], fg=COLORS["sidebar_brand_muted"], font=(FONT, 9)).pack(anchor="w", pady=(3, 0))

        if self.role == "Administrator":

            nav = (
                ("Dashboard", self.controller.show_dashboard),
                ("Patients", self.controller.show_patients),
                ("Doctors", self.controller.show_doctors),
                ("Appointments", lambda: self.controller.show_placeholder(
                "Appointments",
                "Schedule and manage doctor visits.",
                "dashboard.png"
                )),
                ("Pharmacy", lambda: self.controller.show_placeholder(
                "Pharmacy",
                "Inventory, batches, reorder alerts, and expiry monitoring.",
                "billing.png"
                )),
                ("Billing", self.controller.show_billing),
                ("Reports", lambda: self.controller.show_placeholder(
                "Reports",
                "Revenue, department, patient, and medicine reports.",
                "dashboard.png"
                )),
                ("Settings", lambda: self.controller.show_placeholder(
                "Settings",
                "Hospital profile, tax, roles, and system preferences.",
                "hospital_illustration.png"
                )),
            )


        elif self.role == "Doctor":

            nav = (
                ("Dashboard", self.controller.show_dashboard),
                ("Patients", self.controller.show_patients),
                ("Appointments", lambda: self.controller.show_placeholder(
                    "Appointments",
                    "My Scheduled Appointments",
                    "dashboard.png"
                )),
            )


        elif self.role == "Receptionist":

            nav = (
                ("Dashboard", self.controller.show_dashboard),
                ("Patients", self.controller.show_patients),
                ("Appointments", lambda: self.controller.show_placeholder(
                    "Appointments",
                    "Patient Appointment Desk",
                    "dashboard.png"
                )),
                ("Billing", self.controller.show_billing),
            )


        elif self.role == "Pharmacist":

            nav = (
                ("Dashboard", self.controller.show_dashboard),
                ("Pharmacy", lambda: self.controller.show_placeholder(
                    "Pharmacy",
                    "Manage Medicine Inventory",
                    "billing.png"
                )),
            )


        elif self.role == "Accountant":

            nav = (
                ("Dashboard", self.controller.show_dashboard),
                ("Billing", self.controller.show_billing),
                ("Reports", lambda: self.controller.show_placeholder(
                    "Reports",
                    "Financial Reports",
                    "dashboard.png"
                )),
            )


    
        else:

            nav = (
                    ("Dashboard", self.controller.show_dashboard),
                )
        for title, command in nav:
            self._nav_button(title, command)
        tk.Frame(self, bg=COLORS["sidebar"]).pack(fill="both", expand=True)
        self._nav_button("Logout", self.controller.show_login, bottom=True)

    def _nav_button(self, title, command, bottom=False):
        # Strip short uppercase prefixes (e.g., DASH/PAT) and keep one clean label.
        tokens = title.split()
        clean_title = tokens[-1] if tokens else title
        row = tk.Frame(self, bg=COLORS["sidebar"], padx=12)
        row.pack(fill="x", pady=(1, 0), side="bottom" if bottom else "top")
        indicator = tk.Frame(row, bg=COLORS["sidebar"], width=4)
        indicator.pack(side="left", fill="y", pady=6)
        button = tk.Button(
            row,
            text=clean_title,
            command=command,
            anchor="w",
            bg=COLORS["sidebar"],
            fg=COLORS["sidebar_text"],
            activebackground=COLORS["sidebar_hover"],
            activeforeground=COLORS["text_on_primary"],
            relief="flat",
            bd=0,
            padx=14,
            pady=11,
            cursor="hand2",
            font=(FONT, 10),
        )
        button.pack(side="left", fill="x", expand=True)
        button.bind("<Enter>", lambda _event, b=button: b.configure(bg=COLORS["sidebar_hover"], fg=COLORS["text_on_primary"]))
        button.bind("<Leave>", lambda _event, b=button, t=clean_title: self._restore_button(b, t))
        self.buttons[clean_title] = (button, indicator)

    def set_active(self, title):
        for name, (button, indicator) in self.buttons.items():
            if name == title:
                button.configure(bg=COLORS["sidebar_hover"], fg="#FFFFFF", font=(FONT, 10, "bold"))
                indicator.configure(bg=COLORS["primary"])
            else:
                button.configure(bg=COLORS["sidebar"], fg=COLORS["sidebar_text"], font=(FONT, 10))
                indicator.configure(bg=COLORS["sidebar"])

    def _restore_button(self, button, title):
        if button.cget("bg") != COLORS["primary"]:
            button.configure(bg=COLORS["sidebar"], fg=COLORS["sidebar_text"])


class Header(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"], height=64, highlightbackground=COLORS["border"], highlightthickness=1)
        self.app = app
        self.pack_propagate(False)
        self._build()

    def _build(self):
        search_wrap = tk.Frame(self, bg=COLORS["search_bg"], highlightbackground=COLORS["border"], highlightthickness=1)
        search_wrap.pack(side="left", padx=22, pady=13, fill="x", expand=True)
        tk.Label(search_wrap, text="Search", bg=COLORS["search_bg"], fg=COLORS["muted"], font=(FONT, 9), padx=12).pack(side="left")
        entry = tk.Entry(search_wrap, relief="flat", bg=COLORS["search_bg"], fg=COLORS["text"], insertbackground=COLORS["text"], font=(FONT, 9))
        entry.insert(0, "patients, invoices, doctors")
        entry.pack(side="left", fill="x", expand=True, ipady=6)

        right = tk.Frame(self, bg=COLORS["surface"])
        right.pack(side="right", padx=22)
        mode_label = "Dark" if self.app.theme_mode == "light" else "Light"
        tk.Button(
            right,
            text=f"{mode_label} Theme",
            command=self.app.toggle_theme,
            bg=COLORS["surface_soft"],
            fg=COLORS["text"],
            activebackground=COLORS["primary_soft"],
            activeforeground=COLORS["text"],
            relief="flat",
            bd=0,
            padx=10,
            pady=6,
            cursor="hand2",
            font=(FONT, 9, "bold"),
        ).pack(side="left", padx=(0, 12))
        date_text = datetime.now().strftime("%d %b %Y")
        tk.Label(right, text=date_text, bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 9, "bold")).pack(side="left", padx=(0, 16))
        tk.Label(right, text="Alerts", bg=COLORS["primary_soft"], fg=COLORS["primary"], font=(FONT, 8, "bold"), padx=10, pady=6).pack(side="left", padx=(0, 12))
        initials = "".join(part[0] for part in self.app.current_user["full_name"].split()[:2]).upper()
        tk.Label(right, text=initials, bg=COLORS["primary"], fg="#FFFFFF", font=(FONT, 9, "bold"), width=4, height=2).pack(side="left")
        user = tk.Frame(right, bg=COLORS["surface"])
        user.pack(side="left", padx=(10, 0))
        tk.Label(user, text=self.app.current_user["full_name"], bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 10, "bold")).pack(anchor="w")
        tk.Label(user, text=self.app.current_user["role_name"], bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 9)).pack(anchor="w")


class HospitalBillingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        Schema()
        Seeder().run()

        self.title("MediCore  Smart Hospital Management & Billing System")
        self.geometry("1440x840")
        self.minsize(1180, 720)
        self.configure(bg=COLORS["bg"])

        self.auth = AuthService()
        self.patients = PatientService()
        self.doctors = DoctorService()
        self.billing = BillingService()
        self.reports = ReportService()
        self.current_user = None
        self.current_view = "Dashboard"
        self.theme_mode = "light"
        self.images = {}
        self.sidebar = None
        self.content = None
        self.style = None

        self._configure_style()
        self.show_login()

    def _configure_style(self):
        if self.style is None:
            self.style = ttk.Style(self)
            self.style.theme_use("clam")
        self.style.configure("TFrame", background=COLORS["bg"])
        self.style.configure("TCombobox", fieldbackground=COLORS["input_bg"], background=COLORS["input_bg"], foreground=COLORS["text"], bordercolor=COLORS["border"], arrowcolor=COLORS["primary"], padding=6)
        self.style.map("TCombobox", fieldbackground=[("readonly", COLORS["input_bg"])], selectbackground=[("readonly", COLORS["input_bg"])], selectforeground=[("readonly", COLORS["text"])])
        self.style.configure("TEntry", fieldbackground=COLORS["input_bg"], bordercolor=COLORS["border"], foreground=COLORS["text"], padding=6)

    def _set_theme(self, mode: str):
        self.theme_mode = mode
        palette = DARK_COLORS if mode == "dark" else LIGHT_COLORS
        COLORS.clear()
        COLORS.update(palette)
        self.configure(bg=COLORS["bg"])
        self._configure_style()

    def toggle_theme(self):
        next_mode = "dark" if self.theme_mode == "light" else "light"
        self._set_theme(next_mode)
        if self.current_user:
            self.show_shell(self.current_view)
        else:
            self.show_login()

    def image(self, name: str, size: tuple[int, int] | None = None):
        key = f"{name}-{size}"
        if key in self.images:
            return self.images[key]
        path = ASSET_DIR / name
        if not path.exists():
            return None
        try:
            if Image and ImageTk:
                img = Image.open(path)
                if size:
                    img.thumbnail(size, Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
            else:
                photo = tk.PhotoImage(file=str(path))
        except Exception:
            return None
        self.images[key] = photo
        return photo

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.clear()
        self.configure(bg=COLORS["bg"])
        shell = tk.Frame(self, bg=COLORS["bg"])
        shell.pack(fill="both", expand=True, padx=44, pady=36)

        card = Card(shell, padding=0)
        card.place(relx=0.5, rely=0.5, anchor="center", width=1080, height=640)

        left = tk.Frame(card.body, bg=COLORS["surface"], padx=46, pady=40)
        left.pack(side="left", fill="both")
        left.configure(width=430)
        left.pack_propagate(False)

        logo = self.image("logo.png.png", (112, 58))
        if logo:
            tk.Label(left, image=logo, bg=COLORS["surface"]).pack(anchor="w", pady=(0, 18))
        tk.Label(left, text="Welcome to MediCore", bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 25, "bold")).pack(anchor="w")
        tk.Label(left, text="Enterprise hospital management and billing workspace.", bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 10), wraplength=310, justify="left").pack(anchor="w", pady=(8, 24))

        username = tk.StringVar(value="admin")
        password = tk.StringVar(value="admin123")
        self.form_entry(left, "Username", username)
        self.form_entry(left, "Password", password, show="*")

        options = tk.Frame(left, bg=COLORS["surface"])
        options.pack(fill="x", pady=(8, 18))
        remember = tk.IntVar(value=1)
        tk.Checkbutton(options, text="Remember me", variable=remember, bg=COLORS["surface"], fg=COLORS["muted"], activebackground=COLORS["surface"], selectcolor=COLORS["surface"], font=(FONT, 9)).pack(side="left")
        tk.Label(options, text="Forgot password", bg=COLORS["surface"], fg=COLORS["primary"], font=(FONT, 9, "bold")).pack(side="right")

        def submit():
            try:
                self.current_user = self.auth.login(username.get(), password.get())
            except ValidationError as exc:
                messagebox.showerror("Login failed", str(exc))
                return
            self.show_shell()

        AppButton(left, "Login to Dashboard", submit).pack(fill="x", pady=(0, 16))
        demo = "Demo credentials: admin/admin123, reception/reception123, doctor/doctor123, accountant/accountant123"
        tk.Label(left, text=demo, bg=COLORS["surface_soft"], fg=COLORS["muted"], font=(FONT, 9), padx=14, pady=12, wraplength=320, justify="left").pack(fill="x")

        right = tk.Frame(card.body, bg=COLORS["primary"], padx=42, pady=38)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="Smart Hospital Management", bg=COLORS["primary"], fg="#FFFFFF", font=(FONT, 24, "bold")).pack(anchor="w")
        tk.Label(right, text="A polished operations command center for patient care, billing, pharmacy, and executive reporting.", bg=COLORS["primary"], fg="#DBEAFE", font=(FONT, 11), wraplength=500, justify="left").pack(anchor="w", pady=(8, 20))
        hero = self.image("hospital_illustration.png", (500, 330))
        if hero:
            tk.Label(right, image=hero, bg=COLORS["primary"]).pack(pady=(0, 16))
        for item in ("Unified patient records", "Billing with payment tracking", "Operational KPIs and analytics", "Pharmacy stock visibility"):
            tk.Label(right, text=f"  {item}", bg="#1D4ED8", fg="#FFFFFF", font=(FONT, 10, "bold"), padx=14, pady=8).pack(anchor="w", pady=4)
        self.bind("<Return>", lambda _event: submit())

    def show_shell(self, view: str = "Dashboard"):
        self.clear()
        self.sidebar = Sidebar(self,self,self.current_user)
        self.sidebar.pack(side="left", fill="y")
        main = tk.Frame(self, bg=COLORS["bg"])
        main.pack(side="left", fill="both", expand=True)
        Header(main, self).pack(fill="x")
        content_shell = tk.Frame(main, bg=COLORS["bg"])
        content_shell.pack(fill="both", expand=True)
        canvas = tk.Canvas(content_shell, bg=COLORS["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(content_shell, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.content = tk.Frame(canvas, bg=COLORS["bg"], padx=22, pady=18)
        content_window = canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(content_window, width=event.width))
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1 * (event.delta / 120)), "units"))
        self.render_view(view)

    def render_view(self, view: str):
        pages = {
            "Dashboard": self.show_dashboard,
            "Patients": self.show_patients,
            "Doctors": self.show_doctors,
            "Billing": self.show_billing,
            "Appointments": lambda: self.show_placeholder("Appointments", "Schedule and manage doctor visits.", "dashboard.png"),
            "Pharmacy": lambda: self.show_placeholder("Pharmacy", "Inventory, batches, reorder alerts, and expiry monitoring.", "billing.png"),
            "Reports": lambda: self.show_placeholder("Reports", "Revenue, department, patient, and medicine reports.", "dashboard.png"),
            "Settings": lambda: self.show_placeholder("Settings", "Hospital profile, tax, roles, and system preferences.", "hospital_illustration.png"),
        }
        pages.get(view, self.show_dashboard)()

    def clear_content(self, active, title, subtitle, image_name=None):
        if self.sidebar:
            self.sidebar.set_active(active)
        if not self.content:
            return
        for child in self.content.winfo_children():
            child.destroy()
        hero = Card(self.content, padding=0, bg=COLORS["surface"])
        hero.pack(fill="x", pady=(0, 16))
        hero.configure(height=104)
        hero.pack_propagate(False)
        copy = tk.Frame(hero.body, bg=COLORS["surface"], padx=22, pady=16)
        copy.pack(side="left", fill="both", expand=True)
        tk.Label(copy, text=title, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 21, "bold")).pack(anchor="w")
        tk.Label(copy, text=subtitle, bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 9), wraplength=760, justify="left").pack(anchor="w", pady=(5, 0))
        if image_name:
            image = self.image(image_name, (118, 78))
            if image:
                tk.Label(hero.body, image=image, bg=COLORS["surface"]).pack(side="right", padx=24)

    def show_dashboard(self):
        self.current_view = "Dashboard"
        self.clear_content("Dashboard", "Executive Dashboard", "Live hospital performance across clinical operations, revenue, billing, and pharmacy.", "dashboard.png")
        stats = self.billing.dashboard_stats()
        kpis = tk.Frame(self.content, bg=COLORS["bg"])
        kpis.pack(fill="x")
        data = (
            ("Today's Patients", str(stats["patients"]), "Registered patients", "PAT", COLORS["primary"], "+12%"),
            ("Doctors Available", str(stats["doctors"]), "Active specialists", "DOC", COLORS["success"], "+4%"),
            ("Revenue", format_currency(stats["revenue"]), "Collected invoice value", "REV", COLORS["primary"], "+18%"),
            ("Pending Bills", str(max(stats["bills"] - 0, 0)), "Invoices generated", "BIL", COLORS["warning"], "Today"),
            ("Medicine Stock", str(stats["low_stock"]), "Low-stock batches", "STK", COLORS["danger"] if stats["low_stock"] else COLORS["success"], "Alert"),
            ("Emergency Cases", "0", "Critical queue", "ERG", "#7C3AED", "Stable"),
        )
        for index, item in enumerate(data):
            card = StatCard(kpis, *item)
            card.grid(row=index // 3, column=index % 3, sticky="ew", padx=(0 if index % 3 == 0 else 12, 0), pady=(0, 12))
            kpis.columnconfigure(index % 3, weight=1)

        charts = tk.Frame(self.content, bg=COLORS["bg"])
        charts.pack(fill="x", pady=(2, 0))
        revenue = ChartCard(charts, "Revenue Trend", "Last six reporting periods", "line", [("Jan", 24), ("Feb", 32), ("Mar", 29), ("Apr", 44), ("May", 51), ("Jun", 63)])
        revenue.pack(side="left", fill="both", expand=True, padx=(0, 12))
        departments = ChartCard(charts, "Department Performance", "Consultations by specialty", "bar", [("Gen", 42), ("Card", 27), ("Ortho", 31), ("Ped", 22)])
        departments.pack(side="left", fill="both", expand=True, padx=(0, 12))
        panel = Card(charts, padding=16, height=250)
        panel.pack_propagate(False)
        panel.pack(side="left", fill="both", expand=True)
        tk.Label(panel.body, text="Insights", bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 13, "bold")).pack(anchor="w")
        insights = (
            ("Revenue quality", "Billing is ready for same-day collections and partial payments."),
            ("Stock watch", f"{stats['low_stock']} medicine batch requires replenishment review."),
            ("Care capacity", "Doctor coverage is balanced across the seeded departments."),
        )
        for title, text in insights:
            item = tk.Frame(panel.body, bg=COLORS["surface_soft"], padx=12, pady=9)
            item.pack(fill="x", pady=(9, 0))
            tk.Label(item, text=title, bg=COLORS["surface_soft"], fg=COLORS["text"], font=(FONT, 10, "bold")).pack(anchor="w")
            tk.Label(item, text=text, bg=COLORS["surface_soft"], fg=COLORS["muted"], font=(FONT, 8), wraplength=260, justify="left").pack(anchor="w", pady=(3, 0))

        rows = [(b["invoice_number"], b["patient_name"], format_currency(b["grand_total"]), b["payment_status"]) for b in self.billing.list_bills()[:8]]
        table = ModernTable(self.content, ("Invoice", "Patient", "Total", "Status"), rows, "Recent Bills", height=4)
        table.pack(fill="x", pady=(16, 0))

    def show_patients(self):
        self.current_view = "Patients"
        self.clear_content("Patients", "Patient Management", "Register patients, capture demographics, and maintain a clean patient directory.", "patient.png")
        self.patient_form("Patients")

    def patient_form(self, _active):
        form = Card(self.content, padding=18)
        form.pack(fill="x", pady=(0, 18))
        values = {key: tk.StringVar() for key in ("full_name", "age", "phone", "email", "address")}
        gender = tk.StringVar(value=Gender.MALE.value)
        blood = tk.StringVar(value="O+")
        self.grid_entry(form.body, "Full Name", values["full_name"], 0, 0)
        self.grid_entry(form.body, "Age", values["age"], 0, 1)
        self.grid_combo(form.body, "Gender", gender, [g.value for g in Gender], 0, 2)
        self.grid_combo(form.body, "Blood Group", blood, ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], 0, 3)
        self.grid_entry(form.body, "Phone", values["phone"], 1, 0)
        self.grid_entry(form.body, "Email", values["email"], 1, 1)
        self.grid_entry(form.body, "Address", values["address"], 1, 2, colspan=2)

        table_holder = tk.Frame(self.content, bg=COLORS["bg"])

        def refresh():
            rows = [(p["patient_code"], p["full_name"], p["age"] or "", p["gender"] or "", p["blood_group"] or "", p["phone"] or "") for p in self.patients.list_patients()]
            for child in table_holder.winfo_children():
                child.destroy()
            ModernTable(table_holder, ("Code", "Name", "Age", "Gender", "Blood", "Phone"), rows, "Patient Directory", height=11).pack(fill="both", expand=True)

        def save():
            try:
                self.patients.create_patient({**{k: v.get() for k, v in values.items()}, "gender": gender.get(), "blood_group": blood.get()})
            except ValidationError as exc:
                messagebox.showerror("Patient not saved", str(exc))
                return
            for variable in values.values():
                variable.set("")
            refresh()

        AppButton(form.body, "Add Patient", save).grid(row=4, column=0, sticky="ew", padx=6, pady=(12, 0))
        table_holder.pack(fill="both", expand=True)
        refresh()

    def show_doctors(self):
        self.current_view = "Doctors"
        self.clear_content("Doctors", "Doctor Management", "Manage specialists, departments, consultation fees, and contact details.", "doctor.png")
        form = Card(self.content, padding=18)
        form.pack(fill="x", pady=(0, 18))
        departments = self.doctors.list_departments()
        dept_options = [f"{dept['id']} - {dept['name']}" for dept in departments]
        values = {key: tk.StringVar() for key in ("full_name", "specialization", "qualification", "experience_years", "consultation_fee", "phone", "email")}
        department = tk.StringVar(value=dept_options[0] if dept_options else "")
        self.grid_entry(form.body, "Doctor Name", values["full_name"], 0, 0)
        self.grid_combo(form.body, "Department", department, dept_options, 0, 1)
        self.grid_entry(form.body, "Specialization", values["specialization"], 0, 2)
        self.grid_entry(form.body, "Fee", values["consultation_fee"], 0, 3)
        self.grid_entry(form.body, "Experience", values["experience_years"], 1, 0)
        self.grid_entry(form.body, "Qualification", values["qualification"], 1, 1)
        self.grid_entry(form.body, "Phone", values["phone"], 1, 2)
        self.grid_entry(form.body, "Email", values["email"], 1, 3)

        table_holder = tk.Frame(self.content, bg=COLORS["bg"])

        def refresh():
            rows = [(d["full_name"], d["department_name"] or "", d["specialization"] or "", format_currency(d["consultation_fee"]), d["phone"] or "") for d in self.doctors.list_doctors()]
            for child in table_holder.winfo_children():
                child.destroy()
            ModernTable(table_holder, ("Name", "Department", "Specialization", "Fee", "Phone"), rows, "Doctor Directory", height=11).pack(fill="both", expand=True)

        def save():
            try:
                self.doctors.create_doctor({**{k: v.get() for k, v in values.items()}, "department_id": self.selected_id(department.get())})
            except ValidationError as exc:
                messagebox.showerror("Doctor not saved", str(exc))
                return
            for variable in values.values():
                variable.set("")
            refresh()

        AppButton(form.body, "Add Doctor", save).grid(row=4, column=0, sticky="ew", padx=6, pady=(12, 0))
        table_holder.pack(fill="both", expand=True)
        refresh()

    def show_billing(self):
        self.current_view = "Billing"
        self.clear_content("Billing", "Billing Workspace", "Create professional invoices with consultation, pharmacy, room, lab, tax, and payment details.", "billing.png")
        form = Card(self.content, padding=18)
        form.pack(fill="x", pady=(0, 18))
        patients = self.patients.list_patients()
        doctors = self.doctors.list_doctors()
        medicines = self.billing.list_medicines()
        patient_options = [f"{p['id']} - {p['full_name']}" for p in patients]
        doctor_options = [f"{d['id']} - {d['full_name']}" for d in doctors]
        medicine_options = [f"{m['id']} - {m['name']} ({int(m['stock'])} in stock, {format_currency(m['price'])})" for m in medicines]

        patient = tk.StringVar(value=patient_options[0] if patient_options else "")
        doctor = tk.StringVar(value=doctor_options[0] if doctor_options else "")
        medicine = tk.StringVar(value=medicine_options[0] if medicine_options else "")
        values = {key: tk.StringVar(value=default) for key, default in (("consultation", "500"), ("lab", "0"), ("room", "0"), ("other_desc", ""), ("other_amount", "0"), ("medicine_qty", "0"), ("tax", "5"), ("discount", "0"), ("paid", "0"))}

        self.grid_combo(form.body, "Patient", patient, patient_options, 0, 0, colspan=2)
        self.grid_combo(form.body, "Doctor", doctor, doctor_options, 0, 2, colspan=2)
        self.grid_entry(form.body, "Consultation", values["consultation"], 1, 0)
        self.grid_entry(form.body, "Lab", values["lab"], 1, 1)
        self.grid_entry(form.body, "Room", values["room"], 1, 2)
        self.grid_entry(form.body, "Other Amount", values["other_amount"], 1, 3)
        self.grid_entry(form.body, "Other Description", values["other_desc"], 2, 0, colspan=2)
        self.grid_combo(form.body, "Medicine", medicine, medicine_options, 2, 2)
        self.grid_entry(form.body, "Medicine Qty", values["medicine_qty"], 2, 3)
        self.grid_entry(form.body, "Tax %", values["tax"], 3, 0)
        self.grid_entry(form.body, "Discount %", values["discount"], 3, 1)
        self.grid_entry(form.body, "Paid Now", values["paid"], 3, 2)

        bill_lookup: dict[str, int] = {}
        table_holder = tk.Frame(self.content, bg=COLORS["bg"])
        table_holder.pack(fill="both", expand=True)
        table_ref: dict[str, ModernTable | None] = {"table": None}

        def refresh_bills():
            bills = self.billing.list_bills()
            rows = []
            bill_lookup.clear()
            for bill in bills:
                bill_lookup[bill["invoice_number"]] = bill["id"]
                rows.append((bill["invoice_number"], bill["patient_name"], bill["doctor_name"] or "", format_currency(bill["grand_total"]), bill["payment_status"]))

            if table_ref["table"] is None:
                table_ref["table"] = ModernTable(table_holder, ("Invoice", "Patient", "Doctor", "Total", "Status"), rows, "Invoice Register", height=10)
                table_ref["table"].pack(fill="both", expand=True)
            else:
                table_ref["table"].set_rows(rows)
                selection = table.tree.selection()

        def selected_bill_id() -> int:
            table = table_ref["table"]
            assert table is not None
            if table is None:
                raise ValidationError("Invoice table is not ready yet.")

            print("Selection:", table.tree.selection())   # <-- Add this

            selection = table.tree.selection()

            if not selection:
                raise ValidationError("Select an invoice from the register first.")
        def export_selected_pdf():
            try:
                bill_id = selected_bill_id()
                pdf_path = self.reports.export_invoice_pdf(bill_id)
            except (ValidationError, ValueError, TypeError) as exc:
                messagebox.showerror("PDF export failed", str(exc))
                return
            messagebox.showinfo("PDF exported", f"Invoice PDF saved to:\n{pdf_path}")
        
        def download_selected_invoice():
            try:
                bill_id = selected_bill_id()

                pdf_path = self.reports.export_invoice_pdf(bill_id)

                destination = filedialog.asksaveasfilename(
                    title="Download Invoice",
                    defaultextension=".pdf",
                    filetypes=[("PDF Files", "*.pdf")],
                    initialfile=Path(pdf_path).name
                )

                if destination:
                    shutil.copy(pdf_path, destination)

                    messagebox.showinfo(
                        "Download Complete",
                        f"Invoice downloaded successfully.\n\n{destination}"
                    )

            except (ValidationError, ValueError, TypeError, OSError) as exc:
                messagebox.showerror(
                    "Download Failed",
                    str(exc)
                )

        def open_selected_invoice():
            try:
                bill_id = selected_bill_id()

                pdf_path = self.reports.export_invoice_pdf(bill_id)

                if sys.platform.startswith("win"):
                    os.startfile(pdf_path)

                elif sys.platform == "darwin":
                    subprocess.Popen(["open", pdf_path])

                else:
                    subprocess.Popen(["xdg-open", pdf_path])

            except Exception as e:
                messagebox.showerror(
                    "Open Invoice",
                    str(e)
                )

        def print_selected_invoice():
            try:
                bill_id = selected_bill_id()

                pdf_path = self.reports.export_invoice_pdf(bill_id)

                if sys.platform.startswith("win"):
                    os.startfile(pdf_path, "print")

                else:
                    if sys.platform == "darwin":
                        subprocess.Popen(["lp", pdf_path])
                    else:
                        subprocess.Popen(["lp", pdf_path])

                messagebox.showinfo(
                    "Print",
                    "Invoice sent to printer."
                )

            except Exception as e:
                messagebox.showerror(
                    "Print Failed",
                    str(e)
                )

        def email_selected_invoice():
            try:
                bill_id = selected_bill_id()
                details = self.reports.get_invoice_details(bill_id)
                recipient = (details.get("patient_email") or "").strip()
                if not recipient:
                    recipient = simpledialog.askstring("Recipient Email", "Patient email not found. Enter recipient email:") or ""
                result = self.reports.email_invoice(bill_id, recipient)
            except (ValidationError, ValueError, TypeError, OSError) as exc:
                messagebox.showerror("Email automation failed", str(exc))
                return

            if result["status"] == "sent":
                messagebox.showinfo("Email sent", f"Invoice emailed to {result['recipient']}.")
            else:
                messagebox.showinfo(
                    "Email queued",
                    "SMTP is not configured.\n"
                    f"Invoice email has been queued at:\n{result['queued_file']}",
                )

        actions = tk.Frame(self.content, bg=COLORS["bg"])
        actions.pack(fill="x", pady=(0, 10))
        AppButton(
            actions,
            "🔄 Refresh",
            refresh_bills,
            variant="secondary"
        ).pack(side="left", padx=(0, 8))

        AppButton(
            actions,
            "📂 Open PDF",
            open_selected_invoice,
            variant="secondary"
        ).pack(side="left", padx=(0, 8))

        AppButton(
            actions,
            "📄 Export PDF",
            export_selected_pdf,
            variant="secondary"
        ).pack(side="left", padx=(0, 8))

        AppButton(
            actions,
            "📥 Download",
            download_selected_invoice,
            variant="secondary"
        ).pack(side="left", padx=(0, 8))

        AppButton(
            actions,
            "🖨 Print",
            print_selected_invoice,
            variant="secondary"
        ).pack(side="left", padx=(0, 8))

        AppButton(
            actions,
            "📧 Email",
            email_selected_invoice,
            variant="primary"
        ).pack(side="left")
        def save():
            try:
                items = self.billing_items(values, medicine, medicines)
                patient_id = self.selected_id(patient.get())
                if patient_id is None:
                    raise ValidationError("Choose a patient before creating an invoice.")
                self.billing.create_bill(
                    patient_id,
                    self.selected_id(doctor.get()),
                    items,
                    float(values["tax"].get() or 0),
                    float(values["discount"].get() or 0),
                    float(values["paid"].get() or 0),
                    PaymentMethod.CASH.value,
                    self.current_user["id"] if self.current_user else None,
                )
            except (ValidationError, ValueError, TypeError) as exc:
                messagebox.showerror("Bill not created", str(exc))
                return
            messagebox.showinfo("Bill created", "Invoice saved successfully.")
            refresh_bills()

        AppButton(form.body, "Create Invoice", save).grid(row=8, column=0, sticky="ew", padx=6, pady=(12, 0))
        refresh_bills()

    def show_placeholder(self, active, subtitle, image):
        self.current_view = active
        self.clear_content(active, active, subtitle, image)
        row = tk.Frame(self.content, bg=COLORS["bg"])
        row.pack(fill="both", expand=True)
        ChartCard(row, f"{active} Overview", "Portfolio-ready placeholder analytics for this module", "bar", [("Open", 18), ("Active", 32), ("Closed", 24), ("Flagged", 8)]).pack(side="left", fill="both", expand=True, padx=(0, 16))
        panel = Card(row, padding=22)
        panel.pack(side="left", fill="both", expand=True)
        tk.Label(panel.body, text="Module Ready for Expansion", bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 17, "bold")).pack(anchor="w")
        tk.Label(panel.body, text="The navigation and visual system are in place. Add service methods for this module to connect live data, forms, reports, and workflows.", bg=COLORS["surface"], fg=COLORS["muted"], font=(FONT, 10), wraplength=460, justify="left").pack(anchor="w", pady=(10, 18))
        AppButton(panel.body, "Quick Action", variant="secondary").pack(anchor="w")

    def form_entry(self, parent, label, variable, show=None):
        tk.Label(parent, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 10, "bold")).pack(anchor="w", pady=(10, 5))
        entry_kwargs = {
            "textvariable": variable,
            "relief": "flat",
            "bg": COLORS["input_bg"],
            "fg": COLORS["text"],
            "insertbackground": COLORS["text"],
            "font": (FONT, 11),
            "highlightbackground": COLORS["border"],
            "highlightthickness": 1,
        }
        if show is not None:
            entry_kwargs["show"] = show
        entry = tk.Entry(parent, **entry_kwargs)
        entry.pack(fill="x", ipady=10)
        return entry

    def grid_entry(self, parent, label, variable, row, column, colspan=1):
        tk.Label(parent, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 9, "bold")).grid(row=row * 2, column=column, columnspan=colspan, sticky="w", padx=7, pady=(0, 4))
        entry = tk.Entry(parent, textvariable=variable, relief="flat", bg=COLORS["input_bg"], fg=COLORS["text"], insertbackground=COLORS["text"], font=(FONT, 10), highlightbackground=COLORS["border"], highlightthickness=1)
        entry.grid(row=row * 2 + 1, column=column, columnspan=colspan, sticky="ew", padx=7, pady=(0, 10), ipady=8)
        parent.columnconfigure(column, weight=1)
        return entry

    def grid_combo(self, parent, label, variable, values, row, column, colspan=1):
        tk.Label(parent, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=(FONT, 9, "bold")).grid(row=row * 2, column=column, columnspan=colspan, sticky="w", padx=7, pady=(0, 4))
        combo = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly")
        combo.grid(row=row * 2 + 1, column=column, columnspan=colspan, sticky="ew", padx=7, pady=(0, 10), ipady=5)
        parent.columnconfigure(column, weight=1)
        return combo

    def billing_items(self, values, medicine, medicines):
        items = []
        for label, key, item_type in (
            ("Consultation", "consultation", BillItemType.CONSULTATION.value),
            ("Lab Services", "lab", BillItemType.LAB_TEST.value),
            ("Room Charges", "room", BillItemType.ROOM.value),
        ):
            amount = float(values[key].get() or 0)
            if amount > 0:
                items.append({"item_type": item_type, "description": label, "quantity": 1, "unit_price": amount})
        other = float(values["other_amount"].get() or 0)
        if other > 0:
            items.append({"item_type": BillItemType.OTHER.value, "description": values["other_desc"].get() or "Other Charges", "quantity": 1, "unit_price": other})
        qty = int(values["medicine_qty"].get() or 0)
        if qty > 0:
            med_id = self.selected_id(medicine.get())
            med = next((item for item in medicines if item["id"] == med_id), None)
            if med is None:
                raise ValidationError("Choose a valid medicine before adding quantity.")
            items.append({"item_type": BillItemType.MEDICINE.value, "description": med["name"], "quantity": qty, "unit_price": med["price"], "medicine_id": med_id})
        return items

    @staticmethod
    def selected_id(value: str) -> int | None:
        return int(value.split(" - ", 1)[0]) if value else None


if __name__ == "__main__":
    HospitalBillingApp().mainloop()
