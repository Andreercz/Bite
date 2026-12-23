"""
Tests für Spielstand, Duelle und Schatzkarte. Starten mit: python -m unittest
Der echte Spielstand wird nicht angefasst, alles läuft in einem temporären Ordner.
"""

import os
import tempfile
import unittest
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"   # ohne sichtbares Fenster, muss vor dem Pygame-Import stehen

import market  # noqa: E402
from game import Game  # noqa: E402
from inventory import Catch  # noqa: E402
from player_data import PlayerData  # noqa: E402
from save import load_game, save_game  # noqa: E402
from travel import TravelWindow  # noqa: E402
from world_data import LOCATIONS  # noqa: E402

DUEL = {"challenger": "tom", "stake": 40, "fish_id": "carp", "size": 50.0, "catches_left": 2}


def filled_player():
    """Spielstand, in dem jeder gespeicherte Wert vom Startwert abweicht."""
    player = PlayerData()
    player.money = 1234
    player.unlocked_locations = ["Pond", "River"]
    player.location = "River"
    player.owned_rods = ["bamboo", "carbon"]
    player.rod_id = "carbon"
    player.baits = {"worms": 3}
    player.bait_id = "worms"
    player.rod_xp = {"carbon": 500}
    player.angler_xp = 5000
    player.owned_bags = ["pouch", "basket"]
    player.rod_catches = {"carbon": {"carp": 200}}
    player.check_skins()
    player.rod_skin = {"carbon": "carbon_original"}
    player.energy = 42.5
    player.fullscreen = False
    player.duel = dict(DUEL)
    player.champions_beaten = ["andre"]
    player.inventory.add(Catch("koi", 60.0, 190, "golden"))
    player.fishdex = {"koi": {"count": 2, "record": 60.0, "mutations": ["golden"]}}
    player.junk = {"old_boot": 2}
    player.bottles = 1
    player.treasures = 1
    player.messages = ["map:River"]
    player.treasure_map = {"location": "River", "casts": 4}
    player.aquarium = [Catch("carp", 50.0, 12)]
    player.owned_tanks = ["fishbowl", "small_tank"]
    player.decorations = ["rock"]
    player.visit_timer = 60.0
    player.clock = 30.0
    player.quests[0]["progress"] = 1
    market.fill_market(player)
    return player


class SaveTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "savegame.json"

    def test_everything_survives_saving_and_loading(self):
        player = filled_player()
        saved, start = player.to_dict(), PlayerData().to_dict()
        for key in saved:   # sonst fiele ein beim Laden vergessener Wert nicht auf
            self.assertNotEqual(saved[key], start[key], f"filled_player() must change '{key}'")
        save_game(player, self.path)
        self.assertEqual(load_game(self.path).to_dict(), saved)

    def test_broken_save_is_backed_up(self):
        for text in ("", "[]", '{"player": []}', '{"player": {"inventory": [null]}}'):
            with self.subTest(text=text):
                self.path.write_text(text, encoding="utf-8")
                self.assertEqual(load_game(self.path).inventory.catches, [])
                self.assertEqual(self.path.with_suffix(".bak").read_text(encoding="utf-8"), text)


class PlayTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.game = Game(Path(folder.name) / "savegame.json")
        self.player = self.game.player_data

    def test_no_travel_during_a_duel(self):
        self.player.unlocked_locations.append("River")
        trips = []
        window = TravelWindow(self.player, trips.append)
        river = [loc["name"] for loc in LOCATIONS].index("River")
        self.player.duel = dict(DUEL)
        window._primary(river)
        self.assertEqual(trips, [])
        self.player.duel = None
        window._primary(river)
        self.assertEqual(trips, ["River"])

    def test_leaving_to_menu_ends_only_a_used_up_treasure_map(self):
        play = self.game.states["play"]
        self.player.treasure_map = {"location": "Pond", "casts": 1}
        play.reset()
        self.assertIsNotNone(self.player.treasure_map)
        self.player.treasure_map["casts"] = 0
        play.reset()
        self.assertIsNone(self.player.treasure_map)


if __name__ == "__main__":
    unittest.main()
