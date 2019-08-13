import random
from pyholdem.core.card import Card
from pyholdem.api.constants import Constants


class Deck(object):

    def __init__(self, config):
        self._deck = []
        self._fixed_deck = config.deal_fixed_cards
        self._deal_big_cards = config.deal_big_cards
        self.restore()
        self.shuffle()

    @property
    def cards(self):
        return self._deck[::]

    def shuffle(self):
        random.shuffle(self._deck)

    def draw(self, player=None, street=None):
        """Draws cards from the deck.

        Arguments:
            player {Player} -- if a player is given, draw two hole cards
            steet (Constants.Street) -- if a street is given, draw community cards

        Returns:
            [list] -- list of cards
        """
        if not player and street is None:
            raise ValueError('all arguments are None!')
        if player and street:
            raise ValueError('should use only one argument!')

        ret = []
        if player:
            if self._fixed_deck:
                ret = self._draw_fixed_hole(player)
            elif self._draw_big_hole:
                ret = self._draw_big_hole()
            else:
                ret = self._draw_from_deck(2)
        elif street:
            if self._fixed_deck:
                ret = self._draw_fixed_community(street)
            elif street == Constants.Street.FLOP:
                ret = self._draw_from_deck(3)
            elif street in [Constants.Street.TURN, Constants.Street.RIVER]:
                ret = self._draw_from_deck(1)
        return ret

    def _draw_from_deck(self, n=1):
        cards = []
        if n == 1:
            cards.append(self._deck.pop(0))
        else:
            for _ in range(n):
                cards += self._draw_from_deck()
        return cards

    def _draw_fixed_hole(self, player):
        pos = str(player.position)
        clist = self._fixed_deck['hole']
        ret = None
        for cdict in clist:
            if pos in cdict:
                ret = Card.cards_from_string(cdict[pos])
                break
        # fallback to draw from deck
        if not ret:
            ret = self._draw_from_deck(2)
        return ret

    def _draw_big_hole(self):
        cards = []
        while not cards:
            sample = random.sample(self._deck, k=2)
            card1 = sample[0]
            card2 = sample[1]
            if card1.suit == card2.suit or abs(card1.rank - card2.rank) < 2:
                cards = sample

        for card in cards:
            self._deck.remove(card)

        return cards

    def _draw_fixed_community(self, street):
        community = self._fixed_deck['community']
        ret = []
        if street == Constants.Street.FLOP:
            ret = Card.cards_from_string(community[:3])
        elif street == Constants.Street.TURN:
            ret.append(Card(community[3]))
        elif street == Constants.Street.RIVER:
            ret.append(Card(community[4]))
        return ret

    def draw_random(self, n=1, pop=True):
        """Draws one card randomly from the deck.
        """
        cards = random.sample(self._deck, k=n)
        if pop:
            for card in cards:
                self._deck.remove(card)
        return cards

    def remove(self, card):
        """Removes specified card from deck. If card is not in the deck, a
        ValueError is raised.

        Arguments:
            card {Card} -- the card to be removed
        """
        self._deck.remove(card)

    def remains(self):
        """Gives number of cards remained in the deck. 

        Returns:
            int -- number of cards left
        """
        return len(self._deck)

    def restore(self):
        if self._deck:
            self._deck.clear()
        for rank in Card.STR_RANKS:
            for suit in Card.STR_SUIT_TO_INT_SUIT:
                self._deck.append(Card(rank + suit))
