# Piper Wright (Publick Occurrences) — Expansión de Compañera con IA Generativa y Voz 100% Local (Fallout 4 y Fallout 4 VR)

![Versión](https://img.shields.io/badge/Versi%C3%B3n-2.0.11-brightgreen) ![Compatibilidad](https://img.shields.io/badge/Fallout_4-1.10.163_%2B_Next--Gen%2FAE_%2B_VR-blue) ![Licencia](https://img.shields.io/badge/Permisos-100%25_Open_Modding-orange) ![Dependencias](https://img.shields.io/badge/Dependencias-Cero_F4SE_%2F_Cero_CC-success)

Da vida a **Piper Wright** —la intrépida periodista de investigación de Diamond City y fundadora del periódico *Publick Occurrences*— con **diálogo de IA generativa 100% local, síntesis de voz 3D/2D con sincronización labial, Conciencia de Misiones Activas y Objetivos (Juego Base + DLC + Sim Settlements 2 / Heather / Ivy), consulta en vivo a las Wikis de Fallout y SS2 con voz instantánea (`0.00s`) de *«Revisando mis notas»*, percepción en tiempo real de hasta 4 compañeros de escuadrón y sentidos completos del mundo de Fallout 4**, manteniendo **100% intactas todas sus misiones originales, escenas de afinidad y mods de apariencia**.

---

## 🌟 Características Principales (`v2.0.0` — Expansión de Misiones y Mundo Vivo)

1. **Integración 100% No Invasiva con la Piper Oficial (`PiperCompanionAI.esp`)**
   - Conecta un sensor ligero en segundo plano (`PiperCompanionSensorScript`, `v200`) a la Piper original del juego (`0x00002F1F` en `Fallout4.esm`) **sin modificar su registro `NPC_` (`0x00002F1E`) ni su `ACHR`**.
   - **Cero conflictos** con mods de apariencia de Piper, ropa, misiones (*La Historia del Siglo*, *Con piel de cordero*) o diálogos del juego base.
2. **Conciencia de Misiones Activas, Etapas y Convergencia con Ubicación (`quest_awareness.py` + `quest_db.json`)**
   - Detecta tus misiones activas del Pip-Boy (`Quest.IsActive()`, `Quest.GetCurrentStageID()`, `Quest.IsObjectiveDisplayed()` y ubicaciones dinámicas `<Alias=...>`) en las **274 misiones jugables del juego base y DLCs** y en **misiones de mods** (`Sim Settlements 2`, `Heather Casdin`, `Companion Ivy`, etc., escaneadas dinámicamente hasta `350 MB`).
   - Reconoce cuándo llegas al lugar objetivo de tu misión activa (p. ej. llegar a la Planta de Montaje Corvega con *El primer paso* activa), comenta de forma espontánea tus avances (`quest_progress`) y llegadas (`location_arrived`), y te orienta cuando le pides pistas o le preguntas qué hacer ahora por texto (`F8`) o micrófono.
3. **Consulta en Vivo a Fallout Wiki y Wiki Oficial de Sim Settlements 2 + Voz Instantánea (`0.00s`) *«Revisando mis notas»***
   - Si le pides ayuda detallada sobre una misión que aún no está en caché (incluidas las misiones de **Sim Settlements 2** con **Jake**), Piper reproduce al instante (`0.00s`) una frase precalentada (*«Dame un segundo, Azul, déjame revisar mis notas de prensa...»*) mientras consulta **Sim Settlements 2 Wiki** (`wiki.simsettlements2.com`) o **Fallout Wiki** (`fallout.fandom.com`) y guarda el resultado en caché SQLite (`enable_wiki_search = yes`, activable/desactivable con 1 clic en Ajustes).
4. **Reconocimiento de Sim Settlements 2 (`Jake`) y Percepción de Acciones de Escuadrón (4 Ranuras)**
   - Incluye fichas de lore en primera persona, frases en 2.ª persona y presets en el Estudio para **Jake (`Sim Settlements 2`)**, **Heather Casdin**, **Companion Ivy** y **Lucy MacLean**.
   - Monitoriza hasta **4 compañeros simultáneos** (`tagged_companions`) y percibe lo que hace cada uno en ese instante: salud, derribo, contra qué enemigo lucha, arma equipada/desenfundada, sigilo, esprint, servoarmadura, sentado, durmiendo o hablando.
5. **Sentidos Completos del Estado del Mundo de Fallout 4**
   - Sintetiza en tiempo real: **fecha exacta del calendario del juego y festividades** (`GameYear`/`GameMonth`/`GameDay`: Halloween 31 oct., Navidad 25 dic., Gran Guerra 23 oct.), **Modo Supervivencia / Dificultad**, **sub-ubicación exacta y región**, **clima e interior/exterior**, **estado e inventario del jugador** (salud, PA, radiación, chapas, estimulantes, RadAway, horquillas, servoarmadura, sigilo, sobrecarga, allanamiento, con quién hablas, estadísticas de carrera) y **personajes únicos cercanos**.
6. **Base de Datos de Lore + Estudio Desplazable de Personaje, Lore y Prompt**
   - Base SQLite RAG (`piper_personal_and_history.json` + `fallout_universe_lore.json`) + **Estudio de Personaje, Lore y Prompt** (`Editar Lore`) con deslizadores de personalidad, arquetipos en 1 clic, presets de escuadrón (`Heather e Ivy`, `Sim Settlements 2 y Jake`), **Borrar Memoria (Mantener Ediciones)** y **Restablecer Todo de Fábrica**.
4. **HUD Pip-Boy Comms Movible (`F8` o Rueda de Favoritos)**
   - Pulsa **`F8`** en cualquier momento (o usa `[Piper] 0. Chat en Vivo` desde Favoritos) para escribir cualquier pregunta o comentario a Piper.
   - Detecta automáticamente el **Área de Trabajo de Windows (`SPI_GETWORKAREA`)** para no quedar nunca oculto tras la barra de tareas en monitores `1920x1080`, y permite **arrastrar y mover** la ventana a cualquier lugar de la pantalla (guardando la posición en `bridge/state/hud_layout.json`).
5. **Doble Motor Local de IA y Voz (`Ollama` + `KoboldCpp` + `Kokoro-ONNX`)**
   - Compatible con **Ollama (`127.0.0.1:11434`)** y **KoboldCpp (`127.0.0.1:5001`)** para texto, y con **Kokoro-ONNX (`piper_blend`)** y **KoboldCpp TTS (`audio.cpp` / `Qwen3-TTS`)** para síntesis de voz.

---

## 🎙️ Nota Importante sobre la Voz de IA de Piper (Por qué utiliza otra voz)

Al ser Piper Wright un personaje oficial de Fallout 4 interpretado por actrices de doblaje profesionales, **este mod NO incluye ni distribuye clonaciones no autorizadas de la voz original**. Hacerlo vulneraría tanto los derechos de las actrices de voz como nuestra estricta **Política de Modding Abierto (Open Modding Policy)**.

En su lugar, el mod emplea un **sistema híbrido transparente**:
- **Misiones y Diálogos Originales del Juego Base**: Conservan el 100% de la voz oficial de Piper en Fallout 4 sin alteraciones.
- **Nuevas Conversaciones con IA Generativa y Comentarios Dinámicos**: Utilizan nuestro perfil de voz sintética abierta **`piper_blend`** (`70% ef_dora + 30% af_nicole` en español) mediante **Kokoro-ONNX (Apache 2.0)**, ajustado para darle un timbre expresivo de reportera con **permisos 100% abiertos**.
- **Soporte Opcional para KoboldCpp / Qwen3-TTS**: Si utilizas **KoboldCpp** (`tts_backend = koboldcpp` en `bridge/companions/piper/companion.ini`), también puedes conectar cualquier motor TTS local compatible con KoboldCpp.

---

## 🚀 Instalación y Puesta en Marcha Rápida

### Paso 1 — Instala el Plugin en Fallout 4
Copia los dos archivos de `build_out/` a tu carpeta `Fallout 4\Data` (o instala el ZIP con **Mod Organizer 2** / **Vortex**) y activa `PiperCompanionAI.esp`:
- `PiperCompanionAI.esp` (`HEDR v1.0` — compatible con Fallout 4 `1.10.163`, Next-Gen `1.10.980+` y Fallout 4 VR)
- `PiperCompanionAI - Main.ba2` (`BA2 v1`)

### Paso 2 — Elige tu Motor de IA Local (Opción A: Ollama u Opción B: KoboldCpp)
- **Opción A (Por defecto — Ollama)**: Instala [Ollama](https://ollama.com/) y descarga el modelo ligero recomendado:
  ```powershell
  ollama pull qwen2.5:3b
  ```
- **Opción B (Alternativa Todo-en-Uno — KoboldCpp)**: Ejecuta [KoboldCpp](https://github.com/LostRuins/koboldcpp) en `http://127.0.0.1:5001`. En `bridge/companions/piper/companion.ini`, pon `llm_backend = koboldcpp` (o déjalo en `auto`).

### Paso 3 — Inicia el Puente Local de Piper
Antes de jugar (o durante la partida), ejecuta:
```powershell
python iniciar_piper_bridge.py
```
- En la primera ejecución, el puente configura automáticamente `Fallout4Custom.ini` (`bPauseOnAltTab=0` y log de Papyrus), descarga el modelo de voz abierto Kokoro-ONNX (`~85 MB`) si aún no lo tienes y activa el **HUD Pip-Boy Comms**.
- Dentro del juego, recluta a Piper en Diamond City como siempre, pulsa **`F8`** (o usa los objetos `[Piper]` en Favoritos/Ayuda) ¡y conversa con ella libremente!

---

## 📜 Política de Modding Abierto y Compatibilidad
- **100% Autónomo y de Permisos Abiertos**: Puedes estudiar, modificar, traducir y redistribuir libremente este mod citando la autoría.
- **Compatibilidad Universal (`1.10.163` + Next-Gen/AE)**: Cabecera `HEDR v1.0` y archivo `BA2 v1`, sin requisitos de Creation Club ni bloqueos binarios de F4SE.
