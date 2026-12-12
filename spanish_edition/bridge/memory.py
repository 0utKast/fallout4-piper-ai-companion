"""Memoria episódica entre sesiones, Borrar Memoria y Restablecimiento de Fábrica para Piper Wright."""

import json
import re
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
REFLECT_RULES = HERE / "prompts" / "reflect.md"
SESSION_GAP_S = 20 * 60
JOURNAL_MAX = 15
JOURNAL_PROMPT_MAX = 8
COMPLETED_QUESTS_MAX = 30
FACTION_VIEWS_MAX = 6
COMPANION_VIEWS_MAX = 6
USED_LINES_MAX = 50
_lock = threading.Lock()

_REFLECTION_HIGH_SIGNAL_EVENTS = frozenset(
    {
        "quest_progress",
        "quest_completed",
        "location_cleared",
        "location_arrived",
        "campfire",
        "reunion",
        "recruited",
        "dismissed",
        "affinity_like",
        "affinity_love",
        "affinity_dislike",
        "affinity_hate",
        "affinity_max_perk",
        "ally_hurt",
        "ally_healed",
        "player_chat",
    }
)

_TRIVIAL_CHAT_PATTERNS = (
    "qué hacemos",
    "que hacemos",
    "y ahora qué",
    "y ahora que",
    "buen combate",
    "buen tiro",
    "vámonos",
    "vamonos",
    "sígueme",
    "sigueme",
    "espera aquí",
    "espera aqui",
    "gracias",
    "vale",
    "ok",
    "hola piper",
    "oye piper",
    "what now",
    "good fight",
    "let's go",
)


def is_legacy_chat_dump(entry: str) -> bool:
    s = str(entry or "").strip().lower()
    return s.startswith("field note at ") or s.startswith("nota de campo en ")


def is_substantive_chat(text: str) -> bool:
    s = re.sub(r"\s+", " ", str(text or "")).strip().lower()
    if not s:
        return False
    stripped = re.sub(r"[?!.,'\"¿¡]+", "", s).strip()
    if stripped in _TRIVIAL_CHAT_PATTERNS or any(stripped.startswith(p) and len(stripped) <= len(p) + 6 for p in _TRIVIAL_CHAT_PATTERNS):
        return False
    words = s.split()
    return len(words) >= 5 or len(s) >= 28


def _reflection_transcript(turns: list[dict]) -> str:
    """Construye una transcripción de alta señal para reflexión (filtra combate rutinario, botín y charlas triviales)."""
    lines: list[str] = []
    for t in turns[-60:]:
        if not isinstance(t, dict):
            continue
        s = t.get("snapshot") or {}
        d = t.get("decision") or {}
        ev = str(s.get("event") or "").strip().lower()
        if ev not in _REFLECTION_HIGH_SIGNAL_EVENTS:
            continue
        if ev == "player_chat":
            ptxt = str(s.get("player_text") or "").strip()
            if not is_substantive_chat(ptxt):
                continue
        when = datetime.fromisoformat(t["at"]).astimezone().strftime("%H:%M") if t.get("at") else "--:--"
        world = s.get("world") or {}
        place = world.get("location") or world.get("region") or s.get("location_name") or ""
        if ev == "player_chat":
            p_name_t = personas.player_name()
            ptxt = str(s.get("player_text") or "").strip()[:140]
            row = f'{when} [chat @ {place}] {p_name_t} dijo: "{ptxt}"'
            if d.get("say"):
                row += f' | Piper respondió: "{str(d["say"])[:140]}"'
        else:
            latest = ((s.get("recent_events") or [""])[-1] or "")[:140]
            row = f"{when} [{ev}] {place}: {latest}"
        lines.append(row)
    return "\n".join(lines[-20:])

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

