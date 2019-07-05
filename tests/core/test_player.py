import unittest
from unittest.mock import Mock
from pyholdem.core.player import Player
from pyholdem.core.card import Card
from pyholdem.core.constants import Constants


class TestPlayer(unittest.TestCase):

    def setUp(self):
        self.player = Player(200, 'shark001')

    def test_eq(self):
        player2 = Player(200, 'shark001')
        self.assertEqual(player2.stack, 200)
        self.assertEqual(player2.name, 'shark001')
        self.assertEqual(player2.position, Constants.Position.UNKNOWN)
        self.assertEqual(player2.last_action, None)
        self.assertEqual(player2.paid_amount_of_hand, 0)

        self.assertEqual(self.player == player2, False)

    def test_add_hole_card(self):
        cards = [Card('5s'), Card('5d')]
        self.player.add_hole_card(cards)
        self.assertEqual(len(self.player.hole_card), 2)

        with self.assertRaises(ValueError):
            self.player.add_hole_card(cards)
        self.assertEqual(len(self.player.hole_card), 2)

        card = Card('7d')
        with self.assertRaises(ValueError):
            self.player.add_hole_card([card])
        self.assertEqual(len(self.player.hole_card), 2)

        cards.clear()
        self.assertEqual(len(self.player.hole_card), 0)

    def test_position(self):
        self.player.position = Constants.Position.SB
        self.assertEqual(self.player.is_smallblind(), True)

        self.player.position = Constants.Position.BB
        self.assertEqual(self.player.is_bigblind(), True)

        self.player.position = Constants.Position.BTN
        self.assertEqual(self.player.is_button(), True)

    def test_action(self):
        self.player.take_action(Constants.Action.BET, 10)

        self.assertIsNotNone(self.player.last_action)
        self.assertEqual(self.player.stack, 190)
        self.assertEqual(self.player.paid_amount_of_hand, 10)
        self.assertEqual(self.player.paid_amount_of_round, 10)
        self.assertEqual(self.player.balance, -10)
        self.assertFalse(self.player.is_allin())
        self.assertFalse(self.player.is_busted(10))

        self.player.take_action(Constants.Action.CALL, 30)
        self.assertEqual(self.player.last_action.option, Constants.Action.CALL)
        self.assertEqual(self.player.stack, 170)
        self.assertEqual(self.player.paid_amount_of_hand, 30)
        self.assertEqual(self.player.paid_amount_of_round, 30)
        self.assertEqual(self.player.balance, -30)
 
        self.player.take_action(Constants.Action.CALL, 200)
        self.assertEqual(self.player.last_action.option, Constants.Action.CALL)
        self.assertEqual(self.player.stack, 0)
        self.assertEqual(self.player.paid_amount_of_hand, 200)
        self.assertEqual(self.player.paid_amount_of_round, 200)
        self.assertEqual(self.player.balance, -200)
        self.assertTrue(self.player.is_allin())
        self.assertFalse(self.player.is_busted(10))

        self.player.award(30)
        self.assertEqual(self.player.stack, 30)
        self.assertEqual(self.player.balance, -170)

    def test_able_to_continue(self):
        self.player.take_action(Constants.Action.BET, 200)
        self.assertEqual(self.player.stack, 0)
        self.assertFalse(self.player.is_able_to_continue(10))

        self.player.award(100)
        self.player.take_action(Constants.Action.FOLD, 0)
        self.assertFalse(self.player.is_able_to_continue(10))

        self.player.take_action(Constants.Action.RAISE, 30)
        self.assertFalse(self.player.is_able_to_continue(30))

        self.player.position = Constants.Position.BB
        self.player.take_action(Constants.Action.BLIND, 10)
        self.assertTrue(self.player.is_able_to_continue(10))

    def test_active(self):
        self.player.take_action(Constants.Action.FOLD, 0)
        self.assertFalse(self.player.is_active())

        self.player.take_action(Constants.Action.RAISE, 100)
        self.assertTrue(self.player.is_active())


if __name__ == '__main__':
    unittest.main()
