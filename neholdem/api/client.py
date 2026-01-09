from abc import ABC, abstractmethod
from neholdem.api.constants import Constants
from neholdem.api.context import Context


class Client(ABC):

    def __init__(self, name):
        self.name = name

    def received_message(self, msg):
        if msg.code == Constants.MsgType.GAME_START:
            self.game_start(msg.data['blind'], msg.data['players'])
        elif msg.code == Constants.MsgType.GAME_CLOSE:
            self.game_close(msg.data['hands_played'], msg.data['players'])
        elif msg.code == Constants.MsgType.HAND_START:
            self.hand_start(msg.data['table'],
                            msg.data['hand'], msg.data['players'])
        elif msg.code == Constants.MsgType.HAND_FINISH:
            self.hand_finish(msg.data['hand'], msg.data['winners'])
        elif msg.code == Constants.MsgType.ROUND_START:
            board = [x['value'] for x in msg.data['community_cards']]
            self.round_start(msg.data['name'], board)
        elif msg.code == Constants.MsgType.NOTIFY_ACTION:
            self.player_taken_action(
                msg.data['player_name'], msg.data['action'])
        elif msg.code == Constants.MsgType.SHOW_DOWN:
            hole = [x['value'] for x in msg.data['hole']]
            board = [x['value'] for x in msg.data['community']]
            hand = [x['value'] for x in msg.data['hand']]
            self.show_down(msg.data['player_name'], hole, board, hand)
        elif msg.code == Constants.MsgType.PLAYER_IN:
            self.player_registered(msg.data['table_id'], msg.data['player'])
        elif msg.code == Constants.MsgType.DEAL_HOLECARD:
            hole = [x['value'] for x in msg.data['cards']]
            self.hole_cards_dealed(msg.data['player_name'], hole)
        elif msg.code == Constants.MsgType.PLAYER_OUT:
            self.player_out(msg.data['table_id'], msg.data['player'])
        elif msg.code == Constants.MsgType.ASK_ACTION:
            ctx_data = msg.data['context']
            for player in ctx_data['players']:
                player['hole_card'] = [x['value'] for x in player['hole_card']]
            ctx_data['community_cards'] = [x['value']
                                           for x in ctx_data['community_cards']]

            ctx = Context(ctx_data)

            hero = msg.data['hero']
            hero['hole_card'] = [x['value'] for x in hero['hole_card']]
            return self.ask_action(ctx, hero, msg.data['options'])
        else:
            print(msg.code, msg.data)

    def game_start(self, blind, player_data):
        """The method is called when game starts.

        Arguments:
            blind {int} -- small blind amount
            player_data {list} -- list of player data, example as below:
            [{
                'uuid': ' 7eea12d3cc16484381a93e0109583992', 
                'stack': 200,
                'seat_num': 2,
                'name': 'sb'
                },
                ...
            ]
        """

    def game_close(self, hands_played, players):
        """The method is called when game closes.

        Arguments:
            hands_played {int} -- number of hands played
            players {list} -- list of player data, example as below:
            {
                'name': 'hero',
                'seat_num': 2,
                'stack': 4500,
                'balance': 20000
            }

        """

    def hand_start(self, table, hand, players):
        """The method is called when a hand starts.

        Arguments:
            table {dict}  -- the table data
            hand {int} -- the hand number
            players {list} -- list of player data, example as below:
            {
                'seat_num': 2,
                'name': 'hero',
                'stack': 2000,
                'position': 'btn
            }
        """

    def hand_finish(self, hand, winners):
        """The method is called when a hand finishes.

        Arguments:
            hand {int} -- the hand number
            winners {list} -- prize distributions, example as below:
            [
                {'name': 'fish', 'prize': 30},
                {'name': 'hero', 'prize': 20}
            ]
        """

    def round_start(self, street, community):
        """The method is called when a new betting round starts. It is suggested
        that the community cards information shall be stored for later usage.

        Arguments:
            street {str} -- name of street
            community {list} -- list of community card strings, e.g.
            ['3h', '5d', '4c']
        """

    def player_taken_action(self, name, action):
        """The method is called when a player has taken some action.

        Arguments:
            name {str} -- player's name
            action {dict} -- the action info, data format for example:
            {'amount': 10, 'name': 'call', 'allin': False}
        """

    def show_down(self, player, hole, board, hand):
        """The method is called when a player showdowns his hand.

        Arguments:
            player {str} -- player name
            hole {list} -- list of hole card strings
            board {list} -- list of board card strings
            hand {list} -- list of hand card strings
        """

    def player_registered(self, table, player):
        """The method is called when the player successfully joined the table.
        It is strongly suggested to store the table id and player uuid for later
        usage.

        Arguments:
            table {str} -- table id
            player {dict} -- player info, data format for example:
            {
                'name': 'sb',
                'uuid': '7eea12d3cc16484381a93e0109583992',
                'stack': 200
            }
        """

    def hole_cards_dealed(self, player, cards):
        """The method is called when the two hole cards are dealt to player. It
        is suggested to store the hole cards information for later usage.

        Arguments:
            player {str} -- player name
            cards {list} -- list of two hole card strings
        """

    def player_out(self, table, player):
        """The method is called when the player is removed out from the table.

        Arguments:
            table {str} -- table id
            player {dict} -- player info, data format for example:
            {
                'name': 'hero',
                'uuid': '7eea12d3cc16484381a93e0109583992',
                'stack': 5,
                'balance': -195
            }
        """

    @abstractmethod
    def ask_action(self, context, hero, options):
        """The method is called when the player is inquired to declare action.
        This method MUST be implemented as it is the place you have fun!

        Arguments:
            context -- the game states as context, includes other players open
            information, action history, table open information, etc.
            hero {dict} -- the player's states, data format as below:
            {
                'las_action': {'name': 'CALL', 'amount': 20},
                'position': 'UTG',
                'stack': 180,
                'hole_card': ['Ad', 'Kc'],
                'paid_amount': 20
            }
            options {list} -- list of options, data format as below:
            [
                {'amount': 0, 'name': 'FOLD'},
                {'amount': 10, 'name': 'CALL'},
                {'amount': 20, 'name': 'RAISE'}
            ]
        """
        raise NotImplementedError('ask_action')
