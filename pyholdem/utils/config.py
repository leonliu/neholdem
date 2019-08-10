import json
import os

class Config():

    def __init__(self):
        self.deal_big_cards = False
        self.use_tui = False
        self._load()

    def _load(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        json_file = os.path.join(base_dir, 'data', 'config.json')
        with open(json_file, 'r') as json_fp:
            config = json.load(json_fp)
            self.deal_big_cards = config['deal_big_cards']
            self.use_tui = config['use_tui']
