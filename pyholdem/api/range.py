import os
import random
import pandas as pd
import numpy as np
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card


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

    def action_for_hand(self, hero):
        """Proposes the action according to the pre-defined range table.

        Arguments:
            hero {dict} -- hero info

        Returns:
            Constants.Action -- the suggested action type
        """
        pocket_notation = Card.get_cards_notation(hero['hole_card'][0], hero['hole_card'][1])
        row_idx = self._sheet.index[self._sheet['HAND']
                                    == pocket_notation].tolist()
        if not row_idx:
            return Constants.Action.FOLD.name
        choices = [
            Constants.Action.CALL.name,
            Constants.Action.RAISE.name,
            Constants.Action.FOLD.name
        ]
        prob = []
        for choice in choices:
            prob.append(self._sheet.at[row_idx[0], choice])
        return np.random.choice(choices, p=prob)
