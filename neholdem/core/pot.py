from functools import reduce
from collections import defaultdict
from neholdem.utils.evaluator import Evaluator


class Pot(object):

    def __init__(self, players):
        # pots map: [{
        #     'amount': 200,
        #     'eligible': [player1, player3]
        # }, ...]
        self._players = players
        self._pots = []
        self._create_pots()

    def distribute_pots(self, community_cards):
        """Determine the winners and distribution of main pot and side pots. Return
        a map with below format:
          {
              player: [prize, hand],
              player: [prize, hand],
              ...
          }
        """
        prize_map = defaultdict(list)
        active_players = [p for p in self._players if p.is_active()]
        if len(active_players) == 1 or not community_cards:
            prize = self.calc_pot_amount(self._players)
            prize_map[active_players[0]] = [prize, active_players[0].hole_card]
        else:
            for pot in self._pots:
                winners = self._decide_winners_for_pot(pot, community_cards)
                prize = int(pot['amount'] / len(winners))
                for w, _, h in winners:
                    prize_map[w] = prize_map.get(w, [0, None])
                    prize_map[w][0] += prize
                    prize_map[w][1] = h
        
        return prize_map

    def display(self):
        for i, pot in enumerate(self._pots):
            print(f"Pot {i}: amount = {pot['amount']}")
            print(f"eligibles: {pot['eligible']}")

    @classmethod
    def calc_pot_amount(cls, players):
        return reduce(lambda x, y: x + y.paid_amount_of_hand, players, 0)

    def _decide_winners_for_pot(self, pot, community_cards):
        player_scores = []  # [(player, score, hand) ...]
        for p in pot['eligible']:
            (score, hand) = Evaluator.evaluate(p.hole_card, community_cards)
            player_scores.append((p, score, hand))

        best = min([p_score[1] for p_score in player_scores])
        return [x for x in player_scores if x[1] == best]

    def _create_pots(self):
        side_pots = self._create_side_pots(self._players)
        main_pot = self._create_main_pot(self._players, side_pots)
        self._pots.append(main_pot)
        self._pots += side_pots

    def _create_main_pot(self, players, side_pots):
        max_payment = max([p.paid_amount_of_hand for p in players])
        paid_sum = sum([p.paid_amount_of_hand for p in players])

        def sum_func(sum_, pot):
            return sum_ + pot['amount']

        sidepots_sum = reduce(sum_func, side_pots, 0)
        return {
            'amount': paid_sum - sidepots_sum,
            'eligible': [p for p in players if p.paid_amount_of_hand == max_payment]
        }

    def _create_side_pots(self, players):
        allin_payments = sorted(
            [p.paid_amount_of_hand for p in players if p.is_allin()])

        def creator(created, amount):
            return created + [self._create_side_pot(players, created, amount)]

        return reduce(creator, allin_payments, [])

    def _create_side_pot(self, players, created, amount):
        def calculator(pot, p):
            return pot + min(amount, p.paid_amount_of_hand)

        sum_total = reduce(calculator, players, 0)

        def sum_func(sum_, pot):
            return sum_ + pot['amount']

        sum_known = reduce(sum_func, created, 0)
        return {
            'amount': sum_total - sum_known,
            'eligible': [p for p in players if p.paid_amount_of_hand >= amount and p.is_active()]
        }
