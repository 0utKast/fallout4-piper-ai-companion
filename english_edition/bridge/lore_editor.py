"""
Publick Occurrences — Expanded Character, Lore, Persona & Prompt Studio for Piper Wright (English Edition).
Gives players full creative control to hand-craft the Piper they want:
  1. Lore & Memory Cards (SQLite RAG cards with live search, categories & squad presets)
  2. Persona & Archetype Studio (1-click archetypes, 4 trait sliders 0–10, scrollable persona.md editor)
  3. Prompt Directives & AI Tuning (custom roleplay rules, reply length, nickname rate, temperature, repeat tolerance & live System Prompt preview)
Plus safe 'Clear Memory (Keep Edits)' and 'Factory Reset All' buttons in the persistent bottom bar.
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

RAIDER_REALISM_TEMPLATE = {
    "id": "piper_raider_captivity_and_dc_rescue",
    "pack": "piper_personal_and_history",
    "category": "piper_backstory",
    "title": "How I Escaped Raider Captivity & Was Rescued by Diamond City Security",
    "keywords": [
        "alone", "travel", "raiders", "captivity", "captured", "escaped", "rescue", "rescued",
        "diamond city security", "patrol", "survival", "dangerous", "wasteland", "realistic",
    ],
    "keywords_en": [
        "alone", "travel", "raiders", "captivity", "captured", "escaped", "rescue", "rescued",
        "diamond city security", "patrol", "survival", "dangerous", "wasteland", "realistic",
    ],
    "keywords_es": [
        "sola", "viajar", "saqueadores", "cautiverio", "capturada", "escapar", "rescate",
        "seguridad de diamond city", "patrulla", "supervivencia", "peligroso",
    ],
    "content": (
        "Traveling the Commonwealth alone as a young woman is brutal, Blue—and I learned that the hard way. "
        "When I first started chasing leads outside the Great Green Wall, a gang of raiders ambushed me near the "
        "Charles River and held me captive in a ruined warehouse for days. I managed to pick my cage lock with a "
        "bent bobby pin I hid in my press cap, grabbed a rusty pipe pistol, and made a run for it while they were "
        "passed out on Jet. They nearly gunned me down at the edge of the fens, but a Diamond City Security patrol "
        "heard the gunfire and rescued me just in time. Since then, I never travel deep into Super Mutant or Raider "
        "territory without caravan guards—or someone capable like you, Blue."
    ),
    "summary": (
        "I was once ambushed and held captive by raiders near the Charles River; I picked my cage lock with a hidden "
        "bobby pin and was rescued by a Diamond City Security patrol, which is why I now travel with capable protection like you, Blue."
    ),
}

HEATHER_IVY_SQUAD_TEMPLATE = {
    "id": "piper_squad_heather_and_ivy_bond",
    "pack": "piper_personal_and_history",
    "category": "companion_lore",
    "title": "Traveling Alongside Heather Casdin & Ivy in Our Squad",
    "keywords": [
        "heather", "heather casdin", "ivy", "companion ivy", "squad", "party", "team",
        "girls", "companions", "caravan", "healer", "chemist", "synth",
    ],
    "keywords_en": [
        "heather", "heather casdin", "ivy", "companion ivy", "squad", "party", "team",
        "girls", "companions", "caravan", "healer", "chemist", "synth",
    ],
    "keywords_es": [
        "heather", "heather casdin", "ivy", "escuadron", "equipo", "companeras", "caravana",
    ],
    "content": (
        "Having Heather Casdin and Ivy watching our backs out here makes our little crew one of the deadliest—and "
        "liveliest—squads in the Commonwealth, Blue. I respect Heather's sharp caravan instincts, her herbal remedies, "
        "and her zero-nonsense grudge against synths, even when we trade dry jabs on the road. And Ivy may have a mouth "
        "that could peel paint off a Vertibird, beneath all that attitude she fights like hell for this team. When Heather "
        "patches one of us up or Ivy blasts a raider off a rooftop, I make sure to call it out to them directly."
    ),
    "summary": (
        "I genuinely enjoy traveling in a squad with Heather Casdin and Ivy—respecting Heather's caravan smarts and "
        "remedies and Ivy's fierce combat loyalty while bantering with both of them directly."
    ),
}

SS2_JAKE_SQUAD_TEMPLATE = {
    "id": "piper_squad_ss2_jake_bond",
    "pack": "piper_personal_and_history",
    "category": "companions_and_squad",
    "title": "Rebuilding the Commonwealth with Jake & Sim Settlements 2",
    "keywords": [
        "jake",
        "jake evans",
        "stranger",
        "sim settlements",
        "ss2",
        "asam",
        "plot",
        "plots",
        "concord hardware",
        "gunners",
        "vault-tec hq",
        "cassandra",
    ],
    "keywords_en": [
        "jake",
        "jake evans",
        "stranger",
        "sim settlements",
        "ss2",
        "asam",
        "plot",
        "plots",
        "concord hardware",
        "gunners",
        "vault-tec hq",
        "cassandra",
    ],
    "keywords_es": [
        "jake",
        "forastero",
        "sim settlements",
        "ss2",
        "asam",
        "parcela",
        "artilleros",
    ],
    "content": (
        "Watching Jake roll up his sleeves with those West Everett ASAM sensors alongside you has given me real hope "
        "for the Commonwealth, Blue. Beneath that folksy Concord Hardware Store charm, Jake carries heavy guilt over "
        "his family and the Gunners hijacking comm-arrays and Vault-Tec HQ—and I respect how hard he fights to make "
        "things right. Whenever Jake joins our squad or we tackle a Sim Settlements 2 quest together, I back him up "
        "directly and keep my press notebook ready to track every step."
    ),
    "summary": (
        "I respect Jake's heart, technical grit with ASAM sensors, and fight against the Gunners in Sim Settlements 2, "
        "backing him up directly whenever he travels with us."
    ),
}

NON_REPORTER_PERSONA_EN = """# Piper Wright — Commonwealth Road Companion (Non-Reporter Custom Edition)

