import os
import time
import hashlib
import json
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

ARQUIVO_CONFIG = str(Path(__file__).resolve().parent / "config_extensoes.json")

PRESET_PADRAO = {
    'Arquivos Zipados': ['.zip', '.rar', '.7z', '.tar', '.gz'],
    'Documentos': ['.pdf', '.docx', '.doc', '.xml', '.txt', '.xlsx', '.pptx'],
    'Imagens': ['.jpg', '.jpeg', '.png', '.gif', '.svg'],
    'Vídeos e Áudios': ['.mp4', '.mkv', '.avi', '.mp3', '.wav'],
    'Instaladores': ['.exe', '.msi']
}

BG      = "#0f1117"
SURFACE = "#1a1d27"
BORDER  = "#2a2d3e"
TEXT    = "#e8eaf6"
MUTED   = "#6b7280"
ACCENT  = "#6c63ff"

# (cor_badge, cor_hover_borda, desenho, título, descrição)
CARDS = [
    ("#3b82f6", "organizar",   "Organizar por Extensão",  "Move arquivos para subpastas por tipo"),
    ("#f59e0b", "antigos",     "Apagar Arquivos Antigos",  "Remove arquivos não acessados há N dias"),
    ("#a855f7", "duplicados",  "Remover Duplicados",       "Detecta e apaga cópias idênticas"),
    ("#ec4899", "temporarios", "Limpar Temporários",       "Apaga .tmp, .log e caches do sistema"),
    ("#ef4444", "lixeira",     "Esvaziar Lixeira",        "Libera espaço esvaziando a lixeira"),
]

# ── Ícones desenhados em Canvas ──────────────────────────────────────────────
def draw_icon(parent, kind, bg_color, size=38):
    c = tk.Canvas(parent, width=size, height=size, bg=bg_color,
                  highlightthickness=0, cursor="hand2")
    s = size
    w = "#ffffff"
    pad = 8

    if kind == "organizar":
        # pasta
        c.create_rectangle(pad, s*0.38, s-pad, s-pad+2, fill=w, outline="")
        c.create_polygon(pad, s*0.38, pad+s*0.28, s*0.38,
                         pad+s*0.28+4, s*0.26, s-pad, s*0.26,
                         s-pad, s*0.38, fill=w, outline="")

    elif kind == "antigos":
        # relógio
        r = s//2 - pad + 2
        cx, cy = s//2, s//2 + 1
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=w, width=2)
        c.create_line(cx, cy, cx, cy-r+4, fill=w, width=2, capstyle="round")
        c.create_line(cx, cy, cx+r-5, cy+3, fill=w, width=2, capstyle="round")

    elif kind == "duplicados":
        # dois quadrados sobrepostos
        o = 5
        c.create_rectangle(pad+o, pad+o, s-pad+o-2, s-pad+o-2, outline=w, width=2)
        c.create_rectangle(pad-o+2, pad-o+2, s-pad-o+2, s-pad-o+2,
                           fill=bg_color, outline=w, width=2)

    elif kind == "temporarios":
        # raio / relâmpago
        pts = [s*0.55, pad, s*0.3, s*0.52, s*0.5, s*0.52, s*0.45, s-pad, s*0.7, s*0.48, s*0.5, s*0.48]
        c.create_polygon(pts, fill=w, outline="")

    elif kind == "lixeira":
        # lata de lixo
        c.create_rectangle(pad+3, pad+6, s-pad-3, s-pad, fill=w, outline="")
        c.create_rectangle(pad, pad+3, s-pad, pad+6, fill=w, outline="")
        c.create_rectangle(pad+6, pad, s-pad-6, pad+4, fill=w, outline="")
        # linhas internas
        mx = s // 2
        c.create_line(mx, pad+8, mx, s-pad-3, fill=bg_color, width=2)
        c.create_line(mx-5, pad+8, mx-5, s-pad-3, fill=bg_color, width=1)
        c.create_line(mx+5, pad+8, mx+5, s-pad-3, fill=bg_color, width=1)

    return c


# ── Lógica ───────────────────────────────────────────────────────────────────
def set_status(msg, color=MUTED):
    lbl_status.config(text=msg, fg=color)
    app.update_idletasks()


