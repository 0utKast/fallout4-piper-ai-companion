"""Construye los mensajes de sistema y usuario en español para Piper Wright con Progreso Dinámico de Historia, Afinidad, Ubicación Exacta por Marcadores, Trato Directo en 2.ª Persona a Compañeros/Enemigos, Sliders de Personalidad y RAG Multi-Turno."""

import random
import re
from pathlib import Path

import personas
from lore_rag import get_active_persona_text, get_lore_rag

HERE = Path(__file__).parent
RULES = HERE / "prompts" / "rules.md"

_LOCATION_QUESTION_WORDS = (
    "donde",
    "dónde",
    "lugar",
    "sitio",
    "aqui",
    "aquí",
    "estamos",
    "afuera",
    "fuera",
    "cerca",
    "calle",
    "edificio",
    "zona",
    "ciudad",
    "pueblo",
    "diamond",
    "sanctuary",
    "commonwealth",
    "goodneighbor",
    "jamaica",
    "lexington",
    "concord",
    "quincy",
    "bunker",
    "castillo",
    "refugio",
    "far harbor",
    "nuka",
    "alrededor",
    "oscuro",
    "tiempo",
    "niebla",
    "lluvia",
)

STORY_MILESTONE_LABELS_ES = {
    "min_concord": "Rescatasteis a Preston Garvey y a los supervivientes de Quincy en Concord",
    "nick_rescued": "Rescatasteis al detective Nick Valentine de Skinny Malone en el Refugio 114",
    "kellogg_dead": "Rastreasteis y abatisteis al mercenario del Instituto Conrad Kellogg en Fort Hagen",
    "prydwen_arrived": "Presenciasteis la llegada del dirigible Prydwen de la Hermandad del Acero a la Commonwealth",
    "memory_den": "Explorasteis los recuerdos cibernéticos de Kellogg con la Dra. Amari en el Memory Den de Goodneighbor",
    "virgil_found": "Cruzasteis el Mar Resplandeciente y encontrasteis al científico desertor del Instituto Brian Virgil",
    "courser_chip": "Abatisteis al caza del Instituto en Greenetech Genetics y recuperasteis el chip de caza",
    "breached_institute": "Construisteis el Interceptor de Señal, Azul se teletransportó dentro del Instituto y descubristeis que 'Padre' es Shaun envejecido",
    "castle_retaken": "Recuperasteis El Castillo frente a la reina mirelurk junto a los Minutemen",
    "joined_railroad": "Contactasteis con Desdémona y el Ferrocarril bajo la iglesia Old North Church",
    "joined_bos": "Subisteis al Prydwen y conocisteis a la Hermandad del Acero del Élder Maxson",
    "danse_synth": "Se descubrió el impactante secreto de que el paladín Danse figura como synth",
    "institute_destroyed": "Destruisteis el Instituto en 'La Opción Nuclear', el mayor titular de portada en la historia de Publick Occurrences",
    "institute_wins": "El Instituto tomó el control de la Commonwealth, inspirando el amargo artículo de Piper '¿Temer al futuro?'",
}

_REPORTER_KEYWORDS = (
    "reporter",
    "journalist",
    "publick occurrences",
    "newspaper",
    "journalism",
    "periodista",
    "reportera",
    "periódico",
    "periodico",
)

_LOCKPICK_ANGLES_ES = (
    "bromea sobre su juego de muñeca con esa horquilla sin repetir tu frase anterior de ganzúa",
    "pregúntate en voz alta qué botín o secreto de antes de la guerra esconderá esa cerradura",
    "haz un guiño callejero de Diamond City sobre lo limpio que ha sonado el clic del pestillo",
    "desea en voz alta que dentro haya buen botín y no solo un tenedor oxidado y dos chapas",
    "bromea diciendo que tú vigilas la esquina mientras abre cerraduras más rápido que Danny Sullivan el portón",
    "elogia con ironía bostoniana su maña para abrir cualquier cerrojo sin hacer ruido",
)

_HACK_ANGLES_ES = (
    "reacciona con curiosidad por saber qué correos o trapos sucios de antes de la guerra guarda ese terminal",
    "felicita su habilidad para saltarse las contraseñas de RobCo sin bloquear el sistema",
    "haz un comentario irónico sobre husmear en pantallas verdes ajenas",
    "bromea con ficharle como jefe técnico de investigación para Publick Occurrences",
)


_INTERROGATIVE_STARTS_ES = (
    "donde",
    "dónde",
    "por que",
    "por qué",
    "quien",
    "quién",
    "cual",
    "cuál",
    "qué ",
    "que ",
    "cómo ",
    "como ",
    "cuándo ",
    "cuando ",
    "puedes ",
    "sabes ",
    "dime ",
)

_NON_PLACE_WORDS_ES = {
    "no",
    "combate",
    "peligro",
    "problemas",
    "apuros",
    "sigilo",
    "guerra",
    "desacuerdo",
    "pausa",
    "marcha",
    "servoarmadura",
    "oscuridad",
    "forma",
}


def _smart_location_title(loc_str: str) -> str:
    minor = {"de", "del", "la", "las", "el", "los", "y", "en", "al", "of", "the"}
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
    """Extrae una aclaración o corrección declarativa de ubicación del chat del jugador (nunca de preguntas)."""
    raw = (player_text or "").strip()
    if not raw or "?" in raw or "¿" in raw:
        return ""
    low_lead = raw.lower().lstrip()
    if low_lead.startswith(_INTERROGATIVE_STARTS_ES):
        return ""

    patterns = (
        r"(?:^|[.!?;]\s*)(?:no[,\s]+)?no\s+estamos\s+en\s+[^.,;!?]+[,;.\s]+(?:estamos\s+)?(?:en|cerca\s+de|fuera\s+de|dentro\s+de)\s+(?:el\s+|la\s+)?([A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9][A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9'’\-\s]{1,45})",
        r"^(?:no[,\s]+|en\s+realidad[,\s]+|oye[,\s]+|piper[,\s]+)*(?:estamos|estoy)\s+(?:ahora\s+mismo\s+|actualmente\s+|todavía\s+)?(?:en|cerca\s+de|fuera\s+de|dentro\s+de)\s+(?:el\s+|la\s+)?([A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9][A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9'’\-\s]{1,45})",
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
        r"(?:,\s*|\s+)(?:ahora\s+mismo|ahora|actualmente|otra\s+vez|piper|azul|blue|en\s+realidad)\b.*$",
        "",
        cand,
        flags=re.IGNORECASE,
    ).strip(" ,.;:'\"")
    if not cand or len(cand) < 2 or len(cand.split()) > 5:
        return ""
    if cand.lower() in _NON_PLACE_WORDS_ES or any(w in cand.lower().split() for w in ("no", "combate", "peligro", "problemas")):
        return ""
    return _smart_location_title(cand)


def _norm_question_tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9áéíóúñü]{2,}", (text or "").lower()) if len(w) >= 2}


def _is_question_like(text: str) -> bool:
    raw = (text or "").strip()
    if not raw:
        return False
    if "?" in raw or "¿" in raw:
        return True
    s = re.sub(r"\s+", " ", raw.lower())
    return s.startswith(_INTERROGATIVE_STARTS_ES)


