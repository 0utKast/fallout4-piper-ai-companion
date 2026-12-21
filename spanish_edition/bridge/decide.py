"""Motor de Decisión 100% Local para Piper Wright compatible con Ollama (:11434) y KoboldCpp/llama-server (:5001) con streaming por cláusulas, temperatura y longitud configurables, y soporte nativo para Qwen 3 / 3.5."""

import http.client
import json
import os
from pathlib import Path
import re
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable

import diag_log
import personas
from prompt import system_prompt, user_message
from schema import validate

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
_ollama_autostart_lock = False
_resolved_ollama_models: dict[str, str] = {}
_ollama_probe_cache: tuple[float, str, bool] = (0.0, "", False)
_kobold_probe_cache: dict[str, tuple[float, dict | None]] = {}
_kobold_llm_down_until: dict[str, float] = {}
_kobold_model_name_cache: dict[str, tuple[float, str]] = {}

_THINK_BLOCK_RE = re.compile(r"<think>[\s\S]*?(?:</think>|$)", flags=re.IGNORECASE)
_CODE_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", flags=re.IGNORECASE)


def will_use_kobold_llm(cfg: dict | None = None) -> bool:
    """Devuelve True si el backend LLM activo resuelve a KoboldCpp en lugar de Ollama."""
    global _ollama_probe_cache
    if cfg is None:
        cfg = personas.current()
    backend = str(cfg.get("llm_backend", "auto") or "auto").strip().lower()
    if backend == "koboldcpp":
        return True
    if backend == "ollama":
        return False
    now = time.monotonic()
    if isinstance(_ollama_probe_cache, tuple) and len(_ollama_probe_cache) == 3:
        cached_at, cached_url, cached_up = _ollama_probe_cache
        if cached_url == OLLAMA_URL and (now - cached_at) < 5.0:
            return not cached_up
    ollama_up = False
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=0.35) as r:
            ollama_up = r.status == 200
    except Exception:
        ollama_up = False
    _ollama_probe_cache = (now, OLLAMA_URL, ollama_up)
    return not ollama_up


def _strip_thinking_and_fences(raw_text: str) -> str:
    if not raw_text:
        return ""
    cleaned = _THINK_BLOCK_RE.sub("", raw_text)
    cleaned = _CODE_FENCE_RE.sub("", cleaned.strip())
    return cleaned.strip()


def _normalize_model_key(name: str) -> str:
    return re.sub(r"[^a-z0-9.]", "", (name or "").lower())


def _resolve_ollama_model(preferred_model: str) -> str:
    """Comprueba Ollama /api/tags y devuelve `preferred_model` si está instalado, o selecciona automáticamente
    un modelo local instalado para evitar errores HTTP 404."""
    if preferred_model in _resolved_ollama_models:
        return _resolved_ollama_models[preferred_model]
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=1.5) as r:
            if r.status == 200:
                data = json.loads(r.read().decode("utf-8", errors="replace"))
                installed = [m.get("name", "").strip() for m in (data.get("models") or []) if m.get("name")]
                if not installed:
                    return preferred_model
                if preferred_model in installed:
                    _resolved_ollama_models[preferred_model] = preferred_model
                    return preferred_model
                if f"{preferred_model}:latest" in installed:
                    resolved = f"{preferred_model}:latest"
                    _resolved_ollama_models[preferred_model] = resolved
                    return resolved
                pref_lower = preferred_model.lower().strip()
                for m_name in installed:
                    if m_name.lower() == pref_lower or m_name.lower() == f"{pref_lower}:latest":
                        _resolved_ollama_models[preferred_model] = m_name
                        return m_name
                pref_norm = _normalize_model_key(preferred_model)
                if pref_norm:
                    for m_name in installed:
                        m_norm = _normalize_model_key(m_name)
                        m_base_norm = _normalize_model_key(m_name.split(":", 1)[0])
                        if m_norm == pref_norm or m_base_norm == pref_norm or m_norm.startswith(pref_norm):
                            print(
                                f"[Ollama] Modelo configurado '{preferred_model}' asociado a '{m_name}'.",
                                flush=True,
                            )
                            _resolved_ollama_models[preferred_model] = m_name
                            return m_name
                for cand in (
                    "qwen2.5:7b",
                    "qwen2.5:14b",
                    "qwen3.5:9b",
                    "qwen3:8b",
                    "qwen3:14b",
                    "qwen2.5:3b",
                    "qwen2.5:latest",
                ):
                    if cand in installed:
                        print(
                            f"[Ollama] Modelo '{preferred_model}' no encontrado; usando '{cand}'.",
                            flush=True,
                        )
                        _resolved_ollama_models[preferred_model] = cand
                        return cand
                for m_name in installed:
                    if m_name.lower().startswith("qwen"):
                        print(
                            f"[Ollama] Modelo '{preferred_model}' no encontrado; usando '{m_name}'.",
                            flush=True,
                        )
                        _resolved_ollama_models[preferred_model] = m_name
                        return m_name
                chosen = installed[0]
                print(
                    f"[Ollama] Modelo '{preferred_model}' no encontrado; usando '{chosen}'.",
                    flush=True,
                )
                _resolved_ollama_models[preferred_model] = chosen
                return chosen
    except Exception:
        pass
    return preferred_model


