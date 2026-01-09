import unittest
from neholdem.utils.analysor import Analysor


class TestAnalysor(unittest.TestCase):

    def test_get_preflop_equity(self):
        result = Analysor.get_preflop_equity(['3d', '2h'])
        self.assertEqual(result, 0.3489)

        result = Analysor.get_preflop_equity(['Ts', 'Td'])
        self.assertEqual(result, 0.7535)

        result = Analysor.get_preflop_equity(['9d', 'Kd'])
        self.assertEqual(result, 0.6124)

    def test_calc_prwin(self):
        my_cards = ['3s', 'Qh']
        cards_on_table = ['2c', '5h', '7c']
        result = Analysor.calc_prwin(my_cards, cards_on_table, opp_amount=1)
        self.assertAlmostEqual(result, 0.331, delta=0.01)

        my_cards = ['Jh', 'Qs']
        cards_on_table = ['5c', 'Jd', 'As', 'Ks', 'Qd']
        result = Analysor.calc_prwin(my_cards, cards_on_table, opp_amount=1)
        self.assertAlmostEqual(result, 0.770, delta=0.01)

    def test_calc_versus_prwin(self):
        my_cards = ['5h', 'Kd']
        cards_on_table = ['Kh', 'Js', '2c', 'Qs']
        result = Analysor.calc_versus_prwin(my_cards, cards_on_table)
        self.assertAlmostEqual(result, 0.8608, delta=0.01)

    def test_calc_hand_potential(self):
        my_cards = ['5h', 'Kd']
        cards_on_table = ['Kh', 'Js', '2c', 'Qs']
        result = Analysor.calc_hand_potential(my_cards, cards_on_table)
        print(result)
