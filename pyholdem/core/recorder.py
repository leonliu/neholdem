from functools import reduce
from collections import defaultdict
import pandas as pd
from pyholdem.api.constants import Constants
from pyholdem.utils.schemas import SchemaRecorder


class Recorder():

    def __init__(self):
        """A recorder records betting history for rounds of a hand. 
        """
        col_names = ['table', 'hand', 'street', 'community',
                     'pot', 'player', 'position', 'stack',
                     'paid', 'hole', 'action', 'amount']
        self._hdf = pd.DataFrame(columns=col_names)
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
        # 时间轴维度，包括多人，轮次组织
        # 按照人的维度，单人的下注历史
        # 加工：时间轴维度，check-call, check-raise, 3B，4B，limp
        # 前位：limp // flop, raise, check, check_call//flop-, check_raise//flop-, open_raise（翻前，大盲之后raise的动作）//preflop, bet//flop, raise
        # 后位：raise_3bet, raise_4bet, raise_allin, call, last_raise, fold
        # 上述为非当前轮的信息
        # 当前轮的另外提供api返回

        history = {}
        for street in self._hand_history:
            actions = list(filter(lambda x: x.player.uuid ==
                                  player_id, self._hand_history[street]))
            records = [(x.name(), x.amount) for x in actions]
            history[street] = records

        return history

    def serialize(self):
        return SchemaRecorder().dump(self)['hand_history']

    def save(self, hand_num):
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
