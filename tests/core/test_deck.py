import unittest
from pyholdem.core.deck import Deck


class TestDeck(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def test_draw(self):
        self.assertEqual(len(self.deck.deck), 52)

        self.deck.draw(2)
        self.assertEqual(len(self.deck.deck), 50)

        self.deck.draw(3)
        self.assertEqual(len(self.deck.deck), 47)

        self.deck.restore()
        self.assertEqual(len(self.deck.deck), 52)

        self.deck.shuffle()
        self.assertEqual(len(self.deck.deck), 52)
