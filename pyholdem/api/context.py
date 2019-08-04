from collections import defaultdict
from pyholdem.api.constants import Constants


class ActionSummary():
    def __init__(self, player, history):
        self.history = history  # the action history of a street for a player
        self.player = player  # player, identified by position, e.g. 'utg'
        self.is_limp_in = None  # for pre-flop, just call the blind
        self.is_check_in = None  # for post-flop, join the bet by check
        self.last_action_is_call = None
        self.last_action_is_raise = None
        self.last_action_is_check = None
        self.is_open_raise = None  # for pre-flop, raise after the big blind
        self.is_open_bet = None  # for post-flop, if player open betting
        self.is_first_raise = None  # the first one raised a bet
        self.is_3bet = None  # raise a raise
        self.is_4bet = None  # the third raise
        self.is_check_call = None  # check followed by a call
        self.is_check_raise = None  # check followed by a raise
        self.is_all_in = None  # made all-in
        self.is_last_raise = None  # player's raise is the last one in this round

    def analyzeActions(self, street, blind):
        first_action = self.history[0]
        if first_action['name'] == str(Constants.Action.CHECK):
            self.is_check_in = True
        elif first_action['name'] == str(Constants.Action.BET):
            self.is_open_bet = True
        elif first_action['name'] == str(Constants.Action.CALL):
            self.is_limp_in = (street == str(Constants.Street.PREFLOP)) and (
                first_action['amount'] == 2*blind)

        seond_action = self.history[1] if len(self.history) > 1 else None
        if street == str(Constants.Street.PREFLOP) and seond_action:
            self.is_limp_in = (seond_action['name'] == str(Constants.Action.CALL)) and (
                seond_action['amount'] == 2*blind)

        if seond_action and self.is_check_in:
            if seond_action['name'] == str(Constants.Action.CALL):
                self.is_check_call = True
            elif seond_action['name'] == str(Constants.Action.RAISE):
                self.is_check_raise = True

        last_action = self.history[-1]
        if last_action['name'] == str(Constants.Action.CALL):
            self.last_action_is_call = True
        elif last_action['name'] == str(Constants.Action.RAISE):
            self.last_action_is_raise = True
        elif last_action['name'] == str(Constants.Action.CHECK):
            self.last_action_is_check = True

        self.is_all_in = last_action['allin']


class Context():

    def __init__(self, ctx_data):
        # {
        #     'blind': 5,
        #     'street': 'flop',
        #     'players': [
        #         {'position': 'btn', 'paid_amount': 0, 'stack': 200},
        #         {'position': 'sb', 'paid_amount': 20, 'stack': 180},
        #         {'position': 'bb', 'paid_amount': 20, 'stack': 180},
        #         {'position': 'utg', 'paid_amount': 20, 'stack': 180}
        #     ],
        #     'community_cards': [{'value': '5d'}, {'value': 'Tc'}, {'value': 'Kh'}],
        #     'action_history': {
        #         'preflop': [
        #             {'allin': False, 'player': 'sb', 'name': 'blind', 'amount': 10},
        #             {'allin': False, 'player': 'bb', 'name': 'blind', 'amount': 20},
        #             {'allin': False, 'player': 'utg', 'name': 'call', 'amount': 20},
        #             {'allin': False, 'player': 'btn', 'name': 'fold', 'amount': 0},
        #             {'allin': False, 'player': 'sb', 'name': 'call', 'amount': 20},
        #             {'allin': False, 'player': 'bb', 'name': 'check', 'amount': 0}
        #         ],
        #         'flop': [
        #             {'allin': False, 'player': 'utg', 'name': 'call', 'amount': 20}
        #         ]
        #     }
        # }

        self.community = [x['value'] for x in ctx_data['community_cards']]
        self.blind = ctx_data['blind']
        self.street = ctx_data['street']
        self.players = ctx_data['players']
        self.action_history = ctx_data['action_history']

        # {
        #     'preflop': [
        #         ActionSummary, ActionSummary, ...
        #     ],
        #     'flop': [
        #         ActionSummary, ActionSummary, ...
        #     ]
        # }
        self.action_summary = defaultdict(list)

        self._generate_action_summary(self.action_history)

    def _generate_action_summary(self, history):
        for street in history:
            player_actions = defaultdict(list)
            for action in history[street]:
                player_actions[action['player']].append(action)

            for player in player_actions:
                summary = ActionSummary(player, player_actions[player])
                summary.analyzeActions(street, self.blind)
                self.action_summary[street].append(summary)

        for street in history:
            last_raise_player = None
            number_raises = 0
            prev_action = None

            for action in history[street]:
                if action['name'] == str(Constants.Action.RAISE):
                    number_raises += 1
                    last_raise_player = action['player']

                    summary = self.get_player_action_summary(action['player'], street)
                    summary.is_3bet = (number_raises == 2)
                    summary.is_4bet = (number_raises == 3)
                    summary.is_open_raise = (
                        prev_action == str(Constants.Action.BLIND))
                    summary.is_first_raise = (
                        number_raises == 1 and not summary.is_open_raise)

                prev_action = action['name']

            if last_raise_player:
                summary = self.get_player_action_summary(last_raise_player, street)
                summary.is_last_raise = True

    def get_player_action_summary(self, player, street):
        summaries = self.action_summary[street]
        ret = None
        if not summaries:
            return ret

        for summary in summaries:
            if summary.player == player:
                ret = summary
                break
        return ret

    def get_position_info(self, me):
        ep = []
        lp = []
        my_index = None
        for i, player in enumerate(self.players):
            if player['position'] == me:
                my_index = i
                break

        for i, player in enumerate(self.players):
            if i < my_index:
                ep.append(player['position'])
            elif i > my_index:
                lp.append(player['position'])

        return {
            'ep': ep,
            'lp': lp
        }