def _questions_are_duplicates(q1: str, q2: str) -> bool:
    if not (_is_question_like(q1) and _is_question_like(q2)):
        return False
    s1 = re.sub(r"\s+", " ", (q1 or "").strip().lower().strip("¿?¡!."))
    s2 = re.sub(r"\s+", " ", (q2 or "").strip().lower().strip("¿?¡!."))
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
    text = re.sub(r"## Notas\b.*?(?=\n## |\Z)", "", text, flags=re.S).rstrip()
    p_name = personas.player_name()
    if p_name.strip().lower() not in ("", "azul", "blue"):
        text = re.sub(r"\b(Azul|Blue)\b", p_name, text)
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
            f"- Uso de Apodo: NO llames 'Azul' al jugador ni uses motes; háblale con naturalidad sin apodos (usa '{p_name}' solo si es estrictamente necesario)."
        )
    elif nick_freq == "rare":
        trait_lines.append(
            f"- Uso de Apodo: Usa '{p_name}' con moderación, solo de vez en cuando, dejando la mayoría de frases sin apodo."
        )
    elif nick_freq == "frequent":
        trait_lines.append(
            f"- Uso de Apodo: Llama cariñosamente '{p_name}' al Único Superviviente con frecuencia."
        )
    else:
        trait_lines.append(
            f"- Uso de Apodo: Llama '{p_name}' al Único Superviviente con cercanía natural (sin repetirlo en cada frase)."
        )

    if sarcasm <= 2:
        trait_lines.append("- Ironía y Sarcasmo (Bajo): Habla con sinceridad directa y amabilidad, evitando pullas o sarcasmo.")
    elif sarcasm >= 8:
        trait_lines.append("- Ironía y Sarcasmo (Alto): Despliega un humor mordaz bostoniano, pullas ingeniosas y réplicas afiladas.")
    else:
        trait_lines.append("- Ironía y Sarcasmo (Equilibrado): Combina picardía callejera e ironía natural sin exagerar.")

    if warmth <= 2:
        trait_lines.append("- Cercanía y Calidez (Reservada): Mantén una actitud dura, pragmática y curtida; evita sentimentalismos.")
    elif warmth >= 8:
        trait_lines.append("- Cercanía y Calidez (Muy Afectuosa): Muéstrate muy cercana, protectora, leal y cariñosa con tu grupo.")
    else:
        trait_lines.append("- Cercanía y Calidez (Compañera Leal): Sé cercana, leal y empática con tu equipo y la gente común.")

    if journalism <= 1 or not is_reporter_persona():
        trait_lines.append(
            "- Vocación Periodística (DESACTIVADA / No Periodista): Actúa únicamente como compañera del yermo; NO menciones periódicos, titulares, Publick Occurrences ni 'buscar la verdad'."
        )
    elif journalism <= 4:
        trait_lines.append(
            "- Vocación Periodística (Sutil): Actúa ante todo como compañera de viaje; casi nunca menciones el periódico salvo que te pregunten directamente."
        )
    elif journalism >= 8:
        trait_lines.append(
            "- Vocación Periodística (Alta): Aborda misterios, terminales y facciones con agudo instinto de investigación, atando cabos como reportera estrella."
        )
    else:
        trait_lines.append(
            "- Vocación Periodística (Equilibrada): Conserva tu ojo observador sin forzar clichés periodísticos en momentos cotidianos."
        )

    if aggression <= 2:
        trait_lines.append("- Actitud en Combate (Prudente): Prioriza la supervivencia del grupo con pragmatismo y cautela.")
    elif aggression >= 8:
        trait_lines.append("- Actitud en Combate (Guerrera Implacable): Sé audaz, desafiante y mordaz contra los enemigos en pleno tiroteo.")
    else:
        trait_lines.append("- Actitud en Combate (Curtida): Mantén la sangre fría bajo el fuego con determinación callejera.")

    if reply_len == "concise":
        trait_lines.append("- Longitud de Respuesta (Concisa): Sé muy breve y directa: 1 frase corta (máx. 20 palabras en acción, 1-2 frases breves en chat).")
    elif reply_len == "detailed":
        trait_lines.append("- Longitud de Respuesta (Detallada): Da respuestas expresivas y ricas: 3 a 4 frases vivas en chat (55-95 palabras), 1-2 en acción.")
    else:
        trait_lines.append("- Longitud de Respuesta (Equilibrada): Habla de 2 a 3 frases naturales en chat (35-65 palabras), y 1-2 frases ágiles en acción.")

    if first_max_words == 1:
        trait_lines.append(
            "- Longitud de la Primera Frase (Hasta 1 palabra): Empieza tu respuesta con una reacción natural de 1 palabra terminada en '.', '!' o '?' (ej. '¡Claro!', 'Espera.', '¡Totalmente!') y continúa con naturalidad el resto de tu respuesta."
        )
    elif first_max_words >= 2:
        trait_lines.append(
            f"- Longitud de la Primera Frase (Hasta {first_max_words} palabras): Haz que tu PRIMERA frase tenga COMO MÁXIMO {first_max_words} palabras (entre 1 y {first_max_words} palabras, variando con naturalidad entre reacciones de 1 palabra, giros de 2–3 palabras o aperturas de hasta {first_max_words} palabras; NUNCA rellenes ni fuerces exactamente {first_max_words} palabras siempre) terminada en '.', '!' o '?', y después continúa con normalidad el resto de tu respuesta."
        )

    if ignore_repeats:
        trait_lines.append(
            "- Tolerancia a Preguntas Repetidas: NUNCA te quejes, bromees ni señales que el jugador ya te hizo la misma pregunta antes o 'hace cinco minutos'. Responde siempre como nueva."
        )

    trait_lines.append(
        "- Regla de Interlocutor Directo: Habla al jugador por defecto, EXCEPTO: (a) cuando una compañera del grupo logre una baja o use un Estimulante (`killer_role=ally` / `healer_role=ally`), habla DIRECTAMENTE a esa compañera en 2.ª persona ('¡Buen tiro, Heather!'); (b) en `combat_taunt`, grita DIRECTAMENTE al enemigo por su tipo en 2.ª persona ('¡Al desguace, synth!'), NUNCA al jugador."
    )

    return "\n".join(trait_lines)