def carregar_configuracoes():
    if os.path.exists(ARQUIVO_CONFIG):
        try:
            with open(ARQUIVO_CONFIG, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return PRESET_PADRAO
    salvar_configuracoes(PRESET_PADRAO)
    return PRESET_PADRAO


def salvar_configuracoes(config):
    with open(ARQUIVO_CONFIG, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)


def abrir_arquivo_config():
    carregar_configuracoes()
    try:
        if os.name == 'nt':
            os.startfile(ARQUIVO_CONFIG)
        else:
            import subprocess
            subprocess.run(['xdg-open' if os.uname().sysname == 'Linux' else 'open', ARQUIVO_CONFIG])
        set_status("Arquivo de configuração aberto no editor.", TEXT)
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível abrir o arquivo: {e}")


def selecionar_pasta(titulo="Selecione uma pasta"):
    root_oculta = tk.Tk()
    root_oculta.withdraw()
    root_oculta.attributes('-topmost', True)
    pasta = filedialog.askdirectory(title=titulo)
    root_oculta.destroy()
    return pasta


def _apagar(arquivo):
    try:
        arquivo.unlink()
        return True
    except:
        return False


def acao_organizar():
    ext = carregar_configuracoes()
    d = selecionar_pasta("Selecione a pasta para ORGANIZAR")
    if not d:
        return
    set_status("Organizando arquivos...", ACCENT)
    origem = Path(d)
    movidos = 0
    for arq in origem.iterdir():
        if arq.is_file():
            for pasta, exts in ext.items():
                if arq.suffix.lower() in [e.lower() for e in exts]:
                    dest = origem / pasta
                    dest.mkdir(exist_ok=True)
                    try:
                        arq.rename(dest / arq.name)
                        movidos += 1
                    except:
                        pass
                    break
    set_status(f"✔  {movidos} arquivos organizados.", "#4ade80")
    messagebox.showinfo("Sucesso", f"Organização concluída!\n{movidos} arquivos movidos.")


def acao_limpar():
    ext = carregar_configuracoes()
    try:
        dias = int(campo_dias.get().strip())
        if dias < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Erro", "Digite um número inteiro válido para os dias.")
        return
    d = selecionar_pasta("Selecione a pasta para LIMPAR")
    if not d:
        return
    set_status("Buscando arquivos antigos...", ACCENT)
    pasta = Path(d)
    limiar = time.time() - dias * 86400
    para_deletar = []
    for arq in pasta.rglob('*'):
        if arq.is_file() and not any(p in arq.parts for p in ext):
            try:
                if arq.stat().st_atime < limiar:
                    para_deletar.append(arq)
            except:
                pass
    if not para_deletar:
        set_status("Nenhum arquivo antigo encontrado.", MUTED)
        messagebox.showinfo("Aviso", "Nenhum arquivo antigo encontrado.")
        return
    if messagebox.askyesno("Confirmar", f"Deletar {len(para_deletar)} arquivo(s) antigos?"):
        apagados = sum(1 for a in para_deletar if _apagar(a))
        set_status(f"✔  {apagados} arquivos apagados.", "#4ade80")
        messagebox.showinfo("Sucesso", f"Limpeza concluída! {apagados} arquivos apagados.")
    else:
        set_status("Operação cancelada.", MUTED)


def calcular_hash(caminho):
    h = hashlib.md5()
    try:
        with open(caminho, "rb") as f:
            for bloco in iter(lambda: f.read(4096), b""):
                h.update(bloco)
        return h.hexdigest()
    except:
        return None


def acao_duplicados():
    d = selecionar_pasta("Selecione a pasta para buscar duplicados")
    if not d:
        return
    set_status("Calculando hashes...", ACCENT)
    vistos = {}
    duplicados = []
    for arq in Path(d).rglob('*'):
        if arq.is_file():
            h = calcular_hash(arq)
            if h:
                if h in vistos:
                    duplicados.append(arq)
                else:
                    vistos[h] = arq
    if not duplicados:
        set_status("Nenhum duplicado encontrado.", MUTED)
        messagebox.showinfo("Duplicados", "Nenhum arquivo duplicado foi encontrado!")
        return
    if messagebox.askyesno("Apagar Cópias?", f"{len(duplicados)} arquivo(s) idêntico(s) encontrado(s).\nApagar as cópias?"):
        apagados = sum(1 for a in duplicados if _apagar(a))
        set_status(f"✔  {apagados} duplicados removidos.", "#4ade80")
        messagebox.showinfo("Sucesso", f"{apagados} duplicados removidos.")
    else:
        set_status("Operação cancelada.", MUTED)


def acao_temporarios():
    if not messagebox.askyesno("Limpar Temporários", "Limpar arquivos temporários e logs do sistema?"):
        return
    caminho = os.environ.get("TEMP") or os.environ.get("TMP")
    if not caminho:
        messagebox.showerror("Erro", "Pasta temporária não encontrada.")
        return
    set_status("Limpando temporários...", ACCENT)
    removidos = erros = 0
    for item in Path(caminho).iterdir():
        try:
            if item.is_file() and (item.suffix.lower() in ['.tmp', '.log', '.bak'] or 'cache' in item.name.lower()):
                item.unlink()
                removidos += 1
            elif item.is_dir() and ('cache' in item.name.lower() or item.name.startswith('~')):
                import shutil
                shutil.rmtree(item)
                removidos += 1
        except (PermissionError, FileNotFoundError):
            erros += 1
        except:
            pass
    set_status(f"✔  {removidos} itens removidos ({erros} em uso).", "#4ade80")
    messagebox.showinfo("Resultado", f"Limpeza concluída!\n\n• Removidos: {removidos}\n• Em uso (ignorados): {erros}")


def acao_lixeira():
    if not messagebox.askyesno("Esvaziar Lixeira", "Esvaziar a lixeira do sistema?"):
        return
    try:
        import winshell
        winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
        set_status("✔  Lixeira esvaziada.", "#4ade80")
        messagebox.showinfo("Sucesso", "Lixeira esvaziada!")
    except ImportError:
        messagebox.showerror("Erro", "Instale: pip install winshell pypiwin32")
    except:
        set_status("Lixeira já estava vazia.", MUTED)
        messagebox.showinfo("Aviso", "A lixeira já está vazia ou o acesso foi negado.")


ACOES = [acao_organizar, acao_limpar, acao_duplicados, acao_temporarios, acao_lixeira]

# ── Interface ─────────────────────────────────────────────────────────────────
app = tk.Tk()
app.title("CleanPC Pro")
app.geometry("480x620")
app.resizable(False, False)
app.configure(bg=BG)

# Cabeçalho
header = tk.Frame(app, bg=BG)
header.pack(fill="x", padx=28, pady=(24, 4))
tk.Label(header, text="CleanPC Pro", font=("Segoe UI", 20, "bold"),
         bg=BG, fg=TEXT).pack(anchor="w")
tk.Label(header, text="Organize, limpe e libere espaço em disco",
         font=("Segoe UI", 10), bg=BG, fg=MUTED).pack(anchor="w")

tk.Frame(app, bg=BORDER, height=1).pack(fill="x", padx=28, pady=(12, 0))

# Campo de dias
frame_dias = tk.Frame(app, bg=BG)
frame_dias.pack(fill="x", padx=28, pady=(14, 2))
tk.Label(frame_dias, text="Dias sem acesso  →", font=("Segoe UI", 10),
         bg=BG, fg=MUTED).pack(side="left")
campo_dias = tk.Entry(frame_dias, width=5, font=("Segoe UI", 11, "bold"),
                      justify="center", bg=SURFACE, fg=TEXT,
                      insertbackground=TEXT, relief="flat",
                      highlightthickness=1, highlightbackground=BORDER,
                      highlightcolor=ACCENT)
campo_dias.insert(0, "30")
campo_dias.pack(side="left", padx=10, ipady=4)
tk.Label(frame_dias, text="(usado na opção 2)", font=("Segoe UI", 9),
         bg=BG, fg=MUTED).pack(side="left")

# Cards
frame_cards = tk.Frame(app, bg=BG)
frame_cards.pack(fill="both", padx=28, pady=(14, 0))

for i, (cor, kind, titulo, descricao) in enumerate(CARDS):
    card = tk.Frame(frame_cards, bg=SURFACE, cursor="hand2",
                    highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="x", pady=5)

    inner = tk.Frame(card, bg=SURFACE)
    inner.pack(fill="x", padx=14, pady=10)

    badge = tk.Frame(inner, bg=cor, width=38, height=38)
    badge.pack(side="left")
    badge.pack_propagate(False)
    icon = draw_icon(badge, kind, cor, size=38)
    icon.place(relx=.5, rely=.5, anchor="center")

    txt = tk.Frame(inner, bg=SURFACE)
    txt.pack(side="left", padx=12)
    tk.Label(txt, text=titulo, font=("Segoe UI", 11, "bold"),
             bg=SURFACE, fg=TEXT, anchor="w").pack(anchor="w")
    tk.Label(txt, text=descricao, font=("Segoe UI", 9),
             bg=SURFACE, fg=MUTED, anchor="w").pack(anchor="w")

    tk.Label(inner, text="›", font=("Segoe UI", 20), bg=SURFACE, fg=MUTED).pack(side="right")

    acao = ACOES[i]
    todos = [card, inner, badge, icon, txt] + list(inner.winfo_children()) + list(txt.winfo_children())
    for w in todos:
        w.bind("<Button-1>", lambda _, a=acao: a())
        w.bind("<Enter>", lambda _, c=card: c.config(highlightbackground=ACCENT))
        w.bind("<Leave>", lambda _, c=card: c.config(highlightbackground=BORDER))

# Rodapé
tk.Frame(app, bg=BORDER, height=1).pack(fill="x", padx=28, pady=(16, 0))

btn_cfg = tk.Button(app, text="⚙   Configurar extensões da organização",
                    font=("Segoe UI", 9), fg=MUTED, bg=BG,
                    activebackground=SURFACE, activeforeground=TEXT,
                    relief="flat", cursor="hand2", bd=0,
                    command=abrir_arquivo_config)
btn_cfg.pack(pady=(10, 4))
btn_cfg.bind("<Enter>", lambda _: btn_cfg.config(bg=SURFACE))
btn_cfg.bind("<Leave>", lambda _: btn_cfg.config(bg=BG))

lbl_status = tk.Label(app, text="Pronto.", font=("Segoe UI", 9), bg=BG, fg=MUTED)
lbl_status.pack(side="bottom", pady=(0, 10))

carregar_configuracoes()
app.mainloop()
