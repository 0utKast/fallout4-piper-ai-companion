"""Persistent Local RAG Engine for Piper Wright (SQLite + Conversational Coreference).

- Automatically indexes all modular JSON knowledge packs in `bridge/lore_kb/*.json`
  into a persistent SQLite database (`bridge/state/lore_index.sqlite`).
- Supports multi-turn follow-up queries (`prev_query`) so if the player asks about Piper's father
  or Nat in turn 1 and asks a follow-up in turn 2, the RAG engine preserves conversational context.
- Provides update-safe synchronization (`%USERPROFILE%\\.piper_ai_bridge\\lore_sync_state_en.json`)
  with deletion tombstones (`deleted_card_ids`) and per-card overrides so mod upgrades preserve
  user-added cards, user-edited generic cards, and user-deleted generic cards.
- Includes `reset_lore_and_persona_to_factory_defaults()` so users can safely restore canonical
  Lore Cards and `persona.md` after experimenting with custom edits.
"""

import hashlib
import json
import re
import sqlite3
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
KB_DIR = HERE / "lore_kb"
DB_PATH = HERE / "state" / "lore_index.sqlite"
USER_PROFILE_DIR = Path.home() / ".piper_ai_bridge"
CUSTOM_LORE_LOCAL = KB_DIR / "custom_lore.json"
CUSTOM_LORE_GLOBAL = USER_PROFILE_DIR / "custom_lore_en.json"
MAIN_KB_LOCAL = KB_DIR / "piper_personal_and_history.json"
MAIN_KB_DEFAULT = HERE / "companions" / "piper" / "piper_personal_and_history_default.json"
MAIN_KB_CUSTOM_GLOBAL = USER_PROFILE_DIR / "piper_personal_and_history_custom_en.json"
UNIVERSE_KB_LOCAL = KB_DIR / "fallout_universe_lore.json"
UNIVERSE_KB_DEFAULT = HERE / "companions" / "piper" / "fallout_universe_lore_default.json"
LORE_MARKER_FILE = HERE / "companions" / "piper" / "lore_package_marker.txt"
LORE_SYNC_STATE_GLOBAL = USER_PROFILE_DIR / "lore_sync_state_en.json"
PERSONA_LOCAL = HERE / "companions" / "piper" / "persona.md"
PERSONA_DEFAULT = HERE / "companions" / "piper" / "persona_default.md"
PERSONA_CUSTOM_LOCAL = HERE / "companions" / "piper" / "persona_custom.md"
PERSONA_CUSTOM_GLOBAL = USER_PROFILE_DIR / "persona_custom_en.md"

_PRE_SS2_LEGACY_CUTOFF_TS = 1794355200.0  # 2026-11-11 00:00:00 UTC (v2.0.0 SS2 launch)
_SS2_ADDED_IDS = frozenset({"piper_companion_jake_ss2", "piper_ss2_quests_and_hq"})
_REPORTER_ONLY_FACTORY_IDS = frozenset({
    "piper_identity_and_blue",
    "piper_founding_publick_occurrences",
    "piper_mcdonough_synthetic_truth",
})
_REPORTER_QUERY_WORDS = (
    "publick",
    "newspaper",
    "paper",
    "reporter",
    "journalist",
    "journalism",
    "mcdonough",
    "mayor",
    "press",
    "printing",
    "synthetic truth",
    "periodico",
    "periodista",
    "reportera",
    "alcalde",
    "imprenta",
    "prensa",
)
_LAST_PERSONA_SIG: tuple | None = None
_LAST_PERSONA_TEXT: str = ""


def _detect_player_name() -> str:
    try:
        import personas

        return (personas.player_name() or "Blue").strip() or "Blue"
    except Exception:
        return "Blue"


def _read_json_cards_safe(path: Path) -> tuple[list[dict], bool]:
    if not path.is_file():
        return [], False
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(raw, list):
            return [], False
        cards = [dict(c) for c in raw if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()]
        return cards, True
    except Exception:
        return [], False


def _legacy_file_matches_lang(cards: list[dict], expected_lang: str) -> bool:
    if not cards:
        return True
    blob = " ".join(
        f"{c.get('title', '')} {c.get('content', '')}" for c in cards[:8] if isinstance(c, dict)
    ).lower()
    es_hits = sum(1 for m in ("refugio 111", "la commonwealth", "hermanita", "saqueadores", "gran muro verde") if m in blob)
    en_hits = sum(1 for m in ("vault 111", "the commonwealth", "younger sister", "raiders", "great green wall") if m in blob)
    if expected_lang == "en":
        return es_hits <= en_hits
    return en_hits <= es_hits


def load_factory_personal_cards() -> list[dict]:
    cards, ok = _read_json_cards_safe(MAIN_KB_DEFAULT)
    if ok:
        return cards
    cards, _ = _read_json_cards_safe(MAIN_KB_LOCAL)
    return cards


def load_factory_universe_cards() -> list[dict]:
    cards, ok = _read_json_cards_safe(UNIVERSE_KB_DEFAULT)
    if not ok:
        cards, _ = _read_json_cards_safe(UNIVERSE_KB_LOCAL)
    for c in cards:
        if not c.get("category"):
            c["category"] = "world_lore"
    return cards


def get_factory_cards_by_id() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for c in load_factory_personal_cards() + load_factory_universe_cards():
        out[c["id"]] = c
    return out


def _normalize_card_fields(card: dict, default_category: str = "world_lore") -> dict:
    kw_en = card.get("keywords_en") or card.get("keywords") or []
    kw_es = card.get("keywords_es") or card.get("keywords") or []
    return {
        "title": str(card.get("title") or "").strip(),
        "content": str(card.get("content") or card.get("summary") or "").strip(),
        "keywords_en": [str(k).strip().lower() for k in kw_en if str(k).strip()],
        "keywords_es": [str(k).strip().lower() for k in kw_es if str(k).strip()],
        "category": str(card.get("category") or default_category).strip(),
    }


