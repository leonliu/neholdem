import unittest
from unittest.mock import create_autospec
from unittest.mock import Mock
from pyholdem.core.table import Table
from pyholdem.api.constants import Constants
from pyholdem.core.player import Player


class TestTable(unittest.TestCase):

    def test_basic(self):
        table = Table(10, None, 9)
        self.assertEqual(table.blind, 10)
        self.assertEqual(len(table.seats), 9)
        self.assertEqual(len(table.players), 0)
        self.assertIsNone(table._iterator)
        self.assertEqual(len(table.community_cards), 0)

    def test_seating(self):
        table = Table(10, None, 6)
        for i in range(6):
            player = create_autospec(Player)
            table.seat_player(player)
            self.assertEqual(len(table.players), i+1)

        player7 = create_autospec(Player)
        self.assertFalse(table.seat_player(player7))
        self.assertEqual(len(table.players), 6)

        table.hand_reset()
        self.assertEqual(len(table.players), 6)

    def test_add_cards(self):
        table = Table(10, None, 4)

        table.add_community_card([Mock(), Mock(), Mock()])
        self.assertEqual(len(table.community_cards), 3)

        table.add_community_card([Mock()])
        self.assertEqual(len(table.community_cards), 4)

        table.add_community_card([Mock()])
        self.assertEqual(len(table.community_cards), 5)

        with self.assertRaises(ValueError):
            table.add_community_card(Mock())
        self.assertEqual(len(table.community_cards), 5)

    def test_shift_button_case1(self):
        # heads-up
        table = Table(5, None, 2)
        player1 = Mock(spec=Player)
        table.seat_player(player1)
        player2 = Mock(spec=Player)
        table.seat_player(player2)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.BB)
        self.assertEqual(table.players[1].position, Constants.Position.BTN)
        self.assertEqual(table.players[0], player2)
        self.assertEqual(table.players[1], player1)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.BB)
        self.assertEqual(table.players[1].position, Constants.Position.BTN)
        self.assertEqual(table.players[0], player1)
        self.assertEqual(table.players[1], player2)

        # 5-table
        table = Table(5, None, 5)
        table.seat_player(player1)
        table.seat_player(player2)
        player3 = Mock(spec=Player)
        table.seat_player(player3)
        player4 = Mock(spec=Player)
        table.seat_player(player4)
        player5 = Mock(spec=Player)
        table.seat_player(player5)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(player3.position, Constants.Position.BB)
        self.assertEqual(player4.position, Constants.Position.UTG)
        self.assertEqual(player5.position, Constants.Position.CO)

        # 6-table
        table = Table(5, None, 6)
        table.seat_player(player1)
        table.seat_player(player2)
        table.seat_player(player3)
        table.seat_player(player4)
        table.seat_player(player5)
        player6 = Mock(spec=Player)
        table.seat_player(player6)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player5.position, Constants.Position.HJ)
        self.assertEqual(player6.position, Constants.Position.CO)
        self.assertEqual(player1.position, Constants.Position.BTN)

        # 7-table
        table = Table(5, None, 7)
        table.seat_player(player1)
        table.seat_player(player2)
        table.seat_player(player3)
        table.seat_player(player4)
        table.seat_player(player5)
        table.seat_player(player6)
        player7 = Mock(spec=Player)
        table.seat_player(player7)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(player7.position, Constants.Position.CO)
        self.assertEqual(player6.position, Constants.Position.HJ)
        self.assertEqual(player5.position, Constants.Position.UTG_1)

        # 8-table
        table = Table(5, None, 8)
        table.seat_player(player1)
        table.seat_player(player2)
        table.seat_player(player3)
        table.seat_player(player4)
        table.seat_player(player5)
        table.seat_player(player6)
        table.seat_player(player7)
        player8 = Mock(spec=Player)
        table.seat_player(player8)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(player8.position, Constants.Position.CO)
        self.assertEqual(player7.position, Constants.Position.HJ)
        self.assertEqual(player6.position, Constants.Position.UTG_2)

        # 9-table
        table = Table(5, None, 9)
        table.seat_player(player1)
        table.seat_player(player2)
        table.seat_player(player3)
        table.seat_player(player4)
        table.seat_player(player5)
        table.seat_player(player6)
        table.seat_player(player7)
        table.seat_player(player8)
        player9 = Mock(spec=Player)
        table.seat_player(player9)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(player9.position, Constants.Position.CO)
        self.assertEqual(player8.position, Constants.Position.HJ)
        self.assertEqual(player7.position, Constants.Position.UTG_3)

    def test_shift_button_case2(self):
        # 6-table
        table = Table(5, None, 6)
        player1 = Mock(spec=Player)
        table.seat_player(player1)
        player2 = Mock(spec=Player)
        table.seat_player(player2)
        player3 = Mock(spec=Player)
        table.seat_player(player3)
        player4 = Mock(spec=Player)
        table.seat_player(player4)
        player5 = Mock(spec=Player)
        table.seat_player(player5)
        player6 = Mock(spec=Player)
        table.seat_player(player6)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player6.position, Constants.Position.CO)
        self.assertEqual(player1.position, Constants.Position.BTN)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player1.position, Constants.Position.CO)
        self.assertEqual(player2.position, Constants.Position.BTN)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player2.position, Constants.Position.CO)
        self.assertEqual(player3.position, Constants.Position.BTN)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player3.position, Constants.Position.CO)
        self.assertEqual(player4.position, Constants.Position.BTN)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player4.position, Constants.Position.CO)
        self.assertEqual(player5.position, Constants.Position.BTN)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player5.position, Constants.Position.CO)
        self.assertEqual(player6.position, Constants.Position.BTN)

        table.shift_button()
        self.assertEqual(table.players[0].position, Constants.Position.SB)
        self.assertEqual(player6.position, Constants.Position.CO)
        self.assertEqual(player1.position, Constants.Position.BTN)

    def test_first_case1(self):
        # heads-up, preflop
        table = Table(5, None, 2)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)

        table.shift_button()

        first = table.first_player(Constants.Street.PREFLOP)
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(first, player1)

        first = table.first_player(Constants.Street.FLOP)
        self.assertEqual(player2.position, Constants.Position.BB)
        self.assertEqual(first, player2)

        first = table.first_player(Constants.Street.TURN)
        self.assertEqual(player2.position, Constants.Position.BB)
        self.assertEqual(first, player2)

        first = table.first_player(Constants.Street.RIVER)
        self.assertEqual(player2.position, Constants.Position.BB)
        self.assertEqual(first, player2)

    def test_first_case2(self):
        # heads-up, flop
        table = Table(5, None, 2)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)

        table.shift_button()

        first = table.first_player(Constants.Street.FLOP)
        self.assertEqual(player2.position, Constants.Position.BB)
        self.assertEqual(first, player2)

    def test_first_case3(self):
        # heads-up, flop, edge case
        table = Table(5, None, 2)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)

        table.shift_button()
        player1.take_action(Constants.Action.FOLD, 0)

        first = table.first_player(Constants.Street.FLOP)
        self.assertIsNone(first)

    def test_first_case4(self):
        # heads-up, flop, edge case
        table = Table(5, None, 2)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)

        table.shift_button()
        player2.take_action(Constants.Action.BET, 200)
        table.round_reset()

        first = table.first_player(Constants.Street.FLOP)
        self.assertIsNone(first)

    def test_first_case5(self):
        # heads-up, flop, edge case
        table = Table(5, None, 2)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)

        table.shift_button()
        player2.take_action(Constants.Action.BET, 195)
        table.round_reset()

        first = table.first_player(Constants.Street.FLOP)
        self.assertEqual(player2.position, Constants.Position.BB)
        self.assertEqual(first, player2)

    def test_first_case6(self):
        # 4-seats table
        table = Table(50, None, 4)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)
        player3 = Player(200, 'fish03')
        table.seat_player(player3)
        player4 = Player(200, 'fish04')
        table.seat_player(player4)

        table.shift_button()

        first = table.first_player(Constants.Street.PREFLOP)
        self.assertEqual(player4.position, Constants.Position.UTG)
        self.assertEqual(first, player4)

        first = table.first_player(Constants.Street.FLOP)
        self.assertEqual(player2.position, Constants.Position.SB)
        self.assertEqual(first, player2)

        first = table.first_player(Constants.Street.TURN)
        self.assertEqual(player2.position, Constants.Position.SB)
        self.assertEqual(first, player2)

        first = table.first_player(Constants.Street.RIVER)
        self.assertEqual(player2.position, Constants.Position.SB)
        self.assertEqual(first, player2)

    def test_first_case7(self):
        # 4-seats table
        table = Table(10, None, 4)
        player1 = Player(100, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)
        player3 = Player(200, 'fish03')
        table.seat_player(player3)
        player4 = Player(200, 'fish04')
        table.seat_player(player4)

        table.shift_button()
        player2.take_action(Constants.Action.BLIND, 10)
        player3.take_action(Constants.Action.BLIND, 20)
        player4.take_action(Constants.Action.CALL, 20)
        player1.take_action(Constants.Action.CALL, 20)
        player2.take_action(Constants.Action.CALL, 20)

        table.round_reset()
        first = table.first_player(Constants.Street.FLOP)
        self.assertEqual(player2.position, Constants.Position.SB)
        self.assertEqual(first, player2)

        player2.take_action(Constants.Action.CHECK, 0)
        player3.take_action(Constants.Action.BET, 20)
        player4.take_action(Constants.Action.CALL, 20)
        player1.take_action(Constants.Action.CALL, 20)
        player2.take_action(Constants.Action.FOLD, 0)

        first = table.first_player(Constants.Street.FLOP)
        self.assertEqual(player3.position, Constants.Position.BB)
        self.assertEqual(first, player3)

        table.round_reset()
        player3.take_action(Constants.Action.BET, 60)
        player4.take_action(Constants.Action.FOLD, 0)
        player1.take_action(Constants.Action.CALL, 60)

        first = table.first_player(Constants.Street.TURN)
        self.assertIsNone(first)

        table.round_reset()
        first = table.first_player(Constants.Street.RIVER)
        self.assertIsNone(first)

    def test_next(self):
        table = Table(50, None, 4)
        player1 = Mock(spec=Player)  # btn
        player2 = Mock(spec=Player)  # sb
        player3 = Mock(spec=Player)  # bb
        player4 = Mock(spec=Player)  # utg

        table.seat_player(player1)
        table.seat_player(player2)
        table.seat_player(player3)
        table.seat_player(player4)
        table.shift_button()

        first = table.first_player(Constants.Street.PREFLOP)
        self.assertEqual(first.position, Constants.Position.UTG)
        self.assertEqual(first, player4)

        next_one = table.next_player(first, 0)
        self.assertEqual(next_one, player1)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = table.next_player(next_one, 100)
        self.assertEqual(next_one, player2)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = table.next_player(next_one, 100)
        self.assertEqual(next_one, player3)

        next_one = table.next_player(next_one, 100)
        self.assertEqual(next_one, player4)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = table.next_player(next_one, 100)
        self.assertEqual(next_one, player3)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = table.next_player(next_one, 100)
        self.assertIsNone(next_one)

    def test_get_active_players(self):
        # 4-seats table
        table = Table(10, None, 4)
        player1 = Player(200, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)
        player3 = Player(200, 'fish03')
        table.seat_player(player3)
        player4 = Player(200, 'fish04')
        table.seat_player(player4)

        table.shift_button()
        player2.take_action(Constants.Action.BET, 50)
        player3.take_action(Constants.Action.FOLD, 0)
        player4.take_action(Constants.Action.CALL, 50)
        player1.take_action(Constants.Action.CALL, 50)

        self.assertEqual(len(table.get_active_players()), 3)

    def test_get_players_with_stack(self):
        # 4-seats table
        table = Table(10, None, 4)
        player1 = Player(100, 'fish01')
        table.seat_player(player1)
        player2 = Player(200, 'fish02')
        table.seat_player(player2)
        player3 = Player(200, 'fish03')
        table.seat_player(player3)
        player4 = Player(200, 'fish04')
        table.seat_player(player4)

        table.shift_button()
        player2.take_action(Constants.Action.BET, 95)
        player3.take_action(Constants.Action.FOLD, 0)
        player4.take_action(Constants.Action.CALL, 95)
        player1.take_action(Constants.Action.CALL, 95)

        self.assertEqual(len(table.get_players_with_stack()), 4)
        
        table.hand_reset()
        self.assertEqual(len(table.get_players_with_stack()), 3)
