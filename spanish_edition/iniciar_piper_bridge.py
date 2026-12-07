"""Lanzador Python Puro para el Puente de IA Local de Piper Wright (Publick Occurrences) [Edición Español].

1. Selecciona automáticamente el mejor entorno local de Python (detectando `.venv` o instalaciones Python 3.10–3.14 con `onnxruntime` / `kokoro-onnx`).
2. Verifica la configuración de Fallout4Custom.ini para el log de Papyrus y evitar pausas al cambiar de ventana.
3. Inicia el servidor puente local HTTP/RAG/Voz en 127.0.0.1:7777.
"""

import glob
import importlib.util
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BRIDGE_DIR = ROOT_DIR / "bridge"
if str(BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(BRIDGE_DIR))


def _ensure_best_python() -> None:
    ver_tag = f"Python{sys.version_info[0]}{sys.version_info[1]}"
    roaming_sp = Path(os.path.expandvars(rf"%APPDATA%\Python\{ver_tag}\site-packages"))
    if roaming_sp.is_dir() and str(roaming_sp) not in sys.path:
        sys.path.append(str(roaming_sp))

    if os.environ.get("PIPER_PYTHON_REEXEC") == "1":
        return

    if importlib.util.find_spec("onnxruntime") is not None:
        return

    cur_exe = Path(sys.executable).resolve()
    candidates: list[Path] = []

    for base in (
        ROOT_DIR,
        BRIDGE_DIR,
        ROOT_DIR.parent,
        ROOT_DIR.parent.parent,
        Path.home() / ".piper_ai_bridge",
        Path.home() / ".lucy_ai_bridge",
        Path.home(),
    ):
        for venv_name in (".venv", "venv", "env", ".env"):
            py_cand = base / venv_name / "Scripts" / "python.exe"
            if py_cand.is_file():
                candidates.append(py_cand)

    try:
        out = subprocess.check_output(["py", "-0p"], text=True, stderr=subprocess.STDOUT, timeout=3)
        for line in out.splitlines():
            parts = line.strip().split()
            if parts:
                maybe_p = Path(parts[-1].strip('"'))
                if maybe_p.is_file() and maybe_p.name.lower().startswith("python"):
                    candidates.append(maybe_p)
    except Exception:
        pass

    for pat in (
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Python\Python*\python.exe"),
        os.path.expandvars(r"%APPDATA%\uv\python\*\python.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\uv\python\*\python.exe"),
        r"C:\Python*\python.exe",
        r"C:\Program Files\Python*\python.exe",
        os.path.expandvars(r"%USERPROFILE%\miniconda3\python.exe"),
        os.path.expandvars(r"%USERPROFILE%\anaconda3\python.exe"),
        os.path.expandvars(r"%USERPROFILE%\miniconda3\envs\*\python.exe"),
    ):
        for matched in glob.glob(pat):
            mp = Path(matched)
            if mp.is_file():
                candidates.append(mp)

    seen: set[Path] = {cur_exe}
    unique_cands: list[Path] = []
    for c in candidates:
        try:
            rc = c.resolve()
        except Exception:
            rc = c
        if rc not in seen:
            seen.add(rc)
            unique_cands.append(c)

    best_with_ort: Path | None = None
    best_compatible: Path | None = None
    cur_is_compatible = (3, 10) <= sys.version_info[:2] <= (3, 14) and struct.calcsize("P") * 8 == 64

    for cand in unique_cands:
        try:
            probe = subprocess.run(
                [
                    str(cand),
                    "-c",
                    "import os, sys, struct, importlib.util; "
                    "sp = os.path.expandvars(f'%APPDATA%\\\\Python\\\\Python{sys.version_info[0]}{sys.version_info[1]}\\\\site-packages'); "
                    "sys.path.append(sp) if os.path.isdir(sp) and sp not in sys.path else None; "
                    "print(int(importlib.util.find_spec('onnxruntime') is not None), "
                    "sys.version_info[0], sys.version_info[1], struct.calcsize('P')*8)",
                ],
                capture_output=True,
                text=True,
                timeout=4,
            )
            if probe.returncode == 0 and probe.stdout.strip():
                has_ort, maj, minor, bits = [int(x) for x in probe.stdout.strip().split()[:4]]
                if has_ort == 1:
                    best_with_ort = cand
                    break
                if best_compatible is None and maj == 3 and 10 <= minor <= 14 and bits == 64:
                    best_compatible = cand
        except Exception:
            continue

    chosen = best_with_ort or (best_compatible if not cur_is_compatible else None)
    if chosen is not None:
        print(f"[Launcher] Cambiando a entorno Python compatible: {chosen}", flush=True)
        os.environ["PIPER_PYTHON_REEXEC"] = "1"
        raise SystemExit(subprocess.call([str(chosen), str(Path(__file__).resolve()), *sys.argv[1:]]))


def main() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    try:
        _ensure_best_python()
        import auto_setup
        import setup_fo4_ini
        import server

        auto_setup.run_first_time_auto_setup(lang="es")
        setup_fo4_ini.ensure_papyrus_trace()
        server.run_server()
    except KeyboardInterrupt:
        print("\n[Launcher] Puente IA de Piper detenido.", flush=True)
    except Exception:
        import traceback

        tb = traceback.format_exc()
        print("\n" + "=" * 72, flush=True)
        print("[Launcher] Error de inicio detectado:", flush=True)
        print(tb, flush=True)
        for log_cand in (
            ROOT_DIR / "bridge_crash.log",
            Path.home() / ".piper_ai_bridge" / "bridge_crash.log",
        ):
            try:
                log_cand.parent.mkdir(parents=True, exist_ok=True)
                log_cand.write_text(tb, encoding="utf-8")
                print(f"[Launcher] Registro completo guardado en: {log_cand}", flush=True)
                break
            except OSError:
                continue
        print("=" * 72, flush=True)
        raise


if __name__ == "__main__":
    main()
