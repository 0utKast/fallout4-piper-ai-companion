"""Launch the Publick Occurrences Graphical Lore & Backstory Editor for Piper Wright."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / "bridge"
if str(BRIDGE) not in sys.path:
    sys.path.insert(0, str(BRIDGE))

from lore_editor import open_lore_editor

if __name__ == "__main__":
    win = open_lore_editor()
    win.mainloop()
