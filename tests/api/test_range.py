import unittest
from pyholdem.api.range import Range
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card

class TestRange(unittest.TestCase):

    def test_action_for_hand(self):
        preflop = Range(Constants.PREFLOP, Constants.UTG)
        action = preflop.action_for_hand('Ts')
        self.assertEqual(action, Constants.FOLD)

        action = preflop.action_for_hand('AA')
        self.assertEqual(action, Constants.RAISE)

        call_freq = raise_freq = 0
        for _ in range(100):
            action = preflop.action_for_hand('TT')
            
            if action == Constants.CALL:
                call_freq += 1
            else:
                raise_freq += 1
            self.assertIn(action, [Constants.CALL, Constants.RAISE])
        print(call_freq, raise_freq)

        action = preflop.action_for_hand('Q4o')
        self.assertEqual(action, Constants.CALL)

        action = preflop.action_for_hand('66')
        self.assertIn(action, [Constants.CALL, Constants.RAISE])

    def test_get_cards_notation(self):
        result = Range.get_cards_notation('As', 'Qs')
        self.assertEqual(result, 'AQs')

        result = Range.get_cards_notation('Qs', 'As')
        self.assertEqual(result, 'AQs')

        result = Range.get_cards_notation(Card('Qs'), Card('As'))
        self.assertEqual(result, 'AQs')

        result = Range.get_cards_notation('Td', 'Tc')
        self.assertEqual(result, 'TT')

        result = Range.get_cards_notation('9h', '2d')
        self.assertEqual(result, '92o')

        result = Range.get_cards_notation('2d', '9h')
        self.assertEqual(result, '92o')

        result = Range.get_cards_notation(Card('2d'), Card('9h'))
        self.assertEqual(result, '92o')