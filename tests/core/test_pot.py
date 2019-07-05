import unittest
from unittest.mock import Mock
from pyholdem.core.pot import Pot
from pyholdem.core.card import Card

class TestPot(unittest.TestCase):
    def setUp(self):
        player1 = Mock()
        player1.hole_card = [Card('Js'), Card('6s')]
        player1.paid_amount_of_hand = 50
        player1.is_active = Mock(return_value=True)
        player1.is_allin = Mock(return_value=True)

        player2 = Mock()
        player2.hole_card = [Card('8s'), Card('Td')]
        player2.paid_amount_of_hand = 120
        player2.is_active = Mock(return_value=True)
        player2.is_allin = Mock(return_value=False)

        player3 = Mock()
        player3.hole_card = [Card('Ac'), Card('8h')]
        player3.paid_amount_of_hand = 75
        player3.is_active = Mock(return_value=True)
        player3.is_allin = Mock(return_value=True)

        player4 = Mock()
        player4.hole_card = [Card('5c'), Card('5d')]
        player4.paid_amount_of_hand = 100
        player4.is_active = Mock(return_value=True)
        player4.is_allin = Mock(return_value=True)

        player5 = Mock()
        player5.hole_card = [Card('2s'), Card('4c')]
        player5.paid_amount_of_hand = 20
        player5.is_active = Mock(return_value=False)
        player5.is_allin = Mock(return_value=False)

        player6 = Mock()
        player6.hole_card = [Card('Ad'), Card('4d')]
        player6.paid_amount_of_hand = 120
        player6.is_active = Mock(return_value=True)
        player6.is_allin = Mock(return_value=False)

        self.table = Mock()
        self.table.players = [player1, player2, player3, player4, player5, player6]
        self.table.community_cards = [Card('5s'), Card('7d'), Card('Ah'), Card('Ts'), Card('9s')]
        self.pot = Pot(self.table)

    def test_distribute_pots(self):
        ret = self.pot.distribute_pots()
        prizes = list(ret.values())
        self.assertEqual(prizes[0][0], 270)
        self.assertEqual(prizes[3][0], 175)
        self.assertEqual(prizes[5][0], 40)

    def test_distribute_pots_case2(self):
        self._setup_players_for_case2()
        ret = self.pot.distribute_pots()
        prizes = list(ret.values())
        self.assertEqual(prizes[0][0], 125)
        self.assertEqual(prizes[1][0], 0)
        self.assertEqual(prizes[2][0], 100)
        self.assertEqual(prizes[3][0], 125)
        self.assertEqual(prizes[4][0], 25)

    def test_create_side_pots(self):
        ret = self.pot._create_side_pots(self.table.players)
        self.assertEqual(len(ret), 3)
        self.assertEqual(ret[0]['amount'], 270)
        self.assertEqual(len(ret[0]['contributors']), 5)

        main_pot = self.pot._create_main_pot(self.table.players, ret)
        print(ret, main_pot)

    def test_create_side_pots_case2(self):
        self._setup_players_for_case2()
        ret = self.pot._create_side_pots(self.table.players)

        main_pot = self.pot._create_main_pot(self.table.players, ret)
        print(ret, main_pot)

    def _setup_players_for_case2(self):
        player1 = Mock()
        player1.hole_card = [Card('As'), Card('Qc')]
        player1.paid_amount_of_hand = 100
        player1.is_active = Mock(return_value=True)
        player1.is_allin = Mock(return_value=True)

        player2 = Mock()
        player2.hole_card = [Card('4h'), Card('5h')]
        player2.paid_amount_of_hand = 75
        player2.is_active = Mock(return_value=True)
        player2.is_allin = Mock(return_value=True)

        player3 = Mock()
        player3.hole_card = [Card('Ad'), Card('Ks')]
        player3.paid_amount_of_hand = 50
        player3.is_active = Mock(return_value=True)
        player3.is_allin = Mock(return_value=True)

        player4 = Mock()
        player4.hole_card = [Card('7d'), Card('7s')]
        player4.paid_amount_of_hand = 25
        player4.is_active = Mock(return_value=True)
        player4.is_allin = Mock(return_value=True)

        player5 = Mock()
        player5.hole_card = [Card('Qs'), Card('4c')]
        player5.paid_amount_of_hand = 125
        player5.is_active = Mock(return_value=True)
        player5.is_allin = Mock(return_value=False)

        self.table.players.clear()
        self.table.players = [player1, player2, player3, player4, player5]
        self.table.community_cards = [Card('Qd'), Card('7c'), Card('Kh'), Card('9h'), Card('2d')]

if __name__ == '__main__':
    unittest.main() 