def _is_card_modified_vs_factory(card: dict, factory_card: dict, player_name_str: str = "") -> bool:
    default_cat = str(factory_card.get("category") or "world_lore").strip()
    card_norm = _normalize_card_fields(card, default_category=default_cat)
    fact_norm = _normalize_card_fields(factory_card, default_category=default_cat)
    if card_norm == fact_norm:
        return False
    p_clean = (player_name_str or "").strip()
    if p_clean and p_clean.lower() not in ("blue", "azul"):
        sub_fact = dict(factory_card)
        for k in ("title", "content"):
            if isinstance(sub_fact.get(k), str):
                sub_fact[k] = re.sub(r"\bBlue\b", p_clean, sub_fact[k])
        if card_norm == _normalize_card_fields(sub_fact, default_category=default_cat):
            return False
    return True


def _write_text_if_changed(path: Path, payload: str) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_text(encoding="utf-8") != payload:
            path.write_text(payload, encoding="utf-8")
    except OSError:
        pass


def _bootstrap_lore_sync_state(
    is_fresh_zip_extract: bool,
    factory_by_id: dict[str, dict],
    personal_factory_ids: set[str],
    universe_factory_ids: set[str],
    player_name_str: str,
) -> dict:
    deleted_ids: list[str] = []
    deleted_set: set[str] = set()
    overrides: dict[str, dict] = {}
    card_order: list[str] = []

    def _add_deleted(cid: str) -> None:
        if cid not in deleted_set:
            deleted_set.add(cid)
            deleted_ids.append(cid)

    main_global_path: Path | None = None
    if MAIN_KB_CUSTOM_GLOBAL.is_file():
        main_global_path = MAIN_KB_CUSTOM_GLOBAL
    else:
        leg_main = USER_PROFILE_DIR / "piper_personal_and_history_custom.json"
        leg_cards, leg_ok = _read_json_cards_safe(leg_main)
        if leg_ok and _legacy_file_matches_lang(leg_cards, "en"):
            main_global_path = leg_main

    if main_global_path is not None:
        mg_cards, mg_ok = _read_json_cards_safe(main_global_path)
        if mg_ok and mg_cards:
            mg_ids = {c["id"] for c in mg_cards}
            try:
                mg_mtime = main_global_path.stat().st_mtime
            except OSError:
                mg_mtime = 0.0
            is_pre_ss2 = mg_mtime < _PRE_SS2_LEGACY_CUTOFF_TS and len(mg_cards) <= 18
            for cid in personal_factory_ids:
                if cid not in mg_ids:
                    if is_pre_ss2 and cid in _SS2_ADDED_IDS:
                        continue
                    _add_deleted(cid)
            for c in mg_cards:
                cid = c["id"]
                if cid in deleted_set:
                    continue
                card_order.append(cid)
                if cid not in factory_by_id or _is_card_modified_vs_factory(c, factory_by_id[cid], player_name_str):
                    overrides[cid] = c

    custom_candidates: list[tuple[float, Path]] = []
    if CUSTOM_LORE_GLOBAL.is_file():
        custom_candidates.append((CUSTOM_LORE_GLOBAL.stat().st_mtime, CUSTOM_LORE_GLOBAL))
    else:
        leg_cust = USER_PROFILE_DIR / "custom_lore.json"
        leg_c_cards, leg_c_ok = _read_json_cards_safe(leg_cust)
        if leg_c_ok and _legacy_file_matches_lang(leg_c_cards, "en"):
            custom_candidates.append((leg_cust.stat().st_mtime, leg_cust))
    if CUSTOM_LORE_LOCAL.is_file():
        custom_candidates.append((CUSTOM_LORE_LOCAL.stat().st_mtime, CUSTOM_LORE_LOCAL))

    custom_candidates.sort(key=lambda x: x[0])
    for _mtime, cpath in custom_candidates:
        c_cards, c_ok = _read_json_cards_safe(cpath)
        if not c_ok:
            continue
        for c in c_cards:
            cid = c["id"]
            if cid in deleted_set:
                continue
            if cid not in factory_by_id or _is_card_modified_vs_factory(c, factory_by_id[cid], player_name_str):
                overrides[cid] = c

    if not is_fresh_zip_extract:
        main_local_cards, main_local_ok = _read_json_cards_safe(MAIN_KB_LOCAL)
        if main_local_ok:
            ml_ids = {c["id"] for c in main_local_cards}
            for cid in personal_factory_ids:
                if cid not in ml_ids:
                    _add_deleted(cid)
                    overrides.pop(cid, None)
            for c in main_local_cards:
                cid = c["id"]
                if cid in deleted_set and cid in factory_by_id:
                    deleted_set.discard(cid)
                    if cid in deleted_ids:
                        deleted_ids.remove(cid)
                if cid not in factory_by_id or _is_card_modified_vs_factory(c, factory_by_id[cid], player_name_str):
                    overrides.setdefault(cid, c)

        univ_local_cards, univ_local_ok = _read_json_cards_safe(UNIVERSE_KB_LOCAL)
        if univ_local_ok:
            ul_ids = {c["id"] for c in univ_local_cards}
            for cid in universe_factory_ids:
                if cid not in ul_ids:
                    _add_deleted(cid)
                    overrides.pop(cid, None)
            for c in univ_local_cards:
                cid = c["id"]
                if cid in deleted_set and cid in factory_by_id:
                    deleted_set.discard(cid)
                    if cid in deleted_ids:
                        deleted_ids.remove(cid)
                if cid not in factory_by_id or _is_card_modified_vs_factory(c, factory_by_id[cid], player_name_str):
                    overrides.setdefault(cid, c)

    return {
        "version": 1,
        "known_factory_ids": list(factory_by_id.keys()),
        "active_ids": [],
        "deleted_card_ids": deleted_ids,
        "card_order": card_order,
        "overrides": overrides,
    }


