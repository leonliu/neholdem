import unittest
from pyholdem.api.range import Range
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card

class TestRange(unittest.TestCase):

    def test_action_for_hand(self):
        preflop = Range(Constants.PREFLOP, Constants.UTG)

        hero = {'hole_card': ['Ah', 'As']}
        action = preflop.action_for_hand(hero)
        self.assertEqual(action, Constants.RAISE)

        call_freq = raise_freq = 0
        hero = {'hole_card': ['Th', 'Td']}
        for _ in range(100):
            action = preflop.action_for_hand(hero)
            
            if action == Constants.CALL:
                call_freq += 1
            else:
                raise_freq += 1
            self.assertIn(action, [Constants.CALL, Constants.RAISE])
        print(call_freq, raise_freq)

        hero = {'hole_card': ['Qs', '4c']}
        action = preflop.action_for_hand(hero)
        self.assertEqual(action, Constants.CALL)

        hero = {'hole_card': ['6d', '6s']}
        action = preflop.action_for_hand(hero)
        self.assertIn(action, [Constants.CALL, Constants.RAISE])
