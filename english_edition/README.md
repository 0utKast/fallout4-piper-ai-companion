# Piper Wright (Publick Occurrences) — All Local Generative AI & Voice Companion Expansion (Fallout 4 & Fallout 4 VR)

![Version](https://img.shields.io/badge/Version-2.0.11-brightgreen) ![Compatibility](https://img.shields.io/badge/Fallout_4-1.10.163_%2B_Next--Gen%2FAE_%2B_VR-blue) ![License](https://img.shields.io/badge/Permissions-100%25_Open_Modding-orange) ![Dependencies](https://img.shields.io/badge/Dependencies-Zero_F4SE_%2F_Zero_CC-success)

Bring **Piper Wright**—Diamond City's fearless investigative journalist and founder of *Publick Occurrences*—to life with **100% local generative AI dialogue, real-time 3D/2D voice synthesis + lip-sync, Active Quest & Step Awareness (Vanilla + DLC + Sim Settlements 2 / Heather / Ivy), live Fallout & SS2 Wiki quest hints with `0.00s` *"Checking my notes"* barks, 4-slot Tagged Squad Action Perception, and full Living World-State Senses**, while keeping **100% of her vanilla Fallout 4 quests, affinity scenes, combat barks, and appearance mods intact**.

---

## 🌟 Key Features (`v2.0.0` Living World & Quest Senses Expansion)

1. **100% Non-Invasive Vanilla Piper Integration (`PiperCompanionAI.esp`)**
   - Attaches a lightweight background telemetry quest (`PiperCompanionSensorScript`, `v200`) to vanilla Piper (`0x00002F1F` in `Fallout4.esm`) **without editing her base `NPC_` (`0x00002F1E`) or `ACHR` records**.
   - **Zero conflicts** with Piper appearance overhauls, outfit replacers, dialogue expansions, or vanilla quests (*Story of the Century*, *In Sheep's Clothing*, etc.).
2. **Active Quest, Step & Location-Convergence Awareness (`quest_awareness.py` + `quest_db.json`)**
   - Tracks your active Pip-Boy quests (`Quest.IsActive()`, `Quest.GetCurrentStageID()`, `Quest.IsObjectiveDisplayed()`, and dynamic `<Alias=...>` quest locations) across **all 274 playable Vanilla + DLC quests** AND **modded quests** (`Sim Settlements 2`, `Heather Casdin`, `Companion Ivy`, etc., scanned directly from your installed `.esp/.esm/.esl` load order up to `350 MB`).
   - Notices when you arrive at your active quest's target location (e.g., reaching Corvega Assembly Plant while *The First Step* is active), comments spontaneously on quest stage progression (`quest_progress`) and location arrivals (`location_arrived`), and answers *"What do I need to do next?"* or hint requests in `F8` chat or voice!
3. **Live Fallout Wiki & Sim Settlements 2 Wiki Lookup + `0.00s` *"Checking My Notes"* Voice Filler**
   - When you ask Piper for detailed help or a walkthrough hint on an uncached quest (including **Sim Settlements 2** quests with **Jake**), she immediately (`0.00s`) plays a pre-warmed voice bark (*"Give me a sec, Blue, let me check my press notes on that..."*) with lip-sync while querying the **Official Sim Settlements 2 Wiki** (`wiki.simsettlements2.com`) or **Fallout Wiki** (`fallout.fandom.com`) and caching the notes in SQLite (`enable_wiki_search = yes`, toggleable anytime in Settings).
4. **Sim Settlements 2 (`Jake`) + 4-Slot Tagged Companion Live Action Perception**
   - Includes dedicated first-person Lore Cards, 2nd-person combat/healing barks, and Character Studio presets for **Jake (`Sim Settlements 2`)**, **Heather Casdin**, **Companion Ivy**, and **Lucy MacLean**.
   - Tracks up to **4 simultaneous squad companions** (`tagged_companions`) and perceives what each companion is doing right now: HP, bleedout, fighting specific named enemies, weapon equipped/drawn, sneaking, sprinting, wearing Power Armor, sitting, sleeping, talking, or performing command favors.
5. **Comprehensive Fallout 4 Living World-State Senses**
   - Feeds Piper synthesized real-time awareness of: exact **in-game calendar date & holidays** (`GameYear`/`GameMonth`/`GameDay`, including Halloween Oct 31, Christmas Dec 25, and Great War Anniversary Oct 23), **Survival Mode / Difficulty**, **exact Sub-Location + Hold**, **weather & indoor/outdoor shelter**, **Player vitals & inventory** (HP, AP, rads, caps, stimpaks, radaway, bobby pins, Power Armor, sneaking, overencumbered, trespassing, current dialogue target, career stats), and **nearby named plot NPCs**.
6. **Deep Personal & Commonwealth Lore Database + Character, Lore & Prompt Studio**
   - Built-in SQLite RAG (`piper_personal_and_history.json` + `fallout_universe_lore.json`) + full scrollable **Character, Lore & Prompt Studio** (`Edit Lore` button) with Personality Sliders, 1-click Archetypes, Squad Presets (`Heather & Ivy`, `Sim Settlements 2 & Jake`), **Clear Memory (Keep Edits)**, and **Factory Reset Everything**.
4. **Movable In-Game Pip-Boy Comms HUD (`F8` or Favorites Wheel)**
   - Press **`F8`** anytime in-game (or use `[Piper] 0. Live Chat` from your Pip-Boy Favorites wheel) to type anything to Piper.
   - Automatically detects the **Windows Work Area (`SPI_GETWORKAREA`)** so the chat box is never buried under the Windows Taskbar on `1920x1080` monitors, and lets you **drag and move** the HUD anywhere on screen (saving your layout to `bridge/state/hud_layout.json`).
5. **Dual Local AI & Voice Backend (`Ollama` + `KoboldCpp` + `Kokoro-ONNX`)**
   - Supports **Ollama (`127.0.0.1:11434`)** and **KoboldCpp (`127.0.0.1:5001`)** for LLM text generation, plus **Kokoro-ONNX (`piper_blend`)** and **KoboldCpp HTTP TTS (`audio.cpp` / `Qwen3-TTS`)** for local voice synthesis.

---

## 🎙️ Important Note on Piper's AI Voice (Why It Uses an Open-Source Voice)

Because Piper Wright is a vanilla Fallout 4 character voiced by a professional actress (Courtney Ford), **we do not include or distribute unauthorized AI voice clones of the original voice actress**. Doing so would violate both the actress's rights and our strict **Open Modding Policy**.

Instead, this mod uses a **hybrid approach**:
- **All Vanilla Quests & Vanilla Dialogue**: Continue to use Piper's original official Fallout 4 voice files untouched.
- **New Generative AI Conversations & Dynamic Barks**: Use our custom open-source **`piper_blend`** voice profile (`55% af_nicole + 30% af_sarah + 15% af_heart`) powered by **Kokoro-ONNX (Apache 2.0)**—crafted to give Piper a sharp, expressive, slightly smoky Boston reporter tone with **100% open permissions**.
- **Optional Custom TTS via KoboldCpp**: If you use **KoboldCpp** (`tts_backend = koboldcpp` in `bridge/companions/piper/companion.ini`), you can also route Piper's voice through any local TTS engine supported by KoboldCpp (such as Kokoro or Qwen3-TTS).

---

## 🚀 Quick Installation & Setup

### Step 1 — Install the Fallout 4 Plugin
Copy the two files from `build_out/` into your `Fallout 4\Data` folder (or install the ZIP directly with **Mod Organizer 2** / **Vortex**) and enable `PiperCompanionAI.esp`:
- `PiperCompanionAI.esp` (`HEDR v1.0` — compatible with Fallout 4 `1.10.163`, Next-Gen `1.10.980+`, and Fallout 4 VR)
- `PiperCompanionAI - Main.ba2` (`BA2 v1`)

### Step 2 — Choose Your Local AI Engine (Option A: Ollama OR Option B: KoboldCpp)
- **Option A (Default — Ollama)**: Install [Ollama](https://ollama.com/) and pull a fast local model:
  ```powershell
  ollama pull qwen2.5:3b
  ```
- **Option B (Single-App Alternative — KoboldCpp)**: Run [KoboldCpp](https://github.com/LostRuins/koboldcpp) on `http://127.0.0.1:5001`. In `bridge/companions/piper/companion.ini`, set `llm_backend = koboldcpp` (or leave `auto`).

### Step 3 — Start the Local Piper Bridge
Before (or while) playing Fallout 4, run:
```powershell
python start_piper_bridge.py
```
- On first launch, the bridge automatically configures `Fallout4Custom.ini` (`bPauseOnAltTab=0` and Papyrus user log), downloads the open-source Kokoro-ONNX voice model (`~85 MB`) if not already present, and opens the **Pip-Boy Comms HUD**.
- In-game, recruit Piper in Diamond City as usual, press **`F8`** (or use your `[Piper]` Aid/Favorites items), and start talking to her!

---

## 📜 Open Modding Policy & Compatibility
- **100% Standalone & Open Permissions**: You are free to study, modify, translate, extend, and redistribute this mod with attribution.
- **Universal Compatibility (`1.10.163` + Next-Gen/AE)**: Built with `HEDR v1.0` and `BA2 v1`, zero Creation Club requirements, and zero F4SE binary locks.
