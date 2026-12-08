# ============================================================
# BOUNTY FEATURE: THE PET DEN
# ------------------------------------------------------------
# Players spend gold in the Pet Den to adopt a random pet from a
# rarity tier. The equipped pet helps once per battle (or, for
# Briar Viper, whenever Scissors wins).
#
# This file has three parts:
#   1. PET_CATALOG       - every pet, its price tier, art, and ability
#   2. Pet Den menus     - viewing, adopting, and switching pets
#   3. Battle abilities  - small functions battle_ground.py calls
#
# Pet information is stored on the Player object:
#   player.owned_pets   -> list of pet names the player owns
#   player.equipped_pet -> name of the pet helping in battle (or None)
#   player.pet_battle   -> dictionary of temporary effects for the
#                          current battle (reset at the start of each battle)
#   player.pet_levels   -> DELUXE: {pet name: level 1, 2, or 3}
#
# DELUXE: pets hatch from eggs, and Upgrade Items raise a pet
# from level 1 to level 3. Each pet's "power" list holds the
# number its ability uses at levels 1, 2, and 3.
# ============================================================

import random

from game_utils import Player, Enemy
from constants import RPS_MAP, CROWN_PRICE
from colors import color, RED, GREEN, YELLOW, BLUE, MAGENTA, GRAY, WHITE, BOLD, banner
from art import hatch_animation, show_egg, stars, pause


#######################################################
# 1. PET CATALOG
#######################################################

# Each tier has a price, a display color, and a list of pets.
# To add a new pet, add one dictionary to a tier's "pets" list
# and (if it has a new ability) one small check in the
# battle-ability functions below.
PET_CATALOG = {
    "1": {
        "tier": "Common",
        "price": 2,
        "color": WHITE,
        "pets": [
            {
                "name": "Pebble Pup",
                "levels": [
                    "Adds 1 damage on your first Rock win each battle.",
                    "Adds 2 damage on your first Rock win each battle.",
                    "Adds 3 damage on your first Rock win each battle.",
                ],
                "power": [1, 2, 3],
                "portrait": r"""
    __
   (oo\____
    \_    _)
     (_)(_)""",
            },
            {
                "name": "Paper Moth",
                "levels": [
                    "Heals 1 HP on your first Paper tie each battle (up to max health).",
                    "Heals 2 HP on your first Paper tie each battle (up to max health).",
                    "Heals 3 HP on your first Paper tie each battle (up to max health).",
                ],
                "power": [1, 2, 3],
                "portrait": r"""
  /\    /\
 (  \  /  )
  \  oo  /
  /_/||\_\ """,
            },
        ],
    },
    "2": {
        "tier": "Uncommon",
        "price": 4,
        "color": GREEN,
        "pets": [
            {
                "name": "Briar Viper",
                "levels": [
                    "When Scissors wins, poisons the enemy: 1 damage after each of the next 2 rounds. Another Scissors win refreshes it.",
                    "When Scissors wins, poisons the enemy: 1 damage after each of the next 3 rounds. Another Scissors win refreshes it.",
                    "When Scissors wins, poisons the enemy: 1 damage after each of the next 4 rounds. Another Scissors win refreshes it.",
                ],
                "power": [2, 3, 4],
                "portrait": r"""
    __
   (oo)~
    \ \__
     \___>~""",
            },
            {
                "name": "Shell Turtle",
                "levels": [
                    "Blocks up to 2 incoming damage on your first lost round each battle.",
                    "Blocks up to 3 incoming damage on your first lost round each battle.",
                    "Blocks up to 4 incoming damage on your first lost round each battle.",
                ],
                "power": [2, 3, 4],
                "portrait": r"""
      ____
   _ /####\
  (o)######)
     ^^  ^^""",
            },
        ],
    },
    "3": {
        "tier": "Rare",
        "price": 6,
        "color": BLUE,
        "pets": [
            {
                "name": "Scout Owl",
                "levels": [
                    "Before your first move each battle, reveals one move the enemy will NOT play.",
                    "Before each of your first 2 moves each battle, reveals one move the enemy will NOT play.",
                    "Before each of your first 3 moves each battle, reveals one move the enemy will NOT play.",
                ],
                "power": [1, 2, 3],
                "portrait": r"""
   ,___,
   (O,O)
   /)_)
    "" """,
            },
            {
                "name": "Echo Fox",
                "levels": [
                    "Win two rounds in a row with different moves: +2 bonus damage on the second win (once per battle).",
                    "Win two rounds in a row with different moves: +3 bonus damage on the second win (once per battle).",
                    "Win two rounds in a row with different moves: +4 bonus damage on the second win (once per battle).",
                ],
                "power": [2, 3, 4],
                "portrait": r"""
  /\   /\
  \ \_/ /
  ( o o )
   \ v /~~""",
            },
        ],
    },
}

