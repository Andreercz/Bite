# Bite! 🎣

A relaxing 2D fishing game made with Python and Pygame.
Every graphic is drawn in code with simple shapes, so there are no image or sound files.

### Features

- **7 locations:** Pond, River, Lake, Ocean, Swamp, Glacier and Volcano, each with its own look and fish
- **63 fish species:** from Common to Mythic, plus a legendary boss at every location
- **Mutations:** rare Golden, Albino and Glowing fish worth up to 8x the normal price
- **Day/night and weather:** some fish only bite at night, in rain or in fog
- **Rod progression:** level every rod up to 100 and unlock 10 skins per rod (up to Gold and Antimatter)
- **Duels:** challengers on the pier, including two almost unbeatable champions
- **Black Market:** shady buyers pay extra for wanted fish
- **Junk and messages in a bottle:** hints, treasure maps and an ongoing story
- **Aquarium:** show off your best fish, decorate the tank and earn entry money from visitors
- **Quests, Fishdex, energy and campfire, autosave**

## Requirements

- Python 3.10 or newer
- Pygame (see `requirements.txt`)

## How to start

```bash
pip install -r requirements.txt
python main.py
```

In PyCharm: open the `Bite!` folder, select a Python interpreter,
install the requirements and run `main.py`.

## Controls

| Key                     | Action                 |
|-------------------------|------------------------|
| Mouse / Arrow Keys      | Navigate menus         |
| Enter / Space / Click   | Select menu button     |
| Hold Space, release     | Charge and cast        |
| Space (on "Bite!")      | Hook the fish          |
| Space (while waiting)   | Reel in                |
| Hold Space (fighting)   | Raise the green bar    |
| I                       | Open / close inventory |
| B                       | Open / close the Black Market, Enter sells to a buyer |
| Click the hut on the water | Open the Black Market |
| C / click the campfire  | Grill fish for energy |
| D / click a challenger  | Answer a duel challenge |
| F11 / Alt+Enter         | Switch fullscreen / window |
| K                       | Rod skins (Tab switches rod, Enter equips) |
| Enter / A (inventory)   | Sell fish / sell all   |
| S                       | Open / close shop (Tab also reaches Tanks and Decor) |
| Tab, Enter, E (shop)    | Switch tab, buy / equip, equip bait |
| F                       | Open / close Fishdex   |
| N                       | Finds & Letters (junk collection, read bottle messages again) |
| A (or pause menu)       | Aquarium (Enter: back to bag, X: sell) |
| T (inventory)           | Put the selected fish into the aquarium |
| M                       | Travel map (unlock and visit locations) |
| Q                       | Show / hide quests     |
| ESC / P                 | Pause / resume         |

## The world

- **Locations:** Pond, River, Lake, Ocean, Swamp, Glacier and Volcano. Unlock new places with
  money on the travel map. Each location has its own look and its own fish.
- **Rod levels:** every rod gains XP with each catch and levels up separately, up to level 100.
  Higher levels raise the chance for Epic, Legendary and especially **Mythic** fish
  (about 10x at level 100) and slightly enlarge the catch bar.
- **Mythic fish:** every location hides one extremely rare Mythic fish. The Star Pearl bait helps.
- **Angler level:** every catch (and every Black Market deal) gives you XP. Your Angler level
  unlocks new rods, backpacks, baits and locations; then you still have to buy them with money.
- **Backpacks:** your inventory is limited (20 fish at the start). Bigger bags hold up to 160 fish.
  When it's full you can't cast until you sell something.
- **Energy:** every cast costs 5 energy. Grill fish at the campfire on the pier to get it back:
  Common 8, Rare 20, Epic 40, Legendary 70, Mythic 100, Boss 120. A tiny bit comes back on its
  own (1 every 8 seconds). Max energy grows with your Angler level.
- **Duels:** now and then a challenger walks down the pier. Accept and he catches a fish first;
  you get 3 catches to land a bigger one (in cm). Win and you get double your stake. Stakes depend
  on the location. You can't travel until the duel is over. Very rarely one of the two champions shows up: **Angelchampion Andre** (black
  hair, rod on his shoulder, with two bikini girls in tow) or **Angelchampion Nico** (blond, blue
  eyes, riding a raptor). They're almost impossible to beat and only duel for huge stakes (at least $10,000). Beat one and you earn a
  **Champion Medal**, shown under "Champions defeated" in the statistics of the pause menu.
- **Rod skins:** every rod has 10 skins. Each one unlocks through a task done WITH THAT ROD
  (e.g. catch 10 Carp with the Bamboo Rod). Unlock all 10 and the rod turns **Gold**.
  Get every rod to Gold to unlock the secret purple **Antimatter** skin for all rods.
- **Black Market:** opens at Angler level 5. Shady buyers want specific fish (sometimes a minimum size) and pay about
  twice the normal price plus extra XP. Offers change every few minutes. More buyers show up at
  Angler level 15 and 30. Fish a buyer wants are marked WANTED in the inventory.
