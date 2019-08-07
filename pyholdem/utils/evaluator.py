import itertools
import os
import json
from functools import reduce
from pyholdem.core.card import Card
from pyholdem.api.constants import Constants
from pyholdem.utils.lookup import LookupTable


class Evaluator():
    """Evaluates hand strengths using Cactus Kev's algorithm.
    http://suffe.cool/poker/evaluator.html
    """

    rank_table = LookupTable()

    @classmethod
    def evaluate(cls, hole_cards, board, keep_hole=False):
        """Evaluate the strength of hands using Cactus Kev's algorithm. Card is
        represented as 32-bit integers:

            xxxbbbbb bbbbbbbb cdhsrrrr xxpppppp

        The strength of the hand is mapped to a rank in the range [1, 7462],
        lower ranks being more powerful

        Arguments:
            hole_cards {list} -- list of two Card instances, hole cards
            board {list} -- list of 3 to 5 Card instances, community cards
        Keyword Arguments:
            keep_hole {bool} -- whether hole card should be kept for evaluation
            (default: {False})
        Returns:
            int -- hand rank varied from 1 to 7462, the less the better
        """
        if len(hole_cards) != 2 or len(board) > 5 or len(board) < 3:
            raise ValueError(f'Invalid number of cards: {len(hole_cards)}, {len(board)}')

        hand = hole_cards + board
        best_rank = LookupTable.MAX_RANGE_HIGH_CARD
        best_hand = None
        combos = itertools.combinations(hand, 5)
        if keep_hole:
            for candidate in combos:
                if not set(hole_cards).isdisjoint(set(candidate)):
                    rank = cls._evaluate_hand(candidate)
                    if rank < best_rank:
                        best_rank = rank
                        best_hand = candidate
        else:
            for candidate in combos:
                rank = cls._evaluate_hand(candidate)
                if rank < best_rank:
                    best_rank = rank
                    best_hand = candidate
        return (best_rank, best_hand)

    @classmethod
    def _evaluate_hand(cls, cards):
        is_flush = reduce(lambda x, y: x & y.value, cards, 0xF000)
        if is_flush:
            # flush
            rankbits = reduce(lambda x, y: x | y.value, cards, 0) >> 16
            prime_product = Card.prime_product_from_rankbits(rankbits)
            return cls.rank_table.flush_lookup[prime_product]

        prime_product = Card.prime_product_from_hand(cards)
        return cls.rank_table.rank_lookup[prime_product]

    @classmethod
    def _eval_more_cards(cls, cards):
        best = LookupTable.MAX_RANGE_HIGH_CARD
        combos = itertools.combinations(cards, 5)
        hand = None
        for comb in combos:
            result = cls._evaluate_hand(comb)
            if result < best:
                best = result
                hand = comb
        return (best, hand)

    @classmethod
    def get_hand_rank_class(cls, rank):
        """Returns the class of hand given the rank evaluated
            1, straight flush
            2, four of a kind
            3, full house
            4, flush
            5, straight
            6, three of a kind
            7, two pair
            8, pair
            9, high card
        """
        if rank >= 0 and rank <= LookupTable.MAX_RANGE_STRAIGHT_FLUSH:
            return Constants.RankOfHand.STRAIGHT_FLUSH
        elif rank <= LookupTable.MAX_RANGE_FOUR_OF_A_KIND:
            return Constants.RankOfHand.FOUR_OF_A_KIND
        elif rank <= LookupTable.MAX_RANGE_FULL_HOUSE:
            return Constants.RankOfHand.FULL_HOUSE
        elif rank <= LookupTable.MAX_RANGE_FLUSH:
            return Constants.RankOfHand.FLUSH
        elif rank <= LookupTable.MAX_RANGE_STRAIGHT:
            return Constants.RankOfHand.STRAIGHT
        elif rank <= LookupTable.MAX_RANGE_THREE_OF_A_KIND:
            return Constants.RankOfHand.THREE_OF_A_KIND
        elif rank <= LookupTable.MAX_RANGE_TWO_PAIR:
            return Constants.RankOfHand.TWO_PAIR
        elif rank <= LookupTable.MAX_RANGE_ONE_PAIR:
            return Constants.RankOfHand.ONE_PAIR
        elif rank <= LookupTable.MAX_RANGE_HIGH_CARD:
            return Constants.RankOfHand.HIGH_CARD
        else:
            raise ValueError("Invalid hand rank!")

    @classmethod
    def rank_class_to_string(cls, rank_class):
        return LookupTable.RANK_CLASS_TO_STRING[rank_class]

    @classmethod
    def hand_rank_score(cls, hand_rank):
        """Get the hand rank score to the [0.0, 1.0] range. The bigger the result
        the more powerful the hand.

        Arguments:
            hand_rank {integer} -- evaluated hand rank
        """
        return 1 - float(hand_rank) / float(LookupTable.MAX_RANGE_HIGH_CARD)

    @classmethod
    def get_preflop_equity(cls, hole):
        """Gets the preflop equity of the hand (hole cards)

        Arguments:
            hole {list} -- list of two hole card strings
        Returns:
            float  -- the equity of the hand
        """
        if not isinstance(hole, list):
            raise ValueError('list expected!')
        if not hole or len(hole) != 2:
            raise ValueError('list of two card strings expected!')
        if not cls.preflop_equity:
            base_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__)))
            json_file = os.path.join(base_dir, 'data', 'preflop_equity.json')
            with open(json_file, 'r') as fp:
                cls.preflop_equity = json.load(fp)

        key = Card.get_cards_notation(hole[0], hole[1])
        return cls.preflop_equity[key]
