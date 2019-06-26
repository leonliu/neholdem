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

    def blind_size(self):
        return self._blind

    @property
    def recorder(self):
        return self._recorder

    @property
    def street(self):
        return self._street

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

    def is_everyone_agreed(self):
        for p in self._table.players:
            if p.last_action is None:
                # someone has not taken action yet
                return False

        if self.street == Constants.Street.PREFLOP:
            # big blind has one more chance to bet
            bb = self._table.big_blind()
            if bb.last_action and bb.last_action.option == Constants.Action.BLIND:
                if not bb.is_allin():
                    return False

        max_bet = 0
        players = self._table.get_active_players()
        for p in players:
            if p.cur_paid_amount > max_bet:
                max_bet = p.cur_paid_amount
        for p in players:
            if not p.is_allin() and p.cur_paid_amount != max_bet:
                return False

        return True

    def player_declared_action(self, player, option, amount=0):
        to_match = self.get_current_max_bet()
        pseudo = False
        plus = 0

        if option == Constants.Action.BLIND and player.is_bigblind():
            if amount < self.blind_size() * 2:
                pseudo = True
        elif option == Constants.Action.OPEN:
            if amount < self.blind_size() * 2:
                pseudo = True
        elif option == Constants.Action.CALL:
            if amount < to_match['amount']:
                pseudo = True
        elif option == Constants.Action.RAISE:
            if amount < to_match['amount']:
                pseudo = True
            plus = amount - (to_match['amount'] - to_match['plus'])

        action = Action(player, option, amount=amount, plus=plus, pseudo=pseudo)
        player.take_action(action)

        self._recorder.add_action_record(action)
        return action

    def close(self):
        self._recorder.save_street_history(self._street)

    def get_current_max_bet(self):
        return self._recorder.find_max_bet()

    def options_for_player(self, player):
        """Proposes the action options for player. Note that forced blind bets are
        not listed.
        """
        allin = player.cur_paid_amount + player.stack
        if allin < self._blind:
            # no enough money to play anymore
            return

        if player.is_allin():
            # player has all-in, no further action
            return

        if player.last_action and player.last_action.option == Constants.Action.FOLD:
            # player already folded, no further action
            return

        ret = [Action(player, Constants.Action.FOLD)]
        bet = self.can_player_open_bet(player)
        if bet:
            size = min(bet['amount'], allin) - player.cur_paid_amount
            ret.append(Action(player, Constants.Action.OPEN, amount=size))

        if self.can_player_check(player):
            ret.append(Action(player, Constants.Action.CHECK))

        bet = self.can_player_call(player)
        if bet:
            size = min(bet['amount'], allin) - player.cur_paid_amount
            ret.append(Action(player, Constants.Action.CALL, amount=size))

        bet = self.can_player_raise(player)
        if bet and allin >= (bet['amount'] - bet['plus']):
            size = min(bet['amount'], allin) - player.cur_paid_amount
            ret.append(Action(player, Constants.Action.RAISE, amount=size))

        return ret

    def can_player_open_bet(self, player):
        """Checks if the player can open a bet. Returns the minimum size of bet.
        """
        bet = self._recorder.find_max_bet()
        if bet['amount'] == 0:
            # bet not openned yet, I can do it
            return {'amount': self._blind * 2, 'plus': 0}

    def can_player_raise(self, player):
        """Checks if the player can raise. Gives the minimum amount that is required
        for the raise action in-turn. The minimum rasie amount is the size of the
        largest bet or raise has been taken so far in the current betting round. Note
        that we do not check the player's stack here.

        * A raise must be at least the amount of the minimum bet.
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
        """
        bet = self._recorder.find_max_bet()
        ret = None
        min_bet_size = self._blind * 2
        if bet['amount'] == 0:
            # checks, fold or just not opened
            pass
        elif not player.last_action or player.cur_paid_amount < bet['amount']:
            # player had not bet or does not match the current bet
            if bet['plus'] == 0 and bet['amount'] < min_bet_size:
                # no raise in this round, but an incomplete bet, minimum raise is big blind
                ret = {
                    'amount': bet['amount'] + min_bet_size,
                    'plus': min_bet_size
                }
            elif bet['plus'] == 0:
                # there is a complete bet
                ret = {
                    'amount': bet['amount'] * 2,
                    'plus': bet['amount']
                }
            else:
                # there is valid raise in this round
                ret = {
                    'amount': bet['amount'] + bet['plus'],
                    'plus': bet['plus']
                }
        else:
            pass

        return ret

    def can_player_call(self, player):
        """Checks if the player can call. At preflop street, if the big blind does
        not have sufficient money to post the required bet amount, players followed
        are still required to enter for at least the minmum bet amount, and a preflop
        raiser must at least double the size of the big blind. Note that we do not
        check the player's stack here.
        """
        bet = self._recorder.find_max_bet()
        ret = None
        min_bet_size = self._blind * 2

        if bet['amount'] == 0:
            # checks or folds or just not opened
            pass
        elif not player.last_action or player.cur_paid_amount < bet['amount']:
            if (bet['amount'] < min_bet_size) and self._street == Constants.Street.PREFLOP:
                # at preflop, big blind is the force call size
                ret = {'amount': min_bet_size, 'plus': 0}
            else:
                ret = {'amount': bet['amount'], 'plus': 0}
        else:
            pass

        return ret

    def can_player_check(self, player):
        """Gives if the player can take the check action. A player can only check if:
          * he is the first one
          * players before him folds
          * players before him checks
        """
        if not self._recorder.any_action_recorded():
            # I am the first one
            return True

        if player.last_action:
            # player has made some action, can not check
            return False

        if self._recorder.only_checks_or_folds():
            # players before him folds or checks
            return True

        return False
