"""Pre-Cached Zero-Latency Iconic Voice Barks (0.00s latency) for Piper Wright (English Edition).

Includes Piper's signature journalistic & companion reactions outside live chat:
- Recruitment, follow/wait, combat start/end,
- Enemy-directed mid-combat taunts (`combat_taunt` shouted directly at Raiders, Synths, Deathclaws, Super Mutants, Ghouls, Gunners, Robots, Mirelurks, Radscorpions, Yao Guai),
- Direct 2nd-person companion praise on kill-shots (`combat_kill` by Heather, Ivy, Lucy, or vanilla companions),
- Direct 2nd-person healing reactions (`ally_healed` whether Blue heals a companion, or Heather/companion heals Ivy, Piper, or Blue),
- Affinity reactions (Liked, Loved, Disliked, Hated, Gift of Gab).
"""

import hashlib
import random
from pathlib import Path

HERE = Path(__file__).parent
BARKS_CACHE_DIR = HERE / "state" / "barks_cache_en"

BARKS_EN: dict[str, list[str]] = {
    "recruited": [
        "Hey, Blue! Lead the way—I've got my pencil sharp and a front page to fill.",
        "Deal, Blue! Let's go dig up the real story out there.",
    ],
    "dismissed": [
        "Got it, Blue. I'll head back to Publick Occurrences in Diamond City and check on Nat.",
        "Alright, Blue. Try not to make too many headlines without me around to write 'em!",
    ],
    "follow_me": [
        "Right behind you, Blue! Lead on.",
        "Notepad and 10mm ready, Blue. Let's move!",
        "On your heels, Blue! Let's see where the next lead takes us.",
        "Whenever you're ready, Blue! Let's go.",
    ],
    "wait_here": [
        "You got it, Blue. I'll hold right here and catch up on my field notes.",
        "Staying put right here, Blue. Don't keep a reporter waiting too long!",
        "Alright, I'll watch our backs from right here, Blue.",
    ],
    "combat_start": [
        "Heads up, Blue, looks like we've got company—and they don't want an interview!",
        "Watch out, Blue! Hostiles incoming!",
        "Guess we're doing this the loud way! Take cover, Blue!",
        "So much for investigative diplomacy—weapons up, Blue!",
    ],
    "combat_taunt": [
        "Is that all you've got?! Publick Occurrences doesn't fold that easy!",
        "You picked a fight with the wrong crew today!",
        "Come on, poke your head out! You're holding up my deadline!",
        "You think a few bullets are gonna stop this story?! Keep dreaming!",
        "Time to pay the Piper, you wasteland creeps!",
        "Bad move picking a fight with us! Back off while you still can!",
    ],
    "combat_kill": [
        "Bullseye, Blue! Scratch another one off the list!",
        "Got 'em! Remind me never to get on your bad side, Blue!",
        "One down! Keep your eyes peeled for the rest of 'em, Blue!",
        "Clean shot, Blue! That's one less problem between us and the truth!",
        "Down for the count! You make this look easy, Blue!",
        "Target down! Watch the flank, Blue, I've got your back!",
    ],
    "combat_end": [
        "All clear, Blue! Now that's one for the front page of Publick Occurrences.",
        "Scratch another threat off the record. You in one piece, Blue?",
        "And that's print! Remind me never to get on your bad side, Blue.",
        "Phew, still breathing. Nice shooting, Blue!",
        "End of the line for them. Let's see what they were hiding, Blue.",
    ],
    "companion_hurt": [
        "Ugh, I'm hit, Blue! Could really use a Stimpak over here!",
        "Taking heavy fire, Blue—need a hand here!",
    ],
    "companion_recovered": [
        "Back on my feet—thanks, Blue! Takes more than that to silence the press.",
    ],
    "ally_healed": [
        "Hang in there, {ally}—Blue's got you patched up!",
        "You holding up okay over there, {ally}? Glad Blue got to you in time!",
        "Back on your feet, {ally}! Nobody gets left behind on this beat.",
        "Stimpak's kicking in, {ally}—deep breath, you're back in the fight!",
    ],
    "ally_hurt": [
        "Hold on, {ally}! Blue, {ally} is hit bad—get a Stimpak over there!",
        "Stay with us, {ally}! Blue, help {ally} up!",
        "Hang tough, {ally}! Help is on the way!",
    ],
    "affinity_like": [
        "Now that's what I like to see, Blue. Looking out for people who need a break.",
        "Good call, Blue. A good reporter—and a good friend—always looks deeper.",
        "Knew I had a good hunch about you at the Diamond City gates, Blue.",
        "That was decent of you, Blue. The Commonwealth could use more of that.",
    ],
    "affinity_love": [
        "You know, Blue... traveling with you almost makes a cynical reporter believe in heroes again.",
        "Now that deserves a headline, Blue. You just made the Commonwealth a little brighter.",
        "Honest, brave, and standing up for the little guy... you're one of a kind, Blue.",
    ],
    "affinity_dislike": [
        "Come on, Blue... we're better than shaking down folks who are barely scraping by.",
        "Ugh, didn't love that move, Blue. That's how the Upper Stands crowd acts.",
        "Really, Blue? If I caught someone else doing that, I'd put 'em in the paper.",
    ],
    "affinity_hate": [
        "What the hell, Blue?! That was cold-blooded! I didn't sign up to watch you hurt innocent people!",
        "Stop! That crosses every line I stand for, Blue!",
    ],
    "affinity_max_perk": [
        "I spent my whole life keeping people at arm's length behind a notepad, Blue... until you. Whatever happens out here in the Commonwealth, you've got my trust for good.",
    ],
    "story_intro": [
        "I founded Publick Occurrences in Diamond City after handmade investigative posters saved my hometown from my father's killer, Captain Mayburn... and traveling with you, Blue, is the biggest story of my life!",
    ],
}

