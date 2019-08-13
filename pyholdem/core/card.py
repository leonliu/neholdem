from pyholdem.utils.schemas import SchemaCard


class Card:
    """
    Card is represented as 32-bit integers, as below:
            bit rank      suit rank  prime
        +--------+--------+--------+--------+
        |xxxbbbbb|bbbbbbbb|cdhsrrrr|xxpppppp|
        +--------+--------+--------+--------+
    p = prime number of rank (deuce=2, trey=3, four=5,..., ace=41)
    r = rank of card (deuce=0, trey=1, four=2,..., ace=12)
    cdhs = suit of card (bit turned on based on suit of card)
    b = bit turned on based on rank of card
    x = unused

    Bit pattern examples:
        xxxAKQJT 89765432 cdhsrrrr xxpppppp
        00010000 00000000 01001011 00100101  Kd
        00000000 00001000 00010011 00000111  5s
        00000010 00000000 10001001 00011101  Jc

    This is inspired by Cactus Kev's algorithm:
    http://suffe.cool/poker/evaluator.html
    """

    STR_RANKS = '23456789TJQKA'
    STR_SUITS = 'shdc'
    INT_RANKS = range(13)
    INT_SUITS = [1, 2, 4, 8]
    PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]

    STR_RANK_TO_INT_RANK = dict(zip(STR_RANKS, INT_RANKS))
    STR_SUIT_TO_INT_SUIT = dict(zip(STR_SUITS, INT_SUITS))
    INT_SUIT_TO_STR_SUIT = 'xshxdxxxc'

    def __init__(self, string):
        """Create card instance

        Arguments:
            string {str} -- string representation in 'rank, suit' format, e.g. '9h'
        """
        card_str = string.strip()
        self.rank = Card.STR_RANK_TO_INT_RANK[card_str[0]]
        self.suit = Card.STR_SUIT_TO_INT_SUIT[card_str[1]]

        rank_prime = Card.PRIMES[self.rank]
        rank_bit = 1 << self.rank << 16
        suit_bit = self.suit << 12
        rank_part = self.rank << 8
        self.value = rank_bit | suit_bit | rank_part | rank_prime

    def __eq__(self, other):
        return (
            self.__class__ == other.__class__ and
            self.rank == other.rank and
            self.suit == other.suit
        )

    def __hash__(self):
        return hash((self.rank, self.suit))

    def __str__(self):
        return Card.STR_RANKS[self.rank] + Card.INT_SUIT_TO_STR_SUIT[self.suit]

    def get_rank_bit(self):
        return (self.value >> 16) & 0x1FFF

    def get_prime(self):
        return self.value & 0x3F

    def binary_value(self):
        bstr = bin(self.value)[2:][::-1]  # chop off 0b and reverse
        output = list("".join(['0000' + '\t'] * 7) + '0000')
        for i in range(len(bstr)):
            output[i + int(i/4)] = bstr[i]

        output.reverse()
        return "".join(output)

    def serialize(self):
        return SchemaCard().dump(self)

    @staticmethod
    def hand_to_binary(card_strs):
        """Expects a list of cards as strings and returns a list of integers
        of same length corresponding to those strings.
        """
        blist = []
        for cstr in card_strs:
            card = Card(cstr)
            blist.append(card.value)
            return blist

    @staticmethod
    def prime_product_from_hand(cards):
        """Gives the product of the prime values of the cards.

        Arguments:
            cards {list} -- list of Card instanes

        Returns:
            int -- prime product of cards
        """
        product = 1
        for card in cards:
            product *= (card.value & 0x3F)
        return product

    @staticmethod
    def prime_product_from_rankbits(rankbits):
        """Returns the prime product using the bitrank bits of the cards.
        rankbits is a single 32-bit (only 13 bits used) integer representing
        the rank of different ranked cards.

        This is primarilyused for evaluating flushes and straights, in these
        cases we know that the ranks are ALL different.

        Arguments:
            rankbits {int} -- xxxxxxxx xxxxxxxx xxxbbbbb bbbbbbbb
        """
        product = 1
        for i in Card.INT_RANKS:
            if rankbits & (1 << i):
                product *= Card.PRIMES[i]

        return product

    @staticmethod
    def value_to_string(card_value):
        """Returns the string value of a card

        Arguments:
            card_value {int} -- the integer representation of card
        """
        rank = (card_value >> 8) & 0x000F
        suit = (card_value >> 12) & 0x000F
        return Card.STR_RANKS[rank] + Card.INT_SUIT_TO_STR_SUIT[suit]

    @classmethod
    def string_of_cards(cls, cards):
        """Returns a string representation of the hand, the card values are
        seperated with comma in the string, e.g. 'As, Qd, 9h, 8h, 2c'.

        Arguments:
            cards {list} -- list of Card instances

        Returns:
            string -- a string composed by card values
        """
        result = str()
        first = True
        for card in cards:
            if first:
                result += str(card)
                first = False
            else:
                result += ", {}".format(str(card))
        return result

    @classmethod
    def cards_from_string(cls, cstr):
        """Returns a list of Card instances according to the given string or
        list of strings. The input should be either a string as "Ts,Ad,9c" or
        a list of string as ["Ts", "Ad", "9c"]

        Arguments:
            cstr {str or list of str} -- card string representations
        """
        str_list = None
        if isinstance(cstr, str):
            str_list = cstr.replace(" ", "").split(',')
        elif isinstance(cstr, list):
            str_list = cstr
        else:
            raise ValueError(
                'input should be either a string or list of string')

        return [Card(x) for x in str_list]

    @classmethod
    def get_cards_notation(cls, card1, card2):
        """Get notation of pocket cards, e.g. 'AQo', which can be used in range check.

        Arguments:
            card1 {str or Card} -- first card of pocket cards
            card2 {str or Card} -- second card of pocket cards

        Raises:
            ValueError: the input can be string or Card instance, other unsupported
            types incur exception

        Returns:
            str -- string notation of the pocket cards
        """
        rank_1 = rank_2 = -1
        suit_1 = suit_2 = ''
        if isinstance(card1, str) and isinstance(card2, str):
            rank_1 = Card.STR_RANK_TO_INT_RANK[card1[0]]
            rank_2 = Card.STR_RANK_TO_INT_RANK[card2[0]]
            suit_1 = card1[1]
            suit_2 = card2[1]
        elif isinstance(card1, Card) and isinstance(card2, Card):
            rank_1 = card1.rank
            rank_2 = card2.rank
            suit_1 = card1.suit
            suit_2 = card2.suit
        else:
            raise ValueError('Card or str expected!')

        suited_str = 's' if suit_1 == suit_2 else 'o'
        suited_str = '' if rank_1 == rank_2 else suited_str
        big_rank = max(rank_1, rank_2)
        small_rank = min(rank_1, rank_2)
        return Card.STR_RANKS[big_rank] + Card.STR_RANKS[small_rank] + suited_str
