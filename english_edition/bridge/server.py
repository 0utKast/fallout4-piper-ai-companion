"""100% Local Bridge Server for Piper Wright in Fallout 4 (English Edition + Live Chat F8).

- Connects to local Ollama (:11434) or KoboldCpp (:5001) with real-time clause streaming.
- Interactive Pip-Boy Live Chat Overlay (Press F8 anytime in Fallout 4 to type free-form questions/comments to Piper).
- Tracks Piper's live Fallout 4 Affinity (`CA_Affinity`), exterior MapMarkers, multi-item loot stacks, and 2nd-person companion/enemy speech.
- Supports live `/clear_memory` and `/factory_reset` actions from Settings and the Lore/Persona Studio.
"""

import json
import random
import re
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable

import diag_log
import memory
import personas
import prompt
import quest_awareness
from barks import is_bark_event, pick_bark_text, pick_checking_notes_bark
from decide import FALLBACK_ACTION, Result, decide, ensure_ollama_running, extract_and_strip_stage_cues, get_kobold_model_name, resolve_direct_cinematic_cue, will_use_kobold_llm
from fo4_resolver import build_or_load_forms_db, enrich_papyrus_snapshot, resolve_fid
from hud_subtitle import SubtitleHUD
from lore_rag import get_lore_rag
from stt_local import VoiceInputController
from voice_local import LocalVoice

HOST, PORT = "127.0.0.1", 7777
HERE = Path(__file__).parent
STATE_FILE = HERE / "state" / f"{personas.current()['id']}.json"
GLOBAL_STATE_FILE = Path.home() / ".piper_ai_bridge" / "state" / "piper_en.json"
LEGACY_GLOBAL_STATE_FILE = Path.home() / ".piper_ai_bridge" / "state" / STATE_FILE.name
LOG_DIR = HERE / "logs"

def _build_fo4_user_logs() -> list[Path]:
    roots = [
        Path.home() / "Documents" / "My Games",
        Path.home() / "OneDrive" / "Documents" / "My Games",
    ]
    mo2_dirs: list[Path] = []
    try:
        from setup_fo4_ini import discover_mo2_instance_dirs, discover_my_games_roots

        roots = discover_my_games_roots()
        mo2_dirs = discover_mo2_instance_dirs()
    except Exception:
        pass

    logs: list[Path] = []
    for root in roots:
        for game_dir in ("Fallout4", "Fallout4VR"):
            logs.append(root / game_dir / "Logs" / "Script" / "User" / "PiperCompanionBridge.0.log")
    for inst_dir in mo2_dirs:
        logs.append(inst_dir / "overwrite" / "Logs" / "Script" / "User" / "PiperCompanionBridge.0.log")

    seen: set[str] = set()
    unique: list[Path] = []
    for lp in logs:
        ks = str(lp).lower()
        if ks not in seen:
            seen.add(ks)
            unique.append(lp)
    return unique


FO4_USER_LOGS = _build_fo4_user_logs()
FO4_USER_LOG = FO4_USER_LOGS[0]

DEFAULT_STATE = {
    "trust": 60,
    "respect": 55,
    "affinity": 0,
    "gift_of_gab": False,
    "romantic": False,
    "lovers_embrace": False,
    "relationship_stage": "Squadmate / Neutral Observer",
    "story_flags": [],
    "companion_name": "Piper Wright",
    "newspaper": "Publick Occurrences (Diamond City)",
    "player_title": "Blue (Sole Survivor of Vault 111)",
    "journal": [
        "I founded Publick Occurrences in Diamond City after handmade investigative posters saved my hometown from my father's killer, Captain Mayburn.",
        "After Mayor McDonough locked me out of Diamond City for publishing 'The Synthetic Truth', I met Blue from Vault 111 at the gates—and now we're chasing the biggest story in the Commonwealth together.",
    ],
    "completed_quests": [],
    "player_opinion": "",
    "faction_views": {},
    "companion_views": {},
    "world_outlook": "",
    "last_reflection_at": "",
    "reflection_count": 0,
    "reflected_through": "",
    "sessions": 0,
}

# Piper Wright's balanced companion & journalistic line styles
LINE_STYLES = {
    "wasteland_observation": (
        4,
        "Point out an atmospheric detail, survival hazard, or tactical observation about the current area, addressing the player as 'Blue'.",
    ),
    "backstory_nat_mayburn": (
        2,
        "Connect the current moment to a brief memory of your little sister Nat in Diamond City, your late father, or your hometown.",
    ),
    "commonwealth_history": (
        3,
        "Share a sharp piece of Commonwealth history or local knowledge (Diamond City, Broken Mask, the CPG Massacre, Goodneighbor, or pre-war Boston ruins).",
    ),
    "faction_opinion": (
        3,
        "Voice your current opinion from PIPER'S EVOLVING WORLD & FACTION VIEWS (prioritizing formed live views over baseline lore) on the Minutemen, Brotherhood of Steel, Railroad, Institute, or Mayor McDonough.",
    ),
    "close_call_humor": (
        2,
        "Crack a dry Boston joke comparing the current situation to one of your past close calls in the Commonwealth.",
    ),
    "tease_blue": (
        3,
        "Affectionately tease 'Blue' about their Vault 111 habits, weapon choice, or knack for walking straight into trouble.",
    ),
    "nick_or_diamond_city": (
        2,
        "Mention your friend Nick Valentine, Diamond City Market, or Power Noodles.",
    ),
    "curious_question": (
        2,
        "Ask Blue one short, perceptive question about what life was like before the bombs or what they think of this place.",
    ),
    "front_page_angle": (
        1,
        "Make a light, passing remark about what a wild story this moment would make for Publick Occurrences, addressing the player as 'Blue'.",
    ),
    "party_companion_banter": (
        4,
        "Address or comment directly on our traveling companion(s) in PARTY_COMPANIONS_TRAVELING_WITH_US, prioritizing your PIPER'S EVOLVING COMPANION VIEWS (and then COMPANION LORE) with warmth or banter.",
    ),
    "squad_action_observation": (
        3,
        "Comment naturally on what one of our traveling companions is actively doing right now in SQUADMATES & LIVE ACTIONS (combat, stealth, weapon drawn, Power Armor, resting, etc.), speaking either directly to them or to 'Blue'.",
    ),
    "active_quest_commentary": (
        4,
        "Comment naturally on our current tracked mission in ACTIVE QUEST(S) (and tie it into our current location if relevant), offering a sharp investigative take or encouraging 'Blue' on our current step.",
    ),
    "environmental_sensory_detail": (
        5,
        "React directly to the current sensory surroundings in SURROUNDINGS & SENSORY PERCEPTION (lighting/darkness, time of day, weather, Pip-Boy radio, or nearby fallen bodies), addressing 'Blue'.",
    ),
    "callback": (
        4,
        "Make a natural callback to a completed quest, field note, or your formed view of 'Blue' from REMEMBERED COMPLETED QUESTS, PIPER'S FIELD NOTES (MEMORY), or PIPER'S FORMED OPINION—tying it naturally into the road ahead.",
    ),
}

NON_REPORTER_LINE_STYLES = {
    "wasteland_observation": (
        4,
        "Point out an atmospheric detail, survival hazard, or tactical observation about the current area, addressing the player as 'Blue'.",
    ),
    "backstory_nat_mayburn": (
        2,
        "Connect the current moment to a brief memory of your little sister Nat in Diamond City or your hometown.",
    ),
    "commonwealth_history": (
        3,
        "Share a sharp piece of Commonwealth history or local knowledge (Diamond City, Goodneighbor, or pre-war Boston ruins).",
    ),
    "faction_opinion": (
        3,
        "Voice your current opinion from PIPER'S EVOLVING WORLD & FACTION VIEWS (prioritizing formed live views over baseline lore) on the Minutemen, Brotherhood of Steel, Railroad, or Institute.",
    ),
    "close_call_humor": (
        2,
        "Crack a dry Boston joke about surviving the Commonwealth wasteland.",
    ),
    "tease_blue": (
        3,
        "Affectionately tease 'Blue' about their Vault 111 habits, weapon choice, or knack for walking straight into trouble.",
    ),
    "nick_or_diamond_city": (
        2,
        "Mention your friend Nick Valentine, Diamond City Market, or Power Noodles.",
    ),
    "party_companion_banter": (
        4,
        "Address or comment directly on our traveling companion(s) in PARTY_COMPANIONS_TRAVELING_WITH_US, prioritizing your PIPER'S EVOLVING COMPANION VIEWS (and then COMPANION LORE) with warmth or banter.",
    ),
    "squad_action_observation": (
        3,
        "Comment naturally on what one of our traveling companions is actively doing right now in SQUADMATES & LIVE ACTIONS (combat, stealth, weapon drawn, Power Armor, resting, etc.), speaking either directly to them or to 'Blue'.",
    ),
    "active_quest_commentary": (
        4,
        "Comment naturally on our current tracked mission in ACTIVE QUEST(S) (and tie it into our current location if relevant), offering a sharp wasteland scout's take or encouraging 'Blue' on our current step.",
    ),
    "environmental_sensory_detail": (
        5,
        "React directly to the current sensory surroundings in SURROUNDINGS & SENSORY PERCEPTION (lighting/darkness, time of day, weather, Pip-Boy radio, or nearby fallen bodies), addressing 'Blue'.",
    ),
    "curious_question": (
        2,
        "Ask Blue one short, friendly question about what life was like before the bombs or what they think of this place.",
    ),
    "callback": (
        4,
        "Make a natural callback to a completed quest, field note, or your formed view of 'Blue' from REMEMBERED COMPLETED QUESTS, PIPER'S FIELD NOTES (MEMORY), or PIPER'S FORMED OPINION—tying it naturally into the road ahead.",
    ),
}

STYLE_EXEMPT = {
    "campfire",
    "reunion",
    "player_chat",
    "companion_item_given",
    "player_pickup",
    "player_gear_changed",
    "player_swimming",
    "player_rads",
    "player_drop_item",
    "player_lockpicking",
    "player_hacking",
    "player_workbench_modding",
    "player_sit_furniture",
    "player_get_up",
    "player_sleep",
    "player_wait",
    "player_sneak_start",
    "player_power_armor_change",
    "player_overencumbered",
    "player_trespassing",
    "player_radio_changed",
    "location_arrived",
    "weather_changed",
    "environment_shift",
    "quest_progress",
    "quest_completed",
    "location_cleared",
    "player_fall_damage",
    "player_vertibird",
    "player_crippled",
    "ally_healed",
    "ally_hurt",
    "combat_start",
    "combat_taunt",
    "combat_kill",
    "combat_end",
    "companion_hurt",
    "player_hurt",
}

