import unittest
from unittest.mock import Mock
from neholdem.core.recorder import Recorder
from neholdem.api.constants import Constants
from neholdem.core.player import Player


class TestRecorder(unittest.TestCase):
    def setUp(self):
        self.recorder = Recorder()

    def test_add_record(self):
        self.recorder.add_action_record(Mock(), Constants.Street.PREFLOP)
        self.recorder.add_action_record(Mock(), Constants.Street.PREFLOP)
        self.assertEqual(
            len(self.recorder.hand_history[Constants.Street.PREFLOP]), 2)

    def test_get_player_history(self):
        player1 = Player(200, 'sb')
        player2 = Player(200, 'bb')
        player3 = Player(200, 'btn')

        action1 = player1.take_action(Constants.Action.BLIND, 10)
        self.recorder.add_action_record(action1, Constants.Street.PREFLOP)

        action2 = player2.take_action(Constants.Action.BLIND, 20)
        self.recorder.add_action_record(action2, Constants.Street.PREFLOP)

        action3 = player3.take_action(Constants.Action.CALL, 20)
        self.recorder.add_action_record(action3, Constants.Street.PREFLOP)

        action4 = player1.take_action(Constants.Action.CALL, 20)
        self.recorder.add_action_record(action4, Constants.Street.PREFLOP)

        action5 = player2.take_action(Constants.Action.CHECK)
        self.recorder.add_action_record(action5, Constants.Street.PREFLOP)

        action6 = player1.take_action(Constants.Action.BET, 20)
        self.recorder.add_action_record(action6, Constants.Street.FLOP)

        action7 = player2.take_action(Constants.Action.FOLD)
        self.recorder.add_action_record(action7, Constants.Street.FLOP)

        action8 = player3.take_action(Constants.Action.CALL)
        self.recorder.add_action_record(action8, Constants.Street.FLOP)

        record = self.recorder.get_player_action_history(player1.uuid)
        self.assertEqual(len(record), 2)
        self.assertEqual(len(record['preflop']), 2)
        self.assertEqual(len(record['flop']), 1)

        record = self.recorder.serialize()
        print(record)
