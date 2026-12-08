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
# ============================================================

import random

from game_utils import Player, Enemy
from constants import RPS_MAP, CROWN_PRICE
from colors import color, RED, GREEN, YELLOW, BLUE, MAGENTA, GRAY, WHITE, BOLD, banner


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
                "ability": "Adds 1 damage on your first Rock win each battle.",
                "portrait": r"""
    __
   (oo\____
    \_    _)
     (_)(_)""",
            },
            {
                "name": "Paper Moth",
                "ability": "Heals 1 HP on your first Paper tie each battle (up to max health).",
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
                "ability": "When Scissors wins, poisons the enemy: 1 damage after each of the next 2 rounds. Another Scissors win refreshes it.",
                "portrait": r"""
    __
   (oo)~
    \ \__
     \___>~""",
            },
            {
                "name": "Shell Turtle",
                "ability": "Blocks up to 2 incoming damage on your first lost round each battle.",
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
                "ability": "Before your first move each battle, reveals one move the enemy will NOT play.",
                "portrait": r"""
   ,___,
   (O,O)
   /)_)
    "" """,
            },
            {
                "name": "Echo Fox",
                "ability": "Win two rounds in a row with different moves: +2 bonus damage on the second win (once per battle).",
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
Enter "2" to adopt a pet
Enter "3" to switch your companion
Enter "4" to leave the Pet Den

"""

VALID_PET_DEN_CHOICES = ["1", "2", "3", "4"]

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


def show_pet(pet: dict, tier_color: str):
    """Print one pet's portrait (in its tier's color), name, and ability."""
    print(color(pet["portrait"], tier_color))
    print(f"{color(pet['name'], tier_color + BOLD)}: {pet['ability']}")


#######################################################
# 2. PET DEN MENUS
#######################################################

def show_catalog(player: Player):
    """Show every pet, grouped by tier, before the player spends gold."""
    owned = get_owned_pets(player)
    equipped = get_equipped_pet(player)

    for tier_info in PET_CATALOG.values():
        print(color(f"\n===== {tier_info['tier'].upper()} - {tier_info['price']} gold =====", tier_info["color"] + BOLD))

        for pet in tier_info["pets"]:
            show_pet(pet, tier_info["color"])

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

    print(color("\nA new friend bounds out to meet you!", GREEN + BOLD))
    show_pet(new_pet, tier_info["color"])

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
        print(f'Enter "{number}" for {pet_name}{label}')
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
            print(f"Companion: {color(equipped, MAGENTA + BOLD)}")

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
        "owl_used": False,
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
    if notes is None or get_equipped_pet(player) != "Scout Owl" or notes["owl_used"]:
        return

    notes["owl_used"] = True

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
        bonus = 1
        print(color("Pebble Pup adds 1 damage to your Rock!", MAGENTA + BOLD))

    # Echo Fox: previous round was a win with a DIFFERENT move.
    if (
        pet == "Echo Fox"
        and not notes["fox_used"]
        and notes["last_win_move"] is not None
        and notes["last_win_move"] != move
    ):
        notes["fox_used"] = True
        bonus = 2
        print(color(
            f"Echo Fox combo! {RPS_MAP[notes['last_win_move']]} then "
            f"{RPS_MAP[move]} - 2 bonus damage!",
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
        return min(2, incoming_damage)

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
            player.health += 1
            print(color(f"Paper Moth heals you for 1 HP. Health: {player.health}/{player.max_health}", MAGENTA + BOLD))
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
        notes["poison_rounds"] = 2
        print(color(f"Briar Viper poisons {enemy.name} for the next 2 rounds!", MAGENTA + BOLD))

    # Echo Fox memory: remember this move only if this round was a win.
    if rps_outcome == 1:
        notes["last_win_move"] = move
    else:
        notes["last_win_move"] = None
