from pyholdem.core.constants import Constants


class Recorder():

    def __init__(self):
        """A recorder records betting history for rounds of a hand. The action
        information for current round of betting is stored in cur_round_history.
        When the round is finished, the data is stored to all_round_history.
        """
        self._cur_round_history = []
        self._all_round_history = {}

    def add_action_record(self, action):
        # TODO: serialze action object data to dict
        self._cur_round_history.append(action)

    def save_street_history(self, street):
        self._all_round_history[street] = self._cur_round_history[::]
        self._cur_round_history.clear()

    def clear_history(self):
        self._all_round_history.clear()
        self._cur_round_history.clear()

    def serialize(self, hand_num):
        with open('history.txt', 'a+') as f:
            for k in self._all_round_history:
                f.write(f'*** {k.name} ***')
                for action in self._all_round_history[k]:
                    if action.amount > 0:
                        f.write(f'{action.player.name}: {str(action.option)} {action.amount}')
                    else:
                        f.write(f'{action.player.name}: {str(action.option)}')

    def any_action_recorded(self):
        return len(self._cur_round_history) != 0 

    def player_has_raised(self, player):
        for r in reversed(self._cur_round_history):
            if (r.player == player) and (r.option == Constants.Action.RAISE):
                return True
        return False

    def player_has_bet(self, player):
        for r in reversed(self._cur_round_history):
            if (r.player == player) and (r.option == Constants.Action.OPEN):
                return True
        return False

    def only_checks_or_folds(self):
        for r in self._cur_round_history:
            if r.option not in [Constants.Action.CHECK, Constants.Action.FOLD]:
                return False

        return True

    def find_max_bet(self):
        """Finds the maximum bet amount and maximum plus for raise so far in
        current betting round. Note that the amount and plus might not be of
        same action.
        """
        actions = []
        for r in reversed(self._cur_round_history):
            if r.option in [Constants.Action.OPEN, Constants.Action.BLIND]:
                actions.append(r)
                break
            elif r.option == Constants.Action.RAISE:
                actions.append(r)
                if not r.pseudo:
                    break

        if not actions:
            return {'amount': 0, 'plus': 0}

        amount = plus = pseudo_raise_combin = 0
        for r in actions:
            if amount < r.amount:
                amount = r.amount
            if not r.pseudo:
                if plus < r.plus:
                    plus = r.plus
            else:
                pseudo_raise_combin += r.plus

        plus = max(plus, pseudo_raise_combin)
        return {'amount': amount, 'plus': plus}
