from marshmallow import Schema, fields
from pyholdem.utils.marshmallow_ext import EnumField
import pyholdem.api.constants as const


class SchemaAction(Schema):
    player = fields.Function(lambda obj: obj.player.position.name.lower())
    name = EnumField(const.Constants.Action,
                     use_name=True, attribute='_option')
    amount = fields.Int(attribute='_amount')
    allin = fields.Bool(attribute='_allin')


class SchemaCard(Schema):
    value = fields.Function(lambda obj: str(
        obj), deserialize=lambda value: value)


class SchemaPlayer(Schema):
    name = fields.Str()
    stack = fields.Int()
    uuid = fields.Str()
    position = EnumField(const.Constants.Position, use_name=True)
    seat_num = fields.Int()
    paid_amount = fields.Int(attribute='_paid_amount_of_hand')
    balance = fields.Int(attribute='_balance')
    hole_card = fields.List(fields.Nested(SchemaCard))
    las_action = fields.Nested(
        SchemaAction, only=['name', 'amount'], attribute='_last_action')


class SchemaRecorder(Schema):
    hand_history = fields.Dict(keys=EnumField(const.Constants.Street, use_name=True), values=fields.List(
        fields.Nested(SchemaAction)), attribute='_hand_history')


class SchemaTable(Schema):
    table_id = fields.Str(attribute='_table_id')
    blind = fields.Int(attribute='_blind')
    max_seats = fields.Function(lambda obj: len(obj.seats))
    button = fields.Function(lambda obj: obj.button().seat_num)


class SchemaWinner(Schema):
    name = fields.Str()
    prize = fields.Int()


class SchemaMessage(Schema):
    code = EnumField(const.Constants.MsgType, use_name=True)
    data = fields.Dict()