def ensure_ollama_running() -> bool:
    """Comprueba si Ollama responde en 127.0.0.1:11434 y, si está detenido, inicia la app oficial."""
    global _ollama_autostart_lock
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=1.5) as r:
            if r.status == 200:
                return True
    except Exception:
        pass

    if _ollama_autostart_lock:
        return False
    _ollama_autostart_lock = True
    try:
        ollama_dir = Path.home() / "AppData" / "Local" / "Programs" / "Ollama"
        started_any = False
        if hasattr(os, "startfile") and ollama_dir.is_dir():
            for entry in sorted(ollama_dir.iterdir()):
                if entry.stem.lower() == "ollama app":
                    print("[Ollama] Servicio local detenido. Iniciando Ollama automáticamente...", flush=True)
                    os.startfile(str(entry))
                    started_any = True
                    break
        if not started_any:
            return False

        for _ in range(24):
            time.sleep(0.5)
            try:
                with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=1.5) as r:
                    if r.status == 200:
                        print("[Ollama] Servicio local activo en 127.0.0.1:11434.", flush=True)
                        return True
            except Exception:
                pass
    except Exception as e:
        print(f"[Ollama] No se pudo auto-iniciar Ollama: {e}", flush=True)
    finally:
        _ollama_autostart_lock = False
    return False


FALLBACK_ACTION = {
    "reason": "default local fallback",
    "action": "follow",
    "target": "",
    "say": "",
    "mood": "optimistic",
    "trust_delta": 0,
    "respect_delta": 0,
    "memory_note": "",
}

_SAY_PARTIAL_RE = re.compile(
    r'"(?:say|text|response|message|reply|answer|dialogue|line|texto|respuesta|mensaje|comentario)"\s*:\s*"((?:[^"\\]|\\.)*)(")?'
)
_CLAUSE_RE_CACHE: dict[int, re.Pattern] = {}


def _get_clause_boundary_re(min_words: int = 3) -> re.Pattern:
    mw = max(1, int(min_words))
    pat = _CLAUSE_RE_CACHE.get(mw)
    if pat is None:
        if mw <= 1:
            expr = r"^(\S+[.!?])(\s+)|^((?:\S+\s+){4,}\S+[;—])(\s+)"
        else:
            expr = rf"^((?:\S+\s+){{{mw - 1},}}\S+[.!?])(\s+)|^((?:\S+\s+){{{max(4, mw + 2)},}}\S+[;—])(\s+)"
        pat = re.compile(expr)
        _CLAUSE_RE_CACHE[mw] = pat
    return pat


_CLAUSE_BOUNDARY_RE = _get_clause_boundary_re(4)
_ABBREV_TOKENS = {
    "mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "lt.", "capt.", "sgt.", "col.",
    "gen.", "cpl.", "pvt.", "jr.", "sr.", "vs.", "etc.", "inc.", "corp.", "co.",
    "no.", "srta.", "sra.", "dra.", "ud.", "uds.",
}
_CLAUSE_END_RE = re.compile(r"([.!?]+|[;—])(\s+)")
_COMMA_FALLBACK_RE = re.compile(r"([,;:–—])(\s+)")


def _is_abbreviation_token(word: str) -> bool:
    tok = (word or "").lstrip("\"'([¡¿«").lower()
    if tok in _ABBREV_TOKENS:
        return True
    if len(tok) == 2 and tok[0].isalpha() and tok[1] == ".":
        return True
    if len(tok) <= 8 and re.fullmatch(r"(?:[a-z]\.){2,}", tok):
        return True
    return False