def _materialize_and_persist(
    state: dict,
    personal_factory: list[dict],
    universe_factory: list[dict],
    factory_by_id: dict[str, dict],
) -> tuple[list[dict], list[dict]]:
    personal_ids = {c["id"] for c in personal_factory}
    universe_ids = {c["id"] for c in universe_factory}
    deleted_set = set(state.get("deleted_card_ids") or [])
    raw_overrides = state.get("overrides") or {}
    active_overrides: dict[str, dict] = {
        cid: dict(card)
        for cid, card in raw_overrides.items()
        if isinstance(card, dict) and cid and cid not in deleted_set
    }
    card_order = [cid for cid in (state.get("card_order") or []) if isinstance(cid, str) and cid]

    main_cards: list[dict] = []
    seen_main: set[str] = set()
    for cid in card_order:
        if cid in deleted_set or cid in universe_ids or cid in seen_main:
            continue
        if cid in active_overrides:
            main_cards.append(dict(active_overrides[cid]))
            seen_main.add(cid)
        elif cid in personal_ids:
            main_cards.append(dict(factory_by_id[cid]))
            seen_main.add(cid)

    for fc in personal_factory:
        cid = fc["id"]
        if cid in deleted_set or cid in seen_main:
            continue
        main_cards.append(dict(active_overrides[cid]) if cid in active_overrides else dict(fc))
        seen_main.add(cid)

    for cid, ov in active_overrides.items():
        if cid in deleted_set or cid in universe_ids or cid in seen_main:
            continue
        main_cards.append(dict(ov))
        seen_main.add(cid)

    universe_cards: list[dict] = []
    seen_univ: set[str] = set()
    for cid in card_order:
        if cid in deleted_set or cid not in universe_ids or cid in seen_univ:
            continue
        universe_cards.append(dict(active_overrides[cid]) if cid in active_overrides else dict(factory_by_id[cid]))
        seen_univ.add(cid)

    for uc in universe_factory:
        cid = uc["id"]
        if cid in deleted_set or cid in seen_univ:
            continue
        universe_cards.append(dict(active_overrides[cid]) if cid in active_overrides else dict(uc))
        seen_univ.add(cid)

    main_payload = json.dumps(main_cards, indent=2, ensure_ascii=False) + "\n"
    univ_payload = json.dumps(universe_cards, indent=2, ensure_ascii=False) + "\n"
    custom_list = list(active_overrides.values())
    custom_payload = json.dumps(custom_list, indent=2, ensure_ascii=False) + "\n"

    _write_text_if_changed(MAIN_KB_LOCAL, main_payload)
    _write_text_if_changed(MAIN_KB_CUSTOM_GLOBAL, main_payload)
    _write_text_if_changed(UNIVERSE_KB_LOCAL, univ_payload)
    if custom_list or CUSTOM_LORE_LOCAL.is_file():
        _write_text_if_changed(CUSTOM_LORE_LOCAL, custom_payload)
    if custom_list or CUSTOM_LORE_GLOBAL.is_file():
        _write_text_if_changed(CUSTOM_LORE_GLOBAL, custom_payload)

    state["version"] = 1
    state["overrides"] = active_overrides
    state["active_ids"] = [c["id"] for c in main_cards] + [c["id"] for c in universe_cards]
    state["deleted_card_ids"] = [cid for cid in (state.get("deleted_card_ids") or []) if cid in factory_by_id]
    state_payload = json.dumps(state, indent=2, ensure_ascii=False) + "\n"
    _write_text_if_changed(LORE_SYNC_STATE_GLOBAL, state_payload)
    _write_text_if_changed(LORE_MARKER_FILE, "INITIALIZED\n")
    return main_cards, universe_cards


def _norm_persona(text: str) -> str:
    return re.sub(r"\r\n?", "\n", (text or "")).strip()


def read_factory_persona() -> str:
    for src in (PERSONA_DEFAULT, PERSONA_LOCAL):
        if src.is_file():
            try:
                txt = _norm_persona(src.read_text(encoding="utf-8-sig"))
                if txt:
                    return txt
            except Exception:
                continue
    return ""


def _is_persona_modified_vs_factory(text: str, factory_text: str, player_name_str: str = "") -> bool:
    norm_t = _norm_persona(text)
    norm_f = _norm_persona(factory_text)
    if not norm_t or norm_t == norm_f:
        return False
    p_clean = (player_name_str or "").strip()
    if p_clean and p_clean.lower() not in ("blue", "azul"):
        sub_f = re.sub(r"\bBlue\b", p_clean, norm_f)
        if norm_t == _norm_persona(sub_f):
            return False
    return True


def _legacy_persona_matches_lang(text: str, expected_lang: str) -> bool:
    low = (text or "").lower()
    if not low:
        return False
    es_hits = sum(
        1
        for m in (
            "refugio 111",
            "eres **piper",
            "eres piper",
            "hermana pequeña",
            "periodista de investigación",
            "compañera de viaje",
        )
        if m in low
    )
    en_hits = sum(
        1
        for m in (
            "vault 111",
            "you are **piper",
            "you are piper",
            "younger sister",
            "investigative journalist",
            "road companion",
        )
        if m in low
    )
    if expected_lang == "en":
        return es_hits <= en_hits
    return en_hits <= es_hits


def _read_persona_file_info(path: Path) -> tuple[bool, float, str]:
    if not path.is_file():
        return False, 0.0, ""
    try:
        st = path.stat()
        txt = _norm_persona(path.read_text(encoding="utf-8-sig"))
        return True, float(st.st_mtime), txt
    except Exception:
        return False, 0.0, ""


def get_persona_disk_signature() -> tuple:
    sig: list[tuple[bool, int, int]] = []
    for p in (PERSONA_LOCAL, PERSONA_CUSTOM_LOCAL, PERSONA_CUSTOM_GLOBAL, LORE_SYNC_STATE_GLOBAL):
        try:
            if p.is_file():
                st = p.stat()
                sig.append((True, int(st.st_mtime_ns), int(st.st_size)))
            else:
                sig.append((False, 0, 0))
        except OSError:
            sig.append((False, 0, 0))
    return tuple(sig)