PIPER_SELF_KILL_BARKS_EN: dict[str, list[str]] = {
    "default": [
        "Scratch one for Publick Occurrences! Still got my aim, Blue!",
        "Got 'em myself! Who says investigative reporters can't shoot, Blue?!",
        "That one's on my tab, Blue! The press hits back!",
        "Dropped 'em! Guess all that target practice paid off, Blue!",
        "One down by yours truly! Keep moving, Blue, I've got this angle covered!",
    ],
    "raider": [
        "Scratch one Raider courtesy of Publick Occurrences!",
        "Got that Raider myself! Pick on someone else next time!",
    ],
    "mutant": [
        "Brought that Super Mutant down myself! Take notes, Blue!",
    ],
    "ghoul": [
        "Put that feral down myself! Too close for comfort, Blue!",
    ],
    "synth": [
        "Dropped that Synth myself! Tell the Institute Piper Wright sends her regards!",
    ],
}

# 100% direct 2nd-person praise spoken straight TO the companion who got the kill
ALLY_KILL_BARKS_EN: list[str] = [
    "Nice shot, {ally}! Remind me never to get on your bad side!",
    "Hell of a takedown, {ally}! Scratch another one off the list!",
    "{ally}, you dropped 'em cold! Good shooting over there!",
    "Clean hit, {ally}! You don't miss a beat!",
    "Great aim, {ally}! Keep 'em pinned down!",
]

# Neutral kill remarks when attribution is ambiguous (teammate/turret/crossfire) so Blue isn't wrongly credited
TEAM_KILL_BARKS_EN: list[str] = [
    "One less problem in the Commonwealth!",
    "Well, that takes care of that!",
    "Down they go — good riddance!",
    "Scratch one more off the threat list!",
]

# Direct 2nd-person healing barks when a companion (e.g. Heather) heals Piper, Blue, or another companion (e.g. Ivy)
PIPER_HEALED_BY_ALLY_BARKS_EN: list[str] = [
    "Thanks for the patch-up, {healer}! Thought I was done for!",
    "Owe you one, {healer}! Takes more than that to stop Publick Occurrences!",
]

PLAYER_HEALED_BY_ALLY_BARKS_EN: list[str] = [
    "Nice save patching Blue up, {healer}! Quick thinking!",
    "Good looking out, {healer}! Way to keep Blue in one piece!",
]

ALLY_HEALED_BY_ALLY_BARKS_EN: list[str] = [
    "Great teamwork, {healer}! You holding up okay over there, {ally}?",
    "Nice patch-up, {healer}! Back on your feet, {ally}!",
]