REFLECTION_SCHEMA = {
    "type": "object",
    "properties": {
        "player_opinion": {
            "type": "string",
            "description": "1 o 2 frases cortas en primera persona sobre la opinión formada del jugador.",
        },
        "world_outlook": {
            "type": "string",
            "description": "1 frase corta en primera persona sobre cómo percibe Piper la Commonwealth ahora.",
        },
        "faction_views": {
            "type": "object",
            "description": "Hasta 6 facciones relevantes mapeadas a opiniones breves en primera persona.",
        },
        "companion_views": {
            "type": "object",
            "description": "Hasta 6 compañeros/aliados conocidos mapeados a opiniones evolutivas en primera persona.",
        },
        "journal": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Notas de campo consolidadas de hitos importantes (máx. 8 frases cortas).",
        },
        "trust_delta": {"type": "integer", "enum": [-2, -1, 0, 1, 2]},
        "respect_delta": {"type": "integer", "enum": [-2, -1, 0, 1, 2]},
    },
    "required": ["player_opinion", "world_outlook", "faction_views", "companion_views", "journal", "trust_delta", "respect_delta"],
    "additionalProperties": False,
}


_CAMEL_ALIAS_TOKEN_RE = re.compile(
    r"\b(?:Hostile)?(?:Workshop|Settlement|Dungeon|Target|My|Quest|Radiant|Boss)"
    r"(?:Location|Settlement|Workshop|Target|Alias|Boss|NPC)\b"
)
_TURNIN_SENTENCE_PATTERNS = (
    re.compile(
        r"\b(?:i\s+need\s+to|i\s+should|i\s+must|need\s+to|should|time\s+to|better)\s+"
        r"(?:let\b.*\bknow|tell\b|report\s+back|return\s+to|talk\s+to|speak\s+(?:to|with)|"
        r"inform\b|head\s+back\s+to|check\s+in\s+with)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:he|she|they)(?:'ll|\s+will)\s+be\s+(?:excited|glad|happy|pleased)\s+to\s+(?:know|hear)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:tengo\s+que|debo|debería|necesito)\s+"
        r"(?:avisar|informar|volver\s+a|hablar\s+con|contarle|decírselo|regresar\s+(?:a|con))\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:se\s+alegrará|estará\s+encantad[oa])\s+de\s+saber\b",
        re.IGNORECASE,
    ),
)


def _alias_fallback_es(alias_name: str) -> str:
    low = (alias_name or "").lower()
    if "workshop" in low or "settlement" in low:
        return "el asentamiento"
    if any(tok in low for tok in ("location", "dungeon", "site", "camp", "area")):
        return "esa ubicación"
    return "el objetivo"


def sanitize_completed_quest_entry(title: str, outcome: str) -> tuple[str, str]:
    """Limpia etiquetas <Alias=...> sin resolver y recordatorios obsoletos de entrega en misiones completadas."""
    t_clean = (title or "").strip()
    if t_clean:
        t_clean = re.sub(r"\s*:\s*<Alias=[^>]+>", "", t_clean, flags=re.IGNORECASE)
        t_clean = re.sub(r"\s*-\s*<Alias=[^>]+>", "", t_clean, flags=re.IGNORECASE)
        t_clean = re.sub(r"\(\s*<Alias=[^>]+>\s*\)", "", t_clean, flags=re.IGNORECASE)
        t_clean = re.sub(r"<Alias=[^>]+>", "", t_clean, flags=re.IGNORECASE)
        t_clean = re.sub(
            r"\s*[:\-]\s*(?:Hostile)?(?:Workshop|Settlement|Dungeon|Target|My|Quest|Radiant|Boss)"
            r"(?:Location|Settlement|Workshop|Target|Alias|Boss|NPC)\b",
            "",
            t_clean,
        )
        t_clean = _CAMEL_ALIAS_TOKEN_RE.sub("", t_clean)
        t_clean = re.sub(r"<[^>]+>", "", t_clean)
        t_clean = re.sub(r"\s{2,}", " ", t_clean).strip(" :-,\t\r\n")

    o_clean = (outcome or "").strip()
    if o_clean:
        o_clean = re.sub(
            r"<Alias\s*=\s*([A-Za-z0-9_]+)(?:\.[^>]*)?>",
            lambda m: _alias_fallback_es(m.group(1)),
            o_clean,
            flags=re.IGNORECASE,
        )
        o_clean = _CAMEL_ALIAS_TOKEN_RE.sub(lambda m: _alias_fallback_es(m.group(0)), o_clean)
        o_clean = re.sub(r"<[Gg]lobal=[^>]+>", "", o_clean)
        o_clean = re.sub(r"<[^>]+>", "", o_clean)
        o_clean = re.sub(r"\s{2,}", " ", o_clean).strip()

        kept_sentences: list[str] = []
        for sent in re.split(r"(?<=[.!?])\s+", o_clean):
            s = sent.strip()
            if not s:
                continue
            if any(pat.search(s) for pat in _TURNIN_SENTENCE_PATTERNS):
                m_clause = re.match(
                    r"^(?:Now that|Once|Ahora que|Una vez que)\s+(.+?),\s+(.+)$",
                    s,
                    flags=re.IGNORECASE,
                )
                if m_clause:
                    head = m_clause.group(1).strip().rstrip(".,; ")
                    if head and not any(pat.search(head) for pat in _TURNIN_SENTENCE_PATTERNS):
                        head = head[0].upper() + head[1:]
                        kept_sentences.append(f"{head}.")
                continue
            kept_sentences.append(s)
        o_clean = " ".join(kept_sentences).strip()

    return t_clean, o_clean


