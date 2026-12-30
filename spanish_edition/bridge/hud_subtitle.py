"""HUD Integrado Pip-Boy de Subtítulos y Chat en Vivo para Piper Wright [Edición Español v1.0.0].

- Implementado 100% con librería estándar de Python + Tkinter (cero dependencias binarias externas).
- Consulta automáticamente el Área de Trabajo de Windows (`SPI_GETWORKAREA`) para que la ventana de chat y la píldora HUD jamás queden ocultas bajo la barra de tareas en monitores 1920x1080 o cualquier otra resolución.
- Todos los elementos del HUD (ventana de chat Pip-Boy Comms, píldora inferior derecha y barra de subtítulos) pueden moverse arrastrando con el ratón y guardan su posición en `bridge/state/hud_layout.json`.
"""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import queue
import threading
import time
from typing import Callable

import diag_log
import personas
import re

LAYOUT_FILE = Path(__file__).resolve().parent / "state" / "hud_layout.json"
GLOBAL_LAYOUT_FILE = personas.USER_PROFILE_DIR / "hud_layout_es.json"

_GEOM_RE = re.compile(r"^\d+x\d+\+(-?\d+)\+(-?\d+)$")


def _parse_win_xy(win, fallback_x: int, fallback_y: int) -> tuple[int, int]:
    try:
        g = win.geometry()
        m = _GEOM_RE.match(g or "")
        if m:
            return int(m.group(1)), int(m.group(2))
        return int(win.winfo_x()), int(win.winfo_y())
    except Exception:
        return fallback_x, fallback_y

HOTKEY_VK_MAP: dict[str, int] = {
    "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
    "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
    "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "INSERT": 0x2D, "INS": 0x2D, "DELETE": 0x2E, "DEL": 0x2E,
    "HOME": 0x24, "END": 0x23,
    "PAGEUP": 0x21, "PGUP": 0x21, "PAGEDOWN": 0x22, "PGDN": 0x22,
    "BACKSLASH": 0xDC, "TILDE": 0xC0, "GRAVE": 0xC0,
    "LBRACKET": 0xDB, "RBRACKET": 0xDD, "SEMICOLON": 0xBA, "SLASH": 0xBF,
    "NUMPAD0": 0x60, "NUMPAD1": 0x61, "NUMPAD2": 0x62, "NUMPAD3": 0x63,
    "NUMPAD4": 0x64, "NUMPAD5": 0x65, "NUMPAD6": 0x66, "NUMPAD7": 0x67,
    "NUMPAD8": 0x68, "NUMPAD9": 0x69,
}
HOTKEY_CYCLE = ("F8", "F7", "F9", "F10", "INSERT", "HOME", "END", "BACKSLASH")
PTT_PRESETS: tuple[tuple[str, str], ...] = (
    ("L3, F7, MOUSE4", "L3 + F7 + MOUSE4 (Sin letras — Seguro en Alt-Tab)"),
    ("L3, F7", "Solo L3 + F7"),
    ("L3, MOUSE4", "L3 + MOUSE4 (Botón lateral del ratón)"),
    ("L3, F6, MOUSE4", "L3 + F6 + MOUSE4"),
    ("F7, MOUSE4", "F7 + MOUSE4 (Solo Teclado/Ratón)"),
    ("L3, B, F7, MOUSE4", "L3 + B + F7 + MOUSE4 (Clásico, 'B' solo en FO4)"),
)


def resolve_hotkey_vk(key_name: str) -> int:
    k = (key_name or "F8").strip().upper()
    if k in HOTKEY_VK_MAP:
        return HOTKEY_VK_MAP[k]
    if k.startswith("0X"):
        try:
            return int(k, 16)
        except ValueError:
            pass
    return 0x77


def get_work_area(screen_w: int, screen_h: int) -> tuple[int, int, int, int]:
    """Devuelve (left, top, right, safe_bottom) excluyendo la barra de tareas de Windows."""
    try:
        rect = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
            w_left = max(0, int(rect.left))
            w_top = max(0, int(rect.top))
            w_right = min(screen_w, int(rect.right)) if rect.right > 0 else screen_w
            w_bottom = min(screen_h, int(rect.bottom)) if rect.bottom > 0 else screen_h
            safe_bottom = min(w_bottom - 10, screen_h - 68)
            return w_left, w_top, w_right, max(400, safe_bottom)
    except Exception:
        pass
    return 0, 0, screen_w, max(400, screen_h - 68)


