from pyholdem.core.dealer import Dealer
from pyholdem.core.table import Table
from pyholdem.core.player import Player
from uuid import uuid4

class Game():

    def __init__(self):
        self.tables = {}

    def create_table(self, blind_amount):
        if blind_amount <= 0:
            raise ValueError(f'Invalid blind amount!')

        table = Table(blind_amount)
        table.set_dealer(Dealer(table, blind_amount))
        table_id = uuid4().hex
        self.tables[table_id] = table
        return table_id

    def register_player(self, table_id, name, impl, stack):
        table = self.tables[table_id]
        if not table:
            raise ValueError(f'No table with id: {table_id}')
        if not name:
            raise ValueError('Player name must be provided!')
        if not impl:
            raise ValueError('No player algorithm given!')
        if stack <= table.blind * 2:
            raise ValueError(f'Stack is too small: {stack}')

        p = Player(stack, name=name)
        table.seat_player(p)
        table.get_dealer().register_player(p, impl)

    def start(self, table_id, max_hands):
        if max_hands <= 0:
            raise ValueError(f'Invalid number of hands: {max_hands}')

        table = self.tables[table_id]
        if not table:
            raise ValueError(f'No table with id: {table_id}')

        table.get_dealer().start_game(max_hands)