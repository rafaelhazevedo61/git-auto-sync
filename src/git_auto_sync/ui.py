"""Desktop foundation: repository management and local Git inspection."""
import sqlite3
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

from . import __version__
from .database import RepositoryStore
from .git_service import git_installed, inspect_repository, remote_status, safe_pull


def launch() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = ctk.CTk()
    app.title(f"Git Auto Sync · {__version__}")
    app.geometry("1250x700")
    app.minsize(900, 540)
    store = RepositoryStore()
    pool = ThreadPoolExecutor(max_workers=4)
    pending = {}
    due = {}
    snapshots = {}
    pulling = set()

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
            text, stamp = snapshots.get(entry.id, ("Aguardando verificação", "—"))
            mode = "Monitoramento ativo" if entry.enabled else "Monitoramento pausado"
            if entry.id in pending:
                mode += " · Operação em andamento"
            ctk.CTkLabel(details, text=mode, text_color="#94a3b8", anchor="w").pack(fill="x")
            if text.startswith(("Erro", "Pull bloqueado", "Divergente", "Branch diferente")):
                tone = "#f87171"
            elif "Alterações locais pendentes" in text:
                tone = "#fb923c"
            elif "commit(s) pendente(s)" in text or "à frente" in text:
                tone = "#facc15"
            elif text.startswith("Atualizado"):
                tone = "#6ee7b7"
            else:
                tone = "#94a3b8"
            ctk.CTkLabel(details, text=f"{text} | Última: {stamp}", text_color=tone, anchor="w").pack(fill="x", pady=(4, 0))
            ctk.CTkButton(row, text="Atualizar (Pull)", width=120, fg_color="#237c4b",
                          state="disabled" if entry.id in pending else "normal",
                          command=lambda e=entry: pull_one(e)).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Verificar agora", width=110,
                          state="disabled" if entry.id in pending else "normal",
                          command=lambda e=entry: verify_one(e)).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Configurar", width=90, command=lambda e=entry: configure(e)).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Pausar" if entry.enabled else "Retomar", width=85, command=lambda e=entry: toggle(e)).pack(side="right", padx=5)
            ctk.CTkButton(row, text="Remover", width=96, fg_color="#81464b", hover_color="#a5545c", state="disabled" if entry.id in pending else "normal", command=lambda rid=entry.id: remove(rid)).pack(side="right", padx=16)

    def toggle(entry):
        store.configure(entry.id, not entry.enabled, entry.interval_seconds)
        due[entry.id] = 0
        refresh()

    def configure(entry):
        value = ctk.CTkInputDialog(text="Intervalo em segundos (10–3600)", title="Monitoramento").get_input()
        if value is None:
            return
        try:
            store.configure(entry.id, entry.enabled, int(value))
        except ValueError as exc:
            messagebox.showerror("Intervalo inválido", str(exc))
            return
        due[entry.id] = 0
        refresh()

    def history():
        window = ctk.CTkToplevel(app)
        window.title("Histórico de atividades (UTC)")
        window.geometry("720x480")
        area = ctk.CTkTextbox(window)
        area.pack(fill="both", expand=True, padx=12, pady=12)
        for stamp, message in store.history():
            area.insert("end", f"{stamp} · {message}\n")
        area.configure(state="disabled")

    def submit(entry, pull=False):
        if entry.id in pending:
            return False
        pending[entry.id] = (entry, pool.submit(safe_pull if pull else remote_status, entry.path, entry.branch))
        if pull:
            pulling.add(entry.id)
        return True

    def verify_one(entry):
        if submit(entry):
            refresh()

    def verify_all():
        for entry in store.list():
            submit(entry)
        refresh()

    def pull_one(entry):
        if submit(entry, pull=True):
            refresh()

    def pull_all():
        if messagebox.askyesno("Atualizar todos", "Aplicar atualizações fast-forward nos repositórios disponíveis? Os ocupados serão ignorados."):
            for entry in store.list():
                submit(entry, pull=True)
            refresh()

    def poll():
        entries = {entry.id: entry for entry in store.list()}
        changed = False
        for rid, (entry, future) in list(pending.items()):
            if not future.done():
                continue
            del pending[rid]
            was_pull = rid in pulling
            pulling.discard(rid)
            if entries.get(rid) is None or entries[rid].path != entry.path:
                continue
            try:
                result = future.result()
            except ValueError as exc:
                result = str(exc) if str(exc).startswith("Pull bloqueado:") else "Erro Git (rede, autenticação ou operação)"
            except Exception:
                result = "Erro Git (rede, autenticação ou operação)"
            if was_pull or snapshots.get(rid, ("", ""))[0] != result:
                store.log(entry.name + ": " + result, rid)
            snapshots[rid] = (result, datetime.now().strftime("%H:%M:%S"))
            due[rid] = time.monotonic() + entries[rid].interval_seconds
            changed = True
        for rid, entry in entries.items():
            if entry.enabled and rid not in pending and time.monotonic() >= due.get(rid, 0):
                changed = submit(entry) or changed
        if changed:
            refresh()
        app.after(500, poll)

    def remove(repository_id: int) -> None:
        if messagebox.askyesno("Remover", "Remover este cadastro? Nenhum arquivo do projeto será apagado."):
            store.remove(repository_id)
            snapshots.pop(repository_id, None)
            due.pop(repository_id, None)
            refresh()

    def add() -> None:
        try:
            if not git_installed():
                raise ValueError("Instale o Git e reinicie o aplicativo.")
            if not path_var.get().strip():
                raise ValueError("Selecione uma pasta.")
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
    actions = ctk.CTkFrame(app, fg_color="transparent")
    actions.pack(pady=(0, 18))
    ctk.CTkButton(actions, text="Verificar todos", command=verify_all, height=40).pack(side="left", padx=5)
    ctk.CTkButton(actions, text="Atualizar todos", command=pull_all, height=40, fg_color="#237c4b").pack(side="left", padx=5)
    ctk.CTkButton(app, text="Histórico", command=history).pack(pady=(0, 12))
    def close():
        pool.shutdown(wait=False, cancel_futures=True)
        app.destroy()
    app.protocol("WM_DELETE_WINDOW", close)
    refresh()
    app.after(100, poll)
    app.mainloop()
