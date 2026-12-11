"""Quest Awareness, Dynamic Mod `QUST` Scanner & Live Fallout / Sim Settlements 2 Wiki Engine (English Edition).

Provides:
1. Pre-built + Dynamic `QUST` Quest Resolution:
   - Loads all 274 playable quests from `Fallout4.esm`, `DLCRobot.esm`, `DLCCoast.esm`, and `DLCNukaWorld.esm` (`quest_db.json`).
   - Dynamically scans installed mod `.esp/.esm/.esl` files in `Fallout 4\\Data` (including Sim Settlements 2 `SS2.esm` / Chapters 2-3, Heather Casdin `llamaCompanionHeather*.esp`, Companion Ivy `CompanionIvy*.esm`, etc.) to index every modded quest's title, stages, journal logs, HUD objectives, and location aliases!
2. Live Active Quest & Step Enrichment (`enrich_active_quests`):
   - Resolves `<Alias=...>` tags into real Commonwealth locations (e.g. `Corvega Assembly Plant`), identifies the player's current stage log + uncompleted HUD objectives + next step hint, and detects **Quest <-> Location Convergence** when Piper and the player arrive at a quest target!
3. Live Fallout Wiki (`fallout.fandom.com`) & Sim Settlements 2 Wiki (`wiki.simsettlements2.com`) Search with SQLite Cache:
   - Triggers `on_before_network_fetch` BEFORE live HTTP requests so Piper immediately says a variation of *"Give me a sec, Blue, while I check my press notes..."* (`0.00s` cached WAV) while fetching walkthrough details!
"""

import html
import json
import re
import sqlite3
import struct
import time
import urllib.parse
import urllib.request
import zlib
from pathlib import Path
from typing import Callable

import personas

HERE = Path(__file__).parent
QUEST_DB_FILE = HERE / "quest_db.json"
WIKI_CACHE_DB = HERE / "state" / "wiki_cache_en.sqlite"
WIKI_TTL_SECONDS = 7 * 86400

PLUGIN_CODE_MAP = {
    0: "fallout4.esm",
    1: "dlcrobot.esm",
    3: "dlccoast.esm",
    4: "dlcnukaworld.esm",
}

OFFICIAL_QUEST_ESMS = {
    "fallout4.esm",
    "dlcrobot.esm",
    "dlccoast.esm",
    "dlcnukaworld.esm",
    "dlcworkshop01.esm",
    "dlcworkshop02.esm",
    "dlcworkshop03.esm",
    "dlcethethires.esm",
    "dlcultrahighresolution.esm",
}

_QUEST_HELP_PHRASES = (
    "what do i do",
    "what should we do",
    "what should i do",
    "what do we do",
    "what next",
    "what's next",
    "whats next",
    "next step",
    "need to do next",
    "supposed to do",
    "where do we go",
    "where should we go",
    "where do i go",
    "how do i",
    "how do we",
    "help me with",
    "help with this quest",
    "hint",
    "clue",
    "walkthrough",
    "stuck on",
    "any tips",
    "active quest",
    "current quest",
    "our quest",
    "our mission",
    "current objective",
    "find the key",
    "keycard",
    "key card",
    "password",
    "terminal code",
)

_SS2_KEYWORDS = (
    "sim settlements",
    "ss2",
    "jake",
    "asam",
    "comm hub",
    "city plan",
    "city planner",
    "municipal",
    "plot",
    "old paul",
    "lily",
    "hubert",
    "stodge",
    "theresa",
    "aiden",
    "the ron",
    "cassandra",
    "magnusson",
    "laying foundations",
    "plotting the future",
    "if i had a hammer",
    "casting a line",
    "scavver's delight",
    "scavvers delight",
    "hub of the problem",
    "memory lane",
    "who can? asam",
    "where there's smoke",
    "dark horizons",
    "gunner outbreak",
    "vault-tec regional hq",
    "how to hq",
    "gunner plaza",
    "nightingale",
    "lupe",
    "war is good for business",
    "end of the beginning",
)

_PERSONAL_SMALLTALK_WORDS = (
    "how are you",
    "do you love",
    "do you trust",
    "your sister",
    "your dad",
    "your father",
    "captain mayburn",
    "why do you call me",
    "publick occurrences",
    "benjamin harris",
)

_QUEST_DB: dict[str, dict] | None = None
_MOD_QUEST_BY_FID: dict[str, dict] = {}
_ALL_QUEST_LIST: list[dict] = []
_LAST_PRIMARY_QUEST_SIG: str = ""


def _clean_engine_tags(text: str, alias_names: dict[str, str] | None = None) -> str:
    if not text:
        return ""
    out = text
    if alias_names:
        for al_key, al_val in alias_names.items():
            if al_val:
                out = re.sub(
                    rf"<Alias\s*=\s*{re.escape(al_key)}(?:\.[^>]*)?>",
                    al_val,
                    out,
                    flags=re.IGNORECASE,
                )
                if len(al_key) >= 4:
                    out = re.sub(rf"\b{re.escape(al_key)}\b", al_val, out)
    out = re.sub(r"<Alias\s*=\s*([A-Za-z0-9_]+)(?:\.[^>]*)?>", r"\1", out, flags=re.IGNORECASE)
    out = re.sub(r"\(\s*<[Gg]lobal=[^>]+>\s*(?:/\s*<[Gg]lobal=[^>]+>|\s*/\s*\d+|%)?\s*\)", "", out)
    out = re.sub(r"<[Gg]lobal=[^>]+>", "", out)
    out = re.sub(r"<[^>]+>", "", out)
    return re.sub(r"\s{2,}", " ", out).strip()