def load_hud_layout() -> dict:
    local_data: dict = {}
    global_data: dict = {}
    try:
        if GLOBAL_LAYOUT_FILE.is_file():
            d = json.loads(GLOBAL_LAYOUT_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                global_data = d
    except Exception:
        pass
    try:
        if LAYOUT_FILE.is_file():
            d = json.loads(LAYOUT_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                local_data = d
    except Exception:
        pass
    merged = dict(global_data)
    merged.update(local_data)
    if merged and not LAYOUT_FILE.is_file():
        save_hud_layout(merged)
    return merged


def save_hud_layout(layout: dict) -> None:
    payload = json.dumps(layout, indent=2)
    for path in (LAYOUT_FILE, GLOBAL_LAYOUT_FILE):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(payload, encoding="utf-8")
        except Exception:
            pass


class SubtitleHUD:
    def __init__(
        self,
        enabled: bool = True,
        speaker_color: str = "#26FF7E",
        on_player_chat: Callable[[str], None] | None = None,
    ):
        self.enabled = enabled
        self.speaker_color = speaker_color
        self.on_player_chat = on_player_chat
        self._sub_queue: queue.Queue = queue.Queue()
        self._chat_queue: queue.Queue = queue.Queue()
        self._mic_queue: queue.Queue = queue.Queue()
        self._voice_ctrl = None
        self.chat_open = False
        if self.enabled:
            threading.Thread(target=self._run_tk, daemon=True).start()

    def bind_voice_controller(self, ctrl) -> None:
        self._voice_ctrl = ctrl

    def update_mic_indicator(self, state: str, text: str) -> None:
        if not self.enabled:
            return
        self._mic_queue.put((state, text))

    def show(self, speaker: str, text: str, duration_s: float | None = None) -> None:
        if not text or not self.enabled:
            return
        if duration_s is None:
            words = len(text.split())
            duration_s = max(5.0, min(16.0, words / 2.6 + 2.5))
        if personas.subtitles_enabled():
            self._sub_queue.put((speaker, text, duration_s))
        self._chat_queue.put(("piper_stream", speaker, text))

    def hide_subtitle(self) -> None:
        if self.enabled:
            self._sub_queue.put(("__hide_sub__", "", 0.0))

    def add_chat_message(self, role: str, speaker: str, text: str) -> None:
        if not self.enabled:
            return
        self._chat_queue.put((role, speaker, text))

    def open_chat(self) -> None:
        if self.enabled:
            self._chat_queue.put(("__open__", "", ""))

    def _run_tk(self) -> None:
        try:
            import tkinter as tk

            layout = load_hud_layout()

            root = tk.Tk()
            root.withdraw()
            root.overrideredirect(True)
            root.attributes("-topmost", True)
            root.attributes("-transparentcolor", "#010101")
            root.configure(bg="#010101")

            screen_w = root.winfo_screenwidth()
            screen_h = root.winfo_screenheight()
            w_left, w_top, w_right, safe_bottom = get_work_area(screen_w, screen_h)
            work_w = max(800, w_right - w_left)
            work_h = max(500, safe_bottom - w_top)

            # 1. Barra de Subtítulos In-Game (Arrastrable)
            box_w = int(work_w * 0.72)
            box_h = 165
            default_sub_x = w_left + (work_w - box_w) // 2
            default_sub_y = max(w_top + 40, safe_bottom - box_h - 46)
            sub_x = int(layout.get("sub_x", default_sub_x))
            sub_y = int(layout.get("sub_y", default_sub_y))
            sub_x = max(0, min(screen_w - 200, sub_x))
            sub_y = max(0, min(safe_bottom - 80, sub_y))
            root.geometry(f"{box_w}x{box_h}+{sub_x}+{sub_y}")

            frame = tk.Frame(
                root,
                bg="#08110B",
                highlightbackground="#26FF7E",
                highlightthickness=2,
                padx=22,
                pady=12,
                cursor="fleur",
            )
            frame.pack(expand=True)

            label = tk.Label(
                frame,
                text="",
                font=("Segoe UI Semibold", 18),
                fg="#E8F5E9",
                bg="#08110B",
                wraplength=box_w - 80,
                justify="center",
                cursor="hand2",
            )
            label.pack()

            hint_lbl = tk.Label(
                frame,
                text="[🎙️ Mantén L3 o B para hablar | F8 o Clic para Chat | Arrastra para mover]",
                font=("Consolas", 11),
                fg="#26FF7E",
                bg="#08110B",
                cursor="hand2",
            )
            hint_lbl.pack(pady=(6, 0))

            # 2. Píldora Discreta Pip-Boy Comms (Arrastrable + Sobre la Barra de Tareas)
            pill_win = tk.Toplevel(root)
            pill_win.overrideredirect(True)
            pill_win.attributes("-topmost", True)
            pill_win.attributes("-alpha", 0.88)
            pill_win.configure(bg="#26FF7E", padx=1, pady=1)
            pill_w = 435
            pill_h = 34
            default_pill_x = max(w_left + 20, w_right - pill_w - 28)
            default_pill_y = max(w_top + 20, safe_bottom - pill_h - 8)
            pill_x = int(layout.get("pill_x", default_pill_x))
            pill_y = int(layout.get("pill_y", default_pill_y))
            pill_x = max(0, min(screen_w - pill_w, pill_x))
            pill_y = max(0, min(safe_bottom - pill_h, pill_y))
            pill_win.geometry(f"{pill_w}x{pill_h}+{pill_x}+{pill_y}")

            pill_inner = tk.Frame(pill_win, bg="#08110B", padx=8, pady=4, cursor="fleur")
            pill_inner.pack(fill="both", expand=True)

            pill_lbl = tk.Label(
                pill_inner,
                text="✥ PIP-BOY: PIPER [F8] | 🎙️ Hablar: Mantén [L3 o B]",
                font=("Consolas", 10, "bold"),
                fg="#26FF7E",
                bg="#08110B",
                cursor="hand2",
            )
            pill_lbl.pack(side="left", fill="x", expand=True)

            pill_dismissed = not bool(layout.get("show_pill", True))
            if pill_dismissed:
                pill_win.withdraw()

            def _dismiss_pill() -> None:
                nonlocal pill_dismissed
                pill_dismissed = True
                layout["show_pill"] = False
                save_hud_layout(layout)
                pill_win.withdraw()

            pill_close = tk.Label(
                pill_inner,
                text=" × ",
                font=("Consolas", 10, "bold"),
                fg="#81C784",
                bg="#08110B",
                cursor="hand2",
            )
            pill_close.pack(side="right")
            pill_close.bind("<Button-1>", lambda e: _dismiss_pill())

            # 3. Ventana de Chat Pip-Boy HUD (Sobre la barra de tareas + Movible y Persistente)
            chat_win = tk.Toplevel(root)
            chat_win.title("HUD Pip-Boy Comms // Piper Wright (Publick Occurrences) — Arrastra aquí o en la barra verde para mover")
            chat_win.withdraw()
            chat_win.overrideredirect(False)
            chat_win.attributes("-topmost", True)
            chat_win.attributes("-alpha", 0.94)
            chat_win.configure(bg="#26FF7E", padx=2, pady=2)

            cfg_p = personas.current()
            compact_mode = bool(layout.get("compact_mode", True))
            auto_hide_on_send = bool(layout.get("auto_hide_on_send", True))
            minimal_mode = bool(cfg_p.get("minimal_input_mode", False))
            prerecorded_barks = personas.use_prerecorded_barks()
            ingame_fuz_enabled = personas.ingame_fuz_audio_enabled()
            subs_enabled = personas.subtitles_enabled()
            p_display_name = personas.player_name()
            hotkey_name = str(cfg_p.get("chat_hotkey") or "F8").strip().upper()
            font_size = int(layout.get("font_size", 16))

            def _default_chat_coords(is_compact: bool, is_minimal: bool = False) -> tuple[int, int, int, int]:
                if is_minimal:
                    c_w = int(work_w * 0.56)
                    c_h = 58
                    c_x = w_left + (work_w - c_w) // 2
                    c_y = max(w_top + 60, safe_bottom - 140)
                    return c_w, c_h, max(0, c_x), max(0, c_y)
                if is_compact:
                    c_w = int(work_w * 0.66)
                    c_h = max(270, int(work_h * 0.30))
                    c_x = w_left + (work_w - c_w) // 2
                    c_y = min(w_top + int(work_h * 0.54), safe_bottom - c_h - 48)
                else:
                    c_w = int(work_w * 0.72)
                    c_h = max(380, int(work_h * 0.52))
                    c_x = w_left + (work_w - c_w) // 2
                    c_y = min(w_top + int(work_h * 0.22), safe_bottom - c_h - 48)
                return c_w, c_h, max(0, c_x), max(0, c_y)

            def _apply_hud_geometry(reset_pos: bool = False) -> None:
                c_w, c_h, def_x, def_y = _default_chat_coords(compact_mode, minimal_mode)
                if reset_pos:
                    layout.pop("chat_x", None)
                    layout.pop("chat_y", None)
                    layout["pill_x"] = default_pill_x
                    layout["pill_y"] = default_pill_y
                    layout["sub_x"] = default_sub_x
                    layout["sub_y"] = default_sub_y
                    pill_win.geometry(f"{pill_w}x{pill_h}+{default_pill_x}+{default_pill_y}")
                    root.geometry(f"{box_w}x{box_h}+{default_sub_x}+{default_sub_y}")
                    save_hud_layout(layout)
                cx = int(layout.get("chat_x", def_x))
                cy = int(layout.get("chat_y", def_y))
                cx = max(0, min(screen_w - 160, cx))
                if "chat_y" in layout:
                    cy = max(0, min(screen_h - 60, cy))
                else:
                    cy = max(0, min(safe_bottom - c_h - 42, cy))
                chat_win.geometry(f"{c_w}x{c_h}+{cx}+{cy}")

            _apply_hud_geometry()

            inner = tk.Frame(chat_win, bg="#08110B", padx=18, pady=12)
            inner.pack(fill="both", expand=True)

            header = tk.Frame(inner, bg="#0D1F14", padx=10, pady=6, cursor="fleur")
            header.pack(side="top", fill="x", pady=(0, 8))

            title_lbl = tk.Label(
                header,
                text="✥ PIP-BOY COMMS // PIPER WRIGHT (Arrastra para Mover)",
                font=("Consolas", 11, "bold"),
                fg="#26FF7E",
                bg="#0D1F14",
                cursor="fleur",
            )
            title_lbl.pack(side="left")

            drag_state = {"x": 0, "y": 0, "nx": None, "ny": None}
            configure_save_after = [None]
            suppress_configure_until = [0.0]

            def _start_drag(event) -> None:
                cx, cy = _parse_win_xy(chat_win, chat_win.winfo_x(), chat_win.winfo_y())
                drag_state["x"] = event.x_root - cx
                drag_state["y"] = event.y_root - cy
                drag_state["nx"] = cx
                drag_state["ny"] = cy

            def _do_drag(event) -> None:
                nx = max(0, min(screen_w - 160, event.x_root - drag_state["x"]))
                ny = max(0, min(screen_h - 60, event.y_root - drag_state["y"]))
                drag_state["nx"] = int(nx)
                drag_state["ny"] = int(ny)
                layout["chat_x"] = int(nx)
                layout["chat_y"] = int(ny)
                chat_win.geometry(f"+{nx}+{ny}")

            def _end_drag(event) -> None:
                if drag_state["nx"] is not None and drag_state["ny"] is not None:
                    layout["chat_x"] = int(drag_state["nx"])
                    layout["chat_y"] = int(drag_state["ny"])
                else:
                    cx, cy = _parse_win_xy(chat_win, chat_win.winfo_x(), chat_win.winfo_y())
                    layout["chat_x"] = cx
                    layout["chat_y"] = cy
                save_hud_layout(layout)

            def _on_chat_configure(event) -> None:
                if event.widget is not chat_win:
                    return
                if not self.chat_open or time.monotonic() < suppress_configure_until[0]:
                    return
                try:
                    if not chat_win.winfo_viewable() or chat_win.state() != "normal":
                        return
                    cx, cy = _parse_win_xy(chat_win, layout.get("chat_x", 0), layout.get("chat_y", 0))
                    if cx <= -30000 or cy <= -30000:
                        return
                    if layout.get("chat_x") != cx or layout.get("chat_y") != cy:
                        layout["chat_x"] = cx
                        layout["chat_y"] = cy
                        if configure_save_after[0] is not None:
                            try:
                                root.after_cancel(configure_save_after[0])
                            except Exception:
                                pass
                        configure_save_after[0] = root.after(220, lambda: save_hud_layout(layout))
                except Exception:
                    pass

            chat_win.bind("<Configure>", _on_chat_configure)

            for drag_w in (header, title_lbl):
                drag_w.bind("<ButtonPress-1>", _start_drag)
                drag_w.bind("<B1-Motion>", _do_drag)
                drag_w.bind("<ButtonRelease-1>", _end_drag)

            input_frame = tk.Frame(
                inner,
                bg="#13261A",
                highlightbackground="#26FF7E",
                highlightthickness=2,
                padx=14,
                pady=8,
            )
            input_frame.pack(side="bottom", fill="x", pady=(6, 4))

            prompt_lbl = tk.Label(
                input_frame,
                text=f"{p_display_name.upper()} > ",
                font=("Consolas", font_size, "bold"),
                fg="#FFD54F",
                bg="#13261A",
            )
            prompt_lbl.pack(side="left")

            entry = tk.Entry(
                input_frame,
                font=("Segoe UI Semibold", font_size),
                bg="#13261A",
                fg="#FFFFFF",
                insertbackground="#26FF7E",
                relief="flat",
            )
            entry.pack(side="left", fill="x", expand=True, ipady=6)

            def _ptt_tag() -> str:
                if self._voice_ctrl is not None and getattr(self._voice_ctrl, "ptt_label", ""):
                    return str(self._voice_ctrl.ptt_label)
                return "L3 o F7"

            btn_ptt_hold = tk.Label(
                input_frame,
                text=f" 🎙️ Mantener para Hablar [{_ptt_tag()}] ",
                font=("Consolas", 10, "bold"),
                fg="#08110B",
                bg="#26FF7E",
                padx=8,
                pady=4,
                cursor="hand2",
            )
            btn_ptt_hold.pack(side="right", padx=(8, 0))

            def _ptt_btn_press(event=None) -> None:
                if self._voice_ctrl is not None:
                    if self._voice_ctrl.mode == "off":
                        self._voice_ctrl.set_mode("ptt")
                    self._voice_ctrl.set_manual_ptt(True)
                btn_ptt_hold.config(text=" 🔴 ESCUCHANDO... (Suelta para enviar) ", fg="#FFFFFF", bg="#D32F2F")

            def _ptt_btn_release(event=None) -> None:
                if self._voice_ctrl is not None:
                    self._voice_ctrl.set_manual_ptt(False)
                btn_ptt_hold.config(text=f" 🎙️ Mantener para Hablar [{_ptt_tag()}] ", fg="#08110B", bg="#26FF7E")

            btn_ptt_hold.bind("<ButtonPress-1>", _ptt_btn_press)
            btn_ptt_hold.bind("<ButtonRelease-1>", _ptt_btn_release)

            status_var = tk.StringVar(
                value=f"● HUD Activo — Escribe y pulsa ENTER, o mantén [{_ptt_tag()}] para hablar por micrófono."
            )
            status_lbl = tk.Label(
                inner,
                textvariable=status_var,
                font=("Consolas", 10),
                fg="#69F0AE",
                bg="#08110B",
                anchor="w",
                cursor="fleur",
            )
            status_lbl.pack(side="bottom", fill="x", pady=(2, 2))
            status_lbl.bind("<ButtonPress-1>", _start_drag)
            status_lbl.bind("<B1-Motion>", _do_drag)
            status_lbl.bind("<ButtonRelease-1>", _end_drag)

            history_frame = tk.Frame(
                inner,
                bg="#0D1911",
                highlightbackground="#1B3B26",
                highlightthickness=1,
            )
            history_frame.pack(side="top", fill="both", expand=True, pady=(0, 4))

            scrollbar = tk.Scrollbar(
                history_frame,
                bg="#0D1911",
                troughcolor="#08110B",
                relief="flat",
                width=14,
            )
            scrollbar.pack(side="right", fill="y")

            history = tk.Text(
                history_frame,
                font=("Segoe UI", font_size),
                bg="#0D1911",
                fg="#E8F5E9",
                insertbackground="#26FF7E",
                relief="flat",
                padx=14,
                pady=10,
                wrap="word",
                height=4,
                spacing1=3,
                spacing3=4,
                yscrollcommand=scrollbar.set,
                state="disabled",
            )
            history.pack(side="left", fill="both", expand=True)
            scrollbar.config(command=history.yview)

            def _apply_font_size(new_size: int) -> None:
                nonlocal font_size
                font_size = max(12, min(30, new_size))
                layout["font_size"] = font_size
                save_hud_layout(layout)
                prompt_lbl.config(font=("Consolas", font_size, "bold"))
                entry.config(font=("Segoe UI Semibold", font_size))
                history.config(font=("Segoe UI", font_size))
                history.tag_config("player_tag", foreground="#FFD54F", font=("Segoe UI Bold", font_size))
                history.tag_config("player_msg", foreground="#FFF8E1", font=("Segoe UI", font_size))
                history.tag_config("piper_tag", foreground="#26FF7E", font=("Segoe UI Bold", font_size))
                history.tag_config("piper_msg", foreground="#E8F5E9", font=("Segoe UI", font_size))
                history.tag_config("sys_msg", foreground="#81C784", font=("Consolas", max(11, font_size - 3), "italic"))
                history.see("end")

            _apply_font_size(font_size)

            last_game_hwnd = [0]
            settings_win_ref: list = [None]
            ui_sync_callbacks: list[Callable[[], None]] = []

            def _get_chat_hwnd() -> int:
                try:
                    user32 = ctypes.windll.user32
                    wid = chat_win.winfo_id()
                    return user32.GetAncestor(wid, 2) or user32.GetParent(wid) or wid
                except Exception:
                    return chat_win.winfo_id()

            def _record_game_hwnd() -> None:
                try:
                    user32 = ctypes.windll.user32
                    fo4 = user32.FindWindowW("Fallout4", None)
                    if fo4:
                        last_game_hwnd[0] = fo4
                        return
                    fg = user32.GetForegroundWindow()
                    chat_hwnd = _get_chat_hwnd()
                    if fg and fg not in (chat_hwnd, root.winfo_id(), pill_win.winfo_id()):
                        last_game_hwnd[0] = fg
                except Exception:
                    pass

            def _restore_game_focus() -> None:
                try:
                    user32 = ctypes.windll.user32
                    kernel32 = ctypes.windll.kernel32
                    target = user32.FindWindowW("Fallout4", None) or last_game_hwnd[0]
                    if not target:
                        return
                    fg = user32.GetForegroundWindow()
                    fg_tid = user32.GetWindowThreadProcessId(fg, None) if fg else 0
                    cur_tid = kernel32.GetCurrentThreadId()
                    attached = False
                    if fg_tid and cur_tid and fg_tid != cur_tid:
                        attached = bool(user32.AttachThreadInput(fg_tid, cur_tid, True))
                    user32.ShowWindow(target, 5)
                    user32.BringWindowToTop(target)
                    user32.SetForegroundWindow(target)
                    if attached:
                        user32.AttachThreadInput(fg_tid, cur_tid, False)
                except Exception:
                    pass

            def _focus_entry(event=None) -> None:
                try:
                    user32 = ctypes.windll.user32
                    kernel32 = ctypes.windll.kernel32
                    _record_game_hwnd()
                    try:
                        if chat_win.state() == "iconic":
                            chat_win.state("normal")
                    except Exception:
                        pass
                    chat_win.deiconify()
                    chat_win.attributes("-topmost", False)
                    chat_win.attributes("-topmost", True)
                    chat_win.lift()
                    chat_hwnd = _get_chat_hwnd()
                    fg = user32.GetForegroundWindow()
                    fg_tid = user32.GetWindowThreadProcessId(fg, None) if fg else 0
                    cur_tid = kernel32.GetCurrentThreadId()
                    try:
                        user32.AllowSetForegroundWindow(-1)
                        user32.keybd_event(0x12, 0, 2, 0)
                    except Exception:
                        pass
                    attached = False
                    if fg_tid and cur_tid and fg_tid != cur_tid:
                        attached = bool(user32.AttachThreadInput(fg_tid, cur_tid, True))
                    if user32.IsIconic(chat_hwnd):
                        user32.ShowWindow(chat_hwnd, 9)
                    user32.ShowWindow(chat_hwnd, 5)
                    user32.SetWindowPos(chat_hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)
                    user32.BringWindowToTop(chat_hwnd)
                    try:
                        user32.SwitchToThisWindow(chat_hwnd, True)
                    except Exception:
                        pass
                    user32.SetForegroundWindow(chat_hwnd)
                    if attached:
                        user32.AttachThreadInput(fg_tid, cur_tid, False)
                    chat_win.focus_force()
                    entry.focus_set()
                    entry.focus_force()
                    entry.icursor("end")
                    sw = settings_win_ref[0]
                    if sw is not None and sw.winfo_exists():
                        sw.lift()
                except Exception:
                    try:
                        chat_win.lift()
                        chat_win.focus_force()
                        entry.focus_set()
                        entry.focus_force()
                    except Exception:
                        pass

            def _save_current_chat_pos() -> None:
                try:
                    if self.chat_open and chat_win.winfo_viewable():
                        cx, cy = _parse_win_xy(chat_win, layout.get("chat_x", 0), layout.get("chat_y", 0))
                        if cx > -30000 and cy > -30000:
                            layout["chat_x"] = cx
                            layout["chat_y"] = cy
                            save_hud_layout(layout)
                except Exception:
                    pass

            def _show_chat(event=None) -> None:
                _record_game_hwnd()
                suppress_configure_until[0] = time.monotonic() + 0.40
                self.chat_open = True
                try:
                    import lip_sync
                    lip_sync.pulse_orient_to_player()
                except Exception:
                    pass
                root.withdraw()
                try:
                    chat_win.state("normal")
                except Exception:
                    pass
                _apply_hud_geometry()
                chat_win.deiconify()
                _apply_hud_geometry()
                chat_win.attributes("-topmost", False)
                chat_win.attributes("-topmost", True)
                chat_win.lift()
                _focus_entry()
                chat_win.after(60, _focus_entry)
                chat_win.after(180, _focus_entry)
                chat_win.after(350, _focus_entry)

            def _hide_chat(event=None) -> None:
                _save_current_chat_pos()
                self.chat_open = False
                try:
                    sw = settings_win_ref[0]
                    if sw is not None and sw.winfo_exists():
                        sw.destroy()
                except Exception:
                    pass
                chat_win.withdraw()
                if not pill_dismissed:
                    pill_win.deiconify()
                    pill_win.lift()
                _restore_game_focus()

            def _notify_ui_sync() -> None:
                for cb in list(ui_sync_callbacks):
                    try:
                        cb()
                    except Exception:
                        pass

            def _toggle_compact() -> None:
                nonlocal compact_mode
                _save_current_chat_pos()
                compact_mode = not compact_mode
                layout["compact_mode"] = compact_mode
                save_hud_layout(layout)
                _apply_hud_geometry()
                _notify_ui_sync()
                _focus_entry()

            def _toggle_auto_hide() -> None:
                nonlocal auto_hide_on_send
                auto_hide_on_send = not auto_hide_on_send
                layout["auto_hide_on_send"] = auto_hide_on_send
                save_hud_layout(layout)
                _notify_ui_sync()
                _focus_entry()

            def _open_lore_gui() -> None:
                try:
                    from lore_editor import open_lore_editor
                    open_lore_editor(parent=root)
                except Exception as e:
                    print(f"[LoreEditor] Error: {e}", flush=True)

            def _toggle_barks_mode() -> None:
                nonlocal prerecorded_barks
                prerecorded_barks = not prerecorded_barks
                try:
                    personas.save_user_override("use_prerecorded_barks", "yes" if prerecorded_barks else "no")
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _toggle_ingame_fuz() -> None:
                nonlocal ingame_fuz_enabled
                ingame_fuz_enabled = not ingame_fuz_enabled
                try:
                    personas.save_user_override("ingame_fuz_audio", "yes" if ingame_fuz_enabled else "no")
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _toggle_fuz_streaming() -> None:
                cur_fs = personas.fuz_clause_streaming_enabled()
                try:
                    personas.save_user_override("fuz_clause_streaming", "no" if cur_fs else "yes")
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _toggle_2d_fallback() -> None:
                cur_2d = personas.allow_2d_voice_fallback()
                try:
                    personas.save_user_override("allow_2d_voice_fallback", "no" if cur_2d else "yes")
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _cycle_lip_sync_mode() -> None:
                order = ("chat_only", "waveform", "non_combat")
                cur_lm = personas.lip_sync_mode()
                nxt = order[(order.index(cur_lm) + 1) % len(order)] if cur_lm in order else "chat_only"
                try:
                    personas.save_user_override("lip_sync_mode", nxt)
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _cycle_cinematic_mode() -> None:
                order = ("cinematic", "expressions", "off")
                cur_cm = personas.cinematic_dialogue_mode()
                nxt = order[(order.index(cur_cm) + 1) % len(order)] if cur_cm in order else "cinematic"
                try:
                    personas.save_user_override("cinematic_dialogue_mode", nxt)
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _toggle_teleport_direct_reply() -> None:
                cur_tp = personas.teleport_for_direct_reply()
                try:
                    personas.save_user_override("teleport_for_direct_reply", "no" if cur_tp else "yes")
                except Exception:
                    pass
                _notify_ui_sync()
                _focus_entry()

            def _toggle_subtitles() -> None:
                nonlocal subs_enabled
                subs_enabled = not subs_enabled
                try:
                    personas.save_user_override("subtitles_enabled", "yes" if subs_enabled else "no")
                except Exception:
                    pass
                if not subs_enabled:
                    root.withdraw()
                btn_subs.config(
                    text=" 💬 Subtítulos: SÍ " if subs_enabled else " 🔇 Subtítulos: NO (Solo Voz) ",
                    fg="#26FF7E" if subs_enabled else "#FF8A80",
                    bg="#13261A" if subs_enabled else "#2E1616",
                )
                _notify_ui_sync()
                _focus_entry()

            def _toggle_pill_visibility() -> None:
                nonlocal pill_dismissed
                pill_dismissed = not pill_dismissed
                layout["show_pill"] = not pill_dismissed
                save_hud_layout(layout)
                if pill_dismissed:
                    pill_win.withdraw()
                elif not self.chat_open:
                    pill_win.deiconify()
                    pill_win.lift()
                _notify_ui_sync()

            def _cycle_hotkey() -> None:
                nonlocal hotkey_name
                try:
                    idx = HOTKEY_CYCLE.index(hotkey_name)
                    hotkey_name = HOTKEY_CYCLE[(idx + 1) % len(HOTKEY_CYCLE)]
                except ValueError:
                    hotkey_name = HOTKEY_CYCLE[0]
                try:
                    personas.save_user_override("chat_hotkey", hotkey_name)
                except Exception:
                    pass
                hint_lbl.config(
                    text=f"[Clic para abrir Chat Pip-Boy | Arrastra para mover | {hotkey_name} o Favoritos '[COMUNICADOR PIPER]']"
                )
                _notify_ui_sync()
                _focus_entry()

            btn_restore_full = tk.Button(
                input_frame,
                text=" HUD Completo ",
                font=("Consolas", 9, "bold"),
                fg="#26FF7E",
                bg="#0D1F14",
                activebackground="#1B3B26",
                relief="flat",
            )

            def _apply_minimal_mode() -> None:
                if minimal_mode:
                    chat_win.overrideredirect(True)
                    header.pack_forget()
                    status_lbl.pack_forget()
                    history_frame.pack_forget()
                    inner.configure(padx=4, pady=4)
                    input_frame.pack_configure(pady=(0, 0))
                    btn_restore_full.pack(side="right", padx=(6, 0))
                else:
                    btn_restore_full.pack_forget()
                    chat_win.overrideredirect(False)
                    inner.configure(padx=18, pady=12)
                    header.pack(side="top", fill="x", pady=(0, 8))
                    input_frame.pack(side="bottom", fill="x", pady=(6, 4))
                    status_lbl.pack(side="bottom", fill="x", pady=(2, 2))
                    history_frame.pack(side="top", fill="both", expand=True, pady=(0, 4))
                _apply_hud_geometry()
                _notify_ui_sync()

            def _toggle_minimal_mode() -> None:
                nonlocal minimal_mode
                _save_current_chat_pos()
                minimal_mode = not minimal_mode
                try:
                    personas.save_user_override("minimal_input_mode", "yes" if minimal_mode else "no")
                except Exception:
                    pass
                _apply_minimal_mode()
                _focus_entry()

            btn_restore_full.config(command=_toggle_minimal_mode)

            def _cycle_mic_mode() -> None:
                if self._voice_ctrl is not None:
                    new_m = self._voice_ctrl.cycle_mode()
                    if new_m == "ptt":
                        btn_mic_mode.config(text=f" 🎙️ Mic: PTT [{_ptt_tag()}] ", fg="#08110B", bg="#26FF7E")
                    elif new_m == "vad":
                        btn_mic_mode.config(text=" 🎙️ Mic: Manos Libres ", fg="#08110B", bg="#FFD54F")
                    else:
                        btn_mic_mode.config(text=" 🎙️ Mic: OFF ", fg="#81C784", bg="#13261A")
                _notify_ui_sync()
                _focus_entry()

            def _open_settings_gui() -> None:
                from tkinter import messagebox
                import memory

                existing = settings_win_ref[0]
                try:
                    if existing is not None and existing.winfo_exists():
                        existing.deiconify()
                        existing.lift()
                        existing.focus_force()
                        return
                except Exception:
                    pass

                swin = tk.Toplevel(root)
                settings_win_ref[0] = swin
                swin.title("Publick Occurrences // Ajustes de HUD, Voz y Memoria Pip-Boy")
                swin.geometry("780x640")
                swin.minsize(620, 400)
                swin.configure(bg="#08110B")
                swin.attributes("-topmost", True)

                s_header = tk.Frame(swin, bg="#0D1F14", padx=14, pady=10, highlightbackground="#26FF7E", highlightthickness=1)
                s_header.pack(side="top", fill="x")
                tk.Label(
                    s_header,
                    text="⚙️ PIP-BOY COMMS // AJUSTES DE HUD, AUDIO, IA Y MEMORIA",
                    font=("Consolas", 12, "bold"),
                    fg="#26FF7E",
                    bg="#0D1F14",
                ).pack(side="left")

                s_status_var = tk.StringVar(value="Desplázate abajo para Ajustes IA, Borrar Memoria y Reset de Fábrica.")
                tk.Label(
                    s_header,
                    textvariable=s_status_var,
                    font=("Consolas", 9),
                    fg="#FFD54F",
                    bg="#0D1F14",
                ).pack(side="right")

                # Barra inferior fija empaquetada ANTES del contenedor desplazable para que nunca se recorte
                s_footer = tk.Frame(swin, bg="#0D1F14", padx=14, pady=8, highlightbackground="#26FF7E", highlightthickness=1)
                s_footer.pack(side="bottom", fill="x")
                tk.Button(
                    s_footer,
                    text=" ✓ LISTO / CERRAR AJUSTES ",
                    font=("Consolas", 11, "bold"),
                    fg="#08110B",
                    bg="#26FF7E",
                    activebackground="#69F0AE",
                    relief="flat",
                    padx=16,
                    pady=4,
                    command=swin.destroy,
                ).pack(side="right")
                tk.Button(
                    s_footer,
                    text=" 🎭 Abrir Estudio de Lore, Persona y Prompt ",
                    font=("Consolas", 10, "bold"),
                    fg="#FFD54F",
                    bg="#13261A",
                    activebackground="#1B3B26",
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_open_lore_gui,
                ).pack(side="left")

                # Contenedor vertical desplazable (barra de desplazamiento + rueda del ratón)
                s_scroll_wrap = tk.Frame(swin, bg="#08110B")
                s_scroll_wrap.pack(side="top", fill="both", expand=True)

                s_vscroll = tk.Scrollbar(
                    s_scroll_wrap,
                    orient="vertical",
                    bg="#0D1F14",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    width=16,
                )
                s_vscroll.pack(side="right", fill="y")

                s_canvas = tk.Canvas(
                    s_scroll_wrap,
                    bg="#08110B",
                    highlightthickness=0,
                    bd=0,
                    yscrollcommand=s_vscroll.set,
                )
                s_canvas.pack(side="left", fill="both", expand=True)
                s_vscroll.config(command=s_canvas.yview)

                s_body = tk.Frame(s_canvas, bg="#08110B", padx=16, pady=10)
                s_canvas_win = s_canvas.create_window((0, 0), window=s_body, anchor="nw")

                def _on_sbody_conf(_event=None) -> None:
                    if s_canvas.winfo_exists():
                        s_canvas.configure(scrollregion=s_canvas.bbox("all"))

                def _on_scanvas_conf(event) -> None:
                    if s_canvas.winfo_exists():
                        s_canvas.itemconfig(s_canvas_win, width=event.width)

                s_body.bind("<Configure>", _on_sbody_conf)
                s_canvas.bind("<Configure>", _on_scanvas_conf)

                def _on_settings_wheel(event) -> None:
                    if s_canvas.winfo_exists() and getattr(event, "delta", 0):
                        step = -1 if event.delta > 0 else 1
                        s_canvas.yview_scroll(step * max(1, abs(int(event.delta)) // 120), "units")

                swin.bind("<MouseWheel>", _on_settings_wheel)

                def _make_section(title_txt: str) -> tk.Frame:
                    sec = tk.Frame(s_body, bg="#0D1911", highlightbackground="#1B3B26", highlightthickness=1, padx=14, pady=10)
                    sec.pack(side="top", fill="x", pady=(0, 10))
                    tk.Label(
                        sec,
                        text=title_txt,
                        font=("Consolas", 11, "bold"),
                        fg="#FFD54F",
                        bg="#0D1911",
                        anchor="w",
                    ).pack(side="top", fill="x", pady=(0, 6))
                    return sec

                # --- SECCIÓN 1: SUBTÍTULOS, AUDIO Y DESLIZADORES DE VOZ ---
                sec_audio = _make_section("1. SUBTÍTULOS, AUDIO DE VOZ Y SINCRONIZACIÓN LABIAL")
                row_sub = tk.Frame(sec_audio, bg="#0D1911")
                row_sub.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_sub,
                    text="Subtítulos en Pantalla:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_subs = tk.Button(
                    row_sub,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_subtitles,
                )
                s_btn_subs.pack(side="left", fill="x", expand=True)

                row_pill = tk.Frame(sec_audio, bg="#0D1911")
                row_pill.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_pill,
                    text="Pastilla HUD (Abajo Derecha):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_pill = tk.Button(
                    row_pill,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_pill_visibility,
                )
                s_btn_pill.pack(side="left", fill="x", expand=True)

                row_barks = tk.Frame(sec_audio, bg="#0D1911")
                row_barks.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_barks,
                    text="Frases de Combate y Afinidad:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_barks = tk.Button(
                    row_barks,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_barks_mode,
                )
                s_btn_barks.pack(side="left", fill="x", expand=True)

                row_fuz = tk.Frame(sec_audio, bg="#0D1911")
                row_fuz.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_fuz,
                    text="Audio 3D FUZ en Juego (xWMA):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_fuz = tk.Button(
                    row_fuz,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_ingame_fuz,
                )
                s_btn_fuz.pack(side="left", fill="x", expand=True)

                row_fuz_stream = tk.Frame(sec_audio, bg="#0D1911")
                row_fuz_stream.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_fuz_stream,
                    text="Streaming por Frases FUZ 3D:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_fuz_stream = tk.Button(
                    row_fuz_stream,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_fuz_streaming,
                )
                s_btn_fuz_stream.pack(side="left", fill="x", expand=True)

                row_2d_fb = tk.Frame(sec_audio, bg="#0D1911")
                row_2d_fb.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_2d_fb,
                    text="Respaldo Audio 2D (Si 3D Ocupado):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_2d_fb = tk.Button(
                    row_2d_fb,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_2d_fallback,
                )
                s_btn_2d_fb.pack(side="left", fill="x", expand=True)

                row_lip_mode = tk.Frame(sec_audio, bg="#0D1911")
                row_lip_mode.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_lip_mode,
                    text="Modo Lip-Sync 3D (Velocidad):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_lip_mode = tk.Button(
                    row_lip_mode,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_cycle_lip_sync_mode,
                )
                s_btn_lip_mode.pack(side="left", fill="x", expand=True)

                row_cin_mode = tk.Frame(sec_audio, bg="#0D1911")
                row_cin_mode.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_cin_mode,
                    text="Respuestas Directas (Cinemática):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_cin_mode = tk.Button(
                    row_cin_mode,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_cycle_cinematic_mode,
                )
                s_btn_cin_mode.pack(side="left", fill="x", expand=True)

                row_tp_mode = tk.Frame(sec_audio, bg="#0D1911")
                row_tp_mode.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_tp_mode,
                    text="Posición en Chat Directo:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_tp_mode = tk.Button(
                    row_tp_mode,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_teleport_direct_reply,
                )
                s_btn_tp_mode.pack(side="left", fill="x", expand=True)

                row_fwords = tk.Frame(sec_audio, bg="#0D1911")
                row_fwords.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_fwords,
                    text="Longitud 1.ª Frase (TTS):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                fwords_var = tk.IntVar(value=int(personas.current().get("first_sentence_max_words", 0)))

                def _fmt_fwords(n: int) -> str:
                    if n <= 0:
                        return "Auto (Natural)"
                    if n == 1:
                        return "Hasta 1 palabra"
                    return f"Hasta {n} palabras"

                s_lbl_fwords = tk.Label(
                    row_fwords,
                    text=_fmt_fwords(fwords_var.get()),
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=18,
                )
                s_lbl_fwords.pack(side="right", padx=(6, 0))

                def _save_fwords_slider(_e=None) -> None:
                    nw = int(fwords_var.get())
                    s_lbl_fwords.config(text=_fmt_fwords(nw))
                    try:
                        personas.save_user_override("first_sentence_max_words", str(nw))
                    except Exception:
                        pass
                    _notify_ui_sync()
                    if nw > 0:
                        s_status_var.set(f"Primera frase ajustada a {_fmt_fwords(nw)} (de 1 a {nw} palabras con variedad natural + TTS rápido).")
                    else:
                        s_status_var.set("Primera frase en modo Auto (longitud natural sin límite fijo).")

                fwords_scale = tk.Scale(
                    row_fwords,
                    from_=0,
                    to=15,
                    resolution=1,
                    orient="horizontal",
                    variable=fwords_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_fwords.config(text=_fmt_fwords(int(float(v)))),
                )
                fwords_scale.pack(side="left", fill="x", expand=True)
                fwords_scale.bind("<ButtonRelease-1>", _save_fwords_slider)

                row_vol = tk.Frame(sec_audio, bg="#0D1911")
                row_vol.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_vol,
                    text="Volumen de Voz TTS de Piper:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                vol_var = tk.IntVar(value=int(round(float(personas.current().get("voice_volume", 0.80)) * 100)))
                s_lbl_vol = tk.Label(
                    row_vol,
                    text=f"{vol_var.get()}%",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=7,
                )
                s_lbl_vol.pack(side="right", padx=(6, 0))

                def _save_vol_slider(_e=None) -> None:
                    v_pct = int(vol_var.get())
                    s_lbl_vol.config(text=f"{v_pct}%")
                    try:
                        personas.save_user_override("voice_volume", f"{v_pct / 100.0:.2f}")
                    except Exception:
                        pass
                    s_status_var.set(f"Volumen de voz TTS de Piper ajustado al {v_pct}%.")

                vol_scale = tk.Scale(
                    row_vol,
                    from_=10,
                    to=180,
                    resolution=5,
                    orient="horizontal",
                    variable=vol_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_vol.config(text=f"{int(float(v))}%"),
                )
                vol_scale.pack(side="left", fill="x", expand=True)
                vol_scale.bind("<ButtonRelease-1>", _save_vol_slider)

                row_lip = tk.Frame(sec_audio, bg="#0D1911")
                row_lip.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_lip,
                    text="Retardo Sincronización Labial:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                lip_var = tk.IntVar(value=int(personas.current().get("lip_sync_offset_ms", 180)))
                s_lbl_lip = tk.Label(
                    row_lip,
                    text=f"{lip_var.get()} ms",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=7,
                )
                s_lbl_lip.pack(side="right", padx=(6, 0))

                def _save_lip_slider(_e=None) -> None:
                    ms = int(lip_var.get())
                    s_lbl_lip.config(text=f"{ms} ms")
                    try:
                        personas.save_user_override("lip_sync_offset_ms", str(ms))
                    except Exception:
                        pass
                    s_status_var.set(f"Retardo de sincronización labial ajustado a {ms} ms.")

                lip_scale = tk.Scale(
                    row_lip,
                    from_=0,
                    to=400,
                    resolution=10,
                    orient="horizontal",
                    variable=lip_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_lip.config(text=f"{int(float(v))} ms"),
                )
                lip_scale.pack(side="left", fill="x", expand=True)
                lip_scale.bind("<ButtonRelease-1>", _save_lip_slider)

                # --- SECCIÓN 2: IDENTIDAD DEL JUGADOR Y COMPORTAMIENTO IA ---
                sec_name = _make_section("2. IDENTIDAD DEL JUGADOR Y AJUSTES DE IA")
                row_name = tk.Frame(sec_name, bg="#0D1911")
                row_name.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_name,
                    text="Tu Nombre (por defecto 'Azul'):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                name_var = tk.StringVar(value=personas.player_name())
                name_entry = tk.Entry(
                    row_name,
                    textvariable=name_var,
                    font=("Segoe UI Semibold", 11),
                    bg="#13261A",
                    fg="#FFFFFF",
                    insertbackground="#26FF7E",
                    relief="flat",
                    width=20,
                )
                name_entry.pack(side="left", ipady=4, padx=(0, 8))

                def _save_name_from_settings(event=None) -> None:
                    nonlocal p_display_name
                    new_n = (name_var.get() or "").strip() or "Azul"
                    personas.set_player_name(new_n)
                    p_display_name = personas.player_name()
                    prompt_lbl.config(text=f"{p_display_name.upper()} > ")
                    s_status_var.set(f"✅ Nombre guardado: '{p_display_name}' (aplicado en IA, frases y Estudio Lore)!")
                    _notify_ui_sync()

                name_entry.bind("<Return>", _save_name_from_settings)
                tk.Button(
                    row_name,
                    text=" 💾 Guardar Nombre ",
                    font=("Consolas", 10, "bold"),
                    fg="#08110B",
                    bg="#26FF7E",
                    activebackground="#69F0AE",
                    relief="flat",
                    padx=10,
                    pady=3,
                    command=_save_name_from_settings,
                ).pack(side="left")

                def _fmt_freq(v: int) -> str:
                    return "0/10 (No)" if int(v) <= 0 else f"{int(v)}/10"

                row_cfreq = tk.Frame(sec_name, bg="#0D1911")
                row_cfreq.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_cfreq,
                    text="Frecuencia en Combate:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                combat_freq_var = tk.IntVar(value=int(personas.current().get("combat_comment_frequency", 7)))
                s_lbl_cfreq = tk.Label(
                    row_cfreq,
                    text=_fmt_freq(combat_freq_var.get()),
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=10,
                )
                s_lbl_cfreq.pack(side="right", padx=(6, 0))

                def _save_cfreq_slider(_e=None) -> None:
                    fv = int(combat_freq_var.get())
                    s_lbl_cfreq.config(text=_fmt_freq(fv))
                    try:
                        personas.save_user_override("combat_comment_frequency", str(fv))
                    except Exception:
                        pass
                    s_status_var.set(f"Frecuencia de comentarios en combate ajustada a {_fmt_freq(fv)}.")

                cfreq_scale = tk.Scale(
                    row_cfreq,
                    from_=0,
                    to=10,
                    resolution=1,
                    orient="horizontal",
                    variable=combat_freq_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_cfreq.config(text=_fmt_freq(int(float(v)))),
                )
                cfreq_scale.pack(side="left", fill="x", expand=True)
                cfreq_scale.bind("<ButtonRelease-1>", _save_cfreq_slider)

                row_efreq = tk.Frame(sec_name, bg="#0D1911")
                row_efreq.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_efreq,
                    text="Frecuencia en Exploración:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                exp_freq_var = tk.IntVar(value=int(personas.current().get("exploration_comment_frequency", 7)))
                s_lbl_efreq = tk.Label(
                    row_efreq,
                    text=_fmt_freq(exp_freq_var.get()),
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=10,
                )
                s_lbl_efreq.pack(side="right", padx=(6, 0))

                def _save_efreq_slider(_e=None) -> None:
                    fv = int(exp_freq_var.get())
                    s_lbl_efreq.config(text=_fmt_freq(fv))
                    try:
                        personas.save_user_override("exploration_comment_frequency", str(fv))
                    except Exception:
                        pass
                    s_status_var.set(f"Frecuencia de comentarios fuera de combate ajustada a {_fmt_freq(fv)}.")

                efreq_scale = tk.Scale(
                    row_efreq,
                    from_=0,
                    to=10,
                    resolution=1,
                    orient="horizontal",
                    variable=exp_freq_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_efreq.config(text=_fmt_freq(int(float(v)))),
                )
                efreq_scale.pack(side="left", fill="x", expand=True)
                efreq_scale.bind("<ButtonRelease-1>", _save_efreq_slider)

                row_cool = tk.Frame(sec_name, bg="#0D1911")
                row_cool.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_cool,
                    text="Espera Base en Exploración:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                cool_var = tk.IntVar(value=int(personas.current().get("comment_cooldown_s", 45)))
                s_lbl_cool = tk.Label(
                    row_cool,
                    text=f"{cool_var.get()} s",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=7,
                )
                s_lbl_cool.pack(side="right", padx=(6, 0))

                def _save_cool_slider(_e=None) -> None:
                    cs = int(cool_var.get())
                    s_lbl_cool.config(text=f"{cs} s")
                    try:
                        personas.save_user_override("comment_cooldown_s", str(cs))
                    except Exception:
                        pass
                    s_status_var.set(f"Espera base de exploración ajustada a {cs}s.")

                cool_scale = tk.Scale(
                    row_cool,
                    from_=0,
                    to=300,
                    resolution=5,
                    orient="horizontal",
                    variable=cool_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_cool.config(text=f"{int(float(v))} s"),
                )
                cool_scale.pack(side="left", fill="x", expand=True)
                cool_scale.bind("<ButtonRelease-1>", _save_cool_slider)

                row_temp = tk.Frame(sec_name, bg="#0D1911")
                row_temp.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_temp,
                    text="Creatividad IA (Temperatura):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                temp_var = tk.DoubleVar(value=float(personas.current().get("llm_temperature", 0.70)))
                s_lbl_temp = tk.Label(
                    row_temp,
                    text=f"{temp_var.get():.2f}",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=7,
                )
                s_lbl_temp.pack(side="right", padx=(6, 0))

                def _save_temp_slider(_e=None) -> None:
                    tv = float(temp_var.get())
                    s_lbl_temp.config(text=f"{tv:.2f}")
                    try:
                        personas.save_user_override("llm_temperature", f"{tv:.2f}")
                    except Exception:
                        pass
                    s_status_var.set(f"Temperatura de creatividad IA ajustada a {tv:.2f}.")

                temp_scale = tk.Scale(
                    row_temp,
                    from_=0.20,
                    to=1.20,
                    resolution=0.05,
                    orient="horizontal",
                    variable=temp_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_temp.config(text=f"{float(v):.2f}"),
                )
                temp_scale.pack(side="left", fill="x", expand=True)
                temp_scale.bind("<ButtonRelease-1>", _save_temp_slider)

                row_rlen = tk.Frame(sec_name, bg="#0D1911")
                row_rlen.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_rlen,
                    text="Longitud Total de Respuesta:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")

                def _cycle_reply_length() -> None:
                    order = ("concise", "balanced", "detailed")
                    cur_rl = str(personas.current().get("reply_length", "balanced")).lower()
                    nxt = order[(order.index(cur_rl) + 1) % len(order)] if cur_rl in order else "balanced"
                    personas.save_user_override("reply_length", nxt)
                    s_status_var.set(f"Longitud de respuestas cambiada a '{nxt}'.")
                    _notify_ui_sync()

                s_btn_rlen = tk.Button(
                    row_rlen,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_cycle_reply_length,
                )
                s_btn_rlen.pack(side="left", fill="x", expand=True)

                row_repq = tk.Frame(sec_name, bg="#0D1911")
                row_repq.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_repq,
                    text="Tolerancia Preguntas Repetidas:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")

                def _toggle_repeat_questions() -> None:
                    cur_rq = bool(personas.current().get("ignore_repeat_questions", True))
                    new_rq = not cur_rq
                    personas.save_user_override("ignore_repeat_questions", "yes" if new_rq else "no")
                    s_status_var.set(
                        "Tolerancia ACTIVADA: Piper responde con paciencia aunque repitas preguntas."
                        if new_rq
                        else "Tolerancia DESACTIVADA: Piper recuerda y comenta si repites la misma pregunta."
                    )
                    _notify_ui_sync()

                s_btn_repq = tk.Button(
                    row_repq,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_repeat_questions,
                )
                s_btn_repq.pack(side="left", fill="x", expand=True)

                row_wiki = tk.Frame(sec_name, bg="#0D1911")
                row_wiki.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_wiki,
                    text="Consulta Fallout y SS2 Wiki:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")

                def _toggle_wiki_search() -> None:
                    cur_ws = bool(personas.current().get("enable_wiki_search", True))
                    new_ws = not cur_ws
                    personas.save_user_override("enable_wiki_search", "yes" if new_ws else "no")
                    s_status_var.set(
                        "Consulta Wiki ACTIVADA: Piper revisa sus notas de prensa para darte pistas de misiones."
                        if new_ws
                        else "Consulta Wiki DESACTIVADA: Solo base de misiones local sin red."
                    )
                    _notify_ui_sync()

                s_btn_wiki = tk.Button(
                    row_wiki,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_wiki_search,
                )
                s_btn_wiki.pack(side="left", fill="x", expand=True)

                row_reflect = tk.Frame(sec_name, bg="#0D1911")
                row_reflect.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_reflect,
                    text="Reflexión Silenciosa en Menús:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")

                def _toggle_bg_reflection() -> None:
                    cur_rf = bool(personas.current().get("enable_background_reflection", True))
                    new_rf = not cur_rf
                    personas.save_user_override("enable_background_reflection", "yes" if new_rf else "no")
                    s_status_var.set(
                        "Reflexión Silenciosa ACTIVADA: Piper actualiza opinión y facciones en menús/pantallas de carga."
                        if new_rf
                        else "Reflexión Silenciosa DESACTIVADA: Solo registra misiones completadas sin LLM."
                    )
                    _notify_ui_sync()

                s_btn_reflect = tk.Button(
                    row_reflect,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_bg_reflection,
                )
                s_btn_reflect.pack(side="left", fill="x", expand=True)

                row_vlog = tk.Frame(sec_name, bg="#0D1911")
                row_vlog.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_vlog,
                    text="Log de Diagnóstico (Tiempos):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")

                def _toggle_verbose_logging() -> None:
                    cur_vl = bool(personas.current().get("verbose_logging", False))
                    new_vl = not cur_vl
                    personas.save_user_override("verbose_logging", "yes" if new_vl else "no")
                    log_p = diag_log.get_log_path()
                    if new_vl:
                        diag_log.emit(
                            "CONFIG",
                            f"Log de diagnóstico detallado ACTIVADO -> escribiendo marcas de tiempo en {log_p}",
                            force=True,
                        )
                        s_status_var.set(f"Log de diagnóstico ACTIVADO -> {log_p}")
                    else:
                        diag_log.emit(
                            "CONFIG",
                            "Log de diagnóstico detallado DESACTIVADO.",
                            force=True,
                        )
                        s_status_var.set("Log de diagnóstico DESACTIVADO (registro normal ligero).")
                    _notify_ui_sync()

                s_btn_vlog = tk.Button(
                    row_vlog,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_verbose_logging,
                )
                s_btn_vlog.pack(side="left", fill="x", expand=True)

                # --- SECCIÓN 3: CONTROLES Y MICRÓFONO ---
                sec_ctrl = _make_section("3. CONTROLES, TECLA RÁPIDA Y MICRÓFONO")
                row_hk = tk.Frame(sec_ctrl, bg="#0D1911")
                row_hk.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_hk,
                    text="Tecla para Abrir Chat HUD:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_hk = tk.Button(
                    row_hk,
                    font=("Consolas", 10, "bold"),
                    fg="#81D4FA",
                    bg="#13261A",
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_cycle_hotkey,
                )
                s_btn_hk.pack(side="left", fill="x", expand=True)

                row_mic = tk.Frame(sec_ctrl, bg="#0D1911")
                row_mic.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_mic,
                    text="Modo de Micrófono:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_mic = tk.Button(
                    row_mic,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_cycle_mic_mode,
                )
                s_btn_mic.pack(side="left", fill="x", expand=True)

                def _cycle_ptt_preset() -> None:
                    cur_keys = str(personas.current().get("stt_ptt_keys", "L3, F7, MOUSE4")).strip().upper()
                    preset_vals = [p[0] for p in PTT_PRESETS]
                    idx = preset_vals.index(cur_keys) if cur_keys in preset_vals else -1
                    next_keys, next_desc = PTT_PRESETS[(idx + 1) % len(PTT_PRESETS)]
                    try:
                        personas.save_user_override("stt_ptt_keys", next_keys)
                    except Exception:
                        pass
                    if self._voice_ctrl is not None and hasattr(self._voice_ctrl, "reload_bindings"):
                        self._voice_ctrl.reload_bindings()
                    btn_ptt_hold.config(text=f" 🎙️ Mantener para Hablar [{_ptt_tag()}] ")
                    if self._voice_ctrl is None or self._voice_ctrl.mode == "ptt":
                        btn_mic_mode.config(text=f" 🎙️ Mic: PTT [{_ptt_tag()}] ", fg="#08110B", bg="#26FF7E")
                        status_var.set(f"● HUD Activo — Escribe y pulsa ENTER, o mantén [{_ptt_tag()}] para hablar por micrófono.")
                    _notify_ui_sync()
                    s_status_var.set(f"Teclas Pulsar para Hablar: {next_desc}")

                row_ptt = tk.Frame(sec_ctrl, bg="#0D1911")
                row_ptt.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_ptt,
                    text="Teclas Pulsar para Hablar:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_ptt = tk.Button(
                    row_ptt,
                    font=("Consolas", 10, "bold"),
                    fg="#81D4FA",
                    bg="#13261A",
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_cycle_ptt_preset,
                )
                s_btn_ptt.pack(side="left", fill="x", expand=True)

                row_vad = tk.Frame(sec_ctrl, bg="#0D1911")
                row_vad.pack(side="top", fill="x", pady=4)
                tk.Label(
                    row_vad,
                    text="Umbral Manos Libres (VAD):",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                vad_var = tk.DoubleVar(value=float(personas.current().get("stt_vad_threshold", 0.006)))
                s_lbl_vad = tk.Label(
                    row_vad,
                    text=f"{vad_var.get():.3f}",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=7,
                )
                s_lbl_vad.pack(side="right", padx=(6, 0))

                def _save_vad_slider(_e=None) -> None:
                    vv = float(vad_var.get())
                    s_lbl_vad.config(text=f"{vv:.3f}")
                    try:
                        personas.save_user_override("stt_vad_threshold", f"{vv:.3f}")
                    except Exception:
                        pass
                    if self._voice_ctrl is not None and hasattr(self._voice_ctrl, "reload_bindings"):
                        self._voice_ctrl.reload_bindings()
                    s_status_var.set(f"Umbral Manos Libres VAD actualizado a {vv:.3f} (menor = más sensible).")

                vad_scale = tk.Scale(
                    row_vad,
                    from_=0.002,
                    to=0.025,
                    resolution=0.001,
                    orient="horizontal",
                    variable=vad_var,
                    showvalue=False,
                    bg="#13261A",
                    fg="#26FF7E",
                    troughcolor="#08110B",
                    activebackground="#26FF7E",
                    highlightthickness=0,
                    command=lambda v: s_lbl_vad.config(text=f"{float(v):.3f}"),
                )
                vad_scale.pack(side="left", fill="x", expand=True)
                vad_scale.bind("<ButtonRelease-1>", _save_vad_slider)

                row_auto = tk.Frame(sec_ctrl, bg="#0D1911")
                row_auto.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_auto,
                    text="Volver al Juego al Enviar:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_auto = tk.Button(
                    row_auto,
                    font=("Consolas", 10, "bold"),
                    relief="flat",
                    padx=12,
                    pady=4,
                    command=_toggle_auto_hide,
                )
                s_btn_auto.pack(side="left", fill="x", expand=True)

                # --- SECCIÓN 4: DISEÑO Y POSICIÓN DEL HUD ---
                sec_layout = _make_section("4. TAMAÑO DE VENTANA, LETRA Y POSICIONES DEL HUD")
                row_size = tk.Frame(sec_layout, bg="#0D1911")
                row_size.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_size,
                    text="Estilo de Ventana Chat HUD:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                s_btn_compact = tk.Button(
                    row_size,
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#13261A",
                    relief="flat",
                    padx=10,
                    pady=4,
                    command=_toggle_compact,
                )
                s_btn_compact.pack(side="left", fill="x", expand=True, padx=(0, 6))
                s_btn_minimal = tk.Button(
                    row_size,
                    font=("Consolas", 10, "bold"),
                    fg="#B39DDB",
                    bg="#13261A",
                    relief="flat",
                    padx=10,
                    pady=4,
                    command=_toggle_minimal_mode,
                )
                s_btn_minimal.pack(side="left", fill="x", expand=True)

                row_font = tk.Frame(sec_layout, bg="#0D1911")
                row_font.pack(side="top", fill="x", pady=3)
                tk.Label(
                    row_font,
                    text="Tamaño de Letra y Posición:",
                    font=("Consolas", 10, "bold"),
                    fg="#E8F5E9",
                    bg="#0D1911",
                    width=28,
                    anchor="w",
                ).pack(side="left")
                tk.Button(
                    row_font,
                    text=" A- Menor ",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#13261A",
                    relief="flat",
                    padx=8,
                    pady=3,
                    command=lambda: (_apply_font_size(font_size - 2), _notify_ui_sync()),
                ).pack(side="left", padx=(0, 4))
                s_lbl_font = tk.Label(
                    row_font,
                    text=f"{font_size} pt",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#0D1911",
                    width=7,
                )
                s_lbl_font.pack(side="left")
                tk.Button(
                    row_font,
                    text=" A+ Mayor ",
                    font=("Consolas", 10, "bold"),
                    fg="#26FF7E",
                    bg="#13261A",
                    relief="flat",
                    padx=8,
                    pady=3,
                    command=lambda: (_apply_font_size(font_size + 2), _notify_ui_sync()),
                ).pack(side="left", padx=(4, 12))
                tk.Button(
                    row_font,
                    text=" 🔄 Restablecer Posiciones HUD ",
                    font=("Consolas", 10, "bold"),
                    fg="#81C784",
                    bg="#13261A",
                    relief="flat",
                    padx=10,
                    pady=3,
                    command=lambda: (_apply_hud_geometry(reset_pos=True), s_status_var.set("Posiciones del HUD restablecidas por defecto.")),
                ).pack(side="left", fill="x", expand=True)

                # --- SECCIÓN 5: GESTIÓN DE MEMORIA Y RESTABLECIMIENTO DE FÁBRICA ---
                sec_mem = _make_section("5. GESTIÓN DE MEMORIA Y RESTABLECIMIENTO DE FÁBRICA")
                tk.Label(
                    sec_mem,
                    text=(
                        "• Borrar Memoria limpia el historial de charla reciente, diario de sesiones y caché antirrepetición "
                        "SIN tocar tus Fichas de Lore, Personalidad, Directrices de Prompt ni Ajustes.\n"
                        "• Restablecer de Fábrica devuelve TODO (Memoria + Lore + Personalidad + Prompt + Ajustes) a valores originales."
                    ),
                    font=("Consolas", 9),
                    fg="#B0BEC5",
                    bg="#0D1911",
                    justify="left",
                    anchor="w",
                    wraplength=690,
                ).pack(side="top", fill="x", pady=(0, 8))

                row_mem = tk.Frame(sec_mem, bg="#0D1911")
                row_mem.pack(side="top", fill="x", pady=3)

                def _do_clear_memory() -> None:
                    if not messagebox.askyesno(
                        "¿Borrar Memoria Episódica de Piper?",
                        "¿Borrar el historial de conversación, diario de sesiones y frases recientes de Piper?\n\n"
                        "Tus ediciones de Lore, Personalidad, Directrices de Prompt y Ajustes se conservarán intactas.",
                        parent=swin,
                    ):
                        return
                    memory.trigger_clear_memory(preserve_progression=True)
                    try:
                        history.configure(state="normal")
                        history.delete("1.0", "end")
                        history.insert("end", "[SISTEMA] Memoria episódica y de chat borrada (Lore, Personalidad y Ajustes conservados).\n", "sys_msg")
                        history.configure(state="disabled")
                    except Exception:
                        pass
                    s_status_var.set("🧹 ¡Memoria episódica y de chat borrada (Lore y Personalidad intactos)!")

                def _do_factory_reset() -> None:
                    nonlocal p_display_name, subs_enabled, pill_dismissed, prerecorded_barks
                    nonlocal ingame_fuz_enabled, hotkey_name, auto_hide_on_send, compact_mode, minimal_mode
                    if not messagebox.askyesno(
                        "¿Restablecer TODO de Fábrica?",
                        "¿Restablecer ABSOLUTAMENTE TODO a sus valores originales?\n\n"
                        "• Borra todas las memorias episódicas y de conversación\n"
                        "• Sobrescribe y restaura las Fichas de Lore y Personalidad (persona.md) por defecto\n"
                        "• Limpia las Directrices de Prompt y restablece todos los Ajustes/Deslizadores\n\n"
                        "Útil si quieres empezar de cero tras hacer pruebas o ediciones fallidas.",
                        parent=swin,
                    ):
                        return
                    memory.trigger_factory_reset()
                    cfg_now = personas.current()
                    p_display_name = personas.player_name()
                    name_var.set(p_display_name)
                    prompt_lbl.config(text=f"{p_display_name.upper()} > ")
                    subs_enabled = bool(cfg_now.get("subtitles_enabled", True))
                    prerecorded_barks = bool(cfg_now.get("use_prerecorded_barks", True))
                    ingame_fuz_enabled = bool(cfg_now.get("ingame_fuz_audio", True))
                    hotkey_name = str(cfg_now.get("chat_hotkey", "F8"))
                    if self._voice_ctrl is not None and hasattr(self._voice_ctrl, "reload_bindings"):
                        self._voice_ctrl.reload_bindings(cfg_now)
                        self._voice_ctrl.set_mode(str(cfg_now.get("stt_mode", "ptt")))
                    btn_ptt_hold.config(text=f" 🎙️ Mantener para Hablar [{_ptt_tag()}] ")
                    pill_dismissed = False
                    auto_hide_on_send = True
                    compact_mode = False
                    minimal_mode = False
                    layout.clear()
                    layout.update({"compact_mode": False, "auto_hide_on_send": True, "show_pill": True, "font_size": 14})
                    save_hud_layout(layout)
                    _apply_font_size(14)
                    _apply_minimal_mode()
                    _apply_hud_geometry(reset_pos=True)
                    btn_subs.config(
                        text=" 💬 Subtítulos: SÍ " if subs_enabled else " 🔇 Subtítulos: NO (Solo Voz) ",
                        fg="#26FF7E" if subs_enabled else "#FF8A80",
                        bg="#13261A" if subs_enabled else "#2E1616",
                    )
                    hint_lbl.config(
                        text=f"[Clic para abrir Chat Pip-Boy | Arrastra para mover | {hotkey_name} o Favoritos '[COMUNICADOR PIPER]']"
                    )
                    try:
                        history.configure(state="normal")
                        history.delete("1.0", "end")
                        history.insert("end", "[SISTEMA] Restablecimiento de fábrica completado — Memoria, Lore, Personalidad y Ajustes originales restaurados.\n", "sys_msg")
                        history.configure(state="disabled")
                    except Exception:
                        pass
                    _notify_ui_sync()
                    s_status_var.set("🏭 ¡Restablecimiento de fábrica completado!")

                tk.Button(
                    row_mem,
                    text=" 🧹 Borrar Memoria (Mantener Lore y Persona) ",
                    font=("Consolas", 10, "bold"),
                    fg="#08110B",
                    bg="#FFD54F",
                    activebackground="#FFE082",
                    relief="flat",
                    padx=12,
                    pady=6,
                    command=_do_clear_memory,
                ).pack(side="left", fill="x", expand=True, padx=(0, 8))

                tk.Button(
                    row_mem,
                    text=" 🏭 Restablecer Todo de Fábrica ",
                    font=("Consolas", 10, "bold"),
                    fg="#FFFFFF",
                    bg="#C62828",
                    activebackground="#E53935",
                    relief="flat",
                    padx=12,
                    pady=6,
                    command=_do_factory_reset,
                ).pack(side="left", fill="x", expand=True)

                def _sync_settings_widgets() -> None:
                    if not swin.winfo_exists():
                        return
                    cfg_s = personas.current()
                    s_btn_subs.config(
                        text=" 💬 Subtítulos: SÍ (Mostrar Barra de Subtítulos) "
                        if subs_enabled
                        else " 🔇 Subtítulos: NO (Solo Audio de Voz TTS) ",
                        fg="#08110B" if subs_enabled else "#FFFFFF",
                        bg="#26FF7E" if subs_enabled else "#C62828",
                    )
                    s_btn_pill.config(
                        text=" Mostrar Pastilla HUD (Abajo Derecha): SÍ " if not pill_dismissed else " Mostrar Pastilla HUD: NO (Oculta) ",
                        fg="#26FF7E" if not pill_dismissed else "#FF8A80",
                        bg="#13261A" if not pill_dismissed else "#2E1616",
                    )
                    s_btn_barks.config(
                        text=" Frases: Caché Instantánea (0.00s) " if prerecorded_barks else " Frases: 100% IA Generativa en Vivo ",
                        fg="#26FF7E" if prerecorded_barks else "#08110B",
                        bg="#13261A" if prerecorded_barks else "#FFD54F",
                    )
                    s_btn_fuz.config(
                        text=" 🔊 Audio 3D FUZ + Lip-Sync en Juego: SÍ (Auto si detecta xWMAEncode.exe) "
                        if ingame_fuz_enabled
                        else " 🎧 Audio 2D Windows + Lip-Sync Silencioso: SÍ ",
                        fg="#08110B" if ingame_fuz_enabled else "#26FF7E",
                        bg="#26FF7E" if ingame_fuz_enabled else "#13261A",
                    )
                    fs_on = bool(cfg_s.get("fuz_clause_streaming", True))
                    s_btn_fuz_stream.config(
                        text=" ⚡ Streaming FUZ por Frases: SÍ (Hablar Frase 1 al Instante) "
                        if fs_on
                        else " 📦 Streaming FUZ por Frases: NO (Un Solo FUZ Completo) ",
                        fg="#08110B" if fs_on else "#FFD54F",
                        bg="#26FF7E" if fs_on else "#13261A",
                    )
                    fb2d_on = bool(cfg_s.get("allow_2d_voice_fallback", True))
                    s_btn_2d_fb.config(
                        text=" 🎧 Respaldo 2D: SÍ (Reproducir 2D en Menús / Si 3D Ocupado) "
                        if fb2d_on
                        else " 🔇 Respaldo 2D: NO (Solo 3D Estricto — Silenciar si 3D no Disponible) ",
                        fg="#08110B" if fb2d_on else "#FFD54F",
                        bg="#26FF7E" if fb2d_on else "#13261A",
                    )
                    lm_cur = personas._normalize_lip_sync_mode(str(cfg_s.get("lip_sync_mode", "chat_only")))
                    if lm_cur == "non_combat":
                        s_btn_lip_mode.config(
                            text=" 👄 Sinc. Labial: TODO NO-COMBATE (FaceFX Chat+Ambiente) ",
                            fg="#08110B",
                            bg="#80D8FF",
                        )
                    elif lm_cur == "waveform":
                        s_btn_lip_mode.config(
                            text=" 🚀 Sinc. Labial: SIEMPRE ONDA (Máxima Velocidad) ",
                            fg="#FFD54F",
                            bg="#13261A",
                        )
                    else:
                        s_btn_lip_mode.config(
                            text=" ⚡ Sinc. Labial: SOLO CHAT FaceFX (Ambiente Rápido — Recom.) ",
                            fg="#08110B",
                            bg="#26FF7E",
                        )
                    cm_cur = personas._normalize_cinematic_dialogue_mode(str(cfg_s.get("cinematic_dialogue_mode", "cinematic")))
                    if cm_cur == "expressions":
                        s_btn_cin_mode.config(
                            text=" 🎭 Respuestas Directas: SOLO EXPRESIONES (Caras y Gestos, Cámara Libre) ",
                            fg="#08110B",
                            bg="#80D8FF",
                        )
                    elif cm_cur == "off":
                        s_btn_cin_mode.config(
                            text=" 💬 Respuestas Directas: DESACTIVADO (Solo Voz 3D Estándar) ",
                            fg="#FFD54F",
                            bg="#13261A",
                        )
                    else:
                        s_btn_cin_mode.config(
                            text=" 🎬 Respuestas Directas: ESCENA CINEMÁTICA (Cámara de Diálogo Nativa + Expresiones) ",
                            fg="#08110B",
                            bg="#26FF7E",
                        )
                    tp_cur = bool(cfg_s.get("teleport_for_direct_reply", True))
                    if tp_cur:
                        s_btn_tp_mode.config(
                            text=" ✨ Teletransportar a Mi Lado (> 3,4 m) — Recom. ",
                            fg="#08110B",
                            bg="#26FF7E",
                        )
                    else:
                        s_btn_tp_mode.config(
                            text=" 📍 Quedarse en su Sitio (Sin Teletransporte) ",
                            fg="#FFD54F",
                            bg="#13261A",
                        )
                    fw_cur = int(cfg_s.get("first_sentence_max_words", 0))
                    fwords_var.set(fw_cur)
                    s_lbl_fwords.config(text=_fmt_fwords(fw_cur))
                    vol_pct = int(round(float(cfg_s.get("voice_volume", 0.80)) * 100))
                    vol_var.set(vol_pct)
                    s_lbl_vol.config(text=f"{vol_pct}%")
                    lip_ms = int(cfg_s.get("lip_sync_offset_ms", 180))
                    lip_var.set(lip_ms)
                    s_lbl_lip.config(text=f"{lip_ms} ms")
                    cf_cur = int(cfg_s.get("combat_comment_frequency", 7))
                    combat_freq_var.set(cf_cur)
                    s_lbl_cfreq.config(text=_fmt_freq(cf_cur))
                    ef_cur = int(cfg_s.get("exploration_comment_frequency", 7))
                    exp_freq_var.set(ef_cur)
                    s_lbl_efreq.config(text=_fmt_freq(ef_cur))
                    cool_s = int(cfg_s.get("comment_cooldown_s", 45))
                    cool_var.set(cool_s)
                    s_lbl_cool.config(text=f"{cool_s} s")
                    temp_f = float(cfg_s.get("llm_temperature", 0.70))
                    temp_var.set(temp_f)
                    s_lbl_temp.config(text=f"{temp_f:.2f}")
                    rl = str(cfg_s.get("reply_length", "balanced")).lower()
                    rl_labels = {
                        "concise": " Longitud: Concisa (1–2 frases rápidas) ",
                        "balanced": " Longitud: Equilibrada (2–3 frases naturales) ",
                        "detailed": " Longitud: Detallada (3–5 frases expresivas) ",
                    }
                    s_btn_rlen.config(
                        text=rl_labels.get(rl, rl_labels["balanced"]),
                        fg="#26FF7E",
                        bg="#13261A",
                    )
                    rq = bool(cfg_s.get("ignore_repeat_questions", True))
                    s_btn_repq.config(
                        text=" Tolerancia a Repetición: SÍ (Modo Pruebas — Nunca Se Queja) "
                        if rq
                        else " Tolerancia a Repetición: NO (Realista — Recuerda Repeticiones) ",
                        fg="#08110B" if rq else "#FFD54F",
                        bg="#26FF7E" if rq else "#13261A",
                    )
                    ws = bool(cfg_s.get("enable_wiki_search", True))
                    s_btn_wiki.config(
                        text=" 🗞️ Consulta en Vivo Fallout y SS2 Wiki: SÍ ('Revisando mis notas...' + Caché SQLite) "
                        if ws
                        else " 📴 Consulta en Vivo Fallout y SS2 Wiki: NO (100% Offline Local) ",
                        fg="#08110B" if ws else "#FFD54F",
                        bg="#26FF7E" if ws else "#13261A",
                    )
                    rf = bool(cfg_s.get("enable_background_reflection", True))
                    s_btn_reflect.config(
                        text=" 🧠 Reflexión Silenciosa en Menús/Carga: SÍ (Actualiza Opinión y Facciones) "
                        if rf
                        else " 🧠 Reflexión Silenciosa en Menús/Carga: NO (Solo Guarda Misiones) ",
                        fg="#08110B" if rf else "#FFD54F",
                        bg="#26FF7E" if rf else "#13261A",
                    )
                    vl = bool(cfg_s.get("verbose_logging", False))
                    s_btn_vlog.config(
                        text=" 🩺 Log de Tiempos Detallado: SÍ (Papyrus -> LLM -> TTS -> FUZ -> Audio) "
                        if vl
                        else " 🩺 Log de Tiempos Detallado: NO (Normal) ",
                        fg="#08110B" if vl else "#81C784",
                        bg="#26FF7E" if vl else "#13261A",
                    )
                    s_btn_hk.config(text=f" Tecla de Chat: {hotkey_name} (Clic para Cambiar) ")
                    mic_m = self._voice_ctrl.mode if self._voice_ctrl is not None else "ptt"
                    if mic_m == "ptt":
                        s_btn_mic.config(text=f" 🎙️ Micrófono: Pulsar para Hablar [{_ptt_tag()}] ", fg="#08110B", bg="#26FF7E")
                    elif mic_m == "vad":
                        s_btn_mic.config(text=" 🎙️ Micrófono: Manos Libres Automático ", fg="#08110B", bg="#FFD54F")
                    else:
                        s_btn_mic.config(text=" 🎙️ Micrófono: DESACTIVADO ", fg="#81C784", bg="#13261A")
                    cur_ptt_cfg = str(personas.current().get("stt_ptt_keys", "L3, F7, MOUSE4")).strip().upper()
                    ptt_desc = next((d for k, d in PTT_PRESETS if k == cur_ptt_cfg), cur_ptt_cfg)
                    s_btn_ptt.config(text=f" {ptt_desc} (Clic para Cambiar) ")
                    vad_cur = float(personas.current().get("stt_vad_threshold", 0.006))
                    vad_var.set(vad_cur)
                    s_lbl_vad.config(text=f"{vad_cur:.3f}")
                    s_btn_auto.config(
                        text=" Volver al Juego al pulsar Enter: SÍ " if auto_hide_on_send else " Volver al Juego al pulsar Enter: NO ",
                        fg="#08110B" if auto_hide_on_send else "#26FF7E",
                        bg="#26FF7E" if auto_hide_on_send else "#13261A",
                    )
                    s_btn_compact.config(
                        text=" Ventana: HUD Compacto (Clic para Ampliar) " if compact_mode else " Ventana: HUD Ampliado (Clic para Compacto) "
                    )
                    s_btn_minimal.config(
                        text=" Barra Simple de 1 Línea: SÍ " if minimal_mode else " Barra Simple de 1 Línea: NO (HUD Completo) "
                    )
                    s_lbl_font.config(text=f"{font_size} pt")

                ui_sync_callbacks.append(_sync_settings_widgets)
                _sync_settings_widgets()

            # Barra superior limpia de 5 botones (nunca se recorta en ninguna resolución)
            btn_hide = tk.Button(
                header,
                text=" Ocultar (ESC) ",
                font=("Consolas", 10, "bold"),
                fg="#FFD54F",
                bg="#13261A",
                activebackground="#1B3B26",
                relief="flat",
                command=_hide_chat,
            )
            btn_hide.pack(side="right", padx=2)

            btn_settings = tk.Button(
                header,
                text=" ⚙️ Ajustes ",
                font=("Consolas", 10, "bold"),
                fg="#08110B",
                bg="#FFD54F",
                activebackground="#FFE082",
                relief="flat",
                command=_open_settings_gui,
            )
            btn_settings.pack(side="right", padx=3)

            btn_lore = tk.Button(
                header,
                text=" 🗞️ Editar Lore ",
                font=("Consolas", 10, "bold"),
                fg="#FFD54F",
                bg="#13261A",
                activebackground="#1B3B26",
                relief="flat",
                command=_open_lore_gui,
            )
            btn_lore.pack(side="right", padx=2)

            btn_subs = tk.Button(
                header,
                text=" 💬 Subtítulos: SÍ " if subs_enabled else " 🔇 Subtítulos: NO (Solo Voz) ",
                font=("Consolas", 10, "bold"),
                fg="#26FF7E" if subs_enabled else "#FF8A80",
                bg="#13261A" if subs_enabled else "#2E1616",
                activebackground="#1B3B26",
                relief="flat",
                command=_toggle_subtitles,
            )
            btn_subs.pack(side="right", padx=2)

            btn_mic_mode = tk.Button(
                header,
                text=f" 🎙️ Mic: PTT [{_ptt_tag()}] ",
                font=("Consolas", 10, "bold"),
                fg="#08110B",
                bg="#26FF7E",
                activebackground="#69F0AE",
                relief="flat",
                command=_cycle_mic_mode,
            )
            btn_mic_mode.pack(side="right", padx=3)

            for drag_m in (prompt_lbl, input_frame):
                drag_m.bind("<ButtonPress-1>", _start_drag)
                drag_m.bind("<B1-Motion>", _do_drag)
                drag_m.bind("<ButtonRelease-1>", _end_drag)

            if minimal_mode:
                _apply_minimal_mode()

            pill_drag = {"x": 0, "y": 0, "rx": 0, "ry": 0, "moved": False}

            def _pill_press(event) -> None:
                pill_drag["x"] = event.x_root - pill_win.winfo_x()
                pill_drag["y"] = event.y_root - pill_win.winfo_y()
                pill_drag["rx"] = event.x_root
                pill_drag["ry"] = event.y_root
                pill_drag["moved"] = False

            def _pill_motion(event) -> None:
                if abs(event.x_root - pill_drag["rx"]) + abs(event.y_root - pill_drag["ry"]) >= 5:
                    pill_drag["moved"] = True
                    nx = max(0, min(screen_w - pill_w, event.x_root - pill_drag["x"]))
                    ny = max(0, min(screen_h - pill_h, event.y_root - pill_drag["y"]))
                    pill_win.geometry(f"{pill_w}x{pill_h}+{nx}+{ny}")

            def _pill_release(event) -> None:
                if pill_drag["moved"]:
                    layout["pill_x"] = pill_win.winfo_x()
                    layout["pill_y"] = pill_win.winfo_y()
                    save_hud_layout(layout)
                else:
                    _show_chat()

            for pw in (pill_lbl, pill_inner):
                pw.bind("<ButtonPress-1>", _pill_press)
                pw.bind("<B1-Motion>", _pill_motion)
                pw.bind("<ButtonRelease-1>", _pill_release)

            sub_drag = {"x": 0, "y": 0, "rx": 0, "ry": 0, "moved": False}

            def _sub_press(event) -> None:
                sub_drag["x"] = event.x_root - root.winfo_x()
                sub_drag["y"] = event.y_root - root.winfo_y()
                sub_drag["rx"] = event.x_root
                sub_drag["ry"] = event.y_root
                sub_drag["moved"] = False

            def _sub_motion(event) -> None:
                if abs(event.x_root - sub_drag["rx"]) + abs(event.y_root - sub_drag["ry"]) >= 5:
                    sub_drag["moved"] = True
                    nx = max(0, min(screen_w - 200, event.x_root - sub_drag["x"]))
                    ny = max(0, min(screen_h - 80, event.y_root - sub_drag["y"]))
                    root.geometry(f"{box_w}x{box_h}+{nx}+{ny}")

            def _sub_release(event) -> None:
                if sub_drag["moved"]:
                    layout["sub_x"] = root.winfo_x()
                    layout["sub_y"] = root.winfo_y()
                    save_hud_layout(layout)
                else:
                    _show_chat()

            for sw in (frame, label, hint_lbl):
                sw.bind("<ButtonPress-1>", _sub_press)
                sw.bind("<B1-Motion>", _sub_motion)
                sw.bind("<ButtonRelease-1>", _sub_release)

            streaming_line_active = False

            def _append_history(role: str, speaker: str, text: str) -> None:
                nonlocal streaming_line_active
                history.config(state="normal")
                if role in ("piper_stream", "lucy_stream"):
                    if streaming_line_active and "piper_turn_start" in history.mark_names():
                        history.delete("piper_turn_start", "end-1c")
                    else:
                        history.mark_set("piper_turn_start", "end-1c")
                        history.mark_gravity("piper_turn_start", "left")
                    history.insert("end", f"{speaker}: ", "piper_tag")
                    history.insert("end", f"{text}\n", "piper_msg")
                    streaming_line_active = True
                elif role == "player":
                    streaming_line_active = False
                    history.insert("end", f"{speaker}: ", "player_tag")
                    history.insert("end", f"{text}\n", "player_msg")
                elif role == "status":
                    status_var.set(text)
                else:
                    streaming_line_active = False
                    history.insert("end", f"{text}\n", "sys_msg")
                history.see("end")
                history.config(state="disabled")

            _append_history(
                "sys",
                "",
                "--- HUD Pip-Boy Comms conectado con Piper Wright (Publick Occurrences). ¡Arrastra la barra verde para moverlo donde quieras! ---",
            )

            def _on_submit(event=None):
                msg = entry.get().strip()
                if not msg:
                    if auto_hide_on_send:
                        _hide_chat()
                    return "break"
                entry.delete(0, "end")
                _append_history("player", f"{personas.player_name()} (Refugio 111)", msg)
                status_var.set("● Piper está respondiendo...")
                if auto_hide_on_send or minimal_mode:
                    _hide_chat()
                else:
                    _focus_entry()
                if self.on_player_chat:
                    threading.Thread(target=self.on_player_chat, args=(msg,), daemon=True).start()
                return "break"

            entry.bind("<Button-1>", _focus_entry)
            history.bind("<Button-1>", _focus_entry)
            entry.bind("<Return>", _on_submit)
            entry.bind("<Escape>", lambda e: (_hide_chat(), "break")[1])
            chat_win.bind("<Escape>", _hide_chat)
            chat_win.protocol("WM_DELETE_WINDOW", _hide_chat)

            hide_at = 0.0

            def _handle_hotkey_toggle() -> None:
                if not self.chat_open:
                    _show_chat()
                    return
                try:
                    user32 = ctypes.windll.user32
                    chat_hwnd = _get_chat_hwnd()
                    fg = user32.GetForegroundWindow()
                    is_iconic = bool(user32.IsIconic(chat_hwnd)) or chat_win.state() == "iconic"
                    sw = settings_win_ref[0]
                    sw_hwnd = 0
                    if sw is not None and sw.winfo_exists():
                        sw_hwnd = user32.GetAncestor(sw.winfo_id(), 2) or user32.GetParent(sw.winfo_id()) or sw.winfo_id()
                    if is_iconic or not chat_win.winfo_viewable() or fg not in (chat_hwnd, sw_hwnd, root.winfo_id()):
                        _show_chat()
                        return
                except Exception:
                    pass
                _hide_chat()

            def _hotkey_poll_worker() -> None:
                user32 = ctypes.windll.user32
                was_down = False
                last_trig = 0.0
                try:
                    user32.GetAsyncKeyState(resolve_hotkey_vk(hotkey_name))
                except Exception:
                    pass
                while True:
                    time.sleep(0.015)
                    try:
                        try:
                            import stt_local
                            if stt_local._is_fallout_process_running():
                                is_fo4_fg, is_bridge_fg = stt_local._get_foreground_context()
                                if not (is_fo4_fg or is_bridge_fg):
                                    was_down = False
                                    continue
                        except Exception:
                            pass
                        vk_custom = resolve_hotkey_vk(hotkey_name)
                        is_down = bool(user32.GetAsyncKeyState(vk_custom) & 0x8000)
                        now_m = time.monotonic()
                        if is_down and not was_down and (now_m - last_trig) >= 0.18:
                            last_trig = now_m
                            self._chat_queue.put(("__toggle_hotkey__", "", ""))
                        was_down = is_down
                    except Exception:
                        pass

            threading.Thread(target=_hotkey_poll_worker, daemon=True).start()

            def poll():
                nonlocal hide_at, p_display_name, subs_enabled, prerecorded_barks, hotkey_name
                try:
                    cur_cfg = personas.current()
                    cur_name = personas.player_name()
                    if cur_name != p_display_name:
                        p_display_name = cur_name
                        prompt_lbl.config(text=f"{p_display_name.upper()} > ")
                    cur_subs = personas.subtitles_enabled()
                    if cur_subs != subs_enabled:
                        subs_enabled = cur_subs
                        if not subs_enabled:
                            root.withdraw()
                            hide_at = 0.0
                        btn_subs.config(
                            text=" 💬 Subtítulos: SÍ " if subs_enabled else " 🔇 Subtítulos: NO (Solo Voz) ",
                            fg="#26FF7E" if subs_enabled else "#FF8A80",
                            bg="#13261A" if subs_enabled else "#2E1616",
                        )
                        _notify_ui_sync()
                    cur_barks = personas.use_prerecorded_barks()
                    if cur_barks != prerecorded_barks:
                        prerecorded_barks = cur_barks
                        _notify_ui_sync()
                    cur_hk = str(cur_cfg.get("chat_hotkey") or "F8").strip().upper()
                    if cur_hk != hotkey_name:
                        hotkey_name = cur_hk
                        _notify_ui_sync()
                except Exception:
                    pass

                try:
                    while True:
                        speaker, text, dur = self._sub_queue.get_nowait()
                        if speaker == "__hide_sub__" or not personas.subtitles_enabled():
                            root.withdraw()
                            hide_at = 0.0
                            continue
                        label.config(text=f"{speaker}: {text}")
                        if not self.chat_open:
                            root.deiconify()
                            root.lift()
                        hide_at = time.monotonic() + dur
                except queue.Empty:
                    pass

                try:
                    while True:
                        role, speaker, text = self._chat_queue.get_nowait()
                        if role == "__open__":
                            _show_chat()
                        elif role == "__toggle_hotkey__":
                            _handle_hotkey_toggle()
                        else:
                            if role in ("piper_stream", "lucy_stream"):
                                status_var.set("● Piper está hablando... (Puedes escribir o hablar por micrófono)")
                            _append_history(role, speaker, text)
                except queue.Empty:
                    pass

                try:
                    while True:
                        m_state, m_text = self._mic_queue.get_nowait()
                        if m_state == "recording":
                            pill_win.configure(bg="#FF5252")
                            pill_lbl.config(text=f"✥ {m_text}", fg="#FFD54F")
                            status_var.set(f"● {m_text}")
                        elif m_state == "transcribing":
                            pill_win.configure(bg="#FFD54F")
                            pill_lbl.config(text=f"✥ {m_text}", fg="#FFD54F")
                            status_var.set(f"● {m_text}")
                        elif m_state == "idle_vad":
                            pill_win.configure(bg="#FFD54F")
                            pill_lbl.config(text=f"✥ PIP-BOY: PIPER [F8] | {m_text}", fg="#FFD54F")
                            btn_mic_mode.config(text=" 🎙️ Mic: Manos Libres ", fg="#08110B", bg="#FFD54F")
                        elif m_state == "off":
                            pill_win.configure(bg="#26FF7E")
                            pill_lbl.config(text="✥ PIP-BOY: PIPER [F8] | 🎙️ Mic: OFF", fg="#81C784")
                            btn_mic_mode.config(text=" 🎙️ Mic: OFF ", fg="#81C784", bg="#13261A")
                        else:
                            pill_win.configure(bg="#26FF7E")
                            pill_lbl.config(text=f"✥ PIP-BOY: PIPER [F8] | {m_text}", fg="#26FF7E")
                            btn_mic_mode.config(text=f" 🎙️ Mic: PTT [{_ptt_tag()}] ", fg="#08110B", bg="#26FF7E")
                            btn_ptt_hold.config(text=f" 🎙️ Mantener para Hablar [{_ptt_tag()}] ")
                except queue.Empty:
                    pass

                if hide_at and time.monotonic() >= hide_at:
                    root.withdraw()
                    hide_at = 0.0

                root.after(45, poll)

            root.after(45, poll)
            root.mainloop()
        except Exception as e:
            print(f"[HUD] Overlay no disponible ({e}); usando consola.", flush=True)