- **Mutated fish:** every catch has a small chance to be mutated: **Golden** (about 2 %, 5x value),
  **Albino** (about 3 %, 3x value) or **Glowing** (about 1 %, only at night, 8x value). Mutated fish
  fight a bit harder. Black Market buyers don't take them. The Fishdex shows which mutations you found.
- **Junk and bottles:** sometimes you pull up junk instead of a fish (Old Boot, Tin Can, Seaweed).
  It's recycled for a dollar or two and added to your collection. Rarely you fish out a
  **Message in a Bottle**: open it to read a hint about a rare fish, a chapter of Marlo's story
  (it continues over several bottles) or a **treasure map**. With a map, a treasure chest
  (money or rare baits) can be caught at that location during your next 8 bites.
  Press N to see your collection and read all letters again. Chances are in `find_data.py`.
- **Aquarium:** instead of selling a fish, put it into your aquarium (inventory, T). Your fish swim
  around in it between the decoration. Every 2 minutes visitors pay entry: the rarer and more
  valuable your fish, the more they pay (mutated fish count a lot). Buy bigger tanks for more
  spots and decoration (plants, rocks, coral, a bubbling treasure chest) for extra entry money
  in the shop. All values are in `aquarium_data.py`.
- **Day and night:** a full day lasts 8 minutes. Some fish only bite at night.
- **Weather:** Sunny, Rain or Fog changes from time to time. Some fish only bite in rain or fog.
  The Fishdex shows which fish need special conditions.

## Tips

- **Perfect cast:** release Space when the power bar is almost full. Fish will bite sooner.
- **Bosses:** every location has a legendary boss fish. It rarely bites and fights hard.
  Better rods and the Golden Lure raise your chances.
- **Quests:** three small quests are always active (top right). Finish them for extra money.

## Saving

Your progress (money, gear, inventory, Fishdex, finds and aquarium) is saved automatically to
`savegame.json` next to the game. Delete this file to start over.

## Project structure

| File          | Content                                          |
|---------------|--------------------------------------------------|
| `main.py`     | Entry point                                      |
| `game.py`     | Window, game loop and state machine              |
| `states.py`   | Game states: main menu, playing, pause           |
| `scene.py`    | Sky, water, pier and the angler                  |
| `fishing.py`  | Casting, bobber, waiting for a bite, reeling in  |
| `minigame.py` | The catch minigame                               |
| `fish_data.py`| Rarities, all fish species and their values      |
| `mutation_data.py` | Mutations (Golden, Albino, Glowing): chances, value, colors |
| `fish_art.py` | Draws the fish from their data                   |
| `find_data.py` | Junk, bottles, treasure: chances, rewards, all bottle messages |
| `finds.py`    | Rolling finds, picking bottle messages, treasure rewards |
| `find_art.py` | Draws junk, bottle, treasure chest and the letter |
| `aquarium_data.py` | Tanks, decoration and visitor entry values |
| `aquarium_art.py` | Draws the tank, decoration and bubbles          |
| `aquarium_window.py` | Aquarium window with swimming fish           |
| `find_window.py` | Find window after reeling in, Finds & Letters window (N) |
| `inventory.py`| Catches, inventory, rolling fish and sizes       |
| `windows.py`  | Catch window and inventory window                |
| `shop.py`     | Shop window: rods, bags, baits, tanks, decoration |
| `shop_data.py`| Rods and baits with prices and effects, rod level values |
| `rod_level.py`| Rod and Angler XP, levels, bonuses and unlocks   |
| `player_data.py` | Player progress: money, inventory, gear, Fishdex |
| `fishdex.py`  | Fishdex window (all species, records, progress)  |
| `save.py`     | Saving and loading as JSON                       |
| `world.py`    | Day/night clock and weather (rain, fog)          |
| `world_data.py` | Locations, sky colors over the day, weather chances |
| `travel.py`   | Travel map window                                |
| `effects.py`  | Water splash particles and floating texts        |
| `quests.py`   | Creating quests, tracking progress, rewards      |
| `quest_data.py` | Quest types, goals and rewards                 |
| `skin_data.py` | All rod skins, their patterns and tasks         |
| `rod_skins.py` | Skin progress and drawing rods with patterns   |
| `skin_window.py` | Rod skins window                             |
| `market.py`   | Black Market offers and selling to buyers        |
| `market_data.py` | Buyers, payment and XP values for the Black Market |
| `market_window.py` | Black Market window                         |
| `campfire.py` | Campfire on the pier (flames, sparks, grilling)  |
| `campfire_window.py` | Campfire window for grilling fish          |
| `duel_data.py` | Challengers, rivals, stakes and duel rules     |
| `duel.py`     | Picking challengers and rolling their fish      |
| `challenger.py` | Challenger figures walking on the pier        |
| `duel_window.py` | Duel window (accept / decline)               |
| `market_stall.py` | Clickable Black Market hut in the scene       |
| `ui.py`       | Fonts, text, buttons and the logo                |
| `settings.py` | Screen size, layout values and colors            |
| `test_bite.py` | Tests, run with `python -m unittest`            |
