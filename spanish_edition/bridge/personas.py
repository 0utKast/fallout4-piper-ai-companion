"""Carga el perfil de la compañera activa desde bridge/companions/<id>/companion.ini
con recarga en caliente y persistencia a prueba de actualizaciones en companion_custom.ini y %USERPROFILE%\\.piper_ai_bridge\\."""

import configparser
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPANIONS_DIR = HERE / "companions"
COMPANION_DIR = COMPANIONS_DIR
USER_PROFILE_DIR = Path.home() / ".piper_ai_bridge"
SYNC_STATE_FILE = USER_PROFILE_DIR / "ini_sync_state_es.json"
GLOBAL_CUSTOM_INI = USER_PROFILE_DIR / "companion_custom_es.ini"
LEGACY_GLOBAL_INI = USER_PROFILE_DIR / "companion_custom.ini"
CUSTOM_PROMPT_GLOBAL = USER_PROFILE_DIR / "custom_prompt_es.md"

NAME = os.environ.get("FO4_COMPANION", "piper").strip().lower()

FACTORY_DEFAULTS = {
    "name": "Piper",
    "full_name": "Piper Wright (Publick Occurrences)",
    "language": "es",
    "player_name": "Azul",
    "subtitles_enabled": "yes",
    "llm_backend": "auto",
    "ollama_model": "qwen2.5:3b",
    "koboldcpp_url": "http://127.0.0.1:5001",
    "llm_context_size": "4096",
    "comment_cooldown_s": "45",
    "combat_comment_frequency": "7",
    "exploration_comment_frequency": "7",
    "variety_mode": "yes",
    "voice_enabled": "yes",
    "tts_backend": "auto",
    "kokoro_voice": "piper_blend",
    "kobold_tts_voice": "",
    "kobold_tts_url": "",
    "voice_volume": "0.80",
    "ingame_fuz_audio": "yes",
    "fuz_clause_streaming": "yes",
    "allow_2d_voice_fallback": "yes",
    "lip_sync_mode": "chat_only",
    "cinematic_dialogue_mode": "cinematic",
    "teleport_for_direct_reply": "yes",
    "first_sentence_max_words": "0",
    "tts_min_clause_words": "3",
    "lip_sync_offset_ms": "180",
    "persona_sarcasm": "6",
    "persona_warmth": "7",
    "persona_journalism": "6",
    "persona_aggression": "6",
    "reply_length": "balanced",
    "nickname_frequency": "normal",
    "llm_temperature": "0.70",
    "ignore_repeat_questions": "yes",
    "enable_wiki_search": "yes",
    "enable_background_reflection": "yes",
    "reflection_min_cooldown_s": "300",
    "tagged_companions": "Heather Casdin, Companion Ivy, Lucy MacLean",
    "pinned_quest": "",
    "chat_hotkey": "F8",
    "use_prerecorded_barks": "yes",
    "minimal_input_mode": "no",
    "verbose_logging": "no",
    "stt_enabled": "yes",
    "stt_backend": "auto",
    "stt_model": "base",
    "stt_mode": "ptt",
    "stt_ptt_keys": "L3, F7, MOUSE4",
    "stt_vad_threshold": "0.006",
    "stt_ptt_postroll_ms": "120",
    "stt_vad_silence_ms": "480",
}

KEY_ALIASES = {
    "character_name": "player_name",
    "player_custom_name": "player_name",
    "user_name": "player_name",
    "nombre_jugador": "player_name",
    "subtitles": "subtitles_enabled",
    "show_subtitles": "subtitles_enabled",
    "enable_subtitles": "subtitles_enabled",
    "subtitulos": "subtitles_enabled",
    "tts_provider": "tts_backend",
    "tts_engine": "tts_backend",
    "voice_backend": "tts_backend",
    "llm_provider": "llm_backend",
    "llm_engine": "llm_backend",
    "context_size": "llm_context_size",
    "num_ctx": "llm_context_size",
    "temperature": "llm_temperature",
    "min_clause_words": "tts_min_clause_words",
    "opening_sentence_max_words": "first_sentence_max_words",
    "first_sentence_words": "first_sentence_max_words",
    "max_first_sentence_words": "first_sentence_max_words",
    "tts_url": "kobold_tts_url",
    "debug_logging": "verbose_logging",
    "debug_log": "verbose_logging",
    "verbose_log": "verbose_logging",
    "trace_logging": "verbose_logging",
    "registro_detallado": "verbose_logging",
    "log_detallado": "verbose_logging",
    "combat_frequency": "combat_comment_frequency",
    "combat_talkativeness": "combat_comment_frequency",
    "out_of_combat_frequency": "exploration_comment_frequency",
    "exploration_frequency": "exploration_comment_frequency",
    "exploration_talkativeness": "exploration_comment_frequency",
    "frecuencia_combate": "combat_comment_frequency",
    "frecuencia_exploracion": "exploration_comment_frequency",
    "cinematic_mode": "cinematic_dialogue_mode",
    "cinematic_direct_replies": "cinematic_dialogue_mode",
    "direct_reply_cinematic": "cinematic_dialogue_mode",
    "modo_cinematico": "cinematic_dialogue_mode",
    "teleport_to_talk": "teleport_for_direct_reply",
    "direct_reply_teleport": "teleport_for_direct_reply",
    "teletransporte_dialogo": "teleport_for_direct_reply",
}