def _extract_next_stream_clause(
    rem: str,
    min_words: int,
    max_first_words: int = 0,
) -> tuple[str, int] | None:
    """Extrae la siguiente cláusula hablada completa durante el streaming respetando abreviaturas."""
    for m in _CLAUSE_END_RE.finditer(rem):
        punct = m.group(1)
        cand = rem[: m.end(1)].strip()
        words = cand.split()
        if not words:
            continue
        if punct == "." and _is_abbreviation_token(words[-1]):
            continue
        req_words = (
            max(1, min_words)
            if punct[0] in ".!?"
            else (max(1, min_words) if max_first_words > 0 else max(5, min_words + 2))
        )
        if len(words) >= req_words:
            return cand, m.end()

    if max_first_words > 0 and len(rem.split()) > max_first_words + 1:
        best_cm = None
        for cm in _COMMA_FALLBACK_RE.finditer(rem):
            head_words = len(rem[: cm.end(1)].split())
            if 1 <= head_words <= max_first_words + 1:
                best_cm = cm
            else:
                break
        if best_cm is not None:
            return rem[: best_cm.end(1)].strip(), best_cm.end()
    return None


@dataclass
class Result:
    decision: dict
    model: str
    latency_s: float
    eval_count: int = 0
    tokens_per_s: float = 0.0
    ttfa_s: float = 0.0
    streamed_voice: bool = False
    problems: list = None
    error: str = ""

    def __post_init__(self):
        if self.problems is None:
            self.problems = []


def _trim_say(text: str, max_chars: int) -> str:
    text = (text or "").strip()
    if len(text) <= max_chars:
        for sep in (".", "!", "?"):
            if text.endswith(sep):
                return text
    cut = text[:max_chars]
    for sep in (". ", "! ", "? ", ".", "!", "?"):
        idx = cut.rfind(sep)
        if idx > 35:
            return cut[: idx + 1].strip()
    return cut.rsplit(" ", 1)[0].strip() + "."


_STAGE_CUE_RE = re.compile(r"\*([^*\n]{1,60})\*|\[([^\]\n]{1,40})\]")


def _infer_cue_from_text(text: str) -> str:
    low = (text or "").lower()
    if any(k in low for k in (
        "angry", "mad", "furious", "stern", "glare", "scowl", "cross", "crossed", "arms",
        "annoy", "irritat", "point", "snarl", "frown", "enfad", "furi", "molest", "brazos",
        "señal", "ceño", "damn it", "bastard", "hell no", "shut up", "no way", "maldit",
    )):
        return "angry"
    if any(k in low for k in (
        "concern", "worry", "worried", "sad", "somber", "nervous", "sigh", "think", "thought",
        "careful", "afraid", "scared", "preocup", "trist", "suspir", "pens", "cuidado", "tem",
    )):
        return "concerned"
    if any(k in low for k in (
        "sarcast", "smirk", "shrug", "eye roll", "eyebrow", "teas", "amuse", "chuckle",
        "scoff", "playful", "iron", "wry", "confident", "burl", "encog", "sonrisa irón",
        "ceja", "segur", "irón", "yeah right", "sure, blue",
    )):
        return "sarcastic"
    if any(k in low for k in (
        "smile", "grin", "warm", "happy", "cheer", "laugh", "flirt", "affection", "love",
        "hug", "wink", "nod", "proud", "grateful", "sonr", "cálid", "feliz", "alegr", "rís",
        "coquet", "cariñ", "amo", "orgull", "asient", "guiñ",
    )):
        return "warm"
    return ""


def extract_and_strip_stage_cues(text: str) -> tuple[str, str]:
    """Elimina acotaciones `*gestos*` o `[acciones]` antes del TTS y devuelve `(texto_limpio, pista_gesto)`."""
    if not text:
        return "", ""
    cues: list[str] = []

    def _repl(m: re.Match) -> str:
        inner = (m.group(1) or m.group(2) or "").strip()
        if inner:
            cues.append(inner)
        return " "

    cleaned = _STAGE_CUE_RE.sub(_repl, text)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    hint = _infer_cue_from_text(" ".join(cues)) if cues else ""
    return cleaned, hint


