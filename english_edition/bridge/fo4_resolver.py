"""Fallout 4 FormID Resolver & Dynamic Mod Plugin Scanner for Vanilla (Non-F4SE) Papyrus Snapshots.

Extracts and caches display names and EditorIDs for LCTN, CELL, WRLD, WTHR, WEAP, ARMO,
NPC_, RACE, FURN, BOOK, ALCH, and MISC records from Fallout4.esm + installed mod plugins
(.esp / .esm / .esl, including Heather Casdin, Companion Ivy, Lucy MacLean, etc.),
and enriches raw Papyrus FormID snapshots into rich human-readable snapshots.
"""

import json
import os
import re
import struct
import zlib
from pathlib import Path

import personas
import quest_awareness

HERE = Path(__file__).parent
CACHE_FILE = HERE / "fo4_forms.json"
CUSTOM_LORE_FILE = HERE / "lore_kb" / "custom_lore.json"

ANIMAL_KEYWORDS = (
    "dog",
    "brahmin",
    "radroach",
    "mole rat",
    "molerat",
    "radscorpion",
    "deathclaw",
    "mirelurk",
    "yao guai",
    "bloatfly",
    "bloodbug",
    "stingwing",
    "radstag",
    "cat",
    "mutant hound",
    "fev hound",
    "gorilla",
)

WEATHER_CLASS_NAMES = {
    -1: "Changeable Wasteland Sky",
    0: "Clear & Sunny Sky",
    1: "Overcast Wasteland Sky",
    2: "Rainy Sky",
    3: "Dusty Overcast Sky",
}

# Built-in companion & notable NPC FormIDs (low 24-bit FormID -> Canonical Name)
KNOWN_COMPANION_LOW_FIDS: dict[int, str] = {
    0x000820: "Lucy MacLean",
    0x000821: "Lucy MacLean",
    0x00002F1E: "Piper Wright",
    0x00002F1F: "Piper Wright",
    0x00002F24: "Nick Valentine",
    0x00002F25: "Nick Valentine",
    0x00079249: "Cait",
    0x00079305: "Cait",
    0x00102249: "Curie",
    0x00027686: "MacCready",
    0x0002A8A7: "MacCready",
    0x000508EE: "Deacon",
    0x00050976: "Deacon",
    0x00022613: "Hancock",
    0x00022615: "Hancock",
    0x00027681: "Paladin Danse",
    0x0005DE4D: "Paladin Danse",
    0x0001CA7D: "Codsworth",
    0x0001D15C: "Dogmeat",
    0x0001D162: "Dogmeat",
    0x0003F2BB: "Strong",
    0x00019FD9: "Preston Garvey",
    0x0001A4D7: "Preston Garvey",
    0x000E210A: "X6-88",
    0x000E5B97: "X6-88",
}

KNOWN_MOD_COMPANION_LOW_FIDS: dict[int, str] = {
    0x000803: "Companion Ivy",
    0x000820: "Lucy MacLean",
    0x000821: "Lucy MacLean",
    0x00AB33: "Heather Casdin",
}

CANONICAL_MOD_COMPANION_NAMES = (
    "Companion Ivy",
    "Heather Casdin",
    "Lucy MacLean",
)

OFFICIAL_SKIP_PLUGINS = {
    "fallout4.esm",
    "dlcethethires.esm",
    "dlcultrahighresolution.esm",
}

SCAN_REC_TYPES = {
    b"NPC_",
    b"WEAP",
    b"ARMO",
    b"LCTN",
    b"CELL",
    b"WRLD",
    b"WTHR",
    b"FURN",
    b"BOOK",
    b"ALCH",
    b"MISC",
    b"AMMO",
    b"KEYM",
    b"NOTE",
    b"RACE",
}

JUNK_CELL_PREFIXES = (
    "copy",
    "packin",
    "holding",
    "dummy",
    "test",
    "temp",
    "virtual",
    "alias",
    "previs",
    "wilderness",
    "default",
    "unused",
    "warehouse",
    "aaa",
    "zzz",
)

_FORMS_DB: dict | None = None
_NPC_EXACT_DB: dict[str, str] = {}
_NPC_MOD_LOW24_DB: dict[int, str] = {}
_MOD_SCAN_DONE: bool = False
_MOD_COMPANION_FALLBACK_NAMES: list[str] = []
_AMBIGUOUS_ESL_LOW12: set[int] = set()
_AMBIGUOUS_MOD_LOW24: set[int] = set()
_BOOK_PERK_MAG_FIDS: set[int] = set()
_LAST_LOCATION: str = ""
_LAST_RAD_STORM: bool = False

_NON_COMPANION_EDID_TOKENS = (
    "raider",
    "enemy",
    "hostile",
    "boss",
    "turret",
    "corpse",
    "dead",
    "dummy",
    "test",
    "guard",
    "gunner",
    "ghoul",
    "mutant",
    "mirelurk",
    "roach",
    "dog",
    "brahmin",
    "clone",
    "holo",
    "armor",
    "weap",
    "quest",
)

_NON_COMPANION_NAME_TOKENS = (
    "hellfire",
    "torso",
    "helm",
    "helmet",
    "chestpiece",
    "pauldron",
    "gauntlet",
    "greaves",
    "leg",
    "arm",
    "armor",
    "armadura",
    "power armor",
    "servoarmadura",
    "shielding",
    "plating",
    "lining",
    "receiver",
    "barrel",
    "grip",
    "magazine",
    "scope",
    "muzzle",
    "pistol",
    "rifle",
    "shotgun",
    "launcher",
    "grenade",
    "mine",
)

_GENERIC_ACTOR_NAMES = {
    "",
    "human",
    "humano",
    "wastelander",
    "habitante del yermo",
    "settler",
    "colono",
    "colona",
    "player",
    "sole survivor",
    "único superviviente",
    "synth",
    "companion",
    "compañera",
    "compañero",
}


def _clean_edid_to_name(edid: str, plugin_name: str = "") -> str:
    """Converts a raw EditorID like 'llamaCompanionHeather' or 'IvyCompanionRef' into a clean readable name."""
    s = (edid or "").strip()
    if not s:
        return ""
    low_s = s.lower()
    low_p = (plugin_name or "").lower()
    is_non_comp_edid = any(tok in low_s for tok in _NON_COMPANION_EDID_TOKENS)
    if not is_non_comp_edid:
        if "heather" in low_s or "heather" in low_p:
            if any(k in low_s for k in ("heather", "companion", "llama", "casdin")):
                return "Heather Casdin"
        if "ivy" in low_s or "ivy" in low_p:
            if any(k in low_s for k in ("ivy", "companion", "synth", "follower")):
                return "Companion Ivy"
        if "lucy" in low_s and ("maclean" in low_s or "vault33" in low_s or "companion" in low_s):
            return "Lucy MacLean"
        if ("ss2" in low_s or "ss2" in low_p or "simsettlement" in low_p) and any(
            k in low_s for k in ("stranger", "jake")
        ):
            return "Jake"
    # Strip common technical prefixes/suffixes
    s = re.sub(r"^(?:llama|enc|dlc\d+|cc[a-z0-9]+_|aa+|zz+|_+|npc_|comp_|companion_)", "", s, flags=re.IGNORECASE)
    s = re.sub(r"(?:Ref|Base|Actor|NPC|Template|Companion|Follower|\d+)$", "", s, flags=re.IGNORECASE)
    # Split CamelCase and underscores
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    s = s.replace("_", " ").replace("-", " ").strip()
    return s if len(s) >= 3 else ""


def _sanitize_location_label(name: str, lang: str = "en") -> str:
    """Normalizes valid CamelCase/suffixed location EditorIDs and discards internal POI/developer EditorIDs."""
    s = (name or "").strip()
    if not s:
        return ""
    low = s.lower().strip()
    is_es = lang == "es"

    if low.startswith("glowingsea"):
        return "El Mar Resplandeciente" if is_es else "The Glowing Sea"

    direct_map = {
        "drumlindiner": ("Outside Drumlin Diner", "Exterior de Drumlin Diner"),
        "countycrossing": ("Outside County Crossing", "Exterior de County Crossing"),
        "nordhagenbeach": ("Outside Nordhagen Beach", "Exterior de Nordhagen Beach"),
        "oberlandstation": ("Outside Oberland Station", "Exterior de Oberland Station"),
        "tenpinesbluff": ("Outside Tenpines Bluff", "Exterior de Tenpines Bluff"),
        "relayoutpostzimonja": ("Outside Outpost Zimonja", "Exterior de Puesto avanzado Zimonja"),
        "naticksubstation": ("Outside Natick Power Substation", "Exterior de Subestación eléctrica de Natick"),
        "massfusioncontainmentshed": (
            "Outside Mass Fusion Containment Shed",
            "Exterior de Cobertizo de contención de Mass Fusion",
        ),
        "financialpostalsquare": ("Financial District", "Distrito financiero"),
        "beaconhillpublocation": ("Beacon Hill", "Beacon Hill"),
        "maldendrainagelocation": ("Malden Drainage", "Malden Drainage"),
        "parkview apartments location": ("Parkview Apartments", "Parkview Apartments"),
        "ufocrashsite": ("UFO Crash Site", "Lugar del accidente del OVNI"),
        "rickysoverpass": ("Ricky Dalton's Overpass", "Ricky Dalton's Overpass"),
        "ricky dalton's overpass (rr102)": ("Ricky Dalton's Overpass", "Ricky Dalton's Overpass"),
        "ms04northyhideout": ("Northy's Hideout", "Escondite de Northy"),
        "outside parsons poi": (
            "Outside Parsons State Insane Asylum",
            "Exterior del Manicomio estatal Parsons",
        ),
        "exterior de parsons poi": (
            "Outside Parsons State Insane Asylum",
            "Exterior del Manicomio estatal Parsons",
        ),
        "outside north end poi": ("North End", "North End"),
        "exterior de north end poi": ("North End", "North End"),
        "outside spectacle island poi": ("Spectacle Island", "Spectacle Island"),
        "exterior de spectacle island poi": ("Spectacle Island", "Spectacle Island"),
    }
    if low in direct_map:
        return direct_map[low][1] if is_es else direct_map[low][0]

    if low.startswith("somervilleplace"):
        return "Exterior de Somerville Place" if is_es else "Outside Somerville Place"
    if low.startswith("gnnext"):
        return "Exterior de Gunners Plaza" if is_es else "Outside Gunners Plaza"
    if low.startswith("fens") and " " not in low:
        return "The Fens"
    if low.startswith("backbayfence"):
        return "Back Bay"
    if low.startswith(("theaterdistrict", "theaterhub360", "theaterse")):
        return "Distrito de los teatros" if is_es else "Theater District"
    if re.match(r"^(?:outside|exterior de) south boston ext\b", low):
        return "South Boston"
    if re.match(r"^(?:outside|exterior de) waterfront ext\b", low):
        return "Muelle de Boston" if is_es else "Boston Waterfront"

    # Reject internal developer / POI / holding / quest-tracking EditorIDs
    if "_" in s:
        return ""
    if not low.startswith(("point", "poison", "poise", "poign")) and re.search(
        r"(?:^poi[a-z0-9]|\bpoi\d|\bpoi$|poi[a-z]+\d)", low
    ):
        return ""
    if re.match(
        r"^(?:persistalllocation|virtuallocation|ccvendorcell|swcorner|billysfridge|cgprewarnukefxlocationcell|warehouse traps location)$",
        low,
    ):
        return ""
    if re.search(
        r"(?:holding\s*(?:cell|location)$|dummy.*location|test\s*location|tracking\s*site|latimerambush|ambushcell|^dnprime\b|^dn\d|^mq\d|^ms\d|^bos\d|^rr\d|^min\d|^dlc\d|^re[a-z]+\d)",
        low,
    ):
        return ""
    if " " not in s:
        if (
            re.match(r"^[A-Za-z]+\d+[A-Za-z0-9]*$", s)
            and not re.match(r"^(?:Vault|Refugio)\d*$", s, re.IGNORECASE)
        ):
            return ""
        if re.search(r"(?:Location|Cell|Ext)$", s) and not low.startswith(("vault", "refugio")):
            return ""
    return s


def _sanitize_actor_label(name: str) -> str:
    """Discards raw technical NPC_/RACE EditorIDs such as BoS101POI_LvlViciousDog."""
    s = (name or "").strip()
    if not s:
        return ""
    low = s.lower()
    if "_" in s:
        return ""
    if re.search(r"(?:^poi(?!nt|son|se|gn)|\bpoi\b|lvl[a-z]|enc[a-z]|^bos\d|^mq\d|^ms\d|^dn\d|^rr\d|^re[a-z]+\d)", low):
        return ""
    if " " not in s and re.match(r"^[A-Za-z]+\d+[A-Za-z0-9]*$", s):
        return ""
    return s


