import unittest
from unittest.mock import Mock
from pyholdem.core.recorder import Recorder
from pyholdem.core.constants import Constants


class TestRecorder(unittest.TestCase):
    def setUp(self):
        self.recorder = Recorder()

    def test_add_record(self):
        self.recorder.add_action_record(Mock(), Constants.Street.PREFLOP)
        self.recorder.add_action_record(Mock(), Constants.Street.PREFLOP)
        self.assertEqual(len(self.recorder.hand_history[Constants.Street.PREFLOP]), 2)

    def test_get_player_history(self):
        action1 = Mock()
        action1.player = Mock()
        action1.player.player_id = 1
        action1.amount = 10
        action1.name = Mock(return_value='bet')
        self.recorder.add_action_record(action1, Constants.Street.PREFLOP)

        action2 = Mock()
        action2.player = Mock()
        action2.player.player_id = 2
        action2.amount = 10
        action2.name = Mock(return_value='call')
        self.recorder.add_action_record(action2, Constants.Street.PREFLOP)

        action3 = Mock()
        action3.player = Mock()
        action3.player.player_id = 3
        action3.amount = 10
        action3.name = Mock(return_value='call')
        self.recorder.add_action_record(action3, Constants.Street.PREFLOP)

        action4 = Mock()
        action4.player = Mock()
        action4.player.player_id = 1
        action4.amount = 10
        action4.name = Mock(return_value='bet')
        self.recorder.add_action_record(action4, Constants.Street.FLOP)

        action5 = Mock()
        action5.player = Mock()
        action5.player.player_id = 2
        action5.amount = 0
        action5.name = Mock(return_value='fold')
        self.recorder.add_action_record(action5, Constants.Street.FLOP)

        record = self.recorder.get_player_action_history(1)
        self.assertEqual(len(record), 2)


if __name__ == '__main__':
    unittest.main()
