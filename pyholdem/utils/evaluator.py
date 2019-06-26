import itertools
from functools import reduce
from pyholdem.core.card import Card
from pyholdem.utils.lookup import LookupTable


class Evaluator():
    """Evaluates hand strengths using Cactus Kev's algorithm.
    http://suffe.cool/poker/evaluator.html
    """

    def __init__(self):
        self.table = LookupTable()

    def evaluate(self, hole_cards, board):
        """Evaluate the strength of hands using Cactus Kev's algorithm.
        hole_cards: list of two hole cards
        board: list of board cards, can be 3 to 5 cards.

        Card is represented as 32-bit integers:

            xxxbbbbb bbbbbbbb cdhsrrrr xxpppppp

        The strength of the hand is mapped to a rank in the range [1, 7462],
        lower ranks being more powerful
        """
        if len(hole_cards) != 2 or len(board) > 5 or len(board) < 3:
            raise ValueError('Invalid number of cards!')

        hand = hole_cards + board
        if len(hand) == 5:
            hand_str = [str(card) for card in hand]
            return (self._eval_five_cards(hand), hand_str)
        else:
            return self._eval_more_cards(hand)

    def _eval_five_cards(self, cards):
        is_flush = reduce(lambda x, y: x & y.value, cards, 0xF000)
        if is_flush:
            # flush
            rankbits = reduce(lambda x, y: x | y.value, cards, 0) >> 16
            prime_product = Card.prime_product_from_rankbits(rankbits)
            return self.table.flush_lookup[prime_product]

        prime_product = Card.prime_product_from_hand(cards)
        return self.table.rank_lookup[prime_product]

    def _eval_more_cards(self, cards):
        best = LookupTable.MAX_RANGE_HIGH_CARD
        combos = itertools.combinations(cards, 5)
        hand = None
        for comb in combos:
            result = self._eval_five_cards(comb)
            if result < best:
                best = result
                hand = comb
        hand_str = [str(card) for card in hand]
        return (best, hand_str)

    def get_hand_rank_class(self, rank):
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
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_STRAIGHT_FLUSH]
        elif rank <= LookupTable.MAX_RANGE_FOUR_OF_A_KIND:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_FOUR_OF_A_KIND]
        elif rank <= LookupTable.MAX_RANGE_FULL_HOUSE:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_FULL_HOUSE]
        elif rank <= LookupTable.MAX_RANGE_FLUSH:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_FLUSH]
        elif rank <= LookupTable.MAX_RANGE_STRAIGHT:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_STRAIGHT]
        elif rank <= LookupTable.MAX_RANGE_THREE_OF_A_KIND:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_THREE_OF_A_KIND]
        elif rank <= LookupTable.MAX_RANGE_TWO_PAIR:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_TWO_PAIR]
        elif rank <= LookupTable.MAX_RANGE_ONE_PAIR:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_ONE_PAIR]
        elif rank <= LookupTable.MAX_RANGE_HIGH_CARD:
            return LookupTable.MAX_RANGE_TO_RANK_CLASS[LookupTable.MAX_RANGE_HIGH_CARD]
        else:
            raise ValueError("Invalid hand rank!")

    def rank_class_to_string(self, rank_class):
        return LookupTable.RANK_CLASS_TO_STRING[rank_class]

    def hand_rank_score(self, hand_rank):
        """Get the hand rank score to the [0.0, 1.0] range. The bigger the result
        the more powerful the hand.

        Arguments:
            hand_rank {integer} -- evaluated hand rank
        """
        return 1 - float(hand_rank) / float(LookupTable.MAX_RANGE_HIGH_CARD)
