import unittest
from unittest.mock import Mock
from pyholdem.core.table import Table
from pyholdem.core.constants import Constants
from pyholdem.core.seat import Seat


class TestTable(unittest.TestCase):

    def setUp(self):
        self.table = Table(20, num_of_seats=9)

    def test_basic(self):
        self.assertEqual(self.table.blind, 20)
        self.assertEqual(len(self.table._seats), 9)
        self.assertEqual(len(self.table.players), 0)
        self.assertIsNone(self.table._iterator)
        self.assertEqual(len(self.table.community_cards), 0)

    def test_seating(self):

        for i in range(9):
            player = Mock()
            self.table.seat_player(player)
            self.assertEqual(len(self.table.players), i+1)

        player10 = Mock()
        self.assertFalse(self.table.seat_player(player10))
        self.assertEqual(len(self.table.players), 9)

        self.table.hand_reset()
        self.assertEqual(len(self.table.players), 9)

        self._cleanup()
        self.assertEqual(len(self.table.players), 0)

    def test_add_cards(self):
        cards = [Mock(), Mock(), Mock()]
        self.table.add_community_card(cards)
        self.assertEqual(len(self.table.community_cards), 3)

        self.table.add_community_card([Mock()])
        self.assertEqual(len(self.table.community_cards), 4)

        self.table.add_community_card([Mock()])
        self.assertEqual(len(self.table.community_cards), 5)

        with self.assertRaises(ValueError):
            self.table.add_community_card(Mock())
        self.assertEqual(len(self.table.community_cards), 5)

    def test_shift_button(self):
        # heads-up
        player1 = self._setup_player('fish01')
        player2 = self._setup_player('fish02')
        self.table.shift_button()
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(player2.position, Constants.Position.BB)

        self.table.shift_button()
        self.assertEqual(player1.position, Constants.Position.BB)
        self.assertEqual(player2.position, Constants.Position.BTN)

        # 5-table
        player3 = self._setup_player('fish03')
        player4 = self._setup_player('fish04')
        player5 = self._setup_player('fish05')
        self.table.shift_button()
        self.assertEqual(player1.position, Constants.Position.BTN)
        self.assertEqual(player3.position, Constants.Position.BB)
        self.assertEqual(player4.position, Constants.Position.UTG)
        self.assertEqual(player5.position, Constants.Position.CO)

        # 6-table
        player6 = self._setup_player('fish06')
        self.table.shift_button()
        self.assertEqual(player2.position, Constants.Position.BTN)
        self.assertEqual(player6.position, Constants.Position.CO)
        self.assertEqual(player1.position, Constants.Position.HJ)

        # 7-table
        player7 = self._setup_player('fish07')
        self.table.shift_button()
        self.assertEqual(player3.position, Constants.Position.BTN)
        self.assertEqual(player7.position, Constants.Position.CO)
        self.assertEqual(player6.position, Constants.Position.UTG_1)

        # 8-table
        player8 = self._setup_player('fish08')
        self.table.shift_button()
        self.assertEqual(player4.position, Constants.Position.BTN)
        self.assertEqual(player8.position, Constants.Position.CO)
        self.assertEqual(player7.position, Constants.Position.UTG_2)

        # 9-table
        player9 = self._setup_player('fish09')
        self.table.shift_button()
        self.assertEqual(player5.position, Constants.Position.BTN)
        self.assertEqual(player9.position, Constants.Position.CO)
        self.assertEqual(player8.position, Constants.Position.UTG_3)

        self._cleanup()

    def test_first(self):
        self._setup_player('fish01', True, False, False)
        self._setup_player('fish02', True, False, False)
        self.table.shift_button()

        first = self.table.first_player(Constants.Street.PREFLOP)
        self.assertEqual(first.name, 'fish01')
        self.assertEqual(first.position, Constants.Position.BTN)

        first = self.table.first_player(Constants.Street.FLOP)
        self.assertEqual(first.name, 'fish02')
        self.assertEqual(first.position, Constants.Position.BB)

        self._cleanup()

        self._setup_player('fish01', False, False, False)
        self._setup_player('fish02', True, False, False)
        self.table.shift_button()
        first = self.table.first_player(Constants.Street.TURN)
        self.assertIsNone(first)
        self._cleanup()

        self._setup_player('fish01', True, True, False)
        self._setup_player('fish02', True, False, False)
        self.table.shift_button()
        first = self.table.first_player(Constants.Street.TURN)
        self.assertIsNone(first)
        self._cleanup()

        self._setup_player('fish01', True, False, False)
        self._setup_player('fish02', True, False, False)
        self._setup_player('fish03', True, False, False)
        self._setup_player('fish04', True, False, False)
        self._setup_player('fish05', True, False, False)
        self._setup_player('fish06', True, False, False)
        self.table.shift_button()
        first = self.table.first_player(Constants.Street.PREFLOP)
        self.assertEqual(first.name, 'fish04')
        self.assertEqual(first.position, Constants.Position.UTG)
        first = self.table.first_player(Constants.Street.FLOP)
        self.assertEqual(first.name, 'fish02')
        self.assertEqual(first.position, Constants.Position.SB)
        self._cleanup()

        self._setup_player('fish01', True, False, False)
        self._setup_player('fish02', False, False, False)
        self._setup_player('fish03', True, False, False)
        self.table.shift_button()
        first = self.table.first_player(Constants.Street.FLOP)
        self.assertEqual(first.name, 'fish03')
        self.assertEqual(first.position, Constants.Position.BB)
        self._cleanup()

        self._setup_player('fish01', True, False, False)
        self._setup_player('fish02', False, False, False)
        self._setup_player('fish03', True, True, False)
        self.table.shift_button()
        first = self.table.first_player(Constants.Street.RIVER)
        self.assertIsNone(first)
        self._cleanup()

    def test_next(self):
        player1 = self._setup_continuable_player('fish01', True) # btn
        player2 = self._setup_continuable_player('fish02', True) # sb
        player3 = self._setup_continuable_player('fish03', True) # bb
        player4 = self._setup_continuable_player('fish04', True) # utg
        self.table.shift_button()

        first = self.table.first_player(Constants.Street.PREFLOP)
        self.assertEqual(first.position, Constants.Position.UTG)
        self.assertEqual(first, player4)

        next_one = self.table.next_player(first, 0)
        self.assertEqual(next_one, player1)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = self.table.next_player(next_one, 100)
        self.assertEqual(next_one, player2)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = self.table.next_player(next_one, 100)
        self.assertEqual(next_one, player3)

        next_one = self.table.next_player(next_one, 100)
        self.assertEqual(next_one, player4)
        next_one.is_able_to_continue = Mock(return_value=False)

        next_one = self.table.next_player(next_one, 100)
        self.assertEqual(next_one, player3)
        next_one.is_able_to_continue = Mock(return_value=False)
        
        next_one = self.table.next_player(next_one, 100)
        self.assertIsNone(next_one)

    def _setup_player(self, name, is_active=True, is_allin=False, is_busted=False):
        player = Mock()
        player.name = name
        player.position = Constants.Position.UNKNOWN
        player.is_active = Mock(return_value=is_active)
        player.is_allin = Mock(return_value=is_allin)
        player.is_busted = Mock(return_value=is_busted)
        self.table.seat_player(player)
        return player

    def _setup_continuable_player(self, name, continuable):
        player = Mock()
        player.name = name
        player.position = Constants.Position.UNKNOWN
        player.is_able_to_continue = Mock(return_value=continuable)
        player.is_allin = Mock(return_value=False)
        player.is_active = Mock(return_value=True)
        self.table.seat_player(player)
        return player

    def _cleanup(self):
        for _ in range(len(self.table.players)):
            player = self.table.players[0]
            self.table.player_leave(player)


if __name__ == '__main__':
    unittest.main()
