import unittest
from pyholdem.api.hand import Hand
from pyholdem.core.card import Card


class TestHand(unittest.TestCase):

    def test_get_preflop_equity(self):
        result = Hand.get_preflop_equity(['3d', '2h'])
        self.assertEqual(result, 0.3489)

        result = Hand.get_preflop_equity(['Ts', 'Td'])
        self.assertEqual(result, 0.7535)

        result = Hand.get_preflop_equity(['9d', 'Kd'])
        self.assertEqual(result, 0.6124)

    def test_calc_prwin(self):
        my_cards = ['3s', 'Qh']
        cards_on_table = ['2c', '5h', '7c']
        result = Hand.calc_prwin(my_cards, cards_on_table, opp_amount=1)
        self.assertAlmostEqual(result, 0.331, delta=0.01)
        
        my_cards = ['Jh', 'Qs']
        cards_on_table = ['5c', 'Jd', 'As', 'Ks', 'Qd']
        result = Hand.calc_prwin(my_cards, cards_on_table, opp_amount=1)
        self.assertAlmostEqual(result, 0.770, delta=0.01)

    def test_calc_versus_prwin(self):
        my_cards = ['5h', 'Kd']
        cards_on_table = ['Kh', 'Js', '2c', 'Qs']
        result = Hand.calc_versus_prwin(my_cards, cards_on_table)
        self.assertAlmostEqual(result, 0.8608, delta=0.01)

    def test_calc_hand_potential(self):
        my_cards = ['5h', 'Kd']
        cards_on_table = ['Kh', 'Js', '2c', 'Qs']
        result = Hand.calc_hand_potential(my_cards, cards_on_table)
        print(result)

    def test_has_overcards(self):
        result = Hand.has_overcards(['Qh', 'Kh'], ['Th', 'Js', '4h'])
        self.assertTrue(result)

        result = Hand.has_overcards(['As', '7d'], ['9s', '5h', '3c'])
        self.assertFalse(result)

    def test_has_hidden_set(self):
        result = Hand.has_hidden_set(['5s', '5h'], ['Td', '9c', '5c'])
        self.assertTrue(result)

        result = Hand.has_hidden_set(['9s', '9d'], ['4d', '9c', '4c'])
        self.assertFalse(result)

    def test_is_inside_straight_draw(self):
        result = Hand.is_inside_straight_draw(['9h', '7c'], ['5d', '6s', 'As'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['6h', '2c'], ['5d', 'Qs', '3s'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['Kh', '9c'], ['Qd', 'Js', '2s'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['Ah', 'Jc'], ['Qd', 'Ts', '4s'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['Ah', '4c'], ['5d', '3s', 'Ts'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['Ah', '4c'], ['5d', '2s', 'Ts'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['Ah', '2c'], ['5d', '3s', 'Ts'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['Ac', 'Jh'], ['Ks', 'Qd', '5c'])
        self.assertTrue(result)

        result = Hand.is_inside_straight_draw(['2h', '3c'], ['Ad', '4s', '9s'])
        self.assertTrue(result)

    def test_is_open_straight_draw(self):
        result = Hand.is_open_straight_draw(['8h', '7c'], ['5d', '6s', 'As'])
        self.assertTrue(result)

        result = Hand.is_open_straight_draw(['Kh', 'Tc'], ['Jd', 'Qs', '3s'])
        self.assertTrue(result)

        result = Hand.is_open_straight_draw(['Ah', 'Jc'], ['Qd', 'Ts', '4s'])
        self.assertFalse(result)

        result = Hand.is_open_straight_draw(['Ah', '4c'], ['5d', '3s', 'Ts'])
        self.assertFalse(result)

        result = Hand.is_open_straight_draw(['Ac', 'Jh'], ['Ks', 'Qd', '5c'])
        self.assertFalse(result)

        result = Hand.is_open_straight_draw(['2h', '3c'], ['Ad', '4s', '9s'])
        self.assertFalse(result)

    def test_is_flush_draw(self):
        result = Hand.is_flush_draw(['5h', 'Qh'], ['2h', '7d', '8h'])
        self.assertTrue(result)

        result = Hand.is_flush_draw(['Ts', 'Qs'], ['4s', '8s', '2d', '5s'])
        self.assertFalse(result)

        result = Hand.is_flush_draw(['Ac', 'Qc'], ['9h', '3c', 'Jd'])
        self.assertFalse(result)
