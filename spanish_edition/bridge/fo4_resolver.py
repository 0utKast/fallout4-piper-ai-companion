"""Resolución de FormIDs y Escáner Dinámico de Mods (.esp / .esm / .esl) para Snapshots Papyrus (Edición 100% Español)."""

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
    "perro",
    "albóndiga",
    "brahmin",
    "brahmán",
    "radroach",
    "mutaracha",
    "mole rat",
    "molerat",
    "rata topo",
    "radscorpion",
    "radescorpión",
    "deathclaw",
    "sanguinario",
    "mirelurk",
    "yao guai",
    "bloatfly",
    "moscas",
    "bloodbug",
    "chupasangre",
    "stingwing",
    "aguijoneador",
    "radstag",
    "ciervo",
    "cat",
    "gato",
    "mutant hound",
    "sabueso",
    "fev hound",
    "gorilla",
)

WEATHER_CLASS_NAMES = {
    -1: "Cielo cambiante del Yermo",
    0: "Cielo soleado y despejado",
    1: "Cielo encapotado del Yermo",
    2: "Lluvia en el Yermo",
    3: "Cielo polvoriento",
}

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
    0x0001D15C: "Albóndiga",
    0x0001D162: "Albóndiga",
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
            k in low_s for k in ("stranger", "jake", "forastero")
        ):
            return "Jake"
    s = re.sub(r"^(?:llama|enc|dlc\d+|cc[a-z0-9]+_|aa+|zz+|_+|npc_|comp_|companion_)", "", s, flags=re.IGNORECASE)
    s = re.sub(r"(?:Ref|Base|Actor|NPC|Template|Companion|Follower|\d+)$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    s = s.replace("_", " ").replace("-", " ").strip()
    return s if len(s) >= 3 else ""


def _sanitize_location_label(name: str, lang: str = "es") -> str:
    """Normaliza EditorIDs válidos y descarta EditorIDs internos tipo POIBoS101."""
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
    """Descarta EditorIDs técnicos internos (como DN054PowerArmorPaintJobPurchaseItem) de nombres de objetos."""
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
    """Devuelve True solo si es una revista de ventajas real de Fallout 4, nunca una nota o carta corriente."""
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


def _humanize_weather_label(raw: str, w_cls: int = 0, lang: str = "es", hour: int | None = None) -> tuple[str, bool]:
    """Convierte EditorIDs WTHR y clases climáticas en descripciones naturales y detecta tormentas radiactivas."""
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


def _load_plugin_strings_map(plugin_path: Path, lang: str = "es") -> dict[int, str]:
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
    lang: str = "es",
    fe_index: int | None = None,
) -> None:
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
                if flags & 0x00040000:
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
                        elif low_b in ("the stranger", "forastero", "el forastero", "jake", "jake evans") and (
                            "ss2" in pname_low or "simsettlement" in pname_low
                        ):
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
                                best_name = f"Exterior de {cleaned_c}"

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
    """Alias retrocompatible que devuelve el mapa de orden de carga completo (0x00..0xFD)."""
    full_order, _light_order = _read_load_order_maps(data_dirs, available_plugins)
    return full_order


def _scan_installed_mod_plugins(db: dict) -> None:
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
        _parse_plugin_records(item, mod_idx, db, lang="es", fe_index=fe_idx)


def _get_tagged_companion_names() -> list[str]:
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
            title = str(entry.get("title", "")).strip()
            if title and any(k in low for k in ("companion", "follower", "compañer", "grupo", "party")):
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
            "0": "Desarmado",
            "20": "Único Superviviente",
            str(0x01000813): "Mono del Refugio 33",
            str(0x01000820): "Lucy MacLean",
        }
    _scan_installed_mod_plugins(_FORMS_DB)
    return _FORMS_DB


def resolve_fid(fid: int | None, default: str = "") -> str:
    if not fid:
        return default
    db = build_or_load_forms_db()
    if str(fid) in db:
        return db[str(fid)]
    u32 = fid & 0xFFFFFFFF
    if str(u32) in db:
        return db[str(u32)]
    mod_byte = (u32 >> 24) & 0xFF
    low24 = u32 & 0x00FFFFFF
    if mod_byte == 0:
        return db.get(str(low24), default)
    if mod_byte == 0xFE:
        low12 = u32 & 0x00000FFF
        if low12 not in _AMBIGUOUS_ESL_LOW12 and f"esl:{low12}" in db:
            return db[f"esl:{low12}"]
        return default
    if low24 not in _AMBIGUOUS_MOD_LOW24:
        norm_custom = 0x01000000 | low24
        if str(norm_custom) in db:
            return db[str(norm_custom)]
    return default


def resolve_npc_fid(fid: int | None, for_companion: bool = False) -> str:
    """Resuelve el FormID base de un NPC_ sin colisionar nunca con registros ARMO/WEAP/MISC."""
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