_ANTI_DUP_BUFFERED_EVENTS = {
    "player_lockpicking",
    "player_hacking",
}

recent_styles: list[str] = []
said_lately: list[str] = []
chat_history: list[dict] = []
last_live_snapshot: dict = {
    "location_name": "Commonwealth",
    "weather": "",
    "_telemetry_live": False,
    "story_flags": [],
    "player": {"hp": 100, "in_combat": False, "weapon": "10mm Pistol"},
    "companion": {"hp": 100, "in_combat": False, "distance_m": 2.0, "stance": "following", "affinity": 500},
    "world": {"location": "Commonwealth", "weather": "", "time": "", "interior": False},
}
_telemetry_connected_logged = False
_last_logged_telemetry_loc = ""
_unconnected_chat_warned = False
last_comment_at = float("-inf")
last_chat_at = float("-inf")
greeted = False
_decide_lock = threading.Lock()


def _scrub_legacy_journal(state: dict) -> tuple[dict, bool]:
    """Auto-heals legacy v2.0.3 strings and drops legacy raw chat dumps from saved journal memories."""
    journal = state.get("journal")
    if not isinstance(journal, list):
        return state, False
    changed = False
    cleaned: list[str] = []
    for entry in journal:
        if not isinstance(entry, str):
            cleaned.append(entry)
            continue
        if memory.is_legacy_chat_dump(entry):
            changed = True
            continue
        upd = entry
        upd = re.sub(r"\bHellfire Torso\b", "Companion Ivy", upd, flags=re.IGNORECASE)
        upd = re.sub(r"\bHeather\s+and\s+Hellfire\b", "Heather and Ivy", upd, flags=re.IGNORECASE)
        upd = re.sub(r"\bHellfire\s+and\s+Heather\b", "Ivy and Heather", upd, flags=re.IGNORECASE)
        upd = re.sub(r"\bHeather\s+y\s+Hellfire\b", "Heather e Ivy", upd, flags=re.IGNORECASE)
        upd = re.sub(r"\bHellfire\s+y\s+Heather\b", "Ivy y Heather", upd, flags=re.IGNORECASE)
        upd = re.sub(r"\bPOI[A-Za-z0-9_]*\d+[A-Za-z0-9_]*\b", "the Commonwealth", upd)
        if upd != entry:
            changed = True
        cleaned.append(upd)
    if changed:
        state["journal"] = cleaned if cleaned else list(memory.DEFAULT_FRESH_JOURNAL_EN)
    return state, changed


def _looks_spanish_state(data: dict) -> bool:
    blob = " ".join(
        [str(data.get("player_title") or "")]
        + [str(j) for j in (data.get("journal") or []) if isinstance(j, str)]
    ).lower()
    has_es = ("refugio 111" in blob) or bool(re.search(r"\bazul\b", blob)) or ("la verdad sintética" in blob)
    has_en = ("vault 111" in blob) or ("sole survivor" in blob)
    return has_es and not has_en