def sync_persona_files(is_fresh_zip_extract: bool | None = None, state: dict | None = None) -> str:
    """3-way update-safe synchronization for persona.md, persona_custom.md, and global backup."""
    global _LAST_PERSONA_SIG, _LAST_PERSONA_TEXT

    try:
        PERSONA_LOCAL.parent.mkdir(parents=True, exist_ok=True)
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    if is_fresh_zip_extract is None:
        is_fresh_zip_extract = True
        if LORE_MARKER_FILE.is_file():
            try:
                marker_txt = LORE_MARKER_FILE.read_text(encoding="utf-8-sig", errors="ignore")
                is_fresh_zip_extract = "[TEMPLATE_UNINITIALIZED]" in marker_txt
            except Exception:
                is_fresh_zip_extract = True

    own_state = state is None
    state_mtime = 0.0
    if own_state:
        if LORE_SYNC_STATE_GLOBAL.is_file():
            try:
                loaded = json.loads(LORE_SYNC_STATE_GLOBAL.read_text(encoding="utf-8-sig"))
                if isinstance(loaded, dict) and isinstance(loaded.get("overrides"), dict):
                    state = loaded
                    state_mtime = float(LORE_SYNC_STATE_GLOBAL.stat().st_mtime)
            except Exception:
                state = None
        if state is None:
            sync_update_safe_lore_and_persona()
            if LORE_SYNC_STATE_GLOBAL.is_file():
                try:
                    loaded = json.loads(LORE_SYNC_STATE_GLOBAL.read_text(encoding="utf-8-sig"))
                    if isinstance(loaded, dict) and loaded.get("last_synced_persona"):
                        txt = _norm_persona(loaded["last_synced_persona"])
                        _LAST_PERSONA_SIG = get_persona_disk_signature()
                        _LAST_PERSONA_TEXT = txt
                        return txt
                except Exception:
                    pass
            txt = _norm_persona(PERSONA_LOCAL.read_text(encoding="utf-8-sig")) if PERSONA_LOCAL.is_file() else read_factory_persona()
            _LAST_PERSONA_SIG = get_persona_disk_signature()
            _LAST_PERSONA_TEXT = txt
            return txt

    old_state_snapshot = json.dumps(state, sort_keys=True, ensure_ascii=False) if own_state else ""
    if state_mtime == 0.0 and LORE_SYNC_STATE_GLOBAL.is_file():
        try:
            state_mtime = float(LORE_SYNC_STATE_GLOBAL.stat().st_mtime)
        except OSError:
            state_mtime = 0.0

    factory_txt = read_factory_persona()
    p_name = _detect_player_name()

    loc_exists, loc_mtime, loc_txt = _read_persona_file_info(PERSONA_LOCAL)
    cl_exists, cl_mtime, cl_txt = _read_persona_file_info(PERSONA_CUSTOM_LOCAL)
    cg_exists, cg_mtime, cg_txt = _read_persona_file_info(PERSONA_CUSTOM_GLOBAL)

    prev_synced = _norm_persona(state.get("last_synced_persona") or "")
    global_ts = float(state.get("persona_updated_at") or 0.0)

    leg_exists, leg_mtime, leg_txt = (False, 0.0, "")
    if not cg_exists and not prev_synced:
        le, lm, lt = _read_persona_file_info(USER_PROFILE_DIR / "persona_custom.md")
        if le and _legacy_persona_matches_lang(lt, "en"):
            leg_exists, leg_mtime, leg_txt = le, lm, lt

    active_txt = factory_txt
    winning_ts = global_ts or time.time()

    if is_fresh_zip_extract:
        candidates: list[tuple[float, str]] = []
        if cl_exists and _is_persona_modified_vs_factory(cl_txt, factory_txt, p_name):
            candidates.append((cl_mtime, cl_txt))
        if cg_exists and _is_persona_modified_vs_factory(cg_txt, factory_txt, p_name):
            candidates.append((cg_mtime, cg_txt))
        elif leg_exists and _is_persona_modified_vs_factory(leg_txt, factory_txt, p_name):
            candidates.append((leg_mtime, leg_txt))
        st_cust = _norm_persona(state.get("custom_persona") or "")
        if st_cust and _is_persona_modified_vs_factory(st_cust, factory_txt, p_name):
            candidates.append((global_ts or state_mtime, st_cust))
        if loc_exists and _is_persona_modified_vs_factory(loc_txt, factory_txt, p_name):
            candidates.append((loc_mtime, loc_txt))

        if candidates:
            winning_ts, active_txt = max(candidates, key=lambda item: item[0])
        else:
            active_txt = factory_txt
            winning_ts = max(time.time(), loc_mtime)
    elif not prev_synced:
        # First-run migration to v2.0.7 3-way persona sync
        candidates = []
        if loc_exists and _is_persona_modified_vs_factory(loc_txt, factory_txt, p_name):
            candidates.append((loc_mtime, loc_txt))
        if cl_exists and _is_persona_modified_vs_factory(cl_txt, factory_txt, p_name):
            candidates.append((cl_mtime, cl_txt))
        if cg_exists and _is_persona_modified_vs_factory(cg_txt, factory_txt, p_name):
            candidates.append((cg_mtime, cg_txt))
        elif leg_exists and _is_persona_modified_vs_factory(leg_txt, factory_txt, p_name):
            candidates.append((leg_mtime, leg_txt))
        st_cust = _norm_persona(state.get("custom_persona") or "")
        if st_cust and _is_persona_modified_vs_factory(st_cust, factory_txt, p_name):
            candidates.append((global_ts or state_mtime, st_cust))

        if candidates:
            winning_ts, active_txt = max(candidates, key=lambda item: item[0])
        else:
            active_txt = factory_txt
            winning_ts = max(time.time(), loc_mtime)
    else:
        st_cust = _norm_persona(state.get("custom_persona") or "")
        global_target = st_cust if (st_cust and _is_persona_modified_vs_factory(st_cust, factory_txt, p_name)) else factory_txt
        global_target_ts = global_ts
        if cg_exists and cg_mtime > global_ts + 0.001 and cg_txt != prev_synced:
            global_target = cg_txt if _is_persona_modified_vs_factory(cg_txt, factory_txt, p_name) else factory_txt
            global_target_ts = cg_mtime

        local_edits: list[tuple[float, str]] = []
        if loc_exists and loc_mtime > global_ts + 0.001 and loc_txt != prev_synced:
            local_edits.append((loc_mtime, loc_txt))
        if cl_exists and cl_mtime > global_ts + 0.001 and cl_txt != prev_synced:
            local_edits.append((cl_mtime, cl_txt))

        if local_edits:
            best_local_ts, best_local_txt = max(local_edits, key=lambda item: item[0])
            if cg_exists and cg_mtime > best_local_ts + 0.001 and cg_txt != prev_synced:
                active_txt = global_target
                winning_ts = global_target_ts
            else:
                active_txt = best_local_txt if _is_persona_modified_vs_factory(best_local_txt, factory_txt, p_name) else factory_txt
                winning_ts = best_local_ts
        elif (
            not cl_exists
            and _is_persona_modified_vs_factory(prev_synced, factory_txt, p_name)
            and loc_exists
            and loc_txt == prev_synced
            and global_target == prev_synced
        ):
            # User deliberately deleted persona_custom.md in this synced folder to revert to factory default
            active_txt = factory_txt
            winning_ts = time.time()
        else:
            active_txt = global_target
            winning_ts = global_target_ts or time.time()

    is_custom = _is_persona_modified_vs_factory(active_txt, factory_txt, p_name)
    final_txt = active_txt if is_custom else factory_txt
    desired_custom_field = final_txt if is_custom else ""

    files_need_sync = (
        (not loc_exists or loc_txt != final_txt)
        or (is_custom and (not cl_exists or cl_txt != final_txt or not cg_exists or cg_txt != final_txt))
        or ((not is_custom) and (cl_exists or cg_exists))
        or _norm_persona(state.get("custom_persona") or "") != desired_custom_field
        or _norm_persona(state.get("last_synced_persona") or "") != final_txt
    )

    if files_need_sync:
        _write_text_if_changed(PERSONA_LOCAL, final_txt + "\n")
        if is_custom:
            _write_text_if_changed(PERSONA_CUSTOM_LOCAL, final_txt + "\n")
            _write_text_if_changed(PERSONA_CUSTOM_GLOBAL, final_txt + "\n")
        else:
            for p_clean in (PERSONA_CUSTOM_LOCAL, PERSONA_CUSTOM_GLOBAL):
                try:
                    if p_clean.is_file():
                        p_clean.unlink()
                except OSError:
                    pass

        written_mtimes: list[float] = []
        for p_chk in (PERSONA_LOCAL, PERSONA_CUSTOM_LOCAL, PERSONA_CUSTOM_GLOBAL):
            if p_chk.is_file():
                try:
                    written_mtimes.append(float(p_chk.stat().st_mtime))
                except OSError:
                    pass
        state["custom_persona"] = desired_custom_field
        state["last_synced_persona"] = final_txt
        state["persona_updated_at"] = max([winning_ts, time.time(), *written_mtimes])

    if own_state and json.dumps(state, sort_keys=True, ensure_ascii=False) != old_state_snapshot:
        _write_text_if_changed(LORE_SYNC_STATE_GLOBAL, json.dumps(state, indent=2, ensure_ascii=False) + "\n")

    if own_state:
        _LAST_PERSONA_SIG = get_persona_disk_signature()
        _LAST_PERSONA_TEXT = final_txt
    return final_txt


