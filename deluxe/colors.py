# ============================================================
# COLORS (Visual Polish)
# ------------------------------------------------------------
# Terminals understand special "escape codes" that change the
# text color. Printing a code switches the color on, and RESET
# switches it back to normal.
#
# Example:
#   print(color("You win!", GREEN))
# ============================================================

import os

# This empty command turns on color support in Windows terminals.
# It does nothing on Mac or Linux, where colors already work.
os.system("")

RESET = "\033[0m"
BOLD = "\033[1m"

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
GRAY = "\033[90m"
WHITE = "\033[97m"


def color(text, code: str) -> str:
    """Return text (a string or a number) wrapped in a color code, then a reset."""
    return f"{code}{text}{RESET}"


def health_color(health: int, max_health: int) -> str:
    """Green when healthy, yellow when hurt, red when in danger."""
    if health > max_health / 2:
        return GREEN
    elif health > max_health / 4:
        return YELLOW
    else:
        return RED


def banner(title: str, code: str) -> str:
    """Return a title framed by a line of equals signs, in one color."""
    line = "=" * (len(title) + 8)
    return color(f"\n{line}\n    {title}\n{line}", BOLD + code)
