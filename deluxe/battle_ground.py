# ============================================================
# STUDENT IMPLEMENTATION FILE
# Complete each function below according to its docstring.
# Do not change the provided function names or parameters.
# ============================================================
import sys
import random

from colors import color, RED, GREEN, YELLOW, CYAN, MAGENTA, GRAY, BOLD, health_color, banner
from game_utils import Player, Enemy
from text import (
    FIGHT_RUN_MESSAGE,
    VALID_FIGHT_RUN_CHOICES,
    FIGHT_RUN_REPEAT_MESSAGE,
    RPS_MESSAGE,
    VALID_RPS_CHOICES,
    RPS_REPEAT_MESSAGE,
)
from constants import RPS_MAP
from art import ENEMIES, show_enemy, show_moves, show_health, wasted_screen
from pet_den import (
    start_pet_battle,
    scout_owl_clue,
    remember_player_move,
    pet_bonus_damage,
    pet_blocked_damage,
    pet_end_of_round,
)


#######################################################
# HELPERS
#######################################################

def choose_enemy() -> Enemy:
    """
    DELUXE: pick a random enemy from the roster in art.py.
    Enemies with a bigger "weight" show up more often.
    The roster entry is attached as enemy.info so we can draw it.
    """
    weights = [info["weight"] for info in ENEMIES]
    info = random.choices(ENEMIES, weights=weights)[0]

    enemy = Enemy(
        name=info["name"],
        health=info["health"],
        min_damage=info["min_damage"],
        max_damage=info["max_damage"]
    )
    enemy.max_health = info["health"]   # for the health bar
    enemy.info = info                    # face, taunt, bonus gold
    return enemy


def record_stat(player: Player, stat: str, amount: int = 1):
    """
    DELUXE: add to one of the player's adventure stats
    (battles won, times fled, damage dealt, gold earned).
    """
    if not hasattr(player, "stats"):
        player.stats = {}
    player.stats[stat] = player.stats.get(stat, 0) + amount


def check_if_win_or_dead(
    player: Player,
    enemy: Enemy
) -> tuple[bool, str]:
    """
    Check whether the battle has ended.

    The battle is over when either:
    - the enemy's health is 0 or less
    - the player's health is 0 or less

    Returns:
        A tuple containing:
        - a Boolean indicating whether the fight is over
        - a string identifying the winner

        The winner should be:
        - "player" if the enemy has been defeated
        - "enemy" if the player has been defeated
        - an empty string if the battle is still continuing
    """

    # Start by assuming the fight is still going.
    fights_over = False
    winner = ""

    # If the enemy has no health left,
    # the player won.
    # HINT: look at what attributes the enemy has
    if enemy.health <= 0:
        fights_over = True
        winner = "player"

    # Otherwise, if the player has no health left,
    # the enemy won.
    # HINT: look at what attributes the player has
    elif player.health <= 0:
        fights_over = True
        winner = "enemy"

    # Return BOTH values as a tuple.
    return fights_over, winner


def fight_or_run(player: Player, enemy: Enemy) -> str:
    """
    Ask the player whether they want to fight or run.

    The function should:
    1. Display the fight-or-run message.
    2. Include the enemy's name in the message.
    3. Include the player's current health in the message.
    4. Ask the player to choose whether to fight or run.
    5. Validate the player's choice.
    6. Continue asking until a valid choice is entered.
    7. Return the valid choice.

    Args:
        player: The Player object representing the current player.
        enemy: The Enemy object representing the current enemy.

    Returns:
        The player's validated fight-or-run choice as a string.
    """

    # Start with the provided fight message.
    fight_message = FIGHT_RUN_MESSAGE

    # Replace the placeholders in the message.
    #
    # HINT: look at the fight_run_message
    # Replace ~ENEMYNAME~ with the enemy's name.
    # Replace ~HEALTH~ with the player's current health as a string.
    # my_string.replace("old text", "new text")
    fight_message = fight_message.replace("~ENEMYNAME~", enemy.name)
    fight_message = fight_message.replace("~HEALTH~", str(player.health))

    # Ask the player whether they want to fight or run.
    fight_run_choice = input(fight_message)

    # Validate the player's choice.
    while fight_run_choice not in VALID_FIGHT_RUN_CHOICES:
        fight_run_choice = input(FIGHT_RUN_REPEAT_MESSAGE)

    return fight_run_choice


