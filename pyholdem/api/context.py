from collections import defaultdict, Counter
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card
from pyholdem.utils.evaluator import Evaluator


def prepare_raise(hero, factor, options):
    if factor < 1:
        raise ValueError('raise factor must be greater than 1!')

    raise_option = list(
        filter(lambda x: x['name'] == Constants.RAISE, options))
    if not raise_option:
        raise ValueError('raise is not a valid option!')

    amount = min(hero['stack'], raise_option[0]['amount'] * factor)
    return prepare_action(Constants.RAISE, amount=amount)


def prepare_bet(ctx, hero, percent_of_pot, options):
    if percent_of_pot <= 0:
        raise ValueError('percent must be greater than 0!')

    bet_option = list(filter(lambda x: x['name'] == Constants.BET, options))
    if not bet_option:
        raise ValueError('bet is not a valid option!')

    amount = min(hero['stack'], int(ctx.pot * percent_of_pot))
    return prepare_action(Constants.BET, amount=amount)


def prepare_allin(hero, options):
    bet_option = list(filter(lambda x: x['name'] == Constants.BET, options))
    if bet_option:
        return prepare_action(Constants.BET, amount=hero['stack'])

    raise_option = list(
        filter(lambda x: x['name'] == Constants.RAISE, options))
    if raise_option:
        return prepare_action(Constants.RAISE, amount=hero['stack'])

    raise ValueError('No valid option for all-in!')


def prepare_call(hero, options):
    call_option = list(filter(lambda x: x['name'] == Constants.CALL, options))
    if not call_option:
        raise ValueError('call is not a valid option!')

    return prepare_action(Constants.CALL, amount=call_option[0]['amount'])


def prepare_action(action, amount=0):
    return {"action": action, "amount": amount}


def compare_rank(mine, other):
    """check if the card rank is greater than other.
    Arguments:
        mine {str} -- e.g. 'As'
        other {str} -- e.g. 'Kd'

    ret:
        1, if greater; 0, if equal; -1, if less
    """
    card1 = Card(mine)
    card2 = Card(other)
    ret = 0
    if card1.rank > card2.rank:
        ret = 1
    elif card1.rank < card2.rank:
        ret = -1

    return ret


def max_rank(mine, others):
    """get the one who has highest rank from mine card and given cards

    Arguments:
        mine {str} -- e.g. 'As'
        others {list} -- ['5d', 'Kh', '9c']

    Returns:
        int -- the highest card rank
    """
    cards = [Card(x) for x in [mine] + others]
    highest = max([x.rank for x in cards])
    return Constants.CardRank(highest)


def evaluate_hole(hero):
    if len(hero['hole_card']) != 2:
        raise ValueError('must have 2 hole cards!')

    card1 = Card(hero['hole_card'][0])
    card2 = Card(hero['hole_card'][1])
    if abs(card1.rank - card2.rank) == 1:
        if card1.suit == card2.suit:
            return Constants.HoleCardPattern.SUITED_N_CONNECTED
        return Constants.HoleCardPattern.CONNECTED

    if card1.rank == card2.rank:
        return Constants.HoleCardPattern.PAIR

    if card1.suit == card2.suit:
        return Constants.HoleCardPattern.SUITED


