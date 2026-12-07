"""Frases de Voz Icónicas Pre-Cacheadas (latencia 0.00s) para Piper Wright (Edición 100% Español).

Incluye las reacciones características de Piper como periodista y compañera fuera del chat en vivo:
- Reclutamiento, órdenes de espera/seguimiento, inicio/fin de combate,
- Provocaciones de combate (`combat_taunt`) dirigidas directamente al enemigo por tipo (saqueadores, synths, sanguinarios, supermutantes, necrófagos, artilleros, robots, mirelurks, radescorpiones, yao guai),
- Elogios directos en 2.ª persona a compañeras al lograr una baja (`combat_kill` de Heather, Ivy, Lucy o compañeras vanilla),
- Reacciones directas en 2.ª persona al curar (`ally_healed` tanto si Azul cura a una compañera como si Heather/compañera cura a Ivy, a Piper o a Azul),
- Reacciones de Afinidad.
"""

import hashlib
import random
from pathlib import Path

HERE = Path(__file__).parent
BARKS_CACHE_DIR = HERE / "state" / "barks_cache_es"

BARKS_ES: dict[str, list[str]] = {
    "recruited": [
        "¡Oye, Azul! Tú abre camino, que llevo la libreta lista y una portada que llenar.",
        "¡Trato hecho, Azul! Vamos a desenterrar la verdadera historia ahí fuera.",
    ],
    "dismissed": [
        "Entendido, Azul. Volveré a la redacción de Publick Occurrences en Diamond City para ver cómo está Nat.",
        "De acuerdo, Azul. ¡Intenta no protagonizar demasiados titulares sin que esté yo para escribirlos!",
    ],
    "follow_me": [
        "¡Justo detrás de ti, Azul! Tú mandas.",
        "Lápiz y pistola de 10 milímetros listos, Azul. ¡En marcha!",
        "¡Pisándote los talones, Azul! Vamos a por la siguiente exclusiva.",
        "¡Cuando quieras, Azul! A ver qué sacamos en claro.",
    ],
    "wait_here": [
        "Captado, Azul. Me quedo aquí mismo repasando mis notas de campo.",
        "Mantengo la posición aquí, Azul. ¡Pero no hagas esperar demasiado a una periodista!",
        "De acuerdo, vigilaré nuestras espaldas desde aquí, Azul.",
    ],
    "combat_start": [
        "¡Ojo, Azul, vienen problemas y no buscan una entrevista!",
        "¡Cuidado, Azul! ¡Hostiles al frente!",
        "¡Parece que toca hacerlo por las malas! ¡A cubierto, Azul!",
        "¡Se acabó el periodismo diplomático, armas arriba, Azul!",
    ],
    "combat_taunt": [
        "¡¿Eso es todo lo que tenéis?! ¡Publick Occurrences no se rinde tan fácil!",
        "¡Hoy os habéis metido con el equipo equivocado!",
        "¡Vamos, asomad la cabeza! ¡Me estáis retrasando el cierre de edición!",
        "¡¿De verdad creéis que unas cuantas balas van a frenar este reportaje?! ¡Seguid soñando!",
        "¡Hora de ajustar cuentas con la prensa, escoria del Yermo!",
        "¡Mal día para buscar pelea con nosotros! ¡Retiraos mientras podáis!",
    ],
    "combat_kill": [
        "¡En el blanco, Azul! ¡Tacha a otro de la lista!",
        "¡Uno menos! ¡Recuérdame que nunca me ponga en tu lista negra, Azul!",
        "¡Abatido! ¡Mantén los ojos bien abiertos por si quedan más, Azul!",
        "¡Disparo limpio, Azul! ¡Un problema menos entre nosotros y la verdad!",
        "¡Fuera de combate! ¡Haces que parezca fácil, Azul!",
        "¡Objetivo caído! ¡Vigila el flanco, Azul, yo te cubro la espalda!",
    ],
    "combat_end": [
        "¡Despejado, Azul! Esto va directo a la portada de Publick Occurrences.",
        "Una amenaza menos en la crónica. ¿Estás de una pieza, Azul?",
        "¡Y cierre de edición! Recuérdame que nunca me ponga en tu lista negra, Azul.",
        "Uf, seguimos enteros. ¡Buena puntería, Azul!",
        "Fin del trayecto para ellos. Veamos si han dejado alguna pista, Azul.",
    ],
    "companion_hurt": [
        "¡Ugh, me han dado, Azul! ¡Me vendría de perlas un estimulante!",
        "¡Estoy bajo fuego, Azul, necesito una mano aquí!",
    ],
    "companion_recovered": [
        "¡Ya estoy en pie, gracias, Azul! No es tan fácil callar a la prensa.",
    ],
    "ally_healed": [
        "¡Aguanta ahí, {ally}, que Azul ya te ha puesto un estimulante!",
        "¿Estás de una pieza por ahí, {ally}? ¡Menos mal que Azul llegó a tiempo!",
        "¡Arriba de nuevo, {ally}! En este equipo no dejamos a nadie atrás.",
        "¡Ese estimulante ya hace efecto, {ally}, respira hondo!",
    ],
    "ally_hurt": [
        "¡Resiste, {ally}! ¡Azul, han herido a {ally}, pásale un estimulante!",
        "¡Aguanta con nosotros, {ally}! ¡Azul, ayudemos a {ally}!",
        "¡No te rindas, {ally}, ya vamos a ayudarte!",
    ],
    "affinity_like": [
        "Así se hace, Azul. Defendiendo a la gente corriente.",
        "Buena jugada, Azul. Un buen periodista —y un buen amigo— siempre mira más allá.",
        "Sabía que mi olfato no fallaba cuando te vi en la puerta de Diamond City, Azul.",
        "Eso ha sido muy noble por tu parte, Azul. A la Commonwealth le hace falta más gente así.",
    ],
    "affinity_love": [
        "¿Sabes, Azul? Viajar contigo casi consigue que una periodista cínica vuelva a creer en los héroes.",
        "Eso sí que merece un titular a cinco columnas, Azul. Acabas de hacer la Commonwealth un poco mejor.",
        "Honesto, valiente y dando la cara por los que no pueden defenderse... eres alguien único, Azul.",
    ],
    "affinity_dislike": [
        "Vamos, Azul... somos mejores que eso, no hace falta exprimir a quien apenas tiene para vivir.",
        "Uf, eso no me ha gustado nada, Azul. Así actúan los matones de las Gradas Altas.",
        "¿En serio, Azul? Si me enterase de que otro hace eso, lo pondría verde en Publick Occurrences.",
    ],
    "affinity_hate": [
        "¡¿Pero qué haces, Azul?! ¡Eso ha sido a sangre fría! ¡No viajo contigo para ver cómo haces daño a inocentes!",
        "¡Basta! ¡Eso cruza todas las líneas que defiendo, Azul!",
    ],
    "affinity_max_perk": [
        "Me pasé la vida manteniendo a todo el mundo a distancia tras una libreta, Azul... hasta que llegaste tú. Pase lo que pase en este yermo, tienes mi confianza para siempre.",
    ],
    "story_intro": [
        "Fundé Publick Occurrences en Diamond City después de que mis carteles salvaran mi pueblo natal del asesino de mi padre, el capitán Mayburn... ¡y viajar contigo, Azul, es el mayor reportaje de mi vida!",
    ],
}