def get_active_persona_text() -> str:
    """Fast hot-reload accessor for persona.md / persona_custom.md across Studio & text-editor saves."""
    global _LAST_PERSONA_SIG, _LAST_PERSONA_TEXT
    cur_sig = get_persona_disk_signature()
    if _LAST_PERSONA_SIG == cur_sig and _LAST_PERSONA_TEXT:
        return _LAST_PERSONA_TEXT
    txt = sync_persona_files()
    _LAST_PERSONA_SIG = get_persona_disk_signature()
    _LAST_PERSONA_TEXT = txt
    return txt


def save_persona_from_studio(new_persona_text: str) -> str:
    """Persists persona edits from Lore Studio across persona.md, persona_custom.md, and global sync state."""
    global _LAST_PERSONA_SIG, _LAST_PERSONA_TEXT
    factory_txt = read_factory_persona()
    p_name = _detect_player_name()
    clean_txt = _norm_persona(new_persona_text) or factory_txt
    is_custom = _is_persona_modified_vs_factory(clean_txt, factory_txt, p_name)
    final_txt = clean_txt if is_custom else factory_txt

    try:
        PERSONA_LOCAL.parent.mkdir(parents=True, exist_ok=True)
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    _write_text_if_changed(PERSONA_LOCAL, final_txt + "\n")
    if is_custom:
        _write_text_if_changed(PERSONA_CUSTOM_LOCAL, final_txt + "\n")
        _write_text_if_changed(PERSONA_CUSTOM_GLOBAL, final_txt + "\n")
    else:
        for p_clean in (PERSONA_CUSTOM_LOCAL, PERSONA_CUSTOM_GLOBAL):
            try:
                if p_clean.is_file():
                    p_clean.unlink()
            except OSError:
                pass

    written_mtimes: list[float] = []
    for p_chk in (PERSONA_LOCAL, PERSONA_CUSTOM_LOCAL, PERSONA_CUSTOM_GLOBAL):
        if p_chk.is_file():
            try:
                written_mtimes.append(float(p_chk.stat().st_mtime))
            except OSError:
                pass
    now_ts = max([time.time(), *written_mtimes])

    state: dict = {}
    if LORE_SYNC_STATE_GLOBAL.is_file():
        try:
            loaded = json.loads(LORE_SYNC_STATE_GLOBAL.read_text(encoding="utf-8-sig"))
            if isinstance(loaded, dict):
                state = loaded
        except Exception:
            state = {}
    if not state or not isinstance(state.get("overrides"), dict):
        factory_ids = list(get_factory_cards_by_id().keys())
        state = {
            "version": 1,
            "known_factory_ids": factory_ids,
            "active_ids": factory_ids,
            "deleted_card_ids": [],
            "card_order": [],
            "overrides": {},
        }
    state["custom_persona"] = final_txt if is_custom else ""
    state["last_synced_persona"] = final_txt
    state["persona_updated_at"] = now_ts
    _write_text_if_changed(LORE_SYNC_STATE_GLOBAL, json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    _write_text_if_changed(LORE_MARKER_FILE, "INITIALIZED\n")

    _LAST_PERSONA_SIG = get_persona_disk_signature()
    _LAST_PERSONA_TEXT = final_txt
    return final_txt


def sync_update_safe_lore_and_persona() -> None:
    """Synchronizes lore cards (including deletion tombstones and edits) and persona.md / persona_custom.md
    with %USERPROFILE%\\.piper_ai_bridge\\ so extracting a mod update never reverts edits or
    resurrects deleted generic cards."""
    global _LAST_PERSONA_SIG, _LAST_PERSONA_TEXT
    try:
        KB_DIR.mkdir(parents=True, exist_ok=True)
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    # 1. Determine whether this is a fresh ZIP extraction / upgrade or normal runtime
    is_fresh_zip_extract = True
    if LORE_MARKER_FILE.is_file():
        try:
            marker_txt = LORE_MARKER_FILE.read_text(encoding="utf-8-sig", errors="ignore")
            is_fresh_zip_extract = "[TEMPLATE_UNINITIALIZED]" in marker_txt
        except Exception:
            is_fresh_zip_extract = True

    personal_factory = load_factory_personal_cards()
    universe_factory = load_factory_universe_cards()
    factory_by_id: dict[str, dict] = {c["id"]: c for c in personal_factory + universe_factory}
    personal_ids = {c["id"] for c in personal_factory}
    universe_ids = {c["id"] for c in universe_factory}
    p_name = _detect_player_name()

    state: dict | None = None
    state_mtime = 0.0
    if LORE_SYNC_STATE_GLOBAL.is_file():
        try:
            loaded = json.loads(LORE_SYNC_STATE_GLOBAL.read_text(encoding="utf-8-sig"))
            if isinstance(loaded, dict) and isinstance(loaded.get("overrides"), dict):
                state = loaded
                state_mtime = LORE_SYNC_STATE_GLOBAL.stat().st_mtime
        except Exception:
            state = None

    if state is None:
        state = _bootstrap_lore_sync_state(
            is_fresh_zip_extract=is_fresh_zip_extract,
            factory_by_id=factory_by_id,
            personal_factory_ids=personal_ids,
            universe_factory_ids=universe_ids,
            player_name_str=p_name,
        )
        synced_persona = sync_persona_files(is_fresh_zip_extract=is_fresh_zip_extract, state=state)
        _materialize_and_persist(state, personal_factory, universe_factory, factory_by_id)
        _LAST_PERSONA_SIG = get_persona_disk_signature()
        _LAST_PERSONA_TEXT = synced_persona
        return

    synced_persona = sync_persona_files(is_fresh_zip_extract=is_fresh_zip_extract, state=state)
    deleted_set = set(state.get("deleted_card_ids") or [])
    overrides: dict[str, dict] = {
        cid: dict(c)
        for cid, c in (state.get("overrides") or {}).items()
        if isinstance(c, dict) and cid and cid not in deleted_set
    }
    known_factory_ids = set(state.get("known_factory_ids") or [])

    if is_fresh_zip_extract:
        # Merge any newer MO2 Overwrite custom_lore.json entries without resurrecting deletions
        if CUSTOM_LORE_LOCAL.is_file():
            try:
                cl_mtime = CUSTOM_LORE_LOCAL.stat().st_mtime
            except OSError:
                cl_mtime = 0.0
            if cl_mtime > state_mtime + 1.0:
                cl_cards, cl_ok = _read_json_cards_safe(CUSTOM_LORE_LOCAL)
                if cl_ok:
                    for c in cl_cards:
                        cid = c["id"]
                        if cid in deleted_set:
                            continue
                        if cid not in factory_by_id or _is_card_modified_vs_factory(c, factory_by_id[cid], p_name):
                            overrides.setdefault(cid, c)

        # Allow genuinely brand-new canonical cards introduced in a future mod update
        new_factory_ids = set(factory_by_id.keys()) - known_factory_ids
        if new_factory_ids:
            deleted_set -= new_factory_ids

        state["known_factory_ids"] = list(factory_by_id.keys())
        state["deleted_card_ids"] = sorted(deleted_set)
        state["overrides"] = overrides
        _materialize_and_persist(state, personal_factory, universe_factory, factory_by_id)
        _LAST_PERSONA_SIG = get_persona_disk_signature()
        _LAST_PERSONA_TEXT = synced_persona
        return

    # Normal runtime: detect direct text-editor (Notepad++/VS Code) edits, additions & deletions
    prev_active_ids = set(state.get("active_ids") or [])
    main_cards, main_ok = _read_json_cards_safe(MAIN_KB_LOCAL)
    univ_cards, univ_ok = _read_json_cards_safe(UNIVERSE_KB_LOCAL)
    cust_cards, cust_ok = _read_json_cards_safe(CUSTOM_LORE_LOCAL)

    main_mtime = MAIN_KB_LOCAL.stat().st_mtime if main_ok else 0.0
    univ_mtime = UNIVERSE_KB_LOCAL.stat().st_mtime if univ_ok else 0.0
    cust_mtime = CUSTOM_LORE_LOCAL.stat().st_mtime if cust_ok else 0.0
    custom_is_newer = cust_ok and cust_mtime > max(main_mtime, univ_mtime) + 0.5

    disk_kb: dict[str, dict] = {}
    if main_ok:
        for c in main_cards:
            disk_kb[c["id"]] = c
    if univ_ok:
        for c in univ_cards:
            disk_kb[c["id"]] = c
    disk_custom: dict[str, dict] = {c["id"]: c for c in cust_cards} if cust_ok else {}

    for cid in prev_active_ids:
        if cid in disk_kb:
            continue
        is_personal_side = cid not in universe_ids
        file_ok = main_ok if is_personal_side else univ_ok
        if file_ok and cid not in disk_custom:
            if cid in factory_by_id:
                deleted_set.add(cid)
            overrides.pop(cid, None)

    for cid, card in disk_kb.items():
        deleted_set.discard(cid)
        if cid not in factory_by_id or _is_card_modified_vs_factory(card, factory_by_id[cid], p_name):
            if custom_is_newer and cid in disk_custom:
                overrides[cid] = disk_custom[cid]
            else:
                overrides[cid] = card
        else:
            if not (custom_is_newer and cid in disk_custom and _is_card_modified_vs_factory(disk_custom[cid], factory_by_id[cid], p_name)):
                overrides.pop(cid, None)

    for cid, card in disk_custom.items():
        if cid in deleted_set:
            continue
        if cid not in prev_active_ids or custom_is_newer:
            if cid not in factory_by_id or _is_card_modified_vs_factory(card, factory_by_id[cid], p_name):
                overrides[cid] = card

    # Preserve custom ordering from disk if user edited main/univ directly
    if main_ok or univ_ok:
        state["card_order"] = [c["id"] for c in main_cards] + [c["id"] for c in univ_cards]

    state["known_factory_ids"] = list(factory_by_id.keys())
    state["deleted_card_ids"] = sorted(deleted_set)
    state["overrides"] = overrides
    _materialize_and_persist(state, personal_factory, universe_factory, factory_by_id)
    _LAST_PERSONA_SIG = get_persona_disk_signature()
    _LAST_PERSONA_TEXT = synced_persona


def save_cards_from_studio(cards: list[dict]) -> dict:
    """Persists the exact active card list from Lore Studio (preserving additions, edits,
    and canonical deletion tombstones), updates global backups, and rebuilds SQLite RAG."""
    global _RAG_INSTANCE
    personal_factory = load_factory_personal_cards()
    universe_factory = load_factory_universe_cards()
    factory_by_id: dict[str, dict] = {c["id"]: c for c in personal_factory + universe_factory}
    p_name = _detect_player_name()

    clean_cards = [dict(c) for c in cards if isinstance(c, dict) and isinstance(c.get("id"), str) and c["id"].strip()]
    present_ids = {c["id"] for c in clean_cards}
    deleted_ids = [cid for cid in factory_by_id if cid not in present_ids]
    overrides: dict[str, dict] = {}
    for c in clean_cards:
        cid = c["id"]
        if cid not in factory_by_id or _is_card_modified_vs_factory(c, factory_by_id[cid], p_name):
            overrides[cid] = c

    prev_persona_fields: dict = {}
    if LORE_SYNC_STATE_GLOBAL.is_file():
        try:
            loaded = json.loads(LORE_SYNC_STATE_GLOBAL.read_text(encoding="utf-8-sig"))
            if isinstance(loaded, dict):
                for pk in ("custom_persona", "last_synced_persona", "persona_updated_at"):
                    if pk in loaded:
                        prev_persona_fields[pk] = loaded[pk]
        except Exception:
            pass

    state = {
        "version": 1,
        "known_factory_ids": list(factory_by_id.keys()),
        "active_ids": [c["id"] for c in clean_cards],
        "deleted_card_ids": deleted_ids,
        "card_order": [c["id"] for c in clean_cards],
        "overrides": overrides,
        **prev_persona_fields,
    }
    _materialize_and_persist(state, personal_factory, universe_factory, factory_by_id)
    _RAG_INSTANCE = PersistentLoreRAG()
    return {
        "total_cards": len(clean_cards),
        "overrides_count": len(overrides),
        "deleted_count": len(deleted_ids),
        "indexed_docs": len(_RAG_INSTANCE._docs),
    }


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def _tokenize(text: str) -> set[str]:
    norm = _strip_accents(text)
    return {w for w in re.findall(r"[a-z0-9]{2,}", norm) if len(w) >= 2}


def _ordered_kb_files() -> list[Path]:
    """Returns canonical JSON files first and custom_lore.json last so custom cards override any matching IDs."""
    if not KB_DIR.exists():
        return []
    files = sorted(KB_DIR.glob("*.json"))
    canon = [p for p in files if p.name.lower() != "custom_lore.json"]
    custom = [p for p in files if p.name.lower() == "custom_lore.json"]
    return canon + custom


def _compute_kb_hash() -> str:
    sync_update_safe_lore_and_persona()
    h = hashlib.sha256()
    if not KB_DIR.exists():
        return ""
    for p in _ordered_kb_files():
        h.update(p.name.encode("utf-8"))
        h.update(p.read_bytes())
    return h.hexdigest()


class PersistentLoreRAG:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._docs: list[dict] = []
        self._override_ids: set[str] = set()
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._init_and_sync_db()
        except (OSError, sqlite3.Error):
            fallback_db = Path.home() / ".piper_ai_bridge" / "state" / "lore_index_en.sqlite"
            self.db_path = fallback_db
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._init_and_sync_db()

    def _init_and_sync_db(self) -> None:
        kb_hash = _compute_kb_hash()
        self._override_ids = set()
        if LORE_SYNC_STATE_GLOBAL.is_file():
            try:
                st_data = json.loads(LORE_SYNC_STATE_GLOBAL.read_text(encoding="utf-8-sig"))
                if isinstance(st_data, dict) and isinstance(st_data.get("overrides"), dict):
                    self._override_ids = set(st_data["overrides"].keys())
            except Exception:
                pass
        conn = sqlite3.connect(self.db_path)
        try:
            with conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)"
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS lore_docs (
                        id TEXT PRIMARY KEY,
                        pack TEXT,
                        title TEXT,
                        keywords_en TEXT,
                        keywords_es TEXT,
                        content TEXT
                    )
                    """
                )
                row = conn.execute("SELECT value FROM meta WHERE key = 'kb_hash'").fetchone()
                stored_hash = row[0] if row else ""

                if stored_hash != kb_hash and KB_DIR.exists():
                    conn.execute("DELETE FROM lore_docs")
                    docs_loaded = 0
                    for p in _ordered_kb_files():
                        items = json.loads(p.read_text(encoding="utf-8"))
                        for item in items:
                            kw_en = item.get("keywords_en") or item.get("keywords", [])
                            kw_es = item.get("keywords_es") or item.get("keywords", [])
                            body = item.get("content") or item.get("summary", "")
                            conn.execute(
                                """
                                INSERT OR REPLACE INTO lore_docs (id, pack, title, keywords_en, keywords_es, content)
                                VALUES (?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    item["id"],
                                    item.get("pack", p.stem),
                                    item["title"],
                                    json.dumps(kw_en, ensure_ascii=False),
                                    json.dumps(kw_es, ensure_ascii=False),
                                    body,
                                ),
                            )
                            docs_loaded += 1
                    conn.execute(
                        "INSERT OR REPLACE INTO meta (key, value) VALUES ('kb_hash', ?)",
                        (kb_hash,),
                    )
                    print(
                        f"[LoreRAG] Indexed {docs_loaded} canonical lore documents into persistent SQLite DB ({self.db_path.name}).",
                        flush=True,
                    )

                rows = conn.execute(
                    "SELECT id, pack, title, keywords_en, keywords_es, content FROM lore_docs"
                ).fetchall()
        finally:
            conn.close()

        self._docs = []
        for doc_id, pack, title, kw_en_json, kw_es_json, content in rows:
            kw_en = [_strip_accents(k) for k in json.loads(kw_en_json)]
            kw_es = [_strip_accents(k) for k in json.loads(kw_es_json)]
            all_kw = list(dict.fromkeys(kw_en + kw_es))
            kw_tokens = set()
            for k in all_kw:
                kw_tokens.update(_tokenize(k))
            self._docs.append(
                {
                    "id": doc_id,
                    "pack": pack,
                    "title": title,
                    "phrases": all_kw,
                    "kw_tokens": kw_tokens,
                    "content_tokens": _tokenize(title + " " + content),
                    "content": content,
                }
            )

    def _score_doc(self, doc: dict, q_norm: str, q_tokens: set[str]) -> float:
        if not q_norm:
            return 0.0
        score = 0.0
        for phrase in doc["phrases"]:
            if not phrase:
                continue
            if " " in phrase:
                if phrase in q_norm:
                    score += 14.0
            else:
                if phrase in q_tokens:
                    score += 8.0
        score += len(q_tokens & doc["kw_tokens"]) * 3.5
        score += len(q_tokens & doc["content_tokens"]) * 0.8
        if doc.get("pack") in ("piper_personal_and_history", "custom_lore"):
            score *= 1.15
        return score

    def retrieve(
        self,
        query: str,
        prev_query: str = "",
        location_name: str = "",
        nearby_names: list[str] | None = None,
        top_k: int = 2,
        is_chat: bool = True,
        reporter_mode: bool = True,
    ) -> list[dict]:
        """Retrieves the most relevant canonical lore cards (with multi-turn follow-up support)."""
        if not self._docs:
            return []

        combined_query = f"{query or ''} {location_name or ''} {' '.join(nearby_names or [])}".strip()
        q_norm = _strip_accents(combined_query)
        q_tokens = _tokenize(combined_query)

        prev_norm = _strip_accents(prev_query) if prev_query else ""
        prev_tokens = _tokenize(prev_query) if prev_query else set()

        explicit_reporter_q = any(rw in q_norm for rw in _REPORTER_QUERY_WORDS)

        scored: list[tuple[float, dict]] = []
        for doc in self._docs:
            if (
                not reporter_mode
                and not explicit_reporter_q
                and doc["id"] in _REPORTER_ONLY_FACTORY_IDS
                and doc["id"] not in self._override_ids
            ):
                continue
            cur_sc = self._score_doc(doc, q_norm, q_tokens)
            prev_sc = self._score_doc(doc, prev_norm, prev_tokens) * 0.35 if prev_norm else 0.0
            scored.append((cur_sc + prev_sc, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        results: list[dict] = []
        best_sc = scored[0][0] if scored else 0.0
        for idx, (sc, doc) in enumerate(scored[:top_k]):
            if idx == 0 and sc >= 3.0:
                results.append(doc)
            elif idx > 0 and sc >= 14.0 and sc >= best_sc * 0.45:
                results.append(doc)

        if is_chat and reporter_mode and not results:
            for doc in self._docs:
                if doc["id"] == "piper_identity_and_blue":
                    results.append(doc)
                    break

        return results


_RAG_INSTANCE: PersistentLoreRAG | None = None


def get_lore_rag() -> PersistentLoreRAG:
    global _RAG_INSTANCE
    if _RAG_INSTANCE is None:
        _RAG_INSTANCE = PersistentLoreRAG()
    return _RAG_INSTANCE


def reset_lore_and_persona_to_factory_defaults() -> int:
    """Restores canonical `persona.md`, `piper_personal_and_history.json`, and
    `fallout_universe_lore.json` from factory snapshots, removes custom overrides/tombstones,
    and rebuilds the SQLite RAG index."""
    global _RAG_INSTANCE, _LAST_PERSONA_SIG, _LAST_PERSONA_TEXT
    for stale in (
        CUSTOM_LORE_LOCAL,
        CUSTOM_LORE_GLOBAL,
        USER_PROFILE_DIR / "custom_lore.json",
        MAIN_KB_CUSTOM_GLOBAL,
        USER_PROFILE_DIR / "piper_personal_and_history_custom.json",
        LORE_SYNC_STATE_GLOBAL,
        USER_PROFILE_DIR / "lore_sync_state.json",
        PERSONA_CUSTOM_LOCAL,
        PERSONA_CUSTOM_GLOBAL,
        USER_PROFILE_DIR / "persona_custom.md",
        DB_PATH,
        USER_PROFILE_DIR / "state" / "lore_index.sqlite",
        USER_PROFILE_DIR / "state" / "lore_index_en.sqlite",
    ):
        try:
            if stale.is_file():
                stale.unlink()
        except Exception:
            pass

    if PERSONA_DEFAULT.is_file():
        try:
            PERSONA_LOCAL.write_text(PERSONA_DEFAULT.read_text(encoding="utf-8"), encoding="utf-8")
        except Exception:
            pass

    if MAIN_KB_DEFAULT.is_file():
        try:
            KB_DIR.mkdir(parents=True, exist_ok=True)
            MAIN_KB_LOCAL.write_text(MAIN_KB_DEFAULT.read_text(encoding="utf-8"), encoding="utf-8")
        except Exception:
            pass

    if UNIVERSE_KB_DEFAULT.is_file():
        try:
            KB_DIR.mkdir(parents=True, exist_ok=True)
            UNIVERSE_KB_LOCAL.write_text(UNIVERSE_KB_DEFAULT.read_text(encoding="utf-8"), encoding="utf-8")
        except Exception:
            pass

    factory_ids = list(get_factory_cards_by_id().keys())
    factory_persona = read_factory_persona()
    clean_state = {
        "version": 1,
        "known_factory_ids": factory_ids,
        "active_ids": factory_ids,
        "deleted_card_ids": [],
        "card_order": [],
        "overrides": {},
        "custom_persona": "",
        "last_synced_persona": factory_persona,
        "persona_updated_at": time.time(),
    }
    _write_text_if_changed(LORE_SYNC_STATE_GLOBAL, json.dumps(clean_state, indent=2, ensure_ascii=False) + "\n")
    _write_text_if_changed(LORE_MARKER_FILE, "INITIALIZED\n")
    _LAST_PERSONA_SIG = None
    _LAST_PERSONA_TEXT = factory_persona

    _RAG_INSTANCE = PersistentLoreRAG()
    return len(_RAG_INSTANCE._docs)