def _is_plausible_companion_name(name: str) -> bool:
    s = (name or "").strip()
    if not s:
        return False
    low = s.lower()
    if low in _GENERIC_ACTOR_NAMES:
        return False
    if "_" in s or re.search(r"(?:\bpoi\b|^poi(?!nt|son|se|gn)|lvl[a-z]|enc[a-z])", low):
        return False
    for tok in _NON_COMPANION_NAME_TOKENS:
        if re.search(rf"\b{re.escape(tok)}\b", low):
            return False
    return True


def _is_plausible_notable_name(name: str) -> bool:
    s = _sanitize_actor_label(name)
    if not s or not _is_plausible_companion_name(s):
        return False
    if " " not in s and re.match(r"^[a-z].*[A-Z]", s):
        return False
    return True


def _sanitize_item_label(name: str) -> str:
    """Filters internal developer EditorIDs (e.g. DN054PowerArmorPaintJobPurchaseItem) from item names."""
    s = (name or "").strip()
    if not s:
        return ""
    low = s.lower()
    if "_" in s:
        return ""
    if " " not in s:
        if re.match(r"^(?:cc[a-z0-9]+|dn\d|mq\d|ms\d|bos\d|rr\d|min\d|dlc\d)", low):
            return ""
        if re.search(r"(?:purchaseitem|dummy|token|trigger)$", low):
            return ""
        if len(s) >= 20 and len(re.findall(r"[a-z][A-Z]", s)) >= 3:
            return ""
    return s


_VANILLA_PERK_MAG_LOW24: frozenset[int] = frozenset({
    0x08E737, 0x08E738, 0x08E739, 0x08E73A, 0x08E73B, 0x08E73C, 0x08E73D, 0x08E73E,
    0x08E73F, 0x08E740, 0x08E741, 0x08E742, 0x08E743, 0x08E744, 0x08E745, 0x08E746,
    0x08E747, 0x08E748, 0x08E749, 0x08E74A, 0x08E74B, 0x08E74C, 0x08E74D, 0x08E74E,
    0x08E74F, 0x08E750, 0x08E751, 0x08E75E, 0x092A63, 0x092A64, 0x092A65, 0x092A66,
    0x092A67, 0x092A68, 0x092A69, 0x092A6A, 0x092A6D, 0x092A6F, 0x092A70, 0x092A71,
    0x092A72, 0x092A78, 0x092A79, 0x092A7A, 0x092A7B, 0x092A7C, 0x092A7D, 0x092A7E,
    0x092A7F, 0x092A80, 0x092A83, 0x092A87, 0x092A88, 0x092A89, 0x092A8A, 0x092A8B,
    0x092A8C, 0x092A8D, 0x092A8E, 0x092A8F, 0x094734, 0x094735, 0x094736, 0x09473E,
    0x135F03, 0x135F04, 0x135F05, 0x135F06, 0x135F07, 0x135F0A, 0x135F0D, 0x135F0E,
    0x16969A, 0x16969B, 0x16969C, 0x16969D, 0x16969E, 0x16969F, 0x1696A0, 0x1696A1,
    0x1696A2, 0x1696A3, 0x1696A4, 0x1696A5, 0x1696A6, 0x1696A7, 0x180A24, 0x180A2A,
    0x180A36, 0x184D8B, 0x184D9B, 0x184DA1, 0x184DA5, 0x184DA7, 0x184DB2, 0x184DB7,
    0x184DB9, 0x184DC0, 0x184DC4, 0x184DC6, 0x185CBA, 0x185CBD, 0x185CBF, 0x185CC2,
    0x185CC4, 0x185CCA, 0x185CCD, 0x185CD1, 0x185CD8, 0x185CDD, 0x185CE2, 0x185CEE,
    0x1C1418, 0x1C2E24, 0x1C2E26, 0x1C2E28, 0x1C63ED, 0x1D1CD6, 0x1D1F53, 0x1D1F55,
})

_PERK_MAGAZINE_TITLES = (
    "grognak",
    "guns and bullets",
    "live & love",
    "live and love",
    "tesla science",
    "astoundingly awesome",
    "u.s. covert operations",
    "covert operations",
    "tumblers today",
    "wasteland survival",
    "massachusetts surgical",
    "surgical journal",
    "tales of a junktown jerky",
    "junktown jerky",
    "unstoppables",
    "hot rodder",
    "la coiffe",
    "picket fences",
    "taboo tattoos",
    "total hack",
    "robco fun",
    "islander's almanac",
    "islanders almanac",
    "scav!",
    "armas y balas",
    "vive y ama",
    "vida y amor",
    "ciencia tesla",
    "historias asombrosamente",
    "manual de operaciones encubiertas",
    "guía de supervivencia del yermo",
    "manual de supervivencia del yermo",
    "revista quirúrgica",
    "historias de un vendedor de cecina",
    "cuentos de un vendedor de carne",
    "los imparables",
    "coches clásicos",
    "diversión robco",
    "todo sobre cerraduras",
    "tatus tabú",
    "tatuajes tabú",
    "hackeo total",
    "almanaque del isleño",
    "¡carroñero!",
)


def _is_perk_magazine_item(fid: int | None, resolved_name: str = "") -> bool:
    """Returns True only for actual Fallout 4 skill/perk magazines, never regular notes or letters."""
    if fid:
        u32 = int(fid) & 0xFFFFFFFF
        mod_byte = (u32 >> 24) & 0xFF
        if u32 in _BOOK_PERK_MAG_FIDS:
            return True
        if mod_byte == 0 and (u32 & 0x00FFFFFF) in _VANILLA_PERK_MAG_LOW24:
            return True
        if mod_byte == 0xFE and (u32 & 0x00000FFF) in _BOOK_PERK_MAG_FIDS:
            return True
    low = (resolved_name or "").lower().strip()
    if not low:
        return False
    if low in ("vallas", "imparables"):
        return True
    return any(title in low for title in _PERK_MAGAZINE_TITLES)


def _parse_game_hour(game_hour_str: str) -> int:
    try:
        return max(0, min(23, int(str(game_hour_str).split(":")[0])))
    except (ValueError, IndexError):
        return 12


def _humanize_weather_label(raw: str, w_cls: int = 0, lang: str = "en", hour: int | None = None) -> tuple[str, bool]:
    """Maps raw WTHR EditorIDs & weather classifications into natural descriptions + rad-storm detection."""
    s = (raw or "").strip()
    low = s.lower()
    is_es = lang == "es"

    def _clear_label() -> str:
        if hour is not None and (hour < 6 or hour >= 20):
            return "Cielo nocturno despejado" if is_es else "Clear Night Sky"
        if hour is not None and (hour < 7 or hour >= 18):
            return "Cielo despejado" if is_es else "Clear Sky"
        return "Cielo soleado y despejado" if is_es else "Clear & Sunny Sky"

    if any(
        tok in low
        for tok in (
            "radstorm",
            "rad_storm",
            "radiation storm",
            "tormenta radiactiva",
            "gsradstorm",
            "glowingsea",
            "nukefx",
            "ghoulstorm",
            "rad_rain",
            "radrain",
            "nuclearstorm",
            "toxicstorm",
            "radfog",
            "gsfoggy",
            "toxicfog",
            "glowingfog",
            "gsovercast",
        )
    ):
        if "fog" in low or "niebla" in low:
            return ("Niebla radiactiva" if is_es else "Radioactive Fog", True)
        if "overcast" in low or "encapotado" in low:
            return ("Cielo radiactivo encapotado" if is_es else "Radioactive Overcast Sky", True)
        return ("Tormenta radiactiva verde" if is_es else "Green Radiation Storm", True)

    if any(tok in low for tok in ("thunder", "rainstorm", "heavyrain", "lightning", "tormenta")):
        return ("Tormenta intensa" if is_es else "Heavy Rainstorm", False)
    if "rain" in low or "lluvia" in low:
        return ("Lluvia en el Yermo" if is_es else "Rainy Wasteland Sky", False)
    if any(tok in low for tok in ("misty", "fog", "niebla", "bruma")):
        return ("Cielo con niebla y bruma" if is_es else "Foggy & Misty Sky", False)
    if any(tok in low for tok in ("dust", "sand", "polvo")):
        return ("Cielo polvoriento" if is_es else "Dusty Overcast Sky", False)
    if any(tok in low for tok in ("polluted", "smog", "ash", "contaminado")):
        return ("Cielo contaminado con calima" if is_es else "Polluted Hazy Sky", False)
    if any(tok in low for tok in ("overcast", "cloudy", "nublado", "encapotado")):
        return ("Cielo encapotado del Yermo" if is_es else "Overcast Wasteland Sky", False)
    if any(tok in low for tok in ("snow", "blizzard", "nieve")):
        return ("Cielo nevado" if is_es else "Snowy Sky", False)
    if any(tok in low for tok in ("clear", "sunny", "despejado", "soleado")):
        return (_clear_label(), False)
    fallback_w = "Cielo cambiante del Yermo" if is_es else "Changeable Wasteland Sky"
    class_fallback = _clear_label() if w_cls == 0 else WEATHER_CLASS_NAMES.get(w_cls, fallback_w)
    if any(tok in low for tok in ("neutral", "defaultweather", "diamondweather", "goodneighborweather")):
        return (class_fallback, False)

    if not s:
        return (class_fallback, False)
    if " " not in s and ("weather" in low or "wthr" in low or re.search(r"[a-z][A-Z]", s)):
        return (class_fallback, False)
    return (s, False)


def _load_plugin_strings_map(plugin_path: Path, lang: str = "en") -> dict[int, str]:
    """Loads localized .STRINGS IDs for localized .esm/.esp/.esl plugins (DLCs & mods)."""
    stem = plugin_path.stem.lower()
    ddir = plugin_path.parent
    out: dict[int, str] = {}

    def _parse_str_blob(blob: bytes) -> None:
        if len(blob) < 8:
            return
        cnt, _ = struct.unpack_from("<II", blob, 0)
        str_base = 8 + cnt * 8
        if str_base > len(blob):
            return
        for i in range(cnt):
            sid, rel_off = struct.unpack_from("<II", blob, 8 + i * 8)
            p = str_base + rel_off
            if p >= len(blob):
                continue
            end = blob.find(b"\x00", p)
            raw = blob[p:end] if end != -1 else blob[p:]
            txt = raw.decode("utf-8", errors="ignore").strip()
            if txt:
                out[sid] = txt

    # 1. Loose Data/Strings/<Plugin>_<lang>.STRINGS
    sdir = ddir / "Strings"
    if sdir.is_dir():
        for cand_lang in (lang, "en"):
            cand = sdir / f"{plugin_path.stem}_{cand_lang}.STRINGS"
            if cand.is_file():
                try:
                    _parse_str_blob(cand.read_bytes())
                    if out:
                        return out
                except OSError:
                    pass

    # 2. Packed BA2 (<Stem> - Main.ba2, <Stem>.ba2, or Fallout4 - Interface.ba2)
    target_names = {f"strings\\{stem}_{lang}.strings", f"strings\\{stem}_en.strings"}
    for ba2_cand in (
        ddir / f"{plugin_path.stem} - Main.ba2",
        ddir / f"{plugin_path.stem}.ba2",
        ddir / "Fallout4 - Interface.ba2",
    ):
        if not ba2_cand.is_file():
            continue
        try:
            with ba2_cand.open("rb") as f:
                if f.read(4) != b"BTDX":
                    continue
                _, atype, fcnt, nt_off = struct.unpack("<I4sIQ", f.read(20))
                if atype != b"GNRL" or fcnt > 200000:
                    continue
                entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(fcnt)]
                f.seek(nt_off)
                matched_entry = None
                for entry in entries:
                    nlen = struct.unpack("<H", f.read(2))[0]
                    fname = f.read(nlen).decode("utf-8", errors="ignore").replace("/", "\\").lower()
                    if fname == f"strings\\{stem}_{lang}.strings":
                        matched_entry = entry
                        break
                    if fname in target_names and matched_entry is None:
                        matched_entry = entry
                if matched_entry is not None:
                    _, _, _, _, off, pk_sz, unpk_sz, _ = matched_entry
                    f.seek(off)
                    raw = f.read(pk_sz if pk_sz > 0 else unpk_sz)
                    if pk_sz > 0:
                        raw = zlib.decompress(raw)
                    _parse_str_blob(raw)
                    if out:
                        return out
        except Exception:
            continue
    return out