# The town menu choice that opens the Pet Den.
PET_DEN_CHOICE = "4"

PET_DEN_MENU = """\
Enter "1" to see all pets and their abilities
Enter "2" to adopt a pet (hatch an egg!)
Enter "3" to switch your companion
Enter "4" to upgrade a pet
Enter "5" to leave the Pet Den

"""

VALID_PET_DEN_CHOICES = ["1", "2", "3", "4", "5"]

# DELUXE: the items that level a pet up.
# Key = the level the pet reaches after using the item.
UPGRADE_ITEMS = {
    2: {"item": "Power Treat", "price": 3},
    3: {"item": "Star Charm", "price": 5},
}
MAX_PET_LEVEL = 3

UPGRADE_YES_NO = """\
Enter "1" to use it
Enter "2" to keep your gold

"""

YES_NO_MESSAGE = """\
Enter "1" to adopt
Enter "2" to keep your gold

"""


#######################################################
# HELPERS FOR PET OWNERSHIP
#######################################################

def get_owned_pets(player: Player) -> list[str]:
    """
    Return the list of pet names the player owns.

    The Player class (in a provided file we may not modify)
    has no pet attribute, so a player who never adopted a pet
    simply has an empty list. This function only READS.
    """
    return getattr(player, "owned_pets", [])


def get_equipped_pet(player: Player):
    """Return the name of the equipped pet, or None if there isn't one."""
    return getattr(player, "equipped_pet", None)


def get_unowned_pets(player: Player, tier_choice: str) -> list[dict]:
    """Return the pets in a tier that the player does not own yet."""
    owned = get_owned_pets(player)
    unowned = []
    for pet in PET_CATALOG[tier_choice]["pets"]:
        if pet["name"] not in owned:
            unowned.append(pet)
    return unowned


def find_pet(pet_name: str) -> dict:
    """Look up a pet's dictionary in PET_CATALOG by its name."""
    for tier_info in PET_CATALOG.values():
        for pet in tier_info["pets"]:
            if pet["name"] == pet_name:
                return pet
    return {}


def find_tier(pet_name: str) -> dict:
    """Look up the tier dictionary (name, price, color) a pet belongs to."""
    for tier_info in PET_CATALOG.values():
        for pet in tier_info["pets"]:
            if pet["name"] == pet_name:
                return tier_info
    return {}


def get_pet_level(player: Player, pet_name: str) -> int:
    """DELUXE: a pet's level (1, 2, or 3). New pets start at level 1."""
    return getattr(player, "pet_levels", {}).get(pet_name, 1)


def pet_power(player: Player, pet_name: str) -> int:
    """
    DELUXE: the number a pet's ability uses at its current level.
    Example: Shell Turtle's power is [2, 3, 4], so a level 2
    Turtle blocks up to 3 damage.
    """
    level = get_pet_level(player, pet_name)
    return find_pet(pet_name)["power"][level - 1]


def show_pet(pet: dict, tier_color: str, level: int = 1, owned: bool = False):
    """Print one pet's portrait (in its tier's color), name, level, and ability."""
    print(color(pet["portrait"], tier_color))
    name = color(pet["name"], tier_color + BOLD)
    if owned:
        name += f"  {stars(level)}"
    print(f"{name}: {pet['levels'][level - 1]}")


#######################################################
# 2. PET DEN MENUS
#######################################################

def show_catalog(player: Player):
    """Show every pet, grouped by tier, before the player spends gold."""
    owned = get_owned_pets(player)
    equipped = get_equipped_pet(player)

    for tier_info in PET_CATALOG.values():
        print(color(f"\n===== {tier_info['tier'].upper()} EGG - {tier_info['price']} gold =====", tier_info["color"] + BOLD))
        show_egg(tier_info["tier"], 0)

        for pet in tier_info["pets"]:
            is_owned = pet["name"] in owned
            show_pet(pet, tier_info["color"], get_pet_level(player, pet["name"]), is_owned)

            if pet["name"] == equipped:
                print(color("  (owned - equipped)", MAGENTA))
            elif pet["name"] in owned:
                print(color("  (owned)", GRAY))


