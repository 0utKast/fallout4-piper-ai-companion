"""Memoria episódica entre sesiones, Borrar Memoria y Restablecimiento de Fábrica para Piper Wright."""

import json
import threading
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import lore_rag
import personas
from decide import OLLAMA_URL
from prompt import persona_text

HERE = Path(__file__).parent
LOG_DIR = HERE / "logs"
GLOBAL_DIR = Path.home() / ".piper_ai_bridge"
RECAP_RULES = HERE / "prompts" / "recap.md"
SESSION_GAP_S = 20 * 60
JOURNAL_MAX = 15
USED_LINES_MAX = 50
_lock = threading.Lock()

DEFAULT_FRESH_JOURNAL_ES = [
    "Fundé Publick Occurrences en Diamond City después de que mis carteles hechos a mano salvaran mi pueblo natal del asesino de mi padre, el capitán Mayburn.",
    "Cuando el alcalde McDonough me cerró las puertas de Diamond City por publicar 'La Verdad Sintética', conocí a Azul del Refugio 111... y ahora perseguimos juntos el mayor reportaje de la Commonwealth.",
]

_live_clear_hook: Callable[[], None] | None = None
_live_factory_reset_hook: Callable[[], None] | None = None


def register_live_reset_hooks(
    on_clear_memory: Callable[[], None] | None = None,
    on_factory_reset: Callable[[], None] | None = None,
) -> None:
    global _live_clear_hook, _live_factory_reset_hook
    _live_clear_hook = on_clear_memory
    _live_factory_reset_hook = on_factory_reset


RECAP_SCHEMA = {
    "type": "object",
    "properties": {
        "session_summary": {
            "type": "string",
            "description": "1 o 2 frases en español con la voz de Piper resumiendo esta sesión de juego.",
        },
        "journal": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Lista de recuerdos clave en primera persona en español (máx. 15 frases cortas).",
        },
        "trust_delta": {"type": "integer", "enum": [-3, -2, -1, 0, 1, 2, 3]},
        "respect_delta": {"type": "integer", "enum": [-3, -2, -1, 0, 1, 2, 3]},
    },
    "required": ["session_summary", "journal", "trust_delta", "respect_delta"],
    "additionalProperties": False,
}


def _at(entry: dict) -> float:
    return datetime.fromisoformat(entry["at"]).timestamp()


