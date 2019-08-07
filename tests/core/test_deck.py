import unittest
from pyholdem.core.deck import Deck


class TestDeck(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def test_draw(self):
        self.assertEqual(len(self.deck._cards), 52)

        cards = self.deck.draw(2)
        self.assertEqual(len(self.deck._cards), 50)

        self.deck.draw(3)
        self.assertEqual(len(self.deck._cards), 47)

        cards = self.deck.draw()
        self.assertEqual(len(cards), 1)

        cards = self.deck.draw()
        self.assertEqual(len(cards), 1)
        self.assertEqual(len(self.deck._cards), 45)

        self.deck.restore()
        self.assertEqual(len(self.deck._cards), 52)

        self.deck.shuffle()
        self.assertEqual(len(self.deck._cards), 52)

    def test_draw_big_hole(self):
        ret = self.deck.draw_big_hole()
        print(str(ret[0]), str(ret[1]))