def compute_relationship_stage(
    affinity: float | int,
    gift_of_gab: bool = False,
    romantic: bool = False,
) -> str:
    """Calcula la etapa orgánica de relación de Piper a partir de la afinidad, Don de Gentes y romance."""
    try:
        aff_val = float(0.0 if affinity is None else affinity)
    except Exception:
        aff_val = 0.0
    if romantic:
        return "Pareja Romántica / Amor Correspondido (Vínculo Emocional y Físico)"
    if aff_val <= -750:
        return "Hostil / Distanciada"
    if aff_val <= -250:
        return "Desconfiada / Tensa"
    if aff_val < 250:
        return "Compañera de Escuadrón / Neutral"
    if aff_val < 750:
        return "Amiga / Compañera de Confianza"
    if gift_of_gab or aff_val >= 1000:
        return "Confidente Íntima / Máxima Afinidad (Don de Gentes)"
    return "Confidente Cercana"


def ensure_memory_schema(state: dict) -> dict:
    """Garantiza campos compatibles de memoria persistente de misiones y opiniones."""
    if not isinstance(state, dict):
        state = {}
    out = dict(state)
    out.setdefault("trust", 60)
    out.setdefault("respect", 55)
    out.setdefault("affinity", 0)
    out["gift_of_gab"] = bool(out.get("gift_of_gab", False))
    out["romantic"] = bool(out.get("romantic", False))
    out["lovers_embrace"] = bool(out.get("lovers_embrace", False))
    out["relationship_stage"] = compute_relationship_stage(
        out.get("affinity", 0),
        out["gift_of_gab"],
        out["romantic"],
    )
    out.setdefault("story_flags", [])
    out.setdefault("journal", list(DEFAULT_FRESH_JOURNAL_ES))
    if not isinstance(out.get("completed_quests"), list):
        out["completed_quests"] = []
    else:
        healed_quests: list[dict] = []
        for q_item in out["completed_quests"]:
            if not isinstance(q_item, dict):
                continue
            q_copy = dict(q_item)
            raw_t = str(q_copy.get("title") or "").strip()
            raw_o = str(q_copy.get("outcome") or "").strip()
            if raw_t:
                c_t, c_o = sanitize_completed_quest_entry(raw_t, raw_o)
                q_copy["title"] = (c_t or raw_t)[:120]
                if raw_o and not c_o:
                    st_num = int(q_copy.get("stage") or 0)
                    q_copy["outcome"] = f"Completada en etapa {st_num}" if st_num > 0 else "Completada"
                else:
                    q_copy["outcome"] = c_o[:220]
            healed_quests.append(q_copy)
        out["completed_quests"] = healed_quests
    if not isinstance(out.get("player_opinion"), str):
        out["player_opinion"] = ""
    if not isinstance(out.get("faction_views"), dict):
        out["faction_views"] = {}
    if not isinstance(out.get("companion_views"), dict):
        out["companion_views"] = {}
    if not isinstance(out.get("world_outlook"), str):
        out["world_outlook"] = ""
    if not isinstance(out.get("last_reflection_at"), str):
        out["last_reflection_at"] = ""
    try:
        out["reflection_count"] = int(out.get("reflection_count") or 0)
    except Exception:
        out["reflection_count"] = 0
    if not isinstance(out.get("reflected_through"), str):
        out["reflected_through"] = ""
    return out


