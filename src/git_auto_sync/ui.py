"""Desktop foundation: repository management and local Git inspection."""
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

from . import __version__
from .database import RepositoryStore
from .git_service import git_installed, inspect_repository


def launch() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = ctk.CTk()
    app.title(f"Git Auto Sync · {__version__}")
    app.geometry("940x660")
    app.minsize(760, 540)
    store = RepositoryStore()

    header = ctk.CTkFrame(app, fg_color="transparent")
    header.pack(fill="x", padx=28, pady=(24, 12))
    ctk.CTkLabel(header, text="Git Auto Sync", font=ctk.CTkFont(size=29, weight="bold")).pack(side="left")
    ctk.CTkLabel(header, text=f"v{__version__}  ·  Painel local", text_color="#94a3b8").pack(side="right")

    status = ctk.CTkLabel(app, text="", anchor="w", font=ctk.CTkFont(size=14))
    status.pack(fill="x", padx=28, pady=(0, 8))
    list_frame = ctk.CTkScrollableFrame(app, corner_radius=14, fg_color="#172337")
    list_frame.pack(fill="both", expand=True, padx=28, pady=(0, 16))

    form = ctk.CTkFrame(app, fg_color="#172337", corner_radius=12)
    form.pack(fill="x", padx=28, pady=(0, 22))
    path_var = tk.StringVar()
    branch_var = tk.StringVar(value="main")
    ctk.CTkEntry(form, textvariable=path_var, placeholder_text="Pasta do repositório", width=420).pack(side="left", padx=(12, 5), pady=12, fill="x", expand=True)
    ctk.CTkButton(form, text="Procurar", width=85, command=lambda: path_var.set(filedialog.askdirectory() or path_var.get())).pack(side="left", padx=5)
    ctk.CTkEntry(form, textvariable=branch_var, width=95).pack(side="left", padx=5)

    def refresh() -> None:
        for child in list_frame.winfo_children():
            child.destroy()
        entries = store.list()
        status.configure(text=f"Git: {'disponível' if git_installed() else 'não encontrado'}  ·  {len(entries)} repositório(s) cadastrado(s)")
        if not entries:
            ctk.CTkLabel(list_frame, text="Nenhum repositório cadastrado. Adicione um usando a barra abaixo.", text_color="#94a3b8").pack(pady=38)
        for entry in entries:
            row = ctk.CTkFrame(list_frame, fg_color="#24334a", corner_radius=10)
            row.pack(fill="x", pady=7, padx=8)
            details = ctk.CTkFrame(row, fg_color="transparent")
            details.pack(side="left", fill="both", expand=True, padx=18, pady=12)
            ctk.CTkLabel(details, text=entry.name, anchor="w", font=ctk.CTkFont(size=18, weight="bold")).pack(fill="x")
            ctk.CTkLabel(details, text=f"{entry.path}  ·  alvo: {entry.branch}", text_color="#94a3b8", anchor="w").pack(fill="x")
            try:
                info = inspect_repository(entry.path) if git_installed() else None
                text = f"Branch local: {info['branch']}  ·  {'Alterações locais pendentes' if info['dirty'] else 'Área de trabalho limpa'}" if info else "Instale Git para inspecionar"
                tone = "#facc15" if info and info["dirty"] else "#6ee7b7"
            except (ValueError, OSError) as exc:
                text, tone = str(exc), "#fca5a5"
            ctk.CTkLabel(details, text=text, text_color=tone, anchor="w").pack(fill="x", pady=(4, 0))
            ctk.CTkButton(row, text="Remover", width=96, fg_color="#81464b", hover_color="#a5545c", command=lambda rid=entry.id: remove(rid)).pack(side="right", padx=16)

    def remove(repository_id: int) -> None:
        if messagebox.askyesno("Remover", "Remover este cadastro? Nenhum arquivo do projeto será apagado."):
            store.remove(repository_id)
            refresh()

    def add() -> None:
        try:
            if not git_installed():
                raise ValueError("Instale o Git e reinicie o aplicativo.")
            info = inspect_repository(path_var.get())
            if info["branch"] == "(detached HEAD)":
                raise ValueError("Selecione um repositório com branch ativa.")
            store.add(path_var.get(), branch_var.get())
        except (ValueError, sqlite3.IntegrityError, OSError) as exc:
            messagebox.showerror("Não foi possível cadastrar", str(exc))
            return
        path_var.set("")
        refresh()

    ctk.CTkButton(form, text="Adicionar", width=95, command=add).pack(side="left", padx=(5, 12))
    ctk.CTkButton(app, text="Atualizar painel", command=refresh, height=40).pack(pady=(0, 18))
    refresh()
    app.mainloop()