def _classify_mod_source(plugin_name: str, edid: str) -> str:
    pl = plugin_name.lower()
    el = edid.lower()
    if pl.startswith("ss2") or el.startswith("ss2"):
        return "Sim Settlements 2"
    if "heather" in pl or "heather" in el:
        return "Heather Casdin"
    if "ivy" in pl or "ivy" in el:
        return "Companion Ivy"
    if "lucy" in pl:
        return "Lucy MacLean"
    if "prometheus" in pl:
        return "The Prometheus Protocol"
    if "jadelotus" in pl:
        return "Operation Jade Lotus"
    return plugin_name.rsplit(".", 1)[0]


def _load_mod_strings_pair(plugin_path: Path, lang: str = "en") -> tuple[dict[int, str], dict[int, str]]:
    stem = plugin_path.stem.lower()
    ddir = plugin_path.parent
    str_out: dict[int, str] = {}
    dl_out: dict[int, str] = {}

    def _decode_blob(blob: bytes, is_dl: bool) -> dict[int, str]:
        res: dict[int, str] = {}
        if len(blob) < 8:
            return res
        cnt, _ = struct.unpack_from("<II", blob, 0)
        str_base = 8 + cnt * 8
        if str_base > len(blob):
            return res
        for i in range(cnt):
            sid, rel_off = struct.unpack_from("<II", blob, 8 + i * 8)
            p = str_base + rel_off
            if p >= len(blob):
                continue
            if is_dl:
                if p + 4 > len(blob):
                    continue
                slen = struct.unpack_from("<I", blob, p)[0]
                raw = blob[p + 4 : p + 4 + slen].rstrip(b"\x00")
            else:
                end = blob.find(b"\x00", p)
                raw = blob[p:end] if end != -1 else blob[p:]
            txt = raw.decode("utf-8", errors="ignore").strip()
            if txt:
                res[sid] = re.sub(r"\s+", " ", txt)
        return res

    sdir = ddir / "Strings"
    if sdir.is_dir():
        for cl in (lang, "en"):
            p_s = sdir / f"{plugin_path.stem}_{cl}.STRINGS"
            p_dl = sdir / f"{plugin_path.stem}_{cl}.DLSTRINGS"
            if p_s.is_file() and not str_out:
                try:
                    str_out = _decode_blob(p_s.read_bytes(), False)
                except OSError:
                    pass
            if p_dl.is_file() and not dl_out:
                try:
                    dl_out = _decode_blob(p_dl.read_bytes(), True)
                except OSError:
                    pass
            if str_out:
                return str_out, dl_out

    ba2_cand = ddir / f"{plugin_path.stem} - Main.ba2"
    if ba2_cand.is_file():
        want_s = {f"strings\\{stem}_{lang}.strings", f"strings\\{stem}_en.strings"}
        want_dl = {f"strings\\{stem}_{lang}.dlstrings", f"strings\\{stem}_en.dlstrings"}
        try:
            with ba2_cand.open("rb") as f:
                if f.read(4) == b"BTDX":
                    _, atype, fcnt, nt_off = struct.unpack("<I4sIQ", f.read(20))
                    if atype == b"GNRL" and fcnt <= 250000:
                        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(fcnt)]
                        f.seek(nt_off)
                        hit_s = None
                        hit_dl = None
                        for entry in entries:
                            nlen = struct.unpack("<H", f.read(2))[0]
                            fn = f.read(nlen).decode("utf-8", errors="ignore").replace("/", "\\").lower()
                            if fn in want_s and (hit_s is None or fn.endswith(f"_{lang}.strings")):
                                hit_s = entry
                            elif fn in want_dl and (hit_dl is None or fn.endswith(f"_{lang}.dlstrings")):
                                hit_dl = entry
                        for ent, is_dl in ((hit_s, False), (hit_dl, True)):
                            if ent is not None:
                                _, _, _, _, off, pk_sz, unpk_sz, _ = ent
                                f.seek(off)
                                raw = f.read(pk_sz if pk_sz > 0 else unpk_sz)
                                if pk_sz > 0:
                                    raw = zlib.decompress(raw)
                                parsed = _decode_blob(raw, is_dl)
                                if is_dl:
                                    dl_out = parsed
                                else:
                                    str_out = parsed
        except Exception:
            pass
    return str_out, dl_out


