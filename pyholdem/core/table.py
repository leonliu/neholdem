import weakref
from uuid import uuid4
from itertools import cycle
from functools import reduce
from pyholdem.core.seat import Seat
from pyholdem.core.recorder import Recorder
from pyholdem.core.pot import Pot
from pyholdem.core.dealer import Dealer
from pyholdem.api.constants import Constants
from pyholdem.utils.config import Config


class Table():
    """A poker table typically consists of between 2 and 9 players. The table
    has a maximum of 9 players.
    """

    # This hard-coded mapping is ugly, but I can not find a better solution
    POSITION_MAP = {
        2: [
            Constants.Position.BTN,
            Constants.Position.BB
        ],
        3: [
            Constants.Position.BTN,
            Constants.Position.SB,
            Constants.Position.BB
        ],
        4: [
            Constants.Position.BTN,
            Constants.Position.SB,
            Constants.Position.BB,
            Constants.Position.UTG
        ],
        5: [
            Constants.Position.BTN,
            Constants.Position.SB,
            Constants.Position.BB,
            Constants.Position.UTG,
            Constants.Position.CO
        ],
        6: [
            Constants.Position.BTN,
            Constants.Position.SB,
            Constants.Position.BB,
            Constants.Position.UTG,
            Constants.Position.HJ,
            Constants.Position.CO
        ],
        7: [
            Constants.Position.BTN,
            Constants.Position.SB,
            Constants.Position.BB,
            Constants.Position.UTG,
            Constants.Position.UTG_1,
            Constants.Position.HJ,
            Constants.Position.CO
        ],
        8: [
            Constants.Position.BTN,
            Constants.Position.SB,
            Constants.Position.BB,
            Constants.Position.UTG,
            Constants.Position.UTG_1,
            Constants.Position.UTG_2,
            Constants.Position.HJ,
            Constants.Position.CO
        ],
        9: [e for e in Constants.Position if e != Constants.Position.UNKNOWN]
    }

    def __init__(self, blind, dispatcher, num_of_seats=6):
        """Poker table. A table is used through the lifecycle of all games.

        Arguments:
            blind {int} -- size of small blind

        Keyword Arguments:
            num_of_seats {int} -- number of seats configured (default: {6})
        """
        self._table_id = uuid4().hex
        self._blind = blind
        self._seats = [Seat(i) for i in range(num_of_seats)]
        self._players = []
        self._iterator = None
        self._community_cards = []
        self._dispatcher = dispatcher
        self._recorder = Recorder()
        self._dealer = Dealer(self, blind)
        self._config = Config()

    @property
    def table_id(self):
        return self._table_id

    @property
    def community_cards(self):
        return self._community_cards[::]

    @property
    def blind(self):
        return self._blind

    @property
    def players(self):
        return self._players

    @property
    def seats(self):
        return self._seats[::]

    @property
    def dispatcher(self):
        return self._dispatcher

    @property
    def recorder(self):
        return self._recorder

    @property
    def dealer(self):
        return self._dealer

    @property
    def config(self):
        return self._config

    def get_player(self, uuid):
        for hero in self._players:
            if hero.uuid == uuid:
                return hero
        return None

    def create_pot(self):
        return Pot(self._players)

    def curr_pot(self):
        return Pot.calc_pot_amount(self._players)

    def curr_street(self):
        return self._dealer.round.street

    def curr_raise_amount(self):
        return max(self._dealer.round.max_raised_amount, self._dealer.round.min_raise_required)

    def curr_bet_amount(self):
        return self._dealer.round.max_bet_amount

    def seat_player(self, player, impl):
        """Arrange a vacant seat for the player. Note that we do not check if
        the player has a seat or not. The player can ONLY be seated at the begining
        of the game.

        Arguments:
            player {Player} -- player to be seated
            impl {Client} -- user implementation of player
        """
        for seat in self._seats:
            if seat.is_empty():
                seat.sitdown(player)
                self._players.append(player)
                self._dealer.register_player(player, impl)
                return True
        return False

    def start_game(self, max_hands):
        self._dealer.start_game(max_hands)

    def has_vacant_seat(self):
        for seat in self._seats:
            if not seat.is_empty():
                return seat
        return None

    def player_leave(self, player):
        """Player leaves the table. This could be happen only at the end of the game.

        Arguments:
            player {Player} -- player who leaves the table
        """
        for seat in self._seats:
            if not seat.is_empty() and seat.player == player:
                seat.leave(player)
                self._players.remove(player)

    def hand_reset(self):
        self._community_cards.clear()
        for seat in self._seats:
            seat.hand_reset()
        self._recorder.clear_history()

    def round_reset(self):
        for seat in self._seats:
            seat.round_reset()

    def add_community_card(self, cards):
        if len(self._community_cards) == 5:
            raise ValueError('Already have 5 cards on board!')

        self._community_cards += cards
        return self._community_cards

    def small_blind(self):
        """Returns the small blind position player. If it is heads-up, the small
        blind is also the button.
        """
        if len(self._players) == 2:
            for player in self._players:
                if player.position == Constants.Position.BTN:
                    return player
        else:
            for player in self._players:
                if player.position == Constants.Position.SB:
                    return player
        return None

    def big_blind(self):
        """Return the player at big blind position.
        """
        for player in self._players:
            if player.position == Constants.Position.BB:
                return player
        return None

    def button(self):
        """Returns the player at button position.
        """
        for player in self._players:
            if player.position == Constants.Position.BTN:
                return player
        return None

    def shift_button(self, move=True):
        """Shift the button position. This should be called before new hand starts.
        Players are arranged in betting order and the button position is always the
        last.

        It assumes that all players on the table can play because it is just starts.

        After the button is shifted, there SHOULD be no change of the player position
        until the next hand starts.
        """
        num_of_players = len(self._players)
        positions = Table.POSITION_MAP[num_of_players]
        for i in range(num_of_players):
            self._players[i].position = positions[i]

        # move the button to the end
        if move:
            btn = self._players.pop(0)
            self._players.append(btn)

    def first_player(self, street):
        """Which one is the first to bet. For non heads-up, on preflop round, the
        Small Blind and Big Blind are obliged to post 'live bet', the betting starts
        from the one left to Big Blind. For other streets, it starts from small
        blind. The players are in order of 'SB, BB, UTG, ..., CO, BTN'.

        For heads-up, there are only 2 players (BTN, BB). Button position player
        posts Small Blind and Big Blind position player posts big blind. The Button
        player acts first on pre-flop and the Big Blind player acts first on the
        flop, turn and river.

        Arguments:
            street {Constants.Street} -- street of deal
        """
        playables = list(
            filter(lambda x: x.is_able_to_continue(0), self._players))
        if len(playables) < 2:
            return None

        # reset the cyclic iterator
        self._iterator = cycle(self._players)
        first = None
        num_of_players = len(self._players)

        if num_of_players == 2:  # heads-up
            if street == Constants.Street.PREFLOP:
                next(self._iterator)
                first = next(self._iterator)  # button
            else:
                first = next(self._iterator)
        elif street == Constants.Street.PREFLOP:
            for _ in range(3):
                first = next(self._iterator)  # UTG
        else:
            first = next(self._iterator)
            if not first.is_able_to_continue(0):
                first = self.next_player(first, 0)
        return first

    def next_player(self, current, bet_amount):
        """Gets the next player in betting order. The player shall be able to
        bet, e.g. not folded or all-in.

        Arguments:
            current {Player} -- current player on bet
            bet_amount {int} -- the max bet amount made so far

        Returns:
            Player -- the next player to declare action
        """
        next_one = None
        while not next_one:
            player = next(self._iterator)
            if player == current or player.is_able_to_continue(bet_amount):
                next_one = player

        if next_one == current:
            next_one = None
        return next_one

    def get_active_players(self):
        """Gets active players. A player is consider active if he is still in the
        hand (not folded). The returned players are arranged in betting order and
        the button position player is always the last one.
        """
        return list(filter(lambda x: x.is_active(), self._players))

    def get_players_with_stack(self):
        """Gets players who has enough stack to play.
        """
        return list(filter(lambda x: not x.is_busted(self._blind), self._players))

    def get_busted_players(self):
        """Get players that are short of money to continue playing.
        """
        return list(filter(lambda x: x.is_busted(self._blind), self._players))

    def is_all_folded_but_one(self):
        """All players except one have folded.
        """
        n = reduce(lambda n, x: n+1 if x.is_active() else n, self._players, 0)
        return n == 1

    def is_everyone_allin(self):
        """Checks if every player made all-in.
        """
        active_players = list(filter(lambda x: x.is_active(), self._players))
        return all(x.is_allin() for x in active_players)
