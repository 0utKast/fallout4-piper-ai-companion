# Créditos, Licencias y Cumplimiento de la Política de Modding Abierto

**Título del Mod:** Piper Wright (Publick Occurrences) — Expansión de Compañera con IA Generativa y Voz 100% Local (Edición en Español)
**Versión:** 1.0.0
**Licencia de este Mod:** **Permisos 100% Abiertos (MIT / Creative Commons Attribution — Libre para modificar, reutilizar activos, traducir y redistribuir)**

---

## 1. Declaración de Modding Abierto y Compatibilidad Universal

En estricto cumplimiento con nuestra **Política de Modding Abierto (Open Modding Policy)**:
- **Permisos 100% Abiertos:** Cualquier miembro de la comunidad es libre de estudiar, modificar, traducir, reempaquetar o ampliar este mod y su código fuente en Python/Papyrus sin necesidad de pedir permiso previo.
- **Cero Dependencias de Creation Club / Creations:** Este mod requiere **únicamente** el archivo maestro `Fallout4.esm` del juego base. No tiene ninguna dependencia de contenido del Creation Club ni de exclusivos de la actualización Next-Gen / Anniversary Edition.
- **Compatibilidad Universal (`1.10.163` + Next-Gen / AE `1.10.980+`):**
  - Cabecera del plugin compilada en estándar **`HEDR v1.0`** con todos los FormIDs propios asignados en el rango `>= 0x01000800`.
  - Archivo `.ba2` empaquetado en **`Versión 1` (`GNRL v1`)**, cargando de forma nativa tanto en **Fallout 4 `1.10.163` (Pre-Next-Gen / GOG / Downgraded)** como en **Next-Gen / Anniversary Edition (`1.10.980+`)** sin necesidad de parches.
  - **Cero Dependencia de F4SE y Diseño 100% No Invasivo:** Funciona directamente en Fallout 4 Vanilla mediante telemetría nativa de FormIDs en Papyrus (`GetFormID()`, `CA_Affinity`, `COMQC_*`) resuelta por el puente local en Python (`fo4_resolver.py`), sin tocar ni sobrescribir los registros originales `NPC_` (`0x00002F1E`) ni `ACHR` (`0x00002F1F`) de Piper.
- **Ejecución de IA 100% Local y Política Ética de Voz Abierta:** Tanto el cerebro LLM (Ollama o KoboldCpp) como el motor neuronal de voz (`kokoro-onnx` o KoboldCpp TTS) se ejecutan íntegramente en tu PC sin coste alguno. No se incluye ni distribuye ninguna clonación no autorizada de la actriz de doblaje original; en su lugar, las líneas generadas por IA emplean un timbre neuronal abierto (`piper_blend` en Kokoro-ONNX) mientras todas las escenas y diálogos originales del juego base conservan su voz original intacta.

---

## 2. Reconocimiento Completo y Créditos de Código Abierto de Terceros

Agradecemos y damos crédito explícito a los creadores originales cuyo trabajo e investigación de código abierto han hecho posible este proyecto:

1. **Bagomojo — [`rdr2-companion`](https://github.com/Bagomojo/rdr2-companion)**
   - **Autor Original:** [Bagomojo](https://github.com/Bagomojo) ([Publicación de Arquitectura en Reddit](https://www.reddit.com/r/ClaudeAI/comments/1xle862/i_created_a_rdr2_mod_in_code_which_allowed_me_to/))
   - **Licencia:** Licencia MIT (Permisos Abiertos: uso comercial/no comercial, modificación y redistribución permitidos)
   - **Contribución:** Inspiración y arquitectura base para el puente juego-LLM (`decide`, `memory`, rotación de `LINE_STYLES`, filtro anti-repetición de 4-gramas y estado persistente), adaptado y rediseñado aquí para Fallout 4, telemetría de compañeros vanilla (`CA_Affinity` y `COMQC_*`), recuperación RAG SQLite de lore, inferencia local con Ollama/KoboldCpp y síntesis de voz neuronal local síncrona.

2. **Kokoro-ONNX y Kokoro-82M TTS**
   - **Autores Originales:** [hexgrad (Kokoro-82M)](https://huggingface.co/hexgrad/Kokoro-82M) y [thewh1teagle (`kokoro-onnx`)](https://github.com/thewh1teagle/kokoro-onnx)
   - **Licencia:** Apache License 2.0 (Permisos Abiertos)
   - **Contribución:** Síntesis neuronal de texto a voz local de alta velocidad en español (`es`) e inglés (`en-us`), permitiendo streaming por cláusulas con ~250 ms de latencia en CPU y cero consumo de VRAM de la GPU.

3. **Ollama, KoboldCpp y Qwen2.5 (`qwen2.5:7b`)**
   - **Autores Originales:** [Equipo de Ollama](https://ollama.com/) (Licencia MIT), [LostRuins / Equipo de KoboldCpp](https://github.com/LostRuins/koboldcpp) (AGPL-3.0 / Código Abierto) y [Equipo Qwen / Alibaba Cloud](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) (Apache License 2.0)
   - **Contribución:** Inferencia LLM local acelerada por GPU con salida JSON estructurada (`DECISION_SCHEMA`) y endpoints compatibles con OpenAI (`/v1/chat/completions` y `/v1/audio/speech`).

4. **Personaje y Lore del Juego Base Fallout 4**
   - **Bethesda Game Studios:** Piper Wright, Nat Wright, Diamond City, *Publick Occurrences* y todo el lore y registros del juego base Fallout 4 referenciados a través de `Fallout4.esm` son propiedad de Bethesda Softworks LLC.