ENEMY_KILL_BARKS_EN: dict[str, list[str]] = {
    "raider": [
        "Scratch one more Raider! Nice shot, Blue!",
        "That Raider won't be ambushing anyone else! Good shooting, Blue!",
        "One less Raider terrorizing the Commonwealth! Keep 'em coming, Blue!",
    ],
    "turret": [
        "That turret's scrap metal now! Nice aim, Blue!",
        "Lights out for that tin can! Good shot, Blue!",
    ],
    "mutant": [
        "Down goes the big green ugly! Hell of a shot, Blue!",
        "One less Super Mutant in our way! Nice takedown, Blue!",
    ],
    "ghoul": [
        "Stay down, feral! Nice reflexes, Blue!",
        "That feral's not getting back up! Good eye, Blue!",
    ],
    "synth": [
        "One less Institute puppet on our tail! Great shot, Blue!",
        "Scrap parts for the Institute! Nice shooting, Blue!",
    ],
    "gunner": [
        "So much for Gunner mercenaries! Nice takedown, Blue!",
    ],
    "deathclaw": [
        "Down goes the Deathclaw! Now THAT is front-page news, Blue!",
    ],
}

# 100% Enemy-directed combat taunts shouted straight AT the enemy by type (never addressed to the Player!)
ENEMY_TAUNT_BARKS_EN: dict[str, list[str]] = {
    "raider": [
        "Come on, Raiders! Is that the best shot you've got?!",
        "You picked the wrong reporter to ambush, you Jet-addled scavvers!",
        "Time to pay the Piper, Raider scum!",
    ],
    "turret": [
        "Eat lead, you hunk of pre-war scrap metal!",
        "Let's see how your circuits handle this, tin can!",
    ],
    "mutant": [
        "Hey ugly! You're loud, slow, and a terrible shot!",
        "Come on then, you oversized green brute—is that all you've got?!",
    ],
    "ghoul": [
        "Back off, you rotting feral—stay out of biting range!",
        "Keep your claws to yourself, feral!",
    ],
    "synth": [
        "Tell Father the press doesn't scare easy, you Institute puppets!",
        "Go short-circuit yourself, you plastic creep!",
    ],
    "gunner": [
        "All that military hardware and you Gunners still can't hit a reporter!",
        "Who's paying your contract today, Gunners?! Hope they bought you life insurance!",
    ],
    "deathclaw": [
        "Back off, you overgrown lizard—nobody's on your menu today!",
        "Come on, you horned ugly—eat lead!",
    ],
    "mirelurk": [
        "Crack open your shell, crab-face—let's finish this!",
    ],
    "radscorpion": [
        "Keep that venomous stinger away from us, you oversized bug!",
    ],
    "yao_guai": [
        "Back off, furball—go hibernate somewhere else!",
    ],
}

# Instant 0.00s pre-cached filler barks played while Piper performs a live Fallout / SS2 Wiki lookup
CHECKING_NOTES_BARKS_EN: list[str] = [
    "Give me a sec, Blue, let me check my press notes on that...",
    "Hang on a second, let me flip through my field notebook...",
    "Hold that thought, Blue—let me check my notes real quick...",
    "Give me just a second while I check my files on this...",
    "One sec, Blue, I wrote something down about this in my notebook...",
    "Let me check my reporter's notes real quick, hang on...",
]

# Pre-expanded companion lines for Heather, Ivy, Jake (SS2), and Lucy so they are pre-cached on disk at 0.00s latency
for _ally_short in ("Heather", "Ivy", "Jake", "Lucy"):
    PIPER_SELF_KILL_BARKS_EN[f"_prewarm_{_ally_short}"] = (
        [t.format(ally=_ally_short) for t in ALLY_KILL_BARKS_EN]
        + [t.format(ally=_ally_short) for t in BARKS_EN["ally_healed"]]
        + [t.format(ally=_ally_short) for t in BARKS_EN["ally_hurt"]]
        + [t.format(healer=_ally_short) for t in PIPER_HEALED_BY_ALLY_BARKS_EN]
        + [t.format(healer=_ally_short) for t in PLAYER_HEALED_BY_ALLY_BARKS_EN]
    )
