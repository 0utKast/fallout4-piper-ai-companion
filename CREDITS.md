# Credits, Licenses & Open Modding Policy / Créditos, Licencias y Política de Modding Abierto

**Mod Title:** Piper Wright (Publick Occurrences) — All Local Generative AI & Voice Companion Expansion  
**Version:** `v2.1.1`  
**Portal:** [https://videotutoriales.com/](https://videotutoriales.com/)  
**Repository:** [https://github.com/0utKast/fallout4-piper-ai-companion](https://github.com/0utKast/fallout4-piper-ai-companion)  
**Nexus Mods:** [https://www.nexusmods.com/fallout4/mods/110997](https://www.nexusmods.com/fallout4/mods/110997)  
**License:** **MIT License / 100% Open Modding Permissions**

---

## 1. Open Modding Policy & Universal Compatibility Statement

- **100% Open Permissions:** Anyone in the community may study, modify, translate, adapt, extend, or redistribute this project and its Python/Papyrus source code freely with attribution.
- **Zero Creation Club / Zero F4SE:** Requires **only** base `Fallout4.esm`.
- **Universal Compatibility (`1.10.163` + Next-Gen/AE `1.10.980+` + Fallout 4 VR):**
  - Plugin compiled with **`HEDR v1.0`** (`>= 0x01000800` custom FormIDs).
  - Archive compiled as **`BA2 Version 1` (`GNRL v1`)** so it loads across Fallout 4 `1.10.163`, Next-Gen/AE `1.10.980+`, and Fallout 4 VR.
  - **100% Non-Invasive Design:** Attaches telemetry to vanilla Piper (`0x00002F1F` in `Fallout4.esm`) without modifying her base `NPC_` (`0x00002F1E`) or `ACHR` records.
- **100% Local AI & Ethical Voice Policy:** Runs entirely on local hardware (Ollama or KoboldCpp + Kokoro-ONNX or KoboldCpp TTS + faster-whisper). Zero unauthorized voice clones of Courtney Ford are used or distributed; vanilla dialogue remains untouched while AI dialogue uses the open-source `piper_blend` neural voice profile.

---

## 2. Full Attribution & Third-Party Open-Source Credits

| Component / Componente | Original Author / Autor Original | License / Licencia | Reference / Enlace |
| :--- | :--- | :--- | :--- |
| **Architectural Inspiration (`rdr2-companion`)** | **Bagomojo** | **MIT License** | https://github.com/Bagomojo/rdr2-companion |
| **Local Neural TTS (`Kokoro-82M` & `kokoro-onnx`)** | **hexgrad (`Kokoro-82M`) & thewh1teagle (`kokoro-onnx`)** | **Apache-2.0 / MIT** | https://github.com/thewh1teagle/kokoro-onnx |
| **Local LLM Runtimes (`Ollama`, `KoboldCpp`, `Qwen2.5`)** | **Ollama Team, LostRuins / KoboldCpp Team, Qwen Team** | **MIT / AGPL-3.0 / Apache-2.0** | https://ollama.com / https://github.com/LostRuins/koboldcpp |
| **Local Speech-to-Text (`faster-whisper`)** | **SYSTRAN / Guillaume Klein** | **MIT License** | https://github.com/SYSTRAN/faster-whisper |
| **Phonemizer Backend (`eSpeak NG`)** | **eSpeak NG Contributors** | **GPLv3** | https://github.com/espeak-ng/espeak-ng |
| **Fallout 4 Base Game Character & Lore** | **Bethesda Game Studios** (`Fallout4.esm`) | Official Base Game | Piper Wright, Nat Wright, Diamond City & *Publick Occurrences* |
| **Mod Engineering, Non-Invasive `.esp`/`.ba2` Builder, Quest & World Senses, 3D `.fuz` Streaming & UI** | **OutKast (`0utKast`) & Antigravity** | **MIT License** (100% Open Permissions) | https://videotutoriales.com/ |
