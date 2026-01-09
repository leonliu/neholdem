"""Entry point for running neholdem from the command line.

Usage:
    python -m neholdem
    neholdem
"""

from curses import wrapper
from neholdem.examples.console_client import ConsoleClientTui
from neholdem.examples.console_plain import ConsoleClient
from neholdem.examples.call_station import CallStation
import neholdem.api.game as game


def start_game(stdscr=None, use_tui=False):
    """Start a neholdem game with specified client type."""
    hero = None
    if use_tui:
        hero = ConsoleClientTui('hero', stdscr, 5)
    else:
        hero = ConsoleClient('hero', cheat=True)
    villain = CallStation('villain')
    game.start([hero, villain])


def main():
    """Main entry point for CLI invocation."""
    start_game()


if __name__ == '__main__':
    main()
