# ============================================================
# ART AND ANIMATION (Deluxe visuals)
# ------------------------------------------------------------
# Everything the player SEES that is a picture lives here:
#   - the enemies (normal face and mean "WASTED" face)
#   - Rock / Paper / Scissors move art, shown side by side
#   - health bars
#   - pet eggs for each tier, with a hatching animation
#   - the YOU WIN celebration and the WASTED screen
#
# Pictures are lists of strings. One string = one line.
# ============================================================

import time

from colors import (
    color, RESET, BOLD, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, GRAY, WHITE,
)

# Animation speed. 1 = normal. Set to 0 to skip all pauses (used by tests).
SPEED = 1


def pause(seconds: float):
    """Wait a little so animations can be seen."""
    if SPEED > 0:
        time.sleep(seconds * SPEED)


def show(picture: list[str], code: str, delay: float = 0.03):
    """Print a picture one line at a time, in one color."""
    for line in picture:
        print(color(line, code))
        pause(delay)


#######################################################
# HEALTH BARS
#######################################################

def health_bar(current: int, maximum: int, width: int = 20) -> str:
    """
    Return a bar like  [##########----------] 6/12
    Green when healthy, yellow when hurt, red when in danger.
    """
    current = max(current, 0)
    filled = round(width * current / maximum) if maximum > 0 else 0
    filled = min(filled, width)

    if current > maximum / 2:
        code = GREEN
    elif current > maximum / 4:
        code = YELLOW
    else:
        code = RED

    bar = color("█" * filled, code) + color("░" * (width - filled), GRAY)
    return f"[{bar}] {current}/{maximum}"


def show_health(player, enemy):
    """Show both fighters' health bars, lined up."""
    print(f"  {color('YOU'.ljust(14), CYAN + BOLD)} {health_bar(player.health, player.max_health)}")
    print(f"  {color(enemy.name.upper().ljust(14), RED + BOLD)} {health_bar(enemy.health, enemy.max_health)}")


#######################################################
# ROCK, PAPER, SCISSORS ART
#######################################################

MOVE_ART = {
    1: [
        r"     ____     ",
        r"   /      \   ",
        r"  |  ::::  |  ",
        r"  |  ::::  |  ",
        r"   \______/   ",
        r"     ROCK     ",
    ],
    2: [
        r"  __________  ",
        r" | ~~~~~~~~ | ",
        r" | ~~~~~~~~ | ",
        r" | ~~~~~~~~ | ",
        r" |__________| ",
        r"     PAPER    ",
    ],
    3: [
        r"  O       O   ",
        r"   \     /    ",
        r"    \   /     ",
        r"     \ /      ",
        r"     / \      ",
        r"   SCISSORS   ",
    ],
}


def show_moves(player_move: int, enemy_move: int, enemy_name: str):
    """Show the player's move and the enemy's move side by side."""
    print()
    print("  " + color("YOU".center(14), CYAN + BOLD) + "        " + color(enemy_name.upper().center(14), RED + BOLD))
    left = MOVE_ART[player_move]
    right = MOVE_ART[enemy_move]
    for i in range(len(left)):
        middle = color("  VS  ", YELLOW + BOLD) if i == 2 else "      "
        print("  " + color(left[i], CYAN) + "  " + middle + color(right[i], RED))
        pause(0.04)
    print()


#######################################################
# ENEMIES
#######################################################
# Each enemy has stats, a normal face, a mean face (for WASTED),
# a line it says when the fight starts, and a laugh when it wins.
# "weight" = how often it appears (bigger = more often).