def _parse_plugin_records(
    plugin_path: Path,
    mod_index: int | None,
    out_db: dict[str, str],
    lang: str = "en",
    fe_index: int | None = None,
) -> None:
    """Fast binary parser for Fallout 4 .esp/.esm/.esl files that extracts pre-OBTE FULL names, MapMarkers, WTHR, BOOK, and EDIDs."""
    try:
        data = plugin_path.read_bytes()
    except OSError:
        return
    n = len(data)
    if n < 24 or data[:4] != b"TES4":
        return

    tes4_dsz = struct.unpack_from("<I", data, 4)[0]
    tes4_flags = struct.unpack_from("<I", data, 8)[0]
    master_count = 0
    tpos = 24
    tend = min(n, 24 + tes4_dsz)
    while tpos + 6 <= tend:
        tst = data[tpos : tpos + 4]
        tsz = struct.unpack_from("<H", data, tpos + 4)[0]
        if tst == b"MAST":
            master_count += 1
        tpos += 6 + tsz

    is_esl = plugin_path.suffix.lower() == ".esl" or bool(tes4_flags & 0x00000200)
    strings_map = _load_plugin_strings_map(plugin_path, lang=lang) if (tes4_flags & 0x00000080) else {}

    pname_low = plugin_path.name.lower()
    if "heather" in pname_low and "Heather Casdin" not in _MOD_COMPANION_FALLBACK_NAMES:
        _MOD_COMPANION_FALLBACK_NAMES.append("Heather Casdin")
    if "ivy" in pname_low and "Companion Ivy" not in _MOD_COMPANION_FALLBACK_NAMES:
        _MOD_COMPANION_FALLBACK_NAMES.append("Companion Ivy")
    if "lucycompanion" in pname_low and "Lucy MacLean" not in _MOD_COMPANION_FALLBACK_NAMES:
        _MOD_COMPANION_FALLBACK_NAMES.append("Lucy MacLean")

    _walk_buf_pending_tplts: list[tuple[int, int, str]] = []
    local_npc_names: dict[int, str] = {}

    def _register_fid(fid: int, best_name: str, rtype: bytes = b"", is_perk_mag: bool = False) -> None:
        if not best_name:
            return
        if rtype == b"NPC_":
            local_npc_names[fid] = best_name
        orig_mod = (fid >> 24) & 0xFF
        is_owned = (pname_low == "fallout4.esm" and orig_mod == 0) or (orig_mod >= master_count)
        if not is_owned:
            return
        low24 = fid & 0x00FFFFFF
        low12 = fid & 0x00000FFF
        if is_esl:
            if fe_index is not None and 0 <= fe_index <= 0xFFF:
                full_esl_u32 = 0xFE000000 | ((fe_index & 0xFFF) << 12) | low12
                signed_esl = full_esl_u32 - 0x100000000 if full_esl_u32 >= 0x80000000 else full_esl_u32
                out_db[str(full_esl_u32)] = best_name
                out_db[str(signed_esl)] = best_name
                if rtype == b"NPC_":
                    _NPC_EXACT_DB[str(full_esl_u32)] = best_name
                    _NPC_EXACT_DB[str(signed_esl)] = best_name
                if is_perk_mag:
                    _BOOK_PERK_MAG_FIDS.add(full_esl_u32)
            if fe_index is None or not pname_low.startswith("cc"):
                esl_key = f"esl:{low12}"
                if low12 not in _AMBIGUOUS_ESL_LOW12:
                    prev_esl = out_db.get(esl_key)
                    if prev_esl and prev_esl.lower() != best_name.lower():
                        _AMBIGUOUS_ESL_LOW12.add(low12)
                        out_db.pop(esl_key, None)
                        _NPC_EXACT_DB.pop(esl_key, None)
                    else:
                        out_db[esl_key] = best_name
                        if rtype == b"NPC_":
                            _NPC_EXACT_DB[esl_key] = best_name
                if is_perk_mag and (fe_index is None or not (0 <= fe_index <= 0xFFF)):
                    _BOOK_PERK_MAG_FIDS.add(low12)
            return

        is_canonical_comp = rtype == b"NPC_" and best_name in CANONICAL_MOD_COMPANION_NAMES
        if pname_low == "fallout4.esm":
            out_db.setdefault(str(low24), best_name)
        else:
            norm_fid = 0x01000000 | low24
            norm_key = str(norm_fid)
            if is_canonical_comp:
                out_db[norm_key] = best_name
            else:
                if low24 not in _AMBIGUOUS_MOD_LOW24:
                    prev_norm = out_db.get(norm_key)
                    if prev_norm and prev_norm.lower() != best_name.lower():
                        _AMBIGUOUS_MOD_LOW24.add(low24)
                        out_db.pop(norm_key, None)
                    else:
                        out_db[norm_key] = best_name

        full_fid_u32 = None
        signed_fid = None
        if mod_index is not None and 0 < mod_index < 0xFE:
            full_fid_u32 = ((mod_index & 0xFF) << 24) | low24
            signed_fid = full_fid_u32 - 0x100000000 if full_fid_u32 >= 0x80000000 else full_fid_u32
            out_db[str(full_fid_u32)] = best_name
            out_db[str(signed_fid)] = best_name
            if is_perk_mag:
                _BOOK_PERK_MAG_FIDS.add(full_fid_u32)
        elif is_perk_mag:
            _BOOK_PERK_MAG_FIDS.add(low24)

        if rtype == b"NPC_":
            if orig_mod == 0 and pname_low == "fallout4.esm":
                _NPC_EXACT_DB[str(low24)] = best_name
            else:
                if is_canonical_comp or low24 not in _NPC_MOD_LOW24_DB:
                    _NPC_MOD_LOW24_DB[low24] = best_name
                if full_fid_u32 is not None and signed_fid is not None:
                    _NPC_EXACT_DB[str(full_fid_u32)] = best_name
                    _NPC_EXACT_DB[str(signed_fid)] = best_name

    def _walk_buf(buf: bytes, start: int, end: int) -> None:
        pos = start
        while pos + 24 <= end:
            rtype = buf[pos : pos + 4]
            if rtype == b"GRUP":
                gsz, label, gtype = struct.unpack_from("<I4sI", buf, pos + 4)
                if gsz < 24 or pos + gsz > end:
                    break
                # Skip top-level groups outside target types and skip Cell Temporary Children (gtype == 9)
                if (gtype == 0 and label not in SCAN_REC_TYPES) or gtype in (9, 10):
                    pos += gsz
                    continue
                _walk_buf(buf, pos + 24, pos + gsz)
                pos += gsz
                continue
            dsz, flags, fid = struct.unpack_from("<III", buf, pos + 4)
            rec_end = pos + 24 + dsz
            if rec_end > end:
                break
            if (rtype in SCAN_REC_TYPES or rtype == b"REFR") and dsz > 0:
                payload = buf[pos + 24 : rec_end]
                if flags & 0x00040000:  # Compressed record
                    if len(payload) > 4:
                        try:
                            payload = zlib.decompress(payload[4:])
                        except Exception:
                            payload = b""
                    else:
                        payload = b""

                if rtype == b"REFR":
                    base_fid = 0
                    full_val = ""
                    spos = 0
                    plen = len(payload)
                    while spos + 6 <= plen:
                        sub_t = payload[spos : spos + 4]
                        sub_sz = struct.unpack_from("<H", payload, spos + 4)[0]
                        spos += 6
                        if sub_t == b"XXXX" and sub_sz == 4 and spos + 10 <= plen:
                            real_sz = struct.unpack_from("<I", payload, spos)[0]
                            spos += 4
                            sub_t = payload[spos : spos + 4]
                            spos += 6
                            sub_sz = real_sz
                        if spos + sub_sz > plen:
                            break
                        if sub_t == b"NAME" and sub_sz == 4:
                            base_fid = struct.unpack_from("<I", payload, spos)[0]
                            if base_fid != 0x00000010:
                                break
                        elif sub_t == b"FULL" and not full_val:
                            raw_sub = payload[spos : spos + sub_sz]
                            if (tes4_flags & 0x00000080) and sub_sz == 4:
                                sid = struct.unpack_from("<I", raw_sub, 0)[0]
                                full_val = strings_map.get(sid, "")
                            elif sub_sz > 1 and (sub_sz != 4 or raw_sub.endswith(b"\x00")):
                                cand = raw_sub.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                                if len(cand) >= 2 and any(c.isalpha() for c in cand):
                                    full_val = cand
                        spos += sub_sz
                    if base_fid == 0x00000010 and full_val:
                        _register_fid(fid, full_val, b"REFR")
                else:
                    edid_val = ""
                    full_val = ""
                    shrt_val = ""
                    tplt_fid = 0
                    hit_obte = False
                    is_perk_mag = False
                    spos = 0
                    plen = len(payload)
                    while spos + 6 <= plen:
                        sub_t = payload[spos : spos + 4]
                        sub_sz = struct.unpack_from("<H", payload, spos + 4)[0]
                        spos += 6
                        if sub_t == b"XXXX" and sub_sz == 4 and spos + 10 <= plen:
                            real_sz = struct.unpack_from("<I", payload, spos)[0]
                            spos += 4
                            sub_t = payload[spos : spos + 4]
                            spos += 6
                            sub_sz = real_sz
                        if spos + sub_sz > plen:
                            break
                        if sub_t in (b"OBTE", b"OBTF", b"OBTS"):
                            hit_obte = True
                        elif sub_t == b"EDID":
                            edid_val = payload[spos : spos + sub_sz].rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                            if rtype == b"BOOK" and "perkmag" in edid_val.lower():
                                is_perk_mag = True
                        elif rtype == b"NPC_" and sub_t == b"TPLT" and sub_sz == 4:
                            tplt_fid = struct.unpack_from("<I", payload, spos)[0]
                        elif rtype == b"NPC_" and sub_t == b"SHRT" and not shrt_val and sub_sz > 1:
                            raw_shrt = payload[spos : spos + sub_sz]
                            if (tes4_flags & 0x00000080) and sub_sz == 4:
                                sid = struct.unpack_from("<I", raw_shrt, 0)[0]
                                shrt_val = strings_map.get(sid, "")
                            elif sub_sz != 4 or raw_shrt.endswith(b"\x00"):
                                cand = raw_shrt.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                                if len(cand) >= 2 and any(c.isalpha() for c in cand):
                                    shrt_val = cand
                        elif rtype == b"BOOK" and sub_t == b"DNAM" and sub_sz >= 1:
                            if payload[spos] & 0x10:
                                is_perk_mag = True
                        elif sub_t == b"FULL" and not full_val and not hit_obte and sub_sz > 1:
                            raw_sub = payload[spos : spos + sub_sz]
                            if (tes4_flags & 0x00000080) and sub_sz == 4:
                                sid = struct.unpack_from("<I", raw_sub, 0)[0]
                                full_val = strings_map.get(sid, "")
                            elif sub_sz != 4 or raw_sub.endswith(b"\x00"):
                                cand = raw_sub.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
                                if len(cand) >= 2 and any(c.isalpha() for c in cand):
                                    full_val = cand
                        spos += sub_sz

                    best_name = full_val or (shrt_val if rtype == b"NPC_" else "")
                    if rtype == b"WTHR" and not best_name and edid_val:
                        best_name, _ = _humanize_weather_label(edid_val, 0, lang=lang)
                    elif not best_name and rtype == b"NPC_":
                        if tplt_fid:
                            _walk_buf_pending_tplts.append((fid, tplt_fid, edid_val))
                        else:
                            best_name = _clean_edid_to_name(edid_val, plugin_path.name)
                    elif best_name and rtype == b"NPC_":
                        low_b = best_name.lower()
                        if low_b == "heather" and "heather" in pname_low:
                            best_name = "Heather Casdin"
                        elif low_b == "ivy" and "ivy" in pname_low:
                            best_name = "Companion Ivy"
                        elif low_b in ("the stranger", "jake", "jake evans") and ("ss2" in pname_low or "simsettlement" in pname_low):
                            best_name = "Jake"
                    elif not best_name and rtype == b"CELL" and edid_val:
                        low_e = edid_val.lower()
                        if (
                            "ext" in low_e
                            and not low_e.startswith(JUNK_CELL_PREFIXES)
                            and not re.search(
                                r"(?i)(?:^poi|poi\d|poi$|^dn\d|^mq\d|^ms\d|^re[a-z0-9]|^bos\d|^rr\d|^min\d|^dlc\d*poi|holding|dummy|test|packin|previs|wilderness)",
                                edid_val,
                            )
                        ):
                            stem_raw = re.sub(r"Ext(?:\d+|erior\d*)?$", "", edid_val, flags=re.IGNORECASE)
                            cleaned_c = _clean_edid_to_name(stem_raw, "")
                            if len(cleaned_c) >= 4:
                                best_name = f"Outside {cleaned_c}" if lang == "en" else f"Exterior de {cleaned_c}"

                    if rtype in (b"LCTN", b"CELL", b"WRLD") and best_name:
                        best_name = _sanitize_location_label(best_name, lang=lang)
                    elif rtype == b"NPC_" and best_name:
                        best_name = _sanitize_actor_label(best_name) or best_name

                    _register_fid(fid, best_name, rtype, is_perk_mag=is_perk_mag)
            pos = rec_end

    _walk_buf(data, 24 + tes4_dsz, n)

    if _walk_buf_pending_tplts:
        unresolved = list(_walk_buf_pending_tplts)
        for _pass in range(3):
            if not unresolved:
                break
            next_unresolved: list[tuple[int, int, str]] = []
            progressed = False
            for fid, tplt_fid, edid_val in unresolved:
                t_low24 = tplt_fid & 0x00FFFFFF
                cand = local_npc_names.get(tplt_fid, "")
                if not cand and (tplt_fid >> 24) == 0:
                    cand = _NPC_EXACT_DB.get(str(t_low24), "") or out_db.get(str(t_low24), "")
                if not cand:
                    cand = _NPC_EXACT_DB.get(str(tplt_fid), "")
                if not cand and mod_index is not None and 0 < mod_index < 0xFE:
                    remapped = ((mod_index & 0xFF) << 24) | t_low24
                    cand = _NPC_EXACT_DB.get(str(remapped), "")
                if cand:
                    clean_c = _sanitize_actor_label(cand) or cand
                    _register_fid(fid, clean_c, b"NPC_")
                    progressed = True
                else:
                    next_unresolved.append((fid, tplt_fid, edid_val))
            unresolved = next_unresolved
            if not progressed:
                break
        for fid, _tplt_fid, edid_val in unresolved:
            fallback_name = _sanitize_actor_label(_clean_edid_to_name(edid_val, plugin_path.name))
            if fallback_name:
                _register_fid(fid, fallback_name, b"NPC_")


