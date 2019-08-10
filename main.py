from curses import wrapper
from pyholdem.examples.console_client import ConsoleClientTui
from pyholdem.examples.console_plain import ConsoleClient
from pyholdem.examples.call_station import CallStation
from pyholdem.utils.config import Config
import pyholdem.api.game as game

def start_game(stdscr=None, use_tui=False):
    config = game.setup_config(100, 2000, 5)
    hero = None
    if use_tui:
        hero = ConsoleClientTui(stdscr, 5)
    else:
        hero = ConsoleClient()
    villain = CallStation()
    config.register_player('hero', hero)
    config.register_player('villain', villain)
    game.start(config)

if __name__ == '__main__':
    if Config().use_tui:
        wrapper(start_game, True)
    else:
        start_game()
 