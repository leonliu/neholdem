import uuid
from neholdem.utils.schemas import SchemaPlayer
from neholdem.api.constants import Constants
from neholdem.core.action import Action


class Player():

    def __init__(self, initial_stack, name='hero'):
        self.name = name
        self.uuid = uuid.uuid4().hex
        self.stack = initial_stack
        self.position = Constants.Position.UNKNOWN
        self.seat_num = -1
        self._paid_amount_of_hand = 0  # total paid amount in current hand
        self._paid_amount_of_round = 0  # total paid amount in current round
        self._balance = 0
        self.hole_card = []
        self._last_action = None
        self._active = True

    @property
    def paid_amount_of_hand(self):
        return self._paid_amount_of_hand

    @property
    def paid_amount_of_round(self):
        return self._paid_amount_of_round

    @property
    def balance(self):
        return self._balance

    @property
    def last_action(self):
        return self._last_action

    # def __eq__(self, other):
    #     return (
    #         self.__class__ == other.__class__ and
    #         self.uuid == other.uuid
    #     )

    def add_hole_card(self, cards):
        """Deals hole cards to player.
        """
        if self.hole_card:
            raise ValueError('Hole card already set!')
        if len(cards) != 2:
            raise ValueError(f'Invalid number of cards: {len(cards)}')
        self.hole_card = cards

    def hand_reset(self):
        """Reset the states related to a hand of play
        """
        self.hole_card.clear()
        self.position = Constants.Position.UNKNOWN
        self._last_action = None
        self._active = True
        self._paid_amount_of_hand = 0
        self._paid_amount_of_round = 0

    def round_reset(self):
        """Reset the states related to a betting round
        """
        self._last_action = None
        self._paid_amount_of_round = 0

    def award(self, amount):
        """Adds the award of a hand of play to player if he won.

        Arguments:
            amount {int} -- amount of awarding chips
        """
        self.stack += amount
        self._balance += amount

    def take_action(self, option, amount=0):
        if amount > 0:
            self.stack -= (amount - self._paid_amount_of_round)
            self._balance -= (amount - self._paid_amount_of_round)
            self._paid_amount_of_hand += (amount - self._paid_amount_of_round)
            self._paid_amount_of_round = amount
        
        action = Action(self, option, amount, self.stack == 0)
        self._last_action = action
        self._active = not (option == Constants.Action.FOLD)
        return action

    def is_allin(self):
        """Checks if player is all-in
        """
        return self._paid_amount_of_hand > 0 and self.stack == 0

    def is_active(self):
        """Checks if player is active (not folded) or not
        """
        return self._active

    def is_smallblind(self):
        """Checks if player is Small Blind
        """
        return self.position == Constants.Position.SB

    def is_button(self):
        """Checks if player is Button
        """
        return self.position == Constants.Position.BTN

    def is_bigblind(self):
        """Checks if player is Big Blind
        """
        return self.position == Constants.Position.BB

    def is_busted(self, min_stack):
        """Checks if player is shoft of money. If player's stack is less than
        the small blind, he does not have sufficient chips to play.

        Arguments:
            min_stack {int} -- the minimal amount of stack required
        """
        return self._paid_amount_of_hand == 0 and self.stack < min_stack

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

        if self.matched_the_bet(bet_amount):
            if not (self.is_bigblind() and self.last_action.is_force_blind()):
                return False
        return True

    def matched_the_bet(self, bet_amount):
        """Checks if the last action of player has matched the maximum bet
        of ongoing round.
        """
        if self._last_action and self._last_action.amount == bet_amount:
            return True
        return False

    def serialize(self):
        return SchemaPlayer().dump(self)