def _discover_data_dirs() -> list[Path]:
    dirs: list[Path] = []
    try:
        from lip_sync import _discover_mod_sound_roots, _find_fo4_root

        fo4_root = _find_fo4_root()
        if fo4_root and (fo4_root / "Data").is_dir():
            dirs.append(fo4_root / "Data")
        for r in _discover_mod_sound_roots():
            if r.is_dir() and r not in dirs:
                dirs.append(r)
    except Exception:
        pass
    try:
        from setup_fo4_ini import discover_mo2_instance_dirs

        for inst_dir in discover_mo2_instance_dirs():
            ov = inst_dir / "overwrite"
            if ov.is_dir() and ov not in dirs:
                dirs.append(ov)
            mods_root = inst_dir / "mods"
            if mods_root.is_dir():
                for mod_sub in mods_root.iterdir():
                    if not mod_sub.is_dir():
                        continue
                    try:
                        if any(
                            f.is_file() and f.suffix.lower() in (".esp", ".esm", ".esl")
                            for f in mod_sub.iterdir()
                        ):
                            if mod_sub not in dirs:
                                dirs.append(mod_sub)
                    except OSError:
                        continue
    except Exception:
        pass
    for fallback in (
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data"),
        Path(r"C:\SteamLibrary\steamapps\common\Fallout 4\Data"),
        Path(r"D:\SteamLibrary\steamapps\common\Fallout 4\Data"),
    ):
        if fallback.is_dir() and fallback not in dirs:
            dirs.append(fallback)
    return dirs


def _is_light_plugin_file(
    plugin_name_low: str,
    data_dirs: list[Path],
    available_plugins: dict[str, Path] | None = None,
) -> bool:
    """Returns True if a plugin is .esl or has TES4 header flag 0x00000200 (loads in 0xFE, not 0x01..0xFD)."""
    if plugin_name_low.endswith(".esl"):
        return True
    if available_plugins and plugin_name_low in available_plugins:
        try:
            with available_plugins[plugin_name_low].open("rb") as f:
                hdr = f.read(12)
            if len(hdr) >= 12 and hdr[:4] == b"TES4":
                flags = struct.unpack_from("<I", hdr, 8)[0]
                return bool(flags & 0x00000200)
        except OSError:
            pass
    for ddir in data_dirs:
        try:
            for item in ddir.iterdir():
                if item.is_file() and item.name.lower() == plugin_name_low:
                    with item.open("rb") as f:
                        hdr = f.read(12)
                    if len(hdr) >= 12 and hdr[:4] == b"TES4":
                        flags = struct.unpack_from("<I", hdr, 8)[0]
                        return bool(flags & 0x00000200)
                    return False
        except OSError:
            continue
    return False


def _find_fallout4_ccc(search_dirs: list[Path]) -> Path | None:
    try:
        from lip_sync import _find_fo4_root

        fo4_root = _find_fo4_root()
        if fo4_root and (fo4_root / "Fallout4.ccc").is_file():
            return fo4_root / "Fallout4.ccc"
    except Exception:
        pass
    for d in search_dirs:
        cand = d.parent / "Fallout4.ccc"
        if cand.is_file():
            return cand
    for fb in (
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Fallout4.ccc"),
        Path(r"C:\SteamLibrary\steamapps\common\Fallout 4\Fallout4.ccc"),
        Path(r"D:\SteamLibrary\steamapps\common\Fallout 4\Fallout4.ccc"),
    ):
        if fb.is_file():
            return fb
    return None


def _read_load_order_maps(
    data_dirs: list[Path] | None = None,
    available_plugins: dict[str, Path] | None = None,
) -> tuple[dict[str, int], dict[str, int]]:
    """Reads Fallout4.ccc + MO2 / Fallout 4 Plugins.txt & loadorder.txt to map full (0x00..0xFD) and light (0xFE000..0xFEFFF) plugins."""
    search_dirs = data_dirs if data_dirs is not None else _discover_data_dirs()
    if available_plugins is None:
        available_plugins = {}
        for ddir in search_dirs:
            try:
                for item in ddir.iterdir():
                    if item.is_file() and item.suffix.lower() in (".esp", ".esm", ".esl"):
                        available_plugins.setdefault(item.name.lower(), item)
            except OSError:
                continue

    ordered_active: list[str] = ["fallout4.esm"]
    seen_active: set[str] = {"fallout4.esm"}

    def _add_active(name_low: str) -> None:
        if name_low and name_low not in seen_active:
            seen_active.add(name_low)
            ordered_active.append(name_low)

    for dlc_name in (
        "dlcrobot.esm",
        "dlcworkshop01.esm",
        "dlccoast.esm",
        "dlcworkshop02.esm",
        "dlcworkshop03.esm",
        "dlcnukaworld.esm",
        "dlcultrahighresolution.esm",
    ):
        if dlc_name in available_plugins:
            _add_active(dlc_name)

    ccc_path = _find_fallout4_ccc(search_dirs)
    if ccc_path is not None:
        try:
            for raw_line in ccc_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                sl = raw_line.strip().lower()
                if sl and not sl.startswith("#") and sl in available_plugins:
                    _add_active(sl)
        except OSError:
            pass

    profile_dirs: list[Path] = []
    try:
        from setup_fo4_ini import discover_mo2_instance_dirs

        for inst_dir in discover_mo2_instance_dirs():
            sel_prof = ""
            mo2_ini = inst_dir / "ModOrganizer.ini"
            if mo2_ini.is_file():
                try:
                    for raw_line in mo2_ini.read_text(encoding="utf-8", errors="ignore").splitlines():
                        if raw_line.strip().lower().startswith("selected_profile"):
                            _, _, rhs = raw_line.partition("=")
                            sel_prof = re.sub(r"^@ByteArray\((.*)\)$", r"\1", rhs.strip()).strip().strip('"')
                            break
                except OSError:
                    pass
            profiles_root = inst_dir / "profiles"
            if sel_prof and (profiles_root / sel_prof).is_dir():
                profile_dirs.append(profiles_root / sel_prof)
            if profiles_root.is_dir():
                others = [p for p in profiles_root.iterdir() if p.is_dir() and p not in profile_dirs]
                others.sort(key=lambda p: p.stat().st_mtime, reverse=True)
                profile_dirs.extend(others)
    except Exception:
        pass

    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        fo4_appdata = Path(local_app) / "Fallout4"
        if fo4_appdata.is_dir():
            profile_dirs.append(fo4_appdata)

    for pdir in profile_dirs:
        p_txt = pdir / "Plugins.txt"
        lo_txt = pdir / "loadorder.txt"
        active_list: list[str] = []
        lo_list: list[str] = []
        try:
            if p_txt.is_file():
                for line in p_txt.read_text(encoding="utf-8", errors="ignore").splitlines():
                    s = line.strip()
                    if s.startswith("*"):
                        sl = s[1:].strip().lower()
                        if sl.endswith((".esm", ".esp", ".esl")):
                            active_list.append(sl)
            if lo_txt.is_file():
                for line in lo_txt.read_text(encoding="utf-8", errors="ignore").splitlines():
                    s = line.strip()
                    if s and not s.startswith("#"):
                        sl = s.lower()
                        if sl.endswith((".esm", ".esp", ".esl")):
                            lo_list.append(sl)
        except Exception:
            continue

        if active_list or lo_list:
            if lo_list:
                active_set = set(active_list) | seen_active
                for sl in lo_list:
                    if sl in active_set:
                        _add_active(sl)
            for sl in active_list:
                _add_active(sl)
            break

    full_order: dict[str, int] = {}
    light_order: dict[str, int] = {}
    full_idx = 0
    fe_idx = 0
    for pl in ordered_active:
        if pl == "fallout4.esm":
            full_order[pl] = 0
            if full_idx == 0:
                full_idx = 1
            continue
        if _is_light_plugin_file(pl, search_dirs, available_plugins):
            if fe_idx <= 0xFFF:
                light_order[pl] = fe_idx
                fe_idx += 1
        else:
            if full_idx < 0xFE:
                full_order[pl] = full_idx
                full_idx += 1
    return full_order, light_order


def _read_load_order_map(
    data_dirs: list[Path] | None = None,
    available_plugins: dict[str, Path] | None = None,
) -> dict[str, int]:
    """Backwards-compatible wrapper returning only the full (0x00..0xFD) plugin load order map."""
    full_order, _light_order = _read_load_order_maps(data_dirs, available_plugins)
    return full_order


def _scan_installed_mod_plugins(db: dict) -> None:
    """Scans installed mod .esp/.esm/.esl files so external companions (Heather Casdin, Ivy, Lucy, etc.)
    and modded weapons/locations resolve to their exact names."""
    global _MOD_SCAN_DONE
    if _MOD_SCAN_DONE:
        return
    _MOD_SCAN_DONE = True

    for low_fid, cname in KNOWN_COMPANION_LOW_FIDS.items():
        db.setdefault(str(low_fid), cname)
        db.setdefault(str(0x01000000 | low_fid), cname)
        _NPC_EXACT_DB.setdefault(str(low_fid), cname)
    for low_fid, cname in KNOWN_MOD_COMPANION_LOW_FIDS.items():
        _NPC_MOD_LOW24_DB.setdefault(low_fid, cname)
    # Seed SS2 Jake for notable/talking NPC resolution without promoting him into companion fallback slots
    _NPC_MOD_LOW24_DB.setdefault(0x00E6D0, "Jake")

    data_dirs = _discover_data_dirs()
    available_plugins: dict[str, Path] = {}
    for ddir in data_dirs:
        try:
            for item in ddir.iterdir():
                if not item.is_file():
                    continue
                if item.suffix.lower() not in (".esp", ".esm", ".esl"):
                    continue
                nl = item.name.lower()
                if nl in OFFICIAL_SKIP_PLUGINS or nl in available_plugins:
                    continue
                try:
                    if item.stat().st_size > 350 * 1024 * 1024:
                        continue
                except OSError:
                    continue
                available_plugins[nl] = item
        except OSError:
            continue

    full_order, light_order = _read_load_order_maps(data_dirs, available_plugins)
    for nl, item in available_plugins.items():
        mod_idx = full_order.get(nl)
        fe_idx = light_order.get(nl)
        _parse_plugin_records(item, mod_idx, db, lang="en", fe_index=fe_idx)


def _get_tagged_companion_names() -> list[str]:
    """Returns canonical companion names tagged in companion.ini / Studio settings."""
    out: list[str] = []
    try:
        raw = str(personas.current().get("tagged_companions") or "")
        for part in raw.split(","):
            s = part.strip()
            if s and s.lower() not in ("jake", "jake evans", "the stranger", "el forastero") and s not in out:
                out.append(s)
    except Exception:
        pass
    return out


_NON_COMPANION_LORE_NAMES = {
    "nat",
    "nat wright",
    "piper",
    "piper wright",
    "mayor mcdonough",
    "alcalde mcdonough",
    "captain mayburn",
    "capitán mayburn",
    "travis miles",
    "danny sullivan",
}


