import os
import random
import pandas as pd
import numpy as np
from neholdem.api.constants import Constants
from neholdem.core.card import Card


class Range():

    def __init__(self, street, position):
        parent = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        excel = os.path.join(parent, 'data', street.lower() + '.xlsx')
        self._sheet = pd.read_excel(excel, sheet_name=position)

    @staticmethod
    def random_action_indicator(percent=50):
        """Indicates whether user should take certain action or not randomly.
        The randomness is distributed according to the percentage given. e.g.
        if the input parameter is 60, the probability of returning True is 0.6.

        Keyword Arguments:
            percent {int} -- percentage of returnning True (default: {50})
        """
        return random.randrange(100) < percent

    def action_for_hand(self, context, hero):
        """Proposes the action according to the pre-defined range table.

        Arguments:
            context {Context} -- Context object
            hero {dict} -- hero info

        Returns:
            Constants.Action -- the suggested action type
        """
        pocket = Card.get_cards_notation(hero['hole_card'][0], hero['hole_card'][1])
        choices = [
            Constants.CALL,
            Constants.RAISE,
            Constants.FOLD
        ]

        face = context.get_cur_facing_bet(hero)
        if face == Constants.FACING_NOTHING:
            return Constants.CALL

        selector = lambda df: (df.HAND == pocket) & (df.FACE == face)
        row = self._sheet[selector].squeeze('rows')

        prob = []
        for choice in choices:
            prob.append(row.at[choice])
        return np.random.choice(choices, p=prob)
