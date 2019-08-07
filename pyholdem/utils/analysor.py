import itertools
import os
import json
from pyholdem.core.deck import Deck
from pyholdem.core.card import Card
from pyholdem.utils.monte_carlo import Simulation
from pyholdem.utils.evaluator import Evaluator


class Analysor():

    # pre-loaded dictionary storing the preflop equities
    preflop_equity = {}

    @classmethod
    def get_preflop_equity(cls, hole):
        """Gets the preflop equity of the hand (hole cards)

        Arguments:
            hole {list} -- list of two hole card strings
        Returns:
            float  -- the equity of the hand
        """
        if not isinstance(hole, list):
            raise ValueError('list expected!')
        if not hole or len(hole) != 2:
            raise ValueError('list of two card strings expected!')
        if not cls.preflop_equity:
            base_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__)))
            json_file = os.path.join(base_dir, 'data', 'preflop_equity.json')
            with open(json_file, 'r') as fp:
                cls.preflop_equity = json.load(fp)

        key = Card.get_cards_notation(hole[0], hole[1])
        return cls.preflop_equity[key]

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
