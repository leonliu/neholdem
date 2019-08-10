import unittest
from unittest.mock import patch, Mock
from pyholdem.examples.console_client import ConsoleClientTui
from pyholdem.core.dealer import Dealer
from pyholdem.core.table import Table
from pyholdem.core.player import Player
from pyholdem.core.card import Card
from pyholdem.utils.message import Dispatcher
from pyholdem.api.constants import Constants
from pyholdem.core.action import Action


class TestConsoleClient(unittest.TestCase):

    @patch('builtins.input')
    def test_receive_message(self, mock_input):

        client = ConsoleClientTui()
        dispatcher = Dispatcher()
        table = Table(10, dispatcher, num_of_seats=2)

        hero = Player(2000, 'hero')
        hero.position = Constants.Position.BTN
        table.seat_player(hero)
        fish = Player(2000, 'fish')
        fish.position = Constants.Position.BB
        table.seat_player(fish)

        dealer = Dealer(table, 10)
        dealer.register_player(hero, client)

        dealer._send_game_start([hero, fish])
        dealer._send_hand_start(101, [hero, fish])
        dealer._send_hole_card_dealed(hero, [Card('5s'), Card('6s')])
        dealer._send_round_start(Constants.Street.PREFLOP, [])
        dealer._send_round_start(Constants.Street.FLOP, [Card('5d'), Card('Tc'), Card('Kh')])
        dealer._send_notify_action(fish, Action(fish, Constants.Action.CALL, 10))

        fish.add_hole_card([Card('5s'), Card('6s')])
        table.add_community_card([Card('5d'), Card('Tc'), Card('Kh')])
        table.add_community_card([Card('5c')])
        table.add_community_card([Card('8s')])
        hand = [Card('Tc'), Card('Kh'), Card('5s'), Card('5d'), Card('5c')]
        dealer._send_showdown(fish, hand)
        winners = [
            {
                'name': 'fish',
                'prize': 30
            },
            {
                'name': 'hero',
                'prize': 20
            }
        ]
        dealer._send_hand_finish(101, winners)
        dealer._send_player_out(hero)
        dealer._send_game_end(942, [fish, hero])

    def test_ask_action(self):
        client = ConsoleClientTui()
        dispatcher = Dispatcher()
        table = Table(10, dispatcher, num_of_seats=2)

        hero = Player(2000, 'hero')
        table.seat_player(hero)
        fish = Player(2000, 'fish')
        table.seat_player(fish)

        dealer = Dealer(table, 10)
        dealer._send_player_in = Mock()
        dealer.register_player(hero, client)

        options = [
            Action(hero, Constants.Action.FOLD),
            Action(hero, Constants.Action.CALL, 10),
            Action(hero, Constants.Action.RAISE, 20)
        ]

        user_input = ['f']
        with patch('builtins.input', side_effect=user_input):
            ret = dealer._send_action_request(table, Constants.Street.FLOP, hero, options)
            self.assertEqual(ret['action'], 'fold')
            self.assertEqual(ret['amount'], 0)

        user_input = ['c']
        with patch('builtins.input', side_effect=user_input):
            ret = dealer._send_action_request(table, Constants.Street.FLOP, hero, options)
            self.assertEqual(ret['action'], 'call')
            self.assertEqual(ret['amount'], 10)

        user_input = ['s', 'k', 'c']
        with patch('builtins.input', side_effect=user_input):
            ret = dealer._send_action_request(table, Constants.Street.FLOP, hero, options)
            self.assertEqual(ret['action'], 'call')
            self.assertEqual(ret['amount'], 10)

        user_input = ['r', 30]
        with patch('builtins.input', side_effect=user_input):
            ret = dealer._send_action_request(table, Constants.Street.FLOP, hero, options)
            self.assertEqual(ret['action'], 'raise')
            self.assertEqual(ret['amount'], 30)

        user_input = ['r', 'bla', 'k', 5, 'k', 40]
        with patch('builtins.input', side_effect=user_input):
            ret = dealer._send_action_request(table, Constants.Street.FLOP, hero, options)
            self.assertEqual(ret['action'], 'raise')
            self.assertEqual(ret['amount'], 40)