def adopt_pet(player: Player):
    """
    Let the player pick a tier and adopt a random pet they don't own.

    Gold is only charged after every check passes and the player
    confirms, so cancelling or failing never costs anything.
    """
    # Build the tier menu, showing how many pets are left in each tier.
    print("\nWhich kind of pet would you like to adopt?")
    for choice, tier_info in PET_CATALOG.items():
        pets_left = len(get_unowned_pets(player, choice))
        if pets_left == 0:
            status = color("SOLD OUT", RED)
        else:
            status = f"{pets_left} left"
        tier_name = color(tier_info["tier"], tier_info["color"] + BOLD)
        print(f'Enter "{choice}" for {tier_name} - {color(tier_info["price"], YELLOW)} gold ({status})')
    print('Enter "4" to go back\n')

    tier_choice = input()
    while tier_choice not in ["1", "2", "3", "4"]:
        tier_choice = input('Sorry, please enter "1", "2", "3", or "4".\n')

    # Cancel.
    if tier_choice == "4":
        print(color("You step back from the pens.", GRAY))
        return

    tier_info = PET_CATALOG[tier_choice]
    price = tier_info["price"]
    unowned = get_unowned_pets(player, tier_choice)

    # Sold out: the player already owns every pet in this tier.
    if len(unowned) == 0:
        print(color(f"You already own every {tier_info['tier']} pet!", RED))
        return

    # Not enough gold. (Exactly enough gold is fine.)
    if player.money < price:
        print(color(f"A {tier_info['tier']} pet costs {price} gold, but you only have {player.money}.", RED))
        return

    # Make it a real decision: remind them about the crown.
    gold_after = player.money - price
    print(f"\nA {tier_info['tier']} pet costs {price} gold. You would have {gold_after} gold left.")
    print(color(f"(Remember: the Crown of the Three Hands costs {CROWN_PRICE} gold.)", YELLOW))

    confirm = input(YES_NO_MESSAGE)
    while confirm not in ["1", "2"]:
        confirm = input(YES_NO_MESSAGE)

    if confirm == "2":
        print(color("You keep your gold.", GRAY))
        return

    # Every check passed: choose a random unowned pet, THEN charge gold.
    new_pet = random.choice(unowned)
    player.pay_gold(price)
    player.owned_pets = get_owned_pets(player) + [new_pet["name"]]

    # DELUXE: hatch the egg first.
    hatch_animation(tier_info["tier"])
    print(color("\nA new friend hatches and bounds out to meet you!", GREEN + BOLD))
    show_pet(new_pet, tier_info["color"], 1, True)

    # The first pet is equipped automatically.
    if get_equipped_pet(player) is None:
        player.equipped_pet = new_pet["name"]
        print(color(f"{new_pet['name']} is now your companion.", MAGENTA))
    else:
        print(f'Visit "switch your companion" to bring {new_pet["name"]} into battle.')


def switch_pet(player: Player):
    """Let the player choose which owned pet is their companion."""
    owned = get_owned_pets(player)

    if len(owned) == 0:
        print("You don't have any pets yet.")
        return

    print("\nWhich pet should join you in battle?")
    valid_choices = []
    for number, pet_name in enumerate(owned, start=1):
        label = " (equipped)" if pet_name == get_equipped_pet(player) else ""
        print(f'Enter "{number}" for {pet_name} {stars(get_pet_level(player, pet_name))}{label}')
        valid_choices.append(str(number))
    print('Enter "0" to go back\n')
    valid_choices.append("0")

    choice = input()
    while choice not in valid_choices:
        choice = input("Sorry, please enter one of the numbers shown.\n")

    if choice == "0":
        print("Your companion stays the same.")
        return

    player.equipped_pet = owned[int(choice) - 1]
    print(color(f"{player.equipped_pet} is now your companion!", MAGENTA))


