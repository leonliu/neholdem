import unittest
from unittest.mock import Mock
from pyholdem.core.dealer import Dealer
from pyholdem.core.player import Player
from pyholdem.core.table import Table
from pyholdem.core.action import Action
from pyholdem.api.constants import Constants
from pyholdem.core.card import Card
from pyholdem.utils.message import Dispatcher


class TestDealer(unittest.TestCase):
    def setUp(self):
        config = Mock()
        config.num_hands = 100
        config.blind = 5
        config.stack = 1000
        config.num_of_seats = 6
        config.deal_big_cards = False
        config.deal_fixed_cards = None

        dispatcher = Mock(spec=Dispatcher)
        self.table = Table(config, dispatcher)
        self.btn = Player(200, 'btn')
        self.table.seat_player(self.btn, Mock())
        self.sb = Player(200, 'sb')
        self.table.seat_player(self.sb, Mock())
        self.bb = Player(200, 'bb')
        self.table.seat_player(self.bb, Mock())
        self.utg = Player(200, 'utg')
        self.table.seat_player(self.utg, Mock())

        self.table.shift_button(move=False)

        self.dealer = self.table.dealer

    def test_messages(self):
        self.table._dispatcher = Mock(spec=Dispatcher)

        def check_player_in(msg, _):
            self.assertEqual(msg.code, Constants.MsgType.PLAYER_IN)

        self.table.dispatcher.dispatch.side_effect = check_player_in
        self.dealer._send_player_in(self.sb)
        self.dealer._send_player_in(self.bb)
        self.dealer._send_player_in(self.utg)
        self.dealer._send_player_in(self.btn)

        def check_game_start(msg):
            self.assertEqual(msg.code, Constants.MsgType.GAME_START)

        self.table.dispatcher.dispatch.side_effect = check_game_start
        self.dealer._send_game_start([self.sb, self.bb, self.utg, self.btn])

        def check_hand_start(msg):
            # msg.display()
            self.assertEqual(msg.code, Constants.MsgType.HAND_START)

        self.table.dispatcher.dispatch.side_effect = check_hand_start
        self.dealer._send_hand_start(101, [self.sb, self.bb, self.utg, self.btn])

        def check_deal_hole_card(msg, _):
            # msg.display()
            self.assertEqual(msg.code, Constants.MsgType.DEAL_HOLECARD)

        self.table.dispatcher.dispatch.side_effect = check_deal_hole_card
        self.dealer._send_hole_card_dealed(self.sb, [Card('5s'), Card('6s')])

        self.utg.add_hole_card([Card('Ad'), Card('Kc')])

        def check_round_start(msg):
            # msg.display()
            self.assertEqual(msg.code, Constants.MsgType.ROUND_START)

        self.table.dispatcher.dispatch.side_effect = check_round_start
        self.dealer._send_round_start(Constants.Street.PREFLOP, [])

        action = self.sb.take_action(Constants.Action.BLIND, 10)
        self.table.recorder.add_action_record(action, Constants.Street.PREFLOP)
        action = self.bb.take_action(Constants.Action.BLIND, 20)
        self.table.recorder.add_action_record(action, Constants.Street.PREFLOP)
        action = self.utg.take_action(Constants.Action.CALL, 20)
        self.table.recorder.add_action_record(action, Constants.Street.PREFLOP)
        action = self.btn.take_action(Constants.Action.FOLD)
        self.table.recorder.add_action_record(action, Constants.Street.PREFLOP)
        action = self.sb.take_action(Constants.Action.CALL, 20)
        self.table.recorder.add_action_record(action, Constants.Street.PREFLOP)
        action = self.bb.take_action(Constants.Action.CHECK)
        self.table.recorder.add_action_record(action, Constants.Street.PREFLOP)

        self.dealer._send_round_start(Constants.Street.FLOP, [
                                      Card('5d'), Card('Tc'), Card('Kh')])

        self.table.add_community_card([Card('5d'), Card('Tc'), Card('Kh')])
        self.table.curr_bet_amount = Mock(return_value=20)
        self.table.curr_raise_amount = Mock(return_value=20)
        self.table.curr_pot = Mock(return_value=60)

        def check_ask_action(msg, player_id, sync=True):
            msg.display()
            self.assertEqual(msg.code, Constants.MsgType.ASK_ACTION)

        self.table.dispatcher.dispatch.side_effect = check_ask_action
        options = [
            Action(self.utg, Constants.Action.FOLD),
            Action(self.utg, Constants.Action.CALL, 10),
            Action(self.utg, Constants.Action.RAISE, 20)
        ]
        action = self.utg.take_action(Constants.Action.CALL, 20)
        self.table.recorder.add_action_record(action, Constants.Street.FLOP)
        self.dealer._send_action_request(self.table, Constants.Street.FLOP, self.utg, options)

        def check_notify_action(msg):
            msg.display()
            self.assertEqual(msg.code, Constants.MsgType.NOTIFY_ACTION)

        self.table.dispatcher.dispatch.side_effect = check_notify_action
        self.dealer._send_notify_action(
            self.utg, Action(self.utg, Constants.Action.CALL, 10))

        def check_show_down(msg):
            msg.display()
            self.assertEqual(msg.code, Constants.MsgType.SHOW_DOWN)

        self.sb.add_hole_card([Card('5s'), Card('6s')])
        self.table.add_community_card([Card('5d'), Card('Tc'), Card('Kh')])
        self.table.add_community_card([Card('5c')])
        self.table.add_community_card([Card('8s')])
        self.table.dispatcher.dispatch.side_effect = check_show_down
        hand = [Card('Tc'), Card('Kh'), Card('5s'), Card('5d'), Card('5c')]
        self.dealer._send_showdown(self.sb, hand)

        def check_hand_finish(msg):
            # msg.display()
            self.assertEqual(msg.code, Constants.MsgType.HAND_FINISH)

        self.table.dispatcher.dispatch.side_effect = check_hand_finish
        winners = [
            {
                'name': 'sb',
                'prize': 30
            },
            {
                'name': 'btn',
                'prize': 20
            }
        ]
        self.dealer._send_hand_finish(101, winners)

        def check_player_out(msg, _):
            msg.display()
            self.assertEqual(msg.code, Constants.MsgType.PLAYER_OUT)

        self.table.dispatcher.dispatch.side_effect = check_player_out
        self.dealer._send_player_out(self.bb)

        def check_error_notify(msg, _):
            # msg.display()
            self.assertEqual(msg.code, Constants.MsgType.ERROR)

        self.table.dispatcher.dispatch.side_effect = check_error_notify
        self.dealer._send_error_notification(self.btn, 502, 'invalid bet')

        def check_game_end(msg):
            # msg.display()
            self.assertEqual(msg.code, Constants.MsgType.GAME_CLOSE)

        self.table.dispatcher.dispatch.side_effect = check_game_end
        self.dealer._send_game_end(999, [self.sb, self.utg, self.btn])

    def test_hand(self):
        def mock_action_resp(msg, player_id=0, sync=True):
            msg.display()

            if msg.code != Constants.MsgType.ASK_ACTION:
                return

            if self.dealer.round.street == Constants.Street.PREFLOP:
                if player_id == self.utg.uuid:
                    return {
                        'action': 'call',
                        'amount': 10
                    }
                if player_id == self.btn.uuid:
                    return {
                        'action': 'call',
                        'amount': 10
                    }
                if player_id == self.sb.uuid:
                    return {
                        'action': 'fold',
                        'amount': 0
                    }
                if player_id == self.bb.uuid:
                    return {
                        'action': 'check',
                        'amount': 0
                    }
            elif self.dealer.round.street == Constants.Street.FLOP:
                if player_id == self.bb.uuid:
                    return {
                        'action': 'bet',
                        'amount': 20
                    }
                if player_id == self.utg.uuid:
                    return {
                        'action': 'call',
                        'amount': 20
                    }
                if player_id == self.btn.uuid:
                    return {
                        'action': 'fold',
                        'amount': 0
                    }
            elif self.dealer.round.street == Constants.Street.TURN:
                if player_id == self.bb.uuid:
                    return {
                        'action': 'check',
                        'amount': 0
                    }
                if player_id == self.utg.uuid:
                    return {
                        'action': 'check',
                        'amount': 0
                    }
            elif self.dealer.round.street == Constants.Street.RIVER:
                if player_id == self.bb.uuid:
                    return {
                        'action': 'check',
                        'amount': 0
                    }
                if player_id == self.utg.uuid:
                    return {
                        'action': 'check',
                        'amount': 0
                    }

        self.table.dispatcher.dispatch = Mock(spec=Dispatcher)
        self.table.dispatcher.dispatch.side_effect = mock_action_resp
        self.dealer.start_new_hand(101)
