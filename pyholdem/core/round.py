import numpy as np
from functools import reduce
from collections import defaultdict
from pyholdem.core.action import Action
from pyholdem.core.constants import Constants


class Round(object):
    """A betting round. The basic poker rule is: To open a betting, a minimum of
    amount stake is required, which is no less than big blind size. To raise a 
    bet, the raised part must be at least equal to the amount of the previous
    bet or raise.

    All-in before the deal, any player in the BB position with insufficient chips
    to cover the small blind post will NOT be dealt in. If the player is all-in
    for part of the big blind, players to act must call the complete amount of
    the big blind to call. In preflop the BB is the FORCED bet.

    For incomplete bet for raise, the 'full bet' rule is used, if the amount of 
    an all-in bet is less than the minimum bet, or if the amount of an all-in raise
    is less than the full amount of the previous raise, it does not constitute
    a real raise, and therefore does NOT open the betting action. In these cases,
    the pseudo-raise is treated as a 'call' plus some extra money. The pseudo-bet
    can be treated as 'check' with some extra money. The incomplete bet or raise
    can be called though.

    When someone goes all-in with less than the minimum bet size, a player has
    the option of just calling the all-in amount. If a player goes all-in for an
    amount that is less than the minimum bet, a player who wants to raise must
    raise at least the amount of the minimum bet. For example, if the minimum bet
    is $100, and a player goes all-in on the flop for 20, a player may fold, call
    20, or raise to at least a total of 120.

    The fairness of the game is: In general, if you have only X chips left and 
    are all-in, I should be able to call you for X.
    """

    def __init__(self, street, blind, table, recorder):
        self._street = street
        self._blind = blind
        self._recorder = recorder
        self._table = table
        self._open_bet_amount = 0
        self._max_bet_amount = 0
        self._max_raised_amount = 0
        self._pseudo_raise_amount = 0

    def blind_size(self):
        return self._blind

    @property
    def recorder(self):
        return self._recorder

    @property
    def street(self):
        return self._street

    @property
    def max_bet_amount(self):
        return self._max_bet_amount

    @property
    def max_raised_amount(self):
        return self._max_raised_amount

    @property
    def pseudo_raise_amount(self):
        return self._pseudo_raise_amount

    def is_all_folded_but_one(self):
        """All players except one have folded.
        """
        return len(self._table.get_active_players()) == 1

    def is_everyone_allin(self):
        """Checks if every player made all-in.
        """
        for p in self._table.get_active_players():
            if not p.is_allin():
                return False
        return True

    def player_declared_action(self, player, option, amount):
        """* A raise must be at least the amount of the minimum bet.
          Example: 50/100 blind, Flop
          Player A: 60 all-in
          Player B may fold, call 60, or raise at least a total of 160

        * A raise must be at least the size of the largest previous bet or raise of
        the current betting round.
          Example: 50/100 blind, Flop
          Player A(SB): Open 120
          Player B: raise to 240
          Player C: raise to 380
          Player D: must raise to at least 520

        * An incomplete bet or raise with insufficient chips does not re-open the
        betting.
          Example: 50/100 blind, Flop
          Player A: Open 100
          Player B: raise to 200
          Player C: all-in with 260
          A: calls 260
          B: can not raise again, because C does not re-open the betting.

        * Multiple all-in wagers, each of an amount too small to qualify a raise,
        still act as a raise and can re-open the betting if the resulting wager
        size accumulated qualifies a raise.
          Example: 50/100 blind, Flop
          Player A: open 100
          Player B: raise to 200
          Player C: all-in 270
          Player D: all-in 350

          Player D's action re-open the betting to player B, simply because B had
          originally raised for 100 and when the betting comes back to him, the
          raised amount is 150(350-200), qualified as a valid raise.

        Returns:
            [Action] -- created Action instance
        """
        if option == Constants.Action.BET:
            self._open_bet_amount = amount

        if option == Constants.Action.RAISE:
            raised_amount = amount - self._max_bet_amount
            if self._max_raised_amount == 0:
                mini_raise_required = self._blind * 2
                if mini_raise_required < self._open_bet_amount:
                    mini_raise_required = self._open_bet_amount

                if raised_amount < mini_raise_required:
                    self._pseudo_raise_amount += raised_amount
                else:
                    self._max_raised_amount = raised_amount

                if self._pseudo_raise_amount >= mini_raise_required:
                    self._max_raised_amount = self._pseudo_raise_amount
                    self._pseudo_raise_amount = 0
            elif raised_amount < self._max_raised_amount:
                self._pseudo_raise_amount += raised_amount
                
                if self._pseudo_raise_amount >= self._max_raised_amount:
                    self. 
            else:
                self._max_raised_amount = raised_amount

            if self._max_raised_amount == 0:
                if self._pseudo_raise_amount >= self._blind * 2:
                    self._max_raised_amount = self._pseudo_raise_amount
                    self._pseudo_raise_amount = 0
            elif self._pseudo_raise_amount > self._max_raised_amount:
                self._max_raised_amount = self._pseudo_raise_amount
                self._pseudo_raise_amount = 0

        if amount > self._max_bet_amount:
            self._max_bet_amount = amount

        action = player.take_action(option, amount)
        self._recorder.add_action_record(action, self._street)
        return action

    def close(self):
        self._table.round_reset()

    def options_for_player(self, player):
        """Proposes the action options for player. Note that forced blind bets are
        not listed.
        """
        options = list()
        if self._can_player_fold(player):
            action = Action(player, Constants.Action.FOLD)
            options.append(action)

        result = self._can_player_open_bet(player)
        if result[0]:
            action = Action(player, Constants.Action.BET, result[1])
            options.append(action)

        if self._can_player_check(player):
            action = Action(player, Constants.Action.CHECK)
            options.append(action)

        result = self._can_player_call(player)
        if result[0]:
            action = Action(player, Constants.Action.CALL, result[1])
            options.append(action)

        result = self._can_player_raise(player)
        if result[0]:
            action = Action(player, Constants.Action.RAISE, result[1])
            options.append(action)

        return options

    def _can_player_fold(self, player):
        if not player.is_active():
            # player already folded
            return False
        if player.is_allin():
            # player has all-in
            return False
        return True

    def _can_player_open_bet(self, player):
        """Checks if the player can open a bet. Returns the minimum size of bet.
        """
        if player.last_action:
            # player has taken certain action, can not open bet
            return (False, 0)

        if self._max_bet_amount == 0:
            # betting is not opened, you can do it
            return (True, min(self._blind * 2, player.stack))

        return (False, 0)

    def _can_player_raise(self, player):
        """Checks if the player can raise. Gives the minimum amount that is required
        for the raise action in-turn. The minimum rasie amount is the size of the
        largest bet or raise has been taken so far in the current betting round.
        """
        if self._max_bet_amount == 0:
            return (False, 0)

        # when we ask next player on the table, whether the player has matched
        # the bet, or folded, or all-in is checked. Anyway we make double check
        # here.
        if player.last_action and player.last_action.amount == self._max_bet_amount:
            # player has already match the bet
            return (False, 0)

        if player.is_allin():
            # player has made all-in
            return (False, 0)

        if not player.is_active():
            # player has folded
            return (False, 0)

        # check if player has raised and no one made a valid raise thereafter
        if player.last_action and player.last_action.is_raise():
            if self._max_bet_amount - player.last_action.amount < self._max_raised_amount:
                return (False, 0)

        # check player stack, player do not have enough stack to raise
        if player.stack + player.paid_amount_of_round <= self._max_bet_amount:
            return (False, 0)

        # raise amount is at least big blind or the open bet amount
        raise_amount = self._max_raised_amount
        if raise_amount == 0:
            if self._open_bet_amount < self._blind * 2:
                raise_amount = self._blind * 2
            else:
                raise_amount = self._open_bet_amount

        to_paid = self._max_bet_amount + raise_amount - player.paid_amount_of_round
        return (True, min(to_paid, player.stack))

    def _can_player_call(self, player):
        """Checks if the player can call. At preflop street, if the big blind does
        not have sufficient money to post the required bet amount, players followed
        are still required to enter for at least the minmum bet amount, and a preflop
        raiser must at least double the size of the big blind. Note that we do not
        check the player's stack here.
        """
        if self._max_bet_amount == 0:
            return (False, 0)

        # when we ask next player on the table, whether the player has matched
        # the bet, or folded, or all-in is checked. Anyway we make double check
        # here.
        if player.last_action and player.last_action.amount == self._max_bet_amount:
            # player has already match the bet
            return

        if player.is_allin():
            # player has made all-in
            return

        if not player.is_active():
            # player has folded
            return

        if self._max_bet_amount < self._blind * 2 and self._street == Constants.Street.PREFLOP:
            # at preflop, big blind is the force call size
            to_paid = self._blind * 2 - player.paid_amount_of_round
            return (True, min(to_paid, player.stack))

        to_paid = self._max_bet_amount - player.paid_amount_of_round
        return (True, min(to_paid, player.stack))

    def _can_player_check(self, player):
        """Gives if the player can take the check action. A player can only check if:
          * he is the first one
          * players before him folds
          * players before him checks
        """
        if player.last_action:
            # player has taken certain action, can not check
            return False
        if self._max_bet_amount == 0:
            # no one bets or just not opened
            return True

        return False
