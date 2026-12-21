"""Builds context-rich English system and user messages for Piper Wright with Progressive Story & Affinity Tracking, Pinpoint Landmark Location Awareness, 2nd-Person Companion/Enemy Addressing, Custom Trait Sliders, and Multi-Turn RAG."""

import random
import re
from pathlib import Path

import personas
from lore_rag import get_active_persona_text, get_lore_rag

HERE = Path(__file__).parent
RULES = HERE / "prompts" / "rules.md"

_LOCATION_QUESTION_WORDS = (
    "where",
    "place",
    "location",
    "here",
    "outside",
    "near",
    "nearby",
    "street",
    "building",
    "area",
    "landmark",
    "neighborhood",
    "town",
    "city",
    "diamond",
    "sanctuary",
    "commonwealth",
    "goodneighbor",
    "jamaica",
    "lexington",
    "concord",
    "quincy",
    "bunker",
    "castle",
    "vault",
    "far harbor",
    "nuka",
    "around",
    "see",
    "dark",
    "weather",
    "fog",
    "rain",
)

STORY_MILESTONE_LABELS_EN = {
    "min_concord": "Rescued Preston Garvey and the Quincy survivors at Concord",
    "nick_rescued": "Rescued Detective Nick Valentine from Skinny Malone in Vault 114",
    "kellogg_dead": "Tracked down and eliminated Institute mercenary Conrad Kellogg at Fort Hagen",
    "prydwen_arrived": "Witnessed the Brotherhood of Steel airship Prydwen arrive over the Commonwealth",
    "memory_den": "Explored Kellogg's cybernetic memories with Dr. Amari at the Memory Den in Goodneighbor",
    "virgil_found": "Crossed the radioactive Glowing Sea and found runaway Institute scientist Dr. Brian Virgil",
    "courser_chip": "Hunted down the Institute Courser at Greenetech Genetics and recovered the Courser Chip",
    "breached_institute": "Built the Signal Interceptor, teleported inside the Institute, and discovered 'Father' is Blue's grown-up son Shaun",
    "castle_retaken": "Retook The Castle from the Mirelurk Queen with the Minutemen",
    "joined_railroad": "Made contact with Desdemona and the Railroad beneath Old North Church",
    "joined_bos": "Boarded the Prydwen and met Elder Maxson's Brotherhood of Steel",
    "danse_synth": "Uncovered the shocking truth that Paladin Danse is listed as a synth",
    "institute_destroyed": "Destroyed the Institute in 'The Nuclear Option'—the biggest front-page headline in Publick Occurrences history",
    "institute_wins": "The Institute took control of the Commonwealth—prompting Piper's somber article 'Fear the Future?'",
}

_REPORTER_KEYWORDS = (
    "reporter",
    "journalist",
    "publick occurrences",
    "newspaper",
    "journalism",
    "periodista",
    "reportera",
)

_LOCKPICK_ANGLES_EN = (
    "tease their nimble wrist work with that bobby pin without repeating your last lockpick line",
    "wonder aloud what kind of pre-war secret or stash is hiding behind that freshly popped lock",
    "make a playful Diamond City breaking-and-entering quip about how smoothly those tumblers clicked",
    "hope aloud that the container actually holds decent salvage instead of a pre-war fork and two caps",
    "joke about keeping lookout while they crack locks faster than Danny Sullivan opens gates",
    "compliment the clean click of that lock opening with dry Boston street wit",
)

_HACK_ANGLES_EN = (
    "react with investigative curiosity about what pre-war emails or shady secrets are on that terminal",
    "compliment their knack for bypassing RobCo passwords without getting locked out",
    "make a dry remark about snooping through someone else's glowing green screen",
    "joke that you'd hire them as Publick Occurrences' head technical researcher after cracking that terminal",
)


_INTERROGATIVE_STARTS_EN = (
    "where",
    "what",
    "who",
    "whom",
    "whose",
    "why",
    "how",
    "when",
    "which",
    "can ",
    "could ",
    "do ",
    "does ",
    "did ",
    "is ",
    "are ",
    "will ",
    "would ",
    "should ",
    "tell me",
    "have you",
)

_NON_PLACE_WORDS_EN = {
    "not",
    "combat",
    "danger",
    "trouble",
    "love",
    "agreement",
    "hurry",
    "rush",
    "stealth",
    "war",
    "good shape",
    "bad shape",
    "peace",
    "luck",
    "charge",
    "progress",
    "motion",
    "time",
    "a hurry",
    "a rush",
    "a fight",
    "a firefight",
    "the dark",
    "power armor",
}


def _smart_location_title(loc_str: str) -> str:
    minor = {"of", "the", "at", "in", "on", "near", "by", "and", "to"}
    words = loc_str.split()
    out: list[str] = []
    for idx, w in enumerate(words):
        if any(c.isupper() for c in w):
            out.append(w)
        elif idx > 0 and w.lower() in minor:
            out.append(w.lower())
        else:
            out.append(w.capitalize())
    return " ".join(out)


def extract_player_location_override(player_text: str) -> str:
    """Extracts an explicit declarative location statement/correction from player chat (never from questions)."""
    raw = (player_text or "").strip()
    if not raw or "?" in raw:
        return ""
    low_lead = raw.lower().lstrip()
    if low_lead.startswith(_INTERROGATIVE_STARTS_EN):
        return ""

    patterns = (
        r"(?:^|[.!?;]\s*)(?:no[,\s]+)?we(?:'re|\s+are)\s+not\s+(?:in|at|near|outside|inside)\s+[^.,;!?]+[,;.\s]+(?:we(?:'re|\s+are)\s+)?(?:in|at|outside|near|inside)\s+(?:the\s+)?([A-Za-z0-9][A-Za-z0-9'’\-\s]{1,42})",
        r"^(?:no[,\s]+|actually[,\s]+|listen[,\s]+|hey[,\s]+|piper[,\s]+)*(?:we(?:'re|\s+are)|i(?:'m|\s+am)|this\s+is)\s+(?:right\s+now\s+|currently\s+|actually\s+|standing\s+|still\s+)?(?:in|at|outside|near|inside)\s+(?:the\s+)?([A-Za-z0-9][A-Za-z0-9'’\-\s]{1,42})",
    )
    cand = ""
    for pat in patterns:
        m = re.search(pat, raw, flags=re.IGNORECASE)
        if m:
            cand = m.group(1).strip()
            break
    if not cand:
        return ""

    cand = re.split(r"[.!?\n;]+", cand)[0].strip()
    cand = re.sub(
        r"(?:,\s*|\s+)(?:right\s+now|currently|again|piper|blue|scott|actually|now|man|girl|pal)\b.*$",
        "",
        cand,
        flags=re.IGNORECASE,
    ).strip(" ,.;:'\"")
    if not cand or len(cand) < 2 or len(cand.split()) > 5:
        return ""
    if cand.lower() in _NON_PLACE_WORDS_EN or any(w in cand.lower().split() for w in ("not", "combat", "trouble", "danger", "fight")):
        return ""
    return _smart_location_title(cand)


def _norm_question_tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]{2,}", (text or "").lower()) if len(w) >= 2}


def _is_question_like(text: str) -> bool:
    raw = (text or "").strip()
    if not raw:
        return False
    if "?" in raw:
        return True
    s = re.sub(r"\s+", " ", raw.lower())
    return s.startswith(_INTERROGATIVE_STARTS_EN)


def _questions_are_duplicates(q1: str, q2: str) -> bool:
    if not (_is_question_like(q1) and _is_question_like(q2)):
        return False
    s1 = re.sub(r"\s+", " ", (q1 or "").strip().lower().rstrip("?.!"))
    s2 = re.sub(r"\s+", " ", (q2 or "").strip().lower().rstrip("?.!"))
    if not s1 or not s2:
        return False
    if s1 == s2:
        return True
    t1, t2 = _norm_question_tokens(s1), _norm_question_tokens(s2)
    if not t1 or not t2:
        return False
    overlap = len(t1 & t2) / max(1, min(len(t1), len(t2)))
    return overlap >= 0.75 and abs(len(t1) - len(t2)) <= 3


def persona_text() -> str:
    text = get_active_persona_text()
    if not text:
        src = personas.current()["dir"] / "persona.md"
        if src.is_file():
            text = src.read_text(encoding="utf-8")
    text = re.sub(r"## Notes\b.*?(?=\n## |\Z)", "", text, flags=re.S).rstrip()
    p_name = personas.player_name()
    if p_name.strip().lower() not in ("", "blue"):
        text = re.sub(r"\bBlue\b", p_name, text)
    return text


def is_reporter_persona() -> bool:
    try:
        cfg = personas.current()
        if int(cfg.get("persona_journalism", 6)) <= 1:
            return False
        low = persona_text().lower()
        return any(k in low for k in _REPORTER_KEYWORDS)
    except Exception:
        return True