KOBOLD_BACKEND_ALIASES = {
    "koboldcpp",
    "kobold",
    "kobold_cpp",
    "kobold-cpp",
    "qwen3-tts",
    "qwen3_tts",
    "qwen3",
    "pockettts",
    "pocket_tts",
    "audio.cpp",
    "audiocpp",
    "openai",
}

KOKORO_BACKEND_ALIASES = {
    "kokoro",
    "kokoro_onnx",
    "kokoro-onnx",
    "onnx",
}


def _clean_val(val: str) -> str:
    v = (val or "").strip()
    if len(v) >= 2 and ((v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'")):
        v = v[1:-1].strip()
    return v


def _clamp_int(val: str | int, lo: int, hi: int, default: int) -> int:
    try:
        return max(lo, min(hi, int(round(float(val)))))
    except (ValueError, TypeError):
        return default


def _clamp_float(val: str | float, lo: float, hi: float, default: float) -> float:
    try:
        return max(lo, min(hi, float(val)))
    except (ValueError, TypeError):
        return default


def _normalize_llm_backend(val: str) -> str:
    v = _clean_val(val).lower()
    if v in KOBOLD_BACKEND_ALIASES or "5001" in v:
        return "koboldcpp"
    if v in ("ollama", "local_ollama") or "11434" in v:
        return "ollama"
    return "auto" if v in ("", "auto", "default") else v


def _normalize_tts_backend(val: str, llm_backend: str = "auto", kobold_tts_voice: str = "") -> str:
    v = _clean_val(val).lower()
    if v in KOBOLD_BACKEND_ALIASES or "5001" in v:
        return "koboldcpp"
    if v in KOKORO_BACKEND_ALIASES:
        return "kokoro_onnx"
    if v in ("", "auto", "default"):
        if llm_backend == "koboldcpp" or bool(kobold_tts_voice.strip()):
            return "koboldcpp"
        return "auto"
    return v


def _read_ini_dict(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    try:
        cp = configparser.ConfigParser(inline_comment_prefixes=(";", "#"), interpolation=None)
        cp.read(path, encoding="utf-8-sig")
        for sec_name in cp.sections():
            for k, v in cp[sec_name].items():
                kl = k.strip().lower()
                kl = KEY_ALIASES.get(kl, kl)
                out[kl] = _clean_val(v)
    except Exception:
        pass
    return out


def _update_ini_file_in_place(ini_path: Path, values: dict[str, str]) -> None:
    """Actualiza las claves en companion.ini preservando todos los comentarios y el formato."""
    if not ini_path.is_file():
        return
    try:
        lines = ini_path.read_text(encoding="utf-8-sig").splitlines()
    except Exception:
        return

    seen_keys: set[str] = set()
    new_lines: list[str] = []
    key_re = re.compile(r"^(\s*)([A-Za-z0-9_]+)(\s*=\s*)(.*)$")

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith((";", "#", "[")):
            new_lines.append(line)
            continue
        m = key_re.match(line)
        if m:
            raw_k = m.group(2).strip().lower()
            canon_k = KEY_ALIASES.get(raw_k, raw_k)
            if canon_k in values:
                new_lines.append(f"{m.group(1)}{canon_k} = {values[canon_k]}")
                seen_keys.add(canon_k)
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)

    for k in (
        "player_name",
        "subtitles_enabled",
        "llm_context_size",
        "persona_sarcasm",
        "persona_warmth",
        "persona_journalism",
        "persona_aggression",
        "reply_length",
        "nickname_frequency",
        "llm_temperature",
        "ignore_repeat_questions",
        "enable_wiki_search",
        "enable_background_reflection",
        "reflection_min_cooldown_s",
        "tagged_companions",
        "pinned_quest",
        "kobold_tts_url",
        "fuz_clause_streaming",
        "allow_2d_voice_fallback",
        "lip_sync_mode",
        "cinematic_dialogue_mode",
        "teleport_for_direct_reply",
        "first_sentence_max_words",
        "tts_min_clause_words",
        "stt_ptt_postroll_ms",
        "stt_vad_silence_ms",
        "verbose_logging",
        "comment_cooldown_s",
        "combat_comment_frequency",
        "exploration_comment_frequency",
    ):
        if k in values and k not in seen_keys:
            new_lines.append(f"{k} = {values[k]}")

    new_content = "\n".join(new_lines) + "\n"
    try:
        cur_content = ini_path.read_text(encoding="utf-8-sig")
        if cur_content != new_content:
            ini_path.write_text(new_content, encoding="utf-8")
    except OSError:
        pass


def _write_custom_ini(path: Path, values: dict[str, str]) -> None:
    lines = [
        "; Configuración Personalizada a Prueba de Actualizaciones — Piper Wright (Publick Occurrences)",
        "; --------------------------------------------------------------------------------------------",
        "; Puedes editar tus opciones TANTO en companion.ini COMO en este archivo companion_custom.ini.",
        "; Todos los cambios se sincronizan y respaldan automáticamente en",
        "; %USERPROFILE%\\.piper_ai_bridge\\companion_custom_es.ini para que al actualizar nunca se pierdan.",
        "[companion]",
    ]
    for k in FACTORY_DEFAULTS:
        v = values.get(k, FACTORY_DEFAULTS[k])
        lines.append(f"{k} = {v}")
    for k, v in values.items():
        if k not in FACTORY_DEFAULTS:
            lines.append(f"{k} = {v}")
    payload = "\n".join(lines) + "\n"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_text(encoding="utf-8-sig", errors="ignore") != payload:
            path.write_text(payload, encoding="utf-8")
    except OSError:
        pass


def _find_external_mod_manager_ini(local_ini: Path) -> Path | None:
    candidates = [
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data\Piper_AI_Bridge_ES\bridge\companions\piper\companion.ini"),
        Path(r"C:\SteamLibrary\steamapps\common\Fallout 4\Data\Piper_AI_Bridge_ES\bridge\companions\piper\companion.ini"),
        Path(r"D:\SteamLibrary\steamapps\common\Fallout 4\Data\Piper_AI_Bridge_ES\bridge\companions\piper\companion.ini"),
        Path(r"E:\SteamLibrary\steamapps\common\Fallout 4\Data\Piper_AI_Bridge_ES\bridge\companions\piper\companion.ini"),
    ]
    try:
        local_resolved = local_ini.resolve()
        local_mtime = local_ini.stat().st_mtime if local_ini.is_file() else 0.0
    except Exception:
        return None
    best: Path | None = None
    best_mtime = local_mtime
    for cand in candidates:
        try:
            if cand.is_file() and cand.resolve() != local_resolved:
                cm = cand.stat().st_mtime
                if cm > best_mtime + 1.0:
                    best = cand
                    best_mtime = cm
        except Exception:
            continue
    return best


def _clean_legacy_hud_layout_overrides() -> None:
    layout_f = HERE / "state" / "hud_layout.json"
    if not layout_f.is_file():
        return
    try:
        data = json.loads(layout_f.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return
        legacy_keys = ("player_name", "subtitles_enabled", "use_prerecorded_barks", "minimal_input_mode", "chat_hotkey")
        changed = False
        for lk in legacy_keys:
            if lk in data:
                data.pop(lk, None)
                changed = True
        if changed:
            layout_f.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def _sync_update_safe_ini(cdir: Path) -> dict[str, str]:
    ini_path = cdir / "companion.ini"
    local_custom = cdir / "companion_custom.ini"

    base_sec = _read_ini_dict(ini_path)
    ext_ini = _find_external_mod_manager_ini(ini_path)
    if ext_ini is not None:
        ext_sec = _read_ini_dict(ext_ini)
        for k, v in ext_sec.items():
            if v != FACTORY_DEFAULTS.get(k):
                base_sec[k] = v

    is_fresh_zip_extract = True
    if local_custom.is_file():
        try:
            raw_custom_txt = local_custom.read_text(encoding="utf-8-sig", errors="ignore")
            is_fresh_zip_extract = "[TEMPLATE_UNINITIALIZED]" in raw_custom_txt
        except Exception:
            is_fresh_zip_extract = True

    local_custom_sec = _read_ini_dict(local_custom)
    global_custom_sec = _read_ini_dict(GLOBAL_CUSTOM_INI)
    if not global_custom_sec and LEGACY_GLOBAL_INI.is_file():
        leg = _read_ini_dict(LEGACY_GLOBAL_INI)
        if leg.get("language", "").lower().startswith("es"):
            global_custom_sec = leg

    last_state: dict[str, str] = {}
    if SYNC_STATE_FILE.is_file():
        try:
            loaded = json.loads(SYNC_STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                last_state = {str(k).lower(): str(v) for k, v in loaded.items()}
        except Exception:
            pass

    merged: dict[str, str] = dict(FACTORY_DEFAULTS)

    if is_fresh_zip_extract:
        for k, v in global_custom_sec.items():
            merged[k] = v
        for k, v in base_sec.items():
            if k not in FACTORY_DEFAULTS or v != FACTORY_DEFAULTS[k]:
                merged[k] = v
        for k, v in local_custom_sec.items():
            merged[k] = v
    else:
        for k, v in last_state.items():
            if not k.startswith("_"):
                merged[k] = v
        for k, v in base_sec.items():
            if k not in last_state:
                merged[k] = v

        ini_mtime = ini_path.stat().st_mtime if ini_path.is_file() else 0.0
        cust_mtime = local_custom.stat().st_mtime if local_custom.is_file() else 0.0

        all_keys = set(FACTORY_DEFAULTS.keys()) | set(base_sec.keys()) | set(local_custom_sec.keys())
        for k in all_keys:
            b_val = base_sec.get(k)
            c_val = local_custom_sec.get(k)
            prev_val = last_state.get(k)

            b_changed = b_val is not None and b_val != prev_val
            c_changed = c_val is not None and c_val != prev_val

            if b_changed and c_changed:
                merged[k] = b_val if ini_mtime >= cust_mtime else c_val
            elif b_changed:
                merged[k] = b_val
            elif c_changed:
                merged[k] = c_val
            elif b_val is not None:
                merged[k] = b_val
            elif c_val is not None:
                merged[k] = c_val

    # Migración única v2.0.2: bajar umbral VAD heredado de 0.022 a 0.006 y quitar la letra 'B' del preset PTT antiguo
    if last_state.get("_vad_v202_migrated") != "1":
        if merged.get("stt_vad_threshold") == "0.022":
            merged["stt_vad_threshold"] = FACTORY_DEFAULTS["stt_vad_threshold"]
        if merged.get("stt_ptt_keys", "").upper() == "L3, B, F7, MOUSE4":
            merged["stt_ptt_keys"] = FACTORY_DEFAULTS["stt_ptt_keys"]

    if last_state.get("_talk_v2017_migrated") != "1":
        if merged.get("comment_cooldown_s") == "150":
            merged["comment_cooldown_s"] = FACTORY_DEFAULTS["comment_cooldown_s"]

    merged["language"] = "es"
    _update_ini_file_in_place(ini_path, merged)
    _write_custom_ini(local_custom, merged)
    _write_custom_ini(GLOBAL_CUSTOM_INI, merged)

    try:
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        sync_payload = dict(merged, _vad_v202_migrated="1", _talk_v2017_migrated="1")
        SYNC_STATE_FILE.write_text(json.dumps(sync_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass

    return merged


_CURRENT: dict | None = None
_LAST_MTIMES: tuple[float, float] = (0.0, 0.0)


def _get_ini_mtimes(cdir: Path) -> tuple[float, float]:
    p1 = cdir / "companion.ini"
    p2 = cdir / "companion_custom.ini"
    m1 = p1.stat().st_mtime if p1.is_file() else 0.0
    m2 = p2.stat().st_mtime if p2.is_file() else 0.0
    return (m1, m2)


def _normalize_cinematic_dialogue_mode(raw: str) -> str:
    val = _clean_val(raw).lower().replace("-", "_").replace(" ", "_")
    if val in ("0", "off", "no", "false", "disabled", "none", "standard", "desactivado", "apagado"):
        return "off"
    if val in ("1", "expressions", "expr", "expressions_only", "gestures", "gestures_only", "no_camera", "expresiones", "solo_expresiones"):
        return "expressions"
    return "cinematic"


def _normalize_lip_sync_mode(raw: str) -> str:
    val = _clean_val(raw).lower().replace("-", "_").replace(" ", "_")
    if val in ("1", "non_combat", "all_non_combat", "always", "facefx", "facefx_non_combat"):
        return "non_combat"
    if val in ("3", "waveform", "fast", "always_waveform", "all_waveform", "no_facefx"):
        return "waveform"
    return "chat_only"


def load(companion_id: str | None = None) -> dict:
    global _LAST_MTIMES
    _clean_legacy_hud_layout_overrides()
    cid = (companion_id or NAME).strip().lower()
    cdir = COMPANIONS_DIR / cid
    if not cdir.exists():
        cdir = COMPANIONS_DIR / "piper"
        cid = "piper"

    sec = _sync_update_safe_ini(cdir)
    _LAST_MTIMES = _get_ini_mtimes(cdir)

    raw_llm = os.environ.get("LLM_BACKEND") or sec.get("llm_backend", "auto")
    llm_backend = _normalize_llm_backend(raw_llm)
    kobold_tts_voice = _clean_val(os.environ.get("KOBOLD_TTS_VOICE") or sec.get("kobold_tts_voice", ""))
    raw_tts = os.environ.get("TTS_BACKEND") or sec.get("tts_backend", "auto")
    tts_backend = _normalize_tts_backend(raw_tts, llm_backend=llm_backend, kobold_tts_voice=kobold_tts_voice)

    cooldown_s = _clamp_int(sec.get("comment_cooldown_s", "45"), 0, 3600, 45)
    combat_freq = _clamp_int(os.environ.get("COMBAT_COMMENT_FREQUENCY") or sec.get("combat_comment_frequency", "7"), 0, 10, 7)
    exploration_freq = _clamp_int(os.environ.get("EXPLORATION_COMMENT_FREQUENCY") or sec.get("exploration_comment_frequency", "7"), 0, 10, 7)
    v_vol = _clamp_float(os.environ.get("VOICE_VOLUME") or sec.get("voice_volume", "0.80"), 0.05, 2.0, 0.80)
    lip_offset_ms = _clamp_int(os.environ.get("LIP_SYNC_OFFSET_MS") or sec.get("lip_sync_offset_ms", "180"), 0, 500, 180)
    first_max_words = _clamp_int(os.environ.get("FIRST_SENTENCE_MAX_WORDS") or sec.get("first_sentence_max_words", "0"), 0, 15, 0)
    tts_min_words = _clamp_int(os.environ.get("TTS_MIN_CLAUSE_WORDS") or sec.get("tts_min_clause_words", "3"), 1, 12, 3)
    vad_thresh = _clamp_float(os.environ.get("STT_VAD_THRESHOLD") or sec.get("stt_vad_threshold", "0.006"), 0.0015, 0.50, 0.006)
    ptt_postroll_ms = _clamp_int(os.environ.get("STT_PTT_POSTROLL_MS") or sec.get("stt_ptt_postroll_ms", "120"), 40, 400, 120)
    vad_silence_ms = _clamp_int(os.environ.get("STT_VAD_SILENCE_MS") or sec.get("stt_vad_silence_ms", "480"), 250, 1500, 480)

    raw_stt_mode = _clean_val(os.environ.get("STT_MODE") or sec.get("stt_mode", "ptt")).lower()
    if raw_stt_mode not in ("ptt", "vad", "off"):
        raw_stt_mode = "ptt"

    reply_len = _clean_val(sec.get("reply_length", "balanced")).lower()
    if reply_len not in ("concise", "balanced", "detailed"):
        reply_len = "balanced"

    nick_freq = _clean_val(sec.get("nickname_frequency", "normal")).lower()
    if nick_freq not in ("never", "rare", "normal", "frequent"):
        nick_freq = "normal"

    return {
        "id": cid,
        "dir": cdir,
        "ini_path": str(cdir / "companion.ini"),
        "custom_ini_path": str(cdir / "companion_custom.ini"),
        "name": _clean_val(sec.get("name", "Piper")) or "Piper",
        "full_name": _clean_val(sec.get("full_name", "Piper Wright (Publick Occurrences)")),
        "language": "es",
        "llm_backend": llm_backend,
        "ollama_model": _clean_val(os.environ.get("OLLAMA_MODEL") or sec.get("ollama_model", "qwen2.5:3b")) or "qwen2.5:3b",
        "koboldcpp_url": _clean_val(os.environ.get("KOBOLDCPP_URL") or sec.get("koboldcpp_url", "http://127.0.0.1:5001")).rstrip("/"),
        "llm_context_size": _clamp_int(os.environ.get("LLM_CONTEXT_SIZE") or sec.get("llm_context_size", "4096"), 2048, 32768, 4096),
        "comment_cooldown_s": cooldown_s,
        "combat_comment_frequency": combat_freq,
        "exploration_comment_frequency": exploration_freq,
        "variety_mode": _clean_val(sec.get("variety_mode", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "voice_enabled": _clean_val(os.environ.get("VOICE_ENABLED") or sec.get("voice_enabled", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "tts_backend": tts_backend,
        "tts_backend_raw": _clean_val(raw_tts).lower() or "auto",
        "kokoro_voice": _clean_val(os.environ.get("KOKORO_VOICE") or sec.get("kokoro_voice", "piper_blend")) or "piper_blend",
        "kobold_tts_voice": kobold_tts_voice,
        "kobold_tts_url": _clean_val(os.environ.get("KOBOLD_TTS_URL") or sec.get("kobold_tts_url", "")).rstrip("/"),
        "voice_volume": v_vol,
        "ingame_fuz_audio": _clean_val(os.environ.get("INGAME_FUZ_AUDIO") or sec.get("ingame_fuz_audio", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí", "auto"),
        "fuz_clause_streaming": _clean_val(os.environ.get("FUZ_CLAUSE_STREAMING") or sec.get("fuz_clause_streaming", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "allow_2d_voice_fallback": _clean_val(os.environ.get("ALLOW_2D_VOICE_FALLBACK") or sec.get("allow_2d_voice_fallback", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "lip_sync_mode": _normalize_lip_sync_mode(os.environ.get("LIP_SYNC_MODE") or sec.get("lip_sync_mode", "chat_only")),
        "cinematic_dialogue_mode": _normalize_cinematic_dialogue_mode(os.environ.get("CINEMATIC_DIALOGUE_MODE") or sec.get("cinematic_dialogue_mode", "first_person")),
        "teleport_for_direct_reply": _clean_val(os.environ.get("TELEPORT_FOR_DIRECT_REPLY") or sec.get("teleport_for_direct_reply", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "first_sentence_max_words": first_max_words,
        "tts_min_clause_words": tts_min_words,
        "lip_sync_offset_ms": lip_offset_ms,
        "persona_sarcasm": _clamp_int(sec.get("persona_sarcasm", "6"), 0, 10, 6),
        "persona_warmth": _clamp_int(sec.get("persona_warmth", "7"), 0, 10, 7),
        "persona_journalism": _clamp_int(sec.get("persona_journalism", "6"), 0, 10, 6),
        "persona_aggression": _clamp_int(sec.get("persona_aggression", "6"), 0, 10, 6),
        "reply_length": reply_len,
        "nickname_frequency": nick_freq,
        "llm_temperature": _clamp_float(sec.get("llm_temperature", "0.70"), 0.20, 1.25, 0.70),
        "ignore_repeat_questions": _clean_val(sec.get("ignore_repeat_questions", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "enable_wiki_search": _clean_val(os.environ.get("ENABLE_WIKI_SEARCH") or sec.get("enable_wiki_search", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "enable_background_reflection": _clean_val(os.environ.get("ENABLE_BACKGROUND_REFLECTION") or sec.get("enable_background_reflection", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "reflection_min_cooldown_s": _clamp_int(os.environ.get("REFLECTION_MIN_COOLDOWN_S") or sec.get("reflection_min_cooldown_s", "300"), 60, 3600, 300),
        "tagged_companions": _clean_val(sec.get("tagged_companions", "Heather Casdin, Companion Ivy, Lucy MacLean")),
        "pinned_quest": _clean_val(sec.get("pinned_quest", "")),
        "chat_hotkey": _clean_val(os.environ.get("CHAT_HOTKEY") or sec.get("chat_hotkey", "F8")).upper() or "F8",
        "use_prerecorded_barks": _clean_val(os.environ.get("USE_PRERECORDED_BARKS") or sec.get("use_prerecorded_barks", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "minimal_input_mode": _clean_val(os.environ.get("MINIMAL_INPUT_MODE") or sec.get("minimal_input_mode", "no")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "verbose_logging": _clean_val(os.environ.get("VERBOSE_LOGGING") or sec.get("verbose_logging", "no")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "player_name": _clean_val(os.environ.get("PLAYER_NAME") or sec.get("player_name", "Azul")) or "Azul",
        "subtitles_enabled": _clean_val(os.environ.get("SUBTITLES_ENABLED") or sec.get("subtitles_enabled", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "stt_enabled": _clean_val(os.environ.get("STT_ENABLED") or sec.get("stt_enabled", "yes")).lower() in ("yes", "true", "1", "on", "si", "sí"),
        "stt_backend": _clean_val(os.environ.get("STT_BACKEND") or sec.get("stt_backend", "auto")).lower() or "auto",
        "stt_model": _clean_val(os.environ.get("STT_MODEL") or sec.get("stt_model", "base")).lower() or "base",
        "stt_mode": raw_stt_mode,
        "stt_ptt_keys": _clean_val(os.environ.get("STT_PTT_KEYS") or sec.get("stt_ptt_keys", "L3, F7, MOUSE4")) or "L3, F7, MOUSE4",
        "stt_vad_threshold": vad_thresh,
        "stt_ptt_postroll_ms": ptt_postroll_ms,
        "stt_vad_silence_ms": vad_silence_ms,
    }


def current() -> dict:
    """Devuelve la configuración activa, recargándola en caliente si companion.ini o companion_custom.ini se han editado."""
    global _CURRENT
    if _CURRENT is None:
        _CURRENT = load()
        return _CURRENT
    cdir = _CURRENT.get("dir")
    if isinstance(cdir, Path) and _get_ini_mtimes(cdir) != _LAST_MTIMES:
        prev = dict(_CURRENT)
        _CURRENT = load(_CURRENT.get("id"))
        changed_keys = [
            k
            for k in (
                "player_name",
                "subtitles_enabled",
                "llm_backend",
                "tts_backend",
                "ollama_model",
                "koboldcpp_url",
                "llm_context_size",
                "kokoro_voice",
                "kobold_tts_voice",
                "kobold_tts_url",
                "voice_enabled",
                "ingame_fuz_audio",
                "fuz_clause_streaming",
                "allow_2d_voice_fallback",
                "lip_sync_mode",
                "cinematic_dialogue_mode",
                "teleport_for_direct_reply",
                "first_sentence_max_words",
                "first_sentence_max_words",
                "tts_min_clause_words",
                "lip_sync_offset_ms",
                "persona_sarcasm",
                "persona_warmth",
                "persona_journalism",
                "persona_aggression",
                "reply_length",
                "nickname_frequency",
                "llm_temperature",
                "ignore_repeat_questions",
                "enable_wiki_search",
                "enable_background_reflection",
                "reflection_min_cooldown_s",
                "tagged_companions",
                "pinned_quest",
                "use_prerecorded_barks",
                "chat_hotkey",
                "minimal_input_mode",
                "verbose_logging",
                "stt_mode",
                "stt_ptt_keys",
                "stt_vad_threshold",
                "comment_cooldown_s",
                "combat_comment_frequency",
                "exploration_comment_frequency",
                "stt_ptt_postroll_ms",
                "stt_vad_silence_ms",
            )
            if prev.get(k) != _CURRENT.get(k)
        ]
        if changed_keys:
            summary = ", ".join(f"{k}={_CURRENT[k]!r}" for k in changed_keys)
            print(f"[Config] Recargados en caliente los cambios de companion.ini: {summary}", flush=True)
    return _CURRENT


def save_user_overrides(overrides: dict[str, str]) -> None:
    """Guarda uno o varios ajustes directamente en companion.ini y companion_custom.ini."""
    global _CURRENT, _LAST_MTIMES
    cfg = current()
    cdir = cfg["dir"]

    ini_path = cdir / "companion.ini"
    local_custom = cdir / "companion_custom.ini"

    merged = _read_ini_dict(ini_path)
    for k, dv in FACTORY_DEFAULTS.items():
        merged.setdefault(k, dv)
    for raw_k, raw_v in overrides.items():
        canon_k = KEY_ALIASES.get(raw_k.strip().lower(), raw_k.strip().lower())
        merged[canon_k] = str(raw_v).strip()
    merged["language"] = "es"

    _update_ini_file_in_place(ini_path, merged)
    _write_custom_ini(local_custom, merged)
    _write_custom_ini(GLOBAL_CUSTOM_INI, merged)
    try:
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        SYNC_STATE_FILE.write_text(json.dumps(dict(merged, _vad_v202_migrated="1", _talk_v2017_migrated="1"), indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    _CURRENT = load(cfg.get("id"))


def save_user_override(key: str, value: str) -> None:
    """Guarda un ajuste directamente en companion.ini y companion_custom.ini."""
    save_user_overrides({key: value})


def reset_settings_to_factory_defaults() -> None:
    """Restablece todos los ajustes INI, deslizadores de personalidad y directivas de prompt a los valores de fábrica."""
    global _CURRENT
    cfg = current()
    cdir = cfg["dir"]
    ini_path = cdir / "companion.ini"
    local_custom = cdir / "companion_custom.ini"

    defaults_copy = dict(FACTORY_DEFAULTS)
    _update_ini_file_in_place(ini_path, defaults_copy)
    _write_custom_ini(local_custom, defaults_copy)
    _write_custom_ini(GLOBAL_CUSTOM_INI, defaults_copy)
    try:
        if LEGACY_GLOBAL_INI.is_file():
            leg = _read_ini_dict(LEGACY_GLOBAL_INI)
            if leg.get("language", "").lower().startswith("es"):
                LEGACY_GLOBAL_INI.unlink()
    except OSError:
        pass
    try:
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        SYNC_STATE_FILE.write_text(json.dumps(dict(defaults_copy, _vad_v202_migrated="1", _talk_v2017_migrated="1"), indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    save_custom_prompt_text("")
    _CURRENT = load(cfg.get("id"))


def custom_prompt_text() -> str:
    """Devuelve las instrucciones o reglas adicionales de prompt escritas por el usuario (vacío por defecto)."""
    cdir = current()["dir"]
    local_p = cdir / "custom_prompt_user.md"
    for cand in (local_p, CUSTOM_PROMPT_GLOBAL):
        if cand.is_file():
            try:
                txt = cand.read_text(encoding="utf-8").strip()
                if txt:
                    return txt
            except Exception:
                continue
    return ""


def save_custom_prompt_text(text: str) -> None:
    """Guarda o limpia las instrucciones adicionales de prompt escritas por el usuario."""
    cdir = current()["dir"]
    local_p = cdir / "custom_prompt_user.md"
    clean = (text or "").strip()
    for dst in (local_p, CUSTOM_PROMPT_GLOBAL):
        try:
            if clean:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(clean + "\n", encoding="utf-8")
            elif dst.is_file():
                dst.unlink()
        except OSError:
            pass


def player_name() -> str:
    return (current().get("player_name") or "Azul").strip() or "Azul"


def set_player_name(new_name: str) -> None:
    clean = (new_name or "").strip() or "Azul"
    save_user_override("player_name", clean)


def subtitles_enabled() -> bool:
    return bool(current().get("subtitles_enabled", True))


def use_prerecorded_barks() -> bool:
    return bool(current().get("use_prerecorded_barks", True))


def ingame_fuz_audio_enabled() -> bool:
    return bool(current().get("ingame_fuz_audio", True))


def lip_sync_offset_ms() -> int:
    try:
        return int(current().get("lip_sync_offset_ms", 180))
    except (ValueError, TypeError):
        return 180


def fuz_clause_streaming_enabled() -> bool:
    return bool(current().get("fuz_clause_streaming", True))


def allow_2d_voice_fallback() -> bool:
    return bool(current().get("allow_2d_voice_fallback", True))


def lip_sync_mode() -> str:
    return _normalize_lip_sync_mode(str(current().get("lip_sync_mode", "chat_only")))


def cinematic_dialogue_mode() -> str:
    return _normalize_cinematic_dialogue_mode(str(current().get("cinematic_dialogue_mode", "cinematic")))


def teleport_for_direct_reply() -> bool:
    return bool(current().get("teleport_for_direct_reply", True))


def first_sentence_max_words() -> int:
    try:
        return max(0, min(15, int(current().get("first_sentence_max_words", 0))))
    except (ValueError, TypeError):
        return 0


def tts_min_clause_words() -> int:
    try:
        return max(1, min(12, int(current().get("tts_min_clause_words", 3))))
    except (ValueError, TypeError):
        return 3


def kobold_tts_url() -> str:
    cfg = current()
    dedicated = str(cfg.get("kobold_tts_url", "") or "").strip().rstrip("/")
    if dedicated:
        return dedicated
    return str(cfg.get("koboldcpp_url", "http://127.0.0.1:5001") or "http://127.0.0.1:5001").strip().rstrip("/")


def stt_ptt_postroll_ms() -> int:
    try:
        return max(40, min(400, int(current().get("stt_ptt_postroll_ms", 120))))
    except (ValueError, TypeError):
        return 120


def stt_vad_silence_ms() -> int:
    try:
        return max(250, min(1500, int(current().get("stt_vad_silence_ms", 480))))
    except (ValueError, TypeError):
        return 480


def verbose_logging_enabled() -> bool:
    return bool(current().get("verbose_logging", False))


_FREQ_MULTIPLIERS: dict[int, float | None] = {
    0: None,
    1: 3.00,
    2: 2.45,
    3: 2.00,
    4: 1.65,
    5: 1.35,
    6: 1.15,
    7: 1.00,
    8: 0.80,
    9: 0.62,
    10: 0.45,
}


def combat_comment_frequency() -> int:
    try:
        return max(0, min(10, int(current().get("combat_comment_frequency", 7))))
    except (ValueError, TypeError):
        return 7


def exploration_comment_frequency() -> int:
    try:
        return max(0, min(10, int(current().get("exploration_comment_frequency", 7))))
    except (ValueError, TypeError):
        return 7


def combat_cooldown_multiplier() -> float | None:
    return _FREQ_MULTIPLIERS.get(combat_comment_frequency(), 1.0)


def exploration_cooldown_multiplier() -> float | None:
    return _FREQ_MULTIPLIERS.get(exploration_comment_frequency(), 1.0)
