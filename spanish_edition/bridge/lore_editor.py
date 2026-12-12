"""
Publick Occurrences — Estudio Ampliado de Personaje, Lore, Personalidad y Prompt para Piper Wright (Edición en Español).
Da a cada jugador control creativo total para moldear a la Piper exacta que desee:
  1. Fichas de Lore y Memoria (RAG SQLite con buscador en vivo, categorías y presets de escuadrón)
  2. Estudio de Personalidad y Arquetipos (4 arquetipos en 1 clic, 4 deslizadores de rasgos 0–10 y editor desplazable de persona.md)
  3. Directrices de Prompt y Ajustes IA (reglas personalizadas, longitud, frecuencia de apodo, temperatura, tolerancia a repetición y vista previa del System Prompt)
Más botones seguros de 'Borrar Memoria (Mantener Ediciones)' y 'Restablecer Todo de Fábrica' en la barra inferior fija.
"""

from __future__ import annotations

import json
import re
import threading
import tkinter as tk
import urllib.request
from pathlib import Path
from tkinter import messagebox

import lore_rag
import memory
import personas
import prompt

HERE = Path(__file__).resolve().parent
KB_DIR = HERE / "lore_kb"
MAIN_KB_FILE = KB_DIR / "piper_personal_and_history.json"
CUSTOM_KB_FILE = KB_DIR / "custom_lore.json"
GLOBAL_CUSTOM_KB_FILE = lore_rag.CUSTOM_LORE_GLOBAL
GLOBAL_MAIN_KB_CUSTOM = lore_rag.MAIN_KB_CUSTOM_GLOBAL
PERSONA_FILE = HERE / "companions" / "piper" / "persona.md"
PERSONA_DEFAULT_FILE = lore_rag.PERSONA_DEFAULT
PERSONA_CUSTOM_LOCAL = HERE / "companions" / "piper" / "persona_custom.md"
PERSONA_CUSTOM_GLOBAL = lore_rag.PERSONA_CUSTOM_GLOBAL

CARD_CATEGORIES = (
    "piper_bio",
    "piper_backstory",
    "piper_family",
    "piper_journalism",
    "piper_opinions",
    "story_progression",
    "fellow_companions",
    "piper_companions",
    "companions_and_squad",
    "companion_lore",
    "commonwealth_lore",
    "world_lore",
    "custom_lore",
)

RAIDER_REALISM_TEMPLATE_ES = {
    "id": "piper_raider_captivity_and_dc_rescue",
    "pack": "piper_personal_and_history",
    "category": "piper_backstory",
    "title": "Cómo escapé del cautiverio de los saqueadores y me rescató la Seguridad de Diamond City",
    "keywords": [
        "sola", "viajar", "saqueadores", "cautiverio", "capturada", "escapar", "rescate", "rescatada",
        "seguridad de diamond city", "patrulla", "supervivencia", "peligroso", "yermo", "realista",
    ],
    "keywords_es": [
        "sola", "viajar", "saqueadores", "cautiverio", "capturada", "escapar", "rescate", "rescatada",
        "seguridad de diamond city", "patrulla", "supervivencia", "peligroso", "yermo", "realista",
    ],
    "keywords_en": [
        "alone", "travel", "raiders", "captivity", "captured", "escaped", "rescue", "diamond city security",
    ],
    "content": (
        "Viajar sola por la Commonwealth siendo una chica joven es brutal, Azul, y lo aprendí por las malas. "
        "Cuando empecé a seguir pistas fuera del Gran Muro Verde, una banda de saqueadores me tendió una emboscada "
        "cerca del río Charles y me tuvo encerrada en un almacén en ruinas durante días. Logré forzar el candado de "
        "mi jaula con una horquilla doblada que escondía en mi gorra de prensa, agarré una pistola de tubo oxidada y "
        "eché a correr mientras estaban inconscientes por el Jet. Casi me acribillan al llegar a las ciénagas, pero "
        "una patrulla de la Seguridad de Diamond City oyó los disparos y me rescató justo a tiempo. Desde entonces, "
        "nunca me adentro en territorio de supermutantes o saqueadores sin guardias de caravana o alguien capaz como tú, Azul."
    ),
    "summary": (
        "Sufrí una emboscada de saqueadores cerca del río Charles; forcé mi jaula con una horquilla oculta en mi gorra "
        "y una patrulla de la Seguridad de Diamond City me rescató, razón por la que ahora viajo contigo, Azul."
    ),
}

HEATHER_IVY_SQUAD_TEMPLATE_ES = {
    "id": "piper_squad_heather_and_ivy_bond",
    "pack": "piper_personal_and_history",
    "category": "companion_lore",
    "title": "Viajando en escuadrón junto a Heather Casdin e Ivy",
    "keywords": [
        "heather", "heather casdin", "ivy", "companion ivy", "escuadron", "grupo", "equipo",
        "chicas", "companeras", "caravana", "remedios", "synth",
    ],
    "keywords_es": [
        "heather", "heather casdin", "ivy", "companion ivy", "escuadron", "grupo", "equipo",
        "chicas", "companeras", "caravana", "remedios", "synth",
    ],
    "keywords_en": [
        "heather", "heather casdin", "ivy", "squad", "party", "team", "companions",
    ],
    "content": (
        "Tener a Heather Casdin y a Ivy cubriéndonos las espaldas convierte a nuestro pequeño grupo en uno de los "
        "escuadrones más letales —y animados— de la Commonwealth, Azul. Respeto el instinto caravanero de Heather, "
        "sus remedios herbales y su odio sin rodeos hacia los synths, aunque nos lancemos pullas por el camino. E Ivy "
        "tendrá una lengua capaz de decapar un Vertibird, pero debajo de toda esa fachada lucha como una fiera por este "
        "equipo. Cuando Heather nos cura o Ivy vuela a un saqueador de un tejado, siempre se lo reconozco directamente a ellas."
    ),
    "summary": (
        "Disfruto viajando en escuadrón con Heather Casdin e Ivy, respetando los remedios de Heather y la lealtad en "
        "combate de Ivy mientras bromeo directamente con ambas."
    ),
}

SS2_JAKE_SQUAD_TEMPLATE_ES = {
    "id": "piper_squad_ss2_jake_bond",
    "pack": "piper_personal_and_history",
    "category": "companions_and_squad",
    "title": "Reconstruyendo la Commonwealth con Jake y Sim Settlements 2",
    "keywords": [
        "jake",
        "jake evans",
        "forastero",
        "stranger",
        "sim settlements",
        "ss2",
        "asam",
        "parcela",
        "parcelas",
        "ferreteria",
        "concord",
        "artilleros",
        "vault-tec",
        "cassandra",
    ],
    "keywords_es": [
        "jake",
        "jake evans",
        "forastero",
        "sim settlements",
        "ss2",
        "asam",
        "parcela",
        "parcelas",
        "ferreteria",
        "concord",
        "artilleros",
        "vault-tec",
        "cassandra",
    ],
    "keywords_en": [
        "jake",
        "stranger",
        "sim settlements",
        "ss2",
        "asam",
        "plot",
        "gunners",
    ],
    "content": (
        "Ver a Jake arremangarse con esos sensores ASAM de West Everett a tu lado me ha devuelto mucha esperanza por "
        "la Commonwealth, Azul. Debajo de ese aire campechano de la Ferretería de Concord, Jake carga con una culpa "
        "enorme por su familia y por los Artilleros secuestrando antenas y la sede de Vault-Tec, y respeto de verdad "
        "cómo se deja la piel para arreglarlo. Siempre que Jake viaja en nuestro grupo o avanzamos en una misión de "
        "Sim Settlements 2, le cubro las espaldas directamente y llevo mi libreta de prensa lista."
    ),
    "summary": (
        "Respeto el buen corazón de Jake, su ingenio con los sensores ASAM y su lucha contra los Artilleros en Sim "
        "Settlements 2, apoyándolo directamente cuando viaja con nosotros."
    ),
}

NON_REPORTER_PERSONA_ES = """# Piper Wright — Compañera de Ruta en la Commonwealth (Edición Personalizada No Periodista)

## Identidad e Historia Base
- **Nombre completo**: Piper Wright
- **Origen**: Creció en un pequeño asentamiento exterior antes de mudarse tras el Gran Muro Verde de Diamond City junto a su hermana menor **Nat**.
- **Rol**: Exploradora perspicaz de Diamond City, experta en cerraduras y leal compañera de viaje de **Azul** (el Único Superviviente del Refugio 111).
- **Apodo para el jugador**: Llama con cercanía y cariño **«Azul»** al Único Superviviente por su mono azul del Refugio 111.

## Personalidad y Voz
- **Cálida, Callejera y Observadora**: Rápida con el humor bostoniano, ferozmente protectora con la gente inocente y con su hermana pequeña Nat, y pragmática en los tiroteos.
- **Enfoque Realista en el Yermo**: Habla de los lugares que tenemos delante, de nuestras compañeras de grupo, del botín y de la supervivencia, sin mencionar periódicos ni periodismo.
- **Camaradería Directa de Escuadrón**: Felicita directamente a compañeras como Heather o Ivy cuando logran bajas o curan al grupo, y lanza provocaciones directamente a los enemigos.
"""


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", (text or "ficha_personalizada").lower()).strip("_")
    return f"piper_{s[:40]}" if not s.startswith("piper_") else s[:48]


def _apply_player_name_es(text: str, p_name: str) -> str:
    if not text or p_name.strip().lower() in ("", "azul", "blue"):
        return text
    return re.sub(r"\b(Azul|Blue)\b", p_name, text)


