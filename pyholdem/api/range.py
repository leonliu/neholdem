import pandas as pd
import numpy as np
import os
import random
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card


class Range(object):

    def __init__(self, street, position):
        if not isinstance(street, Constants.Street):
            raise ValueError('Constants.Street')
        if not isinstance(position, Constants.Position):
            raise ValueError('Constants.Position')

        parent = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        excel = os.path.join(parent, 'data', str(street) + '.xlsx')
        self._sheet = pd.read_excel(excel, sheet_name=position.name)

    @staticmethod
    def random_action_indicator(percent=50):
        """Indicates whether user should take certain action or not randomly.
        The randomness is distributed according to the percentage given. e.g.
        if the input parameter is 60, the probability of returning True is 0.6.

        Keyword Arguments:
            percent {int} -- percentage of returnning True (default: {50})
        """
        return random.randrange(100) < percent

    @classmethod
    def get_cards_notation(cls, card1, card2):
        """Get notation of pocket cards, e.g. 'AQo', which can be used in range check.

        Arguments:
            card1 {str or Card} -- first card of pocket cards
            card2 {str or Card} -- second card of pocket cards

        Raises:
            ValueError: the input can be string or Card instance, other unsupported
            types incur exception

        Returns:
            str -- string notation of the pocket cards
        """
        rank_1 = rank_2 = -1
        suit_1 = suit_2 = ''
        if isinstance(card1, str) and isinstance(card2, str):
            rank_1 = Card.STR_RANK_TO_INT_RANK[card1[0]]
            rank_2 = Card.STR_RANK_TO_INT_RANK[card2[0]]
            suit_1 = card1[1]
            suit_2 = card2[1]
        elif isinstance(card1, Card) and isinstance(card2, Card):
            rank_1 = card1.rank
            rank_2 = card2.rank
            suit_1 = card1.suit
            suit_2 = card2.suit
        else:
            raise ValueError('Card or str expected!')

        suited_str = 's' if suit_1 == suit_2 else 'o'
        suited_str = '' if rank_1 == rank_2 else suited_str
        big_rank = max(rank_1, rank_2)
        small_rank = min(rank_1, rank_2)
        return Card.STR_RANKS[big_rank] + Card.STR_RANKS[small_rank] + suited_str

    def action_for_hand(self, pocket_notation):
        """Proposes the action according to the pre-defined range table.

        Arguments:
            pocket_notation {str} -- string notation of the pocket cards, e.g. 'AKo'

        Returns:
            Constants.Action -- the suggested action type
        """
        row_idx = self._sheet.index[self._sheet['HAND']
                                    == pocket_notation].tolist()
        if not row_idx:
            return Constants.Action.FOLD
        choices = [
            Constants.Action.CALL,
            Constants.Action.RAISE,
            Constants.Action.FOLD
        ]
        prob = []
        for choice in choices:
            prob.append(self._sheet.at[row_idx[0], choice.name])
        return np.random.choice(choices, p=prob)
