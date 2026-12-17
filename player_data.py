"""
Der Spielstand: Geld, Inventar, Ausrüstung, Angler-Level, aktueller Ort, Fischlexikon
und die Angebote auf dem Schwarzmarkt.
Alle Kauf- und Verkaufsregeln liegen hier, die Fenster rufen nur diese Methoden auf.
"""

import duel
import duel_data
import finds
import market
import quests
import rod_level
import rod_skins
import settings as cfg
from aquarium_data import (TANKS, TANK_BY_ID, DECORATION_BY_ID, VISIT_INTERVAL, VISIT_RARITY, VISIT_BOSS,
                           VISIT_VALUE_SHARE)
from find_data import JUNK_BY_ID, BOTTLE, TREASURE, TREASURE_MAP_CASTS
from fish_data import FISH, FISH_BY_ID
from inventory import Inventory, Catch
from market_data import UNLOCK_LEVEL as MARKET_UNLOCK_LEVEL
from mutation_data import MUTATION_BY_ID
from shop_data import RODS, ROD_BY_ID, BAIT_BY_ID, BAGS, BAG_BY_ID
from skin_data import SKINS, SKIN_BY_ID
from world_data import LOCATION_BY_NAME, START_HOUR


class PlayerData:
    def __init__(self):
        self.money = cfg.START_MONEY
        self.inventory = Inventory()
        self.location = cfg.START_LOCATION
        self.owned_rods = [RODS[0]["id"]]
        self.rod_id = RODS[0]["id"]
        self.baits = {}        # Köder-id -> Anzahl
        self.bait_id = None    # ausgerüsteter Köder oder None
        self.rod_xp = {}       # Ruten-id -> gesammelte XP (daraus ergibt sich das Level)
        self.angler_xp = 0     # XP des Spielers -> Angler-Level (schaltet Ausrüstung und Orte frei)
        self.owned_bags = [BAGS[0]["id"]]
        self.rod_catches = {}  # Ruten-id -> {Fisch-id: Anzahl} (für die Skin-Aufgaben)
        self.skins = [s["id"] for s in SKINS if s["challenge"] is None]   # freigeschaltete Skins
        self.rod_skin = {}     # Ruten-id -> ausgerüsteter Skin (fehlt = Original)
        self.energy = float(cfg.ENERGY_MAX)   # jeder Wurf kostet Energie, gebratene Fische geben sie zurück
        self.fullscreen = True                # Anzeige-Einstellung (F11)
        # Laufendes Duell oder None: {"challenger", "stake", "fish_id", "size", "catches_left"}
        self.duel = None
        self.champions_beaten = []   # ids der besiegten Angelchampions (je ein Orden)
        # Fischlexikon: Fisch-id -> {"count": Anzahl Fänge, "record": größte Länge in cm,
        #                           "mutations": ids der schon gefangenen Mutationen}
        self.fishdex = {}
        self.unlocked_locations = [cfg.START_LOCATION]
        # Fundstücke: Müll-id -> Anzahl (Sammlung), gefundene Flaschen und Schätze
        self.junk = {}
        self.bottles = 0
        self.treasures = 0
        self.messages = []        # ids der gelesenen Flaschenpost-Botschaften (älteste zuerst)
        # Laufende Schatzkarte oder None: {"location": Ort, "casts": verbleibende Anbisse}
        self.treasure_map = None
        # Aquarium: ausgestellte Fänge, gekaufte Tanks und Dekorationen, Sekunden bis zum nächsten Eintritt
        self.aquarium = []
        self.owned_tanks = [TANKS[0]["id"]]
        self.decorations = []
        self.visit_timer = VISIT_INTERVAL
        # Eintrittsgelder, die das Spiel noch melden muss (wird nicht gespeichert)
        self.visit_log = []
        self.clock = START_HOUR  # Spielzeit in Stunden (wird von der Szene fortgeschrieben)
        self.quests = []         # aktive Quests (Dictionaries, siehe quests.py)
        # Abgeschlossene Quests, die das Spiel noch anzeigen muss (wird nicht gespeichert)
        self.quest_log = []
        # Angler-Aufstiege, die das Spiel noch melden muss (wird nicht gespeichert)
        self.level_log = []
        quests.fill_quests(self)
        self.market = []         # Angebote der Schwarzmarkt-Händler (siehe market.py)
        market.fill_market(self)

    # --- Orte ---------------------------------------------------------------------

    def unlock_location(self, name):
        location = LOCATION_BY_NAME[name]
        if name in self.unlocked_locations:
            return False, f"The {name} is already unlocked."
        if self.angler_level < location["level"]:
            return False, f"Requires Angler level {location['level']}!"
        if self.money < location["price"]:
            return False, "Not enough money!"
        self.money -= location["price"]
        self.unlocked_locations.append(name)
        return True, f"Unlocked the {name}!"

    # --- Angler-Level und XP -------------------------------------------------------

    @property
    def angler_level(self):
        return rod_level.angler_info(self.angler_xp)[0]

    def add_angler_xp(self, xp):
        """Gibt dem Spieler XP. Gibt das neue Level zurück, falls er aufgestiegen ist, sonst None."""
        old_level = self.angler_level
        self.angler_xp += xp
        new_level = self.angler_level
        if new_level > old_level:
            market.fill_market(self)   # evtl. ist ein neuer Händlerplatz frei geworden
            self.level_log += range(old_level + 1, new_level + 1)
            return new_level
        return None

    def has_level(self, item):
        """Ist das Angler-Level hoch genug für diese Rute / diesen Rucksack / Köder?"""
        return self.angler_level >= item.get("level", 1)

    @property
    def market_unlocked(self):
        """Ist der Schwarzmarkt schon offen?"""
        return self.angler_level >= MARKET_UNLOCK_LEVEL

    # --- Rucksack -----------------------------------------------------------------

    @property
    def capacity(self):
        """So viele Fische passen ins Inventar (größter gekaufter Rucksack)."""
        return max(BAG_BY_ID[b]["capacity"] for b in self.owned_bags)

    @property
    def bag_full(self):
        return len(self.inventory) >= self.capacity

    def buy_bag(self, bag_id):
        bag = BAG_BY_ID[bag_id]
        if bag_id in self.owned_bags:
            return False, "You already own this bag."
        if not self.has_level(bag):
            return False, f"Requires Angler level {bag['level']}!"
        if self.money < bag["price"]:
            return False, "Not enough money!"
        self.money -= bag["price"]
        self.owned_bags.append(bag_id)
        return True, f"Bought the {bag['name']}! You can now carry {self.capacity} fish."

    # --- Schwarzmarkt ----------------------------------------------------------------

    def sell_to_trader(self, index):
        """
        Verkauft einen passenden Fisch an den Händler `index` (den mit dem niedrigsten
        normalen Wert, damit die besten Fänge übrig bleiben).
        Gibt (Erfolg, Meldung, neues Angler-Level oder None) zurück.
        """
        offer = self.market[index]
        matches = market.matching_catches(self, offer)
        if not matches:
            return False, "You don't have a matching fish.", None
        catch = min(matches, key=lambda c: c.value)
        self.inventory.remove(catch)
        self.money += offer["money"]
        self.quest_log += quests.on_sell(self, offer["money"])
        level_up = self.add_angler_xp(offer["xp"])
        self.market[index] = market.new_offer(self)
        return True, f"Sold {catch.name} for ${offer['money']} and {offer['xp']} XP!", level_up

    # --- Energie und Lagerfeuer -------------------------------------------------------

    @property
    def max_energy(self):
        return cfg.ENERGY_MAX + cfg.ENERGY_PER_LEVEL * (self.angler_level - 1)

    @property
    def can_cast(self):
        return self.energy >= cfg.CAST_ENERGY

    def use_cast_energy(self):
        self.energy = max(0.0, self.energy - cfg.CAST_ENERGY)

    def regen_energy(self, dt):
        """Langsame Notreserve, damit man nie ganz ohne Energie und ohne Fisch festsitzt."""
        self.energy = min(self.max_energy, self.energy + dt / cfg.ENERGY_REGEN_TIME)

    @staticmethod
    def cook_energy(fish):
        """So viel Energie gibt dieser Fisch gebraten."""
        return cfg.BOSS_COOK_ENERGY if fish.get("boss") else cfg.COOK_ENERGY[fish["rarity"]]

    def cook(self, catch):
        """Brät einen Fang am Lagerfeuer. Gibt (Erfolg, Meldung) zurück."""
        if self.energy >= self.max_energy:
            return False, "You're full of energy already!"
        gained = min(self.cook_energy(catch.fish), self.max_energy - self.energy)
        self.inventory.remove(catch)
        self.energy += gained
        return True, f"Ate a grilled {catch.name}: +{round(gained)} energy!"

    # --- Duelle -----------------------------------------------------------------------

    def start_duel(self, challenger, stake, is_night=False, weather="Sunny"):
        """
        Nimmt ein Duell an: Einsatz wird abgezogen, der Herausforderer fängt seinen Fisch.
        Gibt (Erfolg, Meldung) zurück.
        """
        if self.duel is not None:
            return False, "You're already in a duel!"
        if self.money < stake:
            return False, "Not enough money for this stake!"
        fish, size = duel.roll_challenger_fish(challenger, self.location, is_night, weather)
        self.money -= stake
        self.duel = {"challenger": challenger["id"], "stake": stake, "fish_id": fish["id"], "size": size,
                     "catches_left": duel_data.DUEL_CATCHES}
        return True, f"{challenger['name']} caught a {fish['name']}: {size:.1f} cm! Beat it!"

    def duel_catch(self, catch):
        """
        Wertet einen Fang im laufenden Duell aus.
        Gibt "win", "lose", "continue" oder None (kein Duell) zurück.
        """
        if self.duel is None:
            return None
        self.duel["catches_left"] -= 1
        if catch.size > self.duel["size"]:
            self.money += self.duel["stake"] * duel_data.WIN_FACTOR
            champion = duel_data.CHALLENGER_BY_ID[self.duel["challenger"]]
            if champion.get("rival") and champion["id"] not in self.champions_beaten:
                self.champions_beaten.append(champion["id"])   # Orden!
            return "win"
        return "lose" if self.duel["catches_left"] <= 0 else "continue"

    # --- Ruten-Skins ------------------------------------------------------------------

    def skin(self, rod_id=None):
        """Ausgerüsteter Skin einer Rute (Standard: der ausgerüsteten)."""
        rod_id = rod_id or self.rod_id
        return SKIN_BY_ID[self.rod_skin.get(rod_id, f"{rod_id}_original")]

    def count_rod_catch(self, fish):
        """
        Zählt einen Fang für die ausgerüstete Rute und schaltet erfüllte Skins frei.
        Gibt die Liste der neu freigeschalteten Skins zurück.
        """
        caught = self.rod_catches.setdefault(self.rod_id, {})
        caught[fish["id"]] = caught.get(fish["id"], 0) + 1
        return self.check_skins()

    def check_skins(self):
        """Schaltet alle Skins frei, deren Aufgabe erfüllt ist (Gold und Antimaterie zuletzt)."""
        unlocked = []
        for skin in SKINS:   # Reihenfolge in SKINS: normale Skins vor Gold, Antimaterie ganz am Ende
            if skin["id"] in self.skins:
                continue
            current, goal = rod_skins.progress(self, skin)
            if current >= goal:
                self.skins.append(skin["id"])
                unlocked.append(skin)
        # Gold kann erst nach den anderen Skins dieser Rute erfüllt sein – deshalb noch eine Runde
        if unlocked:
            unlocked += self.check_skins()
        return unlocked

    def equip_skin(self, rod_id, skin_id):
        skin = SKIN_BY_ID[skin_id]
        if skin_id not in self.skins:
            return False, "This skin is still locked."
        if skin["rod"] not in (rod_id, None):
            return False, "This skin doesn't fit this rod."
        self.rod_skin[rod_id] = skin_id
        return True, f"Equipped {skin['name']} on the {ROD_BY_ID[rod_id]['name']}."

    # --- Fundstücke: Müll, Flaschenpost, Schätze --------------------------------------

    def roll_find(self):
        """
        Beim Anbiss: beißt statt eines Fisches ein Fundstück an? Liegt am aktuellen Ort ein Schatz,
        verbraucht jeder Anbiss hier einen der Würfe auf der Schatzkarte.
        Gibt die id des Fundstücks oder None zurück.
        """
        treasure = self.treasure_map
        here = treasure is not None and treasure["location"] == self.location
        if here:
            treasure["casts"] -= 1
        return finds.roll_find(here, here and treasure["casts"] <= 0)

    def treasure_escaped(self):
        """
        Der Schatz ist vom Haken gerutscht. War es der letzte Wurf, ist die Karte verbraucht.
        Gibt True zurück, wenn der Schatz damit endgültig verloren ist.
        """
        if self.treasure_map is not None and self.treasure_map["casts"] <= 0:
            self.treasure_map = None
            return True
        return False

    def collect_find(self, find_id):
        """
        Verbucht ein gefangenes Fundstück. Gibt ein Dictionary für das Fundfenster zurück:
        {"find": id, "money": $, "bait": (id, Anzahl) oder None, "message": id oder None, "count": Anzahl}
        """
        result = {"find": find_id, "money": 0, "bait": None, "message": None, "count": 0}
        if find_id == BOTTLE["id"]:
            self.bottles += 1
            message_id = finds.pick_message(self)
            self.messages.append(message_id)
            if message_id.startswith("map:"):
                self.treasure_map = {"location": self.location, "casts": TREASURE_MAP_CASTS}
            result.update(message=message_id, count=self.bottles)
        elif find_id == TREASURE["id"]:
            self.treasures += 1
            self.treasure_map = None
            reward = finds.roll_treasure(self.location)
            if reward[0] == "money":
                self.money += reward[1]
                result["money"] = reward[1]
            else:
                _, bait_id, amount = reward
                self.baits[bait_id] = self.baits.get(bait_id, 0) + amount
                result["bait"] = (bait_id, amount)
            result["count"] = self.treasures
        else:
            # Müll wird gesammelt und gleich für ein paar Cent recycelt
            junk = JUNK_BY_ID[find_id]
            self.junk[find_id] = self.junk.get(find_id, 0) + 1
            self.money += junk["value"]
            result.update(money=junk["value"], count=self.junk[find_id])
        return result

    # --- Aquarium ------------------------------------------------------------------

    @property
    def tank_capacity(self):
        """So viele Fische passen ins Aquarium (größter gekaufter Tank)."""
        return max(TANK_BY_ID[t]["capacity"] for t in self.owned_tanks)

    @property
    def tank(self):
        """Der größte gekaufte Tank (danach richtet sich das Aussehen)."""
        return max((TANK_BY_ID[t] for t in self.owned_tanks), key=lambda t: t["capacity"])

    @property
    def aquarium_full(self):
        return len(self.aquarium) >= self.tank_capacity

    def to_aquarium(self, catch):
        """Setzt einen Fang aus dem Inventar ins Aquarium. Gibt (Erfolg, Meldung) zurück."""
        if self.aquarium_full:
            return False, "Your aquarium is full! Buy a bigger tank in the shop."
        self.inventory.remove(catch)
        self.aquarium.append(catch)
        return True, f"{catch.name} now lives in your aquarium!"

    def from_aquarium(self, catch):
        """Holt einen Fisch aus dem Aquarium zurück in den Rucksack. Gibt (Erfolg, Meldung) zurück."""
        if self.bag_full:
            return False, "Your backpack is full!"
        self.aquarium.remove(catch)
        self.inventory.add(catch)
        return True, f"Put {catch.name} back into your backpack."

    def sell_from_aquarium(self, catch):
        """Verkauft einen Fisch direkt aus dem Aquarium und gibt den Erlös zurück."""
        self.aquarium.remove(catch)
        self.money += catch.value
        self.quest_log += quests.on_sell(self, catch.value)
        return catch.value

    def buy_tank(self, tank_id):
        tank = TANK_BY_ID[tank_id]
        if tank_id in self.owned_tanks:
            return False, "You already own this tank."
        if not self.has_level(tank):
            return False, f"Requires Angler level {tank['level']}!"
        if self.money < tank["price"]:
            return False, "Not enough money!"
        self.money -= tank["price"]
        self.owned_tanks.append(tank_id)
        return True, f"Bought the {tank['name']}! Your aquarium now has {self.tank_capacity} spots."

    def buy_decoration(self, decoration_id):
        decoration = DECORATION_BY_ID[decoration_id]
        if decoration_id in self.decorations:
            return False, "Already in your aquarium."
        if not self.has_level(decoration):
            return False, f"Requires Angler level {decoration['level']}!"
        if self.money < decoration["price"]:
            return False, "Not enough money!"
        self.money -= decoration["price"]
        self.decorations.append(decoration_id)
        return True, f"Placed the {decoration['name']} in your aquarium!"

    @property
    def decoration_bonus(self):
        """Zusätzliches Eintrittsgeld durch Dekoration (0.25 = +25 %)."""
        return sum(DECORATION_BY_ID[d]["bonus"] for d in self.decorations)

    @staticmethod
    def visit_value(catch):
        """So viel Eintritt bringt ein einzelner ausgestellter Fisch pro Besuch (ohne Dekoration)."""
        fish = catch.fish
        base = VISIT_BOSS if fish.get("boss") else VISIT_RARITY[fish["rarity"]]
        return base + catch.value * VISIT_VALUE_SHARE

    @property
    def visit_income(self):
        """Eintritt aller Besucher pro Besuch: hängt von Seltenheit und Wert der Fische und der Dekoration ab."""
        total = sum(self.visit_value(c) for c in self.aquarium)
        return round(total * (1 + self.decoration_bonus))

    def update_aquarium(self, dt):
        """Alle paar Minuten zahlen die Besucher Eintritt (nur, wenn Fische ausgestellt sind)."""
        if not self.aquarium:
            self.visit_timer = VISIT_INTERVAL
            return
        self.visit_timer -= dt
        if self.visit_timer <= 0:
            self.visit_timer += VISIT_INTERVAL
            income = self.visit_income
            self.money += income
            self.visit_log.append(income)

    # --- Fischlexikon -------------------------------------------------------------

    def register_catch(self, catch):
        """
        Trägt einen Fang ins Lexikon ein (samt Mutation).
        Gibt (neue Art?, neuer Größenrekord?) zurück.
        """
        entry = self.fishdex.setdefault(catch.fish_id, {"count": 0, "record": 0.0, "mutations": []})
        is_new = entry["count"] == 0
        is_record = not is_new and catch.size > entry["record"]
        entry["count"] += 1
        entry["record"] = max(entry["record"], catch.size)
        if catch.mutation and catch.mutation not in entry["mutations"]:
            entry["mutations"].append(catch.mutation)
        return is_new, is_record

    @property
    def discovered(self):
        """Anzahl der bereits gefangenen Fischarten."""
        return sum(1 for fish in FISH if fish["id"] in self.fishdex)

    # --- Speichern und Laden -------------------------------------------------------

    def to_dict(self):
        """Alles, was gespeichert werden muss, als JSON-taugliches Dictionary."""
        return {
            "money": self.money,
            "location": self.location,
            "owned_rods": self.owned_rods,
            "rod_id": self.rod_id,
            "baits": self.baits,
            "bait_id": self.bait_id,
            "rod_xp": self.rod_xp,
            "angler_xp": self.angler_xp,
            "owned_bags": self.owned_bags,
            "rod_catches": self.rod_catches,
            "skins": self.skins,
            "rod_skin": self.rod_skin,
            "energy": round(self.energy, 1),
            "fullscreen": self.fullscreen,
            "duel": self.duel,
            "champions_beaten": self.champions_beaten,
            "market": [{**o, "time_left": round(o["time_left"], 1)} for o in self.market],
            "inventory": [catch.to_dict() for catch in self.inventory.catches],
            "fishdex": self.fishdex,
            "unlocked_locations": self.unlocked_locations,
            "junk": self.junk,
            "bottles": self.bottles,
            "treasures": self.treasures,
            "messages": self.messages,
            "treasure_map": self.treasure_map,
            "aquarium": [catch.to_dict() for catch in self.aquarium],
            "owned_tanks": self.owned_tanks,
            "decorations": self.decorations,
            "visit_timer": round(self.visit_timer),
            "clock": round(self.clock, 3),
            "quests": self.quests,
        }

    @classmethod
    def from_dict(cls, data):
        """
        Baut einen Spielstand aus gespeicherten Daten. Unbekannte Einträge
        (z. B. weil ein Fisch aus fish_data.py entfernt wurde) werden übersprungen,
        damit ein alter Spielstand nach dem Anpassen der Daten weiter funktioniert.
        """
        player = cls()
        player.money = int(data.get("money", player.money))
        player.clock = float(data.get("clock", player.clock))
        unlocked = [n for n in data.get("unlocked_locations", []) if n in LOCATION_BY_NAME]
        player.unlocked_locations = unlocked or player.unlocked_locations
        location = data.get("location")
        player.location = location if location in player.unlocked_locations else player.unlocked_locations[0]

        player.owned_rods = [r for r in data.get("owned_rods", []) if r in ROD_BY_ID] or player.owned_rods
        player.rod_xp = {r: int(xp) for r, xp in data.get("rod_xp", {}).items() if r in ROD_BY_ID and int(xp) > 0}
        player.angler_xp = max(0, int(data.get("angler_xp", 0)))
        player.owned_bags = [b for b in data.get("owned_bags", []) if b in BAG_BY_ID] or player.owned_bags
        player.rod_catches = {r: {f: int(n) for f, n in fish.items() if f in FISH_BY_ID}
                              for r, fish in data.get("rod_catches", {}).items() if r in ROD_BY_ID}
        player.skins = list(dict.fromkeys(player.skins + [s for s in data.get("skins", []) if s in SKIN_BY_ID]))
        player.rod_skin = {r: s for r, s in data.get("rod_skin", {}).items()
                           if r in ROD_BY_ID and s in player.skins and SKIN_BY_ID[s]["rod"] in (r, None)}
        player.fullscreen = bool(data.get("fullscreen", True))
        saved_duel = data.get("duel")
        if (isinstance(saved_duel, dict) and saved_duel.get("challenger") in duel_data.CHALLENGER_BY_ID
                and saved_duel.get("fish_id") in FISH_BY_ID
                and all(k in saved_duel for k in ("stake", "size", "catches_left"))):
            player.duel = saved_duel
        player.champions_beaten = [c for c in data.get("champions_beaten", [])
                                   if c in duel_data.CHALLENGER_BY_ID and duel_data.CHALLENGER_BY_ID[c].get("rival")]
        rod_id = data.get("rod_id")
        player.rod_id = rod_id if rod_id in player.owned_rods else player.owned_rods[0]

        player.baits = {b: int(n) for b, n in data.get("baits", {}).items() if b in BAIT_BY_ID and int(n) > 0}
        bait_id = data.get("bait_id")
        player.bait_id = bait_id if bait_id in player.baits else None

        for item in data.get("inventory", []):
            if item.get("fish_id") in FISH_BY_ID:
                player.inventory.add(Catch.from_dict(item))

        for fish_id, entry in data.get("fishdex", {}).items():
            if fish_id in FISH_BY_ID:
                # "mutations" fehlt in älteren Spielständen
                mutations = [m for m in entry.get("mutations", []) if m in MUTATION_BY_ID]
                player.fishdex[fish_id] = {"count": int(entry["count"]), "record": float(entry["record"]),
                                           "mutations": list(dict.fromkeys(mutations))}

        # Fundstücke – fehlen in älteren Spielständen
        player.junk = {j: int(n) for j, n in data.get("junk", {}).items() if j in JUNK_BY_ID and int(n) > 0}
        player.bottles = max(0, int(data.get("bottles", 0)))
        player.treasures = max(0, int(data.get("treasures", 0)))
        player.messages = [m for m in data.get("messages", []) if finds.is_valid_message(m, LOCATION_BY_NAME)]
        saved_map = data.get("treasure_map")
        if (isinstance(saved_map, dict) and saved_map.get("location") in player.unlocked_locations
                and int(saved_map.get("casts", 0)) > 0):
            player.treasure_map = {"location": saved_map["location"], "casts": int(saved_map["casts"])}

        # Aquarium – fehlt in älteren Spielständen
        player.owned_tanks = [t for t in data.get("owned_tanks", []) if t in TANK_BY_ID] or player.owned_tanks
        player.decorations = list(dict.fromkeys(d for d in data.get("decorations", []) if d in DECORATION_BY_ID))
        for item in data.get("aquarium", []):
            if item.get("fish_id") in FISH_BY_ID:
                player.aquarium.append(Catch.from_dict(item))
        player.visit_timer = max(1.0, min(VISIT_INTERVAL, float(data.get("visit_timer", VISIT_INTERVAL))))

        player.quests = [q for q in data.get("quests", []) if quests.is_valid(q)]
        quests.fill_quests(player)
        # Energie erst hier, weil die maximale Energie vom Angler-Level abhängt
        player.energy = max(0.0, min(player.max_energy, float(data.get("energy", player.max_energy))))
        player.market = [o for o in data.get("market", []) if market.is_valid(o)]
        player.market = player.market[:market.slot_count(player.angler_level)]
        market.fill_market(player)
        return player

    # --- Ausrüstung ---------------------------------------------------------------

    @property
    def rod(self):
        return ROD_BY_ID[self.rod_id]

    def rod_level(self, rod_id=None):
        """Level einer Rute (Standard: die ausgerüstete)."""
        return rod_level.level_info(self.rod_xp.get(rod_id or self.rod_id, 0))[0]

    @property
    def fishing_rod(self):
        """Die ausgerüstete Rute samt Level-Boni – damit wird geangelt."""
        return rod_level.leveled_rod(self.rod, self.rod_level())

    def add_rod_xp(self, fish):
        """
        Gibt der ausgerüsteten Rute XP für einen Fang.
        Gibt (erhaltene XP, neues Level oder None, falls kein Aufstieg) zurück.
        """
        old_level = self.rod_level()
        xp = rod_level.catch_xp(fish)
        self.rod_xp[self.rod_id] = self.rod_xp.get(self.rod_id, 0) + xp
        new_level = self.rod_level()
        return xp, (new_level if new_level > old_level else None)

    @property
    def bait(self):
        return BAIT_BY_ID[self.bait_id] if self.bait_id else None

    # --- Verkaufen ----------------------------------------------------------------

    def sell(self, catch):
        """Verkauft einen Fang und gibt den Erlös zurück."""
        self.inventory.remove(catch)
        self.money += catch.value
        self.quest_log += quests.on_sell(self, catch.value)
        return catch.value

    def sell_all(self):
        """Verkauft alle Fänge und gibt den Gesamterlös zurück."""
        total = self.inventory.total_value
        self.inventory.catches.clear()
        self.money += total
        self.quest_log += quests.on_sell(self, total)
        return total

    # --- Kaufen -------------------------------------------------------------------
    # Die Methoden geben (Erfolg, Meldung) zurück, die Meldung zeigt der Laden an.

    def buy_rod(self, rod_id):
        rod = ROD_BY_ID[rod_id]
        if rod_id in self.owned_rods:
            return False, "You already own this rod."
        if not self.has_level(rod):
            return False, f"Requires Angler level {rod['level']}!"
        if self.money < rod["price"]:
            return False, "Not enough money!"
        self.money -= rod["price"]
        self.owned_rods.append(rod_id)
        self.rod_id = rod_id  # neue Rute gleich ausrüsten
        return True, f"Bought the {rod['name']}!"

    def equip_rod(self, rod_id):
        if rod_id in self.owned_rods:
            self.rod_id = rod_id
            return True, f"Equipped the {ROD_BY_ID[rod_id]['name']}."
        return False, "You don't own this rod."

    def buy_bait(self, bait_id):
        bait = BAIT_BY_ID[bait_id]
        if not self.has_level(bait):
            return False, f"Requires Angler level {bait['level']}!"
        if self.money < bait["price"]:
            return False, "Not enough money!"
        self.money -= bait["price"]
        self.baits[bait_id] = self.baits.get(bait_id, 0) + bait["amount"]
        if self.bait_id is None:
            self.bait_id = bait_id  # erster Köder wird automatisch ausgerüstet
        return True, f"Bought {bait['amount']}x {bait['name']}!"

    def toggle_bait(self, bait_id):
        """Köder aus- oder abrüsten."""
        name = BAIT_BY_ID[bait_id]["name"]
        if self.bait_id == bait_id:
            self.bait_id = None
            return True, f"Unequipped {name}."
        if self.baits.get(bait_id, 0) <= 0:
            return False, f"You have no {name}."
        self.bait_id = bait_id
        return True, f"Equipped {name}."

    def use_bait(self):
        """
        Verbraucht einen Köder (beim Anbiss). Gibt den Namen zurück, falls der
        Köder dadurch aufgebraucht ist, sonst None.
        """
        if self.bait_id is None:
            return None
        self.baits[self.bait_id] -= 1
        if self.baits[self.bait_id] <= 0:
            name = self.bait["name"]
            del self.baits[self.bait_id]
            self.bait_id = None
            return name
        return None