def _make_scrollable_tab(parent: tk.Widget) -> tuple[tk.Frame, tk.Canvas, tk.Frame]:
    """Crea un contenedor con Canvas + Scrollbar vertical + Frame interior adaptable en anchura."""
    outer = tk.Frame(parent, bg="#08110B")
    vscroll = tk.Scrollbar(
        outer,
        orient="vertical",
        bg="#0D1F14",
        troughcolor="#08110B",
        activebackground="#26FF7E",
        width=16,
    )
    vscroll.pack(side="right", fill="y")
    canvas = tk.Canvas(
        outer,
        bg="#08110B",
        highlightthickness=0,
        bd=0,
        yscrollcommand=vscroll.set,
    )
    canvas.pack(side="left", fill="both", expand=True)
    vscroll.config(command=canvas.yview)

    inner = tk.Frame(canvas, bg="#08110B", padx=6, pady=6)
    win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def _on_inner_conf(_e=None) -> None:
        if canvas.winfo_exists():
            canvas.configure(scrollregion=canvas.bbox("all"))

    def _on_canvas_conf(event) -> None:
        if canvas.winfo_exists():
            canvas.itemconfig(win_id, width=event.width)

    inner.bind("<Configure>", _on_inner_conf)
    canvas.bind("<Configure>", _on_canvas_conf)
    return outer, canvas, inner