PIPER_SELF_KILL_BARKS_ES: dict[str, list[str]] = {
    "default": [
        "¡Uno menos cortesía de Publick Occurrences! ¡Sigo teniendo buena puntería, Azul!",
        "¡Abatido por mí misma! ¡¿Quién dijo que las periodistas no sabemos disparar, Azul?!",
        "¡Ese corre de mi cuenta, Azul! ¡La prensa devuelve el golpe!",
        "¡Al suelo! ¡Parece que practicar tiro ha dado sus frutos, Azul!",
        "¡Uno menos de mi parte! ¡Sigue avanzando, Azul, yo cubro este ángulo!",
    ],
    "raider": [
        "¡Un saqueador menos cortesía de Publick Occurrences!",
        "¡He abatido yo misma a ese saqueador! ¡Que se metan con otro la próxima vez!",
    ],
    "mutant": [
        "¡He derribado yo misma a ese supermutante! ¡Toma nota, Azul!",
    ],
    "ghoul": [
        "¡He tumbado yo misma a ese necrófago salvaje! ¡Por los pelos, Azul!",
    ],
    "synth": [
        "¡He abatido yo misma a ese synth! ¡Decidle al Instituto que Piper Wright les manda recuerdos!",
    ],
}

# Elogios 100% directos en segunda persona dirigidos a la compañera que consigue la baja
ALLY_KILL_BARKS_ES: list[str] = [
    "¡Buen disparo, {ally}! ¡Recuérdame que nunca me ponga en tu lista negra!",
    "¡Menudo derribo, {ally}! ¡Tacha a otro de la lista!",
    "¡{ally}, lo has dejado seco! ¡Qué buena puntería tienes!",
    "¡Blanco limpio, {ally}! ¡No se te escapa ni una!",
    "¡Gran puntería, {ally}, sigue manteniéndolos a raya!",
]