for _h_short, _a_short in (
    ("Heather", "Ivy"),
    ("Ivy", "Heather"),
    ("Heather", "Jake"),
    ("Jake", "Heather"),
    ("Ivy", "Jake"),
    ("Jake", "Ivy"),
    ("Heather", "Lucy"),
    ("Lucy", "Heather"),
):
    PIPER_SELF_KILL_BARKS_EN[f"_prewarm_pair_{_h_short}_{_a_short}"] = [
        t.format(healer=_h_short, ally=_a_short) for t in ALLY_HEALED_BY_ALLY_BARKS_EN
    ]
PIPER_SELF_KILL_BARKS_EN["_prewarm_checking_notes"] = list(CHECKING_NOTES_BARKS_EN)

_last_picked: dict[str, str] = {}


def pick_checking_notes_bark(player_name: str = "Blue") -> str:
    pn = (player_name or "Blue").strip()
    pool = (
        CHECKING_NOTES_BARKS_EN
        if pn.lower() == "blue"
        else [line for line in CHECKING_NOTES_BARKS_EN if "Blue" not in line]
    ) or CHECKING_NOTES_BARKS_EN
    prev = _last_picked.get("checking_notes")
    candidates = [o for o in pool if o != prev] or pool
    chosen = random.choice(candidates)
    _last_picked["checking_notes"] = chosen
    return chosen


def _short_companion_name(raw_name: str) -> str:
    s = (raw_name or "").strip()
    if not s:
        return "partner"
    low = s.lower()
    if "heather" in low:
        return "Heather"
    if "ivy" in low:
        return "Ivy"
    if "jake" in low or "stranger" in low:
        return "Jake"
    if "lucy" in low:
        return "Lucy"
    if "valentine" in low or low == "nick":
        return "Nick"
    if "danse" in low:
        return "Danse"
    if "garvey" in low or "preston" in low:
        return "Preston"
    if "longfellow" in low:
        return "Longfellow"
    if "maccready" in low:
        return "MacCready"
    return s.split()[0]


def _detect_enemy_tag(snapshot: dict | None) -> str:
    if not snapshot:
        return ""
    blobs: list[str] = []
    loc = str(snapshot.get("location_name") or snapshot.get("world", {}).get("location") or "").lower()
    if "corvega" in loc:
        blobs.append("raider")
    for k_direct in ("killed_enemy", "taunt_target"):
        val = str(snapshot.get(k_direct) or "").lower()
        if val:
            blobs.append(val)
    for ce in snapshot.get("combat_enemies") or []:
        blobs.append(str(ce).lower())
    for key in ("nearby_humans", "nearby_animals"):
        for item in snapshot.get(key) or []:
            if item.get("dead") and snapshot.get("event") != "combat_kill":
                continue
            kind = str(item.get("kind") or item.get("role") or "").lower()
            if kind:
                blobs.append(kind)
    joined = " ".join(blobs)
    if "deathclaw" in joined:
        return "deathclaw"
    if "radscorpion" in joined:
        return "radscorpion"
    if "mirelurk" in joined:
        return "mirelurk"
    if "yao guai" in joined or "yaoguai" in joined:
        return "yao_guai"
    if any(k in joined for k in ("turret", "protectron", "assaultron", "sentry", "gutsy", "robot", "eyebot")):
        return "turret"
    if "synth" in joined or "courser" in joined:
        return "synth"
    if "gunner" in joined:
        return "gunner"
    if "mutant" in joined or "behemoth" in joined:
        return "mutant"
    if "ghoul" in joined or "feral" in joined:
        return "ghoul"
    if any(k in joined for k in ("raider", "scum", "psycho", "scavenger", "forged", "triggermen", "jared", "gristle")):
        return "raider"
    return ""


def is_bark_event(event_name: str) -> bool:
    return event_name in BARKS_EN


