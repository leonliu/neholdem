import unittest
from neholdem.core.card import Card

class TestCard(unittest.TestCase):

    def setUp(self):
        pass

    def test_creation(self):
        card = Card('7s')
        print(card.binary_value())
        self.assertEqual(str(card), '7s', 'string representation incorrect')
        self.assertEqual(card.rank, 5, 'rank incorrect')
        self.assertEqual(card.suit, 1, 'suit incorrect')
        self.assertEqual(card.get_prime(), 13, 'prime incorrect')
        self.assertEqual(card.value, 2102541, 'value incorrect')

    def test_cardequl(self):
        card1 = Card('Ad')
        card2 = Card('Ad')
        card3 = Card('As')
        self.assertNotEqual(card1, card3, 'wrong eq result')
        self.assertEqual(card1, card2, 'wrong eq result')

    def test_product_from_hand(self):
        cards = [Card('4s'), Card('6c'), Card('4d'), Card('Ah'), Card('5s')]
        self.assertEqual(Card.prime_product_from_hand(cards), 78925, 'wrong prime product')

    def test_product_from_rankbits(self):
        bits = int('0000010110110000 ', 2)  #QT976
        self.assertEqual(Card.prime_product_from_rankbits(bits), 1937221, 'wrong prime product')

    def test_products(self):
        cards = [Card('4s'), Card('6c'), Card('7d'), Card('Ah'), Card('5s')]
        product1 = Card.prime_product_from_hand(cards)
        rank_bits = 0
        for card in cards:
            rank_bits |= card.get_rank_bit()
        product2 = Card.prime_product_from_rankbits(rank_bits)
        self.assertEqual(product1, product2)

    def test_get_cards_notation(self):
        result = Card.get_cards_notation('As', 'Qs')
        self.assertEqual(result, 'AQs')

        result = Card.get_cards_notation('Qs', 'As')
        self.assertEqual(result, 'AQs')

        result = Card.get_cards_notation(Card('Qs'), Card('As'))
        self.assertEqual(result, 'AQs')

        result = Card.get_cards_notation('Td', 'Tc')
        self.assertEqual(result, 'TT')

        result = Card.get_cards_notation('9h', '2d')
        self.assertEqual(result, '92o')

        result = Card.get_cards_notation('2d', '9h')
        self.assertEqual(result, '92o')

        result = Card.get_cards_notation(Card('2d'), Card('9h'))
        self.assertEqual(result, '92o')
