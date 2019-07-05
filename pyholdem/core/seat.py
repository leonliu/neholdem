from enum import Enum
from pyholdem.core.constants import Constants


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

    def leave(self, player):
        if self._player != player:
            raise 'player not on this seat!'
        self._player = None

    def is_empty(self):
        return self._player == None

    def hand_reset(self):
        if self._player:
            self._player.hand_reset()

    def round_reset(self):
        if self._player:
            self._player.round_reset()
