# ============================================================
# STUDENT IMPLEMENTATION FILE
# Complete each function below according to its docstring.
# Do not change the provided function names or parameters.
# ============================================================

from text import (
    MAIN_SCREEN,
    VALID_MAIN_CHOICES,
    MAIN_REPEAT_MESSAGE
)

from game_utils import Player
from colors import color, RED, GREEN, YELLOW, CYAN, MAGENTA, GRAY, BOLD, health_color, banner
from art import stars
from pet_den import (
    get_pet_level,
    PET_DEN_CHOICE,
    visit_pet_den,
    get_equipped_pet,
    get_owned_pets,
)

# text.py is a provided file we may not modify, so the Pet Den
# option is added to the existing menu text here.
PET_DEN_LINE = 'Enter "4" to visit the Pet Den\n'
TOWN_MENU = MAIN_SCREEN.replace('Or type "exit"', PET_DEN_LINE + 'Or type "exit"')
TOWN_REPEAT_MESSAGE = MAIN_REPEAT_MESSAGE.replace('Or type "exit"', PET_DEN_LINE + 'Or type "exit"')
TOWN_CHOICES = VALID_MAIN_CHOICES + [PET_DEN_CHOICE]


def display_stats(player: Player):
    """
    Display the player's current statistics and inventory.

    The function should display:
    - current gold
    - current health
    - minimum damage
    - maximum damage

    If at least one item is owned, display an INVENTORY heading
    followed by only the items whose ownership flags are True.
    If no items are owned, do not display the INVENTORY heading.
    Displaying information must not change any player attributes.

    The inventory should display each item the player currently owns:
    - Weighted Rock
    - Paper Armor
    - Sharpened Scissors
    - Crown of the Three Hands

    After displaying the player's information, pause until the
    player presses Enter.

    Args:
        player: The Player object representing the current player.
    """

    # Display the player's current stats.
    print(banner(f"{player.name.upper()}'S STATS", CYAN))
    print(f"Money:      {color(player.money, YELLOW)} gold")
    hp_code = health_color(player.health, player.max_health)
    print(f"Health:     {color(f'{player.health}/{player.max_health}', hp_code)}")
    print(f"Min Damage: {player.min_damage}")
    print(f"Max Damage: {player.max_damage}")

    # Only display INVENTORY if the player owns at least one item.
    if (
        player.has_weighted_rock
        or player.has_paper_armor
        or player.has_sharpened_scissors
        or player.has_crown
    ):
        print(color("\nINVENTORY:", BOLD))

        if player.has_weighted_rock:
            print(color("- Weighted Rock", CYAN))

        if player.has_paper_armor:
            print(color("- Paper Armor", CYAN))

        if player.has_sharpened_scissors:
            print(color("- Sharpened Scissors", CYAN))

        if player.has_crown:
            print(color("- Crown of the Three Hands", YELLOW + BOLD))

    # Pet Den bounty: show the companion and any other pets owned.
    owned_pets = get_owned_pets(player)
    if len(owned_pets) > 0:
        equipped = get_equipped_pet(player)
        print(f"\nCOMPANION: {color(equipped, MAGENTA + BOLD)} {stars(get_pet_level(player, equipped))}")
        other_pets = [pet for pet in owned_pets if pet != equipped]
        if len(other_pets) > 0:
            others = ", ".join(f"{pet} {stars(get_pet_level(player, pet))}" for pet in other_pets)
            print(color("Other pets: ", GRAY) + others)

    # DELUXE: adventure stats, once the player has fought at least once.
    stats = getattr(player, "stats", {})
    if len(stats) > 0:
        print(color("\nADVENTURE:", BOLD)
              + f" {stats.get('battles_won', 0)} wins"
              + f" | {stats.get('battles_fled', 0)} fled"
              + f" | {stats.get('damage_dealt', 0)} damage dealt"
              + f" | {stats.get('gold_earned', 0)} gold earned")

    # Pause before returning to the town menu.
    input("\nPress Enter to continue...")


def chose_what_to_do(player: Player) -> str:
    """
    Display the main town menu and ask the player what they want to do.

    The function should:
    1. Display the player's current statistics and inventory using
       display_stats().
    2. Display the main menu.
    3. Include the player's name in the main menu message.
    4. Ask the player to choose an action.
    5. Validate the player's choice.
    6. Continue asking until a valid choice is entered.
    7. Return the valid choice.

    Args:
        player: The Player object representing the current player.

    Returns:
        The validated choice as a string:
        - "1" for shopping
        - "2" for fighting
        - "3" for resting
        - "exit" for quitting
    """

    # Replace the placeholder with the player's actual name.
    main_message = TOWN_MENU.replace("~PLAYERNAME~", player.name)

    while True:
        # First, display the player's stats and inventory.
        display_stats(player)

        # Display the menu and get the player's choice.
        game_state = input(main_message)

        # Validate the player's choice.
        while game_state not in TOWN_CHOICES:
            game_state = input(TOWN_REPEAT_MESSAGE)

        # The Pet Den is handled here, then the town menu shows again.
        # game.py (which we may not modify) only knows "1", "2", "3", and "exit".
        if game_state == PET_DEN_CHOICE:
            visit_pet_den(player)
        else:
            # Return the validated choice to game.py.
            return game_state