def determine_rps_winner(
    player_rps_choice: int,
    enemy_rps_choice: int
) -> int:
    """
    Determine the winner of one Rock-Paper-Scissors round.

    The choices use the following values:
    - 1 = Rock
    - 2 = Paper
    - 3 = Scissors

    The function should:
    1. Display the player's choice.
    2. Display the enemy's choice.
    3. Determine whether the player wins, loses, or draws.
    4. Display an appropriate message describing the result.

    Returns:
        1 if the player wins.
        2 if the enemy wins.
        3 if the round is a draw.
        note we are returning integers not strings.
    """

    # RPS_MAP converts the numbers 1, 2, and 3
    # into the words Rock, Paper, and Scissors.
    player_choice_text = RPS_MAP[player_rps_choice]
    enemy_choice_text = RPS_MAP[enemy_rps_choice]

    # DELUXE: the moves are drawn as pictures in rps(), so we
    # only print the result here.

    # If both choices are the same, it is a draw.
    if player_rps_choice == enemy_rps_choice:
        print(color(f"You both chose {player_choice_text}", YELLOW))
        return 3

    # Otherwise, check all three ways the player can win.
    elif (
        # Rock beats Scissors
        (player_rps_choice == 1 and enemy_rps_choice == 3)
        or
        # Paper beats Rock
        (player_rps_choice == 2 and enemy_rps_choice == 1)
        or
        # Scissors beat Paper
        (player_rps_choice == 3 and enemy_rps_choice == 2)
    ):
        print(color(f"You win! {player_choice_text} beats {enemy_choice_text}", GREEN + BOLD))
        return 1

    # If it was not a draw and the player did not win,
    # the enemy must have won.
    else:
        print(color(f"You lose! {enemy_choice_text} beats {player_choice_text}", RED + BOLD))
        return 2


def handle_outcome(
    rps_outcome: int,
    player: Player,
    enemy: Enemy
):
    """
    Apply damage based on the result of a Rock-Paper-Scissors round.

    If the player wins:
    - Generate a random amount of damage between the player's
      minimum and maximum damage.
    - Apply that damage to the enemy.
    - Display the amount of damage dealt.

    If the enemy wins:
    - Generate a random amount of damage between the enemy's
      minimum and maximum damage.
    - Apply that damage to the player.
    - Display the amount of damage taken.

    If the round is a draw:
    - No damage should be dealt.

    Args:
        rps_outcome: The result of the Rock-Paper-Scissors round.
        player: The Player object representing the current player.
        enemy: The Enemy object representing the current enemy.
    """

    # Outcome 1 means the player won the RPS round.
    # HINT: rps_outcome is an integer: 1 = player wins, 2 = enemy wins, 3 = draw.
    if rps_outcome == 1:

        # Generate damage using the player's damage range.
        dmg_amount = random.randint(
            player.min_damage,
            player.max_damage
        )

        # Pet Den: Pebble Pup or Echo Fox may add bonus damage.
        dmg_amount += pet_bonus_damage(player)

        print(f"You deal {color(dmg_amount, GREEN + BOLD)} damage to {enemy.name}!")

        # Apply damage to the enemy.
        # HINT: Look at the Enemy methods in game_utils.py.
        enemy.take_damage(dmg_amount)
        record_stat(player, "damage_dealt", dmg_amount)

    # Outcome 2 means the enemy won the RPS round.
    elif rps_outcome == 2:

        # Generate damage using the enemy's damage range.
        dmg_amount = random.randint(
            enemy.min_damage,
            enemy.max_damage
        )

        # Pet Den: Shell Turtle may block some of the damage.
        blocked = pet_blocked_damage(player, dmg_amount)
        dmg_taken = dmg_amount - blocked

        if blocked > 0:
            print(color(f"Shell Turtle blocked {blocked} damage. You lost {dmg_taken} HP.", MAGENTA))
        else:
            print(f"{enemy.name} hits you for {color(dmg_taken, RED + BOLD)} damage!")

        # Apply damage to the player.
        player.take_damage(dmg_taken)

    # Outcome 3 is a draw, so no damage occurs.
    elif rps_outcome == 3:
        print(color("It is a draw! No damage is dealt.", YELLOW))

    # Pet Den: effects that happen after every round
    # (Paper Moth healing, Briar Viper poison, Echo Fox's memory).
    pet_end_of_round(player, enemy, rps_outcome)

    # DELUXE: show both health bars after every round.
    print()
    if hasattr(enemy, "max_health"):
        show_health(player, enemy)


def rps(player: Player, enemy: Enemy) -> int:
    """
    Run one Rock-Paper-Scissors round.

    The function should:
    1. Ask the player to choose Rock, Paper, or Scissors.
    2. Validate the player's choice.
    3. Convert the player's valid choice to an integer.
    4. Generate the enemy's choice.
    5. Determine the winner using determine_rps_winner().
    6. Return the result of the round.

    Args:
        player: The Player object representing the current player.
        enemy: The Enemy object representing the current enemy.

    Returns:
        1 if the player wins.
        2 if the enemy wins.
        3 if the round is a draw.
    """

    # Ask the Enemy object to generate its RPS choice.
    # HINT: Look at the Enemy methods in game_utils.py.
    # (The enemy picks BEFORE the player so Scout Owl's clue
    # describes the move the enemy will really play.)
    enemy_rps_choice = enemy.rps_choice()

    # Pet Den: Scout Owl may reveal a move the enemy won't play.
    scout_owl_clue(player, enemy, enemy_rps_choice)

    # Ask the player to choose Rock, Paper, or Scissors.
    player_rps_choice = input(RPS_MESSAGE)

    # Validate the player's choice.
    while player_rps_choice not in VALID_RPS_CHOICES:
        player_rps_choice = input(RPS_REPEAT_MESSAGE)

    # The player's input is currently a string.
    # Convert it to an integer.
    player_rps_choice = int(player_rps_choice)

    # Pet Den: remember the move so pet abilities can check it.
    remember_player_move(player, player_rps_choice)

    # DELUXE: draw both moves side by side.
    show_moves(player_rps_choice, enemy_rps_choice, enemy.name)

    # Determine who won the round.
    rps_outcome = determine_rps_winner(player_rps_choice, enemy_rps_choice)

    return rps_outcome


