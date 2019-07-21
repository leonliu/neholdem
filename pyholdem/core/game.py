from pyholdem.core.dealer import Dealer
from pyholdem.core.table import Table
from pyholdem.core.player import Player
from pyholdem.utils.message import Dispatcher

class Game():

    def __init__(self):
        self.tables = {}
        self._dispatcher = Dispatcher()

    @property
    def dispatcher(self):
        return self._dispatcher

    def create_table(self, blind_amount):
        if blind_amount <= 0:
            raise ValueError(f'Invalid blind amount!')

        table = Table(blind_amount, self._dispatcher)
        table.set_dealer(Dealer(table, blind_amount))
        self.tables[table.table_id] = table
        return table

    def register_player(self, utid, name, impl, stack):
        table = self.tables.get(utid)
        if not table:
            raise ValueError(f'No table with id: {utid}')
        if not name:
            raise ValueError('Player name must be provided!')
        if not impl:
            raise ValueError('No player algorithm given!')
        if stack <= table.blind * 2:
            raise ValueError(f'Stack is too small: {stack}')

        p = Player(stack, name=name)
        if table.seat_player(p):
            table.get_dealer().register_player(p, impl)
            return True
        return False

    def start_table(self, utid, max_hands):
        if max_hands <= 0:
            raise ValueError(f'Invalid number of hands: {max_hands}')

        table = self.tables.get(utid)
        if not table:
            raise ValueError(f'No table with id: {utid}')

        table.get_dealer().start_game(max_hands)