def record_completed_quest(
    state: dict,
    quest_entry: dict,
    is_baseline: bool = False,
) -> tuple[dict, bool]:
    """Registra una misión completada y su desenlace evitando duplicados; devuelve (estado, hubo_cambios)."""
    st = ensure_memory_schema(state)
    if not isinstance(quest_entry, dict):
        return st, False
    q_key = str(quest_entry.get("quest_key") or "").strip()
    raw_title = str(quest_entry.get("title") or "").strip()
    raw_outcome = str(quest_entry.get("outcome") or "").strip()
    title, outcome = sanitize_completed_quest_entry(raw_title, raw_outcome)
    if not title:
        return st, False
    stage = int(quest_entry.get("stage") or 0)
    if raw_outcome and not outcome:
        outcome = f"Completada en etapa {stage}" if stage > 0 else "Completada"
    outcome = outcome[:220]
    category = str(quest_entry.get("category") or "Misión").strip()
    location = str(quest_entry.get("location") or "").strip()[:80]
    day = int(quest_entry.get("day") or 0)
    now_iso = datetime.now(timezone.utc).isoformat()

    quests = [dict(q) for q in st["completed_quests"] if isinstance(q, dict)]
    title_low = title.lower()
    for idx, existing in enumerate(quests):
        ex_key = str(existing.get("quest_key") or "").strip()
        ex_title = str(existing.get("title") or "").strip().lower()
        if (q_key and ex_key == q_key) or (ex_title == title_low):
            old_stage = int(existing.get("stage") or 0)
            old_out = str(existing.get("outcome") or "").strip()
            if stage > old_stage or (outcome and outcome != old_out and not old_out):
                existing["stage"] = max(stage, old_stage)
                if outcome:
                    existing["outcome"] = outcome
                if location and not existing.get("location"):
                    existing["location"] = location
                if not is_baseline:
                    existing["reflected"] = False
                quests[idx] = existing
                st["completed_quests"] = quests[-COMPLETED_QUESTS_MAX:]
                return st, True
            return st, False

    quests.append(
        {
            "quest_key": q_key or title_low[:40],
            "title": title[:120],
            "category": category,
            "stage": stage,
            "outcome": outcome,
            "location": location,
            "day": day,
            "recorded_at": now_iso,
            "baseline": bool(is_baseline),
            "reflected": bool(is_baseline),
        }
    )
    st["completed_quests"] = quests[-COMPLETED_QUESTS_MAX:]
    return st, True


def _repair_llm_json_text(text: str) -> str:
    """Aplica reparaciones estructurales seguras para fallos de puntuación JSON en modelos locales."""
    repaired = (text or "").replace("\u201c", "'").replace("\u201d", "'")
    repaired = re.sub(r",\s*([}\]])", r"\1", repaired)
    repaired = re.sub(r'(["\d\}\]]|true|false|null)[ \t]*\r?\n([ \t]*")', r'\1,\n\2', repaired)
    return repaired