def flee():
    """
    Display a message indicating that the player fled the battle
    and returned to town.
    """

    print(color("You flee from the battle and return to town.", GRAY))


def defeat(enemy: Enemy = None):
    """
    Handle the player losing the battle.

    The function should:
    1. Tell the player that their health reached zero.
    2. Display a game-over message.
    3. Pause until the player presses Enter.
    4. End the program.
    """

    print(color("Your health has reached zero.", RED))

    # DELUXE: the WASTED screen, with the enemy looking mean.
    if enemy is not None and hasattr(enemy, "info"):
        wasted_screen(enemy.info)
    print(banner("GAME OVER", RED))

    # Pause before ending the program.
    # Hint: use an input() without assignment
    input("Press Enter to exit...")

    # End the program.
    sys.exit()


def victory(player: Player, enemy: Enemy):
    """
    Handle the player winning the battle.

    The function should:
    1. Display a message identifying the defeated enemy.
    2. Generate a random gold reward from 5 through 10.
    3. Display the amount of gold earned.
    4. Add the gold reward to the player's money.

    Args:
        player: The Player object representing the current player.
        enemy: The defeated Enemy object.
    """

    print()

    # Display the defeated enemy's name.
    print(banner(f"VICTORY! You defeated {enemy.name}!", GREEN))

    # Generate a random reward from 5 through 10 gold.
    gold = random.randint(5, 10)

    print(f"You earned {color(gold, YELLOW + BOLD)} gold!")

    # DELUXE: tougher enemies pay bonus gold.
    if hasattr(enemy, "info") and enemy.info["bonus_gold"] > 0:
        bonus = enemy.info["bonus_gold"]
        print(f"Bonus for beating {enemy.name}: {color(f'+{bonus}', YELLOW + BOLD)} gold!")
        gold += bonus

    # Add the reward to the player's money.
    player.money += gold
    record_stat(player, "battles_won")
    record_stat(player, "gold_earned", gold)


#######################################################
# MAIN FUNCTION
#######################################################

def battle(player: Player):
    """
    Run one complete battle encounter.

    The function should:
    1. Create an Enemy named "Clarg'ar" with:
       - 6 health
       - minimum damage of 1
       - maximum damage of 3
    2. Ask the player once whether they want to fight or run.
    3. If the player runs:
       - call flee()
       - end the battle
    4. If the player fights:
       - repeatedly play Rock-Paper-Scissors rounds
       - apply the result of each round
       - check whether the player or enemy has been defeated
    5. If the player chooses to fight, continue until either the player or enemy has health of 0 or less.
    6. If the player is defeated, call defeat().
    7. If the enemy is defeated, call victory().
    8. Pause before returning to the town.

    Args:
        player: The Player object representing the current player.
    """

    # DELUXE: create a random enemy from the roster in art.py
    # (Pebble Goblin, Clarg'ar, or the tougher Iron Ogre).
    enemy = choose_enemy()

    print(banner(f"BATTLE: {enemy.name} appears!", RED))
    show_enemy(enemy.info)

    # Pet Den: start this battle with fresh pet effects.
    start_pet_battle(player)

    # Ask the player whether they want to fight or run.
    fight_run_choice = fight_or_run(player, enemy)

    # Start by assuming that the fight is still going
    # and that there is no winner yet.
    fights_over = False
    winner = ""

    # Continue until the battle ends.
    while not fights_over:

        # Choice "1" means fight.
        if fight_run_choice == "1":

            # Play one RPS round.
            rps_outcome = rps(player, enemy)

            # Apply damage based on the outcome.
            handle_outcome(rps_outcome, player, enemy)

        # Choice "2" means run.
        elif fight_run_choice == "2":

            # Display the flee message.
            flee()
            record_stat(player, "battles_fled")

            # End the battle loop.
            fights_over = True
            break

        # Check whether either character has reached zero health.
        fights_over, winner = check_if_win_or_dead(player, enemy)

        # Pause between rounds if the battle is still going.
        if not fights_over:
            input("Press Enter to continue...")

    # Handle the final result.
    if winner == "enemy":
        defeat(enemy)

    elif winner == "player":
        victory(player, enemy)

    # Pause before returning to town.
    input("Press Enter to continue...")