def evaluate_completed_hand(ctx, hero):
    hole_cards = [Card(card_str) for card_str in hero['hole_card']]
    community_cards = [Card(card_str) for card_str in ctx.community]
    (rank, best_hand) = Evaluator.evaluate(hole_cards, community_cards)

    if set(hole_cards).isdisjoint(set(best_hand)):
        return Constants.HandPattern.MISS

    rank_level = Evaluator.get_hand_rank_class(rank)
    c1_rank = hole_cards[0].rank
    c2_rank = hole_cards[1].rank
    ret = Constants.HandPattern.MISS
    tbd = False

    if rank_level == Constants.RankOfHand.STRAIGHT_FLUSH:
        ret = Constants.HandPattern.STRAIGHT_FLUSH
    elif rank_level == Constants.RankOfHand.FOUR_OF_A_KIND:
        rank_counter = Counter([x.rank for x in community_cards])
        if rank_counter.most_common(1)[0][1] < 4:
            ret = Constants.HandPattern.FOUR_OF_KIND
    elif rank_level == Constants.RankOfHand.FULL_HOUSE:
        ret = Constants.HandPattern.FULL_HOUSE
    elif rank_level == Constants.RankOfHand.FLUSH:
        ret = Constants.HandPattern.FLUSH
    elif rank_level == Constants.RankOfHand.STRAIGHT:
        ret = Constants.HandPattern.STRAIGHT
    elif rank_level == Constants.RankOfHand.THREE_OF_A_KIND:
        rank_counter = Counter([x.rank for x in community_cards])
        if rank_counter.most_common(1)[0][1] == 2:
            ret = Constants.HandPattern.TRIPLE
        elif rank_counter.most_common(1)[0][1] == 1:
            ret = Constants.HandPattern.SET
    elif rank_level == Constants.RankOfHand.TWO_PAIR:
        rank_counter = Counter([x.rank for x in best_hand])
        if rank_counter[c1_rank] == rank_counter[c2_rank] == 2:
            if c1_rank != c2_rank:
                ret = Constants.HandPattern.TWO_PAIR
            else:
                # we have one pair and it contributes to the best hand
                tbd = True
        elif rank_counter[c1_rank] == 2 or rank_counter[c2_rank] == 2:
            tbd = True
        else:
            ret = Constants.HandPattern.MISS

    if rank_level == Constants.RankOfHand.ONE_PAIR or tbd:
        highest = max([x.rank for x in best_hand])
        lowest = min([x.rank for x in best_hand])
        rank_counter = Counter([x.rank for x in best_hand])

        if c1_rank == c2_rank:
            if c1_rank == highest:
                ret = Constants.HandPattern.SUPER_PAIR
            elif c1_rank == lowest:
                ret = Constants.HandPattern.LOW_PAIR
            else:
                ret = Constants.HandPattern.MID_PAIR
        else:
            pair_rank = -1
            if rank_counter[c1_rank] == 2:
                pair_rank = c1_rank
            elif rank_counter[c2_rank] == 2:
                pair_rank = c2_rank
            if pair_rank < 0:
                ret = Constants.HandPattern.MISS
            elif pair_rank == highest:
                ret = Constants.HandPattern.HIGH_PAIR
            elif pair_rank == lowest:
                ret = Constants.HandPattern.LOW_PAIR
            else:
                ret = Constants.HandPattern.MID_PAIR
    elif rank_level == Constants.RankOfHand.HIGH_CARD:
        max_community_rank = max([x.rank for x in community_cards])
        if c1_rank > max_community_rank and c2_rank > max_community_rank:
            ret = Constants.HandPattern.TWO_HIGH

    return ret


def is_inside_straight_draw(ctx, hero):
    return evaluate_straight_draw(ctx, hero) == Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW


def is_outside_straight_draw(ctx, hero):
    return evaluate_straight_draw(ctx, hero) == Constants.HandDrawPattern.OUTSIDE_STRAIGHT_DRAW


def is_flush_draw(ctx, hero):
    return evaluate_flush_draw(ctx, hero) == Constants.HandDrawPattern.FLUSH_DRAW


def is_backdoor_flush_draw(ctx, hero):
    return evaluate_flush_draw(ctx, hero) == Constants.HandDrawPattern.BACKDOOR_FLUSH_DRAW


def evaluate_flush_draw(ctx, hero):
    suit_1 = hero['hole_card'][0][1]
    suit_2 = hero['hole_card'][1][1]
    if len(ctx.community) > 4 or suit_1 != suit_2:
        return Constants.HandDrawPattern.NO_DRAW

    suits = [x[1] for x in hero['hole_card'] + ctx.community]
    max_suit = Counter(suits).most_common(1)[0]

    if max_suit[1] == 4 and suit_1 == max_suit[0]:
        return Constants.HandDrawPattern.FLUSH_DRAW

    if len(ctx.community) < 4 and max_suit[1] == 3 and max_suit[0] == suit_1:
        return Constants.HandDrawPattern.BACKDOOR_FLUSH_DRAW

    return Constants.HandDrawPattern.NO_DRAW


def evaluate_straight_draw(ctx, hero):
    hole_cards = [Card(card_str) for card_str in hero['hole_card']]
    community_cards = [Card(card_str) for card_str in ctx.community]
    ranks = sorted([x.rank for x in hole_cards + community_cards])
    community_ranks = sorted([x.rank for x in community_cards])

    if community_ranks[-1] == 12:  # we have Ace
        community_ranks.insert(0, -1)
    diffs = [x - community_ranks[i-1]
             for i, x in enumerate(community_ranks)][1:]

    community_draw = False
    ret = Constants.HandDrawPattern.NO_DRAW

    for i, _ in enumerate(diffs, 2):
        if diffs[i-2:i+1] in [[2, 1, 1], [1, 2, 1], [1, 1, 2], [1, 1, 1]]:
            community_draw = True
            break
    if len(community_cards) > 4 or community_draw:
        return ret

    has_ace = False
    if ranks[-1] == 12:  # we have Ace
        ranks.insert(0, -1)
        has_ace = True

    diffs = [x - ranks[i-1] for i, x in enumerate(ranks)][1:]
    for i, _ in enumerate(diffs, 2):
        if diffs[i-2:i+1] == [1, 1, 1]:
            if has_ace and i in (2, len(diffs) - 1):
                ret = Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW
            else:
                ret = Constants.HandDrawPattern.OUTSIDE_STRAIGHT_DRAW
        elif diffs[i-2:i+1] in [[2, 1, 1], [1, 2, 1], [1, 1, 2]]:
            ret = Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW

    return ret


