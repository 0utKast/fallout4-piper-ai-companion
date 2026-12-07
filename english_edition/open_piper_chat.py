"""Pure Python Launcher for the Standalone Pip-Boy Chat Window with Piper Wright [English Edition]."""

import sys
from pathlib import Path

BRIDGE_DIR = Path(__file__).resolve().parent / "bridge"
if str(BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(BRIDGE_DIR))

from chat_piper import main


if __name__ == "__main__":
    main()