_FACTION_LABELS_ES = {
    "forged": "Forjado",
    "raider": "Saqueador",
    "gunner": "Artillero",
    "triggerman": "Triggerman",
    "coa": "Hijo del Átomo",
    "bos": "Soldado de la Hermandad del Acero",
    "synth": "Synth",
    "institute": "Agente del Instituto",
    "railroad": "Agente del Ferrocarril",
    "minutemen": "Minuteman",
    "scavenger": "Carroñero",
    "super_mutant": "Supermutante",
    "feral_ghoul": "Necrófago salvaje",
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
    """Resuelve una etiqueta granular de PNJ/enemigo por nombre/TPLT -> facción Papyrus -> servoarmadura/arma, evitando 'Humano'."""
    base_name = resolve_npc_fid(base_fid) or _sanitize_actor_label(resolve_fid(base_fid))
    if base_name and base_name.lower() in ("human", "humano", "wastelander", "habitante del yermo"):
        base_name = ""
    if base_name:
        if power_armor and "servoarmadura" not in base_name.lower() and "power armor" not in base_name.lower():
            return f"{base_name} en servoarmadura"
        return base_name

    fac_tag = (faction or "").strip().lower()
    if fac_tag in _FACTION_LABELS_ES:
        lbl = _FACTION_LABELS_ES[fac_tag]
        if power_armor:
            return f"{lbl} en servoarmadura"
        return lbl

    race_name = _sanitize_actor_label(resolve_fid(race_fid))
    if race_name and race_name.lower() not in ("", "human", "humano"):
        if power_armor and "servoarmadura" not in race_name.lower() and "power armor" not in race_name.lower():
            return f"{race_name} en servoarmadura"
        return race_name

    if power_armor:
        return "enemigo en servoarmadura" if (hostile or dead) else "viajero en servoarmadura"

    weap_name = resolve_fid(weap_fid) if weap_fid else ""
    if weap_name and weap_name.lower() not in ("", "desarmado", "unarmed", "arma"):
        return f"enemigo armado con {weap_name}" if (hostile or dead) else f"viajero armado ({weap_name})"

    if hostile or dead:
        return "enemigo hostil"
    return "Habitante del Yermo"


def resolve_companion_name(
    base_fid: int | None,
    race_fid: int | None = None,
    slot_idx: int = 0,
    used_names: set[str] | None = None,
) -> str:
    name = resolve_npc_fid(base_fid, for_companion=True)
    if name and name.lower() in ("the stranger", "stranger", "el forastero", "forastero", "jake evans"):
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
    if race_name and any(k in race_name.lower() for k in ("dog", "perro")):
        return "Albóndiga"
    return "Compañera"


def _format_radio_station(radio_on: bool, radio_freq: float) -> str:
    if not radio_on:
        return "Apagada"
    if abs(radio_freq - 98.0) < 1.5:
        return "Radio Diamond City (Travis Miles)"
    if abs(radio_freq - 91.0) < 1.5:
        return "Radio Clásica"
    if abs(radio_freq - 84.0) < 1.5:
        return "Radio Libertad (Minutemen)"
    if abs(radio_freq - 101.0) < 1.5:
        return "Radio Silver Shroud"
    return f"Radio del Pip-Boy ({radio_freq:.1f} MHz)"


def _format_time_of_day(game_hour_str: str) -> str:
    try:
        hr = int(str(game_hour_str).split(":")[0])
    except (ValueError, IndexError):
        return "día"
    if 5 <= hr < 8:
        return "amanecer"
    if 8 <= hr < 12:
        return "mañana"
    if 12 <= hr < 17:
        return "tarde"
    if 17 <= hr < 20:
        return "atardecer"
    if 20 <= hr < 23:
        return "noche"
    return "madrugada"


def _resolve_event_ally_name(
    fid: int,
    explicit_name: str,
    party_fid_to_name: dict[int, str],
    party_companion_names: list[str],
    default_slot: int = 0,
) -> str:
    """Resuelve el nombre de un compañero en eventos de combate/curación exclusivamente entre miembros activos del grupo."""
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
    return "Compañera"


def enrich_papyrus_snapshot(snapshot: dict) -> dict:
    """Enriquece el snapshot de Papyrus con descripciones de eventos, compañeros y entorno en español."""
    global _LAST_LOCATION, _LAST_RAD_STORM
    if "loc_fid" not in snapshot and "weather_fid" not in snapshot:
        return snapshot

    snap = dict(snapshot)
    recent_events = list(snap.get("recent_events") or [])

    raw_loc = _sanitize_location_label(resolve_fid(snap.get("loc_fid")), lang="es")
    raw_cell = _sanitize_location_label(resolve_fid(snap.get("cell_fid")), lang="es")
    raw_ws = _sanitize_location_label(resolve_fid(snap.get("ws_fid")), lang="es")
    marker_name = _sanitize_location_label(resolve_fid(snap.get("marker_fid")), lang="es") if not snap.get("interior") else ""
    marker_dist = int(snap.get("marker_dist", -1)) if snap.get("marker_fid") else -1
    marker_dir = str(snap.get("marker_dir") or "").strip()

    generic_locs = {"", "commonwealth", "commonwealth wasteland", "yermo de la commonwealth", "wasteland", "el yermo"}
    loc_name = raw_loc or raw_cell or raw_ws or "Yermo de la Commonwealth"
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
                loc_name = f"Exterior de {marker_name}"
            elif 85 < marker_dist <= 200:
                loc_name = f"Cerca de {marker_name} ({marker_dist}m{dir_note})"
            elif 200 < marker_dist <= 550:
                dir_from = f" al {marker_dir} de" if marker_dir else " de"
                loc_name = f"Commonwealth (a {marker_dist}m{dir_from} {marker_name})"
        elif marker_name.lower() not in loc_name.lower() and 0 <= marker_dist <= 220:
            nearby_landmark_desc = f"{marker_name} ({marker_dist}m{dir_note})"
            snap["nearby_landmark"] = nearby_landmark_desc

    if snap.get("interior") and "Interior" not in loc_name and "Vault" not in loc_name and "Refugio" not in loc_name:
        loc_name = f"{loc_name} (Interior)"
    snap["location_name"] = loc_name
    if loc_name and loc_name != _LAST_LOCATION:
        if _LAST_LOCATION:
            recent_events.append(f"Habéis entrado en {loc_name} (viniendo de {_LAST_LOCATION})")
        _LAST_LOCATION = loc_name

    time_str = str(snap.get("game_hour", "12:00"))
    hour_int = _parse_game_hour(time_str)
    time_of_day = _format_time_of_day(time_str)

    if snap.get("interior"):
        weather_str = "Instalación interior"
        is_rad_storm = False
    else:
        w_fid = int(snap.get("weather_fid", 0) or 0)
        w_cls = int(snap.get("weather_class", 0) if snap.get("weather_class") is not None else 0)
        raw_w = resolve_fid(w_fid)
        weather_str, is_rad_storm = _humanize_weather_label(raw_w, w_cls, lang="es", hour=hour_int)
        out_w_fid = int(snap.get("out_weather_fid", 0) or 0)
        out_w_cls = int(snap.get("out_weather_class", 0) if snap.get("out_weather_class") is not None else 0)
        w_trans = int(snap.get("weather_trans", 100) if snap.get("weather_trans") is not None else 100)
        if out_w_fid and w_trans < 65:
            out_w_str, out_is_rad = _humanize_weather_label(resolve_fid(out_w_fid), out_w_cls, lang="es", hour=hour_int)
            if out_is_rad and not is_rad_storm:
                weather_str = out_w_str
                is_rad_storm = True
            elif not raw_w and out_w_str and w_cls <= 0:
                weather_str = out_w_str
        if "glowing sea" in loc_name.lower() or "mar resplandeciente" in loc_name.lower():
            is_rad_storm = True
    snap["weather"] = weather_str

    if is_rad_storm and not _LAST_RAD_STORM:
        recent_events.append("¡Acaba de desatarse una tormenta radiactiva verde en la Commonwealth!")
        if snap.get("event") == "heartbeat":
            snap["event"] = "radiation_storm"
    _LAST_RAD_STORM = is_rad_storm

    player = dict(snap.get("player") or {})
    if "weapon_fid" in player:
        w_fid = player.get("weapon_fid", 0)
        player["weapon"] = resolve_fid(w_fid, "Desarmado" if w_fid == 0 else "Arma de fuego")
    if player.get("gear_fid"):
        gfid_p = player.get("gear_fid", 0)
        gkind_p = player.get("gear_kind") or "gear"
        default_pg = "un arma nueva" if gkind_p == "weapon" else ("un atuendo nuevo" if gkind_p == "armor" else "equipo nuevo")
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
            "magazine": "una revista de antes de la guerra",
            "bobblehead": "un Cabezón de Vault-Tec",
            "note": "una nota",
            "weapon": "un arma",
            "armor": "una pieza de armadura",
        }
        default_pk = default_pk_map.get(pkind_p, "algo de chatarra o equipo")
        base_pk_name = raw_pk or default_pk
        if pfid_p == 15 or base_pk_name.lower() in ("chapa", "chapas", "bottlecap", "caps"):
            pk_display = f"{pk_count} chapas" if pk_count > 1 else "una chapa"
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
        player["dropped_item"] = resolve_fid(dfid_p, "algo de equipo")
        player["dropped_kind"] = dkind_p
    if player.get("furn_fid"):
        ffid_p = player.get("furn_fid", 0)
        player["furniture_name"] = resolve_fid(ffid_p, "un asiento")
    if player.get("talking_to_fid"):
        tt_name = resolve_npc_fid(int(player.get("talking_to_fid") or 0))
        if _is_plausible_notable_name(tt_name) and tt_name not in ("Player", "Sole Survivor", "Único Superviviente", "Piper Wright"):
            player["talking_to"] = tt_name
    if "in_power_armor" in player and "power_armor" not in player:
        player["power_armor"] = bool(player.get("in_power_armor"))
    snap["player"] = player

    comp = dict(snap.get("companion") or {})
    if "weapon_fid" in comp:
        cw_fid = comp.get("weapon_fid", 0)
        comp["weapon"] = resolve_fid(cw_fid, "Pistola de 10 mm" if cw_fid == 0 else "Arma de fuego")
    if "given_fid" in comp and comp.get("given_fid"):
        gfid = comp.get("given_fid", 0)
        gkind = comp.get("given_kind") or "item"
        default_g = "un arma nueva" if gkind == "weapon" else ("una armadura nueva" if gkind == "armor" else "equipo nuevo")
        comp["given_item"] = resolve_fid(gfid, default_g)
    snap["companion"] = comp

    # Compañeros de grupo activos (resolución en 2 pasadas: FormID exacto primero, respaldo libre después)
    tagged_lows = {t.lower() for t in _get_tagged_companion_names()}
    party_raw = snap.get("party_raw") or []
    resolved_party_names: list[str] = [""] * len(party_raw)
    used_companion_names: set[str] = set()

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
        if npc_direct and npc_direct.lower() in ("the stranger", "stranger", "el forastero", "forastero", "jake evans"):
            npc_direct = "Jake"
        if _is_plausible_companion_name(npc_direct):
            resolved_party_names[idx] = npc_direct
            used_companion_names.add(npc_direct)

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
        cname = resolved_party_names[idx] or "Compañera"
        if cname in ("Piper Wright", "Player", "Sole Survivor", "Único Superviviente"):
            continue
        if bfid:
            party_base_fids.add(bfid)
            party_fid_to_name[bfid] = cname
            party_fid_to_name[bfid & 0x00FFFFFF] = cname
        cweap = resolve_fid(pitem.get("weap_fid", 0), "Arma de fuego")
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
            act_parts.append("¡HERIDA DE GRAVEDAD / CAÍDA!")
        elif ccombat:
            if combat_target:
                act_parts.append(f"combatiendo contra {combat_target} con {cweap}")
            else:
                act_parts.append(f"en combate con {cweap}")
        elif csleep:
            act_parts.append("durmiendo")
        elif csit:
            act_parts.append("sentada descansando")
        elif cfavor:
            act_parts.append("cumpliendo una orden directa")
        elif ctalk:
            act_parts.append("hablando cerca")
        elif csprint:
            act_parts.append("esprintando a nuestro lado")
        elif csneak:
            act_parts.append("agachada en sigilo" + (f" ({cweap} desenfundada)" if cweap_drawn else ""))
        elif cweap_drawn:
            act_parts.append(f"en guardia con {cweap} desenfundada")
        else:
            act_parts.append(f"viajando con nosotros ({cweap})")
        if cpa:
            act_parts.append("en Servoarmadura")
        if chp < 65 and not cbleed:
            act_parts.append(f"herida (Salud {chp}%)")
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
        if name in ("Piper Wright", "Player", "Sole Survivor", "Único Superviviente") or name in party_companion_names:
            continue

        low_check = f"{name} {race_name}".lower()
        is_animal = any(k in low_check for k in ANIMAL_KEYWORDS)

        if dead:
            nearby_corpses.append(f"{name} ({dist_m}m)")
        elif hostile or in_combat:
            combat_enemies.append(f"{name} ({dist_m}m)")

        if is_animal:
            nearby_animals.append({"kind": name, "distance_m": dist_m, "dead": dead})
        else:
            disp = "muerto" if dead else ("hostil" if hostile else "neutral")
            nearby_humans.append({"kind": name, "distance_m": dist_m, "dead": dead, "disposition": disp})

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

    notables_raw = snap.get("notables_raw") or []
    nearby_notables: list[dict] = []
    generic_npc_labels = {
        "",
        "settler",
        "colono",
        "colona",
        "wastelander",
        "habitante del yermo",
        "resident",
        "residente",
        "diamond city security",
        "seguridad de diamond city",
        "minuteman",
        "guard",
        "guardia",
        "raider",
        "saqueador",
        "gunner",
        "artillero",
        "piper wright",
        "player",
        "sole survivor",
        "único superviviente",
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
            nact = "en plena escena/conversación"
        elif nitem.get("talking"):
            nact = "hablando"
        elif nitem.get("sitting"):
            nact = "sentado cerca"
        else:
            nact = "cerca"
        nearby_notables.append({"name": nname, "distance_m": ndist, "activity": nact})
    if nearby_notables:
        snap["nearby_notables"] = nearby_notables

    light_val = int(snap.get("light_level", 75))
    is_interior = bool(snap.get("interior", False))
    is_daytime_outdoor = (not is_interior) and (7 <= hour_int < 19)
    if is_daytime_outdoor:
        if light_val < 25:
            lighting_desc = f"zona sombreada (de día, luz {light_val}/100)"
        elif light_val <= 55:
            lighting_desc = f"sombra parcial (luz {light_val}/100)"
        else:
            lighting_desc = f"plena luz del día (luz {light_val}/100)"
    elif is_interior:
        if light_val < 8:
            lighting_desc = f"interior muy tenue / en penumbra (luz {light_val}/100)"
        elif light_val < 30:
            lighting_desc = f"interior en penumbra / con sombras (luz {light_val}/100)"
        elif light_val <= 60:
            lighting_desc = f"interior con luz moderada (luz {light_val}/100)"
        else:
            lighting_desc = f"interior bien iluminado (luz {light_val}/100)"
    else:
        if light_val <= 15:
            lighting_desc = f"oscuridad casi total / sombras densas (luz {light_val}/100)"
        elif light_val < 30:
            lighting_desc = f"noche oscura / poca luz (luz {light_val}/100)"
        elif light_val <= 55:
            lighting_desc = f"penumbra / poca luz (luz {light_val}/100)"
        else:
            lighting_desc = f"bien iluminado (luz {light_val}/100)"

    radio_on = bool(snap.get("radio_on", False))
    radio_freq = float(snap.get("radio_freq", 0.0))
    radio_station = _format_radio_station(radio_on, radio_freq)
    loc_cleared = bool(snap.get("loc_cleared", False))

    raw_yr = int(snap.get("game_year", 2287) or 2287)
    full_year = (2000 + raw_yr) if (0 < raw_yr < 1000) else raw_yr
    g_month = max(1, min(12, int(snap.get("game_month", 10) or 10)))
    g_day = max(1, min(31, int(snap.get("game_day", 23) or 23)))
    month_names_es = (
        "",
        "enero",
        "febrero",
        "marzo",
        "abril",
        "mayo",
        "junio",
        "julio",
        "agosto",
        "septiembre",
        "octubre",
        "noviembre",
        "diciembre",
    )
    calendar_date = f"{g_day} de {month_names_es[g_month]} de {full_year}"
    holiday_str = ""
    if g_month == 10 and g_day == 31:
        holiday_str = "Halloween (31 de octubre — ¡Diamond City se decora por Halloween!)"
    elif g_month == 12 and g_day == 25:
        holiday_str = "Día de Navidad (25 de diciembre — ¡luces y árboles navideños en Diamond City!)"
    elif g_month == 10 and g_day == 23:
        holiday_str = "Aniversario de la Gran Guerra (23 de octubre)"

    diff_code = int(snap.get("difficulty", 2) if snap.get("difficulty") is not None else 2)
    diff_map_es = {
        0: "Muy fácil",
        1: "Fácil",
        2: "Normal",
        3: "Difícil",
        4: "Muy difícil",
        5: "Supervivencia",
        6: "Modo Supervivencia (Extremo — hambre, sed, sueño, enfermedades y sin viaje rápido)",
    }
    difficulty_name = diff_map_es.get(diff_code, "Normal")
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
    weap_name = player.get("weapon", "arma")
    if ev == "what_do_you_think":
        snap["event"] = "hotkey"
        snap["hotkey"] = "what_do_you_think"
        recent_events.append(
            f"El Único Superviviente se gira hacia ti en {loc_name} ({weather_str}, {lighting_desc}, armado con {weap_name}) y te pregunta qué opinas ahora mismo."
        )
    elif ev == "wait_here":
        snap["event"] = "hotkey"
        snap["hotkey"] = "wait_here"
        recent_events.append(f"El Único Superviviente te pide que esperes aquí en {loc_name} y vigiles.")
    elif ev == "follow_me":
        snap["event"] = "hotkey"
        snap["hotkey"] = "follow_me"
        recent_events.append(f"El Único Superviviente te hace una señal para que vuelvas a seguirle por {loc_name}.")
    elif ev == "campfire":
        recent_events.append(
            f"Descansando un momento en {loc_name}. El Único Superviviente te pide que cuentes una historia sobre Publick Occurrences, tu hermana Nat, Diamond City o la Commonwealth."
        )
    elif ev == "summoned":
        recent_events.append(
            f"Acabas de unirte al Único Superviviente del Refugio 111 en {loc_name} ({weather_str}). ¡Salúdale con alegría como Piper Wright!"
        )
    elif ev == "combat_start":
        enemies_str = ", ".join(combat_enemies) if combat_enemies else "enemigos hostiles del Yermo"
        party_note = f" junto a {', '.join(party_companion_names)}" if party_companion_names else ""
        recent_events.append(f"¡Acaba de empezar un combate en {loc_name}{party_note} contra {enemies_str}!")
    elif ev == "combat_taunt":
        enemies_str = ", ".join(combat_enemies) if combat_enemies else "enemigos sin identificar"
        target_enemy = combat_enemies[0].split(" (")[0] if combat_enemies else "enemigo hostil"
        snap["taunt_target"] = target_enemy
        if target_enemy == "enemigo hostil":
            recent_events.append(
                f"¡Intenso tiroteo en curso en {loc_name} contra enemigos sin identificar! ¡Grita una provocación genérica en segunda persona SIN inventar ni adivinar ninguna facción o especie (NO digas saqueador, synth, necrófago, mutante ni carroñero) y NO te dirijas a Azul!"
            )
        else:
            recent_events.append(
                f"¡Intenso tiroteo en curso en {loc_name} contra {enemies_str}! ¡Grita una provocación de combate DIRECTAMENTE A ese {target_enemy} en segunda persona — llámalo SOLO {target_enemy} y NO te dirijas a Azul!"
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
            or (dead_names[0] if dead_names else (combat_enemies[0].split(" (")[0] if combat_enemies else "un enemigo"))
        )
        snap["killed_enemy"] = killed_target

        killer_role = (snap.get("killer_role") or "player").strip().lower()
        killer_fid = snap.get("killer_fid", 0)
        snap["killer_role"] = killer_role

        if killer_role == "piper":
            snap["killer_name"] = "Piper"
            recent_events.append(
                f"¡TÚ MISMA (Piper Wright) acabas de dar el disparo mortal y abatir a {killed_target} en {loc_name}! Celebra tu propia puntería con ingenio periodístico — ¡NO atribuyas esta baja a Azul!"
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
                f"¡Nuestra compañera {ally_name} acaba de abatir a {killed_target} en {loc_name}! ¡Háblale DIRECTAMENTE A {ally_name} en segunda persona felicitándola ('¡Buen tiro, {ally_name}!') — NO hables de {ally_name} en tercera persona con Azul!"
            )
        elif killer_role == "team":
            snap["killer_name"] = "el grupo"
            recent_events.append(
                f"¡{killed_target} acaba de caer en {loc_name} (no está claro quién dio el golpe final — reacciona a la caída de {killed_target} SIN atribuir el disparo a {personas.player_name()})!"
            )
        else:
            snap["killer_name"] = personas.player_name()
            recent_events.append(f"¡Azul acaba de abatir a {killed_target} en {loc_name} (usando {weap_name})!")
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
                f"¡Nuestra compañera {healer_name} te acaba de curar a TI (Piper) en {loc_name}! ¡Háblale DIRECTAMENTE A {healer_name} en segunda persona dándole las gracias!"
            )
        elif healer_role == "ally" and target_role == "player" and healer_name:
            recent_events.append(
                f"¡Nuestra compañera {healer_name} acaba de curar a Azul en {loc_name}! ¡Háblale DIRECTAMENTE A {healer_name} en segunda persona felicitándola por salvarle!"
            )
        elif healer_role == "ally" and healer_name and healer_name != ally_name:
            recent_events.append(
                f"¡Nuestra compañera {healer_name} acaba de curar y atender a {ally_name} en {loc_name}! ¡Háblale DIRECTAMENTE A {healer_name} (y a {ally_name}) elogiando el trabajo en equipo!"
            )
        else:
            recent_events.append(
                f"¡Azul acaba de curar y atender a nuestra compañera {ally_name} con un Estimulante en {loc_name}! ¡Háblale DIRECTAMENTE A {ally_name} preguntándole cómo está (y reconociendo la ayuda de Azul)!"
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
            f"¡Nuestra compañera {ally_name} está gravemente herida (salud al {ally_hp}%) en {loc_name}! ¡Grita directamente a {ally_name} y pide ayuda urgente para ella!"
        )
    elif ev == "combat_end":
        party_note = f" junto a {', '.join(party_companion_names)}" if party_companion_names else ""
        recent_events.append(f"El combate en {loc_name}{party_note} acaba de terminar y la amenaza ha sido neutralizada.")
    elif ev == "companion_hurt":
        recent_events.append(f"¡Estás gravemente herida durante el combate en {loc_name}!")
    elif ev == "companion_recovered":
        recent_events.append(f"Te acabas de recuperar y volver a poner en pie en {loc_name}.")
    elif ev == "player_hurt":
        recent_events.append(
            f"¡Azul acaba de recibir mucho daño (salud al {player.get('hp', 35)}%) en {loc_name}! Avisa a Azul con preocupación."
        )
    elif ev == "companion_item_given":
        given_name = comp.get("given_item") or comp.get("weapon") or "un arma nueva"
        given_kind = comp.get("given_kind") or "equipo"
        recent_events.append(
            f"¡Azul te acaba de entregar o hacer equipar '{given_name}' ({given_kind}) en {loc_name}! Reacciona directamente al recibir o llevar '{given_name}' como Piper Wright."
        )
    elif ev == "player_pickup":
        pk_name = player.get("pickup_item") or "algo de chatarra o equipo"
        pk_kind = player.get("pickup_kind") or "objeto"
        pk_val = int(player.get("pickup_val") or 0)
        pk_batch = int(player.get("pickup_batch_total") or 1)
        val_str = f", valor ~{pk_val} chapas" if pk_val >= 20 and "chapa" not in pk_name.lower() else ""
        if pk_batch > 1:
            recent_events.append(
                f"¡Azul acaba de saquear {pk_batch} objetos en {loc_name}, siendo el hallazgo más valioso '{pk_name}' ({pk_kind}{val_str})! Haz un comentario ingenioso de periodista sobre '{pk_name}'."
            )
        else:
            recent_events.append(
                f"¡Azul acaba de recoger '{pk_name}' ({pk_kind}{val_str}) en {loc_name}! Haz un comentario ingenioso de periodista sobre '{pk_name}'."
            )
    elif ev == "player_gear_changed":
        cg_name = player.get("changed_gear") or weap_name
        cg_kind = player.get("changed_gear_kind") or "equipo"
        recent_events.append(
            f"¡Azul acaba de cambiar su {cg_kind} y equiparse '{cg_name}' en {loc_name}! Comenta el cambio a '{cg_name}'."
        )
    elif ev == "player_swimming":
        recent_events.append(
            f"¡Azul acaba de meterse a nadar en el agua radiactiva de la Commonwealth en {loc_name}! Reacciona a este chapuzón radiactivo."
        )
    elif ev == "player_rads":
        rads_val = player.get("rads", 50)
        recent_events.append(
            f"¡El contador Geiger no para de pitar! Azul está recibiendo radiación ({rads_val} rads) en {loc_name}. Avisa a Azul sobre la radiación."
        )
    elif ev == "player_drop_item":
        dr_name = player.get("dropped_item") or "un objeto"
        dr_kind = player.get("dropped_kind") or "objeto"
        recent_events.append(
            f"¡El jugador acaba de tirar o soltar '{dr_name}' ({dr_kind}) al suelo en {loc_name}! Haz un comentario ingenioso sobre haber soltado '{dr_name}'."
        )
    elif ev == "player_lockpicking":
        recent_events.append(
            f"¡El jugador acaba de forzar una cerradura con éxito en {loc_name}! Haz un comentario cómplice de periodista de investigación sobre forzar cerraduras."
        )
    elif ev == "player_hacking":
        recent_events.append(
            f"¡El jugador acaba de hackear un terminal informático en {loc_name}! Reacciona con curiosidad periodística por los secretos que pueda guardar ese terminal."
        )
    elif ev == "player_workbench_modding":
        furn_name = player.get("furniture_name") or "un banco de trabajo"
        recent_events.append(
            f"¡El jugador acaba de fabricar o modificar equipo en {furn_name} en {loc_name}! Comenta su habilidad en el taller."
        )
    elif ev == "player_sit_furniture":
        furn_name = player.get("furniture_name") or "una silla"
        furn_low = furn_name.lower()
        if any(w in furn_low for w in ("banco", "central", "taller", "estación", "química", "cocina", "servoarmadura", "armaduras", "armas", "workbench", "station")):
            snap["event"] = "player_workbench_modding"
            recent_events.append(
                f"¡El jugador se acaba de poner a usar {furn_name} en {loc_name} para modificar o fabricar equipo! Comenta el trabajo en {furn_name}."
            )
        elif "terminal" in furn_low:
            snap["event"] = "player_hacking"
            recent_events.append(
                f"¡El jugador está accediendo a {furn_name} en {loc_name}! Comenta la búsqueda de exclusivas en ese terminal."
            )
        else:
            recent_events.append(
                f"El jugador se acaba de sentar en {furn_name} en {loc_name} para tomarse un respiro. Haz un comentario relajado sobre descansar un momento."
            )
    elif ev == "player_get_up":
        furn_name = player.get("furniture_name") or "su asiento"
        recent_events.append(
            f"El jugador se acaba de levantar de {furn_name} en {loc_name}, listo para volver a ponerse en marcha."
        )
    elif ev == "player_sleep":
        hrs = player.get("sleep_hours") or 6
        furn_name = player.get("furniture_name") or "una cama"
        recent_events.append(
            f"¡El jugador se acaba de despertar tras dormir {hrs} hora(s) en {furn_name} en {loc_name}! Salúdale al despertar."
        )
    elif ev == "player_wait":
        hrs = player.get("sleep_hours") or 3
        recent_events.append(
            f"¡El jugador acaba de esperar {hrs} hora(s) en {loc_name}! Comenta la espera y el volver a ponerse en marcha."
        )
    elif ev == "player_sneak_start":
        recent_events.append(
            f"¡Azul se acaba de agachar en modo sigilo en {loc_name} ({lighting_desc})! Susurra un comentario prudente y en voz baja sobre no hacer ruido."
        )
    elif ev == "player_power_armor_change":
        if player.get("power_armor"):
            recent_events.append(
                f"¡Azul se acaba de subir a una Servoarmadura pesada en {loc_name}! Comenta el blindaje de acero."
            )
        else:
            recent_events.append(
                f"¡Azul acaba de salir de su Servoarmadura en {loc_name}! Comenta el volver a caminar sin el chasis pesado."
            )
    elif ev == "player_overencumbered":
        recent_events.append(
            f"¡Azul va sobrecargado de peso por llevar demasiada chatarra en {loc_name}! Bromea con cariño sobre su manía de cargar con media Commonwealth."
        )
    elif ev == "player_trespassing":
        recent_events.append(
            f"¡Estáis allanando una propiedad o zona restringida en {loc_name}! Haz un comentario cómplice de periodista husmeando donde no os han invitado."
        )
    elif ev == "player_radio_changed":
        if radio_on:
            recent_events.append(
                f"¡Azul acaba de sintonizar {radio_station} en la radio del Pip-Boy en {loc_name}! Comenta la música o la emisora."
            )
        else:
            recent_events.append(
                f"Azul acaba de apagar la radio del Pip-Boy en {loc_name} para escuchar mejor el entorno."
            )
    elif ev == "location_arrived":
        q_match = snap.get("quest_location_match")
        party_clause = f" junto a {', '.join(party_companion_names)}" if party_companion_names else ""
        if q_match:
            q_obj = (q_match.get("current_objectives") or [""])[0]
            obj_clause = f" con el objetivo '{q_obj}'" if q_obj else ""
            recent_events.append(
                f"¡Acabáis de llegar a {loc_name} ({weather_str}){party_clause}, que coincide con el destino de vuestra misión activa '{q_match['title']}'{obj_clause}! Comenta con naturalidad la llegada a {loc_name} y conéctalo con la misión."
            )
        else:
            recent_events.append(
                f"¡Acabáis de llegar a {loc_name} ({weather_str}, {lighting_desc}){party_clause}! Haz un comentario agudo y observador como Piper sobre {loc_name}."
            )
    elif ev == "quest_progress":
        pq = snap.get("primary_quest") or {}
        if pq:
            q_title = pq.get("title", "nuestra misión activa")
            q_objs = pq.get("current_objectives") or []
            obj_str = f" — Objetivo actual: '{q_objs[0]}'" if q_objs else ""
            recent_events.append(
                f"¡Vuestra misión activa '{q_title}' ({pq.get('category', 'Misión')}) acaba de avanzar en {loc_name}{obj_str}! Comenta con naturalidad el progreso y el siguiente paso."
            )
        else:
            recent_events.append(f"¡Acabáis de avanzar en vuestra misión en {loc_name}! Comenta el siguiente paso.")
    elif ev == "location_cleared":
        recent_events.append(
            f"¡Acabáis de despejar todas las amenazas de {loc_name} (Zona despejada)! Celebra haber asegurado el lugar."
        )
    elif ev == "player_fall_damage":
        recent_events.append(
            f"¡Azul acaba de sufrir una caída desde gran altura en {loc_name}! Reacciona con susto y humor preguntando si sigue de una pieza."
        )
    elif ev == "player_vertibird":
        recent_events.append(
            f"¡Azul acaba de subir a un Vertibird en {loc_name}! Reacciona a sobrevolar la Commonwealth en un Vertibird."
        )
    elif ev == "player_crippled":
        limb_raw = str(snap.get("crippled_limb") or "una extremidad").replace("Condition", " ").strip()
        recent_events.append(
            f"¡Azul acaba de sufrir una fractura grave ({limb_raw}) en {loc_name}! ¡Avísale con urgencia para que use un Estimulante!"
        )
    elif ev in ("affinity_like", "affinity_love"):
        recent_events.append(
            f"¡Azul acaba de hacer algo noble o ingenioso en {loc_name} que te ha gustado mucho!"
        )
    elif ev in ("affinity_dislike", "affinity_hate"):
        recent_events.append(
            f"¡Azul acaba de hacer algo egoísta o cruel en {loc_name} que desapruebas por completo!"
        )
    elif ev == "weather_changed":
        recent_events.append(
            f"¡El clima en {loc_name} acaba de cambiar a {weather_str}! Reacciona con naturalidad al cambio en el cielo de la Commonwealth."
        )
    elif ev == "environment_shift":
        shift_kind = str(snap.get("env_shift_kind") or "").strip().lower()
        if shift_kind == "darkness":
            if is_interior:
                recent_events.append(
                    f"Azul y tú entrasteis en un rincón más sombrío dentro de {loc_name} ({lighting_desc}). "
                    "Haz un comentario atmosférico breve sobre las sombras o el silencio inquietante (NO digas que está completamente a oscuras ni que no ves nada)."
                )
            else:
                recent_events.append(
                    f"Azul y tú acabáis de entrar en una zona muy oscura en {loc_name} ({lighting_desc}). Haz un comentario atmosférico y alerta."
                )
        else:
            recent_events.append(
                f"La luz y la hora del día acaban de cambiar en {loc_name} ({lighting_desc}, {weather_str}). Comenta con naturalidad el cambio de ambiente."
            )
    elif not recent_events:
        party_clause = f" junto a {', '.join(party_companion_names)}" if party_companion_names else ""
        recent_events.append(
            f"Caminando por {loc_name} ({weather_str}, {lighting_desc}) junto al Único Superviviente{party_clause} (que lleva {weap_name})."
        )

    p_name = personas.player_name()
    if p_name.strip().lower() not in ("", "azul", "blue"):
        recent_events = [re.sub(r"\b(Azul|Blue)\b", p_name, ev_txt) for ev_txt in recent_events]

    snap["recent_events"] = recent_events[-5:]
    return snap
