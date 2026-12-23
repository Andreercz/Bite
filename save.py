"""
Speichern und Laden des Spielstands als JSON-Datei.

Die Datei liegt neben dem Spiel (savegame.json). Geschrieben wird erst in eine
temporäre Datei, die dann die alte ersetzt – so bleibt der Spielstand heil,
selbst wenn das Spiel mitten im Speichern beendet wird.
"""

import json
import os
from pathlib import Path

from player_data import PlayerData

SAVE_VERSION = 1
SAVE_PATH = Path(__file__).resolve().parent / "savegame.json"


def serialize(player):
    """Spielstand als JSON-Text."""
    return json.dumps({"version": SAVE_VERSION, "player": player.to_dict()}, indent=2)


def save_game(player, path=SAVE_PATH, last_text=None):
    """
    Schreibt den Spielstand – aber nur, wenn er sich seit `last_text` geändert hat.
    Gibt den aktuellen JSON-Text zurück (für den nächsten Vergleich).
    """
    text = serialize(player)
    if text == last_text:
        return text
    try:
        temp = path.with_suffix(".tmp")
        temp.write_text(text, encoding="utf-8")
        os.replace(temp, path)
    except OSError as error:
        # Speichern fehlgeschlagen (z. B. keine Schreibrechte) – Spiel läuft trotzdem weiter
        print(f"Could not save the game: {error}")
        return last_text
    return text


def load_game(path=SAVE_PATH):
    """
    Lädt den Spielstand. Gibt einen neuen Spielstand zurück, wenn noch keiner
    existiert. Ist die Datei beschädigt, wird sie als .bak gesichert und neu begonnen.
    """
    if not path.exists():
        return PlayerData()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return PlayerData.from_dict(data["player"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        backup = path.with_suffix(".bak")
        os.replace(path, backup)
        print(f"Save file could not be read ({error}). It was moved to {backup.name}.")
        return PlayerData()
