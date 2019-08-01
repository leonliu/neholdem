import os
import json
from collections import Counter
import itertools
from pyholdem.core.deck import Deck
from pyholdem.core.card import Card
from pyholdem.api.constants import Constants
from pyholdem.api.monte_carlo import Simulation
from pyholdem.api.range_maker import RangeMaker
from pyholdem.utils.evaluator import Evaluator


class HandAnalysor():

    # pre-loaded dictionary storing the preflop equities
    preflop_equity = {}

    @classmethod
    def string_of_hand(cls, hand):
        """Returns a string representation of the hand, the card values are
        seperated with comma in the string, e.g. 'As, Qd, 9h, 8h, 2c'.

        Arguments:
            hand {list} -- list of Card instances

        Returns:
            string -- a string composed by card values
        """
        result = str()
        first = True
        for card in hand:
            if first:
                result += str(card)
                first = False
            else:
                result += ", {}".format(str(card))
        return result

    @classmethod
    def get_preflop_equity(cls, hand):
        """Gets the preflop equity of the hand (hole cards)

        Arguments:
            hand {list} -- list of two hole card strings
        Returns:
            float  -- the equity of the hand
        """
        if not isinstance(hand, list):
            raise ValueError('list expected!')
        if not hand or len(hand) != 2:
            raise ValueError('list of two card strings expected!')
        if not cls.preflop_equity:
            base_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__)))
            json_file = os.path.join(base_dir, 'data', 'preflop_equity.json')
            with open(json_file, 'r') as fp:
                cls.preflop_equity = json.load(fp)

        key = RangeMaker.get_cards_notation(hand[0], hand[1])
        return cls.preflop_equity[key]

    @classmethod
    def calc_hand_rank(cls, hole, community):
        """Evaluates the best hand from the combinations of hole cards and community
        cards. The hand rank ranges from 1 to 7462, the lower the better.

        Arguments:
            hole {list} -- list of card strings
            community {list} -- list of card strings

        Returns:
            int -- best hand rank, ranges from 1 to 7462, the lower the better
        """
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('list of string expected!')

        pocket = [Card(string) for string in hole]
        board = [Card(string) for string in community]
        (rank, _) = Evaluator.evaluate(pocket, board, keep_hole=True)
        return rank

    @classmethod
    def calc_prwin(cls, hole, community, opp_amount=2, max_iter=10000):
        """Calculate the probability of wins for the given hand (hole cards + 
        community cards) using Monte Carlo simulation.

        Arguments:
            hole {list} -- list of hole card strings
            community {list} -- list of community card strings

        Keyword Arguments:
            opp_amount {int} -- number of opponents (default: {2})
            max_iter {int} -- maximum iterations for the simulation (default: {10000})

        Returns:
            float -- the probability of wins
        """
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('list of string expected!')
        (prwin, _) = Simulation.run_simulation(
            hole, community, num_opponents=opp_amount, iterations=max_iter)
        return prwin

    @classmethod
    def calc_versus_prwin(cls, hole, community):
        """Calculate the hand strength opposite to any single opponent. The hand
        strength is calcuated by counting the times our hand is ahead, plusing the
        times there is a tie, divided by total number of combinations.

        Arguments:
            hole {list} -- list of hero's hole card strings
            community {list} -- list of community card strings
        Returns:
            float -- probability of wins
        """
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        pocket = [Card(string) for string in hole]
        board = [Card(string) for string in community]
        ahead = tied = behind = 0
        my_rank, _ = Evaluator.evaluate(pocket, board)
        deck = Deck()
        for card in pocket + board:
            deck.remove(card)
        opp_pocket_collections = itertools.combinations(deck.cards, 2)
        for opp_pocket in opp_pocket_collections:
            opp_rank, _ = Evaluator.evaluate(list(opp_pocket), board)
            if my_rank < opp_rank:
                ahead += 1
            elif my_rank == opp_rank:
                tied += 1
            else:
                behind += 1

        return (ahead + tied/2) / (ahead + tied + behind)

    @classmethod
    def calc_hand_potential(cls, hole, community):
        """Gives the hand potential by evaluating how the hand can be developed
        when one more community card is dealt. Note that ONE opponent is assumed.

        Arguments:
            hole {list} -- list of card strings
            community {list} -- list of card strings

        Returns:
            tuple  -- a tuple of ahead probability and behind probability
        """
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        ahead = 0
        tied = 1
        behind = 2
        hp = [[0 for _ in range(behind + 1)] for _ in range(behind + 1)]
        hp_total = [0 for _ in range(behind + 1)]

        my_pair = [Card(string) for string in hole]
        board = [Card(string) for string in community]
        deck = Deck().cards
        for card in my_pair + board:
            deck.remove(card)

        my_orig_rank, _ = Evaluator.evaluate(my_pair, board)

        opp_pocket_collections = itertools.combinations(deck, 2)
        for opp_pair in opp_pocket_collections:
            deck_left = deck[::]
            for card in opp_pair:
                deck_left.remove(card)
            opp_orig_rank, _ = Evaluator.evaluate(list(opp_pair), board)
            index = -1
            if my_orig_rank < opp_orig_rank:
                index = ahead
            elif my_orig_rank == opp_orig_rank:
                index = tied
            else:
                index = behind

            for to_deal in deck_left:
                community = board + [to_deal]
                my_rank, _ = Evaluator.evaluate(my_pair, community)
                opp_rank, _ = Evaluator.evaluate(list(opp_pair), community)

                hp_total[index] += 1
                if my_rank < opp_rank:
                    hp[index][ahead] += 1
                elif my_rank == opp_rank:
                    hp[index][tied] += 1
                else:
                    hp[index][behind] += 1

        # p_potential: were behind but moved ahead.
        p_potential = (hp[behind][ahead] + hp[behind][tied]/2 +
                       hp[tied][ahead]/2) / (hp_total[behind] + hp_total[tied])

        # n_potential: were ahead but fell behind.
        n_potential = (hp[ahead][behind] + hp[tied][behind]/2 +
                       hp[ahead][tied]/2) / (hp_total[ahead] + hp_total[tied])

        return (p_potential, n_potential)

    @classmethod
    def get_rank_class(cls, rank):
        """Gets the class of the hand rank. There are nine class of hand ranks, varies
        from High Card to Straight Flush.

        Arguments:
            rank {int} -- the hand rank value

        Returns:
            Constants.RankOfHand -- the hand rank class
        """
        return Evaluator.get_hand_rank_class(rank)

    @classmethod
    def has_overcards(cls, hole, community):
        """Check if the pocket cards rank is greater than any card in community.
        """
        if not hole or not community:
            raise ValueError('Input is empty or None!')
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        pocket = [Card(string) for string in hole]
        board = [Card(string) for string in community]
        hand = sorted(pocket + board, key=lambda x: x.rank, reverse=True)
        return hand[0] in pocket and hand[1] in pocket

    @classmethod
    def has_hidden_set(cls, hole, community):
        """Check if this is a poket pair and community cards make it a three of a kind.
        """
        if not hole or not community:
            raise ValueError('Input is empty or None!')
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        pocket = [Card(string) for string in hole]
        board = [Card(string) for string in community]
        (rank, _) = Evaluator.evaluate(pocket, board, keep_hole=True)
        rank_class = Evaluator.get_hand_rank_class(rank)
        if rank_class == Constants.RankOfHand.THREE_OF_A_KIND:
            if pocket[0].rank == pocket[1].rank:
                return True
        return False

    @classmethod
    def is_inside_straight_draw(cls, hole, community):
        """Check if the hand is inside drawing a straight. It is a hand with four of
        the five cards needed for a straight, but missing one in the middle 

        For example: Hole cards are '9h', '7c', Community cards are: '5d', '6s', 'As',
        then we need any of '8s', '8h', '8c', '8d' to make a straight.

        Note that 'A-K-Q-J-x' and 'x-4-3-2-A' are also considered as inside straight
        draw.
        """
        if not hole or not community:
            raise ValueError('Input is empty or None!')
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        hand = [Card(string) for string in hole + community]
        ranks = sorted([x.rank for x in hand])
        if ranks[-1] == 12:  # we have Ace
            ranks.insert(0, -1)
        diffs = [x - ranks[i-1] for i, x in enumerate(ranks)][1:]
        for i, _ in enumerate(diffs, 2):
            if diffs[i-2:i+1] in [[2, 1, 1], [1, 2, 1], [1, 1, 2]]:
                return True
        if ranks[-1] == 12 and diffs[-3:] == [1, 1, 1]:
            return True
        if ranks[-1] == 12 and diffs[:3] == [1, 1, 1]:
            return True

        return False

    @classmethod
    def is_open_straight_draw(cls, hole, community):
        """Check if the hand is open drawing a straight. It is a hand with four of the
        five needed cards in sequence (and could be completed on either end) that may
        improve to a straight. 

        For example: Hole cards are '8h', '7c', Community cards are: '5d', '6s', 'As',
        then we need any of 9x or 4x to make a straight.
        """
        if not hole or not community:
            raise ValueError('Input is empty or None!')
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        hand = [Card(string) for string in hole + community]
        ranks = sorted([x.rank for x in hand])
        if ranks[-1] == 12:  # we have Ace
            ranks.insert(0, -1)
        diffs = [x - ranks[i-1] for i, x in enumerate(ranks)][1:]
        if ranks[-1] == 12 and diffs[-3:] == [1, 1, 1]:
            return False
        if ranks[-1] == 12 and diffs[:3] == [1, 1, 1]:
            return False
        for i, _ in enumerate(diffs, 2):
            if diffs[i-2:i+1] == [1, 1, 1]:
                return True
        return False

    @classmethod
    def is_flush_draw(cls, hole, community):
        """Checks if the hand is flush draw. It is a hand with four cards of the same
        suit that may improve to a flush.
        """
        if not hole or not community:
            raise ValueError('Input is empty or None!')
        if not isinstance(hole, list) or not isinstance(community, list):
            raise ValueError('List of string is expected!')

        hand = [Card(string) for string in hole + community]
        suits = [x.suit for x in hand]
        suit_counter = Counter(suits)
        return suit_counter.most_common(1)[0][1] == 4