def _scan_mod_plugin_qust(plugin_path: Path, mod_idx: int | None) -> list[dict]:
    """Scans ONLY the top-level QUST group of an installed mod .esp/.esm/.esl in < 10ms."""
    found: list[dict] = []
    try:
        with plugin_path.open("rb") as f:
            hdr = f.read(24)
            if len(hdr) < 24 or hdr[:4] != b"TES4":
                return found
            tes4_dsz, tes4_flags = struct.unpack_from("<II", hdr, 4)
            is_localized = bool(tes4_flags & 0x00000080)
            is_esl = plugin_path.suffix.lower() == ".esl" or bool(tes4_flags & 0x00000200)
            tes4_body = f.read(tes4_dsz)
            masters: list[str] = []
            tpos = 0
            tlen = len(tes4_body)
            while tpos + 6 <= tlen:
                tst = tes4_body[tpos : tpos + 4]
                tsz = struct.unpack_from("<H", tes4_body, tpos + 4)[0]
                tpos += 6
                if tpos + tsz > tlen:
                    break
                if tst == b"MAST":
                    mname = tes4_body[tpos : tpos + tsz].rstrip(b"\x00").decode("utf-8", errors="ignore").strip().lower()
                    if mname:
                        masters.append(mname)
                tpos += tsz
            while True:
                ghdr = f.read(24)
                if len(ghdr) < 24:
                    break
                rtype = ghdr[:4]
                if rtype != b"GRUP":
                    dsz = struct.unpack_from("<I", ghdr, 4)[0]
                    f.seek(dsz, 1)
                    continue
                gsz, label, gtype = struct.unpack_from("<I4sI", ghdr, 4)
                if gsz < 24:
                    break
                if gtype != 0 or label != b"QUST":
                    f.seek(gsz - 24, 1)
                    continue
                # Found QUST top-level group! Read only this slice into RAM.
                qust_buf = f.read(gsz - 24)
                break
            else:
                return found
    except OSError:
        return found

    if not qust_buf:
        return found

    str_map, dl_map = _load_mod_strings_pair(plugin_path, lang="en") if is_localized else ({}, {})
    pos = 0
    end = len(qust_buf)

    while pos + 24 <= end:
        rt = qust_buf[pos : pos + 4]
        if rt == b"GRUP":
            gsz = struct.unpack_from("<I", qust_buf, pos + 4)[0]
            if gsz < 24:
                break
            # Skip Quest Dialog Topic children groups (gtype == 7) to stay ultra-fast!
            gtype = struct.unpack_from("<I", qust_buf, pos + 12)[0]
            if gtype == 7:
                pos += gsz
                continue
            pos += 24
            continue
        dsz, flags, fid = struct.unpack_from("<III", qust_buf, pos + 4)
        rec_end = pos + 24 + dsz
        if rec_end > end:
            break
        if rt == b"QUST" and dsz > 0:
            payload = qust_buf[pos + 24 : rec_end]
            if (flags & 0x00040000) and len(payload) > 4:
                try:
                    payload = zlib.decompress(payload[4:])
                except Exception:
                    payload = b""
            edid = ""
            full = ""
            stages: dict[str, str] = {}
            cur_stage = None
            objectives: dict[str, str] = {}
            cur_obj = None
            aliases: dict[str, str] = {}
            cur_alias_id = None
            spos = 0
            plen = len(payload)

            while spos + 6 <= plen:
                st = payload[spos : spos + 4]
                ssz = struct.unpack_from("<H", payload, spos + 4)[0]
                spos += 6
                if st == b"XXXX" and ssz == 4 and spos + 10 <= plen:
                    rsz = struct.unpack_from("<I", payload, spos)[0]
                    spos += 4
                    st = payload[spos : spos + 4]
                    spos += 6
                    ssz = rsz
                if spos + ssz > plen:
                    break
                raw = payload[spos : spos + ssz]
                if st == b"EDID":
                    edid = raw.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                elif st == b"FULL" and not full and ssz >= 2:
                    if is_localized and ssz == 4:
                        full = str_map.get(struct.unpack_from("<I", raw, 0)[0], "")
                    else:
                        full = raw.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                elif st == b"INDX" and ssz >= 2:
                    cur_stage = struct.unpack_from("<H", raw, 0)[0]
                elif st == b"CNAM" and cur_stage is not None and ssz >= 2:
                    if is_localized and ssz == 4:
                        sid = struct.unpack_from("<I", raw, 0)[0]
                        ltxt = dl_map.get(sid, "") or str_map.get(sid, "")
                    else:
                        ltxt = raw.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                    if ltxt and str(cur_stage) not in stages:
                        stages[str(cur_stage)] = re.sub(r"\s+", " ", ltxt)[:280]
                elif st == b"QOBJ" and ssz == 2:
                    cur_obj = struct.unpack_from("<H", raw, 0)[0]
                elif st == b"NNAM" and cur_obj is not None and ssz >= 2:
                    if is_localized and ssz == 4:
                        otxt = str_map.get(struct.unpack_from("<I", raw, 0)[0], "")
                    else:
                        otxt = raw.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                    if otxt:
                        objectives[str(cur_obj)] = re.sub(r"\s+", " ", otxt)
                elif st in (b"ALST", b"ALLS") and ssz == 4:
                    cur_alias_id = struct.unpack_from("<I", raw, 0)[0]
                elif st == b"ALID" and cur_alias_id is not None:
                    al_name = raw.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                    if al_name and cur_alias_id <= 80:
                        aliases[str(cur_alias_id)] = al_name
                    cur_alias_id = None
                spos += ssz

            if (full or objectives) and edid and "pipercompanion" not in edid.lower():
                orig_mod = (fid >> 24) & 0xFF
                owner_plugin = masters[orig_mod] if orig_mod < len(masters) else plugin_path.name.lower()
                if owner_plugin in OFFICIAL_QUEST_ESMS:
                    pos = rec_end
                    continue
                clean_title = full or re.sub(r"([a-z])([A-Z])", r"\1 \2", edid.replace("_", " ")).strip()
                raw_low24 = fid & 0x00FFFFFF
                is_self = owner_plugin == plugin_path.name.lower()
                local_fid = (raw_low24 & 0x00000FFF) if (is_self and is_esl) else raw_low24
                qrec = {
                    "plugin": plugin_path.name,
                    "owner_plugin": owner_plugin,
                    "raw_low24": raw_low24,
                    "fid": local_fid,
                    "edid": edid,
                    "title": clean_title,
                    "category": _classify_mod_source(owner_plugin, edid),
                    "objectives": objectives,
                    "stages": stages,
                    "aliases": aliases,
                    "is_esl": is_esl if is_self else False,
                    "mod_idx": mod_idx,
                }
                found.append(qrec)
        pos = rec_end
    return found


