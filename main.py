from curses import wrapper
from pyholdem.examples.console_client import ConsoleClientTui
from pyholdem.examples.console_plain import ConsoleClient
from pyholdem.examples.call_station import CallStation
import pyholdem.api.game as game

def start_game(stdscr=None, use_tui=False):
    hero = None
    if use_tui:
        hero = ConsoleClientTui('hero', stdscr, 5)
    else:
        hero = ConsoleClient('hero', cheat=True)
    villain = CallStation('villain')
    game.start([hero, villain])

if __name__ == '__main__':
    start_game()
    # wrapper(start_game, True)
 