def _get_custom_lore_companion_names() -> list[str]:
    """Extracts companion names mentioned in custom_lore.json and tagged_companions (e.g. Heather, Ivy, Lucy)."""
    names: list[str] = list(_get_tagged_companion_names())
    if not CUSTOM_LORE_FILE.is_file():
        return names
    try:
        items = json.loads(CUSTOM_LORE_FILE.read_text(encoding="utf-8-sig"))
        if not isinstance(items, list):
            return names
        for entry in items:
            if not isinstance(entry, dict):
                continue
            blob = f"{entry.get('title', '')} {entry.get('tags', '')} {entry.get('text', '')}"
            low = blob.lower()
            if "heather" in low and "Heather Casdin" not in names:
                names.append("Heather Casdin")
            if "ivy" in low and "Companion Ivy" not in names:
                names.append("Companion Ivy")
            if "lucy" in low and "Lucy MacLean" not in names:
                names.append("Lucy MacLean")
            # Also check if title looks like a companion name
            title = str(entry.get("title", "")).strip()
            if title and any(k in low for k in ("companion", "follower", "traveling with", "travels with", "party")):
                clean_t = re.sub(r"\s*\(.*?\)\s*", "", title).strip()
                if 2 <= len(clean_t) <= 32 and clean_t.lower() not in _NON_COMPANION_LORE_NAMES and clean_t not in names:
                    names.append(clean_t)
    except Exception:
        pass
    return names


def build_or_load_forms_db() -> dict:
    global _FORMS_DB
    if _FORMS_DB is not None:
        return _FORMS_DB
    if CACHE_FILE.exists():
        try:
            _FORMS_DB = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            _FORMS_DB = {}
    else:
        _FORMS_DB = {
            "0": "Unarmed",
            "20": "Sole Survivor",
            str(0x01000813): "Vault 33 Jumpsuit",
            str(0x01000820): "Lucy MacLean",
        }
    _scan_installed_mod_plugins(_FORMS_DB)
    return _FORMS_DB


def resolve_fid(fid: int | None, default: str = "") -> str:
    if not fid:
        return default
    db = build_or_load_forms_db()
    # Direct exact match (including signed/unsigned full load-order FormID)
    if str(fid) in db:
        return db[str(fid)]
    u32 = fid & 0xFFFFFFFF
    if str(u32) in db:
        return db[str(u32)]
    mod_byte = (u32 >> 24) & 0xFF
    low24 = u32 & 0x00FFFFFF
    # Mask plugin load-order byte if from Fallout4.esm (0x00xxxxxx)
    if mod_byte == 0:
        return db.get(str(low24), default)
    # Check ESL light plugin (0xFExxxxxx)
    if mod_byte == 0xFE:
        low12 = u32 & 0x00000FFF
        if low12 not in _AMBIGUOUS_ESL_LOW12 and f"esl:{low12}" in db:
            return db[f"esl:{low12}"]
        return default
    # Check normalized 0x01xxxxxx fallback only when uncollided
    if low24 not in _AMBIGUOUS_MOD_LOW24:
        norm_custom = 0x01000000 | low24
        if str(norm_custom) in db:
            return db[str(norm_custom)]
    return default


def resolve_npc_fid(fid: int | None, for_companion: bool = False) -> str:
    """Resolves an NPC_ ActorBase FormID without accidentally matching ARMO/WEAP/MISC records."""
    if not fid:
        return ""
    db = build_or_load_forms_db()
    if str(fid) in _NPC_EXACT_DB:
        return _NPC_EXACT_DB[str(fid)]
    u32 = int(fid) & 0xFFFFFFFF
    if str(u32) in _NPC_EXACT_DB:
        return _NPC_EXACT_DB[str(u32)]

    mod_byte = (u32 >> 24) & 0xFF
    low24 = u32 & 0x00FFFFFF
    if mod_byte == 0:
        cand = _NPC_EXACT_DB.get(str(low24)) or KNOWN_COMPANION_LOW_FIDS.get(low24, "")
        if cand:
            return cand
        return _sanitize_actor_label(resolve_fid(fid))
    if mod_byte == 0xFE:
        low12 = u32 & 0x00000FFF
        if low12 in _AMBIGUOUS_ESL_LOW12:
            return ""
        return _NPC_EXACT_DB.get(f"esl:{low12}", "")

    # Modded NPC_ in 0x01..0xFD: prioritize known companion low24s / scanned mod NPCs, never flat ARMO db!
    if for_companion and low24 in KNOWN_MOD_COMPANION_LOW_FIDS:
        return KNOWN_MOD_COMPANION_LOW_FIDS[low24]
    if low24 in _NPC_MOD_LOW24_DB:
        return _NPC_MOD_LOW24_DB[low24]
    if low24 in KNOWN_MOD_COMPANION_LOW_FIDS:
        return KNOWN_MOD_COMPANION_LOW_FIDS[low24]
    if low24 in KNOWN_COMPANION_LOW_FIDS:
        return KNOWN_COMPANION_LOW_FIDS[low24]
    flat_cand = db.get(str(u32)) or db.get(str(fid)) or ""
    if flat_cand and _is_plausible_companion_name(flat_cand):
        return flat_cand
    return ""


_FACTION_LABELS_EN = {
    "forged": "Forged raider",
    "raider": "Raider",
    "gunner": "Gunner",
    "triggerman": "Triggerman",
    "coa": "Child of Atom",
    "bos": "Brotherhood of Steel soldier",
    "synth": "Synth",
    "institute": "Institute operative",
    "railroad": "Railroad operative",
    "minutemen": "Minuteman",
    "scavenger": "Scavenger",
    "super_mutant": "Super Mutant",
    "feral_ghoul": "Feral Ghoul",
}


def _describe_actor_label(
    base_fid: int | None,
    race_fid: int | None = None,
    faction: str = "",
    power_armor: bool = False,
    weap_fid: int | None = None,
    hostile: bool = False,
    dead: bool = False,
) -> str:
    """Resolves a granular actor label using NPC/TPLT name -> Papyrus faction -> PA/weapon -> never raw 'Human'."""
    base_name = resolve_npc_fid(base_fid) or _sanitize_actor_label(resolve_fid(base_fid))
    if base_name and base_name.lower() in ("human", "humano", "wastelander", "habitante del yermo"):
        base_name = ""
    if base_name:
        if power_armor and "power armor" not in base_name.lower():
            return f"{base_name} in Power Armor"
        return base_name

    fac_tag = (faction or "").strip().lower()
    if fac_tag in _FACTION_LABELS_EN:
        lbl = _FACTION_LABELS_EN[fac_tag]
        if power_armor:
            return f"{lbl} in Power Armor"
        return lbl

    race_name = _sanitize_actor_label(resolve_fid(race_fid))
    if race_name and race_name.lower() not in ("", "human", "humano"):
        if power_armor and "power armor" not in race_name.lower():
            return f"{race_name} in Power Armor"
        return race_name

    if power_armor:
        return "Power Armor hostile" if (hostile or dead) else "Power Armor traveler"

    weap_name = resolve_fid(weap_fid) if weap_fid else ""
    if weap_name and weap_name.lower() not in ("", "unarmed", "fists", "weapon"):
        return f"armed hostile with a {weap_name}" if (hostile or dead) else f"armed traveler ({weap_name})"

    if hostile or dead:
        return "hostile enemy"
    return "Wastelander"


def resolve_companion_name(
    base_fid: int | None,
    race_fid: int | None = None,
    slot_idx: int = 0,
    used_names: set[str] | None = None,
) -> str:
    """Resolves a party companion's name from NPC FormID, installed companion plugins, or custom_lore.json."""
    name = resolve_npc_fid(base_fid, for_companion=True)
    if name and name.lower() in ("the stranger", "stranger", "el forastero", "jake evans"):
        return "Jake"
    if _is_plausible_companion_name(name):
        return name
    if base_fid:
        u32 = int(base_fid) & 0xFFFFFFFF
        mod_byte = (u32 >> 24) & 0xFF
        low24 = u32 & 0x00FFFFFF
        if mod_byte != 0xFE and low24 in KNOWN_MOD_COMPANION_LOW_FIDS:
            return KNOWN_MOD_COMPANION_LOW_FIDS[low24]
        if low24 in KNOWN_COMPANION_LOW_FIDS:
            return KNOWN_COMPANION_LOW_FIDS[low24]
    # Check custom_lore.json companion names or installed companion plugin fallback names
    candidates: list[str] = []
    for n in _get_custom_lore_companion_names() + _MOD_COMPANION_FALLBACK_NAMES:
        if n not in candidates:
            candidates.append(n)
    if used_names is not None:
        unused = [c for c in candidates if c not in used_names]
        if unused:
            return unused[0]
    if candidates and 0 <= slot_idx < len(candidates):
        return candidates[slot_idx]
    race_name = resolve_fid(race_fid)
    if race_name and "dog" in race_name.lower():
        return "Dogmeat"
    return "Companion"


def _format_radio_station(radio_on: bool, radio_freq: float) -> str:
    if not radio_on:
        return "Off"
    if abs(radio_freq - 98.0) < 1.5:
        return "Diamond City Radio (Travis Miles)"
    if abs(radio_freq - 91.0) < 1.5:
        return "Classical Radio"
    if abs(radio_freq - 84.0) < 1.5:
        return "Radio Freedom (Minutemen)"
    if abs(radio_freq - 101.0) < 1.5:
        return "Silver Shroud Radio"
    return f"Pip-Boy Radio ({radio_freq:.1f} MHz)"


def _format_time_of_day(game_hour_str: str) -> str:
    try:
        hr = int(str(game_hour_str).split(":")[0])
    except (ValueError, IndexError):
        return "daytime"
    if 5 <= hr < 8:
        return "early morning (dawn)"
    if 8 <= hr < 12:
        return "morning"
    if 12 <= hr < 17:
        return "afternoon"
    if 17 <= hr < 20:
        return "evening (dusk)"
    if 20 <= hr < 23:
        return "night"
    return "late night"


def _resolve_event_ally_name(
    fid: int,
    explicit_name: str,
    party_fid_to_name: dict[int, str],
    party_companion_names: list[str],
    default_slot: int = 0,
) -> str:
    """Resolves a party companion name for combat_kill / ally_healed / ally_hurt strictly from active party members."""
    fid_int = int(fid or 0)
    cand = party_fid_to_name.get(fid_int) or (party_fid_to_name.get(fid_int & 0x00FFFFFF) if fid_int else "") or ""
    if _is_plausible_companion_name(cand):
        return cand
    exp = (explicit_name or "").strip()
    if exp and exp in party_companion_names and _is_plausible_companion_name(exp):
        return exp
    if fid_int:
        npc_nm = resolve_npc_fid(fid_int, for_companion=True)
        if npc_nm and npc_nm in party_companion_names and _is_plausible_companion_name(npc_nm):
            return npc_nm
    if party_companion_names:
        return party_companion_names[0]
    return "Companion"