def load_state() -> dict:
    for sf in (STATE_FILE, GLOBAL_STATE_FILE, LEGACY_GLOBAL_STATE_FILE):
        try:
            if sf.exists():
                raw = json.loads(sf.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    continue
                if sf == LEGACY_GLOBAL_STATE_FILE and _looks_spanish_state(raw):
                    continue
                loaded = memory.ensure_memory_schema({**DEFAULT_STATE, **raw})
                loaded, changed = _scrub_legacy_journal(loaded)
                if changed or sf != STATE_FILE or not GLOBAL_STATE_FILE.exists():
                    save_state(loaded)
                return loaded
        except Exception:
            continue
    return memory.ensure_memory_schema(dict(DEFAULT_STATE))


def save_state(state: dict) -> None:
    payload = json.dumps(state, indent=2, ensure_ascii=False)
    for sf in (STATE_FILE, GLOBAL_STATE_FILE):
        try:
            sf.parent.mkdir(parents=True, exist_ok=True)
            sf.write_text(payload, encoding="utf-8")
        except OSError:
            continue


def apply_decision(state: dict, d: dict) -> dict:
    state["trust"] = max(0, min(100, state["trust"] + int(d.get("trust_delta", 0))))
    state["respect"] = max(0, min(100, state["respect"] + int(d.get("respect_delta", 0))))
    return state


def _clear_live_memory_state(hud: SubtitleHUD | None = None) -> None:
    global greeted, _unreflected_quests, _unreflected_turns
    _reflection_abort_ev.set()
    _unreflected_quests = 0
    _unreflected_turns = 0
    _spoken_completed_quest_keys.clear()
    chat_history.clear()
    said_lately.clear()
    recent_styles.clear()
    _last_bark_event_at.clear()
    last_live_snapshot.pop("_player_location_override", None)
    last_live_snapshot.pop("_override_loc_fid", None)
    last_live_snapshot.pop("_override_cell_fid", None)
    greeted = False
    if hud:
        hud.add_chat_message(
            "sys",
            "",
            "--- 🧹 Piper's conversation & episodic memory cleared (custom Lore, Persona & Settings preserved). ---",
        )


def _factory_reset_live_state(hud: SubtitleHUD | None = None) -> None:
    global greeted, _unreflected_quests, _unreflected_turns
    _reflection_abort_ev.set()
    _unreflected_quests = 0
    _unreflected_turns = 0
    _spoken_completed_quest_keys.clear()
    chat_history.clear()
    said_lately.clear()
    recent_styles.clear()
    _last_bark_event_at.clear()
    last_live_snapshot.pop("_player_location_override", None)
    last_live_snapshot.pop("_override_loc_fid", None)
    last_live_snapshot.pop("_override_cell_fid", None)
    greeted = False
    personas.current()
    get_lore_rag()
    if hud:
        hud.add_chat_message(
            "sys",
            "",
            "--- 🏭 Factory Reset complete: Memory, Lore Cards, Persona, Prompt Directives & Settings restored to defaults! ---",
        )


_menu_state: dict = {"in_menu": False, "menu": "", "opened_mono": 0.0}
_reflection_lock = threading.Lock()
_reflection_running = False
_reflection_abort_ev = threading.Event()
_last_reflection_mono = 0.0
_unreflected_quests = 0
_unreflected_turns = 0
_spoken_completed_quest_keys: dict[str, float] = {}


def _send_kobold_abort(kobold_url: str) -> None:
    try:
        req = urllib.request.Request(
            f"{kobold_url.rstrip('/')}/api/extra/abort",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=0.6):
            pass
    except Exception:
        pass


def _abort_background_reflection_if_running(cfg: dict | None = None) -> None:
    if not _reflection_running:
        return
    _reflection_abort_ev.set()
    cfg_use = cfg or personas.current()
    if will_use_kobold_llm(cfg_use):
        kurl = str(cfg_use.get("koboldcpp_url", "http://127.0.0.1:5001") or "http://127.0.0.1:5001")
        threading.Thread(target=_send_kobold_abort, args=(kurl,), daemon=True).start()


def _handle_completed_quest_marker(q_data: dict) -> dict | None:
    global _unreflected_quests
    if not isinstance(q_data, dict):
        return None
    try:
        pcode = int(q_data.get("p") or 0)
        raw_fid = int(q_data.get("fid") or 0)
        stage = int(q_data.get("st") or 0)
        loc_fid = int(q_data.get("loc_fid") or 0)
        day_val = int(q_data.get("day") or 0)
        is_baseline = bool(q_data.get("baseline", False))
    except Exception:
        return None
    if not raw_fid:
        return None
    loc_name = ""
    if loc_fid:
        loc_name = resolve_fid(loc_fid, "")
    if not loc_name:
        loc_name = (last_live_snapshot.get("world") or {}).get("location") or last_live_snapshot.get("location_name") or ""
    q_entry = quest_awareness.resolve_completed_quest(pcode, raw_fid, stage, loc_name=loc_name, in_game_day=day_val)
    if not q_entry:
        return None
    with memory._lock:
        st, changed = memory.record_completed_quest(load_state(), q_entry, is_baseline=is_baseline)
        if changed:
            save_state(st)
    if changed or not is_baseline:
        if changed and not is_baseline:
            _unreflected_quests += 1
        tag = "baseline" if is_baseline else ("completed" if changed else "replayed")
        print(f"[QuestDone] ({tag}) Recorded '{q_entry['title']}' -> {q_entry['outcome']}", flush=True)
        diag_log.emit(
            "0.QUEST_COMPLETED",
            f"mode={tag} title={q_entry['title']!r} stage={stage} outcome={q_entry['outcome']!r}",
            event="quest_completed",
        )
        return q_entry
    return None


def _run_reflection_worker(reason: str, force: bool = False) -> dict:
    global _reflection_running, _last_reflection_mono, _unreflected_quests, _unreflected_turns
    t0 = time.perf_counter()
    acquired_decide = False
    try:
        acquired_decide = _decide_lock.acquire(blocking=bool(force), timeout=(4.0 if force else -1))
        if not acquired_decide:
            return {"ok": False, "skipped": "decide_lock_busy"}
        if _reflection_abort_ev.is_set() and not force:
            return {"ok": False, "skipped": "aborted_before_llm"}

        with memory._lock:
            cur_st = load_state()
        since_stamp = str(cur_st.get("reflected_through") or "")
        recent_turns = memory.turns_after(since_stamp) if since_stamp else memory.turns_after("")
        if not recent_turns and not (cur_st.get("completed_quests") or []) and _unreflected_quests < 1 and not force:
            return {"ok": False, "skipped": "no_new_material"}

        updated_st, reflection_out = memory.reflect_background(
            cur_st,
            turns=recent_turns[-40:],
            abort_event=(None if force else _reflection_abort_ev),
        )
        if _reflection_abort_ev.is_set() and not force:
            return {"ok": False, "skipped": "aborted_after_llm"}

        with memory._lock:
            latest_st = load_state()
            latest_st["player_opinion"] = updated_st.get("player_opinion", "")
            latest_st["world_outlook"] = updated_st.get("world_outlook", "")
            latest_st["faction_views"] = updated_st.get("faction_views", {})
            latest_st["companion_views"] = updated_st.get("companion_views", {})
            latest_st["journal"] = updated_st.get("journal", [])
            latest_st["trust"] = updated_st.get("trust", latest_st.get("trust", 60))
            latest_st["respect"] = updated_st.get("respect", latest_st.get("respect", 55))
            latest_st["last_reflection_at"] = updated_st.get("last_reflection_at", "")
            latest_st["reflection_count"] = updated_st.get("reflection_count", 0)
            latest_st["reflected_through"] = updated_st.get("reflected_through", "")
            for q in latest_st.get("completed_quests") or []:
                if isinstance(q, dict):
                    q["reflected"] = True
            save_state(latest_st)

        _last_reflection_mono = time.monotonic()
        _unreflected_quests = 0
        _unreflected_turns = 0
        ms = int(round((time.perf_counter() - t0) * 1000.0))
        print(
            f"[Reflect] Updated persistent memory & views ({reason}, {ms} ms, quests={len(latest_st.get('completed_quests') or [])}, factions={len(latest_st.get('faction_views') or {})}, companions={len(latest_st.get('companion_views') or {})}).",
            flush=True,
        )
        diag_log.emit(
            "REFLECT_DONE",
            f"reason={reason} ms={ms} factions={len(latest_st.get('faction_views') or {})} companions={len(latest_st.get('companion_views') or {})} opinion={latest_st.get('player_opinion', '')!r}",
            event="background_reflection",
        )
        return {"ok": True, "ms": ms, "reflection": reflection_out, "state": latest_st}
    except InterruptedError as ie:
        diag_log.emit("REFLECT_ABORT", f"reason={reason} msg={ie}", event="background_reflection")
        return {"ok": False, "skipped": "aborted"}
    except Exception as e:
        print(f"[Reflect] Note ({reason}): {e}", flush=True)
        return {"ok": False, "error": str(e)}
    finally:
        if acquired_decide:
            try:
                _decide_lock.release()
            except Exception:
                pass
        with _reflection_lock:
            _reflection_running = False
            _reflection_abort_ev.clear()


def _maybe_trigger_background_reflection(
    reason: str = "menu",
    voice: LocalVoice | None = None,
    force: bool = False,
    sync_wait: bool = False,
) -> dict:
    global _reflection_running
    cfg = personas.current()
    if not force:
        if not cfg.get("enable_background_reflection", True):
            return {"ok": False, "skipped": "disabled"}
        if voice is not None and (voice.is_speaking(cooldown_s=0.35) or getattr(voice, "_currently_synthesizing", False)):
            return {"ok": False, "skipped": "voice_busy"}
        base_cd = float(cfg.get("reflection_min_cooldown_s", 300) or 300)
        eff_cd = min(base_cd, 90.0) if _unreflected_quests >= 1 else base_cd
        now_m = time.monotonic()
        if _last_reflection_mono > 0.0 and (now_m - _last_reflection_mono) < eff_cd:
            return {"ok": False, "skipped": "cooldown"}
        if _unreflected_quests < 1 and _unreflected_turns < 6:
            return {"ok": False, "skipped": "below_threshold"}

    with _reflection_lock:
        if _reflection_running:
            return {"ok": False, "skipped": "already_running"}
        _reflection_abort_ev.clear()
        _reflection_running = True

    if sync_wait:
        return _run_reflection_worker(reason=reason, force=force)
    threading.Thread(target=_run_reflection_worker, args=(reason, force), daemon=True).start()
    return {"ok": True, "started": True, "reason": reason}


def _handle_menu_marker(menu_data: dict, voice: LocalVoice | None = None) -> None:
    if not isinstance(menu_data, dict):
        return
    m_name = str(menu_data.get("menu") or "").strip()
    is_open = bool(menu_data.get("opening", False))
    _menu_state["menu"] = m_name
    _menu_state["in_menu"] = is_open
    if is_open:
        _menu_state["opened_mono"] = time.monotonic()
    if voice is not None and getattr(voice, "lip_driver", None) is not None and hasattr(voice.lip_driver, "notify_menu_state"):
        voice.lip_driver.notify_menu_state(is_open)
    diag_log.emit("0.MENU_STATE", f"menu={m_name!r} opening={is_open}", event="menu_state")
    if is_open and m_name in (
        "LoadingMenu",
        "PipboyMenu",
        "PauseMenu",
        "WorkshopMenu",
        "BarterMenu",
        "ContainerMenu",
        "ExamineMenu",
        "LevelUpMenu",
    ):
        _maybe_trigger_background_reflection(reason=m_name, voice=voice, force=False, sync_wait=False)


def pick_line_style(state: dict, snapshot: dict | None = None) -> tuple[str, str]:
    active_map = LINE_STYLES if prompt.is_reporter_persona() else NON_REPORTER_LINE_STYLES
    has_party = bool((snapshot or {}).get("party_companion_names"))
    has_quest = bool((snapshot or {}).get("active_quests"))
    has_memory_callback = bool(state.get("journal") or state.get("completed_quests") or state.get("player_opinion"))
    names = [n for n in active_map if n not in recent_styles[-2:]]
    if not has_party:
        names = [n for n in names if n not in ("party_companion_banter", "squad_action_observation")]
    if not has_quest:
        names = [n for n in names if n != "active_quest_commentary"]
    if not has_memory_callback:
        names = [n for n in names if n != "callback"]
    if not names:
        names = [
            n
            for n in active_map
            if (has_party or n not in ("party_companion_banter", "squad_action_observation"))
            and (has_quest or n != "active_quest_commentary")
            and (has_memory_callback or n != "callback")
        ]
    style = random.choices(names, weights=[active_map[n][0] for n in names])[0]
    recent_styles.append(style)
    del recent_styles[:-4]
    return style, active_map[style][1]


def _ngrams(text: str, n: int = 4) -> set:
    words = re.findall(r"[a-z0-9']+", text.lower())
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def repeats(line: str, earlier: list[str]) -> bool:
    if not line or not earlier:
        return False
    norm_line = re.sub(r"\W+", " ", line.lower()).strip()
    for prev in earlier:
        if norm_line and norm_line == re.sub(r"\W+", " ", prev.lower()).strip():
            return True
    grams = _ngrams(line)
    return bool(grams) and any(grams & _ngrams(e) for e in earlier)


def _json_safe_default(obj):
    if isinstance(obj, (set, frozenset, tuple)):
        return sorted(str(x) for x in obj) if isinstance(obj, (set, frozenset)) else list(obj)
    if isinstance(obj, Path):
        return str(obj)
    return str(obj)


def log_turn(entry: dict) -> None:
    try:
        line = json.dumps(entry, ensure_ascii=False, default=_json_safe_default) + "\n"
    except Exception as exc:
        print(f"[Bridge] log_turn serialization note: {exc}", flush=True)
        return
    fname = f"{datetime.now():%Y-%m-%d}.jsonl"
    for ldir in (LOG_DIR, Path.home() / ".piper_ai_bridge" / "logs"):
        try:
            ldir.mkdir(parents=True, exist_ok=True)
            with (ldir / fname).open("a", encoding="utf-8") as f:
                f.write(line)
            return
        except OSError:
            continue


COMBAT_FREQUENCY_EVENTS: set[str] = {
    "combat_start",
    "combat_taunt",
    "combat_kill",
    "combat_end",
    "companion_hurt",
    "companion_recovered",
    "ally_healed",
    "ally_hurt",
    "player_hurt",
    "player_crippled",
}

EXPLORATION_FREQUENCY_EVENTS: set[str] = {
    "location_arrived",
    "quest_progress",
    "quest_completed",
    "location_cleared",
    "weather_changed",
    "environment_shift",
    "player_gear_changed",
    "player_pickup",
    "player_swimming",
    "player_rads",
    "player_drop_item",
    "player_lockpicking",
    "player_hacking",
    "player_workbench_modding",
    "player_sit_furniture",
    "player_get_up",
    "player_sleep",
    "player_wait",
    "player_sneak_start",
    "player_power_armor_change",
    "player_overencumbered",
    "player_trespassing",
    "player_radio_changed",
    "player_fall_damage",
    "player_vertibird",
    "affinity_like",
    "affinity_love",
    "affinity_dislike",
    "affinity_hate",
    "heartbeat",
}

BARK_EVENT_COOLDOWNS: dict[str, float] = {
    "combat_start": 22.0,
    "combat_taunt": 12.0,
    "combat_kill": 7.5,
    "combat_end": 12.0,
    "companion_hurt": 22.0,
    "companion_recovered": 18.0,
    "ally_healed": 10.0,
    "ally_hurt": 18.0,
    "player_hurt": 22.0,
    "companion_item_given": 5.0,
    "player_pickup": 6.0,
    "player_gear_changed": 10.0,
    "player_swimming": 25.0,
    "player_rads": 22.0,
    "player_drop_item": 8.0,
    "player_lockpicking": 10.0,
    "player_hacking": 10.0,
    "player_workbench_modding": 15.0,
    "player_sit_furniture": 15.0,
    "player_get_up": 15.0,
    "player_sleep": 10.0,
    "player_wait": 10.0,
    "player_sneak_start": 30.0,
    "player_power_armor_change": 18.0,
    "player_overencumbered": 40.0,
    "player_trespassing": 40.0,
    "player_radio_changed": 22.0,
    "location_arrived": 22.0,
    "quest_progress": 25.0,
    "location_cleared": 22.0,
    "weather_changed": 35.0,
    "environment_shift": 35.0,
    "player_fall_damage": 22.0,
    "player_vertibird": 25.0,
    "player_crippled": 22.0,
    "affinity_like": 18.0,
    "affinity_dislike": 18.0,
}


def _effective_event_cooldown(ev: str) -> tuple[bool, float]:
    """Returns `(allowed, scaled_cooldown_s)` for an event using the user's frequency sliders."""
    base = float(BARK_EVENT_COOLDOWNS.get(ev, 0.0))
    if ev in COMBAT_FREQUENCY_EVENTS:
        mult = personas.combat_cooldown_multiplier()
    elif ev in EXPLORATION_FREQUENCY_EVENTS:
        mult = personas.exploration_cooldown_multiplier()
    else:
        mult = 1.0
    if mult is None:
        return False, 0.0
    return True, base * mult
_last_bark_event_at: dict[str, float] = {}
_last_darkness_cell_at: dict[tuple[int, int], float] = {}
_FO4_LOG_TS_RE = re.compile(r"^\[(\d{2}/\d{2}/\d{4}\s*-\s*\d{2}:\d{2}:\d{2}(?:AM|PM)?)\]")


def _extract_fo4_log_ts(line: str) -> str:
    m = _FO4_LOG_TS_RE.match((line or "").lstrip())
    return m.group(1) if m else ""


def _is_stale_combat_event(ev: str, rx_mono: float, snapshot: dict | None = None) -> tuple[bool, str]:
    if not rx_mono:
        return False, ""
    age_s = time.monotonic() - rx_mono
    if isinstance(snapshot, dict):
        if ev in ("combat_taunt", "combat_start", "combat_kill") and snapshot.get("in_menu"):
            return True, "in_menu_paused"
        papyrus_s = max(0.0, float(snapshot.get("papyrus_ms") or 0) / 1000.0)
        total_age = age_s + papyrus_s
        if ev in ("combat_taunt", "combat_start") and total_age > 5.0:
            return True, f"total_age_{total_age:.2f}s>5s(papyrus_ms={int(round(papyrus_s * 1000))})"
        if ev == "combat_kill" and total_age > 8.0:
            return True, f"total_age_{total_age:.2f}s>8s(papyrus_ms={int(round(papyrus_s * 1000))})"
    live_rx = float(last_live_snapshot.get("_rx_mono") or 0.0)
    live_in_combat = bool(
        (last_live_snapshot.get("player") or {}).get("in_combat")
        or (last_live_snapshot.get("companion") or {}).get("in_combat")
    )
    if ev in ("combat_taunt", "combat_start"):
        if age_s > 5.0:
            return True, f"age_{age_s:.2f}s>5s"
        if live_rx > rx_mono and not live_in_combat:
            return True, "combat_already_ended"
    elif ev == "combat_kill":
        if age_s > 8.0:
            return True, f"age_{age_s:.2f}s>8s"
    return False, ""


def _sync_progression_from_snapshot(snapshot: dict) -> None:
    global _unreflected_quests
    comp = snapshot.get("companion") or {}
    comp_aff = comp.get("affinity")
    has_gab = "gift_of_gab" in comp
    has_rom = "romantic" in comp
    has_lemb = "lovers_embrace" in comp
    s_flags = snapshot.get("story_flags")
    if comp_aff is not None or has_gab or has_rom or has_lemb or s_flags:
        new_bond_unlocked: list[str] = []
        with memory._lock:
            st = load_state()
            changed = False
            if comp_aff is not None and int(comp_aff) != st.get("affinity"):
                st["affinity"] = int(comp_aff)
                changed = True
            if has_gab:
                gab_val = bool(comp.get("gift_of_gab"))
                if gab_val and not bool(st.get("gift_of_gab")):
                    new_bond_unlocked.append("Gift of Gab")
                if gab_val != bool(st.get("gift_of_gab")):
                    st["gift_of_gab"] = gab_val
                    changed = True
            if has_rom:
                rom_val = bool(comp.get("romantic"))
                if rom_val and not bool(st.get("romantic")):
                    new_bond_unlocked.append("Romantic Partner")
                if rom_val != bool(st.get("romantic")):
                    st["romantic"] = rom_val
                    changed = True
            if has_lemb:
                lemb_val = bool(comp.get("lovers_embrace"))
                if lemb_val != bool(st.get("lovers_embrace")):
                    st["lovers_embrace"] = lemb_val
                    changed = True
            if isinstance(s_flags, list):
                merged = list(dict.fromkeys((st.get("story_flags") or []) + s_flags))
                if merged != st.get("story_flags"):
                    st["story_flags"] = merged
                    changed = True
            new_stage = memory.compute_relationship_stage(
                st.get("affinity", 0),
                bool(st.get("gift_of_gab", False)),
                bool(st.get("romantic", False)),
            )
            if new_stage != st.get("relationship_stage"):
                st["relationship_stage"] = new_stage
                changed = True
            if changed:
                save_state(st)
        if new_bond_unlocked:
            _unreflected_quests += 1
            print(
                f"[BondMilestone] Unlocked organic milestone(s): {', '.join(new_bond_unlocked)} -> queued automatic memory reflection.",
                flush=True,
            )


def process_snapshot(
    snapshot: dict,
    hud: SubtitleHUD | None = None,
    voice: LocalVoice | None = None,
    stream_cb: Callable[[str], None] | None = None,
) -> Result:
    global last_comment_at, last_chat_at, greeted, last_live_snapshot, _telemetry_connected_logged, _last_logged_telemetry_loc
    ev = snapshot.get("event", "heartbeat")
    is_chat = ev == "player_chat"
    rx_mono = float(snapshot.get("_rx_mono") or time.monotonic())
    trace = snapshot.get("_trace")
    if trace is None and not is_chat and ev not in ("telemetry_sync", "open_chat"):
        trace = diag_log.new_trace(
            ev,
            ev_src=str(snapshot.get("ev_src") or ev),
            t0_mono=rx_mono,
            papyrus_ms=snapshot.get("papyrus_ms"),
            fo4_log_ts=str(snapshot.get("_fo4_log_ts") or ""),
        )

    if not is_chat:
        prev_override = last_live_snapshot.get("_player_location_override", "")
        prev_ov_loc_fid = last_live_snapshot.get("_override_loc_fid")
        prev_ov_cell_fid = last_live_snapshot.get("_override_cell_fid")
        snapshot = enrich_papyrus_snapshot(snapshot)
        snapshot["_telemetry_live"] = True
        snapshot["_rx_mono"] = rx_mono
        if prev_override and snapshot.get("loc_fid") == prev_ov_loc_fid and snapshot.get("cell_fid") == prev_ov_cell_fid:
            snapshot["_player_location_override"] = prev_override
            snapshot["_override_loc_fid"] = prev_ov_loc_fid
            snapshot["_override_cell_fid"] = prev_ov_cell_fid
        _sync_progression_from_snapshot(snapshot)
        last_live_snapshot = dict(snapshot)
        loc_now = (snapshot.get("world") or {}).get("location") or snapshot.get("location_name") or "Commonwealth"
        wthr_now = (snapshot.get("world") or {}).get("weather") or snapshot.get("weather") or "Clear Sky"
        if not _telemetry_connected_logged:
            _telemetry_connected_logged = True
            _last_logged_telemetry_loc = loc_now
            print(f"[Telemetry] Connected to PiperCompanionAI.esp -> Location: '{loc_now}' | Weather: '{wthr_now}'", flush=True)
        elif loc_now and loc_now != _last_logged_telemetry_loc:
            _last_logged_telemetry_loc = loc_now
            print(f"[Telemetry] Location updated -> '{loc_now}'", flush=True)
        if voice and voice.lip_driver:
            voice.lip_driver.notify_ingame_snapshot(snapshot)
    else:
        last_chat_at = time.monotonic()

    if ev == "telemetry_sync":
        pl_combat_idle = bool(
            (snapshot.get("player") or {}).get("in_combat")
            or (snapshot.get("companion") or {}).get("in_combat")
        )
        if (
            not pl_combat_idle
            and not snapshot.get("in_menu")
            and not (hud and hud.chat_open)
            and not snapshot.get("vanilla_busy")
            and (time.monotonic() - max(last_comment_at, last_chat_at)) >= 25.0
        ):
            _maybe_trigger_background_reflection(reason="calm_idle", voice=voice, force=False, sync_wait=False)
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    if ev == "open_chat":
        last_chat_at = time.monotonic()
        if hud:
            hud.open_chat()
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    if trace is not None and not is_chat:
        q_wait_ms = max(0, int(round((time.monotonic() - rx_mono) * 1000.0)))
        loc_d = (snapshot.get("world") or {}).get("location") or snapshot.get("location_name") or "Commonwealth"
        diag_log.emit(
            "2.DISPATCH",
            (
                f"queue_wait_ms={q_wait_ms} loc={loc_d!r} "
                f"killed={snapshot.get('killed_enemy', '')!r} killer_role={(snapshot.get('killer_role', '') if ev == 'combat_kill' else '')!r} "
                f"taunt_target={snapshot.get('taunt_target', '')!r}"
            ),
            trace=trace,
        )

    if ev == "heartbeat" and snapshot.get("companion", {}).get("recruited") is False:
        if trace is not None:
            diag_log.emit("DROP_NOT_RECRUITED", "companion.recruited is False", trace=trace)
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    # Queue reactive events behind ongoing speech instead of dropping them or letting Piper interrupt herself;
    # only drop background 'heartbeat' ticks if Piper is already speaking.
    if ev == "heartbeat" and voice and voice.is_speaking(cooldown_s=2.5):
        if trace is not None:
            diag_log.emit("DROP_SPEAKING_HB", "heartbeat dropped while Piper speaking", trace=trace)
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    stale_pre, stale_pre_reason = _is_stale_combat_event(ev, rx_mono, snapshot=snapshot)
    if stale_pre:
        if trace is not None:
            diag_log.emit("DROP_STALE", f"stage=pre_bark reason={stale_pre_reason}", trace=trace)
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    if (
        ev == "environment_shift"
        and str(snapshot.get("env_shift_kind") or "").strip().lower() == "darkness"
        and bool((snapshot.get("world") or {}).get("interior", snapshot.get("interior", False)))
    ):
        light_now = int(snapshot.get("light_level", 50) if snapshot.get("light_level") is not None else 50)
        if light_now >= 12:
            if trace is not None:
                diag_log.emit("DROP_LIGHT_NOISE", f"interior light_level={light_now}>=12 (stealth-corner sensor noise)", trace=trace)
            return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
        cell_key = (int(snapshot.get("cell_fid") or 0), int(snapshot.get("loc_fid") or 0))
        now_dk = time.monotonic()
        if (now_dk - _last_darkness_cell_at.get(cell_key, -9999.0)) < 300.0:
            if trace is not None:
                diag_log.emit("DROP_LIGHT_REPEAT", f"cell={cell_key} light_level={light_now} (<300s dedup)", trace=trace)
            return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
        _last_darkness_cell_at[cell_key] = now_dk

    if is_bark_event(ev) or ev in BARK_EVENT_COOLDOWNS or ev in COMBAT_FREQUENCY_EVENTS or ev in EXPLORATION_FREQUENCY_EVENTS:
        allowed_ev, min_cd = _effective_event_cooldown(ev)
        if not allowed_ev:
            if trace is not None:
                diag_log.emit("DROP_FREQ_OFF", f"event={ev}", trace=trace)
            return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
        if is_bark_event(ev) or ev in BARK_EVENT_COOLDOWNS:
            now_m = time.monotonic()
            elapsed_cd = now_m - _last_bark_event_at.get(ev, -999.0)
            if min_cd > 0.0 and elapsed_cd < min_cd:
                if trace is not None:
                    diag_log.emit("DROP_COOLDOWN", f"elapsed_s={elapsed_cd:.2f} < min_cd={min_cd:.1f}", trace=trace)
                return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
        if is_bark_event(ev) and personas.use_prerecorded_barks():
            bark_text = pick_bark_text(ev, snapshot=snapshot)
            if bark_text:
                if voice and voice.is_speaking(cooldown_s=0.20):
                    max_b_wait = 2.0 if ev in ("combat_taunt", "combat_start") else 25.0
                    print(f"[Queue] Holding '{ev}' comment until Piper finishes her current line...", flush=True)
                    t_wait_b = time.monotonic()
                    while voice.is_speaking(cooldown_s=0.20) and (time.monotonic() - t_wait_b) < max_b_wait:
                        stale_w, stale_w_reason = _is_stale_combat_event(ev, rx_mono, snapshot=snapshot)
                        if stale_w:
                            if trace is not None:
                                diag_log.emit("DROP_STALE", f"stage=bark_wait reason={stale_w_reason}", trace=trace)
                            return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
                        time.sleep(0.05)
                    if ev in ("combat_taunt", "combat_start") and voice.is_speaking(cooldown_s=0.20):
                        if trace is not None:
                            diag_log.emit("DROP_STALE_BUSY", f"stage=bark_wait still speaking after {max_b_wait:.1f}s", trace=trace)
                        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
                stale_post_bw, stale_post_bw_reason = _is_stale_combat_event(ev, rx_mono, snapshot=snapshot)
                if stale_post_bw:
                    if trace is not None:
                        diag_log.emit("DROP_STALE", f"stage=post_bark_wait reason={stale_post_bw_reason}", trace=trace)
                    return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
                cfg_now = personas.current()
                p_name = personas.player_name()
                if str(cfg_now.get("nickname_frequency", "normal")).lower() == "never":
                    bark_text = re.sub(r",?\s*\bBlue\b!?", "!", bark_text).replace("!!", "!")
                elif p_name.strip().lower() not in ("", "blue"):
                    bark_text = re.sub(r"\bBlue\b", p_name, bark_text)
                dist = snapshot.get("companion", {}).get("distance_m", 2.0)
                speaker_name = cfg_now["name"]
                if hud:
                    hud.show(speaker_name, bark_text)
                if snapshot.get("voiced_ingame"):
                    ttfa_b = 0.0
                else:
                    ttfa_b = voice.play_bark_fast(bark_text, distance_m=dist, trace=trace) if voice else 0.0
                said_lately.append(bark_text)
                del said_lately[:-12]
                last_comment_at = time.monotonic()
                if ev in BARK_EVENT_COOLDOWNS:
                    _last_bark_event_at[ev] = last_comment_at
                mood_map = {
                    "combat_start": "alert",
                    "combat_taunt": "alert",
                    "combat_kill": "cheerful",
                    "combat_end": "cheerful",
                    "companion_hurt": "worried",
                    "affinity_dislike": "worried",
                    "affinity_hate": "protective",
                }
                bark_dec = {
                    "say": bark_text,
                    "mood": mood_map.get(ev, "cheerful"),
                    "action": "none",
                    "trust_delta": 2 if ev in ("recruited", "affinity_like", "affinity_love", "affinity_max_perk") else (-2 if ev in ("affinity_dislike", "affinity_hate") else 0),
                    "respect_delta": 1 if ev in ("combat_end", "affinity_like", "affinity_love") else 0,
                    "memory_note": "",
                }
                with memory._lock:
                    st = apply_decision(load_state(), bark_dec)
                    save_state(st)
                bark_model = "koboldcpp_tts_bark" if (voice and voice.use_kobold_tts) else "kokoro_bark_cache_en"
                res_bark = Result(bark_dec, bark_model, 0.0, ttfa_s=ttfa_b, streamed_voice=True)
                clean_bark_snap = {k: v for k, v in snapshot.items() if not str(k).startswith("_")}
                log_turn(
                    {
                        "at": datetime.now(timezone.utc).isoformat(),
                        "model": res_bark.model,
                        "snapshot": clean_bark_snap,
                        "decision": bark_dec,
                        "latency_s": 0.0,
                        "ttfa_s": ttfa_b,
                        "tokens_per_s": 0.0,
                        "error": None,
                        "problems": [],
                    }
                )
                return res_bark

    exp_mult = personas.exploration_cooldown_multiplier()
    base_cooldown = float(personas.current()["comment_cooldown_s"])
    chat_quiet_s = min(120.0, max(5.0, base_cooldown * (exp_mult if exp_mult is not None else 1.0)))
    if ev == "heartbeat" and ((hud and hud.chat_open) or (time.monotonic() - last_chat_at) < chat_quiet_s):
        if trace is not None:
            diag_log.emit("DROP_CHAT_QUIET", "heartbeat skipped during/after chat", trace=trace)
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    cooldown = max(0.0, base_cooldown * (exp_mult if exp_mult is not None else 1.0))
    hb_elapsed = time.monotonic() - last_comment_at
    if snapshot.get("event") == "heartbeat" and hb_elapsed < cooldown:
        if trace is not None:
            diag_log.emit("DROP_HB_COOLDOWN", f"elapsed_s={hb_elapsed:.1f} < cooldown_s={cooldown:.1f}", trace=trace)
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

    if ev not in ("telemetry_sync", "heartbeat"):
        _abort_background_reflection_if_running(personas.current())

    t_lock_req = time.perf_counter()
    with _decide_lock:
        lock_wait_ms = int(round((time.perf_counter() - t_lock_req) * 1000.0))
        stale_lk, stale_lk_reason = _is_stale_combat_event(ev, rx_mono, snapshot=snapshot)
        if stale_lk:
            if trace is not None:
                diag_log.emit("DROP_STALE", f"stage=in_lock lock_wait_ms={lock_wait_ms} reason={stale_lk_reason}", trace=trace)
            return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)

        cfg_cur = personas.current()
        llm_uses_kobold = will_use_kobold_llm(cfg_cur)
        kobold_llm_url = str(cfg_cur.get("koboldcpp_url", "http://127.0.0.1:5001") or "http://127.0.0.1:5001").rstrip("/")
        same_single_kobold = bool(
            voice
            and voice.use_kobold_tts
            and llm_uses_kobold
            and voice.kobold_tts_url.rstrip("/") == kobold_llm_url
        )

        synth_wait_ms = 0
        if (not is_chat or same_single_kobold) and voice:
            t_syn0 = time.monotonic()
            max_syn_wait = 6.0 if is_chat else (2.0 if ev in ("combat_taunt", "combat_start") else 18.0)
            while (voice._currently_synthesizing or not voice._synth_queue.empty()) and (time.monotonic() - t_syn0) < max_syn_wait:
                if not is_chat:
                    stale_sw, stale_sw_reason = _is_stale_combat_event(ev, rx_mono, snapshot=snapshot)
                    if stale_sw:
                        if trace is not None:
                            diag_log.emit("DROP_STALE", f"stage=synth_wait reason={stale_sw_reason}", trace=trace)
                        return Result(dict(FALLBACK_ACTION), cfg_cur["ollama_model"], 0.0)
                time.sleep(0.1)
            synth_wait_ms = int(round((time.monotonic() - t_syn0) * 1000.0))
            if ev in ("combat_taunt", "combat_start") and (voice._currently_synthesizing or not voice._synth_queue.empty()):
                if trace is not None:
                    diag_log.emit("DROP_STALE_BUSY", f"stage=synth_wait synth_wait_ms={synth_wait_ms}", trace=trace)
                return Result(dict(FALLBACK_ACTION), cfg_cur["ollama_model"], 0.0)

        queued_behind_speech = bool(not is_chat and voice and voice.is_speaking(cooldown_s=0.20))
        if queued_behind_speech and ev in ("combat_taunt", "combat_start"):
            if trace is not None:
                diag_log.emit("DROP_STALE_BUSY", f"stage=pre_llm piper_speaking=True lock_wait_ms={lock_wait_ms}", trace=trace)
            return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
        if queued_behind_speech:
            print(
                f"[Queue] Queuing '{ev}' behind Piper's current speech (preparing follow-up response)...",
                flush=True,
            )

        state = load_state()

        if snapshot.get("event") == "summoned" and state.get("sessions") and not greeted:
            snapshot = {
                **snapshot,
                "event": "reunion",
                "last_together": memory.since_last_session(state),
            }

        if snapshot.get("event") in ("summoned", "reunion"):
            greeted = True

        lines = snapshot.get("recent_lines") or []
        snapshot = {
            **snapshot,
            "recent_lines": (said_lately + [l for l in lines if l not in said_lately])[-8:],
            "chat_history": list(chat_history[-6:]),
        }

        cfg_cur = personas.current()
        if cfg_cur["variety_mode"] and snapshot.get("event") not in STYLE_EXEMPT:
            style_key, style_text = pick_line_style(state, snapshot)
            p_name_style = personas.player_name()
            if p_name_style.strip().lower() not in ("", "blue"):
                style_text = re.sub(r"\bBlue\b", p_name_style, style_text)
            snapshot = {
                **snapshot,
                "line_style_key": style_key,
                "line_style": style_text,
            }

        dist = snapshot.get("companion", {}).get("distance_m", 2.0)
        speaker_name = cfg_cur["name"]
        streamed_clauses: list[str] = []
        use_ingame_fuz = bool(voice and voice.can_use_ingame_fuz_audio(dist))
        fuz_deny = "" if use_ingame_fuz else (voice.fuz_deny_reason(dist) if voice else "no_voice")

        # Live Quest & Wiki Search in F8 Chat / Voice STT (with 0.00s "checking my notes" voice bark on uncached lookups)
        if is_chat and snapshot.get("player_text"):
            ptxt = str(snapshot.get("player_text") or "").strip()
            p_low = ptxt.lower()
            prev_q = ""
            for turn in reversed(snapshot.get("chat_history") or []):
                if "Piper" not in turn.get("speaker", ""):
                    prev_q = turn.get("text", "")
                    break
            p_comp_names = list(snapshot.get("party_companion_names") or [])
            loc_cur = (
                snapshot.get("_player_location_override")
                or (snapshot.get("world") or {}).get("location")
                or snapshot.get("location_name")
                or ""
            )
            asks_loc = any(w in p_low for w in prompt._LOCATION_QUESTION_WORDS)
            rag_docs = get_lore_rag().retrieve(
                query=ptxt,
                prev_query=prev_q,
                location_name=loc_cur if asks_loc else "",
                nearby_names=p_comp_names if any(n.lower().split()[0] in p_low for n in p_comp_names) else [],
                top_k=2,
                is_chat=True,
                reporter_mode=prompt.is_reporter_persona(),
            )
            snapshot = {**snapshot, "_rag_docs": rag_docs}

            def _play_checking_notes_filler() -> None:
                nonlocal queued_behind_speech
                filler = pick_checking_notes_bark(personas.player_name())
                if str(cfg_cur.get("nickname_frequency", "normal")).lower() == "never":
                    filler = re.sub(r",?\s*\bBlue\b", "", filler).replace("  ", " ").strip()
                if hud:
                    hud.show(speaker_name, filler)
                    hud.add_chat_message(
                        "status",
                        "",
                        "🗞️ Piper is checking her press notes (Fallout / Sim Settlements 2 Wiki)...",
                    )
                if stream_cb:
                    stream_cb(filler)
                if voice:
                    voice.play_bark_fast(filler, distance_m=dist)
                    queued_behind_speech = True

            wiki_notes = quest_awareness.lookup_wiki_notes(
                ptxt,
                snapshot.get("active_quests") or [],
                rag_docs,
                on_before_network_fetch=_play_checking_notes_filler,
            )
            if wiki_notes:
                snapshot = {**snapshot, "wiki_notes": wiki_notes}

        can_stream_voice_live = bool(
            voice
            and voice.enabled
            and (voice.kokoro is not None or voice.use_kobold_tts)
            and not same_single_kobold
            and (not use_ingame_fuz or personas.fuz_clause_streaming_enabled())
        )
        voice_dispatched_live = False
        voice_first_clause_s = 0.0
        t_decide_start = time.perf_counter()

        is_direct_cin_eligible = bool(
            ev in ("player_chat", "what_do_you_think", "campfire")
            and not bool((snapshot.get("player") or {}).get("in_combat"))
            and float(dist) <= 18.0
            and (personas.cinematic_dialogue_mode() if hasattr(personas, "cinematic_dialogue_mode") else "cinematic") != "off"
        )
        use_scene_merge = bool(
            is_direct_cin_eligible
            and use_ingame_fuz
            and (personas.cinematic_dialogue_mode() if hasattr(personas, "cinematic_dialogue_mode") else "cinematic") == "cinematic"
        )
        if (
            use_scene_merge
            and not queued_behind_speech
            and voice is not None
            and voice.lip_driver is not None
            and hasattr(voice.lip_driver, "pulse_approach_player")
            and (float(dist) >= 2.2 or float(dist) <= 0.0)
        ):
            pulsed_ap = voice.lip_driver.pulse_approach_player()
            if trace is not None and pulsed_ap:
                diag_log.emit("3B.APPROACH_PULSE", f"dist={float(dist):.1f}m slot=000008F6_1.fuz", trace=trace)
        can_stream_voice_live = can_stream_voice_live and not use_scene_merge

        def _on_clause(clause: str) -> None:
            nonlocal voice_dispatched_live, voice_first_clause_s
            clean_c, c_hint = extract_and_strip_stage_cues(clause)
            if not clean_c:
                return
            streamed_clauses.append(clean_c)
            partial_text = " ".join(streamed_clauses)
            if hud:
                hud.show(speaker_name, partial_text)
            if can_stream_voice_live:
                if is_direct_cin_eligible and trace is not None and not getattr(trace, "direct_cue", ""):
                    cin_m = personas.cinematic_dialogue_mode() if hasattr(personas, "cinematic_dialogue_mode") else "cinematic"
                    trace.direct_cue = "expressions" if cin_m == "expressions" else resolve_direct_cinematic_cue(text=clean_c, stage_hint=c_hint)
                voice.speak_clause(clean_c, distance_m=dist, trace=trace)
                voice_dispatched_live = True
                if voice_first_clause_s == 0.0:
                    voice_first_clause_s = time.perf_counter() - t_decide_start
            if stream_cb:
                stream_cb(partial_text)

        # Stream clause-by-clause on live chat & stories; buffer short 1-sentence reactive events
        # (~0.18s) so we can verify 0% 4-gram overlap against `said_lately` before speaking!
        buffer_for_anti_dup = (not is_chat) and (snapshot.get("event") in _ANTI_DUP_BUFFERED_EVENTS)
        use_live_clause_cb = (voice or hud or stream_cb) and not queued_behind_speech and not buffer_for_anti_dup
        if trace is not None:
            diag_log.emit(
                "3.DECIDE_LOCK",
                (
                    f"lock_wait_ms={lock_wait_ms} synth_wait_ms={synth_wait_ms} "
                    f"queued_behind_speech={queued_behind_speech} live_stream={bool(use_live_clause_cb)} "
                    f"same_single_kobold={same_single_kobold} prefer_fuz={use_ingame_fuz} dist={float(dist):.1f}m"
                    + (f" fuz_deny={fuz_deny}" if fuz_deny else "")
                ),
                trace=trace,
            )
        result = decide(
            state,
            snapshot,
            timeout_s=30.0 if is_chat else 20.0,
            on_clause=_on_clause if use_live_clause_cb else None,
            trace=trace,
        )

        say_raw, stage_hint_srv = extract_and_strip_stage_cues((result.decision.get("say") or "").strip())
        if stage_hint_srv and not result.decision.get("_stage_hint"):
            result.decision["_stage_hint"] = stage_hint_srv
        say_raw = re.sub(r"[^\x00-\xFF¡¿«»—–’'\"…]+", "", say_raw).strip()
        say_raw = re.sub(r"\s{2,}", " ", say_raw)
        result.decision["say"] = say_raw

        # Automatic anti-repetition retry if a short reactive event (e.g. second lockpick) overlapped recent speech
        if (
            not is_chat
            and not result.streamed_voice
            and say_raw
            and repeats(say_raw, said_lately)
        ):
            retry_snap = {
                **snapshot,
                "recent_lines": (said_lately + [say_raw])[-10:],
                "_temp_override": min(1.15, float(cfg_cur.get("llm_temperature", 0.70)) + 0.25),
            }
            retry_res = decide(state, retry_snap, timeout_s=18.0, on_clause=None, trace=trace)
            retry_say = re.sub(r"\s{2,}", " ", re.sub(r"[^\x00-\xFF¡¿«»—–’'\"…]+", "", (retry_res.decision.get("say") or "").strip())).strip()
            if retry_say and not repeats(retry_say, said_lately):
                retry_res.decision["say"] = retry_say
                result = retry_res

        p_name = personas.player_name()
        say_text = (result.decision.get("say") or "").strip()
        if not say_text and is_chat:
            if result.error:
                if trace is not None:
                    diag_log.emit(
                        "5B.LLM_ERR",
                        f"model={result.model} err={str(result.error)[:180]}",
                        trace=trace,
                        event="player_chat",
                    )
                print(f"[Bridge] Chat LLM error ({result.model}): {result.error}", flush=True)
                if hud:
                    hud.add_chat_message(
                        "status",
                        "",
                        f"⚠️ Local AI backend error ({result.model}): {str(result.error)[:140]}. "
                        "Make sure KoboldCpp/Ollama is running (if using KoboldCpp v1.125.1 pocket_tts, roll back to v1.124.2 or set tts_backend = kokoro_onnx).",
                    )
            else:
                say_text = (
                    f"Hey, {p_name}! I'm Piper Wright. "
                    "Whether you want to talk about my sister Nat, our current surroundings, or what's really going on in the Commonwealth, I'm all ears!"
                )
                result.decision["say"] = say_text
                result.error = ""
                result.problems = []

        if say_text and queued_behind_speech and voice:
            max_q_wait = 6.0 if ev == "combat_kill" else 25.0
            t_wait_q = time.monotonic()
            while voice.is_speaking(cooldown_s=0.20) and (time.monotonic() - t_wait_q) < max_q_wait:
                time.sleep(0.05)

        if say_text and not is_chat and not voice_dispatched_live:
            stale_post, stale_post_reason = _is_stale_combat_event(ev, rx_mono, snapshot=snapshot)
            if stale_post:
                if trace is not None:
                    diag_log.emit("DROP_STALE", f"stage=post_llm_wait reason={stale_post_reason} dropped_say={say_text!r}", trace=trace)
                return Result(dict(FALLBACK_ACTION), result.model, result.latency_s)

        if say_text:
            said_lately.append(say_text)
            del said_lately[:-12]
            last_comment_at = time.monotonic()
            if ev in BARK_EVENT_COOLDOWNS:
                _last_bark_event_at[ev] = last_comment_at
            if is_chat and snapshot.get("player_text"):
                chat_history.append({"speaker": f"{p_name} (Vault 111)", "text": snapshot["player_text"]})
                chat_history.append({"speaker": "Piper Wright", "text": say_text})
                del chat_history[:-12]

        if not result.error and not result.problems:
            with memory._lock:
                st = apply_decision(load_state(), result.decision)
                save_state(st)
            if say_text and ev in memory._REFLECTION_HIGH_SIGNAL_EVENTS:
                if ev != "player_chat" or memory.is_substantive_chat(snapshot.get("player_text", "")):
                    global _unreflected_turns
                    _unreflected_turns += 1
            if say_text:
                if hud:
                    hud.show(speaker_name, say_text)
                    if is_chat:
                        hud.add_chat_message(
                            "status",
                            "",
                            "● Ready — Type your next message to Piper and press ENTER (or ESC/F8 to return to Fallout 4).",
                        )
                if voice and (not voice_dispatched_live or queued_behind_speech):
                    if is_direct_cin_eligible and trace is not None and not getattr(trace, "direct_cue", ""):
                        cin_m = personas.cinematic_dialogue_mode() if hasattr(personas, "cinematic_dialogue_mode") else "cinematic"
                        trace.direct_cue = (
                            "expressions"
                            if cin_m == "expressions"
                            else resolve_direct_cinematic_cue(
                                mood=str(result.decision.get("mood") or ""),
                                gesture=str(result.decision.get("gesture") or ""),
                                text=say_text,
                                stage_hint=str(result.decision.get("_stage_hint") or ""),
                            )
                        )
                    voice.speak(say_text, distance_m=dist, trace=trace)

        clean_log_snap = {k: v for k, v in snapshot.items() if not str(k).startswith("_")}
        log_turn(
            {
                "at": datetime.now(timezone.utc).isoformat(),
                "model": result.model,
                "snapshot": clean_log_snap,
                "decision": result.decision,
                "latency_s": round(result.latency_s, 3),
                "ttfa_s": result.ttfa_s,
                "tokens_per_s": result.tokens_per_s,
                "error": result.error,
                "problems": result.problems,
            }
        )
        return result


