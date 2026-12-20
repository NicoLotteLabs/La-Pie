"""Tableau de bord local de La Pie."""
import datetime
import json
import os
import subprocess
import sys
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import ttk, messagebox

import la_pie as pie

BG, CARD, TEXT, MUTED, MINT = "#0b1522", "#15263a", "#f0f5ff", "#b2c5da", "#81ebca"
PRIO = ("Faible", "Normale", "Haute")
SORT = ("Étoiles", "Mise à jour", "Sens local")


def open_path(path):
    if sys.platform == "win32":
        os.startfile(path)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path)])


def label(frame, text, size=10, color=TEXT, bold=False):
    return tk.Label(frame, text=text, fg=color, bg=frame["bg"],
                    font=("Segoe UI", size, "bold" if bold else "normal"))


def check(frame, text, var):
    return tk.Checkbutton(frame, text=text, variable=var, bg=frame["bg"], fg=TEXT,
                          activebackground=CARD, activeforeground=MINT, selectcolor=BG,
                          anchor="w", cursor="hand2", relief="flat")


class Dashboard:
    def __init__(self, app, folder):
        self.app, self.folder = app, folder
        folder.mkdir(parents=True, exist_ok=True)
        app.title("La Pie   /   Veille GitHub   ·   0.3")
        app.configure(bg=BG, padx=20, pady=14)
        app.option_add("*Font", "{Segoe UI} 10")
        label(app, "N I C O L O T T E   L A B S     /     V E I L L E    G I T H U B", 9, MINT, True).pack(anchor="w")
        label(app, "La Pie   ·   Réglages", 21, TEXT, True).pack(anchor="w", pady=(2, 10))
        panel = tk.Frame(app, bg=BG)
        panel.pack(fill="both", expand=True)
        left = tk.Frame(panel, bg=CARD, padx=14, pady=10)
        right = tk.Frame(panel, bg=CARD, padx=14, pady=10)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right.pack(side="left", fill="both", expand=True)
        label(left, "THÈMES", 10, MINT, True).grid(row=0, column=0, sticky="w")
        label(left, "PRIORITÉ", 10, MINT, True).grid(row=0, column=1, sticky="w")
        left.columnconfigure(0, weight=1)
        self.topics = {}
        for i, t in enumerate(pie.THEMES, 1):
            enabled = tk.BooleanVar()
            combo = ttk.Combobox(left, values=PRIO, state="readonly", width=10)
            check(left, t, enabled).grid(row=i, column=0, sticky="ew", padx=(0, 14), pady=2)
            combo.grid(row=i, column=1)
            self.topics[t] = enabled, combo
        label(right, "SÉLECTION   /   MIT", 10, MINT, True).grid(row=0, column=0, sticky="w")
        self.fields = {}
        for i, (k, title) in enumerate(zip(pie.LIMITS, ("Étoiles min.", "Étoiles max.", "Activité sur … jours", "Résultats (1 à 6)")), 1):
            label(right, title).grid(row=i, column=0, pady=6, sticky="w")
            v = tk.StringVar()
            self.fields[k] = v
            a, b = pie.LIMITS[k]
            ttk.Spinbox(right, from_=a, to=b, textvariable=v, width=13).grid(row=i, column=1)
        label(right, "Trier par").grid(row=5, column=0, sticky="w", pady=6)
        self.sort = ttk.Combobox(right, values=SORT, state="readonly", width=13)
        self.sort.grid(row=5, column=1)
        self.tiny = tk.BooleanVar()
        check(right, "Premier thème à 0–49 étoiles", self.tiny).grid(row=6, column=0, columnspan=2, sticky="w", pady=(10, 0))
        label(right, "Sens local ignore les seuils et ce créneau.\nLa spéciale reste limitée à 49 étoiles.", 9, MUTED).grid(row=7, column=0, columnspan=2, sticky="w")
        ttk.Button(right, text="Rétablir les valeurs par défaut", command=lambda: self.fill(pie.DEFAULT)).grid(row=8, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        label(app, "Besoin à privilégier en mode Sens local   ·   vide = objectif propre à chaque thème", 10, MINT).pack(anchor="w", pady=(8, 3))
        self.need = tk.StringVar()
        ttk.Entry(app, textvariable=self.need).pack(fill="x", ipady=3)
        self.info = label(app, "Les réglages enregistrés valent aussi pour les rondes programmées.", 10, MUTED)
        self.info.pack(anchor="w", pady=10)
        actions = tk.Frame(app, bg=BG)
        actions.pack(fill="x")
        self.buttons = []
        for text, action in [("Enregistrer", self.store), ("Lancer la ronde", lambda: self.start(False)),
                             ("Spéciale < 50", lambda: self.start(True)), ("Rapports", lambda: open_path(folder))]:
            b = tk.Button(actions, text=text, command=action, bg=MINT if len(self.buttons)==1 else CARD,
                          fg=BG if len(self.buttons)==1 else TEXT, relief="flat", padx=13, pady=8, cursor="hand2")
            b.pack(side="left", padx=(0, 8))
            self.buttons.append(b)
        self.last = tk.Button(actions, text="Lire", command=self.read, bg=CARD, fg=TEXT, relief="flat", padx=12, pady=8, cursor="hand2")
        self.last.pack(side="left")
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.fill(pie.settings(folder))

    def read(self):
        import re
        import webbrowser
        report = max(self.folder.glob("*.md"), default=None)
        if not report:
            self.info.configure(text="Aucune ronde pour le moment.")
            return
        win = tk.Toplevel(self.app)
        win.title("La Pie   /   Dernière ronde")
        box = tk.Text(win, bg=BG, fg=TEXT, padx=20, pady=16, wrap="word", width=82, height=28)
        box.pack(expand=True, fill="both")
        box.tag_configure("title", foreground=MINT, font=("Segoe UI", 14, "bold"))
        for i, line in enumerate(report.read_text(encoding="utf-8").splitlines()):
            found = re.fullmatch(r"## (.+) · \[([\w.-]+/[\w.-]+)\]\(https://github.com/\2\)", line)
            if found:
                tag = str(i)
                url = "https://github.com/" + found[2]
                box.tag_configure(tag, foreground=MINT, underline=True)
                box.tag_bind(tag, "<Button-1>", lambda _, link=url: webbrowser.open(link))
                box.tag_bind(tag, "<Enter>", lambda _: box.configure(cursor="hand2"))
                box.tag_bind(tag, "<Leave>", lambda _: box.configure(cursor="arrow"))
                box.insert("end", found[1] + "   /   " + found[2] + "\n", tag)
            elif line.startswith("# "):
                box.insert("end", line[2:] + "\n", "title")
            else:
                box.insert("end", line.replace("**", "").removeprefix("> ") + "\n")
        box.configure(state="disabled")

    def fill(self, conf):
        for k, v in self.fields.items():
            v.set(conf[k])
        for t, (enabled, combo) in self.topics.items():
            n = conf["priorites"][t]
            enabled.set(n > 0)
            combo.current((n or 2) - 1)
        self.sort.current(("stars", "updated", "sens").index(conf["tri"]))
        self.need.set(conf.get("besoin", ""))
        self.tiny.set(conf["pepite"])

    def store(self):
        try:
            if not all(v.get().strip().isdecimal() for v in self.fields.values()):
                raise ValueError("Utilise des nombres entiers positifs ou nuls.")
            conf = {k: int(v.get()) for k, v in self.fields.items()}
            conf.update(priorites={t: c.current()+1 if e.get() else 0 for t, (e, c) in self.topics.items()},
                        besoin=self.need.get().strip(), tri=("stars", "updated", "sens")[self.sort.current()], pepite=self.tiny.get())
            pie.save(self.folder / "reglages.json", json.dumps(pie.validate(conf), ensure_ascii=False, indent=2))
        except (ValueError, OSError) as exc:
            self.info.configure(text=str(exc)[:85], fg="#ffb5a2")
            return False
        self.info.configure(text="Réglages enregistrés sur ce PC.", fg=MINT)
        return True

    def start(self, small):
        if not self.store():
            return
        for b in self.buttons[:3]:
            b.configure(state="disabled")
        self.info.configure(text="Recherche sur GitHub en cours…", fg=MUTED)
        self.job = self.pool.submit(pie.run, self.folder, datetime.date.today(), small=small)
        self.poll()

    def poll(self):
        if not self.job.done():
            self.app.after(150, self.poll)
            return
        for b in self.buttons[:3]:
            b.configure(state="normal")
        try:
            path, count = self.job.result()
            self.info.configure(text=f"{count} résultat(s)   ·   {path.name}", fg=MINT)
        except Exception as exc:
            self.info.configure(text=f"Ronde interrompue   ·   {exc}"[:85], fg="#ffb5a2")


if __name__ == "__main__":
    root = tk.Tk()
    try:
        dashboard = Dashboard(root, Path(__file__).resolve().parent / "rapports")
    except (OSError, ValueError, TypeError) as error:
        messagebox.showerror("La Pie", str(error))
        root.destroy()
    else:
        root.mainloop()
