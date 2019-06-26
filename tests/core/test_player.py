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
        self.assertEqual(player2.cur_paid_amount, 0)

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

    def test_stack(self):
        action = Mock()
        action.amount = 200
        self.player.take_action(action)

        self.assertIsNotNone(self.player.last_action)
        self.assertEqual(self.player.stack, 0)
        self.assertEqual(self.player.cur_paid_amount, 200)
        self.assertTrue(self.player.is_allin())
        self.assertFalse(self.player.is_busted(20))
        
        self.player.award(50)
        self.assertEqual(self.player.stack, 50)

    def test_active(self):
        action = Mock()
        action.amount = 0
        action.option = Constants.Action.FOLD
        action.is_fold = Mock(return_value=True)
        self.player.take_action(action)

        self.assertFalse(self.player.is_active())

        action.amount = 100
        action.option = Constants.Action.RAISE
        action.is_fold = Mock(return_value=False)
        self.player.take_action(action)

        self.assertTrue(self.player.is_active())


if __name__ == '__main__':
    unittest.main()