def upgrade_pet(player: Player):
    """
    DELUXE: use an Upgrade Item to raise a pet's level.
      Level 1 -> 2: Power Treat (3 gold)
      Level 2 -> 3: Star Charm  (5 gold)
    Like adopting, gold is only charged after every check passes.
    """
    owned = get_owned_pets(player)

    if len(owned) == 0:
        print("You don't have any pets to upgrade yet.")
        return

    print("\nWhich pet do you want to upgrade?")
    valid_choices = []
    for number, pet_name in enumerate(owned, start=1):
        level = get_pet_level(player, pet_name)
        if level >= MAX_PET_LEVEL:
            next_step = color("MAX LEVEL", YELLOW + BOLD)
        else:
            upgrade = UPGRADE_ITEMS[level + 1]
            next_step = f"{upgrade['item']} - {color(upgrade['price'], YELLOW)} gold"
        print(f'Enter "{number}" for {pet_name} {stars(level)}  ({next_step})')
        valid_choices.append(str(number))
    print('Enter "0" to go back\n')
    valid_choices.append("0")

    choice = input()
    while choice not in valid_choices:
        choice = input("Sorry, please enter one of the numbers shown.\n")

    if choice == "0":
        print(color("You put the treats away.", GRAY))
        return

    pet_name = owned[int(choice) - 1]
    level = get_pet_level(player, pet_name)
    pet = find_pet(pet_name)

    # Already as strong as it gets.
    if level >= MAX_PET_LEVEL:
        print(color(f"{pet_name} is already at max level!", YELLOW))
        return

    upgrade = UPGRADE_ITEMS[level + 1]

    # Not enough gold. (Exactly enough is fine.)
    if player.money < upgrade["price"]:
        print(color(f"A {upgrade['item']} costs {upgrade['price']} gold, but you only have {player.money}.", RED))
        return

    # Show what the upgrade does before paying.
    print(f"\nGive {pet_name} a {upgrade['item']} for {upgrade['price']} gold?")
    print(f"  Now:   {pet['levels'][level - 1]}")
    print(color(f"  After: {pet['levels'][level]}", GREEN))
    print(color(f"(Remember: the Crown of the Three Hands costs {CROWN_PRICE} gold.)", YELLOW))

    confirm = input(UPGRADE_YES_NO)
    while confirm not in ["1", "2"]:
        confirm = input(UPGRADE_YES_NO)

    if confirm == "2":
        print(color("You keep your gold.", GRAY))
        return

    # Every check passed: pay, then level up.
    player.pay_gold(upgrade["price"])
    if not hasattr(player, "pet_levels"):
        player.pet_levels = {}
    player.pet_levels[pet_name] = level + 1

    print(banner(f"LEVEL UP! {pet_name} is now level {level + 1}", YELLOW))
    pause(0.3)
    show_pet(pet, find_tier(pet_name)["color"], level + 1, True)


def visit_pet_den(player: Player):
    """
    Main Pet Den loop. Called from the town menu (town.py).
    The player stays until they choose to leave.
    """
    in_den = True

    while in_den:
        print(banner("THE PET DEN", MAGENTA))
        print(f"Gold: {color(player.money, YELLOW)}   (Crown of the Three Hands: {CROWN_PRICE} gold)")
        equipped = get_equipped_pet(player)
        if equipped is None:
            print(f"Companion: {color('none', GRAY)}")
        else:
            print(f"Companion: {color(equipped, MAGENTA + BOLD)} {stars(get_pet_level(player, equipped))}")

        den_choice = input(PET_DEN_MENU)
        while den_choice not in VALID_PET_DEN_CHOICES:
            den_choice = input("Sorry, please enter a valid option.\n" + PET_DEN_MENU)

        if den_choice == "1":
            show_catalog(player)
        elif den_choice == "2":
            adopt_pet(player)
        elif den_choice == "3":
            switch_pet(player)
        elif den_choice == "4":
            upgrade_pet(player)
        elif den_choice == "5":
            print(color("You wave goodbye to the pets.", GRAY))
            in_den = False

        input("Press Enter to continue...")


#######################################################
# 3. BATTLE ABILITIES
#######################################################
# battle_ground.py calls these functions. Each one checks
# whether the equipped pet is the right pet and whether its
# ability has already been used this battle.
#
# If no battle has started (player.pet_battle doesn't exist)
# or no pet is equipped, every function simply does nothing.

def start_pet_battle(player: Player):
    """Give the player a fresh set of battle notes for a new battle."""
    player.pet_battle = {
        "player_move": None,     # the player's RPS move this round (1, 2, or 3)
        "last_win_move": None,   # move used in the previous round if it was a win
        "pup_used": False,
        "moth_used": False,
        "turtle_used": False,
        "round": 0,              # how many rounds have started (for Scout Owl)
        "fox_used": False,
        "poison_rounds": 0,      # rounds of Briar Viper poison remaining
    }

    pet = get_equipped_pet(player)
    if pet is not None:
        print(color(f"{pet} is at your side!", MAGENTA))


def get_pet_battle(player: Player):
    """Return this battle's notes, or None if no pet is equipped."""
    if get_equipped_pet(player) is None:
        return None
    return getattr(player, "pet_battle", None)