def resolve_direct_cinematic_cue(
    mood: str = "",
    gesture: str = "",
    text: str = "",
    stage_hint: str = "",
) -> str:
    """Asigna emoción/gesto/acotación a uno de los 4 slots expresivos del ESP."""
    g = (gesture or "").strip().lower()
    if g in ("warm", "friendly", "happy", "flirty", "flirting", "cheerful", "affectionate", "calido", "cálido", "feliz"):
        return "warm"
    if g in ("sarcastic", "amused", "confident", "smirk", "shrug", "teasing", "pointing", "explain", "sarcastico", "sarcástico", "seguro"):
        return "sarcastic"
    if g in ("angry", "stern", "irritated", "defiant", "disgusted", "cross_arms", "annoyed", "enfadado", "serio"):
        return "angry"
    if g in ("concerned", "worried", "thinking", "sad", "nervous", "somber", "careful", "puzzled", "preocupado", "pensativo"):
        return "concerned"
    if stage_hint in ("warm", "sarcastic", "angry", "concerned"):
        return stage_hint
    m_cue = _infer_cue_from_text(mood)
    if m_cue:
        return m_cue
    t_cue = _infer_cue_from_text(text)
    if t_cue:
        return t_cue
    return "warm"


def _clean_partial_say(raw_escaped: str) -> str:
    text = raw_escaped.replace('\\"', '"').replace("\\n", " ").replace("\\t", " ")
    text = _STAGE_CUE_RE.sub(" ", text)
    text = re.sub(r"[^\x00-\xFF¡¿«»—–’'\"…]+", "", text)
    text = re.sub(r"\s{2,}", " ", text).lstrip()
    return text


def _is_kobold_transport_drop(exc: BaseException) -> bool:
    reason = getattr(exc, "reason", None)
    for item in (exc, reason):
        if item is None:
            continue
        if isinstance(
            item,
            (
                ConnectionRefusedError,
                ConnectionResetError,
                ConnectionAbortedError,
                BrokenPipeError,
                http.client.RemoteDisconnected,
            ),
        ):
            return True
        if isinstance(item, OSError):
            if getattr(item, "winerror", None) in (10053, 10054, 10061):
                return True
            if getattr(item, "errno", None) in (10053, 10054, 10061, 32, 104, 111):
                return True
    return False


def _is_timeout_err(exc: BaseException) -> bool:
    reason = getattr(exc, "reason", None)
    for item in (exc, reason):
        if item is None:
            continue
        if isinstance(item, (TimeoutError, socket.timeout)):
            return True
        if isinstance(item, OSError) and getattr(item, "winerror", None) == 10060:
            return True
    return False


def probe_kobold_capabilities(kobold_url: str, timeout_s: float = 0.5, force: bool = False) -> dict | None:
    """Consulta /api/extra/version en KoboldCpp (caché corta) para comprobar disponibilidad, versión y soporte TTS/LLM."""
    base_url = (kobold_url or "http://127.0.0.1:5001").rstrip("/")
    now = time.monotonic()
    if not force and base_url in _kobold_probe_cache:
        ts_p, cached_caps = _kobold_probe_cache[base_url]
        ttl = 3.0 if isinstance(cached_caps, dict) else 2.0
        if (now - ts_p) < ttl:
            return cached_caps
    try:
        req = urllib.request.Request(f"{base_url}/api/extra/version", method="GET")
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            if resp.status == 200:
                caps = json.loads(resp.read().decode("utf-8", errors="replace"))
                if isinstance(caps, dict):
                    _kobold_probe_cache[base_url] = (time.monotonic(), caps)
                    return caps
    except Exception:
        pass
    _kobold_probe_cache[base_url] = (time.monotonic(), None)
    return None