# Comentarios neutrales cuando la autoría de la baja es ambigua (aliado/torreta/fuego cruzado)
TEAM_KILL_BARKS_ES: list[str] = [
    "¡Un problema menos en la Commonwealth!",
    "¡Bueno, asunto zanjado!",
    "¡Uno menos en pie — ya era hora!",
    "¡Tachamos una amenaza más de la lista!",
]

PIPER_HEALED_BY_ALLY_BARKS_ES: list[str] = [
    "¡Gracias por el parche, {healer}! ¡Por un segundo creí que no lo contaba!",
    "¡Te debo una, {healer}! ¡Ya estoy de vuelta en la pelea!",
]

PLAYER_HEALED_BY_ALLY_BARKS_ES: list[str] = [
    "¡Buena salvada curando a Azul, {healer}! ¡Qué reflejos!",
    "¡Bien visto, {healer}! ¡Gracias por mantener a Azul de una pieza!",
]

ALLY_HEALED_BY_ALLY_BARKS_ES: list[str] = [
    "¡Gran trabajo en equipo, {healer}! ¿Aguantas bien por ahí, {ally}?",
    "¡Buen parche, {healer}! ¡De vuelta al combate, {ally}!",
]

ENEMY_KILL_BARKS_ES: dict[str, list[str]] = {
    "raider": [
        "¡Un saqueador menos! ¡Buen disparo, Azul!",
        "¡Ese saqueador no volverá a tenderle una emboscada a nadie! ¡Buena puntería, Azul!",
        "¡Un saqueador menos aterrorizando la Commonwealth! ¡Sigue así, Azul!",
    ],
    "turret": [
        "¡Esa torreta ya es chatarra! ¡Buena puntería, Azul!",
        "¡Buenas noches para esa lata! ¡Buen tiro, Azul!",
    ],
    "mutant": [
        "¡Al suelo el grandullón verde! ¡Menudo disparo, Azul!",
        "¡Un supermutante menos en nuestro camino! ¡Bien hecho, Azul!",
    ],
    "ghoul": [
        "¡No te levantes, necrófago! ¡Buenos reflejos, Azul!",
        "¡Ese salvaje ya no se levanta! ¡Buen ojo, Azul!",
    ],
    "synth": [
        "¡Una marioneta menos del Instituto pisándonos los talones! ¡Gran disparo, Azul!",
        "¡Chatarra sintética para el Instituto! ¡Buena puntería, Azul!",
    ],
    "gunner": [
        "¡Tanto mercenario Artillero para nada! ¡Buen derribo, Azul!",
    ],
    "deathclaw": [
        "¡Ha caído el sanguinario! ¡Eso sí que es portada mañana, Azul!",
    ],
}

# Provocaciones 100% dirigidas al enemigo por tipo (nunca dirigidas a Azul)
ENEMY_TAUNT_BARKS_ES: dict[str, list[str]] = {
    "raider": [
        "¡Vamos, saqueadores! ¡¿Esa es vuestra mejor puntería?!",
        "¡Habéis elegido a la periodista equivocada para una emboscada, carroñeros!",
        "¡Hora de pagar las cuentas con la prensa, escoria saqueadora!",
    ],
    "turret": [
        "¡Traga plomo, montón de chatarra oxidada!",
        "¡A ver cómo aguantan tus circuitos esto, lata vieja!",
    ],
    "mutant": [
        "¡Eh, grandullón verde! ¡Eres ruidoso, lento y tienes una puntería pésima!",
        "¡Vamos, mole verde, ¿eso es todo lo que tienes?!",
    ],
    "ghoul": [
        "¡Atrás, necrófago podrido, ni te acerques!",
        "¡Guárdate esas garras, salvaje!",
    ],
    "synth": [
        "¡Decidle a Padre que la prensa no se asusta fácilmente, marionetas de plástico!",
        "¡Vuelve a tu laboratorio, engendro sintético!",
    ],
    "gunner": [
        "¡Tanto equipo militar y los Artilleros seguís sin darle ni a una periodista!",
        "¡¿Quién os paga el contrato hoy, Artilleros?! ¡Espero que tengáis seguro de vida!",
    ],
    "deathclaw": [
        "¡Atrás, lagarto gigante, hoy no somos tu almuerzo!",
        "¡Traga plomo, bestia con cuernos!",
    ],
    "mirelurk": [
        "¡Asoma fuera del caparazón, cangrejo mutante!",
    ],
    "radscorpion": [
        "¡Aleja ese aguijón venenoso de nosotros, bicho gigante!",
    ],
    "yao_guai": [
        "¡Atrás, bola de pelo, vete a hibernar a otra parte!",
    ],
}