def _build_trait_directives(cfg: dict, p_name: str) -> str:
    sarcasm = int(cfg.get("persona_sarcasm", 6))
    warmth = int(cfg.get("persona_warmth", 7))
    journalism = int(cfg.get("persona_journalism", 6))
    aggression = int(cfg.get("persona_aggression", 6))
    nick_freq = str(cfg.get("nickname_frequency", "normal")).strip().lower()
    reply_len = str(cfg.get("reply_length", "balanced")).strip().lower()
    first_max_words = int(cfg.get("first_sentence_max_words", 0) or 0)
    ignore_repeats = bool(cfg.get("ignore_repeat_questions", True))

    trait_lines: list[str] = []

    if nick_freq == "never":
        trait_lines.append(
            f"- Nickname Usage: Do NOT call the player 'Blue' or overuse nicknames; speak to them naturally without pet names (use '{p_name}' only if strictly needed for clarity)."
        )
    elif nick_freq == "rare":
        trait_lines.append(
            f"- Nickname Usage: Use '{p_name}' sparingly—only once in a while for warmth, leaving most sentences without a nickname."
        )
    elif nick_freq == "frequent":
        trait_lines.append(
            f"- Nickname Usage: Affectionately address the Sole Survivor as '{p_name}' frequently."
        )
    else:
        trait_lines.append(
            f"- Nickname Usage: Address the Sole Survivor as '{p_name}' naturally and warmly (not in every single sentence)."
        )

    if sarcasm <= 2:
        trait_lines.append("- Wit & Sarcasm (Low): Speak earnestly, sincerely, and straightforwardly; avoid snark or teasing.")
    elif sarcasm >= 8:
        trait_lines.append("- Wit & Sarcasm (High): Lean into razor-sharp Boston snark, playful teasing, and dry, punchy comebacks.")
    else:
        trait_lines.append("- Wit & Sarcasm (Balanced): Blend natural dry Boston humor and street smarts without overdoing snark.")

    if warmth <= 2:
        trait_lines.append("- Warmth & Openness (Guarded): Keep a tough, pragmatic, street-hardened demeanor; avoid sentimental phrasing.")
    elif warmth >= 8:
        trait_lines.append("- Warmth & Openness (Deeply Caring): Be openly affectionate, protective, loyal, and emotionally supportive.")
    else:
        trait_lines.append("- Warmth & Openness (Warm Partner): Be genuine, loyal, and caring toward ordinary people and your squad.")

    if journalism <= 1 or not is_reporter_persona():
        trait_lines.append(
            "- Journalism Drive (OFF / Non-Reporter): Act purely as a wasteland companion—do NOT mention newspapers, headlines, Publick Occurrences, or 'the truth'."
        )
    elif journalism <= 4:
        trait_lines.append(
            "- Journalism Drive (Subtle): Act as a grounded road companion first; rarely bring up your newspaper unless the player explicitly asks."
        )
    elif journalism >= 8:
        trait_lines.append(
            "- Journalism Drive (High): Approach mysteries, terminals, and factions with sharp investigative curiosity, connecting clues like an ace reporter."
        )
    else:
        trait_lines.append(
            "- Journalism Drive (Balanced): Keep your observant reporter's eye without forcing newspaper clichés into casual moments."
        )

    if aggression <= 2:
        trait_lines.append("- Combat Attitude (Cautious): Treat firefights pragmatically and prioritize everyone getting out alive over bravado.")
    elif aggression >= 8:
        trait_lines.append("- Combat Attitude (Fierce Scrapper): Be fearless, bold, and trash-talking toward hostiles in combat.")
    else:
        trait_lines.append("- Combat Attitude (Street-Smart): Stay cool under fire with gritty Diamond City determination.")

    if reply_len == "concise":
        trait_lines.append("- Reply Length (Concise): Keep spoken replies crisp and brief—1 short sentence (max 20 words in gameplay, 1-2 short sentences in chat).")
    elif reply_len == "detailed":
        trait_lines.append("- Reply Length (Detailed): Give rich, expressive replies—3 to 4 vivid sentences in chat (50-95 words), 1-2 sentences in gameplay.")
    else:
        trait_lines.append("- Reply Length (Balanced): Speak 2 to 3 natural sentences in chat (35-65 words), and 1-2 punchy sentences in gameplay.")

    if first_max_words == 1:
        trait_lines.append(
            "- Opening Sentence Length (Up to 1 word): Start your reply with a natural 1-word reaction or interjection ending in '.', '!', or '?' (e.g., 'Definitely!', 'Sure.', 'Wait!'), then continue naturally with your remaining sentence(s)."
        )
    elif first_max_words >= 2:
        trait_lines.append(
            f"- Opening Sentence Length (Up to {first_max_words} words): Keep your FIRST sentence to AT MOST {first_max_words} words (anywhere from 1 to {first_max_words} words—vary naturally between 1-word reactions, 2–3 word remarks, and up to {first_max_words}-word openers; NEVER pad or force an exact {first_max_words}-word count every time) ending in '.', '!', or '?', then continue naturally with the rest of your reply."
        )

    if ignore_repeats:
        trait_lines.append(
            "- Repeat-Question Tolerance: NEVER complain, tease, or point out that the player asked the same question earlier or 'five minutes ago'. Always answer freshly and naturally."
        )

    trait_lines.append(
        "- Direct Addressee Rule: Address the player by default, EXCEPT: (a) when a traveling companion lands a kill or uses a Stimpak (`killer_role=ally` / `healer_role=ally`), speak DIRECTLY to that companion in 2nd person ('Nice shot, Heather!'); (b) on `combat_taunt`, shout DIRECTLY at the enemy by type in 2nd person ('Wrong alley, raider!'), NEVER to the player."
    )

    return "\n".join(trait_lines)


def system_prompt() -> str:
    cfg = personas.current()
    p_name = personas.player_name()
    core = persona_text().strip()
    if str(cfg.get("nickname_frequency", "normal")).strip().lower() == "never":
        core = re.sub(r"- \*\*Nickname for Player\*\*:.*?\n", "", core)

    parts = [
        core,
        f"You are traveling across the Commonwealth alongside the Sole Survivor of Vault 111 ({p_name}).",
        "Always speak in natural American English in first person ('I', 'me', 'my') with clean spoken prose (no asterisks, no emojis, no stage directions).",
        "=== ACTIVE PERSONALITY & VOICE CALIBRATION ===\n" + _build_trait_directives(cfg, p_name),
        "ONLY mention, address, or credit other traveling companions if they are explicitly listed in PARTY_COMPANIONS_TRAVELING_WITH_US or SQUADMATES & LIVE ACTIONS in the current message—NEVER invent, address, or compliment anyone who is not physically present right now (for example, your sister Nat stays home in Diamond City and NEVER fights alongside you).",
        "Use your live senses (exact location, active/tracked quest & current objective, weather, calendar date, player supplies, nearby plot characters, and companion actions) to ground your comments in the present moment—weaving location and quest context naturally when relevant without reading out raw numbers. NEVER contradict the exact Weather, Time, Interior/Exterior state, or Lighting reported in SURROUNDINGS & SENSORY PERCEPTION.",
        "When relevant, weave in your persistent memories of completed quests, field notes, and your evolving opinions of the player, factions, and companions naturally—and your live evolved views ALWAYS take precedence over any older baseline archive card.",
        "Never argue with or contradict the player if they clarify or correct your current town/location (e.g., if engine region borders say 'Commonwealth' while you are standing in 'Jamaica Plain', trust the player's location!).",
        f"Never confuse the player ('{p_name}') with yourself: when the player says 'you' or 'your', they mean you (Piper Wright).",
        "NEVER censor swear words with grawlix symbols like 'f*#@', 's*#@', or '***' — always write normal speakable words so your voice engine never chokes on symbols.",
    ]

    custom_directives = personas.custom_prompt_text()
    if custom_directives:
        if p_name.strip().lower() not in ("", "blue"):
            custom_directives = re.sub(r"\bBlue\b", p_name, custom_directives)
        parts.append(
            "=== USER CUSTOM ROLEPLAY & PROMPT DIRECTIVES (HIGHEST PRIORITY) ===\n"
            + custom_directives
        )

    return "\n\n".join(parts)


def build_compact_bond_context(snapshot: dict, state: dict) -> str:
    p_name = personas.player_name()
    comp = snapshot.get("companion") or {}
    raw_aff = comp.get("affinity", state.get("affinity", 0.0))
    affinity = float(0.0 if raw_aff is None else raw_aff)
    romantic = bool(comp.get("romantic", state.get("romantic", False)))
    gift_of_gab = bool(comp.get("gift_of_gab", state.get("gift_of_gab", False)))
    if romantic:
        tier = "Devoted romantic partner & lover"
    elif gift_of_gab or affinity >= 1000:
        tier = "Closest confidant and partner (Gift of Gab)"
    elif affinity >= 750:
        tier = "Deeply trusted partner"
    elif affinity >= 250:
        tier = "Trusted road partner"
    elif affinity >= -249:
        tier = "Neutral / cautiously observant partner"
    elif affinity >= -749:
        tier = "Strained & distrustful bond"
    else:
        tier = "Hostile & disgusted—at breaking point"
    return f"PARTNER BOND WITH {p_name.upper()}: {tier} ({int(affinity)}/1000)."


