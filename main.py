from pyholdem.examples.console_client import ConsoleClient
from pyholdem.examples.call_station import CallStation
from pyholdem.api.game import setup_config, start

config = setup_config(100, 200, 5)

hero = ConsoleClient()
villain = CallStation() 
config.register_player('hero', hero)
config.register_player('villian', villain)

if __name__ == '__main__':
    start(config)