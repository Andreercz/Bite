"""
Startpunkt von „Bite!“ – in PyCharm einfach diese Datei ausführen.
"""

import os
import sys

# Begrüßungstext von Pygame in der Konsole ausblenden (muss vor dem Import stehen)
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

from game import Game  # noqa: E402


def enable_dpi_awareness():
    """
    Unter Windows mit Anzeigeskalierung (z. B. 125 %) würde das Fenster sonst
    hochskaliert und unscharf dargestellt.
    """
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass


def main():
    enable_dpi_awareness()
    Game().run()


if __name__ == "__main__":
    main()