def enrich_papyrus_snapshot(snapshot: dict) -> dict:
    """Enriches a raw Papyrus FormID snapshot into a full human-readable snapshot."""
    global _LAST_LOCATION, _LAST_RAD_STORM
    if "loc_fid" not in snapshot and "weather_fid" not in snapshot:
        return snapshot

    snap = dict(snapshot)
    recent_events = list(snap.get("recent_events") or [])

    # 1. Location, Exterior Cell & Nearest MapMarker Landmark
    raw_loc = _sanitize_location_label(resolve_fid(snap.get("loc_fid")), lang="en")
    raw_cell = _sanitize_location_label(resolve_fid(snap.get("cell_fid")), lang="en")
    raw_ws = _sanitize_location_label(resolve_fid(snap.get("ws_fid")), lang="en")
    marker_name = _sanitize_location_label(resolve_fid(snap.get("marker_fid")), lang="en") if not snap.get("interior") else ""
    marker_dist = int(snap.get("marker_dist", -1)) if snap.get("marker_fid") else -1
    marker_dir = str(snap.get("marker_dir") or "").strip()

    generic_locs = {"", "commonwealth", "commonwealth wasteland", "wasteland"}
    loc_name = raw_loc or raw_cell or raw_ws or "Commonwealth Wasteland"
    if not snap.get("interior") and raw_loc.lower() in generic_locs and raw_cell and raw_cell.lower() not in generic_locs:
        loc_name = raw_cell

    nearby_landmark_desc = ""
    if not snap.get("interior") and marker_name:
        snap["nearest_landmark"] = marker_name
        snap["nearest_landmark_dist_m"] = marker_dist
        snap["nearest_landmark_dir"] = marker_dir
        dir_note = f" {marker_dir}" if marker_dir else ""
        if loc_name.lower() in generic_locs:
            if 0 <= marker_dist <= 85:
                loc_name = f"Outside {marker_name}"
            elif 85 < marker_dist <= 200:
                loc_name = f"Near {marker_name} ({marker_dist}m{dir_note})"
            elif 200 < marker_dist <= 550:
                dir_from = f" {marker_dir} of" if marker_dir else " from"
                loc_name = f"Commonwealth ({marker_dist}m{dir_from} {marker_name})"
        elif marker_name.lower() not in loc_name.lower() and 0 <= marker_dist <= 220:
            nearby_landmark_desc = f"{marker_name} ({marker_dist}m{dir_note})"
            snap["nearby_landmark"] = nearby_landmark_desc

    if snap.get("interior") and "Interior" not in loc_name and "Vault" not in loc_name:
        loc_name = f"{loc_name} (Interior)"
    snap["location_name"] = loc_name
    if loc_name and loc_name != _LAST_LOCATION:
        if _LAST_LOCATION:
            recent_events.append(f"Entered {loc_name} (from {_LAST_LOCATION})")
        _LAST_LOCATION = loc_name

    time_str = str(snap.get("game_hour", "12:00"))
    hour_int = _parse_game_hour(time_str)
    time_of_day = _format_time_of_day(time_str)

    # 2. Weather & Radiation Storm detection
    if snap.get("interior"):
        weather_str = "Indoor Facility"
        is_rad_storm = False
    else:
        w_fid = int(snap.get("weather_fid", 0) or 0)
        w_cls = int(snap.get("weather_class", 0) if snap.get("weather_class") is not None else 0)
        raw_w = resolve_fid(w_fid)
        weather_str, is_rad_storm = _humanize_weather_label(raw_w, w_cls, lang="en", hour=hour_int)
        out_w_fid = int(snap.get("out_weather_fid", 0) or 0)
        out_w_cls = int(snap.get("out_weather_class", 0) if snap.get("out_weather_class") is not None else 0)
        w_trans = int(snap.get("weather_trans", 100) if snap.get("weather_trans") is not None else 100)
        if out_w_fid and w_trans < 65:
            out_w_str, out_is_rad = _humanize_weather_label(resolve_fid(out_w_fid), out_w_cls, lang="en", hour=hour_int)
            if out_is_rad and not is_rad_storm:
                weather_str = out_w_str
                is_rad_storm = True
            elif not raw_w and out_w_str and w_cls <= 0:
                weather_str = out_w_str
        if "glowing sea" in loc_name.lower():
            is_rad_storm = True
    snap["weather"] = weather_str

    if is_rad_storm and not _LAST_RAD_STORM:
        recent_events.append("A green Commonwealth Radiation Storm just rolled in!")
        if snap.get("event") == "heartbeat":
            snap["event"] = "radiation_storm"
    _LAST_RAD_STORM = is_rad_storm

    # 3. Player & Companion weapon, pickup, gear & given item stats
    player = dict(snap.get("player") or {})
    if "weapon_fid" in player:
        w_fid = player.get("weapon_fid", 0)
        player["weapon"] = resolve_fid(w_fid, "Unarmed" if w_fid == 0 else "Firearm")
    if player.get("gear_fid"):
        gfid_p = player.get("gear_fid", 0)
        gkind_p = player.get("gear_kind") or "gear"
        default_pg = "a new weapon" if gkind_p == "weapon" else ("a new outfit" if gkind_p == "armor" else "new gear")
        player["changed_gear"] = resolve_fid(gfid_p, default_pg)
        player["changed_gear_kind"] = gkind_p
    if player.get("pickup_fid"):
        pfid_p = int(player.get("pickup_fid", 0) or 0)
        pkind_p = player.get("pickup_kind") or "item"
        pk_count = max(1, int(player.get("pickup_count") or 1))
        pk_val = max(0, int(player.get("pickup_val") or 0))
        pk_batch = max(1, int(player.get("pickup_batch_total") or 1))
        raw_pk = _sanitize_item_label(resolve_fid(pfid_p, ""))
        if pkind_p == "magazine" and not _is_perk_magazine_item(pfid_p, raw_pk):
            pkind_p = "note"
        default_pk_map = {
            "magazine": "a pre-war perk magazine",
            "bobblehead": "a Vault-Tec Bobblehead",
            "note": "a note",
            "weapon": "a weapon",
            "armor": "armor",
        }
        default_pk = default_pk_map.get(pkind_p, "some salvage")
        base_pk_name = raw_pk or default_pk
        if pfid_p == 15 or base_pk_name.lower() in ("bottlecap", "bottle cap", "caps"):
            pk_display = f"{pk_count} Bottlecaps" if pk_count > 1 else "a Bottlecap"
        elif pk_count > 1:
            pk_display = f"{pk_count}x {base_pk_name}"
        else:
            pk_display = base_pk_name
        player["pickup_item"] = pk_display
        player["pickup_base_item"] = base_pk_name
        player["pickup_kind"] = pkind_p
        player["pickup_count"] = pk_count
        player["pickup_val"] = pk_val
        player["pickup_batch_total"] = pk_batch
    if player.get("dropped_fid"):
        dfid_p = player.get("dropped_fid", 0)
        dkind_p = player.get("dropped_kind") or "item"
        player["dropped_item"] = resolve_fid(dfid_p, "some gear")
        player["dropped_kind"] = dkind_p
    if player.get("furn_fid"):
        ffid_p = player.get("furn_fid", 0)
        player["furniture_name"] = resolve_fid(ffid_p, "furniture")
    if player.get("talking_to_fid"):
        tt_name = resolve_npc_fid(int(player.get("talking_to_fid") or 0))
        if _is_plausible_notable_name(tt_name) and tt_name not in ("Player", "Sole Survivor", "Piper Wright"):
            player["talking_to"] = tt_name
    if "in_power_armor" in player and "power_armor" not in player:
        player["power_armor"] = bool(player.get("in_power_armor"))
    snap["player"] = player

    comp = dict(snap.get("companion") or {})
    if "weapon_fid" in comp:
        cw_fid = comp.get("weapon_fid", 0)
        comp["weapon"] = resolve_fid(cw_fid, "10mm Pistol" if cw_fid == 0 else "Firearm")
    if "given_fid" in comp and comp.get("given_fid"):
        gfid = comp.get("given_fid", 0)
        gkind = comp.get("given_kind") or "item"
        default_g = "a new weapon" if gkind == "weapon" else ("new armor" if gkind == "armor" else "new gear")
        comp["given_item"] = resolve_fid(gfid, default_g)
    snap["companion"] = comp

    # 3b. Active Party Companions (Two-pass resolution: exact FormIDs first, unused fallback names second)
    tagged_lows = {t.lower() for t in _get_tagged_companion_names()}
    party_raw = snap.get("party_raw") or []
    resolved_party_names: list[str] = [""] * len(party_raw)
    used_companion_names: set[str] = set()

    # Pass 1: Explicit names from Papyrus engine probes or exact NPC FormIDs
    for idx, pitem in enumerate(party_raw):
        if not isinstance(pitem, dict):
            continue
        bfid = pitem.get("base_fid", pitem.get("bfid", 0))
        explicit_name = str(pitem.get("name") or "").strip()
        if _is_plausible_companion_name(explicit_name):
            resolved_party_names[idx] = explicit_name
            used_companion_names.add(explicit_name)
            continue
        npc_direct = resolve_npc_fid(bfid, for_companion=True)
        if npc_direct and npc_direct.lower() in ("the stranger", "stranger", "el forastero", "jake evans"):
            npc_direct = "Jake"
        if _is_plausible_companion_name(npc_direct):
            resolved_party_names[idx] = npc_direct
            used_companion_names.add(npc_direct)

    # Pass 2: Unused fallback / custom lore names for any slot still unresolved
    for idx, pitem in enumerate(party_raw):
        if not isinstance(pitem, dict) or resolved_party_names[idx]:
            continue
        bfid = pitem.get("base_fid", pitem.get("bfid", 0))
        rfid = pitem.get("race_fid", pitem.get("rfid", 0))
        cand_name = resolve_companion_name(bfid, rfid, slot_idx=idx, used_names=used_companion_names)
        resolved_party_names[idx] = cand_name
        used_companion_names.add(cand_name)

    party_companions: list[dict] = []
    party_companion_names: list[str] = []
    party_base_fids: set[int] = set()
    party_fid_to_name: dict[int, str] = {}

    for idx, pitem in enumerate(party_raw):
        if not isinstance(pitem, dict):
            continue
        bfid = pitem.get("base_fid", pitem.get("bfid", 0))
        cname = resolved_party_names[idx] or "Companion"
        if cname in ("Piper Wright", "Player", "Sole Survivor"):
            continue
        if bfid:
            party_base_fids.add(bfid)
            party_fid_to_name[bfid] = cname
            party_fid_to_name[bfid & 0x00FFFFFF] = cname
        cweap = resolve_fid(pitem.get("weap_fid", 0), "Firearm")
        chp = int(pitem.get("hp", pitem.get("hp_pct", 100)))
        cdist = round(float(pitem.get("dist_m", 3.0)), 1)
        cbleed = bool(pitem.get("bleedout", False))
        ccombat = bool(pitem.get("in_combat", False))
        cweap_drawn = bool(pitem.get("weap_drawn", False))
        csneak = bool(pitem.get("sneaking", False))
        csprint = bool(pitem.get("sprinting", False))
        cpa = bool(pitem.get("power_armor", False))
        csit = bool(pitem.get("sitting", False))
        csleep = bool(pitem.get("sleeping", False))
        ctalk = bool(pitem.get("talking", False))
        cfavor = bool(pitem.get("doing_favor", False))
        cteam = bool(pitem.get("teammate", True))
        ctarg_fid = int(pitem.get("target_fid", 0) or 0)
        ctarg_rfid = int(pitem.get("target_race_fid", 0) or 0)
        ctarg_fac = str(pitem.get("target_faction") or "")
        ctarg_pa = bool(pitem.get("target_pa", False))
        ctarg_wfid = int(pitem.get("target_weap_fid", 0) or 0)
        if ccombat and (ctarg_fid or ctarg_rfid or ctarg_fac or ctarg_pa):
            combat_target = _describe_actor_label(
                ctarg_fid,
                ctarg_rfid,
                faction=ctarg_fac,
                power_armor=ctarg_pa,
                weap_fid=ctarg_wfid,
                hostile=True,
            )
        else:
            combat_target = ""
        is_tagged = any(tl in cname.lower() or cname.lower() in tl for tl in tagged_lows) if tagged_lows else True

        act_parts: list[str] = []
        if cbleed:
            act_parts.append("BLEEDING OUT / DOWNED!")
        elif ccombat:
            if combat_target:
                act_parts.append(f"fighting {combat_target} with {cweap}")
            else:
                act_parts.append(f"in combat with {cweap}")
        elif csleep:
            act_parts.append("sleeping")
        elif csit:
            act_parts.append("sitting and resting")
        elif cfavor:
            act_parts.append("carrying out a direct command")
        elif ctalk:
            act_parts.append("speaking nearby")
        elif csprint:
            act_parts.append("sprinting alongside us")
        elif csneak:
            act_parts.append("crouched in stealth" + (f" ({cweap} drawn)" if cweap_drawn else ""))
        elif cweap_drawn:
            act_parts.append(f"alert with {cweap} drawn")
        else:
            act_parts.append(f"traveling with us ({cweap})")
        if cpa:
            act_parts.append("inside Power Armor")
        if chp < 65 and not cbleed:
            act_parts.append(f"wounded (HP {chp}%)")
        action_desc = ", ".join(act_parts)

        party_companions.append(
            {
                "name": cname,
                "weapon": cweap,
                "hp": chp,
                "distance_m": cdist,
                "bleedout": cbleed,
                "in_combat": ccombat,
                "weap_drawn": cweap_drawn,
                "sneaking": csneak,
                "sprinting": csprint,
                "power_armor": cpa,
                "sitting": csit,
                "sleeping": csleep,
                "talking": ctalk,
                "doing_favor": cfavor,
                "teammate": cteam,
                "combat_target": combat_target,
                "is_tagged": is_tagged,
                "action_desc": action_desc,
            }
        )
        if cname not in party_companion_names:
            party_companion_names.append(cname)

    if party_companions:
        snap["party_companions"] = party_companions
        snap["party_companion_names"] = party_companion_names
    elif snap.get("party_companions"):
        for pc in snap["party_companions"]:
            if isinstance(pc, dict) and pc.get("name") and pc["name"] not in party_companion_names:
                party_companion_names.append(pc["name"])
        if party_companion_names:
            snap["party_companion_names"] = party_companion_names

    # 4. Nearby actors, humans, animals, corpses & combat enemies
    nearby_raw = snap.get("nearby_raw") or []
    nearby_humans = []
    nearby_animals = []
    combat_enemies = []
    nearby_corpses = []

    for item in nearby_raw:
        bfid = item.get("base_fid", 0)
        if bfid and bfid in party_base_fids:
            continue
        dist_m = round(float(item.get("dist_m", 5.0)), 1)
        dead = bool(item.get("dead", False))
        hostile = bool(item.get("hostile", False))
        in_combat = bool(item.get("in_combat", False))
        race_name = _sanitize_actor_label(resolve_fid(item.get("race_fid")))
        name = _describe_actor_label(
            bfid,
            item.get("race_fid"),
            faction=str(item.get("faction") or ""),
            power_armor=bool(item.get("power_armor", False)),
            weap_fid=item.get("weap_fid", 0),
            hostile=(hostile or in_combat),
            dead=dead,
        )
        if name in ("Piper Wright", "Player", "Sole Survivor") or name in party_companion_names:
            continue

        low_check = f"{name} {race_name}".lower()
        is_animal = any(k in low_check for k in ANIMAL_KEYWORDS)

        if dead:
            nearby_corpses.append(f"{name} ({dist_m}m)")
        elif hostile or in_combat:
            combat_enemies.append(f"{name} ({dist_m}m)")

        if is_animal:
            nearby_animals.append(
                {
                    "kind": name,
                    "distance_m": dist_m,
                    "dead": dead,
                }
            )
        else:
            disp = "dead" if dead else ("hostile" if hostile else "friendly/neutral")
            nearby_humans.append(
                {
                    "kind": name,
                    "distance_m": dist_m,
                    "dead": dead,
                    "disposition": disp,
                }
            )

    if nearby_humans and not snap.get("nearby_humans"):
        snap["nearby_humans"] = nearby_humans
    if nearby_animals and not snap.get("nearby_animals"):
        snap["nearby_animals"] = nearby_animals
    if combat_enemies and not snap.get("combat_enemies"):
        snap["combat_enemies"] = combat_enemies
    elif not combat_enemies and snap.get("combat_enemies"):
        combat_enemies = list(snap["combat_enemies"])
    if not combat_enemies and party_companions:
        seen_pc_targs: set[str] = set()
        for pc in party_companions:
            if not pc.get("in_combat"):
                continue
            ct = str(pc.get("combat_target") or "").strip()
            if ct and ct.lower() not in seen_pc_targs:
                seen_pc_targs.add(ct.lower())
                combat_enemies.append(f"{ct} ({pc.get('distance_m', 10)}m)")
        if combat_enemies:
            snap["combat_enemies"] = combat_enemies
    if nearby_corpses:
        snap["nearby_corpses"] = nearby_corpses

    # 4b. Nearby Notable Unique Plot NPCs (Nat, Nick Valentine, Mayor McDonough, Preston, Arturo, Jake, Old Paul, etc.)
    notables_raw = snap.get("notables_raw") or []
    nearby_notables: list[dict] = []
    generic_npc_labels = {
        "",
        "settler",
        "wastelander",
        "resident",
        "diamond city security",
        "minuteman",
        "caravan worker",
        "guard",
        "raider",
        "gunner",
        "piper wright",
        "player",
        "sole survivor",
    }
    seen_notables: set[str] = set()
    for nitem in notables_raw:
        if not isinstance(nitem, dict):
            continue
        nbfid = int(nitem.get("base_fid", 0) or 0)
        if not nbfid or nbfid in party_base_fids:
            continue
        nname = resolve_npc_fid(nbfid).strip()
        if (
            not _is_plausible_notable_name(nname)
            or nname.lower() in generic_npc_labels
            or nname in party_companion_names
            or nname in seen_notables
        ):
            continue
        seen_notables.add(nname)
        ndist = round(float(nitem.get("dist_m", 6.0)), 1)
        if nitem.get("in_scene"):
            nact = "in an active scene/conversation"
        elif nitem.get("talking"):
            nact = "speaking"
        elif nitem.get("sitting"):
            nact = "sitting nearby"
        else:
            nact = "nearby"
        nearby_notables.append({"name": nname, "distance_m": ndist, "activity": nact})
    if nearby_notables:
        snap["nearby_notables"] = nearby_notables

    # 5. Expanded Environmental, Calendar, Survival Difficulty & Active Quest Senses
    light_val = int(snap.get("light_level", 75))
    is_interior = bool(snap.get("interior", False))
    is_daytime_outdoor = (not is_interior) and (7 <= hour_int < 19)
    if is_daytime_outdoor:
        if light_val < 25:
            lighting_desc = f"shaded area (daylight, light {light_val}/100)"
        elif light_val <= 55:
            lighting_desc = f"partly shaded (light {light_val}/100)"
        else:
            lighting_desc = f"bright daylight (light {light_val}/100)"
    elif is_interior:
        if light_val < 8:
            lighting_desc = f"very dim / shadowy interior (light {light_val}/100)"
        elif light_val < 30:
            lighting_desc = f"dimly lit / shadowy interior (light {light_val}/100)"
        elif light_val <= 60:
            lighting_desc = f"moderately lit interior (light {light_val}/100)"
        else:
            lighting_desc = f"well-lit interior (light {light_val}/100)"
    else:
        if light_val <= 15:
            lighting_desc = f"pitch dark / deep shadows (light {light_val}/100)"
        elif light_val < 30:
            lighting_desc = f"dark night / low light (light {light_val}/100)"
        elif light_val <= 55:
            lighting_desc = f"dimly lit (light {light_val}/100)"
        else:
            lighting_desc = f"well-lit (light {light_val}/100)"

    radio_on = bool(snap.get("radio_on", False))
    radio_freq = float(snap.get("radio_freq", 0.0))
    radio_station = _format_radio_station(radio_on, radio_freq)
    loc_cleared = bool(snap.get("loc_cleared", False))

    raw_yr = int(snap.get("game_year", 2287) or 2287)
    full_year = (2000 + raw_yr) if (0 < raw_yr < 1000) else raw_yr
    g_month = max(1, min(12, int(snap.get("game_month", 10) or 10)))
    g_day = max(1, min(31, int(snap.get("game_day", 23) or 23)))
    month_names_en = (
        "",
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    )
    calendar_date = f"{month_names_en[g_month]} {g_day}, {full_year}"
    holiday_str = ""
    if g_month == 10 and g_day == 31:
        holiday_str = "Halloween (Oct 31 — Diamond City puts up Halloween decorations!)"
    elif g_month == 12 and g_day == 25:
        holiday_str = "Christmas Day (Dec 25 — Diamond City puts up holiday lights & trees!)"
    elif g_month == 10 and g_day == 23:
        holiday_str = "Anniversary of the Great War (Oct 23)"

    diff_code = int(snap.get("difficulty", 2) if snap.get("difficulty") is not None else 2)
    diff_map_en = {
        0: "Very Easy",
        1: "Easy",
        2: "Normal",
        3: "Hard",
        4: "Very Hard",
        5: "Survival",
        6: "Survival Mode (Hardcore — hunger, thirst, fatigue, disease & no fast travel)",
    }
    difficulty_name = diff_map_en.get(diff_code, "Normal")
    is_survival = diff_code >= 5

    active_quests, quest_progress_note = quest_awareness.enrich_active_quests(
        snap.get("quests_raw"),
        loc_name,
        marker_name or nearby_landmark_desc,
        resolve_fid,
    )
    if active_quests:
        snap["active_quests"] = active_quests
        snap["primary_quest"] = active_quests[0]
        loc_matched_q = next((q for q in active_quests if q.get("matches_current_location")), None)
        if loc_matched_q:
            snap["quest_location_match"] = loc_matched_q
    if quest_progress_note:
        snap["quest_progress_note"] = quest_progress_note

    snap["world"] = {
        "location": loc_name,
        "nearest_landmark": marker_name if (not snap.get("interior") and marker_name) else "",
        "nearest_landmark_dist_m": marker_dist if (not snap.get("interior") and marker_name) else -1,
        "nearest_landmark_dir": marker_dir if (not snap.get("interior") and marker_name) else "",
        "nearby_landmark": nearby_landmark_desc,
        "weather": weather_str,
        "time": time_str,
        "time_of_day": time_of_day,
        "calendar_date": calendar_date,
        "holiday": holiday_str,
        "days_passed": int(snap.get("days_passed", 1) or 1),
        "difficulty": difficulty_name,
        "is_survival": is_survival,
        "interior": bool(snap.get("interior", False)),
        "lighting": lighting_desc,
        "location_cleared": loc_cleared,
        "radio_station": radio_station,
    }

    ev = snap.get("event", "heartbeat")
    weap_name = player.get("weapon", "weapon")
    if ev == "what_do_you_think":
        snap["event"] = "hotkey"
        snap["hotkey"] = "what_do_you_think"
        recent_events.append(
            f"The Sole Survivor turns to you at {loc_name} ({weather_str}, {lighting_desc}, armed with {weap_name}) and asks what you think right now."
        )
    elif ev == "wait_here":
        snap["event"] = "hotkey"
        snap["hotkey"] = "wait_here"
        recent_events.append(
            f"The Sole Survivor asks you to wait here at {loc_name} and keep watch."
        )
    elif ev == "follow_me":
        snap["event"] = "hotkey"
        snap["hotkey"] = "follow_me"
        recent_events.append(
            f"The Sole Survivor signals for you to follow them again through {loc_name}."
        )
    elif ev == "campfire":
        recent_events.append(
            f"Taking a breather at {loc_name}. The Sole Survivor asks you to share an investigative story about Publick Occurrences, Nat, Diamond City, or the Commonwealth."
        )
    elif ev == "summoned":
        recent_events.append(
            f"You just joined the Sole Survivor at {loc_name} ({weather_str}). Greet them warmly as Piper Wright!"
        )
    elif ev == "combat_start":
        enemies_str = ", ".join(combat_enemies) if combat_enemies else "hostile Wasteland enemies"
        party_note = f" alongside {', '.join(party_companion_names)}" if party_companion_names else ""
        recent_events.append(
            f"Combat just started at {loc_name}{party_note} against {enemies_str}!"
        )
    elif ev == "combat_taunt":
        enemies_str = ", ".join(combat_enemies) if combat_enemies else "unidentified hostiles"
        target_enemy = combat_enemies[0].split(" (")[0] if combat_enemies else "hostile enemy"
        snap["taunt_target"] = target_enemy
        if target_enemy == "hostile enemy":
            recent_events.append(
                f"Fierce firefight in progress at {loc_name} against unidentified hostiles! Shout a bold generic combat taunt in second person WITHOUT naming or guessing any faction/species (do NOT say raider, synth, ghoul, mutant, or scavenger) and do NOT address Blue!"
            )
        else:
            recent_events.append(
                f"Fierce firefight in progress at {loc_name} against {enemies_str}! Shout a bold combat taunt DIRECTLY AT that {target_enemy} in second person — ONLY call them {target_enemy} and do NOT address Blue!"
            )
    elif ev == "combat_kill":
        killed_fid = snap.get("killed_fid", 0)
        killed_rfid = snap.get("killed_race_fid", 0)
        killed_fac = str(snap.get("killed_faction") or "")
        killed_pa = bool(snap.get("killed_pa", False))
        killed_wfid = snap.get("killed_weap_fid", 0)
        killed_from_fid = (
            _describe_actor_label(
                killed_fid,
                killed_rfid,
                faction=killed_fac,
                power_armor=killed_pa,
                weap_fid=killed_wfid,
                hostile=True,
                dead=True,
            )
            if (killed_fid or killed_rfid or killed_fac or killed_pa or killed_wfid)
            else ""
        )
        dead_names = [h["kind"] for h in nearby_humans if h.get("dead")] + [a["kind"] for a in nearby_animals if a.get("dead")]
        killed_target = (
            killed_from_fid
            or (dead_names[0] if dead_names else (combat_enemies[0].split(" (")[0] if combat_enemies else "an enemy"))
        )
        snap["killed_enemy"] = killed_target

        killer_role = (snap.get("killer_role") or "player").strip().lower()
        killer_fid = snap.get("killer_fid", 0)
        snap["killer_role"] = killer_role

        if killer_role == "piper":
            snap["killer_name"] = "Piper"
            recent_events.append(
                f"YOU (Piper Wright) just landed the kill-shot and took down {killed_target} at {loc_name}! Celebrate your own shot or make a witty reporter remark—do NOT credit Blue for this kill!"
            )
        elif killer_role == "ally":
            ally_name = _resolve_event_ally_name(
                killer_fid,
                str(snap.get("killer_name") or ""),
                party_fid_to_name,
                party_companion_names,
            )
            snap["killer_name"] = ally_name
            recent_events.append(
                f"Our companion {ally_name} just landed the kill-shot on {killed_target} at {loc_name}! Speak DIRECTLY TO {ally_name} in second person praising her shot ('Nice shot, {ally_name}!') — do NOT talk about {ally_name} in third person to Blue!"
            )
        elif killer_role == "team":
            snap["killer_name"] = "the squad"
            recent_events.append(
                f"{killed_target} just went down at {loc_name} (unclear who landed the final shot — react to {killed_target} dropping WITHOUT crediting {personas.player_name()} for the kill-shot!)."
            )
        else:
            snap["killer_name"] = personas.player_name()
            recent_events.append(
                f"Blue just took down {killed_target} at {loc_name} (using {weap_name})!"
            )
    elif ev == "ally_healed":
        ally_fid = snap.get("ally_fid", 0)
        healer_role = str(snap.get("healer_role") or "player").strip().lower()
        healer_fid = int(snap.get("healer_fid") or 0)
        target_role = str(snap.get("heal_target_role") or "ally").strip().lower()
        ally_name = _resolve_event_ally_name(
            ally_fid,
            str(snap.get("ally_name") or ""),
            party_fid_to_name,
            party_companion_names,
        )
        healer_name = ""
        if healer_role == "ally":
            healer_name = _resolve_event_ally_name(
                healer_fid,
                str(snap.get("healer_name") or ""),
                party_fid_to_name,
                [c for c in party_companion_names if c != ally_name or target_role in ("piper", "player")],
            )
        snap["ally_name"] = ally_name
        snap["healer_role"] = healer_role
        snap["heal_target_role"] = target_role
        if healer_name:
            snap["healer_name"] = healer_name

        if healer_role == "ally" and target_role == "piper" and healer_name:
            recent_events.append(
                f"Our companion {healer_name} just healed YOU (Piper) during combat at {loc_name}! Speak DIRECTLY TO {healer_name} in second person thanking her for the patch-up!"
            )
        elif healer_role == "ally" and target_role == "player" and healer_name:
            recent_events.append(
                f"Our companion {healer_name} just healed Blue at {loc_name}! Speak DIRECTLY TO {healer_name} in second person praising her quick save!"
            )
        elif healer_role == "ally" and healer_name and healer_name != ally_name:
            recent_events.append(
                f"Our companion {healer_name} just healed and patched up {ally_name} at {loc_name}! Speak DIRECTLY TO {healer_name} (and {ally_name}) praising the teamwork!"
            )
        else:
            recent_events.append(
                f"Blue just healed and patched up our companion {ally_name} with a Stimpak at {loc_name}! Speak DIRECTLY TO {ally_name} checking on her warmly (and acknowledging Blue's save)!"
            )
    elif ev == "ally_hurt":
        ally_fid = snap.get("ally_fid", 0)
        ally_name = _resolve_event_ally_name(
            ally_fid,
            str(snap.get("ally_name") or ""),
            party_fid_to_name,
            party_companion_names,
        )
        ally_hp = snap.get("ally_hp", 15)
        snap["ally_name"] = ally_name
        recent_events.append(
            f"Our traveling companion {ally_name} is badly hurt / bleeding out (HP {ally_hp}%) at {loc_name}! Call out directly to {ally_name} and urge Blue or the squad to help her!"
        )
    elif ev == "combat_end":
        party_note = f" with {', '.join(party_companion_names)}" if party_companion_names else ""
        recent_events.append(
            f"The fight at {loc_name} just ended{party_note} and the threat is neutralized."
        )
    elif ev == "companion_hurt":
        recent_events.append(
            f"You are badly hurt and bleeding out during the fight at {loc_name}!"
        )
    elif ev == "companion_recovered":
        recent_events.append(
            f"You just recovered and got back on your feet at {loc_name}."
        )
    elif ev == "player_hurt":
        recent_events.append(
            f"Blue just took heavy damage (HP down to {player.get('hp', 35)}%) at {loc_name}! Call out to Blue with concern."
        )
    elif ev == "companion_item_given":
        given_name = comp.get("given_item") or comp.get("weapon") or "a new weapon"
        given_kind = comp.get("given_kind") or "gear"
        recent_events.append(
            f"Blue just handed you or had you equip '{given_name}' ({given_kind}) at {loc_name}! React directly to receiving or wearing '{given_name}' in character as Piper Wright."
        )
    elif ev == "player_pickup":
        pk_name = player.get("pickup_item") or "some salvage"
        pk_kind = player.get("pickup_kind") or "item"
        pk_val = int(player.get("pickup_val") or 0)
        pk_batch = int(player.get("pickup_batch_total") or 1)
        val_str = f", worth ~{pk_val} caps" if pk_val >= 20 and "bottlecap" not in pk_name.lower() else ""
        if pk_batch > 1:
            recent_events.append(
                f"Blue just looted {pk_batch} items at {loc_name}, with the most valuable prize being '{pk_name}' ({pk_kind}{val_str})! Make a witty reporter's comment about scoring '{pk_name}'."
            )
        else:
            recent_events.append(
                f"Blue just picked up '{pk_name}' ({pk_kind}{val_str}) at {loc_name}! Make a witty reporter's comment about '{pk_name}'."
            )
    elif ev == "player_gear_changed":
        cg_name = player.get("changed_gear") or weap_name
        cg_kind = player.get("changed_gear_kind") or "gear"
        recent_events.append(
            f"Blue just switched their {cg_kind} and equipped '{cg_name}' at {loc_name}! Comment on Blue equipping '{cg_name}'."
        )
    elif ev == "player_swimming":
        recent_events.append(
            f"Blue just jumped into the radioactive Commonwealth water and started swimming at {loc_name}! React to swimming in murky irradiated water."
        )
    elif ev == "player_rads":
        rads_val = player.get("rads", 50)
        recent_events.append(
            f"Geiger counters are clicking! Blue is taking radiation damage ({rads_val} rads) at {loc_name}! Warn Blue about the radiation."
        )
    elif ev == "player_drop_item":
        dr_name = player.get("dropped_item") or "an item"
        dr_kind = player.get("dropped_kind") or "item"
        recent_events.append(
            f"The player just dropped '{dr_name}' ({dr_kind}) on the ground at {loc_name}! Comment wittily on them dropping '{dr_name}'."
        )
    elif ev == "player_lockpicking":
        recent_events.append(
            f"The player just successfully picked a lock at {loc_name}! Make a playful investigative reporter's remark about lockpicking."
        )
    elif ev == "player_hacking":
        recent_events.append(
            f"The player just hacked into a computer terminal at {loc_name}! React with journalistic curiosity about what secrets might be on that terminal."
        )
    elif ev == "player_workbench_modding":
        furn_name = player.get("furniture_name") or "a workbench"
        recent_events.append(
            f"The player just finished crafting or modifying gear at {furn_name} in {loc_name}! Comment on their tinkering and craftsmanship."
        )
    elif ev == "player_sit_furniture":
        furn_name = player.get("furniture_name") or "a chair"
        furn_low = furn_name.lower()
        if any(w in furn_low for w in ("workbench", "station", "bench", "chemistry", "cooking", "power armor")):
            snap["event"] = "player_workbench_modding"
            recent_events.append(
                f"The player just stepped up to {furn_name} at {loc_name} to modify or craft gear! Comment on working at {furn_name}."
            )
        elif "terminal" in furn_low:
            snap["event"] = "player_hacking"
            recent_events.append(
                f"The player is accessing {furn_name} at {loc_name}! Comment on digging for digital scoops on that terminal."
            )
        else:
            recent_events.append(
                f"The player just sat down on {furn_name} at {loc_name} to take a breather. Make a relaxed remark about resting for a moment."
            )
    elif ev == "player_get_up":
        furn_name = player.get("furniture_name") or "their seat"
        recent_events.append(
            f"The player just stood up from {furn_name} at {loc_name}, ready to move out again."
        )
    elif ev == "player_sleep":
        hrs = player.get("sleep_hours") or 6
        furn_name = player.get("furniture_name") or "a bed"
        recent_events.append(
            f"The player just woke up after sleeping for {hrs} hour(s) in {furn_name} at {loc_name}! Greet them as they wake up."
        )
    elif ev == "player_wait":
        hrs = player.get("sleep_hours") or 3
        recent_events.append(
            f"The player just waited and passed {hrs} hour(s) at {loc_name}! Comment on passing the time and getting back on the trail."
        )
    elif ev == "player_sneak_start":
        recent_events.append(
            f"Blue just crouched into stealth mode at {loc_name} ({lighting_desc})! Whisper a quiet, hushed reporter remark about keeping our heads down."
        )
    elif ev == "player_power_armor_change":
        if player.get("power_armor"):
            recent_events.append(
                f"Blue just climbed into a heavy suit of Power Armor at {loc_name}! Comment on the heavy steel frame."
            )
        else:
            recent_events.append(
                f"Blue just stepped out of their Power Armor at {loc_name}! Comment on stretching their legs outside the armor."
            )
    elif ev == "player_overencumbered":
        recent_events.append(
            f"Blue is now over-encumbered from carrying too much salvage at {loc_name}! Tease Blue warmly about hoarding half the Commonwealth."
        )
    elif ev == "player_trespassing":
        recent_events.append(
            f"We are currently trespassing in a restricted area at {loc_name}! Make a conspiratorial investigative reporter remark about snooping where we shouldn't be."
        )
    elif ev == "player_radio_changed":
        if radio_on:
            recent_events.append(
                f"Blue just tuned the Pip-Boy radio to {radio_station} at {loc_name}! Comment on the music or broadcast."
            )
        else:
            recent_events.append(
                f"Blue just switched off the Pip-Boy radio at {loc_name} so we can hear our surroundings."
            )
    elif ev == "location_arrived":
        q_match = snap.get("quest_location_match")
        party_clause = f" alongside {', '.join(party_companion_names)}" if party_companion_names else ""
        if q_match:
            q_obj = (q_match.get("current_objectives") or [""])[0]
            obj_clause = f" to '{q_obj}'" if q_obj else ""
            recent_events.append(
                f"We just arrived at {loc_name} ({weather_str}){party_clause}, which is our active quest destination for '{q_match['title']}'{obj_clause}! Comment naturally on arriving at {loc_name} and tie it into our mission."
            )
        else:
            recent_events.append(
                f"We just arrived at {loc_name} ({weather_str}, {lighting_desc}){party_clause}! Make a sharp, observant in-character remark about {loc_name} and what awaits us here."
            )
    elif ev == "quest_progress":
        pq = snap.get("primary_quest") or {}
        if pq:
            q_title = pq.get("title", "our active quest")
            q_objs = pq.get("current_objectives") or []
            obj_str = f" — Current objective: '{q_objs[0]}'" if q_objs else ""
            recent_events.append(
                f"Our active quest '{q_title}' ({pq.get('category', 'Quest')}) just updated or progressed at {loc_name}{obj_str}! Comment naturally on our progress and what we need to tackle next."
            )
        else:
            recent_events.append(
                f"We just made progress on our mission at {loc_name}! Comment on our next lead."
            )
    elif ev == "location_cleared":
        recent_events.append(
            f"We just finished clearing out all threats at {loc_name} (Location Cleared)! Celebrate securing the area."
        )
    elif ev == "player_fall_damage":
        recent_events.append(
            f"Blue just took a hard fall from a high drop at {loc_name}! React with startled concern and dry humor."
        )
    elif ev == "player_vertibird":
        recent_events.append(
            f"Blue just boarded a Vertibird at {loc_name}! React to flying over the Commonwealth in a Vertibird."
        )
    elif ev == "player_crippled":
        limb_raw = str(snap.get("crippled_limb") or "limb").replace("Condition", " ").strip()
        recent_events.append(
            f"Blue just suffered a crippled limb ({limb_raw}) at {loc_name}! Call out with urgent concern and urge Blue to use a Stimpak!"
        )
    elif ev in ("affinity_like", "affinity_love"):
        recent_events.append(
            f"Blue just did something honorable or clever at {loc_name} that you really respect!"
        )
    elif ev in ("affinity_dislike", "affinity_hate"):
        recent_events.append(
            f"Blue just did something selfish or cruel at {loc_name} that you strongly disapprove of!"
        )
    elif ev == "weather_changed":
        recent_events.append(
            f"The weather around {loc_name} just shifted to {weather_str}! React naturally to the changing Commonwealth skies."
        )
    elif ev == "environment_shift":
        shift_kind = str(snap.get("env_shift_kind") or "").strip().lower()
        if shift_kind == "darkness":
            if is_interior:
                recent_events.append(
                    f"You and Blue moved into a dimmer, shadowy corner inside {loc_name} ({lighting_desc}). "
                    "Make a brief atmospheric remark about the moody shadows or quiet (do NOT claim it is pitch-black or that you cannot see a thing)."
                )
            else:
                recent_events.append(
                    f"You and Blue just stepped into pitch-dark surroundings at {loc_name} ({lighting_desc}). Make a sharp, atmospheric remark."
                )
        else:
            recent_events.append(
                f"Time of day just shifted around {loc_name} ({lighting_desc}, {weather_str}). Comment naturally on the changing light and hour."
            )
    elif not recent_events:
        party_clause = f" alongside {', '.join(party_companion_names)}" if party_companion_names else ""
        recent_events.append(
            f"Walking through {loc_name} ({weather_str}, {lighting_desc}) with the Sole Survivor{party_clause} (carrying {weap_name})."
        )

    p_name = personas.player_name()
    if p_name.strip().lower() not in ("", "blue"):
        recent_events = [re.sub(r"\bBlue\b", p_name, ev_txt) for ev_txt in recent_events]

    snap["recent_events"] = recent_events[-5:]
    return snap