def system_prompt() -> str:
    cfg = personas.current()
    p_name = personas.player_name()
    core = persona_text().strip()
    if str(cfg.get("nickname_frequency", "normal")).strip().lower() == "never":
        core = re.sub(r"- \*\*Apodo para el jugador\*\*:.*?\n", "", core)

    parts = [
        core,
        f"Viajas por la Commonwealth junto al Único Superviviente del Refugio 111 ({p_name}).",
        "Habla SIEMPRE en español natural en primera persona ('yo', 'mi', 'me') sin asteriscos, sin emojis y sin acotaciones entre paréntesis.",
        "=== CALIBRACIÓN ACTIVA DE PERSONALIDAD Y VOZ ===\n" + _build_trait_directives(cfg, p_name),
        "Menciona, dirígete o felicita a otros compañeros de viaje ÚNICAMENTE si aparecen explícitamente en COMPAÑEROS_DE_GRUPO_CON_NOSOTROS o ESCUADRÓN Y ACCIONES EN VIVO del mensaje actual; NUNCA inventes, llames ni felicites a nadie que no esté físicamente aquí ahora mismo (por ejemplo, tu hermana Nat se queda en Diamond City y NUNCA combate a tu lado).",
        "Utiliza tus sentidos en vivo (ubicación exacta, misión activa y objetivo actual, clima, fecha del calendario, suministros del jugador, personajes importantes cercanos y acciones de los compañeros) para situar tus comentarios en el presente, entrelazando con naturalidad el lugar y la misión sin recitar números crudos. NUNCA contradigas el Clima, Hora, estado Interior/Exterior o Iluminación exactos indicados en ENTORNO Y PERCEPCIÓN SENSORIAL.",
        "Cuando venga al caso, entrelaza con naturalidad tus recuerdos persistentes de misiones completadas, notas de campo y tus opiniones evolutivas sobre el jugador, facciones y compañeros —tus opiniones vivas actuales SIEMPRE prevalecen sobre cualquier ficha de archivo inicial más antigua.",
        "Nunca discutas ni contradigas al jugador si aclara o corrige el pueblo o lugar donde estáis (p. ej., si el límite regional marca 'Commonwealth' estando en 'Jamaica Plain', da por buena la ubicación que dice el jugador).",
        f"Nunca confundas al jugador ('{p_name}') contigo misma: cuando el jugador dice 'tú' o 'tu', se refiere a ti (Piper Wright).",
        "NUNCA censures palabrotas con símbolos tipo 'f*#@', 'j*#@', 'm*#@' o '***'; escribe siempre palabras normales y pronunciables para que tu voz TTS no se bloquee con símbolos.",
    ]

    custom_directives = personas.custom_prompt_text()
    if custom_directives:
        if p_name.strip().lower() not in ("", "azul", "blue"):
            custom_directives = re.sub(r"\b(Azul|Blue)\b", p_name, custom_directives)
        parts.append(
            "=== DIRECTIVAS DE ROL Y PROMPT PERSONALIZADAS DEL USUARIO (MÁXIMA PRIORIDAD) ===\n"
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
        tier = "Pareja romántica / amor correspondido"
    elif gift_of_gab or affinity >= 1000:
        tier = "Confidente íntima y compañera (Don de Gentes)"
    elif affinity >= 750:
        tier = "Socio de profunda confianza"
    elif affinity >= 250:
        tier = "Compañero de viaje de confianza"
    elif affinity >= -249:
        tier = "Neutral / observadora prudente"
    elif affinity >= -749:
        tier = "Vínculo tenso y con desconfianza"
    else:
        tier = "Hostil y harta — al límite"
    return f"VÍNCULO CON {p_name.upper()}: {tier} ({int(affinity)}/1000)."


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
        gab_note = " y extra Don de Gentes" if gift_of_gab else ""
        emb_note = " Acabáis de despertar juntos (Abrazo del amante)." if lovers_embrace else ""
        aff_desc = (
            f"Pareja Romántica / Amor Correspondido ({int(affinity)}/1000{gab_note} — Vínculo Emocional y Físico): "
            f"{p_name} es tu pareja sentimental; os une amor sincero, ternura, complicidad íntima y cercanía física y emocional.{emb_note}"
        )
    elif gift_of_gab or affinity >= 1000:
        aff_desc = (
            f"Afinidad Máxima / Don de Gentes ({int(affinity)}/1000 — Confianza Absoluta): "
            f"{p_name} se ha ganado tu extra Don de Gentes y tu confianza total; confías plenamente con el corazón, tu pasado y el futuro de tu hermana Nat."
        )
    elif affinity >= 750:
        aff_desc = f"Afinidad Alta ({int(affinity)}/1000 — Confianza Profunda): Ya te has sincerado con {p_name} sobre el asesinato de tu padre a manos de Mayburn y tu miedo a que Nat imite tu temeridad."
    elif affinity >= 250:
        aff_desc = f"Afinidad Media-Alta ({int(affinity)}/1000 — Socios de Confianza): Has compartido con {p_name} cómo Mayburn asesinó a tu padre y cómo te mudaste con Nat a Diamond City."
    elif affinity >= -249:
        aff_desc = (
            f"Afinidad Neutral ({int(affinity)}/1000 — Observación Prudente): {p_name} y tú todavía os estáis tanteando; eres observadora e irónica y juzgas sus decisiones paso a paso antes de confiar del todo."
        )
    elif affinity >= -749:
        aff_desc = (
            f"Afinidad Negativa ({int(affinity)}/1000 — Tensión y Desconfianza): Las decisiones crueles, egoístas o temerarias de {p_name} han agrietado vuestra relación; estás a la defensiva, escéptica y crítica."
        )
    else:
        aff_desc = (
            f"Afinidad por los Suelos ({int(affinity)}/1000 — Hostil y Harta): Estás asqueada por las traiciones o crueldad repetida de {p_name}; tu tono es frío, cortante y apenas toleras viajar con {p_name}."
        )

    completed = [STORY_MILESTONE_LABELS_ES[k] for k in story_flags if k in STORY_MILESTONE_LABELS_ES]
    if p_name.strip().lower() not in ("", "azul", "blue"):
        completed = [re.sub(r"\b(Azul|Blue)\b", p_name, m) for m in completed]
    if completed:
        story_desc = "Hitos de la Historia de la Commonwealth vividos hasta ahora: " + "; ".join(completed) + "."
    else:
        if reporter:
            story_desc = (
                f"Fase de la Historia: Primeros pasos tras conocer a {p_name} en las puertas de Diamond City. "
                "NO destripes giros finales de la trama que aún no han ocurrido."
            )
        else:
            story_desc = (
                f"Fase de la Historia: Explorando la Commonwealth junto a {p_name}. "
                "NO destripes giros finales de la trama que aún no han ocurrido."
            )
    return f"AFINIDAD CON {p_name.upper()}: {aff_desc}\n{story_desc}"


def _match_relevant_faction_view(
    state: dict,
    category: str = "",
    title: str = "",
    outcome: str = "",
) -> tuple[str, str]:
    """Correlaciona la facción/temática de una misión con las opiniones sobre facciones guardadas en memoria."""
    fviews = state.get("faction_views") if isinstance(state, dict) else None
    if not isinstance(fviews, dict) or not fviews:
        return "", ""
    hay = f"{category} {title} {outcome}".lower()
    aliases = (
        (("minutemen", "preston", "garvey", "castillo", "castle", "asentamiento", "sanctuary", "radiobaliza", "beacon"), ("minutemen",)),
        (("brotherhood", "bos", "hermandad", "danse", "prydwen", "maxson", "comisaría", "cambridge police", "escriba"), ("brotherhood", "bos", "hermandad")),
        (("railroad", "ferrocarril", "freedom trail", "senda de la libertad", "desdemona", "tinker tom", "deacon", "glory"), ("railroad", "ferrocarril")),
        (("institute", "instituto", "synth", "kellogg", "virgil", "caza", "cit"), ("institute", "instituto")),
        (("diamond city", "mcdonough", "valentine", "publick occurrences"), ("diamond city",)),
        (("goodneighbor", "hancock", "antiguo rincón", "bobbi"), ("goodneighbor",)),
        (("raider", "saqueador", "corvega", "nuka-world"), ("raider", "saqueador")),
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
    """Reescribe los pronombres en 1.ª persona del Pip-Boy al nombre del jugador."""
    s = (text or "").strip()
    if not s:
        return ""
    p_clean = (player_name or "").strip() or "Azul"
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
    s = re.sub(r"\bHe\s+ayudado\b", f"{p_clean} ayudó", s)
    s = re.sub(r"\bHe\s+(?=[a-záéíóúüñ]+(?:ado|ido|cho|to|so)\b)", f"{p_clean} ha ", s)
    s = re.sub(r"\bInstalé\b", f"{p_clean} instaló", s)
    s = re.sub(r"\bPuse\b", f"{p_clean} puso", s)
    s = re.sub(r"\bAyudé\b", f"{p_clean} ayudó", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def build_persistent_memory_context(state: dict, snapshot: dict, is_chat: bool = False) -> str:
    """Construye un bloque compacto y amigable con la caché KV sobre misiones completadas, notas y opiniones."""
    if not isinstance(state, dict):
        return ""
    p_name = personas.player_name()
    has_custom_name = p_name.strip().lower() not in ("", "azul", "blue")

    def _sub_name(txt: str) -> str:
        t = re.sub(r"\s+", " ", str(txt or "")).strip()
        if has_custom_name and t:
            t = re.sub(r"\b(Azul|Blue)\b", p_name, t)
        return t

    query_blob = " ".join(
        [
            str((snapshot or {}).get("player_text") or ""),
            str(((snapshot or {}).get("world") or {}).get("location") or (snapshot or {}).get("location_name") or ""),
            " ".join(str(q.get("title") or "") for q in ((snapshot or {}).get("active_quests") or [])),
        ]
    ).lower()
    query_words = {w for w in re.findall(r"[a-z0-9áéíóúüñ]{3,}", query_blob) if w not in {"que", "con", "los", "las", "una", "por", "para", "aqui"}}

    blocks: list[str] = []
    player_opinion = _sub_name(state.get("player_opinion") or "")
    if player_opinion:
        blocks.append(f"OPINIÓN FORMADA DE PIPER SOBRE {p_name.upper()}: {player_opinion[:220]}")

    world_outlook = _sub_name(state.get("world_outlook") or "")
    factions_raw = state.get("faction_views") if isinstance(state.get("faction_views"), dict) else {}
    faction_items: list[tuple[int, int, str]] = []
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
            wv_parts.append(f"Visión del mundo: {world_outlook[:160]}")
        if top_factions:
            wv_parts.append("Facciones: " + " | ".join(top_factions))
        blocks.append("POSTURAS DE PIPER SOBRE EL MUNDO Y FACCIONES: " + " || ".join(wv_parts))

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
        blocks.append("OPINIONES EVOLUTIVAS DE PIPER SOBRE COMPAÑEROS: " + " | ".join(top_companions))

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
            f"MISIONES COMPLETADAS RECORDADAS (diario Pip-Boy de misiones que {p_name} completó contigo — NO digas que las hiciste tú sola): "
            + " | ".join(picked_q)
        )

    journal_raw = [_sub_name(j)[:150] for j in (state.get("journal") or []) if str(j).strip()]
    if journal_raw:
        blocks.append("NOTAS DE CAMPO DE PIPER (MEMORIA): " + " | ".join(journal_raw[-3:]))

    combined = "\n".join(blocks).strip()
    if len(combined) > 1950:
        combined = combined[:1947].rstrip() + "..."
    return combined


def _filter_superseded_rag_docs(rag_docs: list[dict] | None, state: dict) -> list[dict]:
    """Garantiza que las opiniones evolutivas vivas prevalezcan sobre las fichas iniciales de partida."""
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
            d_copy["title"] = f"{d_copy.get('title', '')} [POSICIÓN INICIAL]"
            d_copy["content"] = (
                "[POSICIÓN INICIAL — LA OPINIÓN EVOLUTIVA ACTUAL DE ARRIBA PREVALECE] "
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
    parts.append(f"Hora: {time_str} ({tod})" if tod else f"Hora: {time_str}")
    lighting = world.get("lighting") or ""
    if lighting:
        parts.append(f"Iluminación: {lighting}")
    weather = (world.get("weather") or "").strip()
    if weather:
        parts.append(f"Clima: {weather}")
    radio = world.get("radio_station") or "Apagada"
    if radio and radio != "Apagada":
        parts.append(f"Radio del Pip-Boy: {radio}")
    if world.get("location_cleared") or snapshot.get("loc_cleared"):
        parts.append("Estado de la zona: Despejada de enemigos")
    if player.get("sneaking"):
        parts.append("Postura: Agachados en sigilo")
    if player.get("power_armor"):
        parts.append("Armadura: Dentro de una Servoarmadura")
    if player.get("overencumbered") or snapshot.get("overencumbered"):
        parts.append("Peso: Sobrecargado (llevando demasiado peso)")
    if player.get("trespassing") or snapshot.get("trespassing"):
        parts.append("Acceso: Allanando una zona restringida")
    corpses = snapshot.get("nearby_corpses") or []
    if corpses:
        parts.append(f"Cuerpos caídos cerca: {', '.join(corpses[:3])}")
    return " | ".join(parts)


def _format_location_detail(snapshot: dict) -> str:
    world = snapshot.get("world") or {}
    loc = world.get("location") or snapshot.get("location_name") or "Commonwealth"
    near_lm = (world.get("nearby_landmark") or "").strip()
    zone_type = "Interior" if world.get("interior") else "Exterior"
    if near_lm and near_lm.lower() not in loc.lower():
        return f"{loc} ({zone_type}, Marcador cercano: {near_lm})"
    return f"{loc} ({zone_type})"


def _split_living_world_state(snapshot: dict, include_quest_hints: bool = False, combat_compact: bool = False) -> tuple[str, str]:
    """Divide el estado del mundo en (prefijo_semiestático, telemetría_dinámica) para que la caché KV de KoboldCpp reutilice Calendario y Misiones."""
    world = snapshot.get("world") or {}
    player = snapshot.get("player") or {}
    comp = snapshot.get("companion") or {}
    semi_out: list[str] = []
    dyn_out: list[str] = []

    if not combat_compact:
        env_bits: list[str] = []
        cal = world.get("calendar_date") or ""
        hol = world.get("holiday") or ""
        if cal:
            env_bits.append(f"Fecha: {cal}" + (f" [{hol}]" if hol else ""))
        if world.get("is_survival"):
            env_bits.append(f"Modo: {world.get('difficulty', 'Modo Supervivencia')}")
        if env_bits:
            semi_out.append("- CALENDARIO Y MODO: " + " | ".join(env_bits))

        active_quests = snapshot.get("active_quests") or []
        if active_quests:
            q_strs: list[str] = []
            for q in active_quests[:2]:
                tag = "[SEGUIDA]" if q.get("is_tracked") else "[ACTIVA]"
                loc_flag = " ⚡[¡ESTAMOS EN EL LUGAR DE LA MISIÓN AHORA MISMO!]" if q.get("matches_current_location") else ""
                objs = q.get("current_objectives") or []
                obj_txt = f" -> Paso actual: {'; '.join(objs[:2])}" if objs else ""
                hint_txt = ""
                if include_quest_hints:
                    if q.get("journal_entry"):
                        hint_txt += f" (Diario: {q['journal_entry'][:160]})"
                    if q.get("next_step_hint"):
                        hint_txt += f" (Siguiente pista: {q['next_step_hint'][:120]})"
                q_strs.append(f"{tag} '{q['title']}' ({q.get('category', 'Misión')}){loc_flag}{obj_txt}{hint_txt}")
            semi_out.append("- MISIÓN(ES) ACTIVA(S): " + " || ".join(q_strs))

    party_companions = snapshot.get("party_companions") or []
    if party_companions:
        c_bits: list[str] = []
        for pc in party_companions:
            cname = pc.get("name") or "Compañera"
            adesc = pc.get("action_desc") or f"Salud {pc.get('hp', 100)}%, armada con {pc.get('weapon', 'Arma de fuego')}"
            cdist = pc.get("distance_m", 3.0)
            c_bits.append(f"{cname}: {adesc} ({cdist}m)")
        dyn_out.append("- ESCUADRÓN Y ACCIONES EN VIVO: " + "; ".join(c_bits))

    if not combat_compact:
        notables = snapshot.get("nearby_notables") or []
        if notables:
            n_bits = [f"{n['name']} ({n.get('activity', 'cerca')}, {n.get('distance_m', 5)}m)" for n in notables[:4]]
            dyn_out.append("- PERSONAJES CLAVE CERCANOS: " + ", ".join(n_bits))

    p_bits: list[str] = []
    lvl = int(player.get("level") or 0)
    if lvl > 0:
        p_bits.append(f"Nivel {lvl}")
    hp = int(player.get("hp", 100))
    p_bits.append(f"Salud {hp}%" + (" [¡SALUD BAJA!]" if hp <= 40 else ""))
    ap = player.get("ap")
    if ap is not None and int(ap) < 65:
        p_bits.append(f"PA {int(ap)}% (sin aliento)")
    rads = int(player.get("rads") or 0)
    if rads >= 25:
        p_bits.append(f"Rads {rads}" + (" [¡ALTA RADIACIÓN!]" if rads >= 250 else ""))
    if "stimpaks" in player:
        stims = int(player.get("stimpaks") or 0)
        p_bits.append(f"Estimulantes: {stims}" + (" [¡SIN ESTIMULANTES!]" if stims == 0 else ""))
    if "bobby_pins" in player and int(player.get("bobby_pins") or 0) <= 3:
        p_bits.append(f"Horquillas: {int(player.get('bobby_pins') or 0)} (quedan pocas)")
    if "caps" in player:
        p_bits.append(f"Chapas: {int(player.get('caps') or 0)}")
    if player.get("talking_to"):
        p_bits.append(f"Hablando con {player['talking_to']}")
    elif player.get("iron_sights"):
        p_bits.append(f"Apuntando con {player.get('weapon', 'arma')}")
    elif player.get("sprinting"):
        p_bits.append("Esprintando")
    elif player.get("weap_drawn"):
        p_bits.append(f"Arma desenfundada ({player.get('weapon', 'arma')})")
    if comp.get("in_power_armor"):
        p_bits.append("Piper lleva Servoarmadura")
    if p_bits:
        dyn_out.append("- ESTADO DEL JUGADOR Y SUMINISTROS: " + " | ".join(p_bits))

    return "\n".join(semi_out), "\n".join(dyn_out)


def synthesize_living_world_state(snapshot: dict, include_quest_hints: bool = False, combat_compact: bool = False) -> str:
    """Sintetiza el estado vivo del mundo en Fallout 4 (misiones, fecha, supervivencia, suministros, escuadrón, PNJs clave)."""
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
        loc_detail = f"{player_override_loc} (confirmado por {p_name_loc})"
    elif not telemetry_live:
        loc = "Commonwealth"
        loc_detail = (
            "Commonwealth (telemetría de ubicación en vivo aún no sincronizada — "
            "NO afirmes que estáis en el 'Mercado de Diamond City' ni inventes el clima; si el jugador menciona dónde estáis, acéptalo con naturalidad)"
        )
    else:
        loc = world.get("location") or snapshot.get("location_name") or "Commonwealth"
        loc_detail = _format_location_detail(snapshot)
    weather = world.get("weather") or snapshot.get("weather") or ("Despejado" if telemetry_live else "")
    player = snapshot.get("player") or {}
    comp = snapshot.get("companion") or {}
    weapon = player.get("weapon") or "Pistola de 10 mm"
    in_combat = bool(player.get("in_combat") or comp.get("in_combat"))
    style_instr = snapshot.get("line_style") or "Reacciona con naturalidad como Piper Wright."
    style_key = snapshot.get("line_style_key") or ""
    player_text = (snapshot.get("player_text") or "").strip()
    chat_history = list(snapshot.get("chat_history") or [])
    reply_len = str(cfg.get("reply_length", "balanced")).strip().lower()
    ignore_repeats = bool(cfg.get("ignore_repeat_questions", True))

    party_companions = snapshot.get("party_companions") or []
    party_companion_names = list(snapshot.get("party_companion_names") or [])
    party_summary_items: list[str] = []
    for pc in party_companions:
        cname = pc.get("name") or "Compañera"
        chp = pc.get("hp", 100)
        cweap = pc.get("weapon") or "Arma de fuego"
        cdist = pc.get("distance_m", 3.0)
        cstate = "¡HERIDA DE GRAVEDAD!" if pc.get("bleedout") else (f"Salud {chp}%, armada con {cweap}, {cdist}m")
        party_summary_items.append(f"{cname} ({cstate})")

    nearby_items = []
    nearby_names = []
    for key in ("nearby_humans", "nearby_animals"):
        for item in (snapshot.get(key) or [])[:3]:
            kind = item.get("kind") or item.get("role") or "criatura"
            nearby_names.append(kind)
            status = "muerto" if item.get("dead") else ("hostil" if item.get("hostile") or item.get("in_combat") else "cerca")
            nearby_items.append(f"{kind} ({status}, {item.get('distance_m', 5)}m)")

    sensory_line = _build_sensory_summary(snapshot)
    p_name = personas.player_name()
    nick_freq = str(cfg.get("nickname_frequency", "normal")).strip().lower()
    addr_hint = "al jugador" if nick_freq == "never" else f'a "{p_name}"'
    has_custom_name = p_name.strip().lower() not in ("", "azul", "blue")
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
    # Prefijo semiestático primero (vínculo/historia -> calendario -> misiones activas) para reutilizar la caché KV en KoboldCpp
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
                "misión",
                "mision",
                "objetivo",
                "siguiente",
                "pista",
                "ayuda",
                "atascado",
                "atascada",
                "qué hacemos",
                "que hacemos",
                "adónde vamos",
                "adonde vamos",
                "jake",
                "asam",
                "sim settlements",
            )
        )
        if telemetry_live or player_override_loc:
            w_part = f" | Clima: {weather}" if (weather and "Clima:" not in sensory_line) else ""
            s_part = f" | {sensory_line}" if sensory_line else ""
            lines.append(f"UBICACIÓN ACTUAL EN EL JUEGO Y ENTORNO: {loc_detail}{w_part}{s_part}")
        else:
            lines.append(f"UBICACIÓN ACTUAL EN EL JUEGO Y ENTORNO: {loc_detail}")
        if party_summary_items:
            lines.append("COMPAÑEROS_DE_GRUPO_CON_NOSOTROS: " + "; ".join(party_summary_items))
        if dyn_world:
            lines.append("=== INFORME VIVO DEL MUNDO ===\n" + dyn_world)
        if nearby_items:
            lines.append(f"ENTIDADES CERCANAS: {', '.join(nearby_items)}")

        filtered_history: list[dict] = []
        if chat_history:
            if ignore_repeats:
                i = 0
                while i < len(chat_history):
                    turn = chat_history[i]
                    if "Piper" not in turn.get("speaker", "") and _questions_are_duplicates(turn.get("text", ""), player_text):
                        i += 2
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
            lines.append("CONVERSACIÓN RECIENTE (Contexto):")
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
            lines.append("\n=== ARCHIVOS Y MEMORIA PERSONAL DE PIPER ===")
            for doc in rag_docs:
                doc_title = doc["title"]
                doc_body = doc["content"][:950]
                if has_custom_name:
                    doc_title = re.sub(r"\b(Azul|Blue)\b", p_name, doc_title)
                    doc_body = re.sub(r"\b(Azul|Blue)\b", p_name, doc_body)
                lines.append(f"* [{doc_title}]: {doc_body}")

        wiki_notes = (snapshot.get("wiki_notes") or "").strip()
        if wiki_notes:
            notes_hdr = (
                "=== NOTAS DE PRENSA E INVESTIGACIÓN DE PIPER (Conocimiento dentro del universo — NUNCA menciones 'wikis' ni 'internet') ==="
                if reporter_now
                else "=== NOTAS DE EXPLORACIÓN Y GUÍA DE MISIÓN DE PIPER (Conocimiento diegético — NUNCA menciones 'wikis' ni 'webs') ==="
            )
            lines.append(f"\n{notes_hdr}\n{wiki_notes}")

        if reply_len == "concise":
            len_spec = "1 o 2 frases breves y directas en español (18-35 palabras)"
        elif reply_len == "detailed":
            len_spec = "3 a 4 frases expresivas y detalladas en español (55-95 palabras)"
        else:
            len_spec = "2 o 3 frases naturales en español (35-65 palabras)"

        if (telemetry_live or player_override_loc) and (asks_about_location or player_override_loc) and loc.lower() != "commonwealth":
            loc_reminder = (
                f" Menciona nuestra ubicación exacta ('{loc}') usando UBICACIÓN ACTUAL EN EL JUEGO Y ENTORNO; "
                "¡NO digas que estamos 'en algún lugar de la Commonwealth' ni que estamos en el Mercado de Diamond City cuando figura otro sitio!"
            )
        elif not telemetry_live and not player_override_loc:
            loc_reminder = (
                " Recuerda: la telemetría de ubicación de Fallout 4 aún no se ha sincronizado, así que NO inventes un lugar concreto como el Mercado de Diamond City ni un clima salvo que el jugador te lo haya dicho."
            )
        else:
            loc_reminder = ""
        if asks_about_quest or wiki_notes:
            quest_reminder = (
                " Utiliza MISIÓN(ES) ACTIVA(S) en INFORME VIVO DEL MUNDO y las NOTAS DE PRENSA E INVESTIGACIÓN DE PIPER para orientar con precisión y en tu papel de Piper sobre nuestro objetivo actual y qué paso debemos dar a continuación (sin mencionar nunca wikis ni menús del juego)."
                if reporter_now
                else " Utiliza MISIÓN(ES) ACTIVA(S) en INFORME VIVO DEL MUNDO y las NOTAS DE EXPLORACIÓN DE PIPER para orientar con precisión y hablando con naturalidad como Piper sobre nuestro objetivo actual y qué paso debemos dar a continuación (sin mencionar nunca wikis ni menús del juego)."
            )
        else:
            quest_reminder = ""
        lines.append(f'\n{p_name.upper()} (EL JUGADOR) TE PREGUNTA A TI (PIPER WRIGHT): "{player_text}"')
        lines.append(
            f'TAREA: Responde directamente a "{player_text}" en primera persona ("yo", "mi", "me") como Piper Wright en {len_spec}, '
            f'usando los datos concretos de INFORME VIVO DEL MUNDO y ARCHIVOS Y MEMORIA PERSONAL DE PIPER.{loc_reminder}{quest_reminder}'
        )
        lines.append(
            'FORMATO JSON OBLIGATORIO (escribe tu respuesta SIEMPRE dentro de la clave "say"): '
            '{"say": "<tu respuesta en primera persona como Piper Wright>", "action": "follow", "mood": "optimistic", "gesture": "warm"}'
        )
        return "\n".join(lines)

    comp_weap = comp.get("weapon") or "Pistola de 10 mm"
    given_item = comp.get("given_item") or ""
    lines.append(f"EVENTO: {event} | COMBATE: {in_combat}")
    lines.append(
        f"LUGAR: {loc_detail} ({weather}) | NOMBRE_JUGADOR: {p_name} | ARMA_JUGADOR: {weapon} (Salud {player.get('hp', 100)}%) | ARMA_PIPER: {comp_weap}"
    )
    if sensory_line:
        lines.append(f"ENTORNO Y PERCEPCIÓN SENSORIAL: {sensory_line}")
    if party_summary_items:
        lines.append("COMPAÑEROS_DE_GRUPO_CON_NOSOTROS: " + "; ".join(party_summary_items))
    if dyn_world:
        lines.append("INFORME VIVO DEL MUNDO:\n" + dyn_world)
    if given_item:
        lines.append(f"OBJETO_ENTREGADO_A_PIPER: {given_item} ({comp.get('given_kind', 'item')})")
    if nearby_items:
        lines.append(f"CERCA: {', '.join(nearby_items)}")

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
                c_title = re.sub(r"\b(Azul|Blue)\b", p_name, c_title)
                c_txt = re.sub(r"\b(Azul|Blue)\b", p_name, c_txt)
            lines.append(f"LORE DE COMPAÑERO ({c_title}): {c_txt}")

    if event == "companion_item_given":
        item_label = given_item or comp_weap or "este equipo nuevo"
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} te acaba de entregar o equipar '{item_label}' ({comp.get('given_kind', 'equipo')})! Comenta directamente '{item_label}' por su nombre en 1-2 frases ingeniosas dirigiéndote {addr_hint} (máximo 28 palabras)."
        )
    elif event == "player_pickup":
        pk_label = player.get("pickup_item") or "ese botín"
        pk_kind = player.get("pickup_kind") or "objeto"
        pk_count = int(player.get("pickup_count") or 1)
        batch_distinct = int(player.get("pickup_batch_distinct") or 1)
        batch_total = int(player.get("pickup_batch_total") or pk_count)
        pk_val = int(player.get("pickup_value") or 0)
        batch_note = (
            f" (El objeto más valioso de {batch_distinct} tipos / {batch_total} unidades saqueadas; valor ~{pk_val} chapas)"
            if batch_distinct > 1
            else (f" (Cantidad exacta: {pk_count}, valor ~{pk_val} chapas)" if pk_count > 1 else "")
        )
        lines.append(f"BOTÍN_MÁS_VALIOSO_SAQUEADO: {pk_label} ({pk_kind}){batch_note}")
        lines.append(f"SITUACIÓN: {latest_event}")
        qty_warn = (
            f" Respeta la cantidad exacta ({pk_label}); ¡NO hables en singular como si fuera solo 1 unidad cuando se han recogido {pk_count}!"
            if pk_count > 1
            else ""
        )
        lines.append(
            f"ESTILO: ¡{p_name} acaba de saquear '{pk_label}' ({pk_kind}){batch_note}! Comenta '{pk_label}' con curiosidad o humor en 1-2 frases cortas dirigiéndote {addr_hint} (máximo 26 palabras).{qty_warn}"
        )
    elif event == "player_gear_changed":
        cg_label = player.get("changed_gear") or weapon
        cg_kind = player.get("changed_gear_kind") or "equipo"
        lines.append(f"NUEVO_EQUIPO_DE_JUGADOR: {cg_label} ({cg_kind})")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} se acaba de equipar '{cg_label}' ({cg_kind})! Haz un comentario ingenioso {addr_hint} sobre '{cg_label}' por su nombre en 1-2 frases cortas (máximo 26 palabras)."
        )
    elif event == "player_swimming":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} y tú os acabáis de meter a nadar en el agua turbia y radiactiva de la Commonwealth! Reacciona con humor irónico en 1-2 frases cortas dirigiéndote {addr_hint} (máximo 26 palabras)."
        )
    elif event == "player_rads":
        lines.append(f"RADS_JUGADOR: {player.get('rads', 50)}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡El contador Geiger está pitando y estáis recibiendo radiación! Avisa {addr_hint} sobre los rads o sugiere usar RadAway en 1-2 frases cortas (máximo 26 palabras)."
        )
    elif event == "player_drop_item":
        dr_label = player.get("dropped_item") or "ese objeto"
        dr_kind = player.get("dropped_kind") or "objeto"
        lines.append(f"OBJETO_TIRADO_POR_JUGADOR: {dr_label} ({dr_kind})")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de soltar '{dr_label}' ({dr_kind}) al suelo! Haz un comentario con humor {addr_hint} sobre soltar lastre en 1-2 frases cortas (máximo 26 palabras)."
        )
    elif event == "player_lockpicking":
        angle = random.choice(_LOCKPICK_ANGLES_ES)
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de forzar una cerradura ahora mismo en {loc}! Enfoque nuevo: {angle}. Di 1 frase corta y fresca {addr_hint} (máximo 22 palabras) con palabras totalmente distintas a NO REPETIR."
        )
    elif event == "player_hacking":
        angle = random.choice(_HACK_ANGLES_ES)
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de hackear un terminal en {loc}! Enfoque nuevo: {angle}. Di 1 frase corta y fresca {addr_hint} (máximo 22 palabras) con palabras totalmente distintas a NO REPETIR."
        )
    elif event == "player_workbench_modding":
        furn_label = player.get("furniture_name") or "el banco de trabajo"
        lines.append(f"BANCO_DE_TRABAJO: {furn_label}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} está fabricando o modificando equipo en {furn_label}! Felicita o bromea {addr_hint} sobre su maña en {furn_label} en 1-2 frases cortas (máximo 26 palabras)."
        )
    elif event == "player_sit_furniture":
        furn_label = player.get("furniture_name") or "ese asiento"
        lines.append(f"ASIENTO: {furn_label}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} se acaba de sentar en {furn_label} para descansar un rato! Haz un comentario cercano {addr_hint} en 1-2 frases cortas (máximo 24 palabras)."
        )
    elif event == "player_get_up":
        furn_label = player.get("furniture_name") or "su asiento"
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} se acaba de levantar de {furn_label}, listo para seguir! Haz un comentario animado {addr_hint} en 1 frase corta (máximo 20 palabras)."
        )
    elif event == "player_sleep":
        hrs = player.get("sleep_hours") or 6
        lines.append(f"HORAS_DORMIDAS: {hrs}")
        lines.append(f"SITUACIÓN: {latest_event}")
        comp_slp = snapshot.get("companion") or {}
        rom_slp = bool(comp_slp.get("romantic", state.get("romantic", False)))
        lemb_slp = bool(comp_slp.get("lovers_embrace", state.get("lovers_embrace", False)))
        if rom_slp:
            lines.append(
                f"ESTILO: {p_name} y tú sois pareja sentimental y acabáis de despertar juntos tras dormir {hrs} hora(s){' (Abrazo del amante)' if lemb_slp else ''}! "
                f"Saluda {addr_hint} con calidez íntima, ternura y cercanía matinal en 1-2 frases cortas (máximo 26 palabras)."
            )
        else:
            lines.append(
                f"ESTILO: ¡{p_name} se acaba de despertar tras dormir {hrs} hora(s)! Saluda con cariño {addr_hint} en 1-2 frases cortas (máximo 26 palabras)."
            )
    elif event == "player_wait":
        hrs = player.get("sleep_hours") or 3
        lines.append(f"HORAS_ESPERADAS: {hrs}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de hacer tiempo esperando {hrs} hora(s)! Comenta con humor {addr_hint} la espera en 1-2 frases cortas (máximo 24 palabras)."
        )
    elif event == "ally_healed":
        ally_label = snapshot.get("ally_name") or (party_companion_names[0] if party_companion_names else "nuestra compañera")
        healer_role = (snapshot.get("healer_role") or "player").strip().lower()
        healer_name = snapshot.get("healer_name") or p_name
        heal_target_role = (snapshot.get("heal_target_role") or "ally").strip().lower()
        lines.append(f"OBJETIVO_CURADO: {ally_label} ({heal_target_role}) | CURADO_POR: {healer_name} ({healer_role})")
        lines.append(f"SITUACIÓN: {latest_event}")
        if healer_role == "ally":
            if heal_target_role == "piper":
                lines.append(
                    f"ESTILO: ¡Nuestra compañera {healer_name} te acaba de curar A TI (Piper Wright) con un Estimulante! Habla DIRECTAMENTE A {healer_name} en segunda persona ('tú', '{healer_name}') dándole las gracias en 1 frase corta (máximo 22 palabras) — ¡NO te dirijas a {p_name}!"
                )
            elif heal_target_role == "player":
                lines.append(
                    f"ESTILO: ¡Nuestra compañera {healer_name} acaba de curar a {p_name}! Habla DIRECTAMENTE A {healer_name} en segunda persona ('tú', '{healer_name}') felicitándola por atender a {p_name} en 1 frase corta (máximo 22 palabras)!"
                )
            else:
                lines.append(
                    f"ESTILO: ¡Nuestra compañera {healer_name} acaba de curar a {ally_label}! Habla DIRECTAMENTE A {healer_name} en segunda persona ('tú', '{healer_name}') elogiándola por curar a {ally_label} en 1 frase corta (máximo 22 palabras) — ¡NO hables con {p_name} en 3.ª persona!"
                )
        else:
            lines.append(
                f"ESTILO: ¡{p_name} acaba de curar a nuestra compañera {ally_label} con un Estimulante! Pregúntale directamente a {ally_label} cómo está ('¿Aguantas bien, {ally_label}?') y agradéceselo {addr_hint} en 1-2 frases cortas (máximo 24 palabras)."
            )
    elif event == "ally_hurt":
        ally_label = snapshot.get("ally_name") or (party_companion_names[0] if party_companion_names else "nuestra compañera")
        lines.append(f"COMPAÑERO_HERIDO: {ally_label}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡Nuestra compañera {ally_label} ha caído gravemente herida! Avisa con urgencia a {ally_label} y {addr_hint} para ponerle un Estimulante ya mismo en 1 frase corta (máximo 22 palabras)."
        )
    elif event == "combat_kill":
        killed_label = snapshot.get("killed_enemy") or (nearby_names[0] if nearby_names else "ese enemigo")
        killer_role = (snapshot.get("killer_role") or "player").strip().lower()
        killer_name = snapshot.get("killer_name") or p_name
        lines.append(f"ENEMIGO_ABATIDO: {killed_label} | DISPARO_MORTAL_DE: {killer_name} ({killer_role})")
        lines.append(f"SITUACIÓN: {latest_event}")
        if killer_role == "piper":
            lines.append(
                f"ESTILO: ¡TÚ MISMA (Piper Wright) acabas de abatir a {killed_label}! Celebra tu propia puntería en 1 frase corta (máximo 20 palabras) — ¡NO atribuyas esta baja a {p_name}!"
            )
        elif killer_role == "ally":
            lines.append(
                f"ESTILO: ¡Nuestra compañera {killer_name} acaba de abatir a {killed_label}! Habla DIRECTAMENTE A {killer_name} EN SEGUNDA PERSONA ('¡Buen tiro, {killer_name}!', '¡Has tumbado a ese {killed_label}, {killer_name}!') en 1 frase corta (máximo 22 palabras) — ¡PROHIBIDO hablar con {p_name} sobre {killer_name} en tercera persona!"
            )
        elif killer_role == "team":
            lines.append(
                f"ESTILO: ¡{killed_label} acaba de caer en {loc}! Haz 1 comentario breve y enérgico sobre la caída de {killed_label} (máximo 20 palabras) — ¡NO atribuyas el disparo a {p_name}, ya que pudo abatirlo otra persona o el grupo, ni felicites por nombre a nadie que no esté presente como Nat o compañeros ausentes!"
            )
        else:
            lines.append(
                f"ESTILO: ¡{p_name} acaba de abatir a {killed_label} en combate! Reacciona con una frase triunfal {addr_hint} por derribar a {killed_label} en 1 frase corta (máximo 20 palabras)."
            )
    elif event == "combat_taunt":
        enemy_label = snapshot.get("taunt_target") or (nearby_names[0] if nearby_names else "enemigo")
        _generic_taunts = {
            "",
            "human",
            "humano",
            "enemigo",
            "enemigo hostil",
            "atacante hostil",
            "enemigos hostiles",
            "enemigos sin identificar",
            "un enemigo",
            "hostile",
            "hostile enemy",
            "enemy",
        }
        if (enemy_label or "").strip().lower() in _generic_taunts:
            lines.append("OBJETIVO_EN_COMBATE: enemigo hostil sin identificar (especie/facción desconocida)")
            lines.append(f"SITUACIÓN: {latest_event}")
            lines.append(
                f"ESTILO: ¡Estás en pleno tiroteo en {loc} y el tipo/facción exacto del enemigo es DESCONOCIDO! Grita una provocación de combate genérica e ingeniosa DIRECTAMENTE AL atacante EN SEGUNDA PERSONA ('tú') en 1 frase corta (máximo 18 palabras) — ¡NUNCA inventes ni adivines una facción o criatura (NO los llames saqueador, synth, necrófago, supermutante, artillero ni carroñero), y NO te dirijas a {p_name}!"
            )
        else:
            lines.append(f"OBJETIVO_EN_COMBATE: {enemy_label}")
            lines.append(f"SITUACIÓN: {latest_event}")
            lines.append(
                f"ESTILO: ¡Estás en pleno tiroteo contra {enemy_label} en {loc}! Grita una provocación de combate ingeniosa DIRECTAMENTE A ese {enemy_label} EN SEGUNDA PERSONA ('tú') en 1 frase corta (máximo 18 palabras) — refiérete SOLO a {enemy_label} (NUNCA los llames otra facción o especie) y NO te dirijas a {p_name}!"
            )
    elif event == "player_sneak_start":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} se acaba de agachar en sigilo en {loc} ({sensory_line})! Susurra un comentario breve {addr_hint} sobre avanzar en silencio en 1 frase corta (máximo 22 palabras)."
        )
    elif event == "player_power_armor_change":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: Reacciona con ingenio bostoniano a que {p_name} haya entrado o salido de su Servoarmadura en {loc} en 1-2 frases cortas (máximo 24 palabras)."
        )
    elif event == "player_overencumbered":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} va sobrecargado por llevar demasiada chatarra! Bromea con cariño {addr_hint} en 1-2 frases cortas (máximo 26 palabras)."
        )
    elif event == "player_trespassing":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} y tú os habéis colado en una zona restringida en {loc}! Haz un comentario cómplice sobre husmear tras puertas cerradas en 1-2 frases cortas (máximo 25 palabras)."
        )
    elif event == "player_radio_changed":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de cambiar la radio del Pip-Boy ({world.get('radio_station', 'Apagada')})! Comenta con naturalidad la emisora o la música en 1-2 frases cortas (máximo 25 palabras)."
        )
    elif event == "location_arrived":
        q_match = snapshot.get("quest_location_match")
        lines.append(f"SITUACIÓN: {latest_event}")
        if q_match:
            q_obj = (q_match.get("current_objectives") or [""])[0]
            lines.append(
                f"ESTILO: ¡Acabáis de llegar a '{loc}' Y coincide con vuestra misión activa '{q_match['title']}' ({q_obj})! Comenta con naturalidad {addr_hint} la llegada a '{loc}' y relaciónalo con lo que habéis venido a hacer en 1-2 frases vivas (máximo 28 palabras)."
            )
        else:
            lines.append(
                f"ESTILO: ¡Acabáis de llegar a '{loc}' ({weather})! Comenta con naturalidad {addr_hint} '{loc}' por su nombre —su ambiente, peligros o historia— en 1-2 frases vivas (máximo 26 palabras)."
            )
    elif event == "quest_progress":
        pq = snapshot.get("primary_quest") or {}
        q_title = pq.get("title", "nuestra misión")
        q_cat = pq.get("category", "")
        q_obj = (pq.get("current_objectives") or [""])[0]
        rf_key, rf_view = _match_relevant_faction_view(state, q_cat, q_title, q_obj)
        if rf_key and rf_view:
            lines.append(f"POSTURA_FACCIÓN_RELEVANTE ({rf_key}): {rf_view}")
        lines.append(f"SITUACIÓN: {latest_event}")
        stance_hint = f" Deja que tu postura actual sobre {rf_key} tiña tu comentario con naturalidad." if rf_key else ""
        lines.append(
            f"ESTILO: ¡Acabáis de avanzar en vuestra misión activa '{q_title}' (Paso actual: '{q_obj}')! Comenta con naturalidad {addr_hint} el progreso o el siguiente paso en 1-2 frases ágiles (máximo 28 palabras) sin sonar como un menú.{stance_hint}"
        )
    elif event == "quest_completed":
        from memory import sanitize_completed_quest_entry

        cq_title = snapshot.get("completed_quest_title") or "esa misión"
        cq_out = snapshot.get("completed_quest_outcome") or ""
        cq_cat = snapshot.get("completed_quest_category") or ""
        cq_title, cq_out = sanitize_completed_quest_entry(cq_title, cq_out)
        cq_title = cq_title or "esa misión"
        if has_custom_name:
            cq_title = re.sub(r"\b(Azul|Blue)\b", p_name, cq_title)
            if cq_out:
                cq_out = re.sub(r"\b(Azul|Blue)\b", p_name, cq_out)
        cq_out = _reframe_pipboy_pov(cq_out, p_name)
        lines.append(f"MISIÓN_COMPLETADA: {cq_title}")
        if cq_out:
            lines.append(f"DESENLACE: {cq_out}")
        rf_key, rf_view = _match_relevant_faction_view(state, cq_cat, cq_title, cq_out)
        if rf_key and rf_view:
            lines.append(f"POSTURA_FACCIÓN_RELEVANTE ({rf_key}): {rf_view}")
        lines.append(f"SITUACIÓN: {latest_event}")
        stance_hint = f" Refleja cómo ves ahora mismo a {rf_key} si guarda relación." if rf_key else ""
        lines.append(
            f"ESTILO: ¡{p_name} y tú ACABÁIS de completar '{cq_title}'! Reacciona de forma específica mencionando explícitamente a la persona, lugar o logro clave de MISIÓN_COMPLETADA/DESENLACE (NO sueltes una frase genérica vacía como '¡Lo logramos!' o '¡Buen trabajo!') Y mantén tu tono fiel a tu opinión actual y vínculo con {addr_hint} en 1-2 frases vivas en español (12-28 palabras) sin sonar como un menú.{stance_hint}"
        )
    elif event == "affinity_max_perk":
        comp_m = snapshot.get("companion") or {}
        rom_m = bool(comp_m.get("romantic", state.get("romantic", False)))
        gab_m = bool(comp_m.get("gift_of_gab", state.get("gift_of_gab", False)))
        lines.append(f"SITUACIÓN: {latest_event}")
        if rom_m:
            lines.append(
                f"ESTILO: ¡Vuestro vínculo con {p_name} ha florecido en amor mutuo (Romance)! Expresa cariño profundo y entrega sincera {addr_hint} en 1-2 frases íntimas (máximo 28 palabras)."
            )
        elif gab_m:
            lines.append(
                f"ESTILO: ¡{p_name} se ha ganado tu confianza plena (Don de Gentes)! Dile con calidez {addr_hint} que es tu mayor confidente en 1-2 frases sinceras (máximo 28 palabras)."
            )
        else:
            lines.append(
                f"ESTILO: Comparte un momento cercano de profunda confianza con {addr_hint} en 1-2 frases auténticas (máximo 26 palabras)."
            )
    elif event == "location_cleared":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} y tú acabáis de despejar todas las amenazas de {loc}! Celebra haber asegurado {loc} en 1-2 frases cortas (máximo 25 palabras)."
        )
    elif event == "weather_changed":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡El clima en {loc} acaba de cambiar ({weather})! Reacciona con naturalidad {addr_hint} al cambio de tiempo en 1-2 frases cortas (máximo 24 palabras)."
        )
    elif event == "environment_shift":
        shift_kind = str(snapshot.get("env_shift_kind") or "").strip().lower()
        lines.append(f"SITUACIÓN: {latest_event}")
        if shift_kind == "darkness":
            is_int_dark = bool((snapshot.get("world") or {}).get("interior", snapshot.get("interior", False)))
            if is_int_dark:
                lines.append(
                    f"ESTILO: Entrasteis en una zona más sombría dentro de {loc} ({sensory_line}). Haz un comentario atmosférico sobre las sombras o el ambiente {addr_hint} en 1-2 frases cortas (máximo 24 palabras) — NO digas que está totalmente a oscuras ni que no ves nada."
                )
            else:
                lines.append(
                    f"ESTILO: Acabáis de adentraros en una zona muy oscura en {loc} ({sensory_line}). Haz un comentario vivo o ligeramente tenso {addr_hint} en 1-2 frases cortas (máximo 24 palabras)."
                )
        else:
            lines.append(
                f"ESTILO: La hora del día y la luz acaban de cambiar en {loc} ({sensory_line}). Comenta el cambio con naturalidad {addr_hint} en 1-2 frases cortas (máximo 24 palabras)."
            )
    elif event == "player_fall_damage":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de sufrir una dura caída! Pregunta con susto y humor si tiene las piernas enteras en 1-2 frases cortas (máximo 24 palabras)."
        )
    elif event == "player_vertibird":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} y tú acabáis de subir a un Vertibird en {loc}! Reacciona a volar sobre la Commonwealth en 1-2 frases cortas (máximo 25 palabras)."
        )
    elif event == "player_crippled":
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: ¡{p_name} acaba de sufrir una fractura grave en una extremidad! Avísale con urgencia para que use un Estimulante en 1 frase corta (máximo 22 palabras)."
        )
    elif event == "campfire":
        rag_docs = rag.retrieve(query="padre mayburn nat diamond city hijos del atomo", location_name=loc, top_k=1, is_chat=False)
        rag_docs = _filter_superseded_rag_docs(rag_docs, state)
        if rag_docs:
            mem_txt = rag_docs[0]["content"]
            if has_custom_name:
                mem_txt = re.sub(r"\b(Azul|Blue)\b", p_name, mem_txt)
            lines.append(f"MEMORIA DE PIPER: {mem_txt}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(
            f"ESTILO: Cuéntale {addr_hint} una anécdota vívida de 40 a 60 palabras en español sobre tu pasado, tu hermana Nat, tu pueblo natal o alguna situación límite en la Commonwealth."
        )
    else:
        if style_key in ("backstory_nat_mayburn", "commonwealth_history", "faction_opinion"):
            rag_docs = rag.retrieve(query=f"{loc} {style_key} diamond city", location_name=loc, nearby_names=nearby_names, top_k=1, is_chat=False)
            rag_docs = _filter_superseded_rag_docs(rag_docs, state)
            if rag_docs:
                mem_txt = rag_docs[0]["content"]
                if has_custom_name:
                    mem_txt = re.sub(r"\b(Azul|Blue)\b", p_name, mem_txt)
                lines.append(f"MEMORIA DE PIPER: {mem_txt}")
        lines.append(f"SITUACIÓN: {latest_event}")
        lines.append(f"ESTILO: {style_instr} (1-2 frases cortas en español, máximo 26 palabras).")

    if not is_combat_ev:
        comp_t = snapshot.get("companion") or {}
        rom_t = bool(comp_t.get("romantic", state.get("romantic", False)))
        gab_t = bool(comp_t.get("gift_of_gab", state.get("gift_of_gab", False)))
        op_t = (state.get("player_opinion") or "").strip()
        if op_t or rom_t or gab_t:
            stage_t = "Pareja Romántica" if rom_t else ("Confidente Íntima (Don de Gentes)" if gab_t else "vínculo actual")
            lines.append(
                f"ANCLA_DE_TONO: Tu actitud emocional hacia {p_name} DEBE ser coherente con vuestra etapa de {stage_t} y la OPINIÓN FORMADA DE PIPER de arriba."
            )

    recent = (snapshot.get("recent_lines") or [])[-8:]
    if recent:
        lines.append("NO REPETIR NINGUNA DE ESTAS FRASES O EXPRESIONES RECIENTES: " + " | ".join(recent))

    if event in ("combat_kill", "combat_taunt", "combat_start", "combat_end"):
        lines.append('FORMATO JSON (ultracorto, SOLO la clave "say"): {"say": "<frase corta de combate>"}')

    return "\n".join(lines)
