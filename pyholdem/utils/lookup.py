import itertools
from pyholdem.core.card import Card


class LookupTable():
    """Number of distinct hand values:

    Straight Flush    10
    Four of a Kind    156    C(13, 2) * C(2, 1)
    Full Houses       156    C(13, 2) * C(2, 1)
    Flush             1277   C(13, 5) - 10 straight flushes
    Straight          10
    Three of a Kind   858    C(13, 3) * C(3, 1)
    Two Pair          858    C(13, 3) * C(3, 2)
    One Pair          2860   C(13, 4) * C(4, 1)
    High Card         1277   C(13, 5) - 10 straights
    --------------------------------------------------------
    Total             7462

    The lookup table maps 5 cards unique prime product to rank in 
    range [1, 7462], for example:

        Royal Flush     :  1
        75432 unsuited  :  7462
    """
    MAX_RANGE_STRAIGHT_FLUSH = 10
    MAX_RANGE_FOUR_OF_A_KIND = 166
    MAX_RANGE_FULL_HOUSE = 322
    MAX_RANGE_FLUSH = 1599
    MAX_RANGE_STRAIGHT = 1609
    MAX_RANGE_THREE_OF_A_KIND = 2467
    MAX_RANGE_TWO_PAIR = 3325
    MAX_RANGE_ONE_PAIR = 6185
    MAX_RANGE_HIGH_CARD = 7462

    MAX_RANGE_TO_RANK_CLASS = {
        MAX_RANGE_STRAIGHT_FLUSH: 1,
        MAX_RANGE_FOUR_OF_A_KIND: 2,
        MAX_RANGE_FULL_HOUSE: 3,
        MAX_RANGE_FLUSH: 4,
        MAX_RANGE_STRAIGHT: 5,
        MAX_RANGE_THREE_OF_A_KIND: 6,
        MAX_RANGE_TWO_PAIR: 7,
        MAX_RANGE_ONE_PAIR: 8,
        MAX_RANGE_HIGH_CARD: 9
    }

    RANK_CLASS_TO_STRING = {
        1: 'Straight Flush',
        2: 'Four of a Kind',
        3: 'Full House',
        4: 'Flush',
        5: 'Straight',
        6: 'Three of a Kind',
        7: 'Two Pair',
        8: 'One Pair',
        9: 'High Card'
    }

    def __init__(self):
        self.flush_lookup = {}
        self.rank_lookup = {}

        self.flushes()
        self.multiples()

    def flushes(self):
        """Straight Flushes and Flushes. The lookup table maps the prime
        product to integer hand index.
        """
        straight_flushes = [
            7936,  # '0b1111100000000' AKQJT
            3968,  # '0b111110000000' KQJT9
            1984,  # '0b11111000000' QJT98
            992,  # '0b1111100000' JT987
            496,  # '0b111110000' T9876
            248,  # '0b11111000' 98765
            124,  # '0b1111100' 87654
            62,  # '0b111110' 76543
            31,  # '0b11111' 65432
            4111,  # '0b1000000001111' 5432A
        ]

        flushes = []
        generator = self.next_bit_permution(int('0b11111', 2))

        # Flushes include Straight Flushes have all cards with unique rank
        num_flushes = 1277 + LookupTable.MAX_RANGE_STRAIGHT_FLUSH
        for _ in range(num_flushes - 1):
            hbits = next(generator)
            is_straight_flush = False
            for hand in straight_flushes:
                if not hbits ^ hand:
                    is_straight_flush = True
                    break
            if not is_straight_flush:
                flushes.append(hbits)

        # reverse the flush table to start from most powerful hands
        flushes.reverse()

        rank = 1  # royal flush
        for hbits in straight_flushes:
            product = Card.prime_product_from_rankbits(hbits)
            self.flush_lookup[product] = rank
            rank += 1

        rank = LookupTable.MAX_RANGE_FULL_HOUSE + 1  # start of flush
        for hbits in flushes:
            product = Card.prime_product_from_rankbits(hbits)
            self.flush_lookup[product] = rank
            rank += 1

        # reuse these bit sequences for straights and high cards
        # since they are inherently related and differ only by context
        self.straight_and_highcards(straight_flushes, flushes)

    def straight_and_highcards(self, st_rankbits, hc_rankbits):
        """Straights and High Cards also have unique five card sets.

        Arguments:
            st_rankbits {list} -- Straight hands five card rank bits
            hc_rankbits {list} -- High Cards hands five card rank bits
        """
        rank = LookupTable.MAX_RANGE_FLUSH + 1  # start of straight
        for hbits in st_rankbits:
            product = Card.prime_product_from_rankbits(hbits)
            self.rank_lookup[product] = rank
            rank += 1

        rank = LookupTable.MAX_RANGE_ONE_PAIR + 1  # start of high card
        for hbits in hc_rankbits:
            product = Card.prime_product_from_rankbits(hbits)
            self.rank_lookup[product] = rank
            rank += 1

    def multiples(self):
        """One Pair, Tow Pair, Three of a Kind, Full House and 4 of a Kind
        """
        ranks = range(len(Card.INT_RANKS) - 1, -1, -1)

        # Four of a Kind
        rank = LookupTable.MAX_RANGE_STRAIGHT_FLUSH + 1
        for r in ranks:
            kickers = list(ranks)
            kickers.remove(r)

            for k in kickers:
                product = (Card.PRIMES[r]**4) * Card.PRIMES[k]
                self.rank_lookup[product] = rank
                rank += 1

        # Full House
        rank = LookupTable.MAX_RANGE_FOUR_OF_A_KIND + 1
        for r in ranks:
            pair_ranks = list(ranks)
            pair_ranks.remove(r)
            for pr in pair_ranks:
                product = (Card.PRIMES[r]**3) * (Card.PRIMES[pr]**2)
                self.rank_lookup[product] = rank
                rank += 1

        # Three of a Kind
        rank = LookupTable.MAX_RANGE_STRAIGHT + 1
        for r in ranks:
            kickers = list(ranks)
            kickers.remove(r)
            gen = itertools.combinations(kickers, 2)

            for k1, k2 in gen:
                product = (Card.PRIMES[r]**3) * \
                    Card.PRIMES[k1] * Card.PRIMES[k2]
                self.rank_lookup[product] = rank
                rank += 1

        # Two Pair
        rank = LookupTable.MAX_RANGE_THREE_OF_A_KIND + 1
        gen = itertools.combinations(ranks, 2)
        for r1, r2 in gen:
            kickers = list(ranks)
            kickers.remove(r1)
            kickers.remove(r2)

            for k in kickers:
                product = (Card.PRIMES[r1]**2) * \
                    (Card.PRIMES[r2]**2) * Card.PRIMES[k]
                self.rank_lookup[product] = rank
                rank += 1

        # One Pair
        rank = LookupTable.MAX_RANGE_TWO_PAIR + 1
        for r in ranks:
            kickers = list(ranks)
            kickers.remove(r)
            gen = itertools.combinations(kickers, 3)

            for k1, k2, k3 in gen:
                product = (Card.PRIMES[r]**2) * Card.PRIMES[k1] * \
                    Card.PRIMES[k2] * Card.PRIMES[k3]
                self.rank_lookup[product] = rank
                rank += 1

    def save_table(self, table, filepath):
        with open(filepath, 'w') as f:
            for product, rank in table.items():
                f.write(str(product) + "," + str(rank) + "\n")

    def next_bit_permution(self, bits):
        """Suppose we have a pattern of N bits set to 1 in an integer and
        we want the next permutation of N 1 bits in a lexicographical sense.
        For example, if N is 3 and the bit pattern is 00010011, the next patterns
        would be 00010101, 00010110, 00011001, 00011010, 00011100, 00100011, and 
        so forth. The following is a fast way to compute the next permutation.

        Arguments:
            bits {integer} -- bits pattern
        """
        t = (bits | (bits - 1)) + 1
        next = t | ((((t & -t) // (bits & -bits)) >> 1) - 1)
        yield next

        while True:
            t = (next | (next - 1)) + 1
            next = t | ((((t & -t) // (next & -next)) >> 1) - 1)
            yield next