# Barks instantáneos pre-cacheados (0.00s) mientras Piper consulta en vivo la Wiki de Fallout / Sim Settlements 2
CHECKING_NOTES_BARKS_ES: list[str] = [
    "Dame un segundo, Azul, déjame revisar mis notas de prensa...",
    "Espera un momento, voy a mirar mi cuaderno de campo...",
    "No te muevas, Azul, déjame consultar mis apuntes un segundo...",
    "Dame un segundito mientras busco eso en mis archivos...",
    "Un segundo, Azul, creo que apunté algo sobre esto en mi libreta...",
    "Déjame echar un vistazo rápido a mis notas de reportera...",
]

for _ally_short in ("Heather", "Ivy", "Jake", "Lucy"):
    PIPER_SELF_KILL_BARKS_ES[f"_prewarm_{_ally_short}"] = (
        [t.format(ally=_ally_short) for t in ALLY_KILL_BARKS_ES]
        + [t.format(ally=_ally_short) for t in BARKS_ES["ally_healed"]]
        + [t.format(ally=_ally_short) for t in BARKS_ES["ally_hurt"]]
        + [t.format(healer=_ally_short) for t in PIPER_HEALED_BY_ALLY_BARKS_ES]
        + [t.format(healer=_ally_short) for t in PLAYER_HEALED_BY_ALLY_BARKS_ES]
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
    PIPER_SELF_KILL_BARKS_ES[f"_prewarm_pair_{_h_short}_{_a_short}"] = [
        t.format(healer=_h_short, ally=_a_short) for t in ALLY_HEALED_BY_ALLY_BARKS_ES
    ]
PIPER_SELF_KILL_BARKS_ES["_prewarm_checking_notes"] = list(CHECKING_NOTES_BARKS_ES)

_last_picked: dict[str, str] = {}


def pick_checking_notes_bark(player_name: str = "Azul") -> str:
    pn = (player_name or "Azul").strip()
    pool = (
        CHECKING_NOTES_BARKS_ES
        if pn.lower() == "azul"
        else [line for line in CHECKING_NOTES_BARKS_ES if "Azul" not in line]
    ) or CHECKING_NOTES_BARKS_ES
    prev = _last_picked.get("checking_notes")
    candidates = [o for o in pool if o != prev] or pool
    chosen = random.choice(candidates)
    _last_picked["checking_notes"] = chosen
    return chosen


def _short_companion_name(raw_name: str) -> str:
    s = (raw_name or "").strip()
    if not s:
        return "compañera"
    low = s.lower()
    if "heather" in low:
        return "Heather"
    if "ivy" in low:
        return "Ivy"
    if "jake" in low or "stranger" in low or "forastero" in low:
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
    if "deathclaw" in joined or "sanguinario" in joined:
        return "deathclaw"
    if "radscorpion" in joined or "radescorpión" in joined or "radescorpion" in joined:
        return "radscorpion"
    if "mirelurk" in joined:
        return "mirelurk"
    if "yao guai" in joined or "yaoguai" in joined:
        return "yao_guai"
    if any(k in joined for k in ("turret", "torreta", "protectron", "protectrón", "assaultron", "asaltrón", "sentry", "centinela", "gutsy", "robot", "eyebot", "ojobot")):
        return "turret"
    if "synth" in joined or "courser" in joined or "caza" in joined:
        return "synth"
    if "gunner" in joined or "artillero" in joined:
        return "gunner"
    if "mutant" in joined or "behemoth" in joined:
        return "mutant"
    if "ghoul" in joined or "feral" in joined or "necrófago" in joined or "necrofago" in joined:
        return "ghoul"
    if any(k in joined for k in ("raider", "saqueador", "scum", "psycho", "scavenger", "forged", "forjado", "jared", "gristle")):
        return "raider"
    return ""


def is_bark_event(event_name: str) -> bool:
    return event_name in BARKS_ES


def pick_bark_text(event_name: str, snapshot: dict | None = None) -> str | None:
    snap = snapshot or {}
    etag = _detect_enemy_tag(snap)

    if event_name == "combat_kill":
        killer_role = str(snap.get("killer_role") or "player").strip().lower()
        if killer_role == "piper":
            options = list(PIPER_SELF_KILL_BARKS_ES.get(etag, [])) + list(PIPER_SELF_KILL_BARKS_ES["default"])
        elif killer_role == "ally":
            raw_ally = str(snap.get("killer_name") or "")
            if not raw_ally:
                pnames = snap.get("party_companion_names") or []
                raw_ally = pnames[0] if pnames else "compañera"
            ally_short = _short_companion_name(raw_ally)
            options = [t.format(ally=ally_short) for t in ALLY_KILL_BARKS_ES]
        elif killer_role == "team":
            options = list(TEAM_KILL_BARKS_ES)
        else:
            base_options = list(BARKS_ES.get("combat_kill") or [])
            options = (ENEMY_KILL_BARKS_ES[etag] + base_options) if etag in ENEMY_KILL_BARKS_ES else base_options
    elif event_name == "ally_healed":
        healer_role = str(snap.get("healer_role") or "player").strip().lower()
        target_role = str(snap.get("heal_target_role") or "ally").strip().lower()
        raw_ally = str(snap.get("ally_name") or "")
        if not raw_ally:
            pnames = snap.get("party_companion_names") or []
            raw_ally = pnames[0] if pnames else "compañera"
        ally_short = _short_companion_name(raw_ally)
        raw_healer = str(snap.get("healer_name") or "")
        healer_short = _short_companion_name(raw_healer) if raw_healer else ""

        if healer_role == "ally" and target_role == "piper" and healer_short:
            options = [t.format(healer=healer_short) for t in PIPER_HEALED_BY_ALLY_BARKS_ES]
        elif healer_role == "ally" and target_role == "player" and healer_short:
            options = [t.format(healer=healer_short) for t in PLAYER_HEALED_BY_ALLY_BARKS_ES]
        elif healer_role == "ally" and healer_short and healer_short != ally_short:
            options = [t.format(healer=healer_short, ally=ally_short) for t in ALLY_HEALED_BY_ALLY_BARKS_ES]
        else:
            options = [t.format(ally=ally_short) for t in (BARKS_ES.get("ally_healed") or [])]
    elif event_name == "ally_hurt":
        raw_ally = str(snap.get("ally_name") or "")
        if not raw_ally:
            pnames = snap.get("party_companion_names") or []
            raw_ally = pnames[0] if pnames else "compañera"
        ally_short = _short_companion_name(raw_ally)
        options = [t.format(ally=ally_short) for t in (BARKS_ES.get("ally_hurt") or [])]
    else:
        base_options = list(BARKS_ES.get(event_name) or [])
        if not base_options:
            return None
        if event_name == "combat_taunt" and etag in ENEMY_TAUNT_BARKS_ES:
            options = list(ENEMY_TAUNT_BARKS_ES[etag])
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
    """Devuelve todas las frases concretas (sin plantillas {}) para pre-cachear en disco a 0.00s."""
    seen: set[str] = set()
    out: list[str] = []
    for d in (BARKS_ES, ENEMY_KILL_BARKS_ES, ENEMY_TAUNT_BARKS_ES, PIPER_SELF_KILL_BARKS_ES):
        for lines in d.values():
            for line in lines:
                if "{" in line or "}" in line:
                    continue
                if line not in seen:
                    seen.add(line)
                    out.append(line)
    return out


def bark_cache_path(text: str, voice_name: str) -> Path:
    h = hashlib.sha1(f"{voice_name}:es:{text}".encode("utf-8")).hexdigest()[:16]
    try:
        BARKS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        return BARKS_CACHE_DIR / f"{h}.wav"
    except OSError:
        fallback_dir = Path.home() / ".piper_ai_bridge" / "state" / "barks_cache_es"
        fallback_dir.mkdir(parents=True, exist_ok=True)
        return fallback_dir / f"{h}.wav"