def evaluate_community_suits(ctx, street=None):
    if street == Constants.PREFLOP:
        raise ValueError('no community cards on preflop!')

    str_list = list()
    if street:
        str_list = ctx.community[:Constants.Street[street].value + 2]
    else:
        str_list = ctx.community

    card_list = [Card(cstr) for cstr in str_list]
    suits = sorted([x.suit for x in card_list])
    suit_counter = Counter(suits).most_common(1)[0][1]

    if suit_counter == 1:
        return Constants.CommunitySuitPattern.RAINBOW

    if suit_counter == 3:
        return Constants.CommunitySuitPattern.TRIPLE_SUITED

    if suit_counter == 4:
        return Constants.CommunitySuitPattern.FOUR_SUITED

    if suit_counter == 5:
        return Constants.CommunitySuitPattern.FIVE_SUITED

    if suit_counter == 2 and len(card_list) <= 4:
        return Constants.CommunitySuitPattern.DRAW_FLUSH

    return Constants.CommunitySuitPattern.RAINBOW


def evaluate_community_ranks(ctx, street=None):
    if street == Constants.PREFLOP:
        raise ValueError('no community cards on preflop!')

    str_list = list()
    if street:
        str_list = ctx.community[:Constants.Street[street].value + 2]
    else:
        str_list = ctx.community

    card_list = [Card(cstr) for cstr in str_list]
    ranks = sorted([x.rank for x in card_list])
    count = Counter(ranks).most_common()

    if ranks[-1] == 12:  # we have Ace
        ranks.insert(0, -1)

    diffs = [x - ranks[i-1] for i, x in enumerate(ranks)][1:]
    ret = Constants.CommunityRankPattern.NOT_STRAIGHT

    if count[0][1] == 4:
        ret = Constants.CommunityRankPattern.FOUR
    elif count[0][1] == 3:
        ret = Constants.CommunityRankPattern.TRIPLE
    elif count[0][1] == count[1][1] == 2:
        ret = Constants.CommunityRankPattern.TWO_PAIR
    elif count[0][1] == 2:
        ret = Constants.CommunityRankPattern.PAIR
    else:
        straight_pattern = [
            [1, 1], [2, 1], [1, 2], [2, 2], [3, 1], [1, 3]
        ]

        for i, _ in enumerate(diffs, 1):
            if diffs[i-1:i+1] in straight_pattern:
                ret = Constants.CommunityRankPattern.STRAIGHT
                break

    draw_pattern = [
        [0, 1], [1, 0], [0, 2], [2, 0], [0, 3], [
            3, 0], [2, 3], [3, 2], [4, 1], [1, 4]
    ]
    if len(ranks) <= 4:  # can draw
        for i, _ in enumerate(diffs, 1):
            if diffs[i-1:i+1] in draw_pattern:
                if ret in [
                    Constants.CommunityRankPattern.PAIR,
                    Constants.CommunityRankPattern.TWO_PAIR
                ]:
                    ret = Constants.CommunityRankPattern.DRAW_STRAIGHT_N_PAIR
                else:
                    ret = Constants.CommunityRankPattern.DRAW_STRAIGHT
                break

    return ret


class ActionSummary():
    def __init__(self, player, history):
        self.history = history  # the action history of a street for a player
        self.player = player  # player, identified by position, e.g. 'utg'
        self.is_limp_in = False  # for pre-flop, just call the blind
        self.is_check_in = False  # for post-flop, join the bet by check
        self.last_action_is_call = False
        self.last_action_is_raise = False
        self.last_action_is_check = False
        self.last_action_is_bet = False
        self.is_open_raise = False  # for pre-flop, raise after the big blind
        self.is_open_bet = False  # for post-flop, if player open betting
        self.is_first_raise = False  # the first one raised a bet
        self.is_3bet = False  # raise a raise
        self.is_4bet = False  # the third raise
        self.is_check_call = False  # check followed by a call
        self.is_check_raise = False  # check followed by a raise
        self.is_all_in = False  # made all-in
        self.is_last_raise = False  # player's raise is the last one in this round

    def analyzeActions(self, street, blind):
        first_action = self.history[0]
        if first_action['name'] == Constants.Action.CHECK.name:
            self.is_check_in = True
        elif first_action['name'] == Constants.Action.BET.name:
            self.is_open_bet = True
        elif first_action['name'] == Constants.Action.CALL.name:
            self.is_limp_in = (street == Constants.Street.PREFLOP.name) and (
                first_action['amount'] == 2*blind)

        seond_action = self.history[1] if len(self.history) > 1 else None
        if street == Constants.Street.PREFLOP.name and seond_action:
            self.is_limp_in = (seond_action['name'] == Constants.Action.CALL.name) and (
                seond_action['amount'] == 2*blind)

        if seond_action and self.is_check_in:
            if seond_action['name'] == Constants.Action.CALL.name:
                self.is_check_call = True
            elif seond_action['name'] == Constants.Action.RAISE.name:
                self.is_check_raise = True

        last_action = self.history[-1]
        if last_action['name'] == Constants.Action.CALL.name:
            self.last_action_is_call = True
        elif last_action['name'] == Constants.Action.RAISE.name:
            self.last_action_is_raise = True
        elif last_action['name'] == Constants.Action.CHECK.name:
            self.last_action_is_check = True
        elif last_action['name'] == Constants.Action.BET.name:
            self.last_action_is_bet = True

        self.is_all_in = last_action['allin']