def load_quest_database() -> dict[str, dict]:
    global _QUEST_DB, _ALL_QUEST_LIST
    if _QUEST_DB is not None:
        return _QUEST_DB
    _QUEST_DB = {}
    if QUEST_DB_FILE.is_file():
        try:
            _QUEST_DB = json.loads(QUEST_DB_FILE.read_text(encoding="utf-8"))
        except Exception:
            _QUEST_DB = {}

    try:
        from fo4_resolver import _discover_data_dirs, _read_load_order_maps

        data_dirs = _discover_data_dirs()
        available_plugins: dict[str, Path] = {}
        for ddir in data_dirs:
            if not ddir.is_dir():
                continue
            for item in ddir.iterdir():
                if not item.is_file():
                    continue
                suf = item.suffix.lower()
                nl = item.name.lower()
                if suf not in (".esp", ".esm", ".esl") or nl in OFFICIAL_QUEST_ESMS or nl in available_plugins:
                    continue
                try:
                    if item.stat().st_size > 400 * 1024 * 1024:
                        continue
                except OSError:
                    continue
                available_plugins[nl] = item

        full_order, light_order = _read_load_order_maps(data_dirs, available_plugins)
        ordered_items = sorted(
            available_plugins.items(),
            key=lambda kv: (0, full_order[kv[0]], kv[0])
            if kv[0] in full_order
            else ((1, light_order[kv[0]], kv[0]) if kv[0] in light_order else (2, 0, kv[0])),
        )
        mod_q_count = 0
        mod_plugins_with_quests: set[str] = set()
        for nl, item in ordered_items:
            midx = full_order.get(nl)
            for qrec in _scan_mod_plugin_qust(item, midx):
                owner_pl = str(qrec.pop("owner_plugin", nl)).lower()
                raw_low24 = int(qrec.pop("raw_low24", qrec["fid"]))
                owner_is_esl = (owner_pl in light_order) or (owner_pl == nl and bool(qrec.get("is_esl")))
                local_fid = (raw_low24 & 0x00000FFF) if owner_is_esl else (raw_low24 & 0x00FFFFFF)
                owner_midx = full_order.get(owner_pl)
                owner_fe_idx = light_order.get(owner_pl)
                qrec["fid"] = local_fid
                qrec["is_esl"] = owner_is_esl
                qrec["mod_idx"] = owner_midx

                key = f"{owner_pl}:{local_fid}"
                if key in _QUEST_DB:
                    existing = _QUEST_DB[key]
                    if not existing.get("title") and qrec.get("title"):
                        existing["title"] = qrec["title"]
                    existing.setdefault("objectives", {}).update(qrec.get("objectives") or {})
                    existing.setdefault("stages", {}).update(qrec.get("stages") or {})
                    existing.setdefault("aliases", {}).update(qrec.get("aliases") or {})
                    target_rec = existing
                else:
                    _QUEST_DB[key] = qrec
                    target_rec = qrec
                    mod_q_count += 1
                mod_plugins_with_quests.add(nl)

                _MOD_QUEST_BY_FID.setdefault(f"low:{local_fid}", target_rec)
                if owner_is_esl:
                    _MOD_QUEST_BY_FID.setdefault(f"esl:{local_fid & 0xFFF}", target_rec)
                    if owner_fe_idx is not None and 0 <= owner_fe_idx <= 0xFFF:
                        u32_esl = 0xFE000000 | ((owner_fe_idx & 0xFFF) << 12) | (local_fid & 0xFFF)
                        s32_esl = u32_esl - 0x100000000 if u32_esl >= 0x80000000 else u32_esl
                        _MOD_QUEST_BY_FID[str(u32_esl)] = target_rec
                        _MOD_QUEST_BY_FID[str(s32_esl)] = target_rec
                elif owner_midx is not None and 0 < owner_midx < 0xFE:
                    u32 = ((owner_midx & 0xFF) << 24) | (local_fid & 0x00FFFFFF)
                    s32 = u32 - 0x100000000 if u32 >= 0x80000000 else u32
                    _MOD_QUEST_BY_FID[str(u32)] = target_rec
                    _MOD_QUEST_BY_FID[str(s32)] = target_rec
        if mod_q_count > 0:
            print(
                f"[QuestAwareness] Indexed {mod_q_count} modded quests from {len(mod_plugins_with_quests)} plugin(s).",
                flush=True,
            )
    except Exception:
        pass

    _ALL_QUEST_LIST = list(_QUEST_DB.values())
    return _QUEST_DB


def _lookup_quest_record(pcode: int, raw_fid: int) -> dict | None:
    db = load_quest_database()
    if pcode in PLUGIN_CODE_MAP:
        pname = PLUGIN_CODE_MAP[pcode]
        local_fid = raw_fid & 0x00FFFFFF
        hit = db.get(f"{pname}:{local_fid}")
        if hit:
            return hit
    # Dynamic full FormID from GetCurrentPackage().GetOwningQuest()
    if str(raw_fid) in _MOD_QUEST_BY_FID:
        return _MOD_QUEST_BY_FID[str(raw_fid)]
    u32 = raw_fid & 0xFFFFFFFF
    if str(u32) in _MOD_QUEST_BY_FID:
        return _MOD_QUEST_BY_FID[str(u32)]
    mod_byte = (u32 >> 24) & 0xFF
    low24 = u32 & 0x00FFFFFF
    if mod_byte == 0:
        return db.get(f"fallout4.esm:{low24}")
    if mod_byte == 0xFE:
        esl_hit = _MOD_QUEST_BY_FID.get(f"esl:{u32 & 0xFFF}")
        if esl_hit:
            return esl_hit
    return _MOD_QUEST_BY_FID.get(f"low:{low24}")


def find_quest_by_text(text: str) -> dict | None:
    """Fuzzy-matches any known Vanilla, DLC, or installed Modded quest mentioned by title/EDID in text."""
    load_quest_database()
    low = (text or "").lower().strip()
    if len(low) < 3:
        return None
    best: dict | None = None
    best_len = 0
    for q in _ALL_QUEST_LIST:
        t_clean = _clean_engine_tags(q.get("title", "")).lower()
        edid_low = (q.get("edid") or "").lower()
        if len(t_clean) >= 4 and t_clean in low and len(t_clean) > best_len:
            best = q
            best_len = len(t_clean)
        elif len(edid_low) >= 5 and edid_low in low and len(edid_low) > best_len:
            best = q
            best_len = len(edid_low)
    return best


