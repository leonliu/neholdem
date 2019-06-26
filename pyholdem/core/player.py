import uuid
from pyholdem.utils.schemas import SchemaPlayer
from pyholdem.core.constants import Constants


class Player(object):

    def __init__(self, initial_stack, name='fish'):
        self.name = name
        self.uuid = uuid.uuid4().hex
        self.stack = initial_stack
        self.position = Constants.Position.UNKNOWN
        self._cur_paid_amount = 0
        self.hole_card = []
        self._last_action = None

    @property
    def cur_paid_amount(self):
        return self._cur_paid_amount

    @property
    def last_action(self):
        return self._last_action

    def __eq__(self, other):
        return self.uuid == other.uuid

    def add_hole_card(self, cards):
        if self.hole_card:
            raise ValueError('Hole card already set!')
        if len(cards) != 2:
            raise ValueError(f'Invalid number of cards: {len(cards)}')
        self.hole_card = cards

    def reset(self):
        self.hole_card.clear()
        self.position = Constants.Position.UNKNOWN
        self._last_action = None
        self._cur_paid_amount = 0

    def award(self, amount):
        self.stack += amount

    def take_action(self, action):
        self.stack -= (action.amount - self._cur_paid_amount)
        self._cur_paid_amount = action.amount
        self._last_action = action

    def is_allin(self):
        return self._last_action and self.stack == 0

    def is_active(self):
        """Checks if player is active (not folded) or not. 
        """
        if self._last_action and self._last_action.is_fold():
            return False
        return True

    def is_smallblind(self):
        return self.position == Constants.Position.SB

    def is_button(self):
        return self.position == Constants.Position.BTN

    def is_bigblind(self):
        return self.position == Constants.Position.BB

    def is_busted(self, min_stack):
        """Checks if player is shoft of money. If player's stack is less than
        the small blind, he does not have sufficient chips to play.

        Arguments:
            min_stack {int} -- the minimal amount of stack required
        """
        return not self._last_action and self.stack < min_stack

    def is_able_to_continue(self, bet_amount):
        """Gives if player can continue betting on current round. A player is
        considered to be able to continue betting if he is:

          * not folded
          * not all-in
          * not match current bet amount in last action
          * or he is Big Blind and it is on preflop. The Big Blind is required
          to act last before the flop.

        Arguments:
            bet_amount {int} -- bet amount of current round

        Returns:
            bool -- true or false
        """
        if self.is_allin():
            return False

        if not self.is_active():
            return False

        if self.last_action and self.cur_paid_amount == bet_amount:
            if not (self.position == Constants.Position.BB and self.last_action.is_force_blind()):
                return False
        return True

    def serialize(self):
        return SchemaPlayer().dump(self)
