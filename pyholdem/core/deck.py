from random import shuffle
from pyholdem.core.card import Card


class Deck(object):

    def __init__(self):
        self.deck = self._setup()
        self.shuffle()

    def shuffle(self):
        shuffle(self.deck)

    def draw(self, n=1):
        if n == 1:
            return self.deck.pop(0)

        cards = []
        for _ in range(n):
            cards.append(self.draw())

        return cards

    def restore(self):
        self.deck = self._setup()

    def _setup(self):
        deck = list()
        for rank in Card.STR_RANKS:
            for suit in Card.STR_SUIT_TO_INT_SUIT:
                c = Card(rank + suit)
                deck.append(c.value)
        return deck
