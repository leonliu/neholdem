import json
import os


class Config():

    def __init__(self):
        """Game configuration. The configurations are stored in json file.
        The 'use_cards' entry should have below format:
            "use_cards": {
                "hole": [
                    {"btn": ["As", "Kd"]},
                    {"bb": ["Ts", "Th"]}
                ],
                "community": ["Qd", "9c", "4h"]
            }

        The "deal_big_cards" and "deal_fixed_cards" are mutual exclusive. Only
        one of these two entries should be used at a time.
        """
        self.num_hands = 100
        self.blind = 5
        self.stack = 1000
        self.num_of_seats = 6
        self.deal_big_cards = False
        self.deal_fixed_cards = None
        self._load()

    def _load(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        json_file = os.path.join(base_dir, 'data', 'config.json')
        with open(json_file, 'r') as json_fp:
            config = json.load(json_fp)
            self.num_hands = 100
            self.blind = 5
            self.stack = 1000
            self.num_of_seats = 6
            self.deal_big_cards = config['deal_big_cards']
            self.deal_fixed_cards = config['use_cards']
