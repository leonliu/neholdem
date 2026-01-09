from neholdem.core.table import Table
from neholdem.core.player import Player
from neholdem.utils.message import Dispatcher

class Game():

    def __init__(self):
        self.tables = {}
        self._dispatcher = Dispatcher()

    @property
    def dispatcher(self):
        return self._dispatcher

    def create_table(self, config):
        table = Table(config, self._dispatcher)
        self.tables[table.table_id] = table
        return table

    def register_player(self, config, utid, name, impl):
        table = self.tables.get(utid)
        if not table:
            raise ValueError(f'No table with id: {utid}')
        if not name:
            raise ValueError('Player name must be provided!')
        if not impl:
            raise ValueError('No player algorithm given!')

        return table.seat_player(Player(config.stack, name=name), impl)

    def start_table(self, utid, max_hands):
        if max_hands <= 0:
            raise ValueError(f'Invalid number of hands: {max_hands}')

        table = self.tables.get(utid)
        if not table:
            raise ValueError(f'No table with id: {utid}')

        table.start_game(max_hands)
