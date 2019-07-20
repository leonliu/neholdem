from pyholdem.core.game import Game
from pyholdem.api.table import Table as TableWrapper


def setup_config(max_hand, stack, blind_amount):
    return TableConfig(max_hand, stack, blind_amount)


def start(config):
    config.validate()
    game = Game()
    table = game.create_table(config.blind_amount)
    for k, v in config.players:
        if game.register_player(table, k, v, config.stack):
            v.set_table(TableWrapper(table))
    game.start_table(table.table_id, config.max_hands)


class TableConfig(object):

    def __init__(self, max_hand, full_stack_buyin, blind_amount):
        self.players = {}
        self.blind_amount = blind_amount
        self.max_hand = max_hand
        self.stack = full_stack_buyin

    def register_player(self, name, impl):
        if self.players[name.strip()]:
            return f'Player {name} is already registered!'
        self.players[name.strip()] = impl

    def validate(self):
        if len(self.players) < 2:
            raise Exception('Less than 2 players!')
        if self.stack <= 0:
            raise Exception(f'Invalid stack: {self.stack}')
        if self.blind_amount <= 0:
            raise Exception(f'Invalid blind size: {self.blind_amount}')
        if self.max_hand <= 0:
            raise Exception(f'Invalid hands number to play: {self.max_hand}')
