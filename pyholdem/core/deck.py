import random
from pyholdem.core.card import Card


class Deck(object):

    def __init__(self):
        self._cards = []
        self.restore()
        self.shuffle()

    @property
    def cards(self):
        return self._cards[::]
        
    def shuffle(self):
        random.shuffle(self._cards)

    def draw(self, n=1):
        """Draws cards from the deck.

        Keyword Arguments:
            n {int} -- number of card to be drawed (default: {1})

        Returns:
            list -- a list of cards
        """
        cards = []
        if n == 1:
            cards.append(self._cards.pop(0))
        else:
            for _ in range(n):
                cards += self.draw()
        return cards

    def draw_random(self, n=1, pop=True):
        """Draws one card randomly from the deck.
        """
        cards = random.sample(self._cards, k=n)
        if pop:
            for card in cards:
                self._cards.remove(card)
        return cards

    def draw_big_hole(self):
        """Draws big hole cards, be suited or connected
        """
        cards = []
        while not cards:
            sample = random.sample(self._cards, k=2)
            card1 = sample[0]
            card2 = sample[1]
            if card1.suit == card2.suit or abs(card1.rank - card2.rank) < 2:
                cards = sample

        for card in cards:
            self._cards.remove(card)

        return cards

    def remove(self, card):
        """Removes specified card from deck. If card is not in the deck, a
        ValueError is raised.

        Arguments:
            card {Card} -- the card to be removed
        """
        self._cards.remove(card)

    def remains(self):
        """Gives number of cards remained in the deck. 

        Returns:
            int -- number of cards left
        """
        return len(self._cards)

    def restore(self):
        if self._cards:
            self._cards.clear()
        for rank in Card.STR_RANKS:
            for suit in Card.STR_SUIT_TO_INT_SUIT:
                self._cards.append(Card(rank + suit))
