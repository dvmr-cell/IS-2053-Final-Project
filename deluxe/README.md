# Rock, Paper, Scissors Adventure — DELUXE

An upgraded version of our final project, added after submission. The submitted
version is unchanged in the final_project folder.

Run it:

    cd deluxe
    python3 game.py

## What's new

**Battles**
- Three enemies, picked at random: Pebble Goblin (4 HP, weak), Clarg'ar
  (6 HP), and Iron Ogre (10 HP, hits harder, +5 bonus gold).
- Each enemy shows its face and a taunt when the battle starts.
- Every round draws your move and the enemy's move side by side (VS).
- Health bars for you and the enemy after every round.

**Endings**
- Buying the crown shows a celebration: confetti, the crown, big
  YOU WIN letters, and a summary of your adventure.
- Dying shows a big red WASTED screen with the enemy's mean face and a laugh.

**Pet Den**
- Every tier has its own egg (plain Common, spotted Uncommon, sparkling
  Rare). Adopting a pet plays a hatching animation.
- New menu option 4: upgrade a pet.
  - Level 1 -> 2: Power Treat, 3 gold
  - Level 2 -> 3: Star Charm, 5 gold
- Higher levels make abilities stronger:

| Pet | Level 1 | Level 2 | Level 3 |
| --- | --- | --- | --- |
| Pebble Pup | +1 damage | +2 | +3 |
| Paper Moth | heals 1 | heals 2 | heals 3 |
| Briar Viper | poison 2 rounds | 3 rounds | 4 rounds |
| Shell Turtle | blocks 2 | blocks 3 | blocks 4 |
| Scout Owl | clue for 1 round | 2 rounds | 3 rounds |
| Echo Fox | +2 combo damage | +3 | +4 |

- Pets show their level as stars: ★☆☆, ★★☆, ★★★.

**Stats**
- The town screen tracks wins, times fled, damage dealt and gold earned.

## Where the code is

- `art.py` (new): all pictures and animations — enemies, move art, eggs,
  health bars, WASTED and YOU WIN screens. `SPEED = 0` turns off pauses.
- `battle_ground.py`: `choose_enemy()`, `record_stat()`, health bars,
  move art, enemy bonus gold, WASTED on defeat.
- `pet_den.py`: `levels` and `power` lists for each pet, `pet_power()`,
  `upgrade_pet()`, egg hatching in `adopt_pet()`.
- `store.py`: the YOU WIN screen when the crown is bought.
- `town.py`: pet stars and adventure stats.
- `game.py`, `game_utils.py`, `constants.py`, `text.py`: unchanged.
