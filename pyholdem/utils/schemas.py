from marshmallow import Schema, fields
from pyholdem.utils.marshmallow_ext import EnumField
import pyholdem.api.constants as const


class SchemaPlayer(Schema):
    seat_num = fields.Int()
    uuid = fields.Str()
    name = fields.Str()
    stack = fields.Int()
    position = EnumField(const.Constants.Position, use_name=True)


class SchemaAction(Schema):
    name = EnumField(const.Constants.Action,
                     use_name=True, attribute='_option')
    amount = fields.Int(attribute='_amount')


class SchemaCard(Schema):
    value = fields.Function(lambda obj: str(obj), deserialize=lambda value: value)


class SchemaHand(Schema):
    cards = fields.List(fields.Str())
    rank = fields.Int()


class SchemaWinner(Schema):
    name = fields.Str()
    prize = fields.Int()


class SchemaPot(Schema):
    pass


class SchemaMessage(Schema):
    code = EnumField(const.Constants.MsgType, use_name=True)
    data = fields.Dict()