def scout_owl_clue(player: Player, enemy: Enemy, enemy_move: int):
    """
    Scout Owl: before the first move, name a move the enemy will NOT play.
    The enemy has ALREADY picked enemy_move, so the clue is always true.
    """
    notes = get_pet_battle(player)
    if notes is None:
        return

    # Count every round, even if the Owl isn't equipped.
    notes["round"] += 1

    # DELUXE: a higher-level Owl gives clues for more rounds.
    if get_equipped_pet(player) != "Scout Owl" or notes["round"] > pet_power(player, "Scout Owl"):
        return

    # Pick one of the two moves the enemy did not choose.
    other_moves = []
    for move in RPS_MAP:
        if move != enemy_move:
            other_moves.append(move)
    clue_move = random.choice(other_moves)

    print(color(f"Scout Owl hoots: \"{enemy.name} won't choose {RPS_MAP[clue_move]}.\"", MAGENTA + BOLD))


def remember_player_move(player: Player, player_move: int):
    """Store the player's move for this round so abilities can check it."""
    notes = get_pet_battle(player)
    if notes is not None:
        notes["player_move"] = player_move


def pet_bonus_damage(player: Player) -> int:
    """
    Called when the player WINS a round.
    Returns extra damage from Pebble Pup or Echo Fox (0 if none).
    """
    notes = get_pet_battle(player)
    if notes is None:
        return 0

    pet = get_equipped_pet(player)
    move = notes["player_move"]
    bonus = 0

    # Pebble Pup: +1 on the first Rock win.
    if pet == "Pebble Pup" and move == 1 and not notes["pup_used"]:
        notes["pup_used"] = True
        bonus = pet_power(player, "Pebble Pup")
        print(color(f"Pebble Pup adds {bonus} damage to your Rock!", MAGENTA + BOLD))

    # Echo Fox: previous round was a win with a DIFFERENT move.
    if (
        pet == "Echo Fox"
        and not notes["fox_used"]
        and notes["last_win_move"] is not None
        and notes["last_win_move"] != move
    ):
        notes["fox_used"] = True
        bonus = pet_power(player, "Echo Fox")
        print(color(
            f"Echo Fox combo! {RPS_MAP[notes['last_win_move']]} then "
            f"{RPS_MAP[move]} - {bonus} bonus damage!",
            MAGENTA + BOLD
        ))

    return bonus


def pet_blocked_damage(player: Player, incoming_damage: int) -> int:
    """
    Called when the player LOSES a round.
    Returns how much damage Shell Turtle blocks (0 if none).
    """
    notes = get_pet_battle(player)
    if notes is None:
        return 0

    if get_equipped_pet(player) == "Shell Turtle" and not notes["turtle_used"]:
        notes["turtle_used"] = True
        return min(pet_power(player, "Shell Turtle"), incoming_damage)

    return 0


def pet_end_of_round(player: Player, enemy: Enemy, rps_outcome: int):
    """
    Called after EVERY completed round (win, loss, or draw).
    Handles Paper Moth healing, Briar Viper poison, and remembers
    wins for Echo Fox.
    """
    notes = get_pet_battle(player)
    if notes is None:
        return

    pet = get_equipped_pet(player)
    move = notes["player_move"]

    # Paper Moth: first Paper tie heals 1 HP (never above max health).
    if pet == "Paper Moth" and rps_outcome == 3 and move == 2 and not notes["moth_used"]:
        notes["moth_used"] = True
        if player.health < player.max_health:
            heal = min(pet_power(player, "Paper Moth"), player.max_health - player.health)
            player.health += heal
            print(color(f"Paper Moth heals you for {heal} HP. Health: {player.health}/{player.max_health}", MAGENTA + BOLD))
        else:
            print(color("Paper Moth flutters around you, but you are already at full health.", MAGENTA))

    # Briar Viper, step 1: existing poison ticks (only while both fighters stand).
    if notes["poison_rounds"] > 0 and enemy.health > 0 and player.health > 0:
        enemy.take_damage(1)
        notes["poison_rounds"] -= 1
        print(color(
            f"Poison deals 1 damage to {enemy.name}! "
            f"(Enemy health: {enemy.health}, poison rounds left: {notes['poison_rounds']})",
            GREEN
        ))

    # Briar Viper, step 2: a Scissors win applies (or refreshes) poison.
    if pet == "Briar Viper" and rps_outcome == 1 and move == 3 and enemy.health > 0:
        notes["poison_rounds"] = pet_power(player, "Briar Viper")
        print(color(f"Briar Viper poisons {enemy.name} for the next {notes['poison_rounds']} rounds!", MAGENTA + BOLD))

    # Echo Fox memory: remember this move only if this round was a win.
    if rps_outcome == 1:
        notes["last_win_move"] = move
    else:
        notes["last_win_move"] = None
