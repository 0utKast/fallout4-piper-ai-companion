# Fallout 4 & VR — Piper Wright (*Publick Occurrences*): All Local Generative AI & Voice Companion Expansion

### Expansión de Compañera con IA Generativa, Voz 3D/2D y Sentidos de Mundo Vivo 100% Local (Ediciones en Inglés y Español)

[![License: MIT](https://img.shields.io/badge/License-MIT%20%28Open%20Permissions%29-brightgreen.svg)](LICENSE)
[![Version: v2.5.7](https://img.shields.io/badge/Version-v2.5.7-blue.svg)](https://www.nexusmods.com/fallout4/mods/110997)
[![Fallout 4 Compatibility](https://img.shields.io/badge/Fallout%204-1.10.163%20%2B%20Next--Gen%2FAE%20%2B%20VR-blue.svg)](#universal-compatibility)
[![100% Local AI](https://img.shields.io/badge/AI%20%26%20Voice-100%25%20Local%20%28Zero%20Cloud%20%2F%20%240%20Cost%29-orange.svg)](#quick-installation)
[![Zero F4SE / Zero CC](https://img.shields.io/badge/Dependencies-Zero%20F4SE%20%2F%20Zero%20CC-success.svg)](#universal-compatibility)

> **🌍 Language Navigation / Navegación de Idioma:**
> - 🇺🇸 **[English Documentation (Features, Architecture & Installation)](#english-documentation)**
> - 🇪🇸 **[Documentación en Español (Características, Arquitectura e Instalación)](#documentación-en-español)**
> - 📦 **[Download on Nexus Mods (Fallout 4 Mod #110997)](https://www.nexusmods.com/fallout4/mods/110997)**
> - 🌐 **[Official Hub & Releases / Portal Oficial — videotutoriales.com](https://videotutoriales.com/)**

---

<a name="english-documentation"></a>
# 🇺🇸 English Documentation

## 1. Overview
**Piper Wright (*Publick Occurrences*) — All Local Generative AI & Voice Companion Expansion** expands vanilla **Piper Wright** in **Fallout 4** and **Fallout 4 VR** with **real-time 100% local generative AI dialogue, clause-streamed 3D `.fuz`/`.lip` + 2D voice synthesis, microphone STT input, Active Quest & Wiki awareness, 4-slot squad companion perception, and living Commonwealth world senses**, while preserving **100% of her original vanilla quests, affinity scenes, combat barks, and appearance mods untouched**.

---

## 2. Key Features (`v2.5.7`)

1. **Native Fallout 4 `SCEN` Dialogue Camera, Smart Eye-Level Teleport & Single Continuous Direct-Reply `.fuz` (`v2.5.0–v2.5.7`, Zero F4SE):**
   - **Natural Teleport Spacing, Eye-Level LOS & Clean Debug Log (`v2.5.7`):** Upgrades `PositionPiperBesidePlayer()` to use eye-level `HasDetectionLOS || HasDirectLOS` (fixing root-at-feet `Z=0` false negatives on rugs/slopes) across 5 natural angles (`185u` front-right/left, `165u` ahead, `145u` sides ≈ `2.07–2.64 m`) with a `270u` (`~3.85 m`) already-near threshold so long-barrel weapons never clip, plus `slot=1..6` telemetry in `state=teleport_beside`. Also advances `_ack_log_offsets` past processed newlines and deduplicates consecutive `[PIPER_CINEMATIC]` lines to eliminate harmless `scene_end` debug-log spam.
   - **Smart Anti-Wall Teleport & Optional `F8` Toggle (`v2.5.6`):** Replaces slow pathfinding walk-ups with a clean 4-step flow out of combat, toggleable anytime in **F8 Settings** or `companion.ini` (`teleport_for_direct_reply = yes / no`), cleanly reusing **Slot 5** (`000008F5_1.fuz` = Teleport + Scene) and **Slot 6** (`000008F6_1.fuz` = Stay In Place + Scene).
   - **Camera-Only `moved_away` Release (`v2.5.5`):** Prevents mid-sentence cutoffs at distance by releasing only the dialogue camera (`state=cam_release reason=moved_away`) instead of calling `DirectReplySceneCached.Stop()` when walking away or sprinting.
   - **ACK-Safe Auto-Disarm Windows & Expanded Scene Range (`v2.5.4`):** Fixes premature `1.25s` auto-disarm drops (`SKIPPED_STRICT_3D ack_wait_ms=6562`) under heavy Papyrus load by extending silent trigger retention to **`6.80s`** (`000008F5_1.fuz`), **`5.50s`** (`000008F6_1.fuz` with `_APPROACH_SEQ` guard), and **`2.85s`** casual max (`_AUTO_DISARM_MAX_S`), bumping silent triggers from `1.10s` to **`1.85s`**, removing the stale `dist >= 2.2m` Python gate so Papyrus checks live distance for walk-up, prioritizing **Slot 5** on every tick while approaching, cancelling Slot 6 immediately via `LipStopCached`, tightening the approach safety timeout to **`5.5s`**, and raising Scene/Camera distance ceilings from `900/1000u` to **`1400/1600u`** (~20–23 m).
   - **Parallel Walk-Up Approach (`v2.5.3` — `SCEN 0x01000921` / `DefaultApproachPlayer` `0x0019CE64`):** Triggers a lightweight approach Scene via Slot 6 (`000008F6_1.fuz`) the exact instant you submit a chat message or voice line up to **18 m** away (out of combat), so Piper walks up naturally *while* LLM, TTS, and `.fuz` generate in parallel — masking latency with zero added delay! Skipped instantly by Papyrus when she is already within `220u` (`~3 m`), hands off cleanly into `PiperDirectReplyScene` (`0x01000920`) the moment `00000911_1.fuz` is ready (`5.5 s` pathfinding safety timeout), and emits `3B.APPROACH_PULSE` + `11C.CINEMATIC` into `debug_trace_*.log`.
   - **Genuine non-PlayerDialogue `QUST` + `ReferenceAlias` + `SCEN` (`0x01000802` / `0x01000920`):** Replaces every brittle `Actor.Say()` workaround with a real 1-phase Fallout 4 `SCEN` backed by an optional, non-reserving `Alias_Piper` (`FNAM=0x8A`, `ALUA=0x00002F1E`), Dialogue action (`ANAM=0`, `FNAM=0x00028000` *Camera Speaker Target | Headtrack Player*), and Bethesda's vanilla `DefaultStayAtSelfScene` (`0x00019AA2`) package action (`ANAM=1`, `LNAM=0x04`, non-interruptable `FNAM=0x04`). `v2.5.1` adds a startup poll wait (`12 × 0.08s`), hard-guards `PollVoiceDriver` while `bSceneSessionActive` is active, disables `PlayIdle` on Scene start so it never fights the hold package, and forwards `[PIPER_CINEMATIC]` telemetry into `debug_trace_*.log` (`11C.CINEMATIC`).
   - **Single merged continuous `.fuz` (`00000911_1.fuz`):** Out-of-combat direct replies (`player_chat`, *What's the Scoop?*, *Stories*) concatenate all synthesized clauses with natural `110 ms` breath pauses into one `.fuz` file triggered by a silent `1.85s` pulse on `000008F5_1.fuz`, eliminating all inter-clause gaps, dropped clauses, and mid-sentence AI sandboxing. Ambient and combat barks continue using fast rotating streaming slots (`0..3`).
   - **Simplified 3-mode `F8` Settings selector:** **Cinematic Scene** (default — native Fallout 4 Dialogue Camera + expressions & gestures), **Expressions Only** (face/body archetypes + gestures, free camera), and **Off** (standard 3D voice only). Legacy `first_person` INI values auto-upgrade to `cinematic`. *(Engine note: Fallout 4's `Settings -> Display -> Dialogue Camera` must be ON for tight close-up cuts; walking away or swinging the mouse exits the camera natively while Piper finishes her line.)*
2. **Native Romance & *Gift of Gab* Sensing, Organic Relationship Arc & Active Views Grounding (`v2.3.0`):**
   - **Native Fallout 4 relationship sensors (`PiperCompanionSensorScript.psc`):** Reads `CompPiperPerk` (*Gift of Gab*, `0x00178D54`), `CA_IsRomantic` (`0x00148DF6`), and `LoversEmbracePerkSpell` (`0x000F3C1D`) directly from `Fallout4.esm` with zero F4SE, firing `affinity_max_perk` on unlock.
   - **Organic relationship stages & auto-reflection on existing saves (`memory.py`, `server.py`, `reflect.md`, `lore_editor.py`):** Tracks `relationship_stage` (*Hostile -> Distrustful -> Squadmate -> Friend -> Close Confidant / Gift of Gab -> Romantic Partner / Lover*) and queues an automatic background reflection when *Gift of Gab* or Romance is detected (even on already-maxed saves) so `player_opinion` evolves organically without manual edits.
   - **Faction-correlated quest reactions & live tone grounding (`prompt.py`):** Matches quest categories/topics against `faction_views` (`RELEVANT_FACTION_STANCE`), adds `VOICE_TONE_ANCHOR` to ground every non-combat line in Piper's formed opinion and bond stage, and enriches waking-up remarks with *Lover's Embrace*.
3. **Fast Papyrus Quest-Completion Polling & Safe Save-Reload Baseline (`v2.2.5`):**
   - Fixed a 50–70s Papyrus polling delay where `CheckNewlyCompletedQuests()` only ran inside `PollQuestProgression()` every 8 loop ticks (`~6–9s` each) and skipped ticks while Piper spoke.
   - Added lightweight `HasPendingCompletedQuestFast()` (`Game.QueryStat("Quests Completed")` + 16 `ObservedRunningQuests` slots) on every `iTimerLoop` tick (~3–6s detection latency), immediate baseline seed/sync inside `OnPlayerLoadGame()`, `GetDialogueTarget()` mod quest registration, and protection against evicting unreported completed mod quests.
4. **Save-Reload Live `quest_completed` Reactions (`v2.2.4`):**
   - Re-completing a live quest after reloading an earlier save when that quest was already stored in `piper.json` now logs `mode=replayed` and still triggers Piper's post-quest comment (without duplicating it on disk), guarded by a 120-second cooldown window instead of a permanent session block.
5. **Specific Post-Quest Reactions, PauseMenu 3D Hold & Canonical Allies Anchor (`v2.2.3`):**
   - **Specific `quest_completed` prompts + POV fix (`prompt.py`):** Rewrites Pip-Boy 1st-person pronouns to `{player_name}` inside `quest_completed` outcomes and instructs Piper to reference the concrete person, location, or breakthrough instead of generic fillers like *"We did it!"*.
   - **Fresh `quest_completed` traces (`server.py`):** Strips stale `Heartbeat` `_trace` / `_fo4_log_ts` metadata when scheduling post-quest reactions so each event gets its own clean trace.
   - **Instant `PauseMenu` sync & Strict 3D hold (`lip_sync.py`, `server.py`, `voice_local.py`):** Syncs `[PIPER_MENU]` open/close states directly to `lip_driver.notify_menu_state()` and holds up to `8s` during mid-ACK waits so paused 3D speech restages once you exit the menu.
   - **Canonical Diamond City allies (`prompts/reflect.md`):** Explicitly anchors **Nick Valentine** (detective friend/ally) and **Nat Wright** (Piper's sister) during silent reflection so Nick is never misread as an antagonist.
6. **Completed-Quest Alias/Turn-In Sanitizer, Pip-Boy POV Fix & Night Light Calibration (`v2.2.2`):**
   - **Clean completed quests (`quest_awareness.py` & `memory.py`):** Strips unresolved `<Alias=HostileWorkshopLocation>` / `HostileWorkshopLocation` tokens (`-> the settlement / that location`) and stale pre-turn-in reminders (*"I need to let Preston know..."*) when final stages fall back to an earlier stage `CNAM`, automatically healing legacy entries on load.
   - **Pip-Boy POV reframing (`prompt.py`):** Rewrites 1st-person Pip-Boy log pronouns (`I`/`my`/`me`) into `{player_name}` inside `REMEMBERED COMPLETED QUESTS & OUTCOMES` while keeping Piper's own `journal` in 1st person.
   - **Clear-night lighting calibration (`fo4_resolver.py`):** Reserves `"pitch dark / deep shadows"` for `light <= 15` outdoors at night and uses `"dark night / low light"` for `light 16..29` to stop repetitive darkness remarks on clear nights.
7. **Resilient Reflection JSON, Strict Faction Evidence, Live `quest_completed` Reactions & Calm-Idle Reflection (`v2.2.1`):**
   - Increased reflection LLM token budget (`320 -> 640` tokens, `720` on retry) with safe JSON punctuation repair + 1-time retry to prevent delimiter parse errors.
   - Enforced strict faction evidence & self-correction rules in `prompts/reflect.md` (preventing Concord/Museum of Freedom from being assigned to `Institute`).
   - Added live delayed spoken `quest_completed` reactions after finishing non-baseline quests (once menus, dialogue, combat, and speech clear), boosted spontaneous `callback` & evolved-views usage (`1950`-char memory cap), and added a calm-idle reflection trigger + 90s post-quest fast cooldown so updates run even without pressing `Esc`.
8. **100% Non-Invasive Vanilla Piper Integration (`PiperCompanionAI.esp`):**
   - Attaches a lightweight background telemetry quest (`PiperCompanionSensorScript`) and `PiperVoiceDriverScript` to vanilla Piper (`0x00002F1F` in `Fallout4.esm`) **without touching her base `NPC_` (`0x00002F1E`) or `ACHR` records**.
   - **Zero conflicts** with Piper appearance overhauls, outfit replacers, vanilla quests (*Story of the Century*, *In Sheep's Clothing*), or affinity scenes.
9. **Baseline-to-Evolving Relationships, Full `-1000..+1000` Affinity Spectrum & Companion Views (`v2.2.0`):**
   - **Spoiler-free initial Lore Cards (`_filter_superseded_rag_docs`):** Faction and companion baseline cards represent Piper's initial Commonwealth reporter impressions without late-game spoilers. As soon as she forms a living evolved opinion in Memory (`faction_views` / `companion_views`), the evolved view automatically supersedes the static baseline card.
   - **Full vanilla Fallout 4 affinity spectrum (`-1000..+1000`):** New games and cleared memory start neutral at `0` (not pre-inflated to `+100`), allowing Piper's opinion and tone toward the player to rise into deep loyalty or sour into distrust, estrangement, or hostility based on roleplay choices.
   - **Evolving `companion_views`:** Tracks up to 6 living, evolving impressions of observed squad companions (`Heather Casdin`, `Companion Ivy`, `Lucy MacLean`, `Jake`, etc.) built from shared combat, healing, chats, and quests—inspectable and editable in the **`Memory & Views`** tab of `edit_piper_lore.py`.
10. **Persistent Completed-Quest Outcome Memory & Silent Background Reflection (`v2.1.0+`):**
   - Automatically records completed Fallout 4 quests (Vanilla, DLC, and mod quests) along with their exact final-stage `CNAM` journal outcome in persistent memory (`piper.json`).
   - Uses native vanilla `OnMenuOpenCloseEvent` triggers (menus & loading screens, **zero F4SE**) to run a quiet high-signal LLM reflection pass (`prompts/reflect.md`) that filters out idle chatter/combat noise, preserves Piper's own companion POV over Pip-Boy quest logs, and updates her formed opinion of the player, Commonwealth world outlook, faction views, and milestone-only field notes—immediately yielding/aborting if live gameplay speech or chat arrives.
   - Inspect, edit, or trigger reflections anytime from the **`Memory & Views`** tab in `edit_piper_lore.py`, or toggle via HUD Settings.
11. **True 3D In-Game `.fuz` Clause Streaming & Lip-Sync Modes (`v2.0.31+`):**
   - Real-time clause streaming from local LLM to TTS to 4 rotating in-game `.fuz` slots (`lip_sync.py`), supporting selectable lip-sync modes (`non_combat`, `chat_only` default, or `waveform` fastest) as well as 2D audio fallback.
   - Pre-cached neural combat/ambient voice barks (`0.00s` latency) bundled in `PiperCompanionAI - Main.ba2`.
12. **Granular Enemy Identification for Vanilla & Modded NPCs (`v2.0.33`):**
   - `PiperCompanionSensorScript.psc` probes **13 vanilla Fallout 4 enemy and political factions**, Power Armor status (`IsInPowerArmor`), and equipped weapons on nearby enemies, combat events, and kills.
   - `fo4_resolver.py` extracts `SHRT` short names and resolves **3-pass `TPLT` template inheritance** across installed load-order plugins, combined with a multi-layer label fallback (*Name/Template -> Faction -> Non-Human Race -> Power Armor / Weapon -> hostile enemy*) so Piper never calls modded `HumanRace` enemies `"Human"`.
13. **Active Quest, Step & Location-Convergence Awareness (`quest_awareness.py` + `quest_db.json`):**
   - Tracks active Pip-Boy quests, stages, objectives, and dynamic `<Alias=...>` targets across **all 274 playable Vanilla + DLC quests** AND **modded quests** (`Sim Settlements 2`, `Heather Casdin`, `Companion Ivy`, etc.).
   - Optional live lookup against the **Sim Settlements 2 Wiki** and **Fallout Wiki** with instant `0.00s` *"Checking my notes"* voice filler and local SQLite caching.
14. **4-Slot Squad Companion Perception & Deep Lore Studio:**
   - Tracks up to 4 simultaneous squad companions (`Heather Casdin`, `Companion Ivy`, `Jake` from *Sim Settlements 2*, `Lucy MacLean`, plus vanilla companions) and perceives their live HP, bleedout, targets, weapons, Power Armor, stealth, and actions.
   - Built-in scrollable **Character, Lore & Prompt Studio** (`edit_piper_lore.py`) + **Persistent SQLite Lore RAG** (`lore_rag.py`) + **Movable In-Game Pip-Boy Comms HUD (`F8` / Favorites)** + local CPU microphone STT (`faster-whisper`).
15. **Ethical Open-Source Voice Policy:**
   - All vanilla Fallout 4 quests and dialogue keep Piper's original official audio untouched.
   - New generative AI conversations use our custom open-source **`piper_blend`** profile (`55% af_nicole + 30% af_sarah + 15% af_heart`) via **Kokoro-ONNX (Apache 2.0)**, or any local TTS loaded in **KoboldCpp** (`audio.cpp` / `Qwen3-TTS`). Zero unauthorized voice clones are used or distributed.

---

## 3. Two 100% Independent Standalone Editions Included

| Folder | Edition | Voice Profile | `.esp`/`.ba2` Plugin | Bridge Launcher |
| :--- | :--- | :--- | :--- | :--- |
| **[`english_edition/`](english_edition/)** | **100% Pure English Edition** | `piper_blend` (`en-us`) | English Menus & Voice Driver | `start_piper_bridge.py` |
| **[`spanish_edition/`](spanish_edition/)** | **100% Pure Spanish Edition** | `piper_blend` (`es`, `70% ef_dora + 30% af_nicole`) | Menús e Integración en Español | `iniciar_piper_bridge.py` |

---

## 4. System Architecture

```mermaid
flowchart LR
    subgraph FO4["Fallout 4 / VR Engine (No F4SE Required)"]
        ESP["PiperCompanionAI.esp + .ba2\n• Non-Invasive Quest & Sensor\n• PiperCompanionSensorScript\n• 4x 3D .fuz Voice Driver"]
        LOG["Papyrus User Log\nPiperCompanionBridge.0.log"]
        ESP -->|"Event + Combat + Quest Telemetry"| LOG
    end

    subgraph BRIDGE["Local Python AI Bridge (Ollama / KoboldCpp + Local TTS/STT)"]
        SRV["server.py + fo4_resolver.py\n(SHRT + 3-Pass TPLT + Load-Order Scan)"]
        QST["quest_awareness.py + lore_rag.py\n(Vanilla/DLC/Mod Quests + SQLite RAG)"]
        DEC["decide.py -> Ollama / KoboldCpp\nClause-by-Clause Streaming"]
        TTS["voice_local.py + lip_sync.py\n(Kokoro-ONNX / KoboldCpp TTS -> 3D .fuz)"]
        HUD["hud_subtitle.py + stt_local.py\n(F8 Pip-Boy HUD + Mic PTT/VAD)"]
    end

    LOG --> SRV
    HUD --> SRV
    SRV --> QST
    QST --> DEC
    DEC --> TTS
    TTS -->|".fuz / .lip + Subtitles"| FO4
    DEC --> HUD
```

---

<a name="quick-installation"></a>
## 5. Quick Installation (English Edition)

1. **Install Plugin:** Copy `PiperCompanionAI.esp` and `PiperCompanionAI - Main.ba2` from [`english_edition/build_out/`](english_edition/build_out/) into `Fallout 4\Data` (or install the release ZIP with MO2 / Vortex) and enable `PiperCompanionAI.esp`.
2. **Choose Local AI Backend (100% Offline & Free):**
   - **Option A — [Ollama](https://ollama.com/):** Run `ollama pull qwen2.5:3b` (plus `pip install -r requirements.txt` and [eSpeak NG](https://github.com/espeak-ng/espeak-ng/releases) if using Kokoro-ONNX).
   - **Option B — [KoboldCpp](https://github.com/LostRuins/koboldcpp):** Start KoboldCpp on `http://127.0.0.1:5001` (with optional `audio.cpp` TTS enabled). Leaving `llm_backend = auto` and `tts_backend = auto` in `companion.ini` connects automatically.
3. **Start the Bridge:**
   ```powershell
   python english_edition/start_piper_bridge.py
   ```
   - Automatically configures `Fallout4Custom.ini` / `Fallout4Prefs.ini` (including MO2 profile detection), downloads Kokoro-ONNX (~85 MB) if needed, and opens the **`F8` Pip-Boy Comms HUD**.
   - Load your game, travel with vanilla Piper, and press **`F8`** (or speak via mic PTT/VAD)!

---
---

<a name="documentación-en-español"></a>
# 🇪🇸 Documentación en Español

## 1. Descripción General
**Piper Wright (*Publick Occurrences*) — Expansión de Compañera con IA Generativa y Voz 100% Local** amplía a la **Piper Wright** original de **Fallout 4** y **Fallout 4 VR** con **diálogo de IA generativa en tiempo real, síntesis de voz 3D `.fuz`/`.lip` y 2D cláusula a cláusula, micrófono local (`faster-whisper`), conciencia de misiones activas y wikis, percepción de escuadrón (4 compañeros) y sentidos completos del mundo vivo**, manteniendo **100% intactas todas sus misiones originales, escenas de afinidad y mods de apariencia**.

## 2. Novedades Clave (`v2.5.7`)
- **Escena Nativa (`SCEN`) de Fallout 4 con Teletransporte Inteligente a Altura de Ojos, Voz Sin Cortes y Audio Continuo `.fuz` (`v2.5.0–v2.5.7`, Cero F4SE):** Sustituye todos los parches de `Actor.Say()` por una nueva misión `Start Game Enabled` (`0x01000802`, segura para partidas existentes) con `Alias_Piper` opcional (`AllowReserved`) y una escena `SCEN` nativa no interrumpible de 1 fase sin rueda de diálogo (`0x01000920`, `FNAM=0x04`, `LNAM=0x04`, acción `Camera Speaker Target | Headtrack Player` + paquete vanilla `DefaultStayAtSelfScene` `0x00019AA2`). En `v2.5.6–v2.5.7` simplifica el flujo: cuando la respuesta directa está lista fuera de combate y Piper está a `> 270u` (`~3,85 m`, hasta `45 m`), `PositionPiperBesidePlayer()` la coloca a una distancia cómoda mediante comprobación `HasDetectionLOS || HasDirectLOS` a la altura de los ojos en 5 ángulos (`185u` frente-derecha/izquierda, `165u` frente, `145u` costados ≈ `2,07–2,64 m`) para evitar solapamientos de armas largas y falsos negativos en alfombras/escalones, y deduplica el log cosmético `scene_end` (`_ack_log_offsets` + `_last_cin_emitted`). Interruptor opcional en **Ajustes `F8`** / `companion.ini` (`teleport_for_direct_reply = yes / no`) usando **Slot 5** (`000008F5_1.fuz` = Teletransporte + Escena) y **Slot 6** (`000008F6_1.fuz` = Quedarse en su Sitio + Escena). Alejarse o esprintar (`moved_away`) solo libera la cámara (`state=cam_release`) sin cortar nunca la frase. Las respuestas directas concatenan todas las cláusulas con pausas naturales de `110 ms` en un único `.fuz` (`00000911_1.fuz`) sin cortes ni tirones. Selector simplificado de 3 modos en Ajustes `F8`: **Escena Cinemática**, **Solo Expresiones** y **Desactivado**.
- **Sensores nativos de Romance y Don de Gentes, vínculo orgánico y anclaje vivo (`v2.3.0`):** Papyrus lee directamente `CompPiperPerk` (`0x00178D54`), `CA_IsRomantic` (`0x00148DF6`) y `LoversEmbracePerkSpell` (`0x000F3C1D`), evoluciona `relationship_stage` (*Compañera -> Amiga -> Confidente Íntima -> Pareja Romántica*), encola reflexión automática al detectar estos hitos incluso en guardados previos, correlaciona `faction_views` en misiones (`POSTURA_FACCIÓN_RELEVANTE`) y ancla cada comentario al tono de `player_opinion`.
- **Detección rápida de misiones completadas en Papyrus y siembra al cargar (`v2.2.5`):** `HasPendingCompletedQuestFast()` revisa `Game.QueryStat("Quests Completed")` y `ObservedRunningQuests` en cada tick (`~3–6 s` frente a `~60 s` antes), siembra/sincroniza el baseline nada más cargar en `OnPlayerLoadGame()`, registra misiones vía `GetDialogueTarget()` y protege misiones de mods recién terminadas hasta reportarlas.
- **Reacciones `quest_completed` al recargar partida (`v2.2.4`):** Completar de nuevo en vivo una misión ya guardada en `piper.json` tras recargar un guardado anterior ahora registra `mode=replayed` y dispara el comentario post-misión (sin duplicar en disco), con ventana de cooldown de `120 s` entre recargas.
- **Reacciones específicas al completar misiones, pausa inmediata y protección de aliados (`v2.2.3`):** Reacciones `quest_completed` con detalle de personaje/lugar/desenlace y POV del Pip-Boy corregido; aislamiento de trazas respecto a `Heartbeat` previos; sincronización instantánea de `PauseMenu` + espera de hasta `8s` para 3D estricto; y protección canónica de **Nick Valentine** y **Nat Wright** en `prompts/reflect.md`.
- **Limpieza de alias/avisos en misiones completadas, POV del Pip-Boy y luz nocturna (`v2.2.2`):** Elimina etiquetas sin resolver (`<Alias=HostileWorkshopLocation>` -> `el asentamiento` / `esa ubicación`) y recordatorios obsoletos de entrega (*"I need to let Preston know..."*) saneando automáticamente partidas anteriores al cargar; reescribe la 1.ª persona del diario del Pip-Boy al nombre del jugador para que Piper no se atribuya esas tareas; y calibra `luz 16..29` de noche en exteriores como `"noche oscura / poca luz"`.
- **Reflexión JSON resiliente, evidencia estricta, reacciones `quest_completed` y disparo en reposo (`v2.2.1`):** Presupuesto de reflexión ampliado a `640` tokens (`720` en reintento) con reparación segura de JSON y reintento automático; regla estricta de evidencia de facciones en `prompts/reflect.md` (evita atribuir Concord al Instituto); nueva reacción hablada al completar misiones reales, mayor peso espontáneo de `callback` / opiniones vivas (`1950` chars) y reflexión automática en reposo sin depender de pulsar `Esc`.
- **Posturas iniciales neutrales y relaciones evolutivas (`v2.2.0`):** Cartas iniciales de lore sin spoilers para Hermandad del Acero, Ivy, Heather Casdin y Lucy MacLean que quedan superadas automáticamente en cuanto Piper desarrolla su propia opinión viva en memoria (`faction_views` y `companion_views`, hasta 6 compañeros de escuadrón). Espectro completo de afinidad Fallout 4 (`-1000..+1000`) empezando neutral en `0`, editable en la pestaña **`Memoria y Opiniones`**.
- **Memoria persistente de misiones y reflexión silenciosa (`v2.1.0+`):** Registra automáticamente misiones completadas con el desenlace `CNAM` de su etapa final y ejecuta una reflexión silenciosa de alta señal durante menús o pantallas de carga (`OnMenuOpenCloseEvent`, cero F4SE) filtrando charlas triviales y respetando la perspectiva de compañera frente al diario del Pip-Boy — editable y ejecutable manualmente en la pestaña **`Memoria y Opiniones`** del Estudio de Lore.
- **Identificación granular de enemigos (`v2.0.33`):** `PiperCompanionSensorScript.psc` consulta **13 facciones hostiles/políticas del juego base**, estado de servoarmadura (`IsInPowerArmor`) y arma equipada; `fo4_resolver.py` añade extracción `SHRT` y **herencia `TPLT` en 3 pasadas** sobre los plugins instalados para identificar enemigos de mods basados en `HumanRace` sin llamarlos nunca `"Humano"`.
- **Streaming 3D `.fuz`/`.lip` ultrarrápido (`v2.0.31+`):** Selector de modo de lip-sync (`non_combat`, `chat_only` por defecto o `waveform`) con streaming de cláusulas entre LLM y TTS.
- **Integración 100% no invasiva (`PiperCompanionAI.esp`):** Cero ediciones sobre el `NPC_` o `ACHR` base de Piper; cero dependencias de `F4SE` o Creation Club.
- **Conciencia de 274 misiones + mods (`Sim Settlements 2`, `Heather Casdin`, `Companion Ivy`, `Lucy MacLean`)** y consulta en vivo opcional a wikis con frase instantánea (`0.00s`).
- **Dos ediciones autónomas incluidas:** [`spanish_edition/`](spanish_edition/) (`iniciar_piper_bridge.py`, voz `piper_blend` en español) y [`english_edition/`](english_edition/) (`start_piper_bridge.py`, voz `piper_blend` en inglés).

## 3. Instalación Rápida (Edición en Español)
1. Copia `PiperCompanionAI.esp` y `PiperCompanionAI - Main.ba2` desde [`spanish_edition/build_out/`](spanish_edition/build_out/) en tu carpeta `Fallout 4\Data` (o instala el `.zip` oficial de Releases / Nexus Mods con MO2 o Vortex) y activa el plugin.
2. Elige motor local: **[Ollama](https://ollama.com/)** (`ollama pull qwen2.5:3b`) **o** **[KoboldCpp](https://github.com/LostRuins/koboldcpp)** en `http://127.0.0.1:5001`.
3. Ejecuta `python spanish_edition/iniciar_piper_bridge.py`, recluta a Piper en Diamond City como siempre y pulsa **`F8`** o usa el micrófono dentro del juego.

---

<a name="universal-compatibility"></a>
## 📜 Open Modding Policy, Universal Compatibility & Credits
- **100% Open Permissions (MIT License):** Free to study, modify, translate, and redistribute with attribution.
- **Universal Compatibility (`1.10.163` + Next-Gen/AE) & Zero External Dependencies:** Compiled with `HEDR v1.0` and `BA2 Version 1` (`GNRL v1`), zero F4SE and zero Creation Club dependencies — compatible out of the box with **`1.10.163`**, **`1.10.980+` (Next-Gen / AE)**, and **Fallout 4 VR**.
- **Optional Performance Tip (F4SE Users with Heavy Script Load Orders):** If you run heavily scripted load orders (such as *Sim Settlements 2*), check out [**Faster Papyrus**](https://www.nexusmods.com/fallout4/mods/112641) by **Asciim0v** (thanks to **coolness11** for sharing real-world before/after benchmarks: ~95–99% lower `loop_ms`/`papyrus_ms`, zero `papyrus_stale` combat skips, and faster `.fuz` 3D handshakes). **COMPATIBILITY WARNING:** Use **v1.0.0 or v1.0.1 only** (Old Files) — **avoid v1.0.2**, which currently blocks Papyrus bridge snapshots (`no_snap`) so Piper cannot speak in Strict 3D mode until fixed upstream. **Piper AI Companion intentionally remains 100% Vanilla / Zero F4SE** and does NOT bundle or require *Faster Papyrus* (an independent GPL-3.0 F4SE + Address Library engine DLL, safe to add/remove mid-playthrough as an optional choice). *(Consejo opcional: si usas F4SE con listas muy scriptadas, puedes probar [Faster Papyrus](https://www.nexusmods.com/fallout4/mods/112641) usando **solo v1.0.0 o v1.0.1 — evita v1.0.2 por el fallo `no_snap`**; este mod sigue siendo 100 % Vanilla y sin F4SE).*
- **Hub & Releases:** [videotutoriales.com](https://videotutoriales.com/) | [Nexus Mods (#110997)](https://www.nexusmods.com/fallout4/mods/110997)
- **Full Attribution:** See **[CREDITS.md](CREDITS.md)** for full credits to **Bagomojo (`rdr2-companion`)**, **Kokoro-ONNX / Kokoro-82M**, **Ollama / Qwen2.5**, **KoboldCpp**, **faster-whisper**, **eSpeak NG**, and **Bethesda Game Studios**.
