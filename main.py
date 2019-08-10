from curses import wrapper
from pyholdem.examples.console_client import ConsoleClient
from pyholdem.examples.call_station import CallStation
import pyholdem.api.game as game

def start_game(stdscr):
    config = game.setup_config(100, 2000, 5)
    hero = ConsoleClient(stdscr, 5)
    villain = CallStation()
    config.register_player('hero', hero)
    config.register_player('villain', villain)
    game.start(config)

if __name__ == '__main__':
    wrapper(start_game)