ENEMIES = [
    {
        "name": "Pebble Goblin",
        "health": 4,
        "min_damage": 1,
        "max_damage": 2,
        "bonus_gold": 0,
        "weight": 3,
        "color": GREEN,
        "taunt": "Hehehe... your gold looks shiny!",
        "laugh": "Hehehe! Your gold is MINE now!",
        "face": [
            r"      ,      ,      ",
            r"     /(  ..  )\     ",
            r"     \ \ -- / /     ",
            r"      \_'^^'_/      ",
            r"       /|  |\       ",
        ],
        "mean_face": [
            r"      ,      ,      ",
            r"     /( \  / )\     ",
            r"     \ \ VV / /     ",
            r"      \_'^^'_/      ",
            r"       /|  |\       ",
        ],
    },
    {
        "name": "Clarg'ar",
        "health": 6,
        "min_damage": 1,
        "max_damage": 3,
        "bonus_gold": 0,
        "weight": 5,
        "color": RED,
        "taunt": "Clarg'ar SMASH!",
        "laugh": "HA HA HA! Clarg'ar wins!",
        "face": [
            r"     /\_______/\    ",
            r"    /  >     <  \   ",
            r"   |   (o) (o)   |  ",
            r"   |     ___     |  ",
            r"    \   /VVV\   /   ",
            r"     \_________/    ",
        ],
        "mean_face": [
            r"     /\_______/\    ",
            r"    /  \     /  \   ",
            r"   |   (@) (@)   |  ",
            r"   |   _______   |  ",
            r"    \ |VVVVVVV| /   ",
            r"     \|^^^^^^^|/    ",
        ],
    },
    {
        "name": "Iron Ogre",
        "health": 10,
        "min_damage": 2,
        "max_damage": 4,
        "bonus_gold": 5,
        "weight": 2,
        "color": MAGENTA,
        "taunt": "IRON... CRUSHES... ALL.",
        "laugh": "TOO WEAK. IRON OGRE NEVER FALLS.",
        "face": [
            r"     ___________    ",
            r"    |  _     _  |   ",
            r"    | [#]   [#] |   ",
            r"    |     ^     |   ",
            r"    |  [=====]  |   ",
            r"    |___________|   ",
            r"     /|       |\    ",
        ],
        "mean_face": [
            r"     ___________    ",
            r"    |  \     /  |   ",
            r"    | [X]   [X] |   ",
            r"    |     ^     |   ",
            r"    |  [VVVVV]  |   ",
            r"    |__[^^^^^]__|   ",
            r"     /|       |\    ",
        ],
    },
]


def show_enemy(enemy_info: dict):
    """Show the enemy's face and what it says as the battle starts."""
    show(enemy_info["face"], enemy_info["color"] + BOLD, 0.05)
    print(color(f'  "{enemy_info["taunt"]}"', enemy_info["color"]))
    print(color(
        f"  {enemy_info['name']}: {enemy_info['health']} HP, "
        f"hits for {enemy_info['min_damage']}-{enemy_info['max_damage']}"
        + (f", +{enemy_info['bonus_gold']} bonus gold" if enemy_info["bonus_gold"] > 0 else ""),
        GRAY,
    ))


#######################################################
# PET EGGS
#######################################################
# Each tier has its own egg. The rarer the egg, the fancier it is.
# Each egg has three frames: whole, cracked, hatched.

EGG_ART = {
    "Common": [
        [
            r"       ___      ",
            r"      /   \     ",
            r"     |     |    ",
            r"     |     |    ",
            r"      \___/     ",
        ],
        [
            r"       ___      ",
            r"      / \ \     ",
            r"     |  /  |    ",
            r"     |  \  |    ",
            r"      \___/     ",
        ],
        [
            r"     \/\/\/     ",
            r"                ",
            r"     |     |    ",
            r"     |     |    ",
            r"      \___/     ",
        ],
    ],
    "Uncommon": [
        [
            r"   .   ___   .  ",
            r"      / o \     ",
            r"     | o  o|    ",
            r"     |o  o |    ",
            r"   .  \_o_/  .  ",
        ],
        [
            r"   .   ___   .  ",
            r"      / o/\     ",
            r"     | o/ o|    ",
            r"     |o \o |    ",
            r"   .  \_o_/  .  ",
        ],
        [
            r"   .  \/\/\/  . ",
            r"                ",
            r"     |o  o |    ",
            r"     |  o  |    ",
            r"   .  \_o_/  .  ",
        ],
    ],
    "Rare": [
        [
            r" *  +  ___  +  *",
            r"   +  /*~*\  +  ",
            r" *   |~*~*~|   *",
            r"   + |*~*~*| +  ",
            r" *  + \_*_/ +  *",
        ],
        [
            r" *  +  ___  +  *",
            r"   +  /*~/\  +  ",
            r" *   |~*/*~|   *",
            r"   + |*~\~*| +  ",
            r" *  + \_*_/ +  *",
        ],
        [
            r" * + \/\/\/ + * ",
            r"   +         +  ",
            r" *   |~*~*~|   *",
            r"   + |*~*~*| +  ",
            r" *  + \_*_/ +  *",
        ],
    ],
}

EGG_COLORS = {
    "Common": WHITE,
    "Uncommon": GREEN,
    "Rare": BLUE,
}