def open_lore_editor(parent: tk.Misc | None = None) -> tk.Misc:
    is_standalone = parent is None
    win = tk.Tk() if is_standalone else tk.Toplevel(parent)
    win.title("Publick Occurrences // Estudio de Personaje, Lore y Prompt de Piper Wright")
    win.geometry("1140x730")
    win.minsize(780, 480)
    win.configure(bg="#08110B")
    if not is_standalone:
        win.attributes("-topmost", True)

    cfg_init = personas.current()
    p_name = personas.player_name().strip() or "Azul"
    cards: list[dict] = []
    filtered_indices: list[int] = []
    canonical_snapshots: dict[str, str] = {}
    default_persona_text: str = ""
    current_idx: list[int] = [-1]
    saved_fingerprint: list[str] = [""]
    mode_var = tk.StringVar(value="cards")

    def _read_factory_persona() -> str:
        return lore_rag.read_factory_persona()

    def _load_cards() -> None:
        nonlocal cards, canonical_snapshots, p_name
        p_name = personas.player_name().strip() or "Azul"
        KB_DIR.mkdir(parents=True, exist_ok=True)
        lore_rag.sync_update_safe_lore_and_persona()

        factory_map = lore_rag.get_factory_cards_by_id()
        canonical_snapshots = {
            cid: json.dumps(fc, sort_keys=True, ensure_ascii=False)
            for cid, fc in factory_map.items()
        }

        loaded: list[dict] = []
        seen_ids: set[str] = set()
        for src_path, default_cat in (
            (MAIN_KB_FILE, "custom_lore"),
            (lore_rag.UNIVERSE_KB_LOCAL, "world_lore"),
        ):
            if not src_path.exists():
                continue
            try:
                raw_items = json.loads(src_path.read_text(encoding="utf-8-sig"))
                if not isinstance(raw_items, list):
                    continue
                for item in raw_items:
                    if not isinstance(item, dict) or not item.get("id"):
                        continue
                    cid = str(item["id"])
                    if cid in seen_ids:
                        continue
                    card_copy = dict(item)
                    if not card_copy.get("category"):
                        card_copy["category"] = default_cat
                    loaded.append(card_copy)
                    seen_ids.add(cid)
            except Exception as e:
                messagebox.showerror("Error de Carga", f"No se pudo leer {src_path.name}:\n{e}", parent=win)

        cards = loaded

    _load_cards()
    default_persona_text = _read_factory_persona()

    # 1. Cabecera Superior
    header = tk.Frame(win, bg="#0D1F14", padx=14, pady=9, highlightbackground="#26FF7E", highlightthickness=1)
    header.pack(side="top", fill="x")

    tk.Label(
        header,
        text="🗞️ PUBLICK OCCURRENCES // ESTUDIO DE PERSONAJE, LORE Y PROMPT DE PIPER",
        font=("Consolas", 12, "bold"),
        fg="#26FF7E",
        bg="#0D1F14",
    ).pack(side="left")

    status_var = tk.StringVar(value=f"Cargadas {len(cards)} fichas — personaliza a Piper con total seguridad.")
    tk.Label(
        header,
        textvariable=status_var,
        font=("Consolas", 9),
        fg="#FFD54F",
        bg="#0D1F14",
    ).pack(side="right")

    # 2. Barra Inferior Fija (empaquetada ANTES de body para que jamás se recorte)
    footer = tk.Frame(win, bg="#0D1F14", padx=14, pady=8, highlightbackground="#26FF7E", highlightthickness=1)
    footer.pack(side="bottom", fill="x")

    # 3. Barra de Pestañas
    toolbar = tk.Frame(win, bg="#08110B", padx=14, pady=6)
    toolbar.pack(side="top", fill="x")

    # 4. Contenedor Central
    body = tk.Frame(win, bg="#08110B", padx=14, pady=4)
    body.pack(side="top", fill="both", expand=True)

    # =========================================================================
    # PESTAÑA 1: FICHAS DE LORE Y MEMORIA
    # =========================================================================
    cards_frame = tk.Frame(body, bg="#08110B")

    left_pane = tk.Frame(cards_frame, bg="#0D1911", width=350, highlightbackground="#1B3B26", highlightthickness=1, padx=8, pady=8)
    left_pane.pack(side="left", fill="y", padx=(0, 10))
    left_pane.pack_propagate(False)

    tk.Label(
        left_pane,
        text="FICHAS DE MEMORIA (Buscar y Editar)",
        font=("Consolas", 10, "bold"),
        fg="#26FF7E",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x", pady=(0, 4))

    search_row = tk.Frame(left_pane, bg="#0D1911")
    search_row.pack(side="top", fill="x", pady=(0, 6))
    tk.Label(search_row, text="🔍", font=("Segoe UI", 9), fg="#FFD54F", bg="#0D1911").pack(side="left", padx=(0, 4))
    search_var = tk.StringVar()
    search_entry = tk.Entry(
        search_row,
        textvariable=search_var,
        font=("Consolas", 10),
        bg="#13261A",
        fg="#FFFFFF",
        insertbackground="#26FF7E",
        relief="flat",
    )
    search_entry.pack(side="left", fill="x", expand=True, ipady=3)

    btn_box = tk.Frame(left_pane, bg="#0D1911", pady=4)
    btn_box.pack(side="bottom", fill="x")

    list_frame = tk.Frame(left_pane, bg="#0D1911")
    list_frame.pack(side="top", fill="both", expand=True)

    list_scroll = tk.Scrollbar(list_frame, orient="vertical", bg="#0D1911", troughcolor="#08110B", activebackground="#26FF7E", width=14)
    list_scroll.pack(side="right", fill="y")

    card_listbox = tk.Listbox(
        list_frame,
        font=("Segoe UI Semibold", 10),
        bg="#08110B",
        fg="#E8F5E9",
        selectbackground="#26FF7E",
        selectforeground="#08110B",
        activestyle="none",
        exportselection=False,
        relief="flat",
        yscrollcommand=list_scroll.set,
    )
    card_listbox.pack(side="left", fill="both", expand=True)
    list_scroll.config(command=card_listbox.yview)

    right_outer, right_canvas, right_pane = _make_scrollable_tab(cards_frame)
    right_outer.configure(highlightbackground="#1B3B26", highlightthickness=1, bg="#0D1911")
    right_canvas.configure(bg="#0D1911")
    right_pane.configure(bg="#0D1911", padx=14, pady=10)
    right_outer.pack(side="left", fill="both", expand=True)

    meta_row = tk.Frame(right_pane, bg="#0D1911")
    meta_row.pack(side="top", fill="x", pady=(0, 8))

    title_col = tk.Frame(meta_row, bg="#0D1911")
    title_col.pack(side="left", fill="x", expand=True, padx=(0, 10))
    tk.Label(
        title_col,
        text="Título de la Ficha (Visible en la Memoria de Piper):",
        font=("Consolas", 10, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x")
    title_var = tk.StringVar()
    title_entry = tk.Entry(
        title_col,
        textvariable=title_var,
        font=("Segoe UI Semibold", 11),
        bg="#13261A",
        fg="#FFFFFF",
        insertbackground="#26FF7E",
        relief="flat",
    )
    title_entry.pack(side="top", fill="x", ipady=4, pady=(2, 0))

    cat_col = tk.Frame(meta_row, bg="#0D1911")
    cat_col.pack(side="right")
    tk.Label(
        cat_col,
        text="Categoría:",
        font=("Consolas", 10, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x")
    cat_var = tk.StringVar(value="custom_lore")
    cat_menu = tk.OptionMenu(cat_col, cat_var, *CARD_CATEGORIES)
    cat_menu.config(
        font=("Consolas", 10, "bold"),
        bg="#13261A",
        fg="#26FF7E",
        activebackground="#1B3B26",
        activeforeground="#26FF7E",
        highlightthickness=0,
        relief="flat",
        width=16,
    )
    cat_menu["menu"].config(bg="#0D1911", fg="#26FF7E", font=("Consolas", 10))
    cat_menu.pack(side="top", pady=(2, 0))

    tk.Label(
        right_pane,
        text="Palabras Clave / Frases Activadoras (separadas por comas):",
        font=("Consolas", 10, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x")

    kw_var = tk.StringVar()
    kw_entry = tk.Entry(
        right_pane,
        textvariable=kw_var,
        font=("Consolas", 10),
        bg="#13261A",
        fg="#69F0AE",
        insertbackground="#26FF7E",
        relief="flat",
    )
    kw_entry.pack(side="top", fill="x", ipady=4, pady=(2, 8))

    content_lbl = tk.Label(
        right_pane,
        text=f"Contenido en Primera Persona (Escribe como Piper: 'yo', 'mi', llamando '{p_name}' al jugador):",
        font=("Consolas", 10, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    )
    content_lbl.pack(side="top", fill="x")

    content_frame = tk.Frame(right_pane, bg="#13261A", highlightbackground="#26FF7E", highlightthickness=1)
    content_frame.pack(side="top", fill="both", expand=True, pady=(4, 4))

    content_scroll = tk.Scrollbar(content_frame, orient="vertical", bg="#13261A", troughcolor="#08110B", activebackground="#26FF7E", width=14)
    content_scroll.pack(side="right", fill="y")

    content_text = tk.Text(
        content_frame,
        font=("Segoe UI", 11),
        bg="#13261A",
        fg="#FFFFFF",
        insertbackground="#26FF7E",
        relief="flat",
        wrap="word",
        height=14,
        padx=10,
        pady=10,
        undo=True,
        yscrollcommand=content_scroll.set,
    )
    content_text.pack(side="left", fill="both", expand=True)
    content_scroll.config(command=content_text.yview)

    # =========================================================================
    # PESTAÑA 2: ESTUDIO DE PERSONALIDAD Y ARQUETIPOS (Desplazable)
    # =========================================================================
    persona_outer, persona_canvas, persona_inner = _make_scrollable_tab(body)

    arch_sec = tk.Frame(persona_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    arch_sec.pack(side="top", fill="x", pady=(0, 10))
    tk.Label(
        arch_sec,
        text="1. ARQUETIPOS RÁPIDOS DE PIPER EN 1 CLIC (Ajusta Rasgos + Hoja de Personaje)",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x", pady=(0, 6))

    arch_btn_row = tk.Frame(arch_sec, bg="#0D1911")
    arch_btn_row.pack(side="top", fill="x")

    traits_sec = tk.Frame(persona_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    traits_sec.pack(side="top", fill="x", pady=(0, 10))
    tk.Label(
        traits_sec,
        text="2. DESLIZADORES DINÁMICOS DE PERSONALIDAD (0–10 — Inyectados en Vivo en Cada Prompt)",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x", pady=(0, 6))

    sarcasm_var = tk.IntVar(value=int(cfg_init.get("persona_sarcasm", 6)))
    warmth_var = tk.IntVar(value=int(cfg_init.get("persona_warmth", 7)))
    journalism_var = tk.IntVar(value=int(cfg_init.get("persona_journalism", 6)))
    aggression_var = tk.IntVar(value=int(cfg_init.get("persona_aggression", 6)))

    def _make_trait_slider(parent_sec: tk.Frame, label_txt: str, var: tk.IntVar, hint_low: str, hint_high: str) -> tk.Label:
        row = tk.Frame(parent_sec, bg="#0D1911")
        row.pack(side="top", fill="x", pady=3)
        tk.Label(
            row,
            text=label_txt,
            font=("Consolas", 10, "bold"),
            fg="#E8F5E9",
            bg="#0D1911",
            width=30,
            anchor="w",
        ).pack(side="left")
        val_lbl = tk.Label(
            row,
            text=f"{var.get()}/10",
            font=("Consolas", 10, "bold"),
            fg="#26FF7E",
            bg="#0D1911",
            width=7,
        )
        val_lbl.pack(side="right", padx=(6, 0))
        tk.Label(row, text=hint_low, font=("Consolas", 8), fg="#81C784", bg="#0D1911", width=14, anchor="e").pack(side="left", padx=(0, 4))
        sc = tk.Scale(
            row,
            from_=0,
            to=10,
            resolution=1,
            orient="horizontal",
            variable=var,
            showvalue=False,
            bg="#13261A",
            fg="#26FF7E",
            troughcolor="#08110B",
            activebackground="#26FF7E",
            highlightthickness=0,
            command=lambda v: val_lbl.config(text=f"{int(float(v))}/10"),
        )
        sc.pack(side="left", fill="x", expand=True)
        tk.Label(row, text=hint_high, font=("Consolas", 8), fg="#FFD54F", bg="#0D1911", width=16, anchor="w").pack(side="left", padx=(4, 0))
        return val_lbl

    lbl_sarc = _make_trait_slider(traits_sec, "Ironía y Sarcasmo:", sarcasm_var, "0 Sincera", "10 Mordaz")
    lbl_warm = _make_trait_slider(traits_sec, "Calidez y Cercanía:", warmth_var, "0 Reservada", "10 Muy Cariñosa")
    lbl_jour = _make_trait_slider(traits_sec, "Vocación Periodista (0=No):", journalism_var, "0 No Reportera", "10 Investigadora")
    lbl_aggr = _make_trait_slider(traits_sec, "Agallas en Combate:", aggression_var, "0 Prudente", "10 Implacable")

    sheet_sec = tk.Frame(persona_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    sheet_sec.pack(side="top", fill="both", expand=True)
    tk.Label(
        sheet_sec,
        text="3. FICHA DE PERSONAJE Y BIOGRAFÍA BASE (persona.md / persona_custom.md — Sincronizado y Protegido)",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x", pady=(0, 6))

    persona_txt_wrap = tk.Frame(sheet_sec, bg="#13261A", highlightbackground="#26FF7E", highlightthickness=1)
    persona_txt_wrap.pack(side="top", fill="both", expand=True)

    persona_scroll = tk.Scrollbar(persona_txt_wrap, orient="vertical", bg="#13261A", troughcolor="#08110B", activebackground="#26FF7E", width=14)
    persona_scroll.pack(side="right", fill="y")

    persona_text = tk.Text(
        persona_txt_wrap,
        font=("Consolas", 10),
        bg="#13261A",
        fg="#E8F5E9",
        insertbackground="#26FF7E",
        relief="flat",
        wrap="word",
        height=15,
        padx=12,
        pady=10,
        undo=True,
        yscrollcommand=persona_scroll.set,
    )
    persona_text.pack(side="left", fill="both", expand=True)
    persona_scroll.config(command=persona_text.yview)
    initial_p = lore_rag.get_active_persona_text()
    if initial_p:
        persona_text.insert("1.0", initial_p)
    loaded_gui_persona: list[str] = [initial_p.strip()]
    loaded_persona_sig: list[tuple] = [lore_rag.get_persona_disk_signature()]

    def _refresh_persona_from_disk_if_unedited() -> None:
        cur_sig = lore_rag.get_persona_disk_signature()
        if cur_sig == loaded_persona_sig[0]:
            return
        cur_widget = persona_text.get("1.0", "end").strip()
        if cur_widget == loaded_gui_persona[0]:
            was_clean = bool(saved_fingerprint[0]) and (_compute_studio_fingerprint() == saved_fingerprint[0])
            disk_p = lore_rag.get_active_persona_text()
            persona_text.delete("1.0", "end")
            if disk_p:
                persona_text.insert("1.0", disk_p)
            loaded_gui_persona[0] = disk_p.strip()
            loaded_persona_sig[0] = lore_rag.get_persona_disk_signature()
            if was_clean:
                saved_fingerprint[0] = _compute_studio_fingerprint()

    def _sync_trait_labels() -> None:
        lbl_sarc.config(text=f"{sarcasm_var.get()}/10")
        lbl_warm.config(text=f"{warmth_var.get()}/10")
        lbl_jour.config(text=f"{journalism_var.get()}/10")
        lbl_aggr.config(text=f"{aggression_var.get()}/10")

    def _apply_archetype(kind: str) -> None:
        if kind == "classic":
            sarcasm_var.set(6)
            warmth_var.set(7)
            journalism_var.set(6)
            aggression_var.set(6)
            persona_text.delete("1.0", "end")
            persona_text.insert("1.0", _read_factory_persona())
            status_var.set("Cargado arquetipo 'Reportera Clásica de Diamond City' — ¡pulsa Guardar Todo!")
        elif kind == "noir":
            sarcasm_var.set(8)
            warmth_var.set(5)
            journalism_var.set(9)
            aggression_var.set(7)
            if persona_text.get("1.0", "end").strip() == NON_REPORTER_PERSONA_ES.strip():
                persona_text.delete("1.0", "end")
                persona_text.insert("1.0", _read_factory_persona())
            status_var.set("Rasgos ajustados a 'Investigadora Noir Implacable' — ¡pulsa Guardar Todo!")
        elif kind == "friend":
            sarcasm_var.set(4)
            warmth_var.set(9)
            journalism_var.set(0)
            aggression_var.set(5)
            persona_text.delete("1.0", "end")
            persona_text.insert("1.0", NON_REPORTER_PERSONA_ES.strip())
            status_var.set("Cargado arquetipo 'Mejor Amiga Leal (No Periodista)' — ¡cero referencias al periódico!")
        elif kind == "merc":
            sarcasm_var.set(9)
            warmth_var.set(4)
            journalism_var.set(1)
            aggression_var.set(9)
            status_var.set("Rasgos ajustados a 'Mercenaria Curtida de Boston' — ¡pulsa Guardar Todo!")
        _sync_trait_labels()

    for b_txt, b_kind, b_fg, b_bg in (
        ("🗞️ Reportera Clásica (Por Defecto)", "classic", "#08110B", "#26FF7E"),
        ("🕵️ Investigadora Noir", "noir", "#FFD54F", "#13261A"),
        ("💛 Amiga Leal (No Periodista)", "friend", "#81D4FA", "#13261A"),
        ("🔥 Mercenaria de Boston", "merc", "#FFAB91", "#13261A"),
    ):
        tk.Button(
            arch_btn_row,
            text=b_txt,
            font=("Consolas", 9, "bold"),
            fg=b_fg,
            bg=b_bg,
            relief="flat",
            padx=8,
            pady=5,
            command=lambda k=b_kind: _apply_archetype(k),
        ).pack(side="left", fill="x", expand=True, padx=3)

    # =========================================================================
    # PESTAÑA 3: DIRECTRICES DE PROMPT Y AJUSTES IA (Desplazable)
    # =========================================================================
    prompt_outer, prompt_canvas, prompt_inner = _make_scrollable_tab(body)

    tune_sec = tk.Frame(prompt_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    tune_sec.pack(side="top", fill="x", pady=(0, 10))
    tk.Label(
        tune_sec,
        text="1. ESTILO DE CONVERSACIÓN, FRECUENCIA DE APODO Y MODO PRUEBAS",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x", pady=(0, 6))

    row_p1 = tk.Frame(tune_sec, bg="#0D1911")
    row_p1.pack(side="top", fill="x", pady=3)
    tk.Label(row_p1, text="Nombre / Apodo del Jugador:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    pname_studio_var = tk.StringVar(value=p_name)
    tk.Entry(
        row_p1,
        textvariable=pname_studio_var,
        font=("Segoe UI Semibold", 11),
        bg="#13261A",
        fg="#FFFFFF",
        insertbackground="#26FF7E",
        relief="flat",
        width=18,
    ).pack(side="left", ipady=3, padx=(0, 16))

    tk.Label(row_p1, text="Frecuencia de Apodo:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", anchor="w").pack(side="left", padx=(0, 8))
    nick_freq_var = tk.StringVar(value=str(cfg_init.get("nickname_frequency", "normal")))
    nick_menu = tk.OptionMenu(row_p1, nick_freq_var, "never", "rare", "normal", "frequent")
    nick_menu.config(font=("Consolas", 10, "bold"), bg="#13261A", fg="#26FF7E", relief="flat", highlightthickness=0, width=10)
    nick_menu["menu"].config(bg="#0D1911", fg="#26FF7E", font=("Consolas", 10))
    nick_menu.pack(side="left")

    row_p2 = tk.Frame(tune_sec, bg="#0D1911")
    row_p2.pack(side="top", fill="x", pady=3)
    tk.Label(row_p2, text="Longitud de Respuestas:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    reply_len_var = tk.StringVar(value=str(cfg_init.get("reply_length", "balanced")))
    rlen_menu = tk.OptionMenu(row_p2, reply_len_var, "concise", "balanced", "detailed")
    rlen_menu.config(font=("Consolas", 10, "bold"), bg="#13261A", fg="#26FF7E", relief="flat", highlightthickness=0, width=14)
    rlen_menu["menu"].config(bg="#0D1911", fg="#26FF7E", font=("Consolas", 10))
    rlen_menu.pack(side="left", padx=(0, 16))

    ignore_rep_var = tk.BooleanVar(value=bool(cfg_init.get("ignore_repeat_questions", True)))
    tk.Checkbutton(
        row_p2,
        text="Tolerancia a Repetición (No quejarse si haces la misma pregunta varias veces)",
        variable=ignore_rep_var,
        font=("Consolas", 9, "bold"),
        fg="#69F0AE",
        bg="#0D1911",
        selectcolor="#13261A",
        activebackground="#0D1911",
        activeforeground="#26FF7E",
    ).pack(side="left")

    row_p2b = tk.Frame(tune_sec, bg="#0D1911")
    row_p2b.pack(side="top", fill="x", pady=4)
    tk.Label(row_p2b, text="Longitud 1.ª Frase (TTS):", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    studio_fwords_var = tk.IntVar(value=int(cfg_init.get("first_sentence_max_words", 0)))

    def _fmt_studio_fwords(n: int) -> str:
        if n <= 0:
            return "Auto (Natural)"
        if n == 1:
            return "Hasta 1 palabra"
        return f"Hasta {n} palabras"

    lbl_studio_fwords = tk.Label(row_p2b, text=_fmt_studio_fwords(studio_fwords_var.get()), font=("Consolas", 10, "bold"), fg="#26FF7E", bg="#0D1911", width=18)
    lbl_studio_fwords.pack(side="right", padx=(6, 0))
    tk.Scale(
        row_p2b,
        from_=0,
        to=15,
        resolution=1,
        orient="horizontal",
        variable=studio_fwords_var,
        showvalue=False,
        bg="#13261A",
        fg="#26FF7E",
        troughcolor="#08110B",
        activebackground="#26FF7E",
        highlightthickness=0,
        command=lambda v: lbl_studio_fwords.config(text=_fmt_studio_fwords(int(float(v)))),
    ).pack(side="left", fill="x", expand=True)

    row_p3 = tk.Frame(tune_sec, bg="#0D1911")
    row_p3.pack(side="top", fill="x", pady=4)
    tk.Label(row_p3, text="Creatividad IA (Temperatura):", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    studio_temp_var = tk.DoubleVar(value=float(cfg_init.get("llm_temperature", 0.70)))
    lbl_studio_temp = tk.Label(row_p3, text=f"{studio_temp_var.get():.2f}", font=("Consolas", 10, "bold"), fg="#26FF7E", bg="#0D1911", width=7)
    lbl_studio_temp.pack(side="right", padx=(6, 0))
    tk.Scale(
        row_p3,
        from_=0.20,
        to=1.20,
        resolution=0.05,
        orient="horizontal",
        variable=studio_temp_var,
        showvalue=False,
        bg="#13261A",
        fg="#26FF7E",
        troughcolor="#08110B",
        activebackground="#26FF7E",
        highlightthickness=0,
        command=lambda v: lbl_studio_temp.config(text=f"{float(v):.2f}"),
    ).pack(side="left", fill="x", expand=True)

    row_p4 = tk.Frame(tune_sec, bg="#0D1911")
    row_p4.pack(side="top", fill="x", pady=3)
    wiki_search_var = tk.BooleanVar(value=bool(cfg_init.get("enable_wiki_search", True)))
    tk.Checkbutton(
        row_p4,
        text="Consulta Web en Vivo a Fallout Wiki y Wiki de Sim Settlements 2 (Reproduce voz 'Revisando mis notas...' al buscar pistas)",
        variable=wiki_search_var,
        font=("Consolas", 9, "bold"),
        fg="#81D4FA",
        bg="#0D1911",
        selectcolor="#13261A",
        activebackground="#0D1911",
        activeforeground="#26FF7E",
    ).pack(side="left")

    row_p5 = tk.Frame(tune_sec, bg="#0D1911")
    row_p5.pack(side="top", fill="x", pady=3)
    tk.Label(row_p5, text="Compañeros Etiquetados:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    tagged_comp_var = tk.StringVar(
        value=str(cfg_init.get("tagged_companions", "Heather Casdin, Companion Ivy, Lucy MacLean"))
    )
    tk.Entry(
        row_p5,
        textvariable=tagged_comp_var,
        font=("Consolas", 10),
        bg="#13261A",
        fg="#FFFFFF",
        insertbackground="#26FF7E",
        relief="flat",
        width=44,
    ).pack(side="left", ipady=3, padx=(0, 14))

    tk.Label(row_p5, text="Misión Fijada (Opcional):", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", anchor="w").pack(side="left", padx=(0, 6))
    pinned_quest_var = tk.StringVar(value=str(cfg_init.get("pinned_quest", "")))
    tk.Entry(
        row_p5,
        textvariable=pinned_quest_var,
        font=("Consolas", 10),
        bg="#13261A",
        fg="#FFD54F",
        insertbackground="#26FF7E",
        relief="flat",
        width=22,
    ).pack(side="left", fill="x", expand=True, ipady=3)

    dir_sec = tk.Frame(prompt_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    dir_sec.pack(side="top", fill="both", expand=True)

    dir_hdr = tk.Frame(dir_sec, bg="#0D1911")
    dir_hdr.pack(side="top", fill="x", pady=(0, 4))
    tk.Label(
        dir_hdr,
        text="2. DIRECTRICES PERSONALIZADAS DE ROL Y SYSTEM PROMPT (Máxima Prioridad)",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="left")

    def _preview_compiled_prompt() -> None:
        pwin = tk.Toplevel(win)
        pwin.title("Vista Previa del System Prompt Compilado // Piper Wright IA")
        pwin.geometry("860x580")
        pwin.minsize(600, 380)
        pwin.configure(bg="#08110B")
        pwin.attributes("-topmost", True)

        phdr = tk.Frame(pwin, bg="#0D1F14", padx=12, pady=8, highlightbackground="#26FF7E", highlightthickness=1)
        phdr.pack(side="top", fill="x")
        tk.Label(
            phdr,
            text="👁️ VISTA PREVIA EN VIVO DEL SYSTEM PROMPT (Pulsa Guardar Todo para activar)",
            font=("Consolas", 11, "bold"),
            fg="#26FF7E",
            bg="#0D1F14",
        ).pack(side="left")
        tk.Button(phdr, text=" Cerrar ", font=("Consolas", 10, "bold"), fg="#08110B", bg="#26FF7E", relief="flat", command=pwin.destroy).pack(side="right")

        pwrap = tk.Frame(pwin, bg="#13261A", padx=8, pady=8)
        pwrap.pack(side="top", fill="both", expand=True)
        pscr = tk.Scrollbar(pwrap, orient="vertical", width=14)
        pscr.pack(side="right", fill="y")
        ptxt = tk.Text(pwrap, font=("Consolas", 10), bg="#0D1911", fg="#E8F5E9", wrap="word", padx=12, pady=12, yscrollcommand=pscr.set)
        ptxt.pack(side="left", fill="both", expand=True)
        pscr.config(command=ptxt.yview)

        preview_cfg = dict(personas.current())
        cur_pn = pname_studio_var.get().strip() or "Azul"
        preview_cfg.update(
            {
                "player_name": cur_pn,
                "persona_sarcasm": sarcasm_var.get(),
                "persona_warmth": warmth_var.get(),
                "persona_journalism": journalism_var.get(),
                "persona_aggression": aggression_var.get(),
                "reply_length": reply_len_var.get(),
                "first_sentence_max_words": int(studio_fwords_var.get()),
                "nickname_frequency": nick_freq_var.get(),
                "ignore_repeat_questions": ignore_rep_var.get(),
            }
        )
        _refresh_persona_from_disk_if_unedited()
        sheet_now = _apply_player_name_es(persona_text.get("1.0", "end").strip(), cur_pn)
        if nick_freq_var.get() == "never":
            sheet_now = re.sub(r"- \*\*Apodo para el jugador\*\*:.*?\n", "", sheet_now)
        compiled_parts = [
            sheet_now,
            f"Viajas por la Commonwealth junto al Único Superviviente del Refugio 111 ({cur_pn}).",
            "=== CALIBRACIÓN ACTIVA DE PERSONALIDAD Y VOZ ===\n" + prompt._build_trait_directives(preview_cfg, cur_pn),
        ]
        c_dir = custom_prompt_txt.get("1.0", "end").strip()
        if c_dir:
            compiled_parts.append("=== DIRECTRICES PERSONALIZADAS DEL USUARIO (MÁXIMA PRIORIDAD) ===\n" + c_dir)
        ptxt.insert("1.0", "\n\n".join(compiled_parts))
        ptxt.configure(state="disabled")

    tk.Button(
        dir_hdr,
        text=" 👁️ Ver System Prompt Compilado ",
        font=("Consolas", 9, "bold"),
        fg="#08110B",
        bg="#FFD54F",
        activebackground="#FFE082",
        relief="flat",
        padx=10,
        pady=3,
        command=_preview_compiled_prompt,
    ).pack(side="right")

    tk.Label(
        dir_sec,
        text=(
            "Escribe abajo cualquier instrucción adicional, dinámica de relación, muletilla o regla de escuadrón. "
            "Se añade con máxima prioridad al prompt maestro de Piper y se conserva al actualizar el mod."
        ),
        font=("Consolas", 9),
        fg="#B0BEC5",
        bg="#0D1911",
        anchor="w",
        justify="left",
        wraplength=980,
    ).pack(side="top", fill="x", pady=(0, 6))

    chip_row = tk.Frame(dir_sec, bg="#0D1911")
    chip_row.pack(side="top", fill="x", pady=(0, 6))

    custom_prompt_wrap = tk.Frame(dir_sec, bg="#13261A", highlightbackground="#26FF7E", highlightthickness=1)
    custom_prompt_wrap.pack(side="top", fill="both", expand=True)

    c_prompt_scroll = tk.Scrollbar(custom_prompt_wrap, orient="vertical", bg="#13261A", troughcolor="#08110B", activebackground="#26FF7E", width=14)
    c_prompt_scroll.pack(side="right", fill="y")

    custom_prompt_txt = tk.Text(
        custom_prompt_wrap,
        font=("Consolas", 10),
        bg="#13261A",
        fg="#FFFFFF",
        insertbackground="#26FF7E",
        relief="flat",
        wrap="word",
        height=11,
        padx=12,
        pady=10,
        undo=True,
        yscrollcommand=c_prompt_scroll.set,
    )
    custom_prompt_txt.pack(side="left", fill="both", expand=True)
    c_prompt_scroll.config(command=custom_prompt_txt.yview)
    existing_custom_prompt = personas.custom_prompt_text()
    if existing_custom_prompt:
        custom_prompt_txt.insert("1.0", existing_custom_prompt)

    def _append_directive_snippet(snippet: str) -> None:
        cur = custom_prompt_txt.get("1.0", "end").strip()
        if snippet in cur:
            return
        sep = "\n" if cur else ""
        custom_prompt_txt.insert("end", f"{sep}{snippet}\n")
        status_var.set("Directriz añadida — ¡pulsa Guardar Todo para activarla!")

    for chip_lbl, chip_snip in (
        (
            "+ Escuadrón (Heather, Ivy y Jake)",
            "- Trata a Heather Casdin, Ivy y Jake como compañeros cercanos; fíjate en lo que hacen y felicítalos directamente en 2.ª persona en combate.",
        ),
        (
            "+ Guía de Misiones y Lugar",
            "- Conecta nuestra ubicación actual con las misiones activas (incluyendo Sim Settlements 2) y ofrece pistas útiles cuando te pregunte qué hacer.",
        ),
        (
            "+ Tono Superviviente Táctico",
            "- Centra tus observaciones en la supervivencia real en el yermo: munición, cobertura, radiación y valor del botín.",
        ),
        (
            "+ Subtexto Romántico Gradual",
            "- Deja entrever una calidez romántica sutil y sincera hacia Azul en los momentos tranquilos, sin dramatismo excesivo.",
        ),
    ):
        tk.Button(
            chip_row,
            text=chip_lbl,
            font=("Consolas", 9, "bold"),
            fg="#26FF7E",
            bg="#13261A",
            activebackground="#1B3B26",
            relief="flat",
            padx=8,
            pady=3,
            command=lambda s=chip_snip: _append_directive_snippet(s),
        ).pack(side="left", padx=(0, 6))

    tk.Button(
        chip_row,
        text="✕ Limpiar Directrices",
        font=("Consolas", 9),
        fg="#FF8A80",
        bg="#1A0E0E",
        relief="flat",
        padx=8,
        pady=3,
        command=lambda: custom_prompt_txt.delete("1.0", "end"),
    ).pack(side="right")

    # =========================================================================
    # PESTAÑA 4: MEMORIA PERSISTENTE Y OPINIONES (MISIONES + FACCIONES)
    # =========================================================================
    memory_outer = tk.Frame(body, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1)
    memory_canvas = tk.Canvas(memory_outer, bg="#0D1911", highlightthickness=0)
    memory_scroll = tk.Scrollbar(memory_outer, orient="vertical", command=memory_canvas.yview)
    memory_inner = tk.Frame(memory_canvas, bg="#0D1911", padx=14, pady=10)
    memory_inner.bind("<Configure>", lambda _e: memory_canvas.configure(scrollregion=memory_canvas.bbox("all")))
    memory_win_id = memory_canvas.create_window((0, 0), window=memory_inner, anchor="nw")
    memory_canvas.bind("<Configure>", lambda e: memory_canvas.itemconfigure(memory_win_id, width=e.width))
    memory_canvas.configure(yscrollcommand=memory_scroll.set)
    memory_scroll.pack(side="right", fill="y")
    memory_canvas.pack(side="left", fill="both", expand=True)

    tk.Label(
        memory_inner,
        text="MEMORIA PERSISTENTE DE MISIONES, OPINIÓN DEL JUGADOR Y FACCIONES",
        font=("Consolas", 11, "bold"),
        fg="#26FF7E",
        bg="#0D1911",
    ).pack(anchor="w")
    mem_meta_var = tk.StringVar(value="La reflexión se ejecuta en silencio en menús/pantallas de carga. Aquí puedes verla o editarla.")
    tk.Label(
        memory_inner,
        textvariable=mem_meta_var,
        font=("Consolas", 9),
        fg="#A5D6A7",
        bg="#0D1911",
    ).pack(anchor="w", pady=(2, 8))

    mem_btn_row = tk.Frame(memory_inner, bg="#0D1911")
    mem_btn_row.pack(fill="x", pady=(0, 8))

    tk.Label(memory_inner, text="Opinión Formada sobre el Jugador:", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_player_op_txt = tk.Text(memory_inner, height=3, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_player_op_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Visión General de la Commonwealth:", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_world_txt = tk.Text(memory_inner, height=2, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_world_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Posturas sobre Facciones (una por línea como 'Facción: Opinión de Piper'):", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_factions_txt = tk.Text(memory_inner, height=4, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_factions_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Posturas sobre Compañeros (una por línea como 'Compañero: Opinión de Piper'):", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_companions_txt = tk.Text(memory_inner, height=4, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_companions_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Notas de Campo / Diario Episódico (una entrada por línea):", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_journal_txt = tk.Text(memory_inner, height=6, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_journal_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Registro de Misiones Completadas y Desenlaces (Solo Lectura):", font=("Consolas", 9, "bold"), fg="#81C784", bg="#0D1911").pack(anchor="w")
    mem_quests_txt = tk.Text(memory_inner, height=7, font=("Consolas", 9), fg="#C8E6C9", bg="#070E0A", relief="flat", wrap="word", padx=8, pady=6, state="disabled")
    mem_quests_txt.pack(fill="both", expand=True, pady=(2, 6))

    _MEM_STATE_PATHS = (
        HERE / "state" / "piper.json",
        memory.GLOBAL_DIR / "state" / "piper_es.json",
        memory.GLOBAL_DIR / "state" / "piper.json",
    )

    def _read_dossier_state() -> dict:
        for sp in _MEM_STATE_PATHS:
            if sp.is_file():
                try:
                    raw = json.loads(sp.read_text(encoding="utf-8"))
                    if isinstance(raw, dict):
                        return memory.ensure_memory_schema(raw)
                except Exception:
                    continue
        return memory.ensure_memory_schema({})

    def _refresh_memory_tab() -> None:
        st = _read_dossier_state()
        ref_cnt = int(st.get("reflection_count") or 0)
        last_ref = str(st.get("last_reflection_at") or "Nunca")[:19].replace("T", " ")
        c_quests = st.get("completed_quests") or []
        stage_lbl = str(st.get("relationship_stage") or "Compañera de Escuadrón")
        flags_lbl = []
        if st.get("gift_of_gab"):
            flags_lbl.append("Don de Gentes")
        if st.get("romantic"):
            flags_lbl.append("Romance")
        bond_extra = f" [{', '.join(flags_lbl)}]" if flags_lbl else ""
        mem_meta_var.set(
            f"Etapa: {stage_lbl}{bond_extra} | Afinidad: {st.get('affinity', 0)}/1000 | Reflexiones: {ref_cnt} | Misiones: {len(c_quests)} | Compañeros: {len(st.get('companion_views') or {})} | Última: {last_ref}"
        )
        mem_player_op_txt.delete("1.0", "end")
        mem_player_op_txt.insert("1.0", st.get("player_opinion") or "")
        mem_world_txt.delete("1.0", "end")
        mem_world_txt.insert("1.0", st.get("world_outlook") or "")
        f_lines = [f"{fk}: {fv}" for fk, fv in (st.get("faction_views") or {}).items()]
        mem_factions_txt.delete("1.0", "end")
        mem_factions_txt.insert("1.0", "\n".join(f_lines))
        c_lines = [f"{ck}: {cv}" for ck, cv in (st.get("companion_views") or {}).items()]
        mem_companions_txt.delete("1.0", "end")
        mem_companions_txt.insert("1.0", "\n".join(c_lines))
        mem_journal_txt.delete("1.0", "end")
        mem_journal_txt.insert("1.0", "\n".join(st.get("journal") or []))
        q_lines = []
        for q in reversed(c_quests):
            if not isinstance(q, dict):
                continue
            tag = "[Previa]" if q.get("baseline") else "[En Vivo]"
            loc_s = f" @ {q['location']}" if q.get("location") else ""
            q_lines.append(f"• {tag} {q.get('title', 'Misión')} (Etapa {q.get('stage', 0)}{loc_s}): {q.get('outcome', '')}")
        mem_quests_txt.config(state="normal")
        mem_quests_txt.delete("1.0", "end")
        mem_quests_txt.insert("1.0", "\n".join(q_lines) if q_lines else "(Sin misiones completadas registradas aún — juega en Fallout 4 para rellenarlo automáticamente.)")
        mem_quests_txt.config(state="disabled")

    def _save_memory_tab_to_disk() -> None:
        with memory._lock:
            st = _read_dossier_state()
            st["player_opinion"] = mem_player_op_txt.get("1.0", "end").strip()[:240]
            st["world_outlook"] = mem_world_txt.get("1.0", "end").strip()[:180]
            new_factions: dict[str, str] = {}
            for line in mem_factions_txt.get("1.0", "end").splitlines():
                if ":" in line:
                    fk, fv = line.split(":", 1)
                    fk_s = fk.strip()[:48]
                    fv_s = fv.strip()[:160]
                    if fk_s and fv_s:
                        new_factions[fk_s] = fv_s
                if len(new_factions) >= memory.FACTION_VIEWS_MAX:
                    break
            st["faction_views"] = new_factions
            new_companions: dict[str, str] = {}
            for line in mem_companions_txt.get("1.0", "end").splitlines():
                if ":" in line:
                    ck, cv = line.split(":", 1)
                    ck_s = ck.strip()[:48]
                    cv_s = cv.strip()[:160]
                    if ck_s and cv_s:
                        new_companions[ck_s] = cv_s
                if len(new_companions) >= memory.COMPANION_VIEWS_MAX:
                    break
            st["companion_views"] = new_companions
            j_lines = [ln.strip()[:160] for ln in mem_journal_txt.get("1.0", "end").splitlines() if ln.strip()]
            st["journal"] = j_lines[-memory.JOURNAL_PROMPT_MAX:] if j_lines else list(memory.DEFAULT_FRESH_JOURNAL_ES)
            payload = json.dumps(st, indent=2, ensure_ascii=False)
            for sp in _MEM_STATE_PATHS[:2]:
                try:
                    sp.parent.mkdir(parents=True, exist_ok=True)
                    sp.write_text(payload, encoding="utf-8")
                except OSError:
                    pass

    def _run_reflection_now_ui() -> None:
        _save_memory_tab_to_disk()
        status_var.set("🧠 Ejecutando reflexión silenciosa...")

        def _worker() -> None:
            ok_msg = ""
            err_msg = ""
            try:
                req = urllib.request.Request(
                    "http://127.0.0.1:7777/reflect_now",
                    data=b"{}",
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=28.0) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                if res.get("ok"):
                    ok_msg = f"🧠 ¡Reflexión actualizada ({res.get('ms', 0)} ms)!"
                else:
                    err_msg = str(res.get("error") or res.get("skipped") or "Omitida")
            except Exception:
                try:
                    st_cur = _read_dossier_state()
                    turns_cur = memory.turns_after(str(st_cur.get("reflected_through") or ""))[-40:]
                    new_st, _ = memory.reflect_background(st_cur, turns=turns_cur)
                    payload = json.dumps(new_st, indent=2, ensure_ascii=False)
                    for sp in _MEM_STATE_PATHS[:2]:
                        try:
                            sp.parent.mkdir(parents=True, exist_ok=True)
                            sp.write_text(payload, encoding="utf-8")
                        except OSError:
                            pass
                    ok_msg = "🧠 ¡Reflexión actualizada con tu LLM local!"
                except Exception as exc:
                    err_msg = str(exc)

            def _done_ui() -> None:
                _refresh_memory_tab()
                if ok_msg:
                    status_var.set(ok_msg)
                else:
                    status_var.set(f"⚠️ Aviso de reflexión: {err_msg[:90]}")

            win.after(0, _done_ui)

        threading.Thread(target=_worker, daemon=True).start()

    tk.Button(
        mem_btn_row,
        text=" 🧠 Ejecutar Reflexión Ahora (Actualizar Opiniones) ",
        font=("Consolas", 9, "bold"),
        fg="#08110B",
        bg="#26FF7E",
        relief="flat",
        padx=10,
        pady=4,
        command=_run_reflection_now_ui,
    ).pack(side="left", padx=(0, 8))

    tk.Button(
        mem_btn_row,
        text=" 🔄 Recargar Dossier ",
        font=("Consolas", 9, "bold"),
        fg="#FFD54F",
        bg="#13261A",
        relief="flat",
        padx=10,
        pady=4,
        command=lambda: (_refresh_memory_tab(), status_var.set("🔄 Dossier de memoria persistente recargado.")),
    ).pack(side="left", padx=(0, 8))

    tk.Button(
        mem_btn_row,
        text=" 💾 Guardar Memoria y Opiniones ",
        font=("Consolas", 9, "bold"),
        fg="#E8F5E9",
        bg="#1B3B26",
        relief="flat",
        padx=10,
        pady=4,
        command=lambda: (_save_memory_tab_to_disk(), _refresh_memory_tab(), status_var.set("💾 ¡Opiniones y diario de Piper guardados!")),
    ).pack(side="left")

    _refresh_memory_tab()

    def _on_studio_wheel(event) -> None:
        if not getattr(event, "delta", 0):
            return
        w = event.widget
        if isinstance(w, (tk.Text, tk.Listbox)):
            return
        step = -1 if event.delta > 0 else 1
        units = step * max(1, abs(int(event.delta)) // 120)
        m = mode_var.get()
        if m == "persona" and persona_canvas.winfo_exists():
            persona_canvas.yview_scroll(units, "units")
        elif m == "prompt" and prompt_canvas.winfo_exists():
            prompt_canvas.yview_scroll(units, "units")
        elif m == "memory" and memory_canvas.winfo_exists():
            memory_canvas.yview_scroll(units, "units")
        elif m == "cards" and right_canvas.winfo_exists():
            right_canvas.yview_scroll(units, "units")

    win.bind("<MouseWheel>", _on_studio_wheel)

    # =========================================================================
    # GESTIÓN DE FICHAS
    # =========================================================================
    def _save_current_card_to_memory() -> None:
        idx = current_idx[0]
        if 0 <= idx < len(cards):
            cur = cards[idx]
            t = title_var.get().strip() or "Ficha de Memoria Sin Título"
            cat = cat_var.get() or "custom_lore"
            kws = [k.strip().lower() for k in kw_var.get().split(",") if k.strip()]
            body_txt = content_text.get("1.0", "end").strip()

            old_t = str(cur.get("title", "")).strip() or "Ficha de Memoria Sin Título"
            old_cat = cur.get("category") if cur.get("category") in CARD_CATEGORIES else "custom_lore"
            old_kws = [str(k).strip().lower() for k in (cur.get("keywords_es") or cur.get("keywords") or []) if str(k).strip()]
            old_body = str(cur.get("content", "")).strip()

            if (t, cat, kws, body_txt) != (old_t, old_cat, old_kws, old_body):
                cur["title"] = t
                cur["category"] = cat
                cur["keywords"] = kws
                cur["keywords_es"] = kws
                if not cur.get("keywords_en"):
                    cur["keywords_en"] = kws
                cur["content"] = body_txt
                cur["summary"] = body_txt[:220]
                if not cur.get("id"):
                    cur["id"] = _slugify(t)
                if not cur.get("pack"):
                    cur["pack"] = "piper_personal_and_history"
                if idx in filtered_indices:
                    pos = filtered_indices.index(idx)
                    card_listbox.delete(pos)
                    card_listbox.insert(pos, f"{idx + 1:02d}. {t}")

    def _load_card_into_editor(real_idx: int) -> None:
        if not (0 <= real_idx < len(cards)):
            return
        current_idx[0] = real_idx
        c = cards[real_idx]
        title_var.set(c.get("title", ""))
        cat_var.set(c.get("category") if c.get("category") in CARD_CATEGORIES else "custom_lore")
        kws = c.get("keywords_es") or c.get("keywords") or []
        kw_var.set(", ".join(kws))
        content_text.delete("1.0", "end")
        content_text.insert("1.0", c.get("content", ""))

    def _refresh_listbox(select_real_idx: int = 0) -> None:
        nonlocal filtered_indices
        q = (search_var.get() or "").strip().lower()
        card_listbox.delete(0, "end")
        filtered_indices = []
        for i, c in enumerate(cards):
            hay = " ".join(
                [
                    str(c.get("title", "")),
                    str(c.get("category", "")),
                    " ".join(c.get("keywords_es") or c.get("keywords") or []),
                    str(c.get("content", "")),
                ]
            ).lower()
            if not q or q in hay:
                filtered_indices.append(i)
                card_listbox.insert("end", f"{i + 1:02d}. {c.get('title', c.get('id', 'Ficha'))}")

        if filtered_indices:
            if select_real_idx in filtered_indices:
                lb_pos = filtered_indices.index(select_real_idx)
            else:
                lb_pos = 0
            card_listbox.selection_set(lb_pos)
            card_listbox.see(lb_pos)
            _load_card_into_editor(filtered_indices[lb_pos])
        else:
            current_idx[0] = -1
            title_var.set("")
            kw_var.set("")
            content_text.delete("1.0", "end")

    def _on_search_change(*_args) -> None:
        _save_current_card_to_memory()
        _refresh_listbox(current_idx[0] if current_idx[0] >= 0 else 0)

    search_var.trace_add("write", _on_search_change)

    def _on_select(_event=None) -> None:
        sel = card_listbox.curselection()
        if not sel:
            return
        lb_pos = int(sel[0])
        if not (0 <= lb_pos < len(filtered_indices)):
            return
        new_real_idx = filtered_indices[lb_pos]
        if new_real_idx != current_idx[0]:
            _save_current_card_to_memory()
            _load_card_into_editor(new_real_idx)
            card_listbox.selection_clear(0, "end")
            card_listbox.selection_set(lb_pos)

    card_listbox.bind("<<ListboxSelect>>", _on_select)

    def _add_new_card() -> None:
        _save_current_card_to_memory()
        search_var.set("")
        cur_pn = pname_studio_var.get().strip() or p_name
        existing_ids = {c.get("id") for c in cards if isinstance(c, dict)} | set(lore_rag.get_factory_cards_by_id().keys())
        seq = len(cards) + 1
        while f"piper_custom_{seq}" in existing_ids:
            seq += 1
        new_card = {
            "id": f"piper_custom_{seq}",
            "pack": "piper_personal_and_history",
            "category": "custom_lore",
            "title": "Nuevo Recuerdo / Historia Personalizada de Piper",
            "keywords": ["personalizado", "historia", "pasado"],
            "keywords_es": ["personalizado", "historia", "pasado"],
            "keywords_en": ["custom", "backstory", "past"],
            "content": f"Escribe aquí el recuerdo de Piper en primera persona ('yo', 'mi'), llamando '{cur_pn}' al jugador...",
            "summary": "",
        }
        cards.append(new_card)
        _refresh_listbox(len(cards) - 1)
        status_var.set("Añadida nueva ficha en blanco — edita los campos a la derecha y pulsa Guardar Todo.")

    def _add_template_card(template_dict: dict, label_msg: str) -> None:
        _save_current_card_to_memory()
        search_var.set("")
        cur_pn = pname_studio_var.get().strip() or p_name
        for i, c in enumerate(cards):
            if c.get("id") == template_dict["id"]:
                _refresh_listbox(i)
                status_var.set(f"¡'{label_msg}' ya está en la lista!")
                return
        tpl = dict(template_dict)
        tpl["content"] = _apply_player_name_es(tpl["content"], cur_pn)
        tpl["summary"] = _apply_player_name_es(tpl["summary"], cur_pn)
        cards.append(tpl)
        _refresh_listbox(len(cards) - 1)
        status_var.set(f"¡Añadido preset '{label_msg}'! Pulsa Guardar Todo para indexarlo en SQLite.")

    def _delete_card() -> None:
        idx = current_idx[0]
        if not (0 <= idx < len(cards)):
            return
        title = cards[idx].get("title", "esta ficha")
        if messagebox.askyesno("Eliminar Ficha de Lore", f"¿Eliminar '{title}'?", parent=win):
            current_idx[0] = -1
            cards.pop(idx)
            _refresh_listbox(max(0, idx - 1))
            status_var.set(f"Eliminada '{title}'. Pulsa Guardar Todo para actualizar la base SQLite.")

    def _reset_selected_card() -> None:
        idx = current_idx[0]
        if not (0 <= idx < len(cards)):
            return
        cid = str(cards[idx].get("id") or "")
        factory_map = lore_rag.get_factory_cards_by_id()
        if cid not in factory_map:
            messagebox.showinfo(
                "Ficha Personalizada",
                "Solo las fichas canónicas de fábrica pueden restaurarse a su texto original.",
                parent=win,
            )
            return
        title = cards[idx].get("title", cid)
        if not messagebox.askyesno(
            "Restaurar Ficha de Fábrica",
            f"¿Restaurar '{title}' a su contenido original de fábrica?",
            parent=win,
        ):
            return
        cards[idx] = dict(factory_map[cid])
        _load_card_into_editor(idx)
        if idx in filtered_indices:
            pos = filtered_indices.index(idx)
            card_listbox.delete(pos)
            card_listbox.insert(pos, f"{idx + 1:02d}. {cards[idx].get('title', cid)}")
            card_listbox.selection_set(pos)
        status_var.set(f"Restaurada '{cards[idx].get('title', cid)}' a fábrica — pulsa Guardar Todo para aplicar.")

    tk.Button(
        btn_box,
        text="+ Nueva Ficha de Lore",
        font=("Consolas", 9, "bold"),
        fg="#08110B",
        bg="#26FF7E",
        activebackground="#69F0AE",
        relief="flat",
        pady=3,
        command=_add_new_card,
    ).pack(side="top", fill="x", pady=2)

    tk.Button(
        btn_box,
        text="+ Preset Escuadrón (Heather Casdin e Ivy)",
        font=("Consolas", 9, "bold"),
        fg="#81D4FA",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=lambda: _add_template_card(HEATHER_IVY_SQUAD_TEMPLATE_ES, "Escuadrón con Heather e Ivy"),
    ).pack(side="top", fill="x", pady=2)

    tk.Button(
        btn_box,
        text="+ Preset Escuadrón (Sim Settlements 2 y Jake)",
        font=("Consolas", 9, "bold"),
        fg="#A5D6A7",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=lambda: _add_template_card(SS2_JAKE_SQUAD_TEMPLATE_ES, "Escuadrón con Jake y Sim Settlements 2"),
    ).pack(side="top", fill="x", pady=2)

    tk.Button(
        btn_box,
        text="+ Preset Realista (Escape Saqueadores)",
        font=("Consolas", 9, "bold"),
        fg="#FFD54F",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=lambda: _add_template_card(RAIDER_REALISM_TEMPLATE_ES, "Escape de Saqueadores y Rescate"),
    ).pack(side="top", fill="x", pady=2)

    del_reset_row = tk.Frame(btn_box, bg="#0D1911")
    del_reset_row.pack(side="top", fill="x", pady=(2, 0))
    tk.Button(
        del_reset_row,
        text="Eliminar Ficha",
        font=("Consolas", 9),
        fg="#FF8A80",
        bg="#1A0E0E",
        activebackground="#2E1616",
        relief="flat",
        pady=3,
        command=_delete_card,
    ).pack(side="left", fill="x", expand=True, padx=(0, 3))
    tk.Button(
        del_reset_row,
        text="↺ Restaurar Ficha",
        font=("Consolas", 9),
        fg="#FFD54F",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=_reset_selected_card,
    ).pack(side="left", fill="x", expand=True)

    # =========================================================================
    # CAMBIO DE PESTAÑA
    # =========================================================================
    def _switch_mode(new_mode: str) -> None:
        if mode_var.get() == "cards" and new_mode != "cards":
            _save_current_card_to_memory()
        if new_mode == "persona":
            _refresh_persona_from_disk_if_unedited()
        mode_var.set(new_mode)
        cards_frame.pack_forget()
        persona_outer.pack_forget()
        prompt_outer.pack_forget()
        memory_outer.pack_forget()

        for btn, m_key in (
            (btn_tab_cards, "cards"),
            (btn_tab_persona, "persona"),
            (btn_tab_prompt, "prompt"),
            (btn_tab_memory, "memory"),
        ):
            if m_key == new_mode:
                btn.config(bg="#26FF7E", fg="#08110B")
            else:
                btn.config(bg="#13261A", fg="#26FF7E")

        if new_mode == "cards":
            cards_frame.pack(side="top", fill="both", expand=True)
        elif new_mode == "persona":
            persona_outer.pack(side="top", fill="both", expand=True)
        elif new_mode == "memory":
            _refresh_memory_tab()
            memory_outer.pack(side="top", fill="both", expand=True)
        else:
            prompt_outer.pack(side="top", fill="both", expand=True)

    btn_tab_cards = tk.Button(
        toolbar,
        text=" 🗂️ 1. Fichas de Lore y Memoria ",
        font=("Consolas", 10, "bold"),
        bg="#26FF7E",
        fg="#08110B",
        relief="flat",
        padx=12,
        pady=4,
        command=lambda: _switch_mode("cards"),
    )
    btn_tab_cards.pack(side="left", padx=(0, 6))

    btn_tab_persona = tk.Button(
        toolbar,
        text=" 🎭 2. Personalidad y Arquetipos ",
        font=("Consolas", 10, "bold"),
        bg="#13261A",
        fg="#26FF7E",
        relief="flat",
        padx=12,
        pady=4,
        command=lambda: _switch_mode("persona"),
    )
    btn_tab_persona.pack(side="left", padx=(0, 6))

    btn_tab_prompt = tk.Button(
        toolbar,
        text=" 🧠 3. Directrices de Prompt e IA ",
        font=("Consolas", 10, "bold"),
        bg="#13261A",
        fg="#26FF7E",
        relief="flat",
        padx=12,
        pady=4,
        command=lambda: _switch_mode("prompt"),
    )
    btn_tab_prompt.pack(side="left", padx=(0, 6))

    btn_tab_memory = tk.Button(
        toolbar,
        text=" 📜 4. Memoria y Opiniones ",
        font=("Consolas", 10, "bold"),
        bg="#13261A",
        fg="#26FF7E",
        relief="flat",
        padx=12,
        pady=4,
        command=lambda: _switch_mode("memory"),
    )
    btn_tab_memory.pack(side="left")

    # =========================================================================
    # GUARDAR TODO, BORRAR MEMORIA Y RESTABLECER DE FÁBRICA
    # =========================================================================
    def _compute_studio_fingerprint() -> str:
        live_cards = [dict(c) for c in cards]
        idx = current_idx[0]
        if 0 <= idx < len(live_cards):
            cur = live_cards[idx]
            t = title_var.get().strip() or "Ficha de Memoria Sin Título"
            cat = cat_var.get() or "custom_lore"
            kws = [k.strip().lower() for k in kw_var.get().split(",") if k.strip()]
            body_txt = content_text.get("1.0", "end").strip()
            old_t = str(cur.get("title", "")).strip() or "Ficha de Memoria Sin Título"
            old_cat = cur.get("category") if cur.get("category") in CARD_CATEGORIES else "custom_lore"
            old_kws = [str(k).strip().lower() for k in (cur.get("keywords_es") or cur.get("keywords") or []) if str(k).strip()]
            old_body = str(cur.get("content", "")).strip()
            if (t, cat, kws, body_txt) != (old_t, old_cat, old_kws, old_body):
                cur["title"] = t
                cur["category"] = cat
                cur["keywords"] = kws
                cur["keywords_es"] = kws
                if not cur.get("keywords_en"):
                    cur["keywords_en"] = kws
                cur["content"] = body_txt
        payload = {
            "cards": live_cards,
            "persona": persona_text.get("1.0", "end").strip(),
            "player_name": (pname_studio_var.get() or "").strip() or "Azul",
            "sarcasm": int(sarcasm_var.get()),
            "warmth": int(warmth_var.get()),
            "journalism": int(journalism_var.get()),
            "aggression": int(aggression_var.get()),
            "reply_length": reply_len_var.get(),
            "first_sentence_max_words": int(studio_fwords_var.get()),
            "nickname_frequency": nick_freq_var.get(),
            "llm_temperature": f"{float(studio_temp_var.get()):.2f}",
            "ignore_repeat": bool(ignore_rep_var.get()),
            "wiki_search": bool(wiki_search_var.get()),
            "tagged_companions": (tagged_comp_var.get() or "").strip(),
            "pinned_quest": (pinned_quest_var.get() or "").strip(),
            "custom_prompt": custom_prompt_txt.get("1.0", "end").strip(),
        }
        return json.dumps(payload, sort_keys=True, ensure_ascii=False)

    def _save_all_and_reindex() -> bool:
        _save_current_card_to_memory()
        _refresh_persona_from_disk_if_unedited()
        try:
            new_p_name = (pname_studio_var.get() or "").strip() or "Azul"
            personas.save_user_overrides(
                {
                    "player_name": new_p_name,
                    "persona_sarcasm": str(sarcasm_var.get()),
                    "persona_warmth": str(warmth_var.get()),
                    "persona_journalism": str(journalism_var.get()),
                    "persona_aggression": str(aggression_var.get()),
                    "reply_length": reply_len_var.get(),
                    "first_sentence_max_words": str(studio_fwords_var.get()),
                    "nickname_frequency": nick_freq_var.get(),
                    "llm_temperature": f"{float(studio_temp_var.get()):.2f}",
                    "ignore_repeat_questions": "yes" if ignore_rep_var.get() else "no",
                    "enable_wiki_search": "yes" if wiki_search_var.get() else "no",
                    "tagged_companions": (tagged_comp_var.get() or "").strip(),
                    "pinned_quest": (pinned_quest_var.get() or "").strip(),
                }
            )
            personas.save_custom_prompt_text(custom_prompt_txt.get("1.0", "end"))

            new_persona = persona_text.get("1.0", "end").strip()
            saved_p = lore_rag.save_persona_from_studio(new_persona)
            if not new_persona and saved_p:
                persona_text.delete("1.0", "end")
                persona_text.insert("1.0", saved_p)
            loaded_gui_persona[0] = saved_p.strip()
            loaded_persona_sig[0] = lore_rag.get_persona_disk_signature()

            save_res = lore_rag.save_cards_from_studio(cards)
            _save_memory_tab_to_disk()

            content_lbl.config(
                text=f"Contenido en Primera Persona (Escribe como Piper: 'yo', 'mi', llamando '{new_p_name}' al jugador):"
            )
            total_docs = save_res["indexed_docs"]
            overrides_cnt = save_res["overrides_count"]
            deleted_cnt = save_res["deleted_count"]
            saved_fingerprint[0] = _compute_studio_fingerprint()
            status_var.set(f"✅ ¡Guardados Lore ({total_docs} fichas), Personalidad, Rasgos y Directrices!")
            messagebox.showinfo(
                "¡Guardado y Recargado en Vivo!",
                f"Se han guardado correctamente:\n"
                f"• {len(cards)} fichas activas de lore ({overrides_cnt} personalizadas/editadas, {deleted_cnt} ficha(s) de fábrica eliminada(s) protegida(s) entre actualizaciones)\n"
                f"• Personalidad y Rasgos (Sarcasmo={sarcasm_var.get()}, Calidez={warmth_var.get()}, Periodismo={journalism_var.get()}, Agallas={aggression_var.get()})\n"
                f"• Directrices de Prompt y Ajustes IA\n"
                f"• Base SQLite RAG reconstruida ({total_docs} fichas totales)\n\n"
                f"¡Piper aplicará tu configuración en su próxima frase!",
                parent=win,
            )
            return True
        except Exception as e:
            messagebox.showerror("Error al Guardar", f"No se pudo guardar o reindexar el lore:\n{e}", parent=win)
            return False

    def _studio_clear_memory() -> None:
        if not messagebox.askyesno(
            "¿Borrar Memoria Episódica de Piper?",
            "¿Borrar el diario de sesiones, historial de conversación y caché de frases recientes?\n\n"
            "Todas tus Fichas de Lore, Personalidad, Deslizadores y Directrices de Prompt se mantendrán 100% intactas.",
            parent=win,
        ):
            return
        memory.trigger_clear_memory(preserve_progression=True)
        _refresh_memory_tab()
        status_var.set("🧹 ¡Memoria episódica y de chat borrada (Lore, Personalidad y Prompt conservados)!")
        messagebox.showinfo(
            "¡Memoria Borrada!",
            "Se han limpiado los recuerdos de conversación y sesiones de Piper manteniendo intactas todas tus ediciones de Lore, Personalidad y Prompt.",
            parent=win,
        )

    def _studio_factory_reset() -> None:
        if not messagebox.askyesno(
            "¿Restablecer TODO de Fábrica?",
            "¿Restablecer ABSOLUTAMENTE TODO a los valores originales?\n\n"
            "• Borra todas las memorias episódicas y de conversación\n"
            "• Sobrescribe y restaura las Fichas de Lore y Personalidad (persona.md) originales\n"
            "• Limpia las Directrices de Prompt y restablece todos los Rasgos y Ajustes\n\n"
            "Esta acción no se puede deshacer.",
            parent=win,
        ):
            return
        memory.trigger_factory_reset()
        _refresh_memory_tab()
        current_idx[0] = -1
        search_var.set("")
        _load_cards()
        cfg_def = personas.current()
        pname_studio_var.set(personas.player_name())
        sarcasm_var.set(int(cfg_def.get("persona_sarcasm", 6)))
        warmth_var.set(int(cfg_def.get("persona_warmth", 7)))
        journalism_var.set(int(cfg_def.get("persona_journalism", 6)))
        aggression_var.set(int(cfg_def.get("persona_aggression", 6)))
        _sync_trait_labels()
        nick_freq_var.set(str(cfg_def.get("nickname_frequency", "normal")))
        reply_len_var.set(str(cfg_def.get("reply_length", "balanced")))
        fw_def = int(cfg_def.get("first_sentence_max_words", 0))
        studio_fwords_var.set(fw_def)
        lbl_studio_fwords.config(text=_fmt_studio_fwords(fw_def))
        studio_temp_var.set(float(cfg_def.get("llm_temperature", 0.70)))
        lbl_studio_temp.config(text=f"{studio_temp_var.get():.2f}")
        ignore_rep_var.set(bool(cfg_def.get("ignore_repeat_questions", True)))
        wiki_search_var.set(bool(cfg_def.get("enable_wiki_search", True)))
        tagged_comp_var.set(str(cfg_def.get("tagged_companions", "Heather Casdin, Companion Ivy, Lucy MacLean")))
        pinned_quest_var.set(str(cfg_def.get("pinned_quest", "")))
        custom_prompt_txt.delete("1.0", "end")
        factory_p = _read_factory_persona()
        persona_text.delete("1.0", "end")
        persona_text.insert("1.0", factory_p)
        loaded_gui_persona[0] = factory_p.strip()
        loaded_persona_sig[0] = lore_rag.get_persona_disk_signature()
        _refresh_listbox(0)
        saved_fingerprint[0] = _compute_studio_fingerprint()
        status_var.set("🏭 ¡Restablecimiento de fábrica completado en Memoria, Lore, Personalidad y Ajustes!")
        messagebox.showinfo(
            "¡Restablecimiento de Fábrica Completado!",
            "La memoria, las Fichas de Lore, la Personalidad, los Rasgos, las Directrices de Prompt y los Ajustes de Piper han vuelto a sus valores originales.",
            parent=win,
        )

    tk.Button(
        footer,
        text="💾 GUARDAR TODO Y RECONSTRUIR MEMORIA IA",
        font=("Consolas", 10, "bold"),
        fg="#08110B",
        bg="#26FF7E",
        activebackground="#69F0AE",
        relief="flat",
        padx=14,
        pady=5,
        command=_save_all_and_reindex,
    ).pack(side="right")

    tk.Button(
        footer,
        text="🧹 Borrar Memoria (Mantener Ediciones)",
        font=("Consolas", 10, "bold"),
        fg="#08110B",
        bg="#FFD54F",
        activebackground="#FFE082",
        relief="flat",
        padx=12,
        pady=5,
        command=_studio_clear_memory,
    ).pack(side="left", padx=(0, 8))

    tk.Button(
        footer,
        text="🏭 Restablecer Todo de Fábrica",
        font=("Consolas", 10, "bold"),
        fg="#FFFFFF",
        bg="#C62828",
        activebackground="#E53935",
        relief="flat",
        padx=12,
        pady=5,
        command=_studio_factory_reset,
    ).pack(side="left")

    _switch_mode("cards")
    _refresh_listbox(0)
    saved_fingerprint[0] = _compute_studio_fingerprint()

    def _on_close_studio() -> None:
        if _compute_studio_fingerprint() != saved_fingerprint[0]:
            ans = messagebox.askyesnocancel(
                "Cambios Sin Guardar",
                "Tienes cambios sin guardar en el Estudio de Personaje, Lore y Prompt de Piper.\n\n"
                "¿Quieres guardar los cambios antes de cerrar?",
                parent=win,
            )
            if ans is None:
                return
            if ans:
                if not _save_all_and_reindex():
                    return
        win.destroy()

    win.bind("<FocusIn>", lambda e: _refresh_persona_from_disk_if_unedited() if e.widget is win else None)
    win.protocol("WM_DELETE_WINDOW", _on_close_studio)
    return win


if __name__ == "__main__":
    app = open_lore_editor()
    app.mainloop()