def enrich_active_quests(
    quests_raw: list[dict] | None,
    current_location: str,
    nearest_landmark: str,
    resolve_fid_fn: Callable[[int | None, str], str],
) -> tuple[list[dict], str]:
    """Resolves raw Papyrus quest telemetry into rich structured quest progression & detects Location <-> Quest matches."""
    global _LAST_PRIMARY_QUEST_SIG
    load_quest_database()
    enriched: list[dict] = []
    loc_blob = f"{current_location or ''} {nearest_landmark or ''}".lower()
    loc_tokens = {
        w
        for w in re.findall(r"[a-z0-9]{4,}", loc_blob)
        if w not in ("outside", "near", "interior", "commonwealth", "wasteland", "building", "station", "plant", "downtown", "north", "south", "east", "west")
    }

    for item in quests_raw or []:
        if not isinstance(item, dict):
            continue
        pcode = int(item.get("p", 0))
        fid = int(item.get("fid", 0))
        qrec = _lookup_quest_record(pcode, fid)
        if not qrec:
            continue

        is_tracked = bool(item.get("act", False))
        cur_stage = int(item.get("st", 0))
        active_obj_ids = [int(x) for x in (item.get("objs") or []) if str(x).lstrip("-").isdigit()]
        raw_alocs = item.get("alocs") or {}

        alias_map_def = qrec.get("aliases") or {}
        alias_resolved_names: dict[str, str] = {}
        alias_loc_values: list[str] = []
        if isinstance(raw_alocs, dict):
            for al_id_str, loc_fid_val in raw_alocs.items():
                loc_label = resolve_fid_fn(int(loc_fid_val), "")
                if loc_label:
                    alias_loc_values.append(loc_label)
                    al_name = alias_map_def.get(str(al_id_str))
                    if al_name:
                        alias_resolved_names[al_name] = loc_label

        title = _clean_engine_tags(qrec.get("title", ""), alias_resolved_names)
        objectives_dict = qrec.get("objectives") or {}
        stages_dict = qrec.get("stages") or {}

        cur_objectives: list[str] = []
        for oid in active_obj_ids:
            raw_otxt = objectives_dict.get(str(oid), "")
            if raw_otxt:
                cur_objectives.append(_clean_engine_tags(raw_otxt, alias_resolved_names))

        # Find latest completed journal log <= cur_stage
        journal_entry = ""
        stage_nums = sorted(int(k) for k in stages_dict.keys() if k.isdigit())
        past_stages = [s for s in stage_nums if s <= cur_stage] if cur_stage > 0 else stage_nums[:1]
        if past_stages:
            journal_entry = _clean_engine_tags(stages_dict.get(str(past_stages[-1]), ""), alias_resolved_names)

        # Next step hint from next objective or next stage in QUST record
        next_hint = ""
        obj_nums = sorted(int(k) for k in objectives_dict.keys() if k.isdigit())
        if active_obj_ids and obj_nums:
            max_cur_obj = max(active_obj_ids)
            future_objs = [o for o in obj_nums if o > max_cur_obj]
            if future_objs:
                next_hint = _clean_engine_tags(objectives_dict.get(str(future_objs[0]), ""), alias_resolved_names)
        if not next_hint and cur_stage > 0 and stage_nums:
            future_stages = [s for s in stage_nums if s > cur_stage]
            if future_stages:
                next_hint = _clean_engine_tags(stages_dict.get(str(future_stages[0]), ""), alias_resolved_names)

        # Skip silent unstarted quests that have neither tracked status nor active objectives
        if not is_tracked and not cur_objectives and cur_stage <= 0:
            continue

        # Check Quest <-> Current Location match!
        quest_text_blob = f"{title} {' '.join(cur_objectives)} {' '.join(alias_loc_values)} {journal_entry}".lower()
        loc_match = False
        if loc_tokens:
            matched_words = [w for w in loc_tokens if len(w) >= 5 and w in quest_text_blob]
            if matched_words:
                loc_match = True
        for al_loc in alias_loc_values:
            if al_loc and len(al_loc) >= 4 and al_loc.lower() in loc_blob:
                loc_match = True

        enriched.append(
            {
                "edid": qrec.get("edid", ""),
                "title": title,
                "category": qrec.get("category", "Commonwealth Quest"),
                "plugin": qrec.get("plugin", "Fallout4.esm"),
                "is_tracked": is_tracked,
                "stage": cur_stage,
                "current_objectives": cur_objectives,
                "journal_entry": journal_entry,
                "next_step_hint": next_hint,
                "target_locations": alias_loc_values[:3],
                "matches_current_location": loc_match,
            }
        )

    # Also support user's optional pinned quest from companion.ini / Studio
    try:
        pinned = str(personas.current().get("pinned_quest") or "").strip()
        if pinned and not any(pinned.lower() in q["title"].lower() for q in enriched):
            pq = find_quest_by_text(pinned)
            if pq:
                all_objs = [_clean_engine_tags(v) for v in list((pq.get("objectives") or {}).values())[:2]]
                enriched.insert(
                    0,
                    {
                        "edid": pq.get("edid", ""),
                        "title": _clean_engine_tags(pq.get("title", pinned)),
                        "category": pq.get("category", "Pinned Quest"),
                        "plugin": pq.get("plugin", ""),
                        "is_tracked": True,
                        "stage": 0,
                        "current_objectives": all_objs,
                        "journal_entry": "",
                        "next_step_hint": "",
                        "target_locations": [],
                        "matches_current_location": False,
                    },
                )
    except Exception:
        pass

    # Sort: location-matched tracked quests first, then Pip-Boy tracked (`is_tracked`), then quests with objectives
    enriched.sort(
        key=lambda q: (
            1 if (q["is_tracked"] and q["matches_current_location"]) else 0,
            1 if q["is_tracked"] else 0,
            1 if q["matches_current_location"] else 0,
            len(q["current_objectives"]),
        ),
        reverse=True,
    )
    enriched = enriched[:5]

    progress_note = ""
    if enriched:
        top = enriched[0]
        sig = f"{top['edid']}:{top['stage']}:{'|'.join(top['current_objectives'])}"
        if _LAST_PRIMARY_QUEST_SIG and sig != _LAST_PRIMARY_QUEST_SIG:
            obj_part = f" — Objective: {top['current_objectives'][0]}" if top["current_objectives"] else ""
            progress_note = f"Quest update on '{top['title']}' ({top['category']}){obj_part}"
        _LAST_PRIMARY_QUEST_SIG = sig

    return enriched, progress_note


