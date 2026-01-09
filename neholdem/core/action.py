from neholdem.utils.schemas import SchemaAction
from neholdem.api.constants import Constants


class Action(object):

    def __init__(self, player, option, amount=0, allin=False):
        """An action describes how player bets in the game. There are two types
        of actions that can be performed: opening actions and closing actions.

        Opening actions are OPEN, RAISE, once the actions has been opened, all
        other players still left in the hand are required to act again.

        Closing actions are FOLD, CHECK, CALL. A closing action moves play on to
        the next round or ends the hand.

        Arguments:
            player {Player} -- player hero take the action
            option {Constants.Action} -- action type

        Keyword Arguments:
            amount {int} -- amount of bet (default: {0})
            allin {bool} -- if action is all-in call, open, or raise(default: {False})
        """
        self._player = player
        self._option = option
        self._amount = amount
        self._allin = allin

    @property
    def player(self):
        return self._player

    @property
    def option(self):
        return self._option

    @property
    def amount(self):
        return self._amount

    @property
    def is_allin(self):
        return self._allin

    def name(self):
        if not self._allin:
            return str(self._option)
        else:
            return 'allin'

    def is_check(self):
        return self._option == Constants.Action.CHECK

    def is_open_bet(self):
        return self._option == Constants.Action.BET

    def is_force_blind(self):
        return self._option == Constants.Action.BLIND

    def is_call(self):
        return self._option == Constants.Action.CALL

    def is_raise(self):
        return self._option == Constants.Action.RAISE

    def is_fold(self):
        return self._option == Constants.Action.FOLD

    def serialize(self):
        return SchemaAction().dump(self)