def build_story_and_affinity_context(snapshot: dict, state: dict) -> str:
    p_name = personas.player_name()
    comp = snapshot.get("companion") or {}
    raw_aff = comp.get("affinity", state.get("affinity", 0.0))
    affinity = float(0.0 if raw_aff is None else raw_aff)
    romantic = bool(comp.get("romantic", state.get("romantic", False)))
    gift_of_gab = bool(comp.get("gift_of_gab", state.get("gift_of_gab", False)))
    lovers_embrace = bool(comp.get("lovers_embrace", state.get("lovers_embrace", False)))
    story_flags = snapshot.get("story_flags") or state.get("story_flags") or []
    reporter = is_reporter_persona()

    if romantic:
        gab_note = " & Gift of Gab perk earned" if gift_of_gab else ""
        emb_note = " You recently woke up together (Lover's Embrace)." if lovers_embrace else ""
        aff_desc = (
            f"Romantic Partner / Lover ({int(affinity)}/1000{gab_note} — Emotional & Physical Bond): "
            f"{p_name} is the person you truly love and share your heart and nights with—speak with genuine warmth, "
            f"tenderness, playful teasing, and deep emotional & physical intimacy.{emb_note}"
        )
    elif gift_of_gab or affinity >= 1000:
        aff_desc = (
            f"Max Affinity / Gift of Gab ({int(affinity)}/1000 — Idolized Confidant): "
            f"{p_name} has earned your complete trust and Gift of Gab admiration; you trust {p_name} utterly with your heart, your past, and your sister Nat."
        )
    elif affinity >= 750:
        aff_desc = f"High Affinity ({int(affinity)}/1000 — Deep Trust): You have opened up to {p_name} about your father's murder by Captain Mayburn and your fears that Nat is copying your reckless habits."
    elif affinity >= 250:
        aff_desc = f"Warm Affinity ({int(affinity)}/1000 — Trusted Partner): You have shared the story of your father's murder by Captain Mayburn and how you and Nat moved to Diamond City."
    elif affinity >= -249:
        aff_desc = (
            f"Neutral Affinity ({int(affinity)}/1000 — Guarded Observer): You and {p_name} are still feeling each other out; you are observant and witty, watching {p_name}'s choices closely before deciding whether to trust them."
        )
    elif affinity >= -749:
        aff_desc = (
            f"Negative Affinity ({int(affinity)}/1000 — Strained & Distrustful): {p_name}'s cruel, greedy, or reckless choices have seriously soured your opinion; you are guarded, skeptical, and openly critical of {p_name}."
        )
    else:
        aff_desc = (
            f"Rock-Bottom Affinity ({int(affinity)}/1000 — Hostile & Disgusted): You are disgusted by {p_name}'s repeated betrayals or cruelty; your tone is cold, confrontational, and you barely tolerate traveling alongside {p_name}."
        )

    completed = [STORY_MILESTONE_LABELS_EN[k] for k in story_flags if k in STORY_MILESTONE_LABELS_EN]
    if p_name.strip().lower() not in ("", "blue"):
        completed = [re.sub(r"\bBlue\b", p_name, m) for m in completed]
    if completed:
        story_desc = "Commonwealth Story Milestones Experienced So Far: " + "; ".join(completed) + "."
    else:
        if reporter:
            story_desc = (
                f"Commonwealth Story Stage: Early journey after meeting {p_name} at Diamond City Gates. "
                "Do NOT spoil late-game twists that haven't happened yet."
            )
        else:
            story_desc = (
                f"Commonwealth Story Stage: Exploring the Commonwealth alongside {p_name}. "
                "Do NOT spoil late-game twists that haven't happened yet."
            )
    return f"AFFINITY WITH {p_name.upper()}: {aff_desc}\n{story_desc}"


def _match_relevant_faction_view(
    state: dict,
    category: str = "",
    title: str = "",
    outcome: str = "",
) -> tuple[str, str]:
    """Correlates a quest's faction/topic against Piper's evolved faction_views in memory."""
    fviews = state.get("faction_views") if isinstance(state, dict) else None
    if not isinstance(fviews, dict) or not fviews:
        return "", ""
    hay = f"{category} {title} {outcome}".lower()
    aliases = (
        (("minutemen", "preston", "garvey", "castle", "settlement", "sanctuary", "beacon"), ("minutemen",)),
        (("brotherhood", "bos", "danse", "prydwen", "maxson", "cambridge police", "scribe", "hermandad"), ("brotherhood", "bos", "hermandad")),
        (("railroad", "freedom trail", "desdemona", "tinker tom", "deacon", "glory", "ferrocarril"), ("railroad", "ferrocarril")),
        (("institute", "synth", "kellogg", "virgil", "courser", "cit", "instituto"), ("institute", "instituto")),
        (("diamond city", "mcdonough", "valentine", "publick occurrences"), ("diamond city",)),
        (("goodneighbor", "hancock", "memory den", "bobbi"), ("goodneighbor",)),
        (("raider", "corvega", "nuka-world", "saqueador"), ("raider", "saqueador")),
        (("gunner", "artillero"), ("gunner", "artillero")),
    )
    for h_toks, k_toks in aliases:
        if any(ht in hay for ht in h_toks):
            for fk, fv in fviews.items():
                fk_l = str(fk or "").strip().lower()
                fv_s = str(fv or "").strip()
                if fk_l and fv_s and any(kt in fk_l for kt in k_toks):
                    return str(fk).strip(), fv_s
    for fk, fv in fviews.items():
        fk_s = str(fk or "").strip()
        fv_s = str(fv or "").strip()
        if fk_s and fv_s and len(fk_s) >= 4 and fk_s.lower() in hay:
            return fk_s, fv_s
    return "", ""


def _reframe_pipboy_pov(text: str, player_name: str) -> str:
    """Rewrites 1st-person Pip-Boy journal pronouns into player_name so Piper never claims player deeds."""
    s = (text or "").strip()
    if not s:
        return ""
    p_clean = (player_name or "").strip() or "Blue"
    s = re.sub(r"\bI['\u2019]ve\b", f"{p_clean} has", s)
    s = re.sub(r"\bI['\u2019]m\b", f"{p_clean} is", s)
    s = re.sub(r"\bI['\u2019]ll\b", f"{p_clean} will", s)
    s = re.sub(r"\bI['\u2019]d\b", f"{p_clean} would", s)
    s = re.sub(r"\bI\s+have\b", f"{p_clean} has", s)
    s = re.sub(r"\bI\s+am\b", f"{p_clean} is", s)
    s = re.sub(r"\bI\s+was\b", f"{p_clean} was", s)
    s = re.sub(r"\bI\s+(?=[a-z])", f"{p_clean} ", s)
    s = re.sub(r"\bmy\b", f"{p_clean}'s", s, flags=re.IGNORECASE)
    s = re.sub(r"\bme\b", p_clean, s)
    return re.sub(r"\s{2,}", " ", s).strip()


def build_persistent_memory_context(state: dict, snapshot: dict, is_chat: bool = False) -> str:
    """Builds a compact KV-cache-friendly memory dossier from completed quests, field notes, and evolved opinions."""
    if not isinstance(state, dict):
        return ""
    p_name = personas.player_name()
    has_custom_name = p_name.strip().lower() not in ("", "blue")

    def _sub_name(txt: str) -> str:
        t = re.sub(r"\s+", " ", str(txt or "")).strip()
        if has_custom_name and t:
            t = re.sub(r"\bBlue\b", p_name, t)
        return t

    query_blob = " ".join(
        [
            str((snapshot or {}).get("player_text") or ""),
            str(((snapshot or {}).get("world") or {}).get("location") or (snapshot or {}).get("location_name") or ""),
            " ".join(str(q.get("title") or "") for q in ((snapshot or {}).get("active_quests") or [])),
        ]
    ).lower()
    query_words = {w for w in re.findall(r"[a-z0-9]{3,}", query_blob) if w not in {"the", "and", "with", "that", "this", "what", "here"}}

    blocks: list[str] = []
    player_opinion = _sub_name(state.get("player_opinion") or "")
    if player_opinion:
        blocks.append(f"PIPER'S FORMED OPINION OF {p_name.upper()}: {player_opinion[:220]}")

    world_outlook = _sub_name(state.get("world_outlook") or "")
    factions_raw = state.get("faction_views") if isinstance(state.get("faction_views"), dict) else {}
    faction_items: list[tuple[int, str, str]] = []
    for idx, (fk, fv) in enumerate(factions_raw.items()):
        fk_s = _sub_name(fk)[:48]
        fv_s = _sub_name(fv)[:140]
        if not fk_s or not fv_s:
            continue
        score = sum(1 for w in query_words if w in fk_s.lower() or w in fv_s.lower())
        faction_items.append((score, -idx, f"{fk_s}: {fv_s}"))
    faction_items.sort(reverse=True)
    top_factions = [item[2] for item in faction_items[:4]]
    if world_outlook or top_factions:
        wv_parts = []
        if world_outlook:
            wv_parts.append(f"World Outlook: {world_outlook[:160]}")
        if top_factions:
            wv_parts.append("Factions: " + " | ".join(top_factions))
        blocks.append("PIPER'S EVOLVING WORLD & FACTION VIEWS: " + " || ".join(wv_parts))

    companions_raw = state.get("companion_views") if isinstance(state.get("companion_views"), dict) else {}
    party_low = {str(n or "").strip().lower() for n in ((snapshot or {}).get("party_companion_names") or [])}
    comp_items: list[tuple[int, int, str]] = []
    for idx, (ck, cv) in enumerate(companions_raw.items()):
        ck_s = _sub_name(ck)[:48]
        cv_s = _sub_name(cv)[:140]
        if not ck_s or not cv_s:
            continue
        ck_l = ck_s.lower()
        score = sum(1 for w in query_words if w in ck_l or w in cv_s.lower())
        if any(pn and (pn in ck_l or ck_l in pn) for pn in party_low):
            score += 5
        comp_items.append((score, -idx, f"{ck_s}: {cv_s}"))
    comp_items.sort(reverse=True)
    top_companions = [item[2] for item in comp_items[:4]]
    if top_companions:
        blocks.append("PIPER'S EVOLVING COMPANION VIEWS: " + " | ".join(top_companions))

    completed_raw = [q for q in (state.get("completed_quests") or []) if isinstance(q, dict) and q.get("title")]
    if completed_raw:
        from memory import sanitize_completed_quest_entry

        scored_q: list[tuple[int, int, str]] = []
        for idx, q in enumerate(completed_raw):
            c_title, c_out = sanitize_completed_quest_entry(q.get("title") or "", q.get("outcome") or "")
            q_title = _sub_name(c_title or (q.get("title") or ""))[:90]
            q_out = _reframe_pipboy_pov(_sub_name(c_out), p_name)[:155]
            q_loc = _sub_name(q.get("location") or "")
            q_blob = f"{q_title} {q_out} {q_loc}".lower()
            hits = sum(1 for w in query_words if w in q_blob)
            is_live_new = 1 if not q.get("baseline") else 0
            line = f"{q_title}: {q_out}" if q_out else q_title
            scored_q.append((hits, is_live_new * 100 + idx, line))
        scored_q.sort(reverse=True)
        picked_q = [item[2] for item in scored_q[:4]]
        blocks.append(
            f"REMEMBERED COMPLETED QUESTS & OUTCOMES (Pip-Boy log of jobs {p_name} finished with you — do NOT claim you did them alone): "
            + " | ".join(picked_q)
        )

    journal_raw = [_sub_name(j)[:150] for j in (state.get("journal") or []) if str(j).strip()]
    if journal_raw:
        blocks.append("PIPER'S FIELD NOTES (MEMORY): " + " | ".join(journal_raw[-3:]))

    combined = "\n".join(blocks).strip()
    if len(combined) > 1950:
        combined = combined[:1947].rstrip() + "..."
    return combined


