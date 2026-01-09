from neholdem.core.game import Game
from neholdem.utils.config import Config


def start(players):
    if not isinstance(players, list):
        raise ValueError('must have a list input')
    if len(players) < 2:
        raise ValueError('requires at least 2 players')
    config = Config()
    if config.num_of_seats < 2:
        raise ValueError(
            f'Config: invalid num_of_seats ({config.num_of_seats})')
    if config.blind <= 0:
        raise ValueError(f'Config: invalid blind ({config.blind})')
    if config.stack <= 20 * config.blind:
        raise ValueError(f'Config: invalid stack ({config.stack})')
    if config.num_hands <= 0:
        raise ValueError(f'Config: invalid num_hands ({config.num_hands})')

    game = Game()
    table = game.create_table(config)
    for p in players:
        game.register_player(config, table.table_id, p.name, p)
    game.start_table(table.table_id, config.num_hands)