def handle_player_chat(
    player_text: str,
    hud: SubtitleHUD | None = None,
    voice: LocalVoice | None = None,
    stream_cb: Callable[[str], None] | None = None,
) -> Result:
    global _unconnected_chat_warned
    player_text = (player_text or "").strip()
    if not player_text:
        return Result(dict(FALLBACK_ACTION), personas.current()["ollama_model"], 0.0)
    _abort_background_reflection_if_running(personas.current())
    if voice is not None:
        voice._interrupted_until = 0.0
        voice._interrupt_event.clear()

    override_loc = prompt.extract_player_location_override(player_text)
    if override_loc:
        last_live_snapshot["_player_location_override"] = override_loc
        last_live_snapshot["_override_loc_fid"] = last_live_snapshot.get("loc_fid")
        last_live_snapshot["_override_cell_fid"] = last_live_snapshot.get("cell_fid")
        print(f"[Telemetry] Player location context updated from chat -> '{override_loc}'", flush=True)

    if not last_live_snapshot.get("_telemetry_live") and not _unconnected_chat_warned:
        _unconnected_chat_warned = True
        print(
            "[Telemetry] Note: No live snapshot received from PiperCompanionAI.esp yet. "
            "Make sure Fallout 4 is loaded into a save and PiperCompanionAI.esp (+ PiperCompanionAI - Main.ba2 + Scripts\\) is enabled in Fallout 4\\Data or your Mod Manager.",
            flush=True,
        )

    p_name = personas.player_name()
    chat_rx_mono = time.monotonic()
    chat_trace = diag_log.new_trace("player_chat", ev_src="chat_hud", t0_mono=chat_rx_mono)
    diag_log.emit("1.CHAT_RX", f"player={p_name!r} text={player_text!r}", trace=chat_trace)
    chat_snap = {
        **last_live_snapshot,
        "event": "player_chat",
        "player_text": player_text,
        "recent_events": [f'{p_name} says to you: "{player_text}"'],
        "_rx_mono": chat_rx_mono,
        "_trace": chat_trace,
    }
    res = process_snapshot(chat_snap, hud=hud, voice=voice, stream_cb=stream_cb)
    if res.decision.get("say"):
        print(
            f"\n[CHAT | TTFA {res.ttfa_s:.2f}s | Total {res.latency_s:.2f}s | {res.tokens_per_s} tok/s]\n"
            f"  {p_name} : \"{player_text}\"\n"
            f"  Piper: \"{res.decision['say']}\"",
            flush=True,
        )
    return res


