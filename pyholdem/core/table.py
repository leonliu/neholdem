import weakref
from itertools import cycle
from pyholdem.core.seat import Seat
from pyholdem.core.constants import Constants


class Table(object):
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

    def __init__(self, blind, num_of_seats=6):
        """Poker table. A table is used through the lifecycle of all games.

        Arguments:
            blind {int} -- size of small blind

        Keyword Arguments:
            num_of_seats {int} -- number of seats configured (default: {6})
        """
        self._blind = blind
        self._seats = [Seat(i) for i in range(num_of_seats)]
        self._players = []
        self._iterator = None
        self._community_cards = []

    @property
    def community_cards(self):
        return self._community_cards[::]

    @property
    def blind(self):
        return self._blind

    @property
    def players(self):
        return self._players

    def set_dealer(self, dealer):
        self._dealer = weakref.proxy(dealer)

    def get_dealer(self):
        return self._dealer

    def seat_player(self, player):
        """Arrange a vacant seat for the player. Note that we do not check if
        the player has a seat or not. The player can ONLY be seated at the begining
        of the game.

        Arguments:
            player {Player} -- player to be seated
        """
        for seat in self._seats:
            if seat.is_empty():
                seat.sitdown(player)
                self._players.append(player)
                return True
        return False

    def has_vacant_seat(self):
        for seat in self._seats:
            if not seat.is_empty():
                return seat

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

    def shift_button(self):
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
        num_playables = 0
        for player in self._players:
            if player.is_active() and not player.is_allin():
                num_playables += 1

        if num_playables < 2:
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
                if first.is_allin() or not first.is_active():
                    first = None
                btn = self._players[1]
                if btn.is_allin() or not btn.is_active():
                    first = None
        elif street == Constants.Street.PREFLOP:
            for _ in range(3):
                first = next(self._iterator)  # UTG
        else:
            iter_cnt = 0
            while not first and iter_cnt < num_of_players:
                first = next(self._iterator)
                iter_cnt += 1
                if first.is_allin() or not first.is_active():
                    first = None
        return first

    def next_player(self, current, bet_amount):
        next_one = None
        while not next_one and next_one != current:
            next_one = next(self._iterator)
            if not next_one.is_able_to_continue(bet_amount):
                next_one = None

        if next_one == current:
            next_one = None
        return next_one

    def get_active_players(self):
        """Gets active players. A player is consider active if he is still in the
        hand (not folded). The returned players are arranged in betting order and
        the button position player is always the last one.
        """
        players = []
        for p in self._players:
            if p.is_active():
                players.append(p)
        return players

    def get_players_with_stack(self):
        """Gets players who has enough stack to play.
        """
        players = []
        for p in self._players:
            if not p.is_busted(self._blind):
                players.append(p)
        return players

    def get_busted_players(self):
        """Get players that are short of money to continue playing.
        """
        players = []
        for p in self._players:
            if p.is_busted(self._blind):
                players.append(p)
        return players