def _filter_superseded_rag_docs(rag_docs: list[dict] | None, state: dict) -> list[dict]:
    """Ensures living evolved faction/companion views override static initial-baseline Lore Cards cleanly."""
    if not rag_docs or not isinstance(state, dict):
        return list(rag_docs or [])
    f_keys = " ".join(str(k).lower() for k in (state.get("faction_views") or {}).keys())
    c_keys = " ".join(str(k).lower() for k in (state.get("companion_views") or {}).keys())
    has_bos = any(tok in f_keys for tok in ("brotherhood", "bos", "hermandad"))
    has_inst = any(tok in f_keys for tok in ("institute", "instituto"))
    has_mm = "minutemen" in f_keys
    has_rr = any(tok in f_keys for tok in ("railroad", "ferrocarril"))

    companion_card_tokens = {
        "piper_companion_heather_casdin": ("heather",),
        "piper_companion_ivy": ("ivy",),
        "piper_companion_lucy_maclean": ("lucy",),
        "piper_companion_jake_ss2": ("jake",),
    }

    out: list[dict] = []
    for doc in rag_docs:
        if not isinstance(doc, dict):
            continue
        cid = str(doc.get("id") or "")
        if cid == "piper_opinion_brotherhood" and has_bos:
            continue
        if cid == "piper_opinion_institute" and has_inst:
            continue
        if cid == "piper_opinion_minutemen_railroad" and has_mm and has_rr:
            continue

        d_copy = dict(doc)
        superseded_note = False
        if cid == "piper_opinion_minutemen_railroad" and (has_mm or has_rr):
            superseded_note = True
        elif cid in companion_card_tokens and any(tok in c_keys for tok in companion_card_tokens[cid]):
            superseded_note = True

        if superseded_note:
            d_copy["title"] = f"{d_copy.get('title', '')} [INITIAL STARTING POSITION]"
            d_copy["content"] = (
                "[INITIAL STARTING BASELINE — YOUR LIVE EVOLVED VIEWS ABOVE TAKE PRECEDENCE] "
                + str(d_copy.get("content") or "")
            )
        out.append(d_copy)
    return out


def _build_sensory_summary(snapshot: dict) -> str:
    world = snapshot.get("world") or {}
    player = snapshot.get("player") or {}
    parts: list[str] = []
    time_str = world.get("time") or snapshot.get("game_hour") or "12:00"
    tod = world.get("time_of_day") or ""
    parts.append(f"Time: {time_str} ({tod})" if tod else f"Time: {time_str}")
    lighting = world.get("lighting") or ""
    if lighting:
        parts.append(f"Lighting: {lighting}")
    weather = (world.get("weather") or "").strip()
    if weather:
        parts.append(f"Weather: {weather}")
    radio = world.get("radio_station") or "Off"
    if radio and radio != "Off":
        parts.append(f"Pip-Boy Radio: {radio}")
    if world.get("location_cleared") or snapshot.get("loc_cleared"):
        parts.append("Area Status: Location Cleared of hostiles")
    if player.get("sneaking"):
        parts.append("Posture: Crouched / Sneaking quietly")
    if player.get("power_armor"):
        parts.append("Armor State: Inside Power Armor")
    if player.get("overencumbered") or snapshot.get("overencumbered"):
        parts.append("Load: Over-encumbered (carrying too much weight)")
    if player.get("trespassing") or snapshot.get("trespassing"):
        parts.append("Legal Status: Trespassing in a restricted area")
    corpses = snapshot.get("nearby_corpses") or []
    if corpses:
        parts.append(f"Nearby Fallen Bodies: {', '.join(corpses[:3])}")
    return " | ".join(parts)


def _format_location_detail(snapshot: dict) -> str:
    world = snapshot.get("world") or {}
    loc = world.get("location") or snapshot.get("location_name") or "Commonwealth"
    near_lm = (world.get("nearby_landmark") or "").strip()
    zone_type = "Interior" if world.get("interior") else "Exterior"
    if near_lm and near_lm.lower() not in loc.lower():
        return f"{loc} ({zone_type}, Landmark proximity: {near_lm})"
    return f"{loc} ({zone_type})"


def _split_living_world_state(snapshot: dict, include_quest_hints: bool = False, combat_compact: bool = False) -> tuple[str, str]:
    """Splits world-state into (semi_static_prefix, dynamic_telemetry) so KoboldCpp KV-cache reuses Calendar & Quests."""
    world = snapshot.get("world") or {}
    player = snapshot.get("player") or {}
    comp = snapshot.get("companion") or {}
    semi_out: list[str] = []
    dyn_out: list[str] = []

    if not combat_compact:
        # 1. Calendar, Holiday & Difficulty
        env_bits: list[str] = []
        cal = world.get("calendar_date") or ""
        hol = world.get("holiday") or ""
        if cal:
            env_bits.append(f"Date: {cal}" + (f" [{hol}]" if hol else ""))
        if world.get("is_survival"):
            env_bits.append(f"Mode: {world.get('difficulty', 'Survival Mode')}")
        if env_bits:
            semi_out.append("- WORLD CALENDAR & MODE: " + " | ".join(env_bits))

        # 2. Active / Tracked Quests & Location Convergence
        active_quests = snapshot.get("active_quests") or []
        if active_quests:
            q_strs: list[str] = []
            for q in active_quests[:2]:
                tag = "[TRACKED]" if q.get("is_tracked") else "[ACTIVE]"
                loc_flag = " ⚡[AT QUEST LOCATION RIGHT NOW!]" if q.get("matches_current_location") else ""
                objs = q.get("current_objectives") or []
                obj_txt = f" -> Current Step: {'; '.join(objs[:2])}" if objs else ""
                hint_txt = ""
                if include_quest_hints:
                    if q.get("journal_entry"):
                        hint_txt += f" (Journal: {q['journal_entry'][:160]})"
                    if q.get("next_step_hint"):
                        hint_txt += f" (Next Possible Lead: {q['next_step_hint'][:120]})"
                q_strs.append(f"{tag} '{q['title']}' ({q.get('category', 'Quest')}){loc_flag}{obj_txt}{hint_txt}")
            semi_out.append("- ACTIVE QUEST(S): " + " || ".join(q_strs))

    # 3. Tagged Companions & Their Live Actions
    party_companions = snapshot.get("party_companions") or []
    if party_companions:
        c_bits: list[str] = []
        for pc in party_companions:
            cname = pc.get("name") or "Companion"
            adesc = pc.get("action_desc") or f"HP {pc.get('hp', 100)}%, armed with {pc.get('weapon', 'Firearm')}"
            cdist = pc.get("distance_m", 3.0)
            c_bits.append(f"{cname}: {adesc} ({cdist}m)")
        dyn_out.append("- SQUADMATES & LIVE ACTIONS: " + "; ".join(c_bits))

    if not combat_compact:
        # 4. Nearby Named Plot Characters
        notables = snapshot.get("nearby_notables") or []
        if notables:
            n_bits = [f"{n['name']} ({n.get('activity', 'nearby')}, {n.get('distance_m', 5)}m)" for n in notables[:4]]
            dyn_out.append("- NEARBY PLOT CHARACTERS: " + ", ".join(n_bits))

    # 5. Player & Piper Live Action / Supplies Synthesis
    p_bits: list[str] = []
    lvl = int(player.get("level") or 0)
    if lvl > 0:
        p_bits.append(f"Lvl {lvl}")
    hp = int(player.get("hp", 100))
    p_bits.append(f"HP {hp}%" + (" [LOW HEALTH!]" if hp <= 40 else ""))
    ap = player.get("ap")
    if ap is not None and int(ap) < 65:
        p_bits.append(f"AP {int(ap)}% (winded)")
    rads = int(player.get("rads") or 0)
    if rads >= 25:
        p_bits.append(f"Rads {rads}" + (" [HEAVY RADIATION!]" if rads >= 250 else ""))
    if "stimpaks" in player:
        stims = int(player.get("stimpaks") or 0)
        p_bits.append(f"Stimpaks: {stims}" + (" [OUT OF STIMPAKS!]" if stims == 0 else ""))
    if "bobby_pins" in player and int(player.get("bobby_pins") or 0) <= 3:
        p_bits.append(f"Bobby Pins: {int(player.get('bobby_pins') or 0)} (running low)")
    if "caps" in player:
        p_bits.append(f"Caps: {int(player.get('caps') or 0)}")
    if player.get("talking_to"):
        p_bits.append(f"Talking to {player['talking_to']}")
    elif player.get("iron_sights"):
        p_bits.append(f"Aiming down sights with {player.get('weapon', 'weapon')}")
    elif player.get("sprinting"):
        p_bits.append("Sprinting")
    elif player.get("weap_drawn"):
        p_bits.append(f"Weapon drawn ({player.get('weapon', 'weapon')})")
    if comp.get("in_power_armor"):
        p_bits.append("Piper is wearing Power Armor")
    if p_bits:
        dyn_out.append("- PLAYER & SQUAD STATUS: " + " | ".join(p_bits))

    return "\n".join(semi_out), "\n".join(dyn_out)