class BridgeHandler(BaseHTTPRequestHandler):
    hud: SubtitleHUD = None
    voice: LocalVoice = None

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

        if self.path == "/open_chat":
            if self.hud:
                self.hud.open_chat()
            payload = json.dumps({"ok": True, "hud_active": bool(self.hud), "companion": "piper"}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path == "/clear_memory":
            info = memory.clear_episodic_memory(preserve_progression=True)
            _clear_live_memory_state(self.hud)
            payload = json.dumps({"ok": True, **info}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path == "/factory_reset":
            info = memory.factory_reset_all()
            _factory_reset_live_state(self.hud)
            payload = json.dumps({"ok": True, **info}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path == "/reflect_now":
            res_ref = _maybe_trigger_background_reflection(reason="manual_studio", voice=self.voice, force=True, sync_wait=True)
            safe_out = {k: v for k, v in res_ref.items() if k != "state"}
            payload = json.dumps(safe_out, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path == "/chat_stream":
            text = body.get("text", "")
            if self.hud:
                self.hud.add_chat_message("player", f"{personas.player_name()} (Vault 111)", text)
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.end_headers()

            def _send_partial(partial_say: str) -> None:
                try:
                    line = json.dumps({"type": "partial", "say": partial_say}, ensure_ascii=False) + "\n"
                    self.wfile.write(line.encode("utf-8"))
                    self.wfile.flush()
                except Exception:
                    pass

            res = handle_player_chat(text, hud=self.hud, voice=self.voice, stream_cb=_send_partial)
            try:
                done_line = (
                    json.dumps(
                        {"type": "done", "decision": res.decision, "ttfa_s": res.ttfa_s, "latency_s": res.latency_s},
                        ensure_ascii=False,
                    )
                    + "\n"
                )
                self.wfile.write(done_line.encode("utf-8"))
                self.wfile.flush()
            except Exception:
                pass
            return

        if self.path == "/chat":
            text = body.get("text", "")
            if self.hud:
                self.hud.add_chat_message("player", f"{personas.player_name()} (Vault 111)", text)
            res = handle_player_chat(text, hud=self.hud, voice=self.voice)
        elif self.path == "/decide":
            snapshot = body.get("snapshot", body)
            res = process_snapshot(snapshot, hud=self.hud, voice=self.voice)
        else:
            self.send_error(404)
            return
        payload = json.dumps(res.decision, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def _parse_snap_line(line: str, marker: str) -> dict | None:
    try:
        json_part = line.split(marker, 1)[1].strip()
        json_part = re.sub(r":\s*True\b", ":true", json_part)
        json_part = re.sub(r":\s*False\b", ":false", json_part)
        json_part = re.sub(r":\s*None\b", ":null", json_part)
        return json.loads(json_part)
    except Exception:
        return None


def _snap_priority(snap: dict) -> int:
    ev = snap.get("event", "heartbeat")
    if ev == "telemetry_sync":
        return 0
    if ev in ("hotkey", "open_chat"):
        return 4
    if ev in (
        "combat_start",
        "combat_kill",
        "combat_taunt",
        "combat_end",
        "recruited",
        "dismissed",
        "summoned",
        "companion_hurt",
        "player_hurt",
        "affinity_love",
        "affinity_max_perk",
        "affinity_like",
        "affinity_dislike",
        "affinity_hate",
        "quest_completed",
    ):
        return 3
    if ev != "heartbeat":
        return 2
    return 1


def _preload_latest_snapshot_from_logs(max_age_s: float = 2700.0, voice: LocalVoice | None = None) -> bool:
    """Silently loads the freshest [PIPER_SNAPSHOT] from existing Papyrus logs on startup without speaking."""
    global last_live_snapshot, _telemetry_connected_logged, _last_logged_telemetry_loc
    marker = "[PIPER_SNAPSHOT]"
    candidates: list[tuple[float, Path]] = []
    now = time.time()
    for log_path in FO4_USER_LOGS:
        try:
            if log_path.is_file():
                st = log_path.stat()
                if st.st_size > 0 and (now - st.st_mtime) <= max_age_s:
                    candidates.append((st.st_mtime, log_path))
        except OSError:
            continue
    if not candidates:
        return False
    candidates.sort(key=lambda item: item[0], reverse=True)
    for mtime, log_path in candidates:
        try:
            with log_path.open("rb") as f:
                f.seek(0, 2)
                sz = f.tell()
                f.seek(max(0, sz - 131072))
                tail = f.read().decode("utf-8", errors="replace")
            snap_lines = [ln for ln in tail.splitlines() if marker in ln]
            if not snap_lines:
                continue
            parsed = _parse_snap_line(snap_lines[-1], marker)
            if not parsed:
                continue
            enriched = enrich_papyrus_snapshot(parsed)
            enriched["_telemetry_live"] = True
            _sync_progression_from_snapshot(enriched)
            last_live_snapshot = dict(enriched)
            age_s = max(0.0, time.time() - mtime)
            if voice is not None and voice.lip_driver is not None and age_s <= 90.0:
                voice.lip_driver.notify_ingame_snapshot(enriched, age_s=age_s)
            loc_now = (enriched.get("world") or {}).get("location") or enriched.get("location_name") or "Commonwealth"
            wthr_now = (enriched.get("world") or {}).get("weather") or enriched.get("weather") or "Clear Sky"
            _telemetry_connected_logged = True
            _last_logged_telemetry_loc = loc_now
            print(f"[Telemetry] Loaded live Fallout 4 snapshot from log -> Location: '{loc_now}' | Weather: '{wthr_now}'", flush=True)
            return True
        except Exception:
            continue
    return False


def _merge_pending_snapshot(pending: list[dict], snap_item: dict, max_items: int = 3) -> list[dict]:
    """Queues a reactive/heartbeat snapshot by priority, purging stale heartbeats and superseded combat lines."""
    ev_name = snap_item.get("event", "heartbeat")
    out: list[dict] = []
    for s in pending:
        s_ev = s.get("event", "heartbeat")
        drop_reason = ""
        if s_ev == ev_name:
            drop_reason = f"replaced_by_newer_{ev_name}"
        elif ev_name != "heartbeat" and s_ev == "heartbeat":
            drop_reason = f"preempted_by_{ev_name}"
        elif ev_name == "combat_end" and s_ev in ("combat_start", "combat_taunt"):
            drop_reason = "superseded_by_combat_end"
        elif ev_name == "combat_kill" and s_ev == "combat_taunt":
            drop_reason = "superseded_by_combat_kill"
        if drop_reason:
            tr = s.get("_trace")
            if tr is not None:
                diag_log.emit("DROP_SUPERSEDED", f"reason={drop_reason}", trace=tr)
            continue
        out.append(s)
    out.append(snap_item)
    out.sort(key=_snap_priority, reverse=True)
    if len(out) > max_items:
        for dropped in out[max_items:]:
            tr = dropped.get("_trace")
            if tr is not None:
                diag_log.emit("DROP_SUPERSEDED", "reason=queue_overflow", trace=tr)
    return out[:max_items]


def watch_papyrus_log(hud: SubtitleHUD, voice: LocalVoice) -> None:
    marker = "[PIPER_SNAPSHOT]"
    last_sizes: dict[Path, int] = {
        log_path: (log_path.stat().st_size if log_path.exists() else 0)
        for log_path in FO4_USER_LOGS
    }
    print(
        "[Watcher] Watching Fallout 4 & Fallout 4 VR Papyrus logs for Piper Wright:\n  - "
        + "\n  - ".join(str(p) for p in FO4_USER_LOGS[:2]),
        flush=True,
    )
    _preload_latest_snapshot_from_logs(voice=voice)

    dispatch_lock = threading.Lock()
    dispatch_cv = threading.Condition(dispatch_lock)
    pending_snaps: list[dict] = []

    def _enqueue_snapshot(snap_item: dict) -> None:
        with dispatch_cv:
            pending_snaps[:] = _merge_pending_snapshot(pending_snaps, snap_item, max_items=3)
            dispatch_cv.notify()

    def _schedule_quest_completed_reaction(q_entry: dict) -> None:
        q_key_s = str(q_entry.get("quest_key") or q_entry.get("title") or "").strip()
        now_q = time.monotonic()
        if not q_key_s or (now_q - float(_spoken_completed_quest_keys.get(q_key_s, -9999.0))) < 120.0:
            return
        _spoken_completed_quest_keys[q_key_s] = now_q

        def _delayed_emit() -> None:
            time.sleep(3.5)
            deadline = time.monotonic() + 20.0
            while time.monotonic() < deadline:
                base_snap = dict(last_live_snapshot)
                pl_c = bool(
                    (base_snap.get("player") or {}).get("in_combat")
                    or (base_snap.get("companion") or {}).get("in_combat")
                )
                busy = (
                    bool(_menu_state.get("in_menu"))
                    or bool(hud and hud.chat_open)
                    or bool(voice and (voice.is_speaking(cooldown_s=0.5) or getattr(voice, "_currently_synthesizing", False)))
                    or bool(base_snap.get("vanilla_busy"))
                    or pl_c
                )
                if not busy:
                    break
                time.sleep(0.5)
            base_snap = dict(last_live_snapshot)
            base_snap.pop("_trace", None)
            base_snap.pop("_fo4_log_ts", None)
            q_title_s = str(q_entry.get("title") or "Mission").strip()
            q_out_s = str(q_entry.get("outcome") or "").strip()
            ev_txt = f"Completed quest '{q_title_s}': {q_out_s}" if q_out_s else f"Completed quest '{q_title_s}'."
            q_snap = {
                **base_snap,
                "event": "quest_completed",
                "ev_src": "quest_completed",
                "completed_quest_title": q_title_s,
                "completed_quest_outcome": q_out_s,
                "completed_quest_category": str(q_entry.get("category") or "").strip(),
                "recent_events": [ev_txt],
                "_rx_mono": time.monotonic(),
            }
            _enqueue_snapshot(q_snap)

        threading.Thread(target=_delayed_emit, daemon=True).start()

    def _dispatch_worker() -> None:
        while True:
            with dispatch_cv:
                while not pending_snaps:
                    dispatch_cv.wait()
                snap_item = pending_snaps.pop(0)
            try:
                res = process_snapshot(snap_item, hud=hud, voice=voice)
                if res.decision.get("say"):
                    print(
                        f"\n[TTFA {res.ttfa_s:.2f}s | Total {res.latency_s:.2f}s | {res.tokens_per_s} tok/s | {res.decision['mood']}] "
                        f"Piper: \"{res.decision['say']}\"",
                        flush=True,
                    )
            except Exception as e:
                print(f"[Dispatcher] Error processing '{snap_item.get('event')}': {e}", flush=True)

    threading.Thread(target=_dispatch_worker, daemon=True).start()

    while True:
        time.sleep(0.02)
        for log_path in FO4_USER_LOGS:
            if not log_path.exists():
                continue
            size = log_path.stat().st_size
            last_size = last_sizes.get(log_path, 0)
            if size < last_size:
                last_size = 0
            if size == last_size:
                continue
            try:
                with log_path.open("r", encoding="utf-8", errors="replace") as f:
                    f.seek(last_size)
                    new_text = f.read()
                    last_sizes[log_path] = f.tell()
                raw_lines = new_text.splitlines()
                diag_marker = "[PIPER_DIAG]"
                menu_marker = "[PIPER_MENU]"
                qdone_marker = "[PIPER_QUEST_COMPLETED]"
                for line in raw_lines:
                    if diag_marker in line:
                        d_parsed = _parse_snap_line(line, diag_marker)
                        if d_parsed is not None:
                            diag_log.log_papyrus_diag(d_parsed, fo4_log_ts=_extract_fo4_log_ts(line))
                    elif qdone_marker in line:
                        q_parsed = _parse_snap_line(line, qdone_marker)
                        if q_parsed is not None:
                            q_rec = _handle_completed_quest_marker(q_parsed)
                            if q_rec is not None and not bool(q_parsed.get("baseline", False)):
                                _schedule_quest_completed_reaction(q_rec)
                    elif menu_marker in line:
                        m_parsed = _parse_snap_line(line, menu_marker)
                        if m_parsed is not None:
                            _handle_menu_marker(m_parsed, voice=voice)
                snap_lines = [line for line in raw_lines if marker in line]
                if snap_lines:
                    parsed: list[dict] = []
                    for l in snap_lines:
                        s = _parse_snap_line(l, marker)
                        if s is None:
                            continue
                        rx_now = time.monotonic()
                        fo4_ts = _extract_fo4_log_ts(l)
                        s["_rx_mono"] = rx_now
                        s["_fo4_log_ts"] = fo4_ts
                        ev_s = s.get("event", "heartbeat")
                        pl_c = bool((s.get("player") or {}).get("in_combat") or (s.get("companion") or {}).get("in_combat"))
                        if ev_s == "telemetry_sync":
                            diag_log.emit(
                                "0.TELEMETRY_SYNC",
                                f"in_combat={pl_c} in_menu={s.get('in_menu')} loc_fid={s.get('loc_fid')} papyrus_ms={s.get('papyrus_ms', '?')} loop_ms={s.get('loop_ms', '?')} vdrv={s.get('vdrv', '?')} fo4_ts='{fo4_ts}'",
                                event="telemetry_sync",
                            )
                        else:
                            tr = diag_log.new_trace(
                                ev_s,
                                ev_src=str(s.get("ev_src") or ev_s),
                                t0_mono=rx_now,
                                papyrus_ms=s.get("papyrus_ms"),
                                fo4_log_ts=fo4_ts,
                            )
                            s["_trace"] = tr
                            diag_log.emit(
                                "1.PAPYRUS_RX",
                                (
                                    f"src={tr.ev_src} papyrus_ms={s.get('papyrus_ms', '?')} fo4_ts='{fo4_ts}' "
                                    f"piper_talking={s.get('piper_talking')} vanilla_busy={s.get('vanilla_busy')} "
                                    f"in_combat={pl_c} in_menu={s.get('in_menu')} ev_rt={s.get('ev_rt')} emit_rt={s.get('emit_rt')}"
                                ),
                                trace=tr,
                            )
                        parsed.append(s)
                    if not parsed:
                        continue
                    non_hb = [s for s in parsed if s.get("event", "heartbeat") not in ("heartbeat", "telemetry_sync")]
                    inline_syncs = [s for s in parsed if s.get("event", "heartbeat") == "telemetry_sync"]
                    if inline_syncs and (not non_hb or parsed[-1].get("event", "heartbeat") == "telemetry_sync"):
                        process_snapshot(inline_syncs[-1], hud=hud, voice=voice)
                    if non_hb:
                        by_ev: dict[str, dict] = {}
                        for s in non_hb:
                            ev_k = s.get("event", "heartbeat")
                            prev_s = by_ev.get(ev_k)
                            if prev_s is not None and prev_s.get("_trace") is not None:
                                diag_log.emit("DROP_SUPERSEDED", f"reason=batch_dup_{ev_k}", trace=prev_s["_trace"])
                            by_ev[ev_k] = s
                        batch_snaps = sorted(by_ev.values(), key=_snap_priority, reverse=True)
                        for dropped in batch_snaps[3:]:
                            if dropped.get("_trace") is not None:
                                diag_log.emit("DROP_SUPERSEDED", "reason=batch_cap_3", trace=dropped["_trace"])
                        for snap_item in batch_snaps[:3]:
                            ev_name = snap_item.get("event", "heartbeat")
                            if ev_name in ("open_chat", "hotkey"):
                                process_snapshot(snap_item, hud=hud, voice=voice)
                            else:
                                _enqueue_snapshot(snap_item)
                    elif parsed[-1].get("event", "heartbeat") == "heartbeat":
                        _enqueue_snapshot(parsed[-1])
            except Exception as e:
                print(f"[Watcher] Log parse error ({log_path.name}): {e}", flush=True)


def run_server() -> None:
    cfg = personas.current()
    companion_dir = getattr(personas, "COMPANIONS_DIR", getattr(personas, "COMPANION_DIR", HERE / "companions"))
    ini_file = companion_dir / "piper" / "companion.ini"
    custom_ini = companion_dir / "piper" / "companion_custom.ini"
    model_banner = (
        f"KoboldCpp ({get_kobold_model_name(cfg.get('koboldcpp_url', 'http://127.0.0.1:5001'))})"
        if will_use_kobold_llm(cfg)
        else cfg["ollama_model"]
    )
    print(
        f"=== Local AI Bridge: {cfg['full_name']} | Model: {model_banner} (Live Chat + Progressive Story & Voice) ===",
        flush=True,
    )
    print(
        f"[Config] Loaded {ini_file} (+ {custom_ini.name}) | "
        f"player_name='{cfg['player_name']}' | subtitles_enabled={cfg['subtitles_enabled']} | "
        f"llm_backend='{cfg['llm_backend']}' | tts_backend='{cfg['tts_backend']}' | "
        f"verbose_logging={cfg['verbose_logging']}",
        flush=True,
    )
    if cfg.get("verbose_logging"):
        diag_log.emit(
            "CONFIG",
            f"Verbose diagnostic logging active -> {diag_log.get_log_path()}",
            force=True,
        )
    forms_db = build_or_load_forms_db()
    print(f"[Resolver] Loaded {len(forms_db)} Fallout 4 FormID names.", flush=True)
    rag_db = get_lore_rag()
    print(f"[LoreRAG] Persistent SQLite RAG ready ({len(rag_db._docs)} lore packs active).", flush=True)
    voice = LocalVoice()
    hud = SubtitleHUD(
        enabled=True,
        on_player_chat=lambda msg: handle_player_chat(msg, hud=hud, voice=voice),
    )
    memory.register_live_reset_hooks(
        on_clear_memory=lambda: _clear_live_memory_state(hud),
        on_factory_reset=lambda: _factory_reset_live_state(hud),
    )
    VoiceInputController(
        hud=hud,
        voice=voice,
        on_transcribed=lambda msg: handle_player_chat(msg, hud=hud, voice=voice),
    )
    BridgeHandler.hud = hud
    BridgeHandler.voice = voice

    try:
        if cfg.get("llm_backend") != "koboldcpp":
            ensure_ollama_running()
        w_res = decide(load_state(), {"event": "summoned", "recent_events": ["Warmup."]}, timeout_s=25.0)
        if w_res.error:
            print(f"[Warmup] Warning: {w_res.model} warmup error: {w_res.error}", flush=True)
        else:
            print(
                f"[Warmup] Model {w_res.model} ready: "
                f"{w_res.latency_s:.2f}s ({w_res.tokens_per_s} tok/s).",
                flush=True,
            )
    except Exception as e:
        print(f"[Warmup] Note: {e}", flush=True)

    if voice and voice.use_kobold_tts:
        threading.Thread(target=voice.prewarm_kobold_tts_after_llm, daemon=True).start()

    threading.Thread(target=watch_papyrus_log, args=(hud, voice), daemon=True).start()
    server = None
    bound_port = PORT
    for candidate_port in (PORT, 7778, 7779):
        try:
            server = ThreadingHTTPServer((HOST, candidate_port), BridgeHandler)
            bound_port = candidate_port
            break
        except OSError:
            continue
    if server is None:
        print(
            f"[Bridge] Port {PORT} is already held by another active Piper bridge instance; keeping watcher & HUD active.",
            flush=True,
        )
        while True:
            time.sleep(3600)
    print(f"[HTTP] Listening on http://{HOST}:{bound_port} (/decide + /chat + /chat_stream + /open_chat + /reflect_now + /clear_memory + /factory_reset)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[Bridge] Shutting down.")
        server.server_close()


if __name__ == "__main__":
    run_server()
