from collections import defaultdict
from pyholdem.core.deck import Deck
from pyholdem.core.card import Card
from pyholdem.utils.evaluator import Evaluator
from pyholdem.api.range import Range


class Simulation(object):
    """Monte Carlo simulation for equity evaluation.
    """

    @classmethod
    def _distribute_hole_cards(cls, deck, num_opponents, opp_range):
        ret = []
        for _ in range(num_opponents):
            cards = []
            while True:
                cards = deck.draw_random(n=2, pop=False)
                cards = sorted(cards, key=lambda x: x.rank, reverse=True)
                comb = Range.get_cards_notation(cards[0], cards[1])
                if not opp_range:
                    break
                elif comb in opp_range:
                    break
            ret.append(cards)
            for card in cards:
                deck.remove(card)
        return ret

    @classmethod
    def _distribute_board_cards(cls, deck, cards_on_board):
        ret = cards_on_board[::]
        to_add = deck.draw_random(n=5-len(cards_on_board), pop=True)
        return ret + to_add

    @classmethod
    def _evaluate_winner(cls, pockets, board):
        winner_index = 0
        winner_rank = 7462
        for i, pocket in enumerate(pockets):
            (rank, _) = Evaluator.evaluate(pocket, board)
            if rank < winner_rank:
                winner_rank = rank
                winner_index = i
        return (winner_index, winner_rank)

    @classmethod
    def run_simulation(cls, my_cards, common_cards, num_opponents=1, iterations=10000, opp_range=None):
        """Estimates the equity of hand using Monte Carlo simulation. Returns the
        evaluated equity for the hand in concern and a dictionary which counts the
        frequency for each winning hand type.

        Arguments:
            my_cards {list} -- list of card strings, e.g. ['As', 'Td']
            common_cards {list} -- list of dealed community cards, e.g. ['8h', '9h', 'Kc']
            num_opponents {int} -- number of opponents
            iterations {int} -- number of iterations for simulation

        Returns:
            Tuple -- (equity, dict)
        """
        wins = runs = 0
        winner_rank_stats = defaultdict(int)
        my_pocket = [Card(string) for string in my_cards]
        board = [Card(string) for string in common_cards]

        for _ in range(iterations):
            runs += 1
            deck = Deck()
            for card in my_pocket + board:
                deck.remove(card)
            pockets = cls._distribute_hole_cards(deck, num_opponents, opp_range)
            full_board = cls._distribute_board_cards(deck, board)
            pockets.insert(0, my_pocket)
            (winner_index, winner_rank) = cls._evaluate_winner(pockets, full_board)
            if winner_index == 0:
                wins += 1
                rank_class = Evaluator.get_hand_rank_class(winner_rank)
                winner_rank_stats[rank_class] += 1

        equity = round(wins / runs, 4)
        return (equity, winner_rank_stats)