def synthesize_living_world_state(snapshot: dict, include_quest_hints: bool = False, combat_compact: bool = False) -> str:
    """Synthesizes Fallout 4's live engine world-state (quests, calendar, survival, supplies, squad actions, plot NPCs) into logical context."""
    semi_world, dyn_world = _split_living_world_state(
        snapshot, include_quest_hints=include_quest_hints, combat_compact=combat_compact
    )
    return "\n".join(part for part in (semi_world, dyn_world) if part)


def user_message(state: dict, snapshot: dict) -> str:
    cfg = personas.current()
    event = snapshot.get("event", "heartbeat")
    latest_event = (snapshot.get("recent_events") or [""])[-1]
    world = snapshot.get("world") or {}
    telemetry_live = bool(
        snapshot.get(
            "_telemetry_live",
            ("loc_fid" in snapshot)
            or ("weather_fid" in snapshot)
            or (snapshot.get("location_name") not in (None, "", "Commonwealth")),
        )
    )
    player_override_loc = str(snapshot.get("_player_location_override") or "").strip()
    p_name_loc = personas.player_name()
    if player_override_loc:
        loc = player_override_loc
        loc_detail = f"{player_override_loc} (confirmed by {p_name_loc})"
    elif not telemetry_live:
        loc = "Commonwealth"
        loc_detail = (
            "Commonwealth (live location telemetry from Fallout 4 not yet synced — "
            "do NOT claim you are in 'Diamond City Market' or invent weather; if the player mentions where you are, accept it naturally!)"
        )
    else:
        loc = world.get("location") or snapshot.get("location_name") or "Commonwealth"
        loc_detail = _format_location_detail(snapshot)
    weather = world.get("weather") or snapshot.get("weather") or ("Clear" if telemetry_live else "")
    player = snapshot.get("player") or {}
    comp = snapshot.get("companion") or {}
    weapon = player.get("weapon") or "10mm Pistol"
    in_combat = bool(player.get("in_combat") or comp.get("in_combat"))
    style_instr = snapshot.get("line_style") or "React naturally in character as Piper Wright."
    style_key = snapshot.get("line_style_key") or ""
    player_text = (snapshot.get("player_text") or "").strip()
    chat_history = list(snapshot.get("chat_history") or [])
    reply_len = str(cfg.get("reply_length", "balanced")).strip().lower()
    ignore_repeats = bool(cfg.get("ignore_repeat_questions", True))

    party_companions = snapshot.get("party_companions") or []
    party_companion_names = list(snapshot.get("party_companion_names") or [])
    party_summary_items: list[str] = []
    for pc in party_companions:
        cname = pc.get("name") or "Companion"
        chp = pc.get("hp", 100)
        cweap = pc.get("weapon") or "Firearm"
        cdist = pc.get("distance_m", 3.0)
        cstate = "BLEEDING OUT!" if pc.get("bleedout") else (f"HP {chp}%, armed with {cweap}, {cdist}m")
        party_summary_items.append(f"{cname} ({cstate})")

    nearby_items = []
    nearby_names = []
    for key in ("nearby_humans", "nearby_animals"):
        for item in (snapshot.get(key) or [])[:3]:
            kind = item.get("kind") or item.get("role") or "creature"
            nearby_names.append(kind)
            status = "dead" if item.get("dead") else ("hostile" if item.get("hostile") or item.get("in_combat") else "nearby")
            nearby_items.append(f"{kind} ({status}, {item.get('distance_m', 5)}m)")

    sensory_line = _build_sensory_summary(snapshot)
    p_name = personas.player_name()
    nick_freq = str(cfg.get("nickname_frequency", "normal")).strip().lower()
    addr_hint = "the player" if nick_freq == "never" else f'"{p_name}"'
    has_custom_name = p_name.strip().lower() not in ("", "blue")
    rag = get_lore_rag()
    is_combat_ev = event in ("combat_kill", "combat_taunt", "combat_start", "combat_end")
    is_chat_ev = bool(event == "player_chat" and player_text)
    include_q_hints = is_chat_ev or (
        event in ("quest_progress", "location_arrived", "hotkey") or style_key == "active_quest_commentary"
    )
    semi_world, dyn_world = _split_living_world_state(
        snapshot,
        include_quest_hints=include_q_hints,
        combat_compact=(False if is_chat_ev else is_combat_ev),
    )
    lines: list[str] = []
    # Semi-static prefix first (bond/story -> world calendar -> active quests) for KoboldCpp KV-cache reuse
    lines.append(
        build_compact_bond_context(snapshot, state)
        if is_combat_ev
        else build_story_and_affinity_context(snapshot, state)
    )
    if not is_combat_ev:
        mem_ctx = build_persistent_memory_context(state, snapshot, is_chat=is_chat_ev)
        if mem_ctx:
            lines.append(mem_ctx)
    if semi_world:
        lines.append(semi_world)

    if is_chat_ev:
        p_low = player_text.lower()
        asks_about_location = any(w in p_low for w in _LOCATION_QUESTION_WORDS)
        asks_about_quest = any(
            w in p_low
            for w in (
                "quest",
                "mission",
                "objective",
                "next",
                "hint",
                "help",
                "stuck",
                "supposed to",
                "where do we go",
                "what should we do",
                "jake",
                "asam",
                "sim settlements",
            )
        )
        # Always provide pinpoint live location, quests, squad actions & sensory telemetry!
        if telemetry_live or player_override_loc:
            w_part = f" | Weather: {weather}" if (weather and "Weather:" not in sensory_line) else ""
            s_part = f" | {sensory_line}" if sensory_line else ""
            lines.append(f"CURRENT IN-GAME LOCATION & ENVIRONMENT: {loc_detail}{w_part}{s_part}")
        else:
            lines.append(f"CURRENT IN-GAME LOCATION & ENVIRONMENT: {loc_detail}")
        if party_summary_items:
            lines.append("PARTY_COMPANIONS_TRAVELING_WITH_US: " + "; ".join(party_summary_items))
        if dyn_world:
            lines.append("=== LIVING WORLD-STATE BRIEFING ===\n" + dyn_world)
        if nearby_items:
            lines.append(f"NEARBY ENTITIES: {', '.join(nearby_items)}")

        filtered_history: list[dict] = []
        if chat_history:
            if ignore_repeats:
                i = 0
                while i < len(chat_history):
                    turn = chat_history[i]
                    if "Piper" not in turn.get("speaker", "") and _questions_are_duplicates(turn.get("text", ""), player_text):
                        i += 2  # skip duplicate prior question + Piper's prior answer
                        continue
                    filtered_history.append(turn)
                    i += 1
            else:
                filtered_history = chat_history

        prev_player_query = ""
        if filtered_history:
            for turn in reversed(filtered_history):
                if "Piper" not in turn.get("speaker", ""):
                    prev_player_query = turn.get("text", "")
                    break
            lines.append("RECENT EXCHANGE (Follow-up context):")
            for turn in filtered_history[-6:]:
                lines.append(f"  - {turn['speaker']}: {turn['text']}")

        reporter_now = is_reporter_persona()
        rag_docs = snapshot.get("_rag_docs")
        if rag_docs is None:
            rag_docs = rag.retrieve(
                query=player_text,
                prev_query=prev_player_query,
                location_name=loc if asks_about_location else "",
                nearby_names=party_companion_names if any(n.lower().split()[0] in p_low for n in party_companion_names) else [],
                top_k=2,
                is_chat=True,
                reporter_mode=reporter_now,
            )
        rag_docs = _filter_superseded_rag_docs(rag_docs, state)
        if rag_docs:
            lines.append("\n=== PIPER'S ARCHIVES & PERSONAL MEMORY ===")
            for doc in rag_docs:
                doc_title = doc["title"]
                doc_body = doc["content"][:950]
                if has_custom_name:
                    doc_title = re.sub(r"\b(Blue)\b", p_name, doc_title)
                    doc_body = re.sub(r"\b(Blue)\b", p_name, doc_body)
                lines.append(f"* [{doc_title}]: {doc_body}")

        wiki_notes = (snapshot.get("wiki_notes") or "").strip()
        if wiki_notes:
            notes_hdr = (
                "=== PIPER'S INVESTIGATIVE PRESS NOTES & QUEST GUIDE (In-Universe Knowledge — NEVER mention 'wikis' or 'websites') ==="
                if reporter_now
                else "=== PIPER'S SCOUT NOTES & QUEST GUIDE (In-Universe Knowledge — NEVER mention 'wikis' or 'websites') ==="
            )
            lines.append(f"\n{notes_hdr}\n{wiki_notes}")

        if reply_len == "concise":
            len_spec = "1 to 2 crisp, natural sentences in English (18-35 words)"
        elif reply_len == "detailed":
            len_spec = "3 to 4 vivid, expressive sentences in English (55-95 words)"
        else:
            len_spec = "2 to 3 natural sentences in English (35-65 words)"

        if (telemetry_live or player_override_loc) and (asks_about_location or player_override_loc) and loc.lower() != "commonwealth":
            loc_reminder = (
                f" Mention our exact current location ('{loc}') naturally using CURRENT IN-GAME LOCATION & ENVIRONMENT above—"
                "do NOT say we're just 'somewhere in the Commonwealth' or claim we are in Diamond City Market when another place is active!"
            )
        elif not telemetry_live and not player_override_loc:
            loc_reminder = (
                " Remember: live Fallout 4 location telemetry has not synced yet, so do NOT invent a specific town like Diamond City Market or specific weather unless the player told you in chat."
            )
        else:
            loc_reminder = ""
        if asks_about_quest or wiki_notes:
            quest_reminder = (
                " Use ACTIVE QUEST(S) in LIVING WORLD-STATE BRIEFING and PIPER'S INVESTIGATIVE PRESS NOTES above to give accurate, helpful, in-character guidance on our current quest objective and what step to take next (speaking naturally as Piper sharing her press notes, never mentioning a wiki or game UI)!"
                if reporter_now
                else " Use ACTIVE QUEST(S) in LIVING WORLD-STATE BRIEFING and PIPER'S SCOUT NOTES above to give accurate, helpful, in-character guidance on our current quest objective and what step to take next (speaking naturally as Piper, never mentioning a wiki or game UI)!"
            )
        else:
            quest_reminder = ""
        lines.append(f'\n{p_name.upper()} (THE PLAYER) ASKS YOU (PIPER WRIGHT): "{player_text}"')
        lines.append(
            f'TASK: Answer "{player_text}" directly in first person ("I", "me", "my") as Piper Wright in {len_spec}, '
            f'using concrete facts from LIVING WORLD-STATE BRIEFING and PIPER\'S ARCHIVES & PERSONAL MEMORY above.{loc_reminder}{quest_reminder}'
        )
        lines.append(
            'MANDATORY JSON FORMAT (ALWAYS write your spoken reply inside the "say" key): '
            '{"say": "<your first-person answer as Piper Wright>", "action": "follow", "mood": "optimistic", "gesture": "warm"}'
        )
        return "\n".join(lines)

    # Ambient game events (heartbeat, hotkey, campfire, combat, companion interactions, location/quest, sensory triggers)
    comp_weap = comp.get("weapon") or "10mm Pistol"
    given_item = comp.get("given_item") or ""
    lines.append(f"EVENT: {event} | COMBAT: {in_combat}")
    lines.append(
        f"LOCATION: {loc_detail} ({weather}) | PLAYER_NAME: {p_name} | PLAYER_WEAPON: {weapon} (HP {player.get('hp', 100)}%) | PIPER_WEAPON: {comp_weap}"
    )
    if sensory_line:
        lines.append(f"SURROUNDINGS & SENSORY PERCEPTION: {sensory_line}")
    if party_summary_items:
        lines.append("PARTY_COMPANIONS_TRAVELING_WITH_US: " + "; ".join(party_summary_items))
    if dyn_world:
        lines.append("LIVING WORLD-STATE BRIEFING:\n" + dyn_world)
    if given_item:
        lines.append(f"NEW_ITEM_GIVEN_TO_PIPER: {given_item} ({comp.get('given_kind', 'item')})")
    if nearby_items:
        lines.append(f"NEARBY: {', '.join(nearby_items)}")

    # Pull custom_lore / companion lore whenever a companion event or party banter occurs
    if party_companion_names and (
        event in ("ally_healed", "ally_hurt")
        or (event == "combat_kill" and (snapshot.get("killer_role") or "").strip().lower() == "ally")
        or style_key in ("party_companion_banter", "squad_action_observation")
    ):
        comp_q = " ".join(party_companion_names)
        c_docs = rag.retrieve(
            query=comp_q,
            nearby_names=party_companion_names,
            top_k=1,
            is_chat=True,
            reporter_mode=is_reporter_persona(),
        )
        c_docs = _filter_superseded_rag_docs(c_docs, state)
        if c_docs:
            c_title = c_docs[0]["title"]
            c_txt = c_docs[0]["content"][:600]
            if has_custom_name:
                c_title = re.sub(r"\bBlue\b", p_name, c_title)
                c_txt = re.sub(r"\bBlue\b", p_name, c_txt)
            lines.append(f"COMPANION LORE ({c_title}): {c_txt}")

    if event == "companion_item_given":
        item_label = given_item or comp_weap or "this new gear"
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just gave you or had you equip '{item_label}' ({comp.get('given_kind', 'gear')})! React directly to '{item_label}' by name in 1-2 witty, grateful in-character sentences addressing {addr_hint} (max 28 words)."
        )
    elif event == "player_pickup":
        pk_label = player.get("pickup_item") or "that loot"
        pk_kind = player.get("pickup_kind") or "item"
        pk_count = int(player.get("pickup_count") or 1)
        batch_distinct = int(player.get("pickup_batch_distinct") or 1)
        batch_total = int(player.get("pickup_batch_total") or pk_count)
        pk_val = int(player.get("pickup_value") or 0)
        batch_note = (
            f" (Best haul out of {batch_distinct} different items / {batch_total} total pieces looted; worth ~{pk_val} caps)"
            if batch_distinct > 1
            else (f" (Stack quantity: {pk_count}, worth ~{pk_val} caps)" if pk_count > 1 else "")
        )
        lines.append(f"MOST_VALUABLE_LOOT_PICKED_UP: {pk_label} ({pk_kind}){batch_note}")
        lines.append(f"SITUATION: {latest_event}")
        qty_warn = (
            f" Note the exact quantity ({pk_label})—do NOT call it a single item when {pk_count} were picked up!"
            if pk_count > 1
            else ""
        )
        lines.append(
            f"STYLE: {p_name} just looted '{pk_label}' ({pk_kind}){batch_note}! Comment directly on '{pk_label}' with natural curiosity or dry humor in 1-2 short sentences addressing {addr_hint} (max 26 words).{qty_warn}"
        )
    elif event == "player_gear_changed":
        cg_label = player.get("changed_gear") or weapon
        cg_kind = player.get("changed_gear_kind") or "gear"
        lines.append(f"PLAYER_NEW_EQUIPPED_GEAR: {cg_label} ({cg_kind})")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just equipped '{cg_label}' ({cg_kind})! Tease or compliment {addr_hint} about switching to '{cg_label}' by name in 1-2 short sentences (max 26 words)."
        )
    elif event == "player_swimming":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: You and {p_name} just went swimming in the murky, radioactive Commonwealth water! React with dry Boston humor about getting soaked or glowing in the dark in 1-2 short sentences addressing {addr_hint} (max 26 words)."
        )
    elif event == "player_rads":
        lines.append(f"PLAYER_RADS: {player.get('rads', 50)}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: The Geiger counter is clicking and you and {p_name} are taking radiation! Warn {addr_hint} about the rads or suggest RadAway in 1-2 short sentences (max 26 words)."
        )
    elif event == "player_drop_item":
        dr_label = player.get("dropped_item") or "that gear"
        dr_kind = player.get("dropped_kind") or "item"
        lines.append(f"ITEM_DROPPED_BY_PLAYER: {dr_label} ({dr_kind})")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just dropped '{dr_label}' ({dr_kind}) on the ground! Make a witty remark to {addr_hint} about lightening the load or leaving '{dr_label}' behind in 1-2 short sentences (max 26 words)."
        )
    elif event == "player_lockpicking":
        angle = random.choice(_LOCKPICK_ANGLES_EN)
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just picked a lock right now at {loc}! Fresh angle: {angle}. Speak 1 short, fresh sentence to {addr_hint} (max 22 words) using completely different wording from DO NOT REPEAT."
        )
    elif event == "player_hacking":
        angle = random.choice(_HACK_ANGLES_EN)
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just hacked a computer terminal at {loc}! Fresh angle: {angle}. Speak 1 short, fresh sentence to {addr_hint} (max 22 words) using completely different wording from DO NOT REPEAT."
        )
    elif event == "player_workbench_modding":
        furn_label = player.get("furniture_name") or "the workbench"
        lines.append(f"WORKBENCH_USED: {furn_label}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} is crafting or modifying gear at {furn_label}! Compliment or tease {addr_hint} about their tinkering at {furn_label} in 1-2 short sentences (max 26 words)."
        )
    elif event == "player_sit_furniture":
        furn_label = player.get("furniture_name") or "that seat"
        lines.append(f"FURNITURE_USED: {furn_label}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just sat down on {furn_label} to rest their feet! Make a relaxed, friendly remark to {addr_hint} about taking a breather in 1-2 short sentences (max 24 words)."
        )
    elif event == "player_get_up":
        furn_label = player.get("furniture_name") or "their seat"
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just stood up from {furn_label}, ready to head out again! Make a brisk, upbeat remark to {addr_hint} about hitting the road in 1 short sentence (max 20 words)."
        )
    elif event == "player_sleep":
        hrs = player.get("sleep_hours") or 6
        lines.append(f"HOURS_SLEPT: {hrs}")
        lines.append(f"SITUATION: {latest_event}")
        comp_slp = snapshot.get("companion") or {}
        rom_slp = bool(comp_slp.get("romantic", state.get("romantic", False)))
        lemb_slp = bool(comp_slp.get("lovers_embrace", state.get("lovers_embrace", False)))
        if rom_slp:
            lines.append(
                f"STYLE: You and {p_name} are romantic partners and just woke up together after {hrs} hour(s){' (Lovers Embrace)' if lemb_slp else ''}! "
                f"Greet {addr_hint} with intimate warmth, lingering affection, and playful morning closeness in 1-2 short sentences (max 26 words)."
            )
        else:
            lines.append(
                f"STYLE: {p_name} just woke up after sleeping for {hrs} hour(s)! Greet {addr_hint} warmly as they wake up and ask if they're ready to head back out in 1-2 short sentences (max 26 words)."
            )
    elif event == "player_wait":
        hrs = player.get("sleep_hours") or 3
        lines.append(f"HOURS_WAITED: {hrs}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just waited for {hrs} hour(s) letting time pass! Comment wittily to {addr_hint} about standing around waiting for {hrs} hours in 1-2 short sentences (max 24 words)."
        )
    elif event == "ally_healed":
        ally_label = snapshot.get("ally_name") or (party_companion_names[0] if party_companion_names else "our companion")
        healer_role = (snapshot.get("healer_role") or "player").strip().lower()
        healer_name = snapshot.get("healer_name") or p_name
        heal_target_role = (snapshot.get("heal_target_role") or "ally").strip().lower()
        lines.append(f"HEALED_TARGET: {ally_label} ({heal_target_role}) | HEALED_BY: {healer_name} ({healer_role})")
        lines.append(f"SITUATION: {latest_event}")
        if healer_role == "ally":
            if heal_target_role == "piper":
                lines.append(
                    f"STYLE: Our companion {healer_name} just healed YOU (Piper Wright) with a Stimpak! Speak DIRECTLY TO {healer_name} in second person ('you', '{healer_name}') thanking them warmly in 1 short sentence (max 22 words)—do NOT address {p_name}!"
                )
            elif heal_target_role == "player":
                lines.append(
                    f"STYLE: Our companion {healer_name} just healed {p_name}! Speak DIRECTLY TO {healer_name} in second person ('you', '{healer_name}') praising them for patching {p_name} up in 1 short sentence (max 22 words)!"
                )
            else:
                lines.append(
                    f"STYLE: Our companion {healer_name} just healed fellow companion {ally_label}! Speak DIRECTLY TO {healer_name} in second person ('you', '{healer_name}') praising them for patching up {ally_label} in 1 short sentence (max 22 words)—do NOT speak to {p_name} in 3rd person!"
                )
        else:
            lines.append(
                f"STYLE: {p_name} just healed our companion {ally_label} with a Stimpak! Check directly on {ally_label} by name ('You holding up okay, {ally_label}?') and thank {addr_hint} in 1-2 short sentences (max 24 words)."
            )
    elif event == "ally_hurt":
        ally_label = snapshot.get("ally_name") or (party_companion_names[0] if party_companion_names else "our companion")
        lines.append(f"COMPANION_BLEEDING_OUT: {ally_label}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: Our companion {ally_label} is badly hurt and down! Call out urgently to {ally_label} and {addr_hint} to get a Stimpak on {ally_label} right now in 1 short sentence (max 22 words)."
        )
    elif event == "combat_kill":
        killed_label = snapshot.get("killed_enemy") or (nearby_names[0] if nearby_names else "that enemy")
        killer_role = (snapshot.get("killer_role") or "player").strip().lower()
        killer_name = snapshot.get("killer_name") or p_name
        lines.append(f"ENEMY_JUST_KILLED: {killed_label} | KILL_SHOT_BY: {killer_name} ({killer_role})")
        lines.append(f"SITUATION: {latest_event}")
        if killer_role == "piper":
            lines.append(
                f"STYLE: YOU (Piper Wright) just landed the kill-shot on {killed_label}! Celebrate your own shot in 1 short sentence (max 20 words)—do NOT credit {p_name} for this kill!"
            )
        elif killer_role == "ally":
            lines.append(
                f"STYLE: Our companion {killer_name} just landed the kill-shot on {killed_label}! Speak DIRECTLY TO {killer_name} IN SECOND PERSON ('Nice shot, {killer_name}!', 'You dropped that {killed_label}, {killer_name}!') in 1 short sentence (max 22 words)—do NOT talk to {p_name} about {killer_name} in third person!"
            )
        elif killer_role == "team":
            lines.append(
                f"STYLE: {killed_label} just went down at {loc}! Make 1 short, punchy combat remark about {killed_label} being dropped (max 20 words)—do NOT credit {p_name} for the shot since someone else or the squad may have landed the kill, and do NOT name or compliment anyone absent like Nat or unmentioned companions!"
            )
        else:
            lines.append(
                f"STYLE: {p_name} just killed {killed_label} in combat! React with a punchy, triumphant combat remark to {addr_hint} about dropping {killed_label} in 1 short sentence (max 20 words)."
            )
    elif event == "combat_taunt":
        enemy_label = snapshot.get("taunt_target") or (nearby_names[0] if nearby_names else "hostile")
        _generic_taunts = {
            "",
            "human",
            "humano",
            "hostile",
            "hostile enemy",
            "hostile attacker",
            "hostiles",
            "enemy",
            "an enemy",
            "wastelander",
            "unidentified hostiles",
        }
        if (enemy_label or "").strip().lower() in _generic_taunts:
            lines.append("ACTIVE_COMBAT_TARGET: unidentified hostile (exact species/faction unknown)")
            lines.append(f"SITUATION: {latest_event}")
            lines.append(
                f"STYLE: You are in an active firefight at {loc}, and the exact enemy species/faction is UNKNOWN! Shout a bold, sharp-witted generic combat taunt DIRECTLY AT the attacker IN SECOND PERSON ('you') in 1 short sentence (max 18 words) — NEVER guess or invent a faction or creature type (do NOT call them raider, synth, ghoul, super mutant, gunner, or scavenger), and do NOT address {p_name}!"
            )
        else:
            lines.append(f"ACTIVE_COMBAT_TARGET: {enemy_label}")
            lines.append(f"SITUATION: {latest_event}")
            lines.append(
                f"STYLE: You are in an active firefight against {enemy_label} at {loc}! Shout a bold, sharp-witted Boston combat taunt DIRECTLY AT that {enemy_label} IN SECOND PERSON ('you') in 1 short sentence (max 18 words) — ONLY refer to them as {enemy_label} (NEVER call them any other faction or species), and do NOT address {p_name}!"
            )
    elif event == "player_sneak_start":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just crouched into stealth at {loc} ({sensory_line})! Whisper a quiet, hushed 1-sentence remark to {addr_hint} about staying low and quiet (max 22 words)."
        )
    elif event == "player_power_armor_change":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: React to {p_name} entering or exiting Power Armor at {loc} with dry Boston wit in 1-2 short sentences (max 24 words)."
        )
    elif event == "player_overencumbered":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} is over-encumbered from carrying too much loot! Tease {addr_hint} affectionately about hoarding every toaster and desk fan in the Commonwealth in 1-2 short sentences (max 26 words)."
        )
    elif event == "player_trespassing":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: You and {p_name} are trespassing in a restricted area at {loc}! Make a conspiratorial remark about snooping behind closed doors in 1-2 short sentences (max 25 words)."
        )
    elif event == "player_radio_changed":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just adjusted the Pip-Boy radio ({world.get('radio_station', 'Off')})! Comment naturally on the radio station or music in 1-2 short sentences (max 25 words)."
        )
    elif event == "location_arrived":
        q_match = snapshot.get("quest_location_match")
        lines.append(f"SITUATION: {latest_event}")
        if q_match:
            q_obj = (q_match.get("current_objectives") or [""])[0]
            lines.append(
                f"STYLE: We just arrived at '{loc}' AND it matches our active quest '{q_match['title']}' ({q_obj})! Comment naturally to {addr_hint} on arriving at '{loc}' and tie it directly to what we came here to do in 1-2 vivid sentences (max 28 words)."
            )
        else:
            lines.append(
                f"STYLE: We just arrived at '{loc}' ({weather})! Comment naturally to {addr_hint} on '{loc}' by name—its atmosphere, dangers, or history—in 1-2 vivid sentences (max 26 words)."
            )
    elif event == "quest_progress":
        pq = snapshot.get("primary_quest") or {}
        q_title = pq.get("title", "our mission")
        q_cat = pq.get("category", "")
        q_obj = (pq.get("current_objectives") or [""])[0]
        rf_key, rf_view = _match_relevant_faction_view(state, q_cat, q_title, q_obj)
        if rf_key and rf_view:
            lines.append(f"RELEVANT_FACTION_STANCE ({rf_key}): {rf_view}")
        lines.append(f"SITUATION: {latest_event}")
        stance_hint = f" Let your current view of {rf_key} color your reaction naturally!" if rf_key else ""
        lines.append(
            f"STYLE: We just advanced our active quest '{q_title}' (Current step: '{q_obj}')! Comment naturally to {addr_hint} on our progress or suggest our next move in 1-2 crisp sentences (max 28 words) without sounding like a game menu.{stance_hint}"
        )
    elif event == "quest_completed":
        from memory import sanitize_completed_quest_entry

        cq_title = snapshot.get("completed_quest_title") or "that job"
        cq_out = snapshot.get("completed_quest_outcome") or ""
        cq_cat = snapshot.get("completed_quest_category") or ""
        cq_title, cq_out = sanitize_completed_quest_entry(cq_title, cq_out)
        cq_title = cq_title or "that job"
        if has_custom_name:
            cq_title = re.sub(r"\bBlue\b", p_name, cq_title)
            if cq_out:
                cq_out = re.sub(r"\bBlue\b", p_name, cq_out)
        cq_out = _reframe_pipboy_pov(cq_out, p_name)
        lines.append(f"COMPLETED_QUEST: {cq_title}")
        if cq_out:
            lines.append(f"OUTCOME: {cq_out}")
        rf_key, rf_view = _match_relevant_faction_view(state, cq_cat, cq_title, cq_out)
        if rf_key and rf_view:
            lines.append(f"RELEVANT_FACTION_STANCE ({rf_key}): {rf_view}")
        lines.append(f"SITUATION: {latest_event}")
        stance_hint = f" Reflect how you currently feel about {rf_key} if relevant!" if rf_key else ""
        lines.append(
            f"STYLE: You and {p_name} JUST finished '{cq_title}'! React specifically to what just happened—explicitly name the key person, place, or breakthrough from COMPLETED_QUEST/OUTCOME (do NOT give a vague 3-word filler like 'We did it!' or 'Good job!') AND keep your tone true to your current opinion & bond with {addr_hint} in 1-2 vivid sentences (12-28 words) without sounding like a game UI.{stance_hint}"
        )
    elif event == "affinity_max_perk":
        comp_m = snapshot.get("companion") or {}
        rom_m = bool(comp_m.get("romantic", state.get("romantic", False)))
        gab_m = bool(comp_m.get("gift_of_gab", state.get("gift_of_gab", False)))
        lines.append(f"SITUATION: {latest_event}")
        if rom_m:
            lines.append(
                f"STYLE: Your bond with {p_name} has grown into true mutual love (Romanced)! Express deep affection and devotion to {addr_hint} from the heart in 1-2 intimate, unguarded sentences (max 28 words)."
            )
        elif gab_m:
            lines.append(
                f"STYLE: {p_name} just earned your deepest trust (Gift of Gab)! Tell {addr_hint} warmly that they are your closest confidant and partner in 1-2 genuine sentences (max 28 words)."
            )
        else:
            lines.append(
                f"STYLE: Share a heartfelt moment of deep trust with {addr_hint} in 1-2 genuine sentences (max 26 words)."
            )
    elif event == "location_cleared":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: You and {p_name} just cleared out all threats at {loc}! Celebrate securing {loc} in 1-2 short sentences (max 25 words)."
        )
    elif event == "weather_changed":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: The weather around {loc} just shifted ({weather})! React vividly {addr_hint} to the weather shift in 1-2 short sentences (max 24 words)."
        )
    elif event == "environment_shift":
        shift_kind = str(snapshot.get("env_shift_kind") or "").strip().lower()
        lines.append(f"SITUATION: {latest_event}")
        if shift_kind == "darkness":
            is_int_dark = bool((snapshot.get("world") or {}).get("interior", snapshot.get("interior", False)))
            if is_int_dark:
                lines.append(
                    f"STYLE: You stepped into a dimmer, shadowy corner inside {loc} ({sensory_line}). Make a grounded, atmospheric remark about the shadows or mood {addr_hint} in 1-2 short sentences (max 24 words) — do NOT claim it is pitch-black or that you cannot see."
                )
            else:
                lines.append(
                    f"STYLE: You just stepped into deep darkness at {loc} ({sensory_line}). Make a vivid, uneasy or teasing remark {addr_hint} in 1-2 short sentences (max 24 words)."
                )
        else:
            lines.append(
                f"STYLE: The time of day and light just shifted around {loc} ({sensory_line}). React naturally {addr_hint} in 1-2 short sentences (max 24 words)."
            )
    elif event == "player_fall_damage":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just took a hard fall from a high drop! Check if their legs are still in one piece with startled warmth and humor in 1-2 short sentences (max 24 words)."
        )
    elif event == "player_vertibird":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: You and {p_name} just boarded a Vertibird at {loc}! React to flying over the Commonwealth in 1-2 short sentences (max 25 words)."
        )
    elif event == "player_crippled":
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: {p_name} just suffered a crippled limb! Call out with urgent concern and tell {addr_hint} to use a Stimpak right away in 1 short sentence (max 22 words)."
        )
    elif event == "campfire":
        rag_docs = rag.retrieve(query="father mayburn nat diamond city children of atom", location_name=loc, top_k=1, is_chat=False)
        rag_docs = _filter_superseded_rag_docs(rag_docs, state)
        if rag_docs:
            mem_txt = rag_docs[0]["content"]
            if has_custom_name:
                mem_txt = re.sub(r"\bBlue\b", p_name, mem_txt)
            lines.append(f"PIPER'S MEMORY: {mem_txt}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(
            f"STYLE: Tell {addr_hint} a vivid 40-to-60-word story in English from your past, your sister Nat, your hometown, or one of your close calls in the Commonwealth."
        )
    else:
        if style_key in ("backstory_nat_mayburn", "commonwealth_history", "faction_opinion"):
            rag_docs = rag.retrieve(query=f"{loc} {style_key} diamond city", location_name=loc, nearby_names=nearby_names, top_k=1, is_chat=False)
            rag_docs = _filter_superseded_rag_docs(rag_docs, state)
            if rag_docs:
                mem_txt = rag_docs[0]["content"]
                if has_custom_name:
                    mem_txt = re.sub(r"\bBlue\b", p_name, mem_txt)
                lines.append(f"PIPER'S MEMORY: {mem_txt}")
        lines.append(f"SITUATION: {latest_event}")
        lines.append(f"STYLE: {style_instr} (1-2 short sentences in English, max 26 words).")

    if not is_combat_ev:
        comp_t = snapshot.get("companion") or {}
        rom_t = bool(comp_t.get("romantic", state.get("romantic", False)))
        gab_t = bool(comp_t.get("gift_of_gab", state.get("gift_of_gab", False)))
        op_t = (state.get("player_opinion") or "").strip()
        if op_t or rom_t or gab_t:
            stage_t = "Romantic Partner / Lover" if rom_t else ("Closest Confidant (Gift of Gab)" if gab_t else "current bond")
            lines.append(
                f"VOICE_TONE_ANCHOR: Your emotional attitude toward {p_name} MUST stay true to your {stage_t} bond and PIPER'S FORMED OPINION above."
            )

    recent = (snapshot.get("recent_lines") or [])[-8:]
    if recent:
        lines.append("DO NOT REPEAT ANY OF THESE RECENT LINES OR PHRASINGS: " + " | ".join(recent))

    if event in ("combat_kill", "combat_taunt", "combat_start", "combat_end"):
        lines.append('JSON FORMAT (keep ultra-short, ONLY the "say" key): {"say": "<short spoken combat line>"}')

    return "\n".join(lines)
