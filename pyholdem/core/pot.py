from functools import reduce
from collections import defaultdict
from pyholdem.utils.evaluator import Evaluator


class Pot(object):

    def __init__(self, table):
        self._table = table
        self._evaluator = Evaluator()

    def distribute_pots(self):
        """Determine the winners and distribution of main pot and side pots. Return
        a map with below format:
          {
              player: [prize, hand],
              player: [prize, hand],
              ...
          }
        """
        prize_map = defaultdict(list)
        pots = self._create_pots()
        for pot in pots:
            winners = self._decide_winners_for_pot(pot)
            prize = int(pot['amount'] / len(winners))
            for w, _, h in winners:
                if not prize_map[w]:
                    prize_map[w] += [prize, h]
                else:
                    prize_map[w][0] += prize
                    prize_map[w][1] = h
        return prize_map

    def _decide_winners_for_pot(self, pot):
        player_scores = []  # [(player, score, hand) ...]
        for p in pot['contributors']:
            (score, hand) = self._evaluator.evaluate(p.hole_card, self._table.community_cards)
            player_scores.append((p, score, hand))

        best = min([p_score[1] for p_score in player_scores])
        return [x for x in player_scores if x[1] == best]

    def _create_pots(self):
        side_pots = self._create_side_pots(self._table.players)
        main_pot = self._create_main_pot(self._table.players, side_pots)
        return side_pots + [main_pot]

    def _create_main_pot(self, players, side_pots):
        max_payment = max([p.paid_amount_of_hand for p in players])
        paid_sum = sum([p.paid_amount_of_hand for p in players])
        def sum_func(sum_, pot): return sum_ + pot['amount']
        sidepots_sum = reduce(sum_func, side_pots, 0)
        return {
            'amount': paid_sum - sidepots_sum,
            'contributors': [p for p in players if p.paid_amount_of_hand == max_payment]
        }

    def _create_side_pots(self, players):
        allin_payments = sorted(
            [p.paid_amount_of_hand for p in players if p.is_allin()])

        def creator(created, amount): return created + \
            [self._create_side_pot(players, created, amount)]
        return reduce(creator, allin_payments, [])

    def _create_side_pot(self, players, created, amount):
        def calculator(pot, p): return pot + min(amount, p.paid_amount_of_hand)
        sum_total = reduce(calculator, self._table.players, 0)
        def sum_func(sum_, pot): return sum_ + pot['amount']
        sum_known = reduce(sum_func, created, 0)
        return {
            'amount': sum_total - sum_known,
            'contributors': self._select_contributors(players, amount)
        }

    def _select_contributors(self, players, amount):
        ret = []
        for p in players:
            if p.paid_amount_of_hand >= amount and p.is_active():
                ret.append(p)
        return ret
