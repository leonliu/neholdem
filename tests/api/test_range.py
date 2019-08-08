import unittest
from unittest.mock import Mock
from pyholdem.api.range import Range
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card


class TestRange(unittest.TestCase):

    def test_action_for_hand(self):
        context = Mock()
        preflop = Range(Constants.PREFLOP, Constants.UTG)

        hero = {'hole_card': ['6h', '6s']}
        context.get_cur_facing_bet = Mock(return_value=Constants.FACING_3_BET)
        action = preflop.action_for_hand(context, hero)
        self.assertEqual(action, Constants.CALL)

        call_freq = fold_freq = 0
        hero = {'hole_card': ['Th', 'Jh']}
        context.get_cur_facing_bet = Mock(return_value=Constants.FACING_3_BET)
        for _ in range(100):
            action = preflop.action_for_hand(context, hero)

            if action == Constants.CALL:
                call_freq += 1
            else:
                fold_freq += 1
            self.assertIn(action, [Constants.CALL, Constants.FOLD])
        print(call_freq, fold_freq)

        hero = {'hole_card': ['3c', '2c']}
        context.get_cur_facing_bet = Mock(return_value=Constants.FACING_OPEN)
        action = preflop.action_for_hand(context, hero)
        self.assertEqual(action, Constants.FOLD)

        hero = {'hole_card': ['3d', '3s']}
        context.get_cur_facing_bet = Mock(return_value=Constants.FACING_LIMP)
        action = preflop.action_for_hand(context, hero)
        self.assertEqual(action, Constants.RAISE)

        hero = {'hole_card': ['6d', '5c']}
        context.get_cur_facing_bet = Mock(return_value=Constants.FACING_OPEN)
        action = preflop.action_for_hand(context, hero)
        self.assertEqual(action, Constants.CALL)

        hero = {'hole_card': ['Ad', 'Ac']}
        context.get_cur_facing_bet = Mock(
            return_value=Constants.FACING_NOTHING)
        action = preflop.action_for_hand(context, hero)
        self.assertEqual(action, Constants.CALL)