def turns_after(stamp: str) -> list[dict]:
    turns = []
    if not LOG_DIR.exists():
        return turns
    for path in sorted(LOG_DIR.glob("20*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry["at"] > stamp:
                turns.append(entry)
    return turns


def split_sessions(turns: list[dict]) -> list[list[dict]]:
    sessions = []
    for t in turns:
        if sessions and _at(t) - _at(sessions[-1][-1]) < SESSION_GAP_S:
            sessions[-1].append(t)
        else:
            sessions.append([t])
    return sessions


def _transcript(turns: list[dict]) -> str:
    lines = []
    for t in turns[-150:]:
        s, d = t["snapshot"], t["decision"]
        when = datetime.fromisoformat(t["at"]).astimezone().strftime("%H:%M")
        what = s.get("event") or ""
        if s.get("hotkey"):
            what += f" ({s['hotkey']})"
        latest = (s.get("recent_events") or [""])[-1]
        world = s.get("world", {})
        place = world.get("location") or world.get("region") or ""
        row = f"{when} [{what}] {place}: {latest}"
        if d.get("say"):
            row += f' | Piper dijo: "{d["say"]}"'
        lines.append(row)
    return "\n".join(lines)


def _recap_koboldcpp(kobold_url: str, messages: list[dict]) -> dict:
    payload = {
        "messages": messages,
        "max_tokens": 450,
        "temperature": 0.6,
        "response_format": {"type": "json_object"},
        "stream": False,
    }
    req = urllib.request.Request(
        f"{kobold_url}/v1/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45.0) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    content = raw["choices"][0]["message"]["content"]
    return json.loads(content)


def recap(state: dict, turns: list[dict], model: str | None = None) -> dict:
    cfg = personas.current()
    model_name = model or cfg["ollama_model"]
    llm_backend = cfg.get("llm_backend", "auto")
    kobold_url = cfg.get("koboldcpp_url", "http://127.0.0.1:5001")
    system = RECAP_RULES.read_text(encoding="utf-8").rstrip() + "\n\n# Persona\n\n" + persona_text()
    known = {k: state.get(k) for k in ("trust", "respect", "journal", "last_session", "sessions")}
    body = (
        "WHAT SHE REMEMBERS SO FAR\n"
        + json.dumps(known, indent=1, ensure_ascii=False)
        + "\n\nTHE SESSION JUST ENDED\n"
        + _transcript(turns)
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": body},
    ]

    if llm_backend == "koboldcpp":
        r = _recap_koboldcpp(kobold_url, messages)
    else:
        payload = {
            "model": model_name,
            "messages": messages,
            "format": RECAP_SCHEMA,
            "stream": False,
            "keep_alive": -1,
            "options": {"temperature": 0.6, "repeat_penalty": 1.18, "num_ctx": 8192, "num_predict": 450},
        }
        req = urllib.request.Request(
            f"{OLLAMA_URL}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45.0) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            r = json.loads(raw["message"]["content"])
        except Exception:
            if llm_backend == "auto":
                r = _recap_koboldcpp(kobold_url, messages)
            else:
                raise
    said = [t["decision"]["say"] for t in turns if t["decision"].get("say")]
    ended = datetime.fromisoformat(turns[-1]["at"]).astimezone()

    state["trust"] = max(0, min(100, state["trust"] + int(r.get("trust_delta", 0))))
    state["respect"] = max(0, min(100, state["respect"] + int(r.get("respect_delta", 0))))
    state["journal"] = [j for j in r.get("journal", []) if j.strip()][-JOURNAL_MAX:]
    state["used_lines"] = (state.get("used_lines", []) + said)[-USED_LINES_MAX:]
    state["sessions"] = state.get("sessions", 0) + 1
    state["last_session"] = {
        "ended": ended.strftime("%Y-%m-%d %H:%M"),
        "summary": r.get("session_summary", ""),
    }
    state["summarized_through"] = turns[-1]["at"]

    LOG_DIR.mkdir(exist_ok=True)
    with (LOG_DIR / "recaps.jsonl").open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(
                {"at": datetime.now(timezone.utc).isoformat(), "turns": len(turns), "recap": r},
                ensure_ascii=False,
            )
            + "\n"
        )
    return state


def since_last_session(state: dict) -> str:
    last = state.get("last_session")
    if not last:
        return ""
    gap = datetime.now() - datetime.strptime(last["ended"], "%Y-%m-%d %H:%M")
    if gap.days >= 1:
        return f"hace {gap.days} día{'s' if gap.days > 1 else ''}"
    hours = gap.seconds // 3600
    if hours:
        return f"hace {hours} hora{'s' if hours > 1 else ''}"
    minutes = max(1, gap.seconds // 60)
    return f"hace {minutes} minuto{'s' if minutes > 1 else ''}"


def clear_episodic_memory(preserve_progression: bool = True) -> dict:
    """Borra la memoria conversacional/episódica de Piper (diario, frases recientes y logs JSONL)
    SIN tocar las ediciones personalizadas de Lore, Personalidad, Directivas ni Ajustes."""
    state_paths = [
        HERE / "state" / "piper.json",
        GLOBAL_DIR / "state" / "piper_es.json",
        GLOBAL_DIR / "state" / "piper.json",
    ]
    with _lock:
        saved_affinity = 500
        saved_flags: list[str] = []
        if preserve_progression:
            for sp in state_paths:
                if sp.is_file():
                    try:
                        existing = json.loads(sp.read_text(encoding="utf-8"))
                        saved_affinity = int(existing.get("affinity", 500))
                        saved_flags = list(existing.get("story_flags") or [])
                        break
                    except Exception:
                        continue

        fresh_state = {
            "trust": 60,
            "respect": 55,
            "affinity": saved_affinity,
            "story_flags": saved_flags,
            "companion_name": "Piper Wright",
            "newspaper": "Publick Occurrences (Diamond City)",
            "player_title": "Azul (Único Superviviente del Refugio 111)",
            "journal": list(DEFAULT_FRESH_JOURNAL_ES),
            "used_lines": [],
            "sessions": 0,
        }
        payload = json.dumps(fresh_state, indent=2, ensure_ascii=False)
        for sp in state_paths:
            try:
                sp.parent.mkdir(parents=True, exist_ok=True)
                sp.write_text(payload, encoding="utf-8")
            except Exception:
                pass

        cleared_logs = 0
        for ldir in (LOG_DIR, GLOBAL_DIR / "logs"):
            if ldir.is_dir():
                for lf in list(ldir.glob("*.jsonl")):
                    try:
                        lf.unlink()
                        cleared_logs += 1
                    except Exception:
                        pass

    return {"ok": True, "cleared_logs": cleared_logs, "preserved_progression": preserve_progression}


def trigger_clear_memory(preserve_progression: bool = True, notify_server: bool = True) -> dict:
    res = clear_episodic_memory(preserve_progression=preserve_progression)
    if _live_clear_hook is not None:
        try:
            _live_clear_hook()
            return res
        except Exception:
            pass
    if notify_server:
        try:
            req = urllib.request.Request(
                "http://127.0.0.1:7777/clear_memory",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=1.2):
                pass
        except Exception:
            pass
    return res


def factory_reset_all() -> dict:
    """Restablece TODO a sus valores originales de fábrica:
    1. Borra toda la memoria conversacional/episódica y logs JSONL.
    2. Restaura las fichas de Lore canónicas y `persona.md` de fábrica y reconstruye SQLite RAG.
    3. Restablece Ajustes, Sliders de Personalidad y Directivas de Prompt a `companion.ini`.
    4. Elimina las posiciones personalizadas del HUD."""
    mem_res = clear_episodic_memory(preserve_progression=False)
    docs_count = lore_rag.reset_lore_and_persona_to_factory_defaults()
    personas.reset_settings_to_factory_defaults()
    for hud_file in (
        HERE / "state" / "hud_layout.json",
        GLOBAL_DIR / "state" / "hud_layout.json",
        HERE / "state" / "wiki_cache_es.sqlite",
        GLOBAL_DIR / "state" / "wiki_cache_es.sqlite",
    ):
        try:
            if hud_file.is_file():
                hud_file.unlink()
        except Exception:
            pass
    return {"ok": True, "docs_indexed": docs_count, **mem_res}


def trigger_factory_reset(notify_server: bool = True) -> dict:
    res = factory_reset_all()
    if _live_factory_reset_hook is not None:
        try:
            _live_factory_reset_hook()
            return res
        except Exception:
            pass
    if notify_server:
        try:
            req = urllib.request.Request(
                "http://127.0.0.1:7777/factory_reset",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=1.5):
                pass
        except Exception:
            pass
    return res