def _parse_llm_json(raw_text: str) -> dict:
    txt = (raw_text or "").strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt, flags=re.S | re.I).strip()
    candidates = [txt]
    m = re.search(r"\{.*\}", txt, flags=re.S)
    if m:
        block = m.group(0).strip()
        if block not in candidates:
            candidates.append(block)
    for cand in candidates:
        for attempt_txt in (cand, _repair_llm_json_text(cand)):
            try:
                parsed = json.loads(attempt_txt)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                pass
    raise ValueError("La respuesta de reflexión no contiene JSON válido")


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


def _call_reflection_llm(messages: list[dict], model: str | None = None) -> dict:
    cfg = personas.current()
    model_name = model or cfg["ollama_model"]
    llm_backend = cfg.get("llm_backend", "auto")
    kobold_url = str(cfg.get("koboldcpp_url", "http://127.0.0.1:5001") or "http://127.0.0.1:5001").rstrip("/")

    def _run_kobold(msg_list: list[dict], max_tok: int, temp: float) -> dict:
        payload = {
            "messages": msg_list,
            "max_tokens": max_tok,
            "temperature": temp,
            "response_format": {"type": "json_object"},
            "stream": False,
        }
        req = urllib.request.Request(
            f"{kobold_url}/v1/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=35.0) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        return _parse_llm_json(raw["choices"][0]["message"]["content"])

    def _run_ollama_or_auto(msg_list: list[dict], max_tok: int, temp: float) -> dict:
        if llm_backend == "koboldcpp":
            return _run_kobold(msg_list, max_tok, temp)
        payload = {
            "model": model_name,
            "messages": msg_list,
            "format": REFLECTION_SCHEMA,
            "stream": False,
            "keep_alive": -1,
            "options": {"temperature": temp, "repeat_penalty": 1.15, "num_ctx": 4096, "num_predict": max_tok},
        }
        req = urllib.request.Request(
            f"{OLLAMA_URL}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=35.0) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            return _parse_llm_json(raw["message"]["content"])
        except Exception:
            if llm_backend == "auto":
                return _run_kobold(msg_list, max_tok, temp)
            raise

    try:
        return _run_ollama_or_auto(messages, max_tok=640, temp=0.35)
    except (json.JSONDecodeError, ValueError):
        retry_messages = list(messages) + [
            {
                "role": "user",
                "content": (
                    "CORRECCIÓN DE FORMATO CRÍTICA: Devuelve únicamente JSON compacto y estrictamente válido que cumpla REFLECTION_SCHEMA, "
                    "con comillas ASCII rectas, comas correctas entre claves y sin comas sobrantes al final."
                ),
            }
        ]
        return _run_ollama_or_auto(retry_messages, max_tok=720, temp=0.20)


def reflect_background(
    state: dict,
    turns: list[dict] | None = None,
    abort_event: threading.Event | None = None,
    model: str | None = None,
) -> tuple[dict, dict]:
    """Ejecuta una reflexión silenciosa en segundo plano para actualizar opinión sobre el jugador, facciones y diario."""
    if abort_event is not None and abort_event.is_set():
        raise InterruptedError("Reflexión cancelada antes de iniciar")

    st = ensure_memory_schema(state)
    turns_list = list(turns or [])
    rules_txt = (
        REFLECT_RULES.read_text(encoding="utf-8").rstrip()
        if REFLECT_RULES.is_file()
        else RECAP_RULES.read_text(encoding="utf-8").rstrip()
    )
    system = rules_txt + "\n\n# Persona\n\n" + persona_text()

    p_name = personas.player_name()
    clean_prior_journal = [
        str(j).strip()
        for j in (st.get("journal") or [])
        if str(j).strip() and not is_legacy_chat_dump(str(j))
    ][-JOURNAL_PROMPT_MAX:]
    observed_squad: list[str] = []
    for t in turns_list[-60:]:
        if not isinstance(t, dict):
            continue
        snap_t = t.get("snapshot") or {}
        for cn in snap_t.get("party_companion_names") or []:
            cns = str(cn or "").strip()
            if cns and cns not in observed_squad:
                observed_squad.append(cns)
        for role_k, name_k in (("killer_role", "killer_name"), ("healer_role", "healer_name")):
            if str(snap_t.get(role_k) or "").strip().lower() == "ally":
                an = str(snap_t.get(name_k) or "").strip()
                if an and an not in observed_squad:
                    observed_squad.append(an)
        ally_n = str(snap_t.get("ally_name") or "").strip()
        if ally_n and ally_n not in observed_squad:
            observed_squad.append(ally_n)

    existing_dossier = {
        "player_name": p_name,
        "affinity": st.get("affinity", 0),
        "gift_of_gab": bool(st.get("gift_of_gab", False)),
        "romantic": bool(st.get("romantic", False)),
        "lovers_embrace": bool(st.get("lovers_embrace", False)),
        "relationship_stage": st.get("relationship_stage")
        or compute_relationship_stage(
            st.get("affinity", 0),
            bool(st.get("gift_of_gab", False)),
            bool(st.get("romantic", False)),
        ),
        "story_flags": st.get("story_flags") or [],
        "trust": st.get("trust", 60),
        "respect": st.get("respect", 55),
        "player_opinion": st.get("player_opinion", ""),
        "world_outlook": st.get("world_outlook", ""),
        "faction_views": st.get("faction_views", {}),
        "companion_views": st.get("companion_views", {}),
        "observed_squadmates": observed_squad[:8],
        "journal": clean_prior_journal,
    }
    completed_brief = [
        {
            "title": q.get("title", ""),
            "pipboy_log": q.get("outcome", ""),
            "location": q.get("location", ""),
            "new": not bool(q.get("reflected")),
        }
        for q in (st.get("completed_quests") or [])[-12:]
    ]
    recent_activity = _reflection_transcript(turns_list[-60:]) if turns_list else ""
    if not recent_activity:
        recent_activity = "(Sin eventos de alta señal ni conversaciones sustanciales desde la última revisión.)"
    body = (
        "EXISTING_DOSSIER\n"
        + json.dumps(existing_dossier, indent=1, ensure_ascii=False)
        + f"\n\nPLAYER_PIPBOY_QUEST_LOG (NOTA: Los logs del Pip-Boy usan 'yo'/'me'/'I'/'me' para {p_name}, NO para Piper — reescribe desde la perspectiva de Piper como compañera de {p_name})\n"
        + json.dumps(completed_brief, indent=1, ensure_ascii=False)
        + "\n\nHIGH_SIGNAL_ACTIVITY\n"
        + recent_activity
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": body},
    ]

    r = _call_reflection_llm(messages, model=model)
    if abort_event is not None and abort_event.is_set():
        raise InterruptedError("Reflexión abortada por evento prioritario del jugador")

    p_op = re.sub(r"\s+", " ", str(r.get("player_opinion") or st.get("player_opinion") or "")).strip()[:240]
    w_out = re.sub(r"\s+", " ", str(r.get("world_outlook") or st.get("world_outlook") or "")).strip()[:180]

    raw_factions = r.get("faction_views")
    clean_factions: dict[str, str] = {}
    if isinstance(raw_factions, dict):
        for fk, fv in list(raw_factions.items()):
            k_clean = re.sub(r"\s+", " ", str(fk or "")).strip()[:48]
            v_clean = re.sub(r"\s+", " ", str(fv or "")).strip()[:160]
            if k_clean and v_clean:
                clean_factions[k_clean] = v_clean
            if len(clean_factions) >= FACTION_VIEWS_MAX:
                break
    elif isinstance(st.get("faction_views"), dict):
        clean_factions = dict(list(st["faction_views"].items())[:FACTION_VIEWS_MAX])

    raw_companions = r.get("companion_views")
    clean_companions: dict[str, str] = {}
    if isinstance(raw_companions, dict):
        for ck, cv in list(raw_companions.items()):
            k_clean = re.sub(r"\s+", " ", str(ck or "")).strip()[:48]
            v_clean = re.sub(r"\s+", " ", str(cv or "")).strip()[:160]
            if k_clean and v_clean:
                clean_companions[k_clean] = v_clean
            if len(clean_companions) >= COMPANION_VIEWS_MAX:
                break
    elif isinstance(st.get("companion_views"), dict):
        clean_companions = dict(list(st["companion_views"].items())[:COMPANION_VIEWS_MAX])

    raw_journal = r.get("journal")
    if isinstance(raw_journal, list) and any(str(j).strip() and not is_legacy_chat_dump(str(j)) for j in raw_journal):
        clean_journal = [
            re.sub(r"\s+", " ", str(j)).strip()[:160]
            for j in raw_journal
            if str(j).strip() and not is_legacy_chat_dump(str(j))
        ][-JOURNAL_PROMPT_MAX:]
    else:
        clean_journal = (clean_prior_journal or list(DEFAULT_FRESH_JOURNAL_ES))[-JOURNAL_PROMPT_MAX:]

    try:
        t_delta = max(-2, min(2, int(r.get("trust_delta", 0))))
    except Exception:
        t_delta = 0
    try:
        r_delta = max(-2, min(2, int(r.get("respect_delta", 0))))
    except Exception:
        r_delta = 0

    st["trust"] = max(0, min(100, int(st.get("trust", 60)) + t_delta))
    st["respect"] = max(0, min(100, int(st.get("respect", 55)) + r_delta))
    st["player_opinion"] = p_op
    st["world_outlook"] = w_out
    st["faction_views"] = clean_factions
    st["companion_views"] = clean_companions
    st["journal"] = clean_journal
    for q in st["completed_quests"]:
        if isinstance(q, dict):
            q["reflected"] = True
    now_iso = datetime.now(timezone.utc).isoformat()
    st["last_reflection_at"] = now_iso
    st["reflection_count"] = int(st.get("reflection_count") or 0) + 1
    if turns_list and turns_list[-1].get("at"):
        st["reflected_through"] = str(turns_list[-1]["at"])
    else:
        st["reflected_through"] = now_iso

    LOG_DIR.mkdir(exist_ok=True)
    with (LOG_DIR / "reflections.jsonl").open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(
                {
                    "at": now_iso,
                    "turns": len(turns_list),
                    "completed_quests_count": len(st["completed_quests"]),
                    "reflection": {
                        "player_opinion": p_op,
                        "world_outlook": w_out,
                        "faction_views": clean_factions,
                        "companion_views": clean_companions,
                        "journal_count": len(clean_journal),
                        "trust_delta": t_delta,
                        "respect_delta": r_delta,
                    },
                },
                ensure_ascii=False,
            )
            + "\n"
        )
    return st, r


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
        saved_affinity = 0
        saved_flags: list[str] = []
        saved_gab = False
        saved_rom = False
        if preserve_progression:
            for sp in state_paths:
                if sp.is_file():
                    try:
                        existing = json.loads(sp.read_text(encoding="utf-8"))
                        saved_affinity = int(existing.get("affinity", 0))
                        saved_flags = list(existing.get("story_flags") or [])
                        saved_gab = bool(existing.get("gift_of_gab", False))
                        saved_rom = bool(existing.get("romantic", False))
                        break
                    except Exception:
                        continue

        fresh_state = {
            "trust": 60,
            "respect": 55,
            "affinity": saved_affinity,
            "gift_of_gab": saved_gab,
            "romantic": saved_rom,
            "lovers_embrace": False,
            "relationship_stage": compute_relationship_stage(saved_affinity, saved_gab, saved_rom),
            "story_flags": saved_flags,
            "companion_name": "Piper Wright",
            "newspaper": "Publick Occurrences (Diamond City)",
            "player_title": "Azul (Único Superviviente del Refugio 111)",
            "journal": list(DEFAULT_FRESH_JOURNAL_ES),
            "completed_quests": [],
            "player_opinion": "",
            "faction_views": {},
            "companion_views": {},
            "world_outlook": "",
            "last_reflection_at": "",
            "reflection_count": 0,
            "reflected_through": "",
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
