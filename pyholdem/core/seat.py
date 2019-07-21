from enum import Enum
from pyholdem.api.constants import Constants


class Seat(object):

    def __init__(self, number):
        self._number = number
        self._player = None

    @property
    def number(self):
        return self._number

    @property
    def player(self):
        return self._player

    def sitdown(self, player):
        if self._player:
            raise 'Seat is occupied!'
        self._player = player
        self._player.seat_num = self._number

    def leave(self, player):
        if self._player != player:
            raise 'player not on this seat!'
        self._player = None
        player.seat_num = -1

    def is_empty(self):
        return self._player is None

    def hand_reset(self):
        if self._player:
            self._player.hand_reset()

    def round_reset(self):
        if self._player:
            self._player.round_reset()