def abort_kobold_generation(kobold_url: str, timeout_s: float = 1.2) -> bool:
    """Envía POST /api/extra/abort para liberar el worker único de KoboldCpp si una petición expira por timeout."""
    base_url = (kobold_url or "http://127.0.0.1:5001").rstrip("/")
    try:
        req = urllib.request.Request(
            f"{base_url}/api/extra/abort",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            return resp.status == 200
    except Exception:
        return False


def get_kobold_model_name(kobold_url: str, timeout_s: float = 0.35) -> str:
    """Consulta GET /api/v1/model en KoboldCpp (caché corta) para mostrar el modelo real cargado en logs y cabecera."""
    base_url = (kobold_url or "http://127.0.0.1:5001").rstrip("/")
    now = time.monotonic()
    if base_url in _kobold_model_name_cache:
        ts_m, cached_m = _kobold_model_name_cache[base_url]
        ttl = 30.0 if (cached_m and cached_m != "koboldcpp") else 10.0
        if (now - ts_m) < ttl:
            return cached_m
    if now < _kobold_llm_down_until.get(base_url, 0.0):
        return "koboldcpp"
    try:
        req = urllib.request.Request(f"{base_url}/api/v1/model", method="GET")
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
                raw_name = str(data.get("result") or "").strip() if isinstance(data, dict) else ""
                if raw_name.lower().startswith("koboldcpp/"):
                    raw_name = raw_name[len("koboldcpp/") :].strip()
                if raw_name and raw_name.lower() != "readonly":
                    _kobold_model_name_cache[base_url] = (time.monotonic(), raw_name)
                    return raw_name
    except Exception:
        pass
    _kobold_model_name_cache[base_url] = (time.monotonic(), "koboldcpp")
    return "koboldcpp"


def _stream_koboldcpp(
    kobold_url: str,
    messages: list[dict],
    max_tokens: int,
    temperature: float,
    timeout_s: float,
    on_token: Callable[[str], None],
    *,
    is_chat: bool = False,
) -> tuple[int, float]:
    """Transmite tokens desde el endpoint compatible con OpenAI /v1/chat/completions de KoboldCpp o llama-server."""
    base_url = (kobold_url or "http://127.0.0.1:5001").rstrip("/")
    if time.monotonic() < _kobold_llm_down_until.get(base_url, 0.0):
        if is_chat:
            caps = probe_kobold_capabilities(base_url, timeout_s=0.45, force=True)
            if isinstance(caps, dict):
                _kobold_llm_down_until.pop(base_url, None)
            else:
                raise ConnectionRefusedError(f"KoboldCpp unavailable at {base_url}")
        else:
            raise ConnectionRefusedError(f"KoboldCpp circuit breaker active ({base_url})")

    payload = {
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": 0.90,
        "rep_pen": 1.15,
        "response_format": {"type": "json_object"},
        "chat_template_kwargs": {"enable_thinking": False},
        "cache_prompt": True,
        "stream": True,
    }
    req = urllib.request.Request(
        f"{base_url}/v1/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    token_count = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                if line.startswith("data:"):
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        pkt = json.loads(data_str)
                    except Exception:
                        continue
                    choices = pkt.get("choices") or []
                    if choices:
                        delta = choices[0].get("delta") or choices[0].get("message") or {}
                        tok = delta.get("content") or ""
                        if tok:
                            token_count += 1
                            on_token(tok)
                elif line.startswith("{"):
                    try:
                        pkt = json.loads(line)
                        choices = pkt.get("choices") or []
                        if choices:
                            msg = choices[0].get("message") or {}
                            tok = msg.get("content") or ""
                            if tok:
                                token_count += max(1, len(tok.split()))
                                on_token(tok)
                    except Exception:
                        pass
        _kobold_llm_down_until.pop(base_url, None)
    except Exception as exc:
        if _is_timeout_err(exc):
            abort_kobold_generation(base_url)
        elif _is_kobold_transport_drop(exc):
            _kobold_llm_down_until[base_url] = time.monotonic() + 6.0
            _kobold_probe_cache.pop(base_url, None)
        raise
    dt = max(0.001, time.perf_counter() - t0)
    return token_count, token_count / dt


def _stream_ollama_request(
    payload: dict,
    timeout_s: float,
    on_token: Callable[[str], None],
    thinking_parts: list[str],
) -> tuple[int, int]:
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    eval_count = 0
    eval_duration_ns = 0
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            chunk = json.loads(line)
            msg = chunk.get("message") or {}
            token_str = msg.get("content") or ""
            think_str = msg.get("thinking") or ""
            if think_str:
                thinking_parts.append(think_str)
            if token_str:
                on_token(token_str)
            if chunk.get("done"):
                eval_count = chunk.get("eval_count", 0)
                eval_duration_ns = chunk.get("eval_duration", 0)
                break
    return eval_count, eval_duration_ns


def decide(
    state: dict,
    snapshot: dict,
    model: str | None = None,
    timeout_s: float = 25.0,
    on_clause: Callable[[str], None] | None = None,
    trace=None,
) -> Result:
    cfg = personas.current()
    model_name = model or cfg["ollama_model"]
    llm_backend = cfg.get("llm_backend", "auto")
    kobold_url = cfg.get("koboldcpp_url", "http://127.0.0.1:5001")

    raw_temp = snapshot.get("_temp_override")
    if raw_temp is None:
        raw_temp = cfg.get("llm_temperature", 0.70)
    try:
        temperature = max(0.15, min(1.35, float(raw_temp)))
    except (TypeError, ValueError):
        temperature = 0.70

    ev = snapshot.get("event")
    is_story = ev == "campfire"
    is_chat = ev == "player_chat"
    reply_len = str(cfg.get("reply_length", "balanced")).strip().lower()
    if reply_len == "concise":
        max_tokens = 105 if (is_story or is_chat) else 52
        max_say = 300 if (is_story or is_chat) else 200
    elif reply_len == "detailed":
        max_tokens = 265 if (is_story or is_chat) else 95
        max_say = 1200 if (is_story or is_chat) else 420
    else:
        max_tokens = 175 if (is_story or is_chat) else 68
        max_say = 850 if (is_story or is_chat) else 330
    if ev in ("combat_kill", "combat_taunt", "combat_start", "combat_end"):
        max_tokens = min(max_tokens, 56)

    first_max_words = personas.first_sentence_max_words()
    first_word_hint = (
        f" Haz que tu primera frase tenga como máximo {first_max_words} palabras (de 1 a {first_max_words} palabras con variedad natural, sin forzar {first_max_words} exactas) terminada en . ! o ? antes de continuar."
        if first_max_words > 0
        else ""
    )
    is_direct_cin = is_chat or ev in ("what_do_you_think", "campfire")
    if is_direct_cin:
        json_hint = (
            '\nResponde ÚNICAMENTE con un objeto JSON poniendo "say" PRIMERO: '
            '{"say": "...", "action": "follow", "mood": "cheerful", "gesture": "warm"} '
            'donde "gesture" debe ser uno de "warm", "sarcastic", "angry", "concerned" o "confident", '
            'y "say" DEBE estar escrito en español natural en primera persona ("yo", "mi") como Piper Wright siguiendo estrictamente tu Personalidad y Calibración de arriba, '
            'SIN *asteriscos* ni [acotaciones escénicas] dentro de "say", respondiendo exactamente a lo preguntado o sucedido sin mezclar temas no relacionados.'
            + first_word_hint
        )
    else:
        json_hint = (
            '\nResponde ÚNICAMENTE con un objeto JSON poniendo "say" PRIMERO: '
            '{"say": "...", "action": "follow", "mood": "cheerful"} '
            'donde "say" DEBE estar escrito en español natural en primera persona ("yo", "mi") como Piper Wright siguiendo estrictamente tu Personalidad y Calibración de arriba, '
            'SIN *asteriscos* ni [acotaciones escénicas] dentro de "say", respondiendo exactamente a lo preguntado o sucedido sin mezclar temas no relacionados.'
            + first_word_hint
        )
    messages = [
        {"role": "system", "content": system_prompt() + json_hint},
        {"role": "user", "content": user_message(state, snapshot)},
    ]

    started = time.perf_counter()
    prompt_chars = sum(len(m.get("content") or "") for m in messages)
    content_parts: list[str] = []
    thinking_parts: list[str] = []
    eval_count = 0
    eval_duration_ns = 0
    spoken_len = 0
    emitted_clauses = 0
    min_first_words = 1 if first_max_words > 0 else personas.tts_min_clause_words()
    min_next_words = max(personas.tts_min_clause_words(), 5)
    say_finished = False
    ttfa_s = 0.0
    ttft_ms = 0
    first_tok_logged = False
    streamed_any = False
    use_kobold_direct = (llm_backend == "koboldcpp") or (
        llm_backend == "auto" and will_use_kobold_llm(cfg)
    )
    loaded_kobold_model = get_kobold_model_name(kobold_url) if use_kobold_direct else ""

    def _emit_llm_done(res: Result) -> Result:
        if trace is not None:
            llm_ms = int(round(res.latency_s * 1000.0))
            say_txt = str((res.decision or {}).get("say") or "")
            loaded_note = (
                f" loaded={loaded_kobold_model}"
                if (res.model == "koboldcpp" and loaded_kobold_model and loaded_kobold_model != "koboldcpp")
                else ""
            )
            diag_log.emit(
                "5.LLM_DONE",
                (
                    f"model={res.model}{loaded_note} llm_ms={llm_ms} ttft_ms={ttft_ms} "
                    f"tokens={res.eval_count} tps={res.tokens_per_s} "
                    f"streamed_clauses={emitted_clauses} err={res.error or '-'} "
                    f"problems={res.problems or []} say={say_txt!r}"
                ),
                trace=trace,
                event=str(ev or ""),
            )
        return res

    def _on_token(token_str: str) -> None:
        nonlocal spoken_len, emitted_clauses, say_finished, ttfa_s, ttft_ms, first_tok_logged, streamed_any
        content_parts.append(token_str)
        if not first_tok_logged:
            first_tok_logged = True
            ttft_ms = int(round((time.perf_counter() - started) * 1000.0))
            if trace is not None:
                diag_log.emit(
                    "4B.LLM_FIRST_TOK",
                    f"ttft_ms={ttft_ms} tok={token_str!r}",
                    trace=trace,
                    event=str(ev or ""),
                )
        if on_clause is not None and not say_finished:
            buf = _strip_thinking_and_fences("".join(content_parts))
            if not buf:
                return
            m = _SAY_PARTIAL_RE.search(buf)
            if m:
                raw_say = m.group(1)
                closed = m.group(2) == '"'
                clean_say = _clean_partial_say(raw_say)
                while True:
                    rem = clean_say[spoken_len:]
                    split_res = _extract_next_stream_clause(
                        rem,
                        min_words=min_first_words if emitted_clauses == 0 else min_next_words,
                        max_first_words=first_max_words if emitted_clauses == 0 else 0,
                    )
                    if split_res is None:
                        break
                    clause, consumed = split_res
                    spoken_len += consumed
                    if clause:
                        if ttfa_s == 0.0:
                            ttfa_s = time.perf_counter() - started
                        emitted_clauses += 1
                        if trace is not None:
                            c_ms = int(round((time.perf_counter() - started) * 1000.0))
                            diag_log.emit(
                                "4C.LLM_CLAUSE",
                                f"idx={emitted_clauses} words={len(clause.split())} chars={len(clause)} clause_ms={c_ms} text={clause!r}",
                                trace=trace,
                                event=str(ev or ""),
                            )
                        on_clause(clause)
                        streamed_any = True
                if closed:
                    rem = clean_say[spoken_len:].strip()
                    if rem:
                        if ttfa_s == 0.0:
                            ttfa_s = time.perf_counter() - started
                        emitted_clauses += 1
                        if trace is not None:
                            c_ms = int(round((time.perf_counter() - started) * 1000.0))
                            diag_log.emit(
                                "4C.LLM_CLAUSE",
                                f"idx={emitted_clauses} words={len(rem.split())} chars={len(rem)} clause_ms={c_ms} text={rem!r}",
                                trace=trace,
                                event=str(ev or ""),
                            )
                        on_clause(rem)
                        streamed_any = True
                    say_finished = True

    if trace is not None:
        backend_lbl = "koboldcpp" if use_kobold_direct else "ollama"
        diag_model_lbl = loaded_kobold_model if use_kobold_direct else model_name
        diag_log.emit(
            "4.LLM_START",
            (
                f"backend={backend_lbl} model={diag_model_lbl} prompt_chars={prompt_chars} "
                f"max_tokens={max_tokens} temp={temperature:.2f} live_stream={on_clause is not None}"
            ),
            trace=trace,
            event=str(ev or ""),
        )

    tps = 0.0
    try:
        if use_kobold_direct:
            model_name = "koboldcpp"
            eval_count, tps = _stream_koboldcpp(
                kobold_url, messages, max_tokens, temperature, timeout_s, _on_token, is_chat=is_chat
            )
        else:
            model_name = _resolve_ollama_model(model_name)
            payload = {
                "model": model_name,
                "messages": messages,
                "format": "json",
                "think": False,
                "stream": True,
                "keep_alive": -1,
                "options": {
                    "num_gpu": 99,
                    "num_ctx": int(cfg.get("llm_context_size", 4096)),
                    "num_predict": max_tokens,
                    "temperature": temperature,
                    "repeat_penalty": 1.15,
                    "top_p": 0.90,
                },
            }
            try:
                eval_count, eval_duration_ns = _stream_ollama_request(
                    payload, timeout_s, _on_token, thinking_parts
                )
                if not "".join(content_parts).strip() and thinking_parts:
                    thinking_parts.clear()
                    retry_payload = dict(payload)
                    retry_opts = dict(payload["options"])
                    retry_opts["num_predict"] = max(max_tokens + 380, 512)
                    retry_payload["options"] = retry_opts
                    eval_count, eval_duration_ns = _stream_ollama_request(
                        retry_payload, timeout_s, _on_token, thinking_parts
                    )
                tps = (eval_count / (eval_duration_ns / 1e9)) if eval_duration_ns > 0 else 0.0
            except urllib.error.HTTPError as he:
                if he.code == 400 and "think" in payload:
                    payload.pop("think", None)
                    payload["options"]["num_predict"] = max(max_tokens, 384)
                    eval_count, eval_duration_ns = _stream_ollama_request(
                        payload, timeout_s, _on_token, thinking_parts
                    )
                    tps = (eval_count / (eval_duration_ns / 1e9)) if eval_duration_ns > 0 else 0.0
                else:
                    raise
            except urllib.error.URLError:
                if ensure_ollama_running():
                    eval_count, eval_duration_ns = _stream_ollama_request(
                        payload, timeout_s, _on_token, thinking_parts
                    )
                    tps = (eval_count / (eval_duration_ns / 1e9)) if eval_duration_ns > 0 else 0.0
                elif llm_backend == "auto":
                    model_name = "koboldcpp"
                    eval_count, tps = _stream_koboldcpp(
                        kobold_url, messages, max_tokens, temperature, timeout_s, _on_token, is_chat=is_chat
                    )
                else:
                    raise
    except Exception as e:
        return _emit_llm_done(
            Result(
                dict(FALLBACK_ACTION),
                model_name,
                time.perf_counter() - started,
                error=f"{type(e).__name__}: {e}",
            )
        )

    latency = time.perf_counter() - started
    content = _strip_thinking_and_fences("".join(content_parts))
    if not content and thinking_parts:
        content = _strip_thinking_and_fences("".join(thinking_parts))

    try:
        decision = json.loads(content)
    except json.JSONDecodeError as e:
        m = _SAY_PARTIAL_RE.search(content)
        if m and m.group(1).strip():
            recovered = _trim_say(_clean_partial_say(m.group(1)), max_say)
            decision = {
                "say": recovered,
                "action": "follow",
                "target": "",
                "mood": "optimistic",
            }
        elif content and not content.startswith("{") and len(content) > 6:
            recovered = _trim_say(_clean_partial_say(content), max_say)
            decision = {
                "say": recovered,
                "action": "follow",
                "target": "",
                "mood": "optimistic",
            }
        else:
            return _emit_llm_done(
                Result(
                    dict(FALLBACK_ACTION),
                    model_name,
                    latency,
                    eval_count=eval_count,
                    tokens_per_s=round(tps, 1),
                    ttfa_s=round(ttfa_s, 3),
                    streamed_voice=streamed_any,
                    error=f"bad JSON: {e}",
                )
            )

    if isinstance(decision, dict) and (not isinstance(decision.get("say"), str) or not decision.get("say").strip()):
        reserved = {"action", "target", "mood", "emotion", "reason", "memory_note", "trust_delta", "respect_delta"}
        for alt_k in ("texto", "respuesta", "mensaje", "comentario", "text", "response", "message", "reply"):
            val = decision.get(alt_k)
            if isinstance(val, str) and len(val.strip()) > 4:
                decision["say"] = val.strip()
                break
        if not decision.get("say"):
            for k, val in decision.items():
                if k not in reserved and isinstance(val, str) and len(val.strip()) > 8:
                    decision["say"] = val.strip()
                    break

    if isinstance(decision.get("say"), str):
        stripped_say, stage_hint = extract_and_strip_stage_cues(decision["say"])
        if stage_hint:
            decision["_stage_hint"] = stage_hint
        decision["say"] = _trim_say(_clean_partial_say(stripped_say), max_say)
    if isinstance(decision.get("gesture"), str):
        decision["gesture"] = decision["gesture"].strip().lower()
    problems = validate(decision, max_say=max_say)
    if problems:
        return _emit_llm_done(
            Result(
                dict(FALLBACK_ACTION),
                model_name,
                latency,
                eval_count=eval_count,
                tokens_per_s=round(tps, 1),
                ttfa_s=round(ttfa_s, 3),
                streamed_voice=streamed_any,
                problems=problems,
            )
        )

    return _emit_llm_done(
        Result(
            decision=decision,
            model=model_name,
            latency_s=latency,
            eval_count=eval_count,
            tokens_per_s=round(tps, 1),
            ttfa_s=round(ttfa_s, 3),
            streamed_voice=streamed_any,
        )
    )