def show_egg(tier: str, frame: int):
    """Print one frame of a tier's egg. Rare eggs sparkle in gold."""
    for line in EGG_ART[tier][frame]:
        if tier == "Rare":
            # Sparkles (* and +) in gold, the egg itself in blue.
            fancy = ""
            for ch in line:
                if ch in "*+":
                    fancy += color(ch, YELLOW + BOLD)
                else:
                    fancy += color(ch, BLUE + BOLD)
            print(fancy)
        else:
            print(color(line, EGG_COLORS[tier] + BOLD))
        pause(0.03)


def hatch_animation(tier: str):
    """Show the egg, then it cracks, then it hatches."""
    article = "an" if tier[0] in "AEIOU" else "a"
    print(color(f"\nThe keeper hands you {article} {tier} egg...", EGG_COLORS[tier] + BOLD))
    show_egg(tier, 0)
    pause(0.8)
    print(color("  *crack*", GRAY))
    show_egg(tier, 1)
    pause(0.8)
    print(color("  *CRACK!*", YELLOW + BOLD))
    show_egg(tier, 2)
    pause(0.5)


def stars(level: int, max_level: int = 3) -> str:
    """Return gold stars for a pet's level, like ★★☆."""
    return color("★" * level, YELLOW + BOLD) + color("☆" * (max_level - level), GRAY)


#######################################################
# BIG WORDS
#######################################################

WASTED_WORD = [
    r"██     ██  █████  ███████ ████████ ███████ ██████  ",
    r"██     ██ ██   ██ ██         ██    ██      ██   ██ ",
    r"██  █  ██ ███████ ███████    ██    █████   ██   ██ ",
    r"██ ███ ██ ██   ██      ██    ██    ██      ██   ██ ",
    r" ███ ███  ██   ██ ███████    ██    ███████ ██████  ",
]

YOU_WIN_WORD = [
    r"██    ██  ██████  ██    ██    ██     ██ ██ ███    ██ ██",
    r" ██  ██  ██    ██ ██    ██    ██     ██ ██ ████   ██ ██",
    r"  ████   ██    ██ ██    ██    ██  █  ██ ██ ██ ██  ██ ██",
    r"   ██    ██    ██ ██    ██    ██ ███ ██ ██ ██  ██ ██   ",
    r"   ██     ██████   ██████      ███ ███  ██ ██   ████ ██",
]

CROWN = [
    r"            .       .       .            ",
    r"           /_\     /_\     /_\           ",
    r"          |   \___/   \___/   |          ",
    r"          |   o     (O)     o |          ",
    r"          |___________________|          ",
]

CONFETTI_COLORS = [RED, YELLOW, GREEN, CYAN, MAGENTA, BLUE]


def confetti_line(offset: int) -> str:
    """A row of colorful confetti. offset shifts the pattern each row."""
    pieces = "*  .  +  o  *  ~  .  *  +  o  .  *  ~  +  .  *  o  "
    line = ""
    for i, ch in enumerate(pieces):
        if ch == " ":
            line += " "
        else:
            line += color(ch, CONFETTI_COLORS[(i + offset) % len(CONFETTI_COLORS)] + BOLD)
    return line


#######################################################
# END SCREENS
#######################################################

def wasted_screen(enemy_info: dict):
    """Show WASTED in big red letters with the enemy looking mean."""
    print()
    pause(0.4)
    show(WASTED_WORD, RED + BOLD, 0.08)
    print()
    show(enemy_info["mean_face"], enemy_info["color"] + BOLD, 0.06)
    print(color(f'  "{enemy_info["laugh"]}"', enemy_info["color"] + BOLD))
    print()


def win_screen(player, stats: dict):
    """Celebrate buying the Crown of the Three Hands."""
    print()
    for row in range(2):
        print(confetti_line(row))
        pause(0.1)
    show(CROWN, YELLOW + BOLD, 0.06)
    print()
    show(YOU_WIN_WORD, GREEN + BOLD, 0.08)
    print()
    for row in range(2, 4):
        print(confetti_line(row))
        pause(0.1)

    # A short summary of the adventure.
    print(color(f"\n  {player.name} wears the Crown of the Three Hands!", YELLOW + BOLD))
    print(f"  Battles won:      {stats.get('battles_won', 0)}")
    print(f"  Times fled:       {stats.get('battles_fled', 0)}")
    print(f"  Damage dealt:     {stats.get('damage_dealt', 0)}")
    print(f"  Gold from fights: {stats.get('gold_earned', 0)}")
    pets = getattr(player, "owned_pets", [])
    if len(pets) > 0:
        levels = getattr(player, "pet_levels", {})
        pet_list = ", ".join(f"{p} {stars(levels.get(p, 1))}" for p in pets)
        print(f"  Pets:             {pet_list}")
    print()