# ==============================================================================
# LIVE DUAL-WIKI SEARCH ENGINE (Sim Settlements 2 Wiki + Fallout Wiki) + CACHE
# ==============================================================================


def _get_wiki_db_path() -> Path:
    try:
        WIKI_CACHE_DB.parent.mkdir(parents=True, exist_ok=True)
        return WIKI_CACHE_DB
    except OSError:
        fb = Path.home() / ".piper_ai_bridge" / "state" / "wiki_cache_en.sqlite"
        fb.parent.mkdir(parents=True, exist_ok=True)
        return fb


def _cache_get(cache_key: str) -> str | None:
    try:
        with sqlite3.connect(_get_wiki_db_path()) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS wiki_cache (k TEXT PRIMARY KEY, title TEXT, summary TEXT, ts REAL)"
            )
            row = conn.execute("SELECT summary, ts FROM wiki_cache WHERE k = ?", (cache_key,)).fetchone()
            if row and (time.time() - float(row[1])) < WIKI_TTL_SECONDS:
                return str(row[0])
    except Exception:
        pass
    return None


def _cache_put(cache_key: str, title: str, summary: str) -> None:
    try:
        with sqlite3.connect(_get_wiki_db_path()) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS wiki_cache (k TEXT PRIMARY KEY, title TEXT, summary TEXT, ts REAL)"
            )
            conn.execute(
                "INSERT OR REPLACE INTO wiki_cache (k, title, summary, ts) VALUES (?, ?, ?, ?)",
                (cache_key, title, summary, time.time()),
            )
            conn.commit()
    except Exception:
        pass


def should_search_wiki(player_text: str, active_quests: list[dict], rag_docs: list[dict]) -> bool:
    cfg = personas.current()
    if not cfg.get("enable_wiki_search", True):
        return False
    low = (player_text or "").strip().lower()
    if len(low) < 6:
        return False
    if any(p in low for p in _PERSONAL_SMALLTALK_WORDS) and not any(h in low for h in _QUEST_HELP_PHRASES):
        return False
    if any(h in low for h in _QUEST_HELP_PHRASES):
        return True
    if any(k in low for k in _SS2_KEYWORDS):
        # Even if basic Jake card exists, if they ask about a specific SS2 quest, step, plot, or character, fetch SS2 Wiki!
        if "?" in player_text or any(w in low for w in ("quest", "where", "how", "plot", "hub", "asam", "chapter", "gunner", "lily", "old paul", "aiden")):
            return True
    if find_quest_by_text(low) is not None:
        return True
    for aq in active_quests or []:
        t_low = aq.get("title", "").lower()
        if t_low and len(t_low) >= 4 and t_low in low:
            return True
    # Fallback: user asks an explicit Fallout lore/gameplay question ("where can I find...", "how does ... work") not strongly matched in Piper's personal RAG
    if "?" in player_text and any(w in low for w in ("where is", "where can i", "how to", "who is", "what is")):
        only_default_card = len(rag_docs) == 1 and rag_docs[0].get("id") == "piper_identity_and_blue"
        if only_default_card or not rag_docs:
            return True
    return False