def pick_bark_text(event_name: str, snapshot: dict | None = None) -> str | None:
    snap = snapshot or {}
    etag = _detect_enemy_tag(snap)

    if event_name == "combat_kill":
        killer_role = str(snap.get("killer_role") or "player").strip().lower()
        if killer_role == "piper":
            options = list(PIPER_SELF_KILL_BARKS_EN.get(etag, [])) + list(PIPER_SELF_KILL_BARKS_EN["default"])
        elif killer_role == "ally":
            raw_ally = str(snap.get("killer_name") or "")
            if not raw_ally:
                pnames = snap.get("party_companion_names") or []
                raw_ally = pnames[0] if pnames else "partner"
            ally_short = _short_companion_name(raw_ally)
            options = [t.format(ally=ally_short) for t in ALLY_KILL_BARKS_EN]
        elif killer_role == "team":
            options = list(TEAM_KILL_BARKS_EN)
        else:
            base_options = list(BARKS_EN.get("combat_kill") or [])
            options = (ENEMY_KILL_BARKS_EN[etag] + base_options) if etag in ENEMY_KILL_BARKS_EN else base_options
    elif event_name == "ally_healed":
        healer_role = str(snap.get("healer_role") or "player").strip().lower()
        target_role = str(snap.get("heal_target_role") or "ally").strip().lower()
        raw_ally = str(snap.get("ally_name") or "")
        if not raw_ally:
            pnames = snap.get("party_companion_names") or []
            raw_ally = pnames[0] if pnames else "partner"
        ally_short = _short_companion_name(raw_ally)
        raw_healer = str(snap.get("healer_name") or "")
        healer_short = _short_companion_name(raw_healer) if raw_healer else ""

        if healer_role == "ally" and target_role == "piper" and healer_short:
            options = [t.format(healer=healer_short) for t in PIPER_HEALED_BY_ALLY_BARKS_EN]
        elif healer_role == "ally" and target_role == "player" and healer_short:
            options = [t.format(healer=healer_short) for t in PLAYER_HEALED_BY_ALLY_BARKS_EN]
        elif healer_role == "ally" and healer_short and healer_short != ally_short:
            options = [t.format(healer=healer_short, ally=ally_short) for t in ALLY_HEALED_BY_ALLY_BARKS_EN]
        else:
            options = [t.format(ally=ally_short) for t in (BARKS_EN.get("ally_healed") or [])]
    elif event_name == "ally_hurt":
        raw_ally = str(snap.get("ally_name") or "")
        if not raw_ally:
            pnames = snap.get("party_companion_names") or []
            raw_ally = pnames[0] if pnames else "partner"
        ally_short = _short_companion_name(raw_ally)
        options = [t.format(ally=ally_short) for t in (BARKS_EN.get("ally_hurt") or [])]
    else:
        base_options = list(BARKS_EN.get(event_name) or [])
        if not base_options:
            return None
        if event_name == "combat_taunt" and etag in ENEMY_TAUNT_BARKS_EN:
            # Prefer enemy-specific taunts when we know the exact enemy type!
            options = list(ENEMY_TAUNT_BARKS_EN[etag])
        else:
            options = base_options

    if not options:
        return None
    if len(options) == 1:
        return options[0]
    prev = _last_picked.get(event_name)
    candidates = [o for o in options if o != prev] or options
    chosen = random.choice(candidates)
    _last_picked[event_name] = chosen
    return chosen


def all_prewarm_lines() -> list[str]:
    """Returns all concrete (non-template) bark lines for 0.00s disk WAV pre-caching."""
    seen: set[str] = set()
    out: list[str] = []
    for d in (BARKS_EN, ENEMY_KILL_BARKS_EN, ENEMY_TAUNT_BARKS_EN, PIPER_SELF_KILL_BARKS_EN):
        for lines in d.values():
            for line in lines:
                if "{" in line or "}" in line:
                    continue
                if line not in seen:
                    seen.add(line)
                    out.append(line)
    return out


def bark_cache_path(text: str, voice_name: str) -> Path:
    h = hashlib.sha1(f"{voice_name}:en:{text}".encode("utf-8")).hexdigest()[:16]
    try:
        BARKS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        return BARKS_CACHE_DIR / f"{h}.wav"
    except OSError:
        fallback_dir = Path.home() / ".piper_ai_bridge" / "state" / "barks_cache_en"
        fallback_dir.mkdir(parents=True, exist_ok=True)
        return fallback_dir / f"{h}.wav"
