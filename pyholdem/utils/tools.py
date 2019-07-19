import os
import json
from collections import OrderedDict
from operator import itemgetter
from pyholdem.api.monte_carlo import Simulation
from pyholdem.api.range import Range
from pyholdem.core.card import Card


def create_preflop_equity_table():
    equity_dict = {}

    for i in range(len(Card.STR_RANKS)):
        rank_1 = Card.STR_RANKS[i]
        for j in range(i, len(Card.STR_RANKS)):
            rank_2 = Card.STR_RANKS[j]
            pair = [rank_1 + 'c', rank_2 + 'd']
            (equity, _) = Simulation.run_simulation(pair, [], iterations=15000)
            key = Range.get_cards_notation(pair[0], pair[1])
            equity_dict[key] = equity

            if rank_1 != rank_2:
                pair = [rank_1 + 'c', rank_2 + 'c']
                (equity, _) = Simulation.run_simulation(pair, [], iterations=15000)
                key = Range.get_cards_notation(pair[0], pair[1])
                equity_dict[key] = equity

    equity_dict = OrderedDict(sorted(equity_dict.items(), key=itemgetter(1)))
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_file = os.path.join(base_dir, 'data', 'preflop_equity.json')
    with open(json_file, 'w') as fp:
        json.dump(equity_dict, fp)