class Context():

    def __init__(self, ctx_data):
        # {
        #     'blind': 5,
        #     'street': 'FLOP',
        #     'whos_turn': 'UTG',
        #     'raise_amount': 0,
        #     'pot': 80,
        #     'players': [
        #         {
        #           'position': 'BTN',
        #           'paid_amount': 0,
        #           'stack': 200,
        #           'hole_card': ['8s', '9c']
        #         },
        #         {
        #           'position': 'SB',
        #           'paid_amount': 20,
        #           'stack': 180,
        #           'hole_card': ['Jh', 'Jd']
        #         },
        #         {
        #           'position': 'BB',
        #           'paid_amount': 20,
        #           'stack': 180,
        #           'hole_card': ['2h', '5s']
        #         },
        #         {
        #           'position': 'UTG',
        #           'paid_amount': 20,
        #           'stack': 180,
        #           'hole_card': ['Ts', 'Qh']
        #         }
        #     ],
        #     'community_cards': ['5d', 'Tc', 'Kh'],
        #     'action_history': {
        #         'PREFLOP': [
        #             {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
        #             {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
        #             {'allin': False, 'player': 'UTG', 'name': 'CALL', 'amount': 20},
        #             {'allin': False, 'player': 'BTN', 'name': 'FOLD', 'amount': 0},
        #             {'allin': False, 'player': 'SB', 'name': 'CALL', 'amount': 20},
        #             {'allin': False, 'player': 'BB', 'name': 'CHECK', 'amount': 0}
        #         ],
        #         'FLOP': [
        #             {'allin': False, 'player': 'UTG', 'name': 'CALL', 'amount': 20}
        #         ]
        #     }
        # }

        self.community = ctx_data['community_cards']
        self.blind = ctx_data['blind']
        self.street = ctx_data['street']
        self.whos_turn = ctx_data['whos_turn']
        self.raise_amount = ctx_data['raise_amount']
        self.pot = ctx_data['pot']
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
                if action['name'] == Constants.Action.RAISE.name:
                    number_raises += 1
                    last_raise_player = action['player']

                    summary = self.get_player_action_summary(
                        action['player'], street)
                    summary.is_3bet = (number_raises == 2)
                    summary.is_4bet = (number_raises == 3)
                    summary.is_open_raise = (
                        prev_action == Constants.Action.BLIND.name)
                    summary.is_first_raise = (
                        number_raises == 1 and not summary.is_open_raise)

                prev_action = action['name']

            if last_raise_player:
                summary = self.get_player_action_summary(
                    last_raise_player, street)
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

    def get_current_history(self):
        """Get current round history
        """
        return self.action_history[self.street]

    def get_cur_facing_bet(self, hero):
        if hero['position'] != self.whos_turn:
            return Constants.FACING_NOTHING

        history = [x['name'] for x in self.action_history[self.street]]
        action_counter = Counter(history)

        ret = Constants.FACING_NOTHING
        raise_count = action_counter[Constants.RAISE]
        bet_count = action_counter[Constants.BET]
        blind_count = action_counter[Constants.BLIND]

        if raise_count == 2:
            ret = Constants.FACING_3_BET
        elif raise_count == 3:
            ret = Constants.FACING_4_BET
        elif raise_count == 4:
            ret = Constants.FACING_5_BET
        elif raise_count == 1 and blind_count > 0:
            ret = Constants.FACING_OPEN
        elif raise_count == 0 and bet_count > 0:
            ret = Constants.FACING_OPEN
        elif raise_count == 0 and blind_count > 0:
            ret = Constants.FACING_LIMP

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
