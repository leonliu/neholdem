import unittest
from unittest.mock import Mock
from pyholdem.core.deck import Deck
from pyholdem.utils.config import Config
from pyholdem.api.constants import Constants


class TestDeck(unittest.TestCase):

    def test_draw_fixed(self):
        config = Config()
        config.deal_fixed_cards = {
            "hole": [
                {"btn": ["As", "Kd"]},
                {"bb": ["Ts", "Th"]}
            ],
            "community": ["Qd", "9c", "4h", "7h", "Js"]
        }
        deck = Deck(config)
        btn = Mock()
        btn.position = Constants.Position.BTN
        cards = deck.draw(btn)
        for c in cards:
            self.assertIn(str(c), ["As", "Kd"])

        bb = Mock()
        bb.position = Constants.Position.BB
        cards = deck.draw(bb)
        for c in cards:
            self.assertIn(str(c), ["Ts", "Th"])

        sb = Mock()
        sb.position = Constants.Position.SB
        cards = deck.draw(sb)
        self.assertEqual(deck.remains(), 50)

        cards = deck.draw(street=Constants.Street.FLOP)
        self.assertEqual(len(cards), 3)
        for c in cards:
            self.assertIn(str(c), ["Qd", "9c", "4h"])

        cards = deck.draw(street=Constants.Street.TURN)
        self.assertEqual(len(cards), 1)
        self.assertEqual(str(cards[0]), "7h")

        cards = deck.draw(street=Constants.Street.RIVER)
        self.assertEqual(len(cards), 1)
        self.assertEqual(str(cards[0]), "Js")

        cards = deck.draw(street=Constants.Street.PREFLOP)
        self.assertEqual(len(cards), 0)

    def test_draw_from_deck(self):
        config = Config()
        config.deal_fixed_cards = None
        deck = Deck(config)
        btn = Mock()
        btn.position = Constants.Position.BTN
        deck.draw(btn)
        self.assertEqual(deck.remains(), 50)

        bb = Mock()
        bb.position = Constants.Position.BB
        deck.draw(bb)
        self.assertEqual(deck.remains(), 48)

        sb = Mock()
        sb.position = Constants.Position.SB
        deck.draw(sb)
        self.assertEqual(deck.remains(), 46)

        cards = deck.draw(street=Constants.Street.PREFLOP)
        self.assertEqual(len(cards), 0)
        self.assertEqual(deck.remains(), 46)

        cards = deck.draw(street=Constants.Street.FLOP)
        self.assertEqual(len(cards), 3)
        self.assertEqual(deck.remains(), 43)

        cards = deck.draw(street=Constants.Street.TURN)
        self.assertEqual(len(cards), 1)
        self.assertEqual(deck.remains(), 42)

        cards = deck.draw(street=Constants.Street.RIVER)
        self.assertEqual(len(cards), 1)
        self.assertEqual(deck.remains(), 41)

        deck.restore()
        self.assertEqual(deck.remains(), 52)

    def test_draw_big(self):
        config = Config()
        config.deal_fixed_cards = None
        config.deal_big_cards = True
        deck = Deck(config)
        btn = Mock()
        btn.position = Constants.Position.BTN
        cards = deck.draw(btn)
        self.assertEqual(deck.remains(), 50)
        cond1 = abs(cards[0].rank - cards[1].rank) == 1
        cond2 = cards[0].suit == cards[1].suit
        self.assertTrue(cond1 or cond2)

        bb = Mock()
        bb.position = Constants.Position.BB
        cards = deck.draw(bb)
        self.assertEqual(deck.remains(), 48)
        cond1 = abs(cards[0].rank - cards[1].rank) == 1
        cond2 = cards[0].suit == cards[1].suit
        self.assertTrue(cond1 or cond2)