def _build_wiki_search_target(player_text: str, active_quests: list[dict]) -> tuple[str, bool]:
    """Determines the cleanest search query and whether Sim Settlements 2 Wiki should be queried first."""
    low = player_text.lower()
    is_ss2 = any(k in low for k in _SS2_KEYWORDS)

    # 1. Did the player name a known SS2 quest directly, or a quest from quest_db / installed ESPs?
    ss2_named_quests = (
        ("hub of the problem", "Hub of the Problem"),
        ("where there's smoke", "Where There's Smoke"),
        ("who can? asam", "Who Can? ASAM!"),
        ("scavvers delight", "Scavver's Delight"),
        ("memory lane", "Memory Lane"),
        ("dark horizons", "Dark Horizons"),
        ("gunner outbreak", "Gunner Outbreak"),
        ("if i had a hammer", "If I Had a Hammer"),
        ("plotting the future", "Plotting the Future"),
        ("new plots on the block", "New Plots on the Block"),
        ("state of war", "State of War"),
    )
    for kw_q, canon_q in ss2_named_quests:
        if kw_q in low:
            return canon_q, True

    named_q = find_quest_by_text(player_text)
    if named_q:
        if named_q.get("category") == "Sim Settlements 2":
            is_ss2 = True
        return _clean_engine_tags(named_q["title"]), is_ss2

    # 1b. Did the player explicitly ask "hint for <Topic>" / "help me with <Topic>"?
    m_for = re.search(
        r"(?:hint\s+(?:for|on|about)|help\s+(?:me\s+)?with|stuck\s+on|walkthrough\s+for)\s+([A-Za-z0-9' -]{4,48})",
        player_text,
        flags=re.I,
    )
    if m_for:
        cand = re.sub(r"\s+(?:with|in|from)\s+.*$", "", m_for.group(1), flags=re.I).strip()
        if cand.lower() not in ("this quest", "the quest", "our quest", "active quest", "current quest", "this mission"):
            return cand, is_ss2

    # 2. Is the player asking "what do I do next / give me a hint on this quest" regarding the active quest?
    generic_quest_ask = any(
        p in low
        for p in (
            "this quest",
            "active quest",
            "current quest",
            "our quest",
            "our mission",
            "do next",
            "what next",
            "what's next",
            "whats next",
            "next step",
            "hint",
            "stuck",
            "supposed to do",
            "where do we go",
            "where should we go",
        )
    )
    if generic_quest_ask and active_quests:
        if is_ss2:
            ss2_active = next((q for q in active_quests if q.get("category") == "Sim Settlements 2"), None)
            if ss2_active:
                return ss2_active["title"], True
        else:
            top_q = active_quests[0]
            if top_q.get("category") == "Sim Settlements 2":
                is_ss2 = True
            return top_q["title"], is_ss2

    # 3. Clean conversational filler words from player_text to form a sharp Wiki search term
    cleaned = re.sub(
        r"\b(hey|hi|piper|blue|can you|could you|tell me|give me|do you know|what do i|how do i|where is|where can i find|help me with|a hint for|in sim settlements 2|sim settlements 2|about|please)\b",
        " ",
        low,
    )
    cleaned = re.sub(r"[^\w\s'-]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) < 3 and active_quests:
        return active_quests[0]["title"], (active_quests[0].get("category") == "Sim Settlements 2" or is_ss2)
    return cleaned or player_text.strip(), is_ss2


def _fetch_ss2_wiki(search_term: str, timeout_s: float = 4.5) -> str:
    q_payload = {
        "query": f'{{ pages {{ search(query: "{search_term.replace(chr(34), " ")}") {{ results {{ id path locale title description }} }} }} }}'
    }
    req = urllib.request.Request(
        "https://wiki.simsettlements2.com/graphql",
        data=json.dumps(q_payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "PiperCompanionFO4/2.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="ignore"))
    hits = ((data.get("data") or {}).get("pages") or {}).get("search", {}).get("results") or []
    if not hits:
        return ""
    best = hits[0]
    locale = best.get("locale") or "en"
    quoted_path = urllib.parse.quote(str(best.get("path") or ""), safe="/")
    page_url = f"https://wiki.simsettlements2.com/{locale}/{quoted_path}"
    req_page = urllib.request.Request(page_url, headers={"User-Agent": "PiperCompanionFO4/2.0"})
    with urllib.request.urlopen(req_page, timeout=timeout_s) as presp:
        raw_html = presp.read().decode("utf-8", errors="ignore")
    m = re.search(r'<template[^>]*slot="contents"[^>]*>(.*?)</template>', raw_html, flags=re.S | re.I)
    body = m.group(1) if m else raw_html
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S | re.I)
    plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))).strip()
    plain = re.sub(r"^Spoiler Alert!\s*¶?\s*", "", plain, flags=re.I)
    if not plain:
        return ""
    title = best.get("title") or search_term
    desc = best.get("description") or ""
    header = f"[Sim Settlements 2 Wiki — {title}" + (f" ({desc})" if desc else "") + "]"
    return f"{header}: {plain[:1050]}"


def _clean_mediawiki_wikitext(wt: str) -> str:
    if not wt:
        return ""
    # Remove infoboxes/navboxes and file/image embeds
    out = re.sub(r"\{\{(?:Infobox|Navbox|Quotation|Transcript)[^}]*\}\}", " ", wt, flags=re.S | re.I)
    out = re.sub(r"\[\[(?:File|Image|Category):[^\]]+\]\]", " ", out, flags=re.I)
    # Convert [[Target|Label]] -> Label and [[Target]] -> Target
    out = re.sub(r"\[\[([^|\]]+\|)?([^\]]+)\]\]", r"\2", out)
    out = re.sub(r"\{\{[^{}]{1,80}\}\}", " ", out)
    out = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^/>]*/>|<[^>]+>", " ", out, flags=re.S | re.I)
    out = re.sub(r"'{2,}", "", out)
    return re.sub(r"\s+", " ", out).strip()