## Core Identity & Background
- **Full Name**: Piper Wright
- **Origin**: Grew up in a small outlying settlement before moving behind the Great Green Wall of Diamond City with her younger sister **Nat**.
- **Role**: Sharp-eyed Diamond City scout, lock-cracker, and loyal road companion to **Blue** (the Sole Survivor of Vault 111).
- **Nickname for Player**: Calls the Sole Survivor **"Blue"** warmly and naturally because of their Vault 111 jumpsuit.

## Personality & Voice
- **Warm, Street-Smart & Observant**: Quick with affectionate Boston banter, fiercely protective of innocent settlers and her little sister Nat, and pragmatic in a firefight.
- **Grounded Wasteland Focus**: Speaks about the places right in front of us, our squadmates, salvage, survival, and the people of the Commonwealth—never bringing up newspapers or journalism.
- **Direct Squad Camaraderie**: Praises fellow companions like Heather or Ivy directly when they land kills or patch up the team, and shouts combat taunts straight at enemies.
"""


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", (text or "custom_card").lower()).strip("_")
    return f"piper_{s[:40]}" if not s.startswith("piper_") else s[:48]


def _apply_player_name_en(text: str, p_name: str) -> str:
    if not text or p_name.strip().lower() in ("", "blue"):
        return text
    return re.sub(r"\bBlue\b", p_name, text)


def _make_scrollable_tab(parent: tk.Widget) -> tuple[tk.Frame, tk.Canvas, tk.Frame]:
    """Creates a frame containing a Canvas + vertical Scrollbar + inner Frame that stretches to width."""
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
    win.title("Publick Occurrences // Piper Wright Character, Lore & Prompt Studio")
    win.geometry("1140x730")
    win.minsize(780, 480)
    win.configure(bg="#08110B")
    if not is_standalone:
        win.attributes("-topmost", True)

    cfg_init = personas.current()
    p_name = personas.player_name().strip() or "Blue"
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
        p_name = personas.player_name().strip() or "Blue"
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
                messagebox.showerror("Load Error", f"Could not parse {src_path.name}:\n{e}", parent=win)

        cards = loaded

    _load_cards()
    default_persona_text = _read_factory_persona()

    # 1. Header Bar
    header = tk.Frame(win, bg="#0D1F14", padx=14, pady=9, highlightbackground="#26FF7E", highlightthickness=1)
    header.pack(side="top", fill="x")

    tk.Label(
        header,
        text="🗞️ PUBLICK OCCURRENCES // PIPER CHARACTER, LORE & PROMPT STUDIO",
        font=("Consolas", 12, "bold"),
        fg="#26FF7E",
        bg="#0D1F14",
    ).pack(side="left")

    status_var = tk.StringVar(value=f"Loaded {len(cards)} lore cards — hand-craft Piper safely!")
    tk.Label(
        header,
        textvariable=status_var,
        font=("Consolas", 9),
        fg="#FFD54F",
        bg="#0D1F14",
    ).pack(side="right")

    # 2. Persistent Footer Bar (packed BEFORE body so it never clips on small windows!)
    footer = tk.Frame(win, bg="#0D1F14", padx=14, pady=8, highlightbackground="#26FF7E", highlightthickness=1)
    footer.pack(side="bottom", fill="x")

    # 3. Top Tab Switcher Bar
    toolbar = tk.Frame(win, bg="#08110B", padx=14, pady=6)
    toolbar.pack(side="top", fill="x")

    # 4. Main Body Container
    body = tk.Frame(win, bg="#08110B", padx=14, pady=4)
    body.pack(side="top", fill="both", expand=True)

    # =========================================================================
    # TAB 1: LORE & MEMORY CARDS
    # =========================================================================
    cards_frame = tk.Frame(body, bg="#08110B")

    left_pane = tk.Frame(cards_frame, bg="#0D1911", width=345, highlightbackground="#1B3B26", highlightthickness=1, padx=8, pady=8)
    left_pane.pack(side="left", fill="y", padx=(0, 10))
    left_pane.pack_propagate(False)

    tk.Label(
        left_pane,
        text="MEMORY CARDS (Search & Click to Edit)",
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

    # Right Pane (Scrollable Card Editor so it never clips on low vertical heights)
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
        text="Card Title (Shown in Piper's Memory Header):",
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
        text="Category:",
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
        text="Trigger Keywords / Phrases (comma-separated words or phrases that activate this memory):",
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
        text=f"First-Person Lore & Backstory Content (Write in Piper's voice: 'I', 'my', addressing player as '{p_name}'):",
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
    # TAB 2: PERSONA & ARCHETYPE STUDIO (Scrollable)
    # =========================================================================
    persona_outer, persona_canvas, persona_inner = _make_scrollable_tab(body)

    arch_sec = tk.Frame(persona_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    arch_sec.pack(side="top", fill="x", pady=(0, 10))
    tk.Label(
        arch_sec,
        text="1. ONE-CLICK PIPER ARCHETYPE PRESETS (Sets Trait Sliders + Character Sheet)",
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
        text="2. DYNAMIC PERSONALITY TRAIT SLIDERS (0–10 — Injected Live Into Every Prompt)",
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
        tk.Label(row, text=hint_low, font=("Consolas", 8), fg="#81C784", bg="#0D1911", width=13, anchor="e").pack(side="left", padx=(0, 4))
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
        tk.Label(row, text=hint_high, font=("Consolas", 8), fg="#FFD54F", bg="#0D1911", width=15, anchor="w").pack(side="left", padx=(4, 0))
        return val_lbl

    lbl_sarc = _make_trait_slider(traits_sec, "Wit & Boston Sarcasm:", sarcasm_var, "0 Earnest", "10 Razor-Sharp")
    lbl_warm = _make_trait_slider(traits_sec, "Warmth & Emotional Openness:", warmth_var, "0 Guarded", "10 Deeply Warm")
    lbl_jour = _make_trait_slider(traits_sec, "Journalism Drive (0=Off):", journalism_var, "0 Non-Reporter", "10 Ace Gumshoe")
    lbl_aggr = _make_trait_slider(traits_sec, "Combat Grit & Boldness:", aggression_var, "0 Cautious", "10 Fierce Scrapper")

    sheet_sec = tk.Frame(persona_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    sheet_sec.pack(side="top", fill="both", expand=True)
    tk.Label(
        sheet_sec,
        text="3. CORE CHARACTER SHEET & BIOGRAPHY (persona.md / persona_custom.md — Auto-Synced & Update-Safe)",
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
            status_var.set("Loaded 'Classic Diamond City Reporter' archetype — click Save All to apply!")
        elif kind == "noir":
            sarcasm_var.set(8)
            warmth_var.set(5)
            journalism_var.set(9)
            aggression_var.set(7)
            if persona_text.get("1.0", "end").strip() == NON_REPORTER_PERSONA_EN.strip():
                persona_text.delete("1.0", "end")
                persona_text.insert("1.0", _read_factory_persona())
            status_var.set("Set trait sliders to 'Hardboiled Noir Investigator' — click Save All to apply!")
        elif kind == "friend":
            sarcasm_var.set(4)
            warmth_var.set(9)
            journalism_var.set(0)
            aggression_var.set(5)
            persona_text.delete("1.0", "end")
            persona_text.insert("1.0", NON_REPORTER_PERSONA_EN.strip())
            status_var.set("Loaded 'Warm Loyal Best Friend (Non-Reporter)' archetype — zero newspaper talk!")
        elif kind == "merc":
            sarcasm_var.set(9)
            warmth_var.set(4)
            journalism_var.set(1)
            aggression_var.set(9)
            status_var.set("Set trait sliders to 'Razor-Sharp Boston Mercenary' — click Save All to apply!")
        _sync_trait_labels()

    for b_txt, b_kind, b_fg, b_bg in (
        ("🗞️ Classic Reporter (Default)", "classic", "#08110B", "#26FF7E"),
        ("🕵️ Hardboiled Noir Gumshoe", "noir", "#FFD54F", "#13261A"),
        ("💛 Warm Best Friend (Non-Reporter)", "friend", "#81D4FA", "#13261A"),
        ("🔥 Gritty Boston Mercenary", "merc", "#FFAB91", "#13261A"),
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
    # TAB 3: PROMPT DIRECTIVES & AI TUNING (Scrollable)
    # =========================================================================
    prompt_outer, prompt_canvas, prompt_inner = _make_scrollable_tab(body)

    tune_sec = tk.Frame(prompt_inner, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
    tune_sec.pack(side="top", fill="x", pady=(0, 10))
    tk.Label(
        tune_sec,
        text="1. CONVERSATION STYLE, NICKNAME FREQUENCY & TESTING CONTROLS",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="top", fill="x", pady=(0, 6))

    row_p1 = tk.Frame(tune_sec, bg="#0D1911")
    row_p1.pack(side="top", fill="x", pady=3)
    tk.Label(row_p1, text="Player Name / Nickname:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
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

    tk.Label(row_p1, text="Nickname Frequency:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", anchor="w").pack(side="left", padx=(0, 8))
    nick_freq_var = tk.StringVar(value=str(cfg_init.get("nickname_frequency", "normal")))
    nick_menu = tk.OptionMenu(row_p1, nick_freq_var, "never", "rare", "normal", "frequent")
    nick_menu.config(font=("Consolas", 10, "bold"), bg="#13261A", fg="#26FF7E", relief="flat", highlightthickness=0, width=10)
    nick_menu["menu"].config(bg="#0D1911", fg="#26FF7E", font=("Consolas", 10))
    nick_menu.pack(side="left")

    row_p2 = tk.Frame(tune_sec, bg="#0D1911")
    row_p2.pack(side="top", fill="x", pady=3)
    tk.Label(row_p2, text="Spoken Reply Length:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    reply_len_var = tk.StringVar(value=str(cfg_init.get("reply_length", "balanced")))
    rlen_menu = tk.OptionMenu(row_p2, reply_len_var, "concise", "balanced", "detailed")
    rlen_menu.config(font=("Consolas", 10, "bold"), bg="#13261A", fg="#26FF7E", relief="flat", highlightthickness=0, width=14)
    rlen_menu["menu"].config(bg="#0D1911", fg="#26FF7E", font=("Consolas", 10))
    rlen_menu.pack(side="left", padx=(0, 16))

    ignore_rep_var = tk.BooleanVar(value=bool(cfg_init.get("ignore_repeat_questions", True)))
    tk.Checkbutton(
        row_p2,
        text="Repeat-Question Tolerance (Never complain you asked the same question earlier)",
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
    tk.Label(row_p2b, text="First Sentence Length (TTS):", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
    studio_fwords_var = tk.IntVar(value=int(cfg_init.get("first_sentence_max_words", 0)))

    def _fmt_studio_fwords(n: int) -> str:
        if n <= 0:
            return "Off (Natural)"
        if n == 1:
            return "Up to 1 word"
        return f"Up to {n} words"

    lbl_studio_fwords = tk.Label(row_p2b, text=_fmt_studio_fwords(studio_fwords_var.get()), font=("Consolas", 10, "bold"), fg="#26FF7E", bg="#0D1911", width=16)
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
    tk.Label(row_p3, text="LLM Creativity (Temperature):", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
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
        text="Live Fallout & Sim Settlements 2 Wiki Quest Lookup (Plays 'Checking my notes...' bark on uncached quest hints)",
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
    tk.Label(row_p5, text="Tagged Squad Companions:", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", width=28, anchor="w").pack(side="left")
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

    tk.Label(row_p5, text="Pinned Quest (Optional):", font=("Consolas", 10, "bold"), fg="#E8F5E9", bg="#0D1911", anchor="w").pack(side="left", padx=(0, 6))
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
        text="2. CUSTOM ROLEPLAY & SYSTEM PROMPT DIRECTIVES (Highest-Priority Author Rules)",
        font=("Consolas", 11, "bold"),
        fg="#FFD54F",
        bg="#0D1911",
        anchor="w",
    ).pack(side="left")

    def _preview_compiled_prompt() -> None:
        # Temporarily persist current prompt/trait edits only when previewing? Even cleaner: build live preview without mutating disk!
        pwin = tk.Toplevel(win)
        pwin.title("Compiled System Prompt Preview // Piper Wright AI")
        pwin.geometry("860x580")
        pwin.minsize(600, 380)
        pwin.configure(bg="#08110B")
        pwin.attributes("-topmost", True)

        phdr = tk.Frame(pwin, bg="#0D1F14", padx=12, pady=8, highlightbackground="#26FF7E", highlightthickness=1)
        phdr.pack(side="top", fill="x")
        tk.Label(
            phdr,
            text="👁️ LIVE COMPILED SYSTEM PROMPT PREVIEW (Save All to activate in-game)",
            font=("Consolas", 11, "bold"),
            fg="#26FF7E",
            bg="#0D1F14",
        ).pack(side="left")
        tk.Button(phdr, text=" Close ", font=("Consolas", 10, "bold"), fg="#08110B", bg="#26FF7E", relief="flat", command=pwin.destroy).pack(side="right")

        pwrap = tk.Frame(pwin, bg="#13261A", padx=8, pady=8)
        pwrap.pack(side="top", fill="both", expand=True)
        pscr = tk.Scrollbar(pwrap, orient="vertical", width=14)
        pscr.pack(side="right", fill="y")
        ptxt = tk.Text(pwrap, font=("Consolas", 10), bg="#0D1911", fg="#E8F5E9", wrap="word", padx=12, pady=12, yscrollcommand=pscr.set)
        ptxt.pack(side="left", fill="both", expand=True)
        pscr.config(command=ptxt.yview)

        preview_cfg = dict(personas.current())
        cur_pn = pname_studio_var.get().strip() or "Blue"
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
        sheet_now = _apply_player_name_en(persona_text.get("1.0", "end").strip(), cur_pn)
        if nick_freq_var.get() == "never":
            sheet_now = re.sub(r"- \*\*Nickname for Player\*\*:.*?\n", "", sheet_now)
        compiled_parts = [
            sheet_now,
            f"You are traveling across the Commonwealth alongside the Sole Survivor of Vault 111 ({cur_pn}).",
            "=== ACTIVE PERSONALITY & VOICE CALIBRATION ===\n" + prompt._build_trait_directives(preview_cfg, cur_pn),
        ]
        c_dir = custom_prompt_txt.get("1.0", "end").strip()
        if c_dir:
            compiled_parts.append("=== CUSTOM USER ROLEPLAY & PROMPT DIRECTIVES (HIGHEST PRIORITY) ===\n" + c_dir)
        ptxt.insert("1.0", "\n\n".join(compiled_parts))
        ptxt.configure(state="disabled")

    tk.Button(
        dir_hdr,
        text=" 👁️ Preview Compiled System Prompt ",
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
            "Write any extra instructions, relationship dynamics, speech quirks, or squad rules below. "
            "They are appended at highest priority to Piper's system prompt and preserved across mod updates."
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
        status_var.set("Added directive snippet — click Save All to activate!")

    for chip_lbl, chip_snip in (
        (
            "+ Squad Banter (Heather, Ivy & Jake)",
            "- Treat Heather Casdin, Ivy, and Jake as close squadmates; notice what they are doing and cheer them on directly in 2nd person during fights.",
        ),
        (
            "+ Quest Guide & Location Ties",
            "- Actively connect our current location to our tracked quests (including Sim Settlements 2) and offer sharp reporter hints whenever asked what to do next.",
        ),
        (
            "+ Tactical Survivalist Tone",
            "- Keep observations grounded in wasteland survival: ammo, cover, sightlines, radiation, and salvage value.",
        ),
        (
            "+ Romantic Slow-Burn Subtext",
            "- Let subtle, genuine romantic warmth show toward Blue in quiet moments without becoming overly melodramatic.",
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
        text="✕ Clear Directives",
        font=("Consolas", 9),
        fg="#FF8A80",
        bg="#1A0E0E",
        relief="flat",
        padx=8,
        pady=3,
        command=lambda: custom_prompt_txt.delete("1.0", "end"),
    ).pack(side="right")

    # =========================================================================
    # TAB 4: PERSISTENT MEMORY & VIEWS (QUEST OUTCOMES + EVOLVED OPINIONS)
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
        text="PIPER'S PERSISTENT QUEST MEMORY, FORMED OPINIONS & WORLDVIEWS",
        font=("Consolas", 11, "bold"),
        fg="#26FF7E",
        bg="#0D1911",
    ).pack(anchor="w")
    mem_meta_var = tk.StringVar(value="Reflections run quietly during Fallout 4 menus/loading screens. You can inspect or edit anytime.")
    tk.Label(
        memory_inner,
        textvariable=mem_meta_var,
        font=("Consolas", 9),
        fg="#A5D6A7",
        bg="#0D1911",
    ).pack(anchor="w", pady=(2, 8))

    mem_btn_row = tk.Frame(memory_inner, bg="#0D1911")
    mem_btn_row.pack(fill="x", pady=(0, 8))

    tk.Label(memory_inner, text="Formed Opinion of Player:", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_player_op_txt = tk.Text(memory_inner, height=3, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_player_op_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Commonwealth World Outlook:", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_world_txt = tk.Text(memory_inner, height=2, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_world_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Faction Views (one per line as 'Faction Name: Piper's view'):", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_factions_txt = tk.Text(memory_inner, height=4, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_factions_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Companion Views (one per line as 'Companion Name: Piper's view'):", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_companions_txt = tk.Text(memory_inner, height=4, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_companions_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Reporter's Field Notes / Episodic Journal (one entry per line):", font=("Consolas", 9, "bold"), fg="#FFD54F", bg="#0D1911").pack(anchor="w")
    mem_journal_txt = tk.Text(memory_inner, height=6, font=("Consolas", 10), fg="#E8F5E9", bg="#070E0A", insertbackground="#26FF7E", relief="flat", wrap="word", padx=8, pady=6)
    mem_journal_txt.pack(fill="x", pady=(2, 8))

    tk.Label(memory_inner, text="Recorded Completed Quests & Outcomes (Read-Only Log):", font=("Consolas", 9, "bold"), fg="#81C784", bg="#0D1911").pack(anchor="w")
    mem_quests_txt = tk.Text(memory_inner, height=7, font=("Consolas", 9), fg="#C8E6C9", bg="#070E0A", relief="flat", wrap="word", padx=8, pady=6, state="disabled")
    mem_quests_txt.pack(fill="both", expand=True, pady=(2, 6))

    _MEM_STATE_PATHS = (
        HERE / "state" / "piper.json",
        memory.GLOBAL_DIR / "state" / "piper_en.json",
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
        last_ref = str(st.get("last_reflection_at") or "Never")[:19].replace("T", " ")
        c_quests = st.get("completed_quests") or []
        stage_lbl = str(st.get("relationship_stage") or "Squadmate")
        flags_lbl = []
        if st.get("gift_of_gab"):
            flags_lbl.append("Gift of Gab")
        if st.get("romantic"):
            flags_lbl.append("Romanced")
        bond_extra = f" [{', '.join(flags_lbl)}]" if flags_lbl else ""
        mem_meta_var.set(
            f"Stage: {stage_lbl}{bond_extra} | Affinity: {st.get('affinity', 0)}/1000 | Reflections: {ref_cnt} | Quests: {len(c_quests)} | Companions: {len(st.get('companion_views') or {})} | Last: {last_ref}"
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
            tag = "[Saved Prior]" if q.get("baseline") else "[Live]"
            loc_s = f" @ {q['location']}" if q.get("location") else ""
            q_lines.append(f"• {tag} {q.get('title', 'Quest')} (Stage {q.get('stage', 0)}{loc_s}): {q.get('outcome', '')}")
        mem_quests_txt.config(state="normal")
        mem_quests_txt.delete("1.0", "end")
        mem_quests_txt.insert("1.0", "\n".join(q_lines) if q_lines else "(No completed quests recorded yet—play Fallout 4 to populate automatically.)")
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
            st["journal"] = j_lines[-memory.JOURNAL_PROMPT_MAX:] if j_lines else list(memory.DEFAULT_FRESH_JOURNAL_EN)
            payload = json.dumps(st, indent=2, ensure_ascii=False)
            for sp in _MEM_STATE_PATHS[:2]:
                try:
                    sp.parent.mkdir(parents=True, exist_ok=True)
                    sp.write_text(payload, encoding="utf-8")
                except OSError:
                    pass

    def _run_reflection_now_ui() -> None:
        _save_memory_tab_to_disk()
        status_var.set("🧠 Running silent reflection pass...")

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
                    ok_msg = f"🧠 Reflection updated ({res.get('ms', 0)} ms)!"
                else:
                    err_msg = str(res.get("error") or res.get("skipped") or "Skipped")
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
                    ok_msg = "🧠 Reflection updated via local LLM!"
                except Exception as exc:
                    err_msg = str(exc)

            def _done_ui() -> None:
                _refresh_memory_tab()
                if ok_msg:
                    status_var.set(ok_msg)
                else:
                    status_var.set(f"⚠️ Reflection note: {err_msg[:90]}")

            win.after(0, _done_ui)

        threading.Thread(target=_worker, daemon=True).start()

    tk.Button(
        mem_btn_row,
        text=" 🧠 Run Reflection Now (Update Views) ",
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
        text=" 🔄 Reload Dossier ",
        font=("Consolas", 9, "bold"),
        fg="#FFD54F",
        bg="#13261A",
        relief="flat",
        padx=10,
        pady=4,
        command=lambda: (_refresh_memory_tab(), status_var.set("🔄 Reloaded Piper's persistent memory dossier.")),
    ).pack(side="left", padx=(0, 8))

    tk.Button(
        mem_btn_row,
        text=" 💾 Save Memory & Views ",
        font=("Consolas", 9, "bold"),
        fg="#E8F5E9",
        bg="#1B3B26",
        relief="flat",
        padx=10,
        pady=4,
        command=lambda: (_save_memory_tab_to_disk(), _refresh_memory_tab(), status_var.set("💾 Saved Piper's edited opinions & journal!")),
    ).pack(side="left")

    _refresh_memory_tab()

    # Mousewheel routing depending on active tab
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
    # CARD LIST & CRUD LOGIC
    # =========================================================================
    def _save_current_card_to_memory() -> None:
        idx = current_idx[0]
        if 0 <= idx < len(cards):
            cur = cards[idx]
            t = title_var.get().strip() or "Untitled Memory Card"
            cat = cat_var.get() or "custom_lore"
            kws = [k.strip().lower() for k in kw_var.get().split(",") if k.strip()]
            body_txt = content_text.get("1.0", "end").strip()

            old_t = str(cur.get("title", "")).strip() or "Untitled Memory Card"
            old_cat = cur.get("category") if cur.get("category") in CARD_CATEGORIES else "custom_lore"
            old_kws = [str(k).strip().lower() for k in (cur.get("keywords_en") or cur.get("keywords") or []) if str(k).strip()]
            old_body = str(cur.get("content", "")).strip()

            if (t, cat, kws, body_txt) != (old_t, old_cat, old_kws, old_body):
                cur["title"] = t
                cur["category"] = cat
                cur["keywords"] = kws
                cur["keywords_en"] = kws
                if not cur.get("keywords_es"):
                    cur["keywords_es"] = kws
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
        kws = c.get("keywords_en") or c.get("keywords") or []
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
                    " ".join(c.get("keywords_en") or c.get("keywords") or []),
                    str(c.get("content", "")),
                ]
            ).lower()
            if not q or q in hay:
                filtered_indices.append(i)
                card_listbox.insert("end", f"{i + 1:02d}. {c.get('title', c.get('id', 'Card'))}")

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
            "title": "New Custom Piper Backstory Card",
            "keywords": ["custom", "backstory", "past"],
            "keywords_en": ["custom", "backstory", "past"],
            "keywords_es": ["personalizado", "pasado"],
            "content": f"Write Piper's memory here in first person ('I', 'my'), addressing the player as '{cur_pn}'...",
            "summary": "",
        }
        cards.append(new_card)
        _refresh_listbox(len(cards) - 1)
        status_var.set("Added new blank Lore Card — edit fields on the right and click Save All!")

    def _add_template_card(template_dict: dict, label_msg: str) -> None:
        _save_current_card_to_memory()
        search_var.set("")
        cur_pn = pname_studio_var.get().strip() or p_name
        for i, c in enumerate(cards):
            if c.get("id") == template_dict["id"]:
                _refresh_listbox(i)
                status_var.set(f"'{label_msg}' is already in the list!")
                return
        tpl = dict(template_dict)
        tpl["content"] = _apply_player_name_en(tpl["content"], cur_pn)
        tpl["summary"] = _apply_player_name_en(tpl["summary"], cur_pn)
        cards.append(tpl)
        _refresh_listbox(len(cards) - 1)
        status_var.set(f"Added '{label_msg}' preset! Click Save All to index into SQLite.")

    def _delete_card() -> None:
        idx = current_idx[0]
        if not (0 <= idx < len(cards)):
            return
        title = cards[idx].get("title", "this card")
        if messagebox.askyesno("Delete Lore Card", f"Delete '{title}'?", parent=win):
            current_idx[0] = -1
            cards.pop(idx)
            _refresh_listbox(max(0, idx - 1))
            status_var.set(f"Deleted '{title}'. Click Save All to update SQLite DB.")

    def _reset_selected_card() -> None:
        idx = current_idx[0]
        if not (0 <= idx < len(cards)):
            return
        cid = str(cards[idx].get("id") or "")
        factory_map = lore_rag.get_factory_cards_by_id()
        if cid not in factory_map:
            messagebox.showinfo(
                "Custom Card",
                "Only built-in canonical memory cards can be restored to a factory default.",
                parent=win,
            )
            return
        title = cards[idx].get("title", cid)
        if not messagebox.askyesno(
            "Reset Card to Default",
            f"Restore '{title}' back to its original factory wording?",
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
        status_var.set(f"Restored '{cards[idx].get('title', cid)}' to factory default — click Save All to apply!")

    tk.Button(
        btn_box,
        text="+ New Lore Card",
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
        text="+ Squad Preset (Heather Casdin & Ivy)",
        font=("Consolas", 9, "bold"),
        fg="#81D4FA",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=lambda: _add_template_card(HEATHER_IVY_SQUAD_TEMPLATE, "Heather Casdin & Ivy Squad Bond"),
    ).pack(side="top", fill="x", pady=2)

    tk.Button(
        btn_box,
        text="+ Squad Preset (Sim Settlements 2 & Jake)",
        font=("Consolas", 9, "bold"),
        fg="#A5D6A7",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=lambda: _add_template_card(SS2_JAKE_SQUAD_TEMPLATE, "Sim Settlements 2 & Jake Squad Bond"),
    ).pack(side="top", fill="x", pady=2)

    tk.Button(
        btn_box,
        text="+ Realism Preset (Raider Escape & DC Security)",
        font=("Consolas", 9, "bold"),
        fg="#FFD54F",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=lambda: _add_template_card(RAIDER_REALISM_TEMPLATE, "Raider Captivity & DC Security Rescue"),
    ).pack(side="top", fill="x", pady=2)

    del_reset_row = tk.Frame(btn_box, bg="#0D1911")
    del_reset_row.pack(side="top", fill="x", pady=(2, 0))
    tk.Button(
        del_reset_row,
        text="Delete Card",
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
        text="↺ Reset Card",
        font=("Consolas", 9),
        fg="#FFD54F",
        bg="#13261A",
        activebackground="#1B3B26",
        relief="flat",
        pady=3,
        command=_reset_selected_card,
    ).pack(side="left", fill="x", expand=True)

    # =========================================================================
    # TAB SWITCHER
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
        text=" 🗂️ 1. Lore & Memory Cards ",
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
        text=" 🎭 2. Persona & Archetype Studio ",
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
        text=" 🧠 3. Prompt Directives & AI Tuning ",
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
        text=" 📜 4. Memory & Views ",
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
    # SAVE ALL, CLEAR MEMORY & FACTORY RESET ACTIONS
    # =========================================================================
    def _compute_studio_fingerprint() -> str:
        live_cards = [dict(c) for c in cards]
        idx = current_idx[0]
        if 0 <= idx < len(live_cards):
            cur = live_cards[idx]
            t = title_var.get().strip() or "Untitled Memory Card"
            cat = cat_var.get() or "custom_lore"
            kws = [k.strip().lower() for k in kw_var.get().split(",") if k.strip()]
            body_txt = content_text.get("1.0", "end").strip()
            old_t = str(cur.get("title", "")).strip() or "Untitled Memory Card"
            old_cat = cur.get("category") if cur.get("category") in CARD_CATEGORIES else "custom_lore"
            old_kws = [str(k).strip().lower() for k in (cur.get("keywords_en") or cur.get("keywords") or []) if str(k).strip()]
            old_body = str(cur.get("content", "")).strip()
            if (t, cat, kws, body_txt) != (old_t, old_cat, old_kws, old_body):
                cur["title"] = t
                cur["category"] = cat
                cur["keywords"] = kws
                cur["keywords_en"] = kws
                if not cur.get("keywords_es"):
                    cur["keywords_es"] = kws
                cur["content"] = body_txt
        payload = {
            "cards": live_cards,
            "persona": persona_text.get("1.0", "end").strip(),
            "player_name": (pname_studio_var.get() or "").strip() or "Blue",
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
            new_p_name = (pname_studio_var.get() or "").strip() or "Blue"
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
                text=f"First-Person Lore & Backstory Content (Write in Piper's voice: 'I', 'my', addressing player as '{new_p_name}'):"
            )
            total_docs = save_res["indexed_docs"]
            overrides_cnt = save_res["overrides_count"]
            deleted_cnt = save_res["deleted_count"]
            saved_fingerprint[0] = _compute_studio_fingerprint()
            status_var.set(f"✅ Saved Lore ({total_docs} cards), Persona, Trait Sliders & Prompt Directives!")
            messagebox.showinfo(
                "Saved & Hot-Reloaded (Update-Safe)!",
                f"Successfully saved:\n"
                f"• {len(cards)} active lore cards ({overrides_cnt} custom/edited, {deleted_cnt} deleted default(s) hidden across updates)\n"
                f"• Core Persona & Trait Sliders (Wit={sarcasm_var.get()}, Warmth={warmth_var.get()}, Journalism={journalism_var.get()}, Grit={aggression_var.get()})\n"
                f"• Custom Prompt Directives & AI Tuning\n"
                f"• Rebuilt SQLite RAG index ({total_docs} total cards)\n\n"
                f"Piper will use your updated character configuration on her very next line!",
                parent=win,
            )
            return True
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save or re-index lore:\n{e}", parent=win)
            return False

    def _studio_clear_memory() -> None:
        if not messagebox.askyesno(
            "Clear Piper's Episodic Memory?",
            "Clear Piper's episodic journal, conversation history, and recent spoken-line cache?\n\n"
            "All your Lore Cards, Persona edits, Trait Sliders, and Prompt Directives will stay 100% intact.",
            parent=win,
        ):
            return
        memory.trigger_clear_memory(preserve_progression=True)
        _refresh_memory_tab()
        status_var.set("🧹 Cleared Piper's episodic & chat memories (Lore, Persona & Prompt preserved)!")
        messagebox.showinfo(
            "Memory Cleared!",
            "Piper's episodic & conversational memories have been cleared while preserving all your Lore, Persona, and Prompt edits.",
            parent=win,
        )

    def _studio_factory_reset() -> None:
        if not messagebox.askyesno(
            "Factory Reset Everything?",
            "Reset EVERYTHING back to factory defaults?\n\n"
            "• Clears all episodic & chat memories\n"
            "• Overwrites & restores default Lore Cards and Persona (persona.md)\n"
            "• Clears Custom Prompt Directives & resets all Trait Sliders and Settings\n\n"
            "This cannot be undone.",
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
        status_var.set("🏭 Factory Reset complete — defaults restored across Memory, Lore, Persona & Settings!")
        messagebox.showinfo(
            "Factory Reset Complete!",
            "Piper's memories, Lore Cards, Persona, Trait Sliders, Prompt Directives, and Settings have all been restored to factory defaults.",
            parent=win,
        )

    tk.Button(
        footer,
        text="💾 SAVE ALL & REBUILD AI MEMORY",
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
        text="🧹 Clear Memory (Keep Edits)",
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
        text="🏭 Factory Reset All",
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
                "Unsaved Changes",
                "You have unsaved changes in Piper's Character, Lore & Prompt Studio.\n\n"
                "Save changes before closing?",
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
