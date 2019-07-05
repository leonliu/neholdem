from functools import reduce
from collections import defaultdict
from pyholdem.core.constants import Constants


class Recorder():

    def __init__(self):
        """A recorder records betting history for rounds of a hand. 
        """
        self._hand_history = defaultdict(list)

    @property
    def hand_history(self):
        return self._hand_history

    def add_action_record(self, action, street):
        self._hand_history[street].append(action)

    def clear_history(self):
        self._hand_history.clear()

    def get_player_action_history(self, player_id):
        """Get player's action hisotry for current hand. Returns a dictionary
        contains list of actions for each street.
          {
              'preflop': [
                  ['bet', 200],
                  ['raise', 500]
              ],
              'flop': [
                  ['call', 100],
                  ['fold']
              ]
          }

        Arguments:
            player_id {int} -- player's id
        """
        history = {}
        for street in self._hand_history:
            actions = list(filter(lambda x: x.player.player_id ==
                                  player_id, self._hand_history[street]))
            records = list()
            for action in actions:
                records.append([action.name(), action.amount])
            history[str(street)] = records

        return history

    def serialize(self, hand_num):
        # TODO: save to mysql
        with open('history.txt', 'a+') as f:
            f.write(f"hand #{hand_num}, Hold'em No Limit")
            for k in self._hand_history:
                f.write(f'*** {k.name} ***')
                for action in self._hand_history[k]:
                    if action.amount > 0:
                        f.write(
                            f'{action.player.name}: {action.name()} {action.amount}')
                    else:
                        f.write(f'{action.player.name}: {action.name()}')
