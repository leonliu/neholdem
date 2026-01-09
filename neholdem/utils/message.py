from neholdem.api.constants import Constants
import neholdem.utils.schemas as schemas


class Message(object):

    def __init__(self, code, data):
        self.code = code
        self.data = data

    def display(self):
        print(f'{self.code.name}')
        print(f'{self.data}')

    @classmethod
    def create_message(cls, code, *args, **kwargs):
        if code == Constants.MsgType.GAME_START:
            return cls._create_game_start(*args, **kwargs)
        elif code == Constants.MsgType.GAME_CLOSE:
            return cls._create_game_close(*args, **kwargs)
        elif code == Constants.MsgType.HAND_START:
            return cls._create_hand_start(*args, **kwargs)
        elif code == Constants.MsgType.HAND_FINISH:
            return cls._create_hand_finish(*args, **kwargs)
        elif code == Constants.MsgType.ROUND_START:
            return cls._create_round_start(*args, **kwargs)
        elif code == Constants.MsgType.NOTIFY_ACTION:
            return cls._create_notify_action(*args, **kwargs)
        elif code == Constants.MsgType.SHOW_DOWN:
            return cls._create_showdown(*args, **kwargs)
        elif code == Constants.MsgType.PLAYER_IN:
            return cls._create_player_in(*args, **kwargs)
        elif code == Constants.MsgType.DEAL_HOLECARD:
            return cls._create_deal_holecard(*args, **kwargs)
        elif code == Constants.MsgType.ERROR:
            return cls._create_error(*args, **kwargs)
        elif code == Constants.MsgType.PLAYER_OUT:
            return cls._create_player_out(*args, **kwargs)
        elif code == Constants.MsgType.ASK_ACTION:
            return cls._create_ask_action(*args, **kwargs)
        elif code == Constants.MsgType.DECLARE_ACTION:
            return cls._create_declare_action(*args, **kwargs)
        else:
            print(f'unknown message: {code}')

    @classmethod
    def _create_game_start(cls, small_blind, players):
        schema = schemas.SchemaPlayer(many=True, only=(
            'name', 'uuid', 'seat_num', 'stack'))
        data = {
            'blind': small_blind,
            'players': schema.dump(players)
        }
        return cls(Constants.MsgType.GAME_START, data)

    @classmethod
    def _create_game_close(cls, hands_played, players):
        schema = schemas.SchemaPlayer(many=True, only=(
            'name', 'seat_num', 'stack', 'balance'))
        data = {
            'hands_played': hands_played,
            'players': schema.dump(players)
        }
        return cls(Constants.MsgType.GAME_CLOSE, data)

    @classmethod
    def _create_hand_start(cls, table, hand, players):
        schema = schemas.SchemaPlayer(many=True, only=(
            'seat_num', 'name', 'stack', 'position'))
        schema_table = schemas.SchemaTable(exclude=('blind',))
        data = {
            'table': schema_table.dump(table),
            'hand': hand,
            'players': schema.dump(players)
        }
        return cls(Constants.MsgType.HAND_START, data)

    @classmethod
    def _create_hand_finish(cls, hand, winners):
        schema = schemas.SchemaWinner(many=True)
        data = {
            'hand': hand,
            'winners': schema.dump(winners)
        }
        return cls(Constants.MsgType.HAND_FINISH, data)

    @classmethod
    def _create_round_start(cls, name, community_cards):
        schema = schemas.SchemaCard(many=True)
        data = {
            'name': name,
            'community_cards': schema.dump(community_cards)
        }
        return cls(Constants.MsgType.ROUND_START, data)

    @classmethod
    def _create_notify_action(cls, player_name, action):
        schema = schemas.SchemaAction()
        data = {
            'player_name': player_name,
            'action': schema.dump(action)
        }
        return cls(Constants.MsgType.NOTIFY_ACTION, data)

    @classmethod
    def _create_showdown(cls, player_name, cards):
        schema = schemas.SchemaCard(many=True)
        data = {
            'player_name': player_name,
            'hole': schema.dump(cards[0]),
            'community': schema.dump(cards[1]),
            'hand': schema.dump(cards[2])
        }
        return cls(Constants.MsgType.SHOW_DOWN, data)

    @classmethod
    def _create_player_in(cls, table_id, player):
        schema = schemas.SchemaPlayer(only=('name', 'uuid', 'stack'))
        data = {
            'table_id': table_id,
            'player': schema.dump(player)
        }
        return cls(Constants.MsgType.PLAYER_IN, data)

    @classmethod
    def _create_deal_holecard(cls, name, cards):
        schema = schemas.SchemaCard(many=True)
        data = {
            'player_name': name,
            'cards': schema.dump(cards)
        }
        return cls(Constants.MsgType.DEAL_HOLECARD, data)

    @classmethod
    def _create_error(cls, uuid, err_code, err_msg):
        data = {
            'uuid': uuid,
            'error_code': err_code,
            'error_message': err_msg
        }
        return cls(Constants.MsgType.ERROR, data)

    @classmethod
    def _create_player_out(cls, table_id, player):
        schema = schemas.SchemaPlayer(
            only=('name', 'uuid', 'stack', 'balance'))
        data = {
            'table_id': table_id,
            'player': schema.dump(player)
        }
        return cls(Constants.MsgType.PLAYER_OUT, data)

    @classmethod
    def _create_ask_action(cls, table, street, player, action_options):
        schema_action = schemas.SchemaAction(
            many=True, only=('name', 'amount'))
        schema_me = schemas.SchemaPlayer(
            only=('stack', 'position', 'paid_amount', 'hole_card', 'las_action'))
        schema_others = schemas.SchemaPlayer(
            many=True, only=('stack', 'position', 'paid_amount', 'hole_card'))

        data = {
            'context': {
                'blind': table.blind,
                'street': street.name,
                'whos_turn': player.position.name,
                'players': schema_others.dump(table.players),
                'community_cards': schemas.SchemaCard(many=True).dump(table.community_cards),
                'raise_amount': table.curr_raise_amount(),
                'pot': table.curr_pot(),
                'action_history': table.recorder.serialize()
            },
            'hero': schema_me.dump(player),
            'options': schema_action.dump(action_options)
        }
        return cls(Constants.MsgType.ASK_ACTION, data)

    @classmethod
    def _create_declare_action(cls, uuid, action, amount):
        data = {
            'uuid': uuid,
            'action': action,
            'amount': amount
        }
        return cls(Constants.MsgType.DECLARE_ACTION, data)


class Dispatcher():
    def __init__(self):
        self._map = {}

    def subscribe(self, address, receiver):
        self._map[address] = receiver

    def dispatch(self, message, address=None, sync=False):
        if message.code.value < 200:
            # broadcasting
            for receiver in self._map.values():
                receiver.received_message(message)
        elif message.code.value < 400:
            if sync:
                return self._map[address].received_message(message)
            else:
                # TODO: implement async calls
                self._map[address].received_message(message)
        else:
            raise ValueError(f'unknown message: {message.code}')