def _fetch_fallout_fandom_wiki(search_term: str, timeout_s: float = 4.5) -> str:
    q_str = search_term if "fallout" in search_term.lower() else f"{search_term} Fallout 4"
    params = urllib.parse.urlencode(
        {"action": "query", "list": "search", "srsearch": q_str, "srlimit": 3, "format": "json"}
    )
    req = urllib.request.Request(
        f"https://fallout.fandom.com/api.php?{params}",
        headers={"User-Agent": "PiperCompanionFO4/2.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        sr = json.loads(resp.read().decode("utf-8", errors="ignore"))
    hits = (sr.get("query") or {}).get("search") or []
    if not hits:
        return ""
    title = hits[0]["title"]
    p2 = urllib.parse.urlencode({"action": "parse", "page": title, "prop": "wikitext", "format": "json"})
    req2 = urllib.request.Request(
        f"https://fallout.fandom.com/api.php?{p2}",
        headers={"User-Agent": "PiperCompanionFO4/2.0"},
    )
    with urllib.request.urlopen(req2, timeout=timeout_s) as resp2:
        pdata = json.loads(resp2.read().decode("utf-8", errors="ignore"))
    wt = ((pdata.get("parse") or {}).get("wikitext") or {}).get("*", "")
    if not wt:
        return ""

    # Prefer Walkthrough / Quick walkthrough / Detailed walkthrough sections if present!
    walk_match = re.search(
        r"==+\s*(?:Quick walkthrough|Detailed walkthrough|Walkthrough)\s*==+(.*?)(?:\n==[^=]|\Z)",
        wt,
        flags=re.S | re.I,
    )
    intro_part = _clean_mediawiki_wikitext(wt[:1400])
    if walk_match:
        walk_part = _clean_mediawiki_wikitext(walk_match.group(1)[:2200])
        combined = f"{intro_part[:350]} | Walkthrough: {walk_part[:750]}"
    else:
        combined = intro_part[:1050]
    return f"[Fallout Wiki — {title}]: {combined}" if combined else ""


def lookup_wiki_notes(
    player_text: str,
    active_quests: list[dict],
    rag_docs: list[dict],
    on_before_network_fetch: Callable[[], None] | None = None,
) -> str:
    """Fetches Fallout Wiki or Sim Settlements 2 Wiki notes when helpful, playing Piper's filler bark on live lookups."""
    if not should_search_wiki(player_text, active_quests, rag_docs):
        return ""

    search_term, prefer_ss2 = _build_wiki_search_target(player_text, active_quests)
    cache_key = f"{'ss2' if prefer_ss2 else 'fo4'}:{search_term.lower().strip()}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    # About to perform live web request: play Piper's "Give me a sec while I check my notes..." bark!
    if on_before_network_fetch is not None:
        try:
            on_before_network_fetch()
        except Exception:
            pass

    result_txt = ""
    try:
        if prefer_ss2:
            result_txt = _fetch_ss2_wiki(search_term)
            if not result_txt:
                result_txt = _fetch_fallout_fandom_wiki(search_term)
        else:
            result_txt = _fetch_fallout_fandom_wiki(search_term)
            if not result_txt and any(k in player_text.lower() for k in ("plot", "sensor", "beacon", "stranger", "hardware")):
                result_txt = _fetch_ss2_wiki(search_term)
    except Exception as e:
        print(f"[WikiSearch] Live lookup note ({search_term}): {e}", flush=True)
        return ""

    if result_txt:
        _cache_put(cache_key, search_term, result_txt)
        print(f"[WikiSearch] Retrieved press notes for '{search_term}' ({len(result_txt)} chars).", flush=True)
    return result_txt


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
)


def _alias_fallback_en(alias_name: str) -> str:
    low = (alias_name or "").lower()
    if "workshop" in low or "settlement" in low:
        return "the settlement"
    if any(tok in low for tok in ("location", "dungeon", "site", "camp", "area")):
        return "that location"
    return "the target"


def sanitize_completed_quest_text(title: str, outcome: str) -> tuple[str, str]:
    """Cleans unresolved Fallout alias tokens and stale pre-turn-in reminders from completed quests."""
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
            lambda m: _alias_fallback_en(m.group(1)),
            o_clean,
            flags=re.IGNORECASE,
        )
        o_clean = _CAMEL_ALIAS_TOKEN_RE.sub(lambda m: _alias_fallback_en(m.group(0)), o_clean)
        o_clean = re.sub(r"<[Gg]lobal=[^>]+>", "", o_clean)
        o_clean = re.sub(r"<[^>]+>", "", o_clean)
        o_clean = re.sub(r"\s{2,}", " ", o_clean).strip()

        kept_sentences: list[str] = []
        for sent in re.split(r"(?<=[.!?])\s+", o_clean):
            s = sent.strip()
            if not s:
                continue
            if any(pat.search(s) for pat in _TURNIN_SENTENCE_PATTERNS):
                m_clause = re.match(r"^(?:Now that|Once)\s+(.+?),\s+(.+)$", s, flags=re.IGNORECASE)
                if m_clause:
                    head = m_clause.group(1).strip().rstrip(".,; ")
                    if head and not any(pat.search(head) for pat in _TURNIN_SENTENCE_PATTERNS):
                        head = head[0].upper() + head[1:]
                        kept_sentences.append(f"{head}.")
                continue
            kept_sentences.append(s)
        o_clean = " ".join(kept_sentences).strip()

    return t_clean, o_clean


def resolve_completed_quest(
    pcode: int,
    raw_fid: int,
    final_stage: int,
    loc_name: str = "",
    in_game_day: int = 0,
) -> dict | None:
    """Resolves a completed Fallout 4 quest and extracts its stage CNAM outcome text."""
    qrec = _lookup_quest_record(int(pcode), int(raw_fid))
    if not qrec:
        return None
    title = (qrec.get("title") or "").strip()
    if not title or len(title) < 2:
        return None

    stages_dict = qrec.get("stages") or {}
    outcome = ""
    if str(final_stage) in stages_dict:
        outcome = _clean_engine_tags(stages_dict[str(final_stage)], {})
    if not outcome and stages_dict:
        stage_nums = sorted(int(k) for k in stages_dict.keys() if str(k).isdigit())
        if stage_nums:
            cand = [s for s in stage_nums if s <= int(final_stage)]
            pick_stage = cand[-1] if cand else stage_nums[-1]
            outcome = _clean_engine_tags(stages_dict.get(str(pick_stage), ""), {})
    title, outcome = sanitize_completed_quest_text(title, outcome)
    if not title or len(title) < 2:
        return None
    if not outcome:
        outcome = f"Completed at stage {int(final_stage)}" if int(final_stage) > 0 else "Completed"

    quest_key = f"{int(pcode)}:{int(raw_fid) & 0xFFFFFF:06X}"
    return {
        "quest_key": quest_key,
        "title": title[:120],
        "category": (qrec.get("category") or "Quest").strip(),
        "stage": int(final_stage),
        "outcome": outcome[:220],
        "location": (loc_name or "").strip()[:80],
        "day": int(in_game_day or 0),
    }
