from marshmallow import fields, ValidationError
from enum import Enum, IntEnum


class EnumField(fields.Field):
    def __init__(self, cls_type, use_name=False, as_string=False, *args, **kwargs):
        """Extend marshmallow to support Enum field type.

        Arguments:
            cls_type {enum.Enum or enum.IntEnum} -- the enum.Enum subclass
            use_name {bool} -- use enum's property name instead of value when 
            serialize (default: {False})
            as_string {bool} -- serialize value as string (default: {False})
        """
        super(EnumField, self).__init__(*args, **kwargs)
        if not issubclass(cls_type, (Enum, IntEnum)):
            raise ValidationError('Not Enum or IntEnum type')
        self._enum_type = cls_type
        self.use_name = use_name
        self.as_string = as_string

    def _serialize(self, value, attr, obj):
        if value is None:
            return
        elif self.use_name:
            return value.name.lower()
        elif self.as_string:
            return str(value.value)
        else:
            return value.value

    def _deserialize(self, value, attr, data):
        try:
            if self.use_name:
                return self._enum_type[value.upper()]
            elif issubclass(self._enum_type, IntEnum):
                return self._enum_type(int(value))
            elif issubclass(self._enum_type, Enum):
                return self._enum_type(value)
        except Exception:
            raise ValidationError('Does not fit to any variant!')
