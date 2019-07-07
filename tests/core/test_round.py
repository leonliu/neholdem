import unittest
from unittest.mock import Mock
from pyholdem.core.round import Round
from pyholdem.core.action import Action
from pyholdem.core.constants import Constants
from pyholdem.core.player import Player


class TestRound(unittest.TestCase):

    def test_declare_action_case1(self):
        rnd = Round(Constants.Street.PREFLOP, 5, Mock(), Mock())
        sb = Player(200, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BLIND, 5)
        self.assertEqual(rnd.max_bet_amount, 5)
        self.assertEqual(rnd.max_raised_amount, 0)
        self.assertEqual(rnd.min_raise_required, 10)

        bb = Player(200, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.BLIND, 10)
        self.assertEqual(rnd.max_bet_amount, 10)
        self.assertEqual(rnd.max_raised_amount, 0)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 30)
        self.assertEqual(rnd.max_bet_amount, 30)
        self.assertEqual(rnd.max_raised_amount, 20)

    def test_declare_action_case2(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(60, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 60)
        self.assertEqual(rnd.max_bet_amount, 60)
        self.assertEqual(rnd.max_raised_amount, 0)
        self.assertEqual(rnd.min_raise_required, 100)

        bb = Player(140, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 140)
        self.assertEqual(rnd.max_bet_amount, 140)
        self.assertEqual(rnd.max_raised_amount, 0)

        utg = Player(180, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 180)
        self.assertEqual(rnd.max_bet_amount, 180)
        self.assertEqual(rnd.max_raised_amount, 120)

        btn = Player(200, 'btn')
        btn.position = Constants.Position.BTN
        rnd.player_declared_action(btn, Constants.Action.RAISE, 200)
        self.assertEqual(rnd.max_bet_amount, 200)
        self.assertEqual(rnd.max_raised_amount, 140)

    def test_declare_action_case3(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(320, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 100)
        self.assertEqual(rnd.max_bet_amount, 100)
        self.assertEqual(rnd.max_raised_amount, 0)

        bb = Player(180, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 180)
        self.assertEqual(rnd.max_bet_amount, 180)
        self.assertEqual(rnd.max_raised_amount, 0)

        utg = Player(500, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 280)
        self.assertEqual(rnd.max_bet_amount, 280)
        self.assertEqual(rnd.max_raised_amount, 100)

        rnd.player_declared_action(sb, Constants.Action.RAISE, 320)
        self.assertEqual(rnd.max_bet_amount, 320)
        self.assertEqual(rnd.max_raised_amount, 100)

    def test_declare_action_case4(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(300, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 100)
        self.assertEqual(rnd.max_bet_amount, 100)
        self.assertEqual(rnd.max_raised_amount, 0)

        bb = Player(280, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 200)
        self.assertEqual(rnd.max_bet_amount, 200)
        self.assertEqual(rnd.max_raised_amount, 100)

        utg = Player(270, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 270)
        self.assertEqual(rnd.max_bet_amount, 270)
        self.assertEqual(rnd.max_raised_amount, 100)

        btn = Player(350, 'btn')
        btn.position = Constants.Position.BTN
        rnd.player_declared_action(btn, Constants.Action.RAISE, 350)
        self.assertEqual(rnd.max_bet_amount, 350)
        self.assertEqual(rnd.max_raised_amount, 150)

    def test_can_player_fold(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(100, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 100)
        self.assertFalse(rnd._can_player_fold(sb))

        bb = Player(180, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.FOLD, 0)
        self.assertFalse(rnd._can_player_fold(bb))

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.CALL, 100)
        self.assertTrue(rnd._can_player_fold(utg))

    def test_can_player_bet(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(100, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.CHECK, 0)
        self.assertFalse(rnd._can_player_open_bet(sb)[0])

        bb = Player(180, 'bb')
        bb.position = Constants.Position.BB
        ret = rnd._can_player_open_bet(bb)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 100)
        rnd.player_declared_action(bb, Constants.Action.BET, 100)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        self.assertFalse(rnd._can_player_open_bet(utg)[0])

    def test_can_player_raise_case1(self):
        rnd = Round(Constants.Street.PREFLOP, 5, Mock(), Mock())
        sb = Player(200, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BLIND, 5)

        bb = Player(200, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.BLIND, 10)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 20)

        ret = rnd._can_player_raise(sb)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 25)

    def test_can_player_raise_case2(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(60, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 60)

        bb = Player(140, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 140)

        utg = Player(300, 'utg')
        utg.position = Constants.Position.UTG
        ret = rnd._can_player_raise(utg)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 240)

    def test_can_player_raise_case3(self):
        rnd = Round(Constants.Street.PREFLOP, 50, Mock(), Mock())
        sb = Player(200, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 50)

        bb = Player(80, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 80)

        utg = Player(300, 'utg')
        utg.position = Constants.Position.UTG
        ret = rnd._can_player_raise(utg)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 180)

    def test_can_player_raise_case4(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(200, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 150)

        bb = Player(180, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 180)

        utg = Player(400, 'utg')
        utg.position = Constants.Position.UTG
        ret = rnd._can_player_raise(utg)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 330)

    def test_can_player_raise_case5(self):
        rnd = Round(Constants.Street.PREFLOP, 50, Mock(), Mock())
        sb = Player(200, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 50)

        bb = Player(80, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 80)

        utg = Player(180, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 180)

    def test_can_player_raise_case6(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(240, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 100)

        bb = Player(200, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 200)

        utg = Player(260, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 260)

        self.assertFalse(rnd._can_player_raise(sb)[0])

        rnd.player_declared_action(sb, Constants.Action.FOLD, 0)

        self.assertFalse(rnd._can_player_raise(bb)[0])

    def test_can_player_raise_case7(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(240, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 100)

        bb = Player(500, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.RAISE, 200)

        utg = Player(500, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.RAISE, 350)

        self.assertFalse(rnd._can_player_raise(sb)[0])

        rnd.player_declared_action(sb, Constants.Action.FOLD, 0)

        ret = rnd._can_player_raise(bb)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 300)

    def test_can_player_raise_case8(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(300, 'sb')
        sb.position = Constants.Position.SB
        self.assertFalse(rnd._can_player_raise(sb)[0])
        rnd.player_declared_action(sb, Constants.Action.CHECK, 0)

        bb = Player(280, 'bb')
        bb.position = Constants.Position.BB
        self.assertFalse(rnd._can_player_raise(bb)[0])
        rnd.player_declared_action(bb, Constants.Action.BET, 200)

        utg = Player(270, 'utg')
        utg.position = Constants.Position.UTG
        self.assertTrue(rnd._can_player_raise(utg)[0])
        rnd.player_declared_action(utg, Constants.Action.CALL, 200)

        btn = Player(400, 'btn')
        btn.position = Constants.Position.BTN
        ret = rnd._can_player_raise(btn)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 400)
        rnd.player_declared_action(btn, Constants.Action.RAISE, 400)

        self.assertFalse(rnd._can_player_raise(btn)[0])

    def test_can_player_call_case1(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(300, 'sb')
        sb.position = Constants.Position.SB
        self.assertFalse(rnd._can_player_call(sb)[0])
        rnd.player_declared_action(sb, Constants.Action.CHECK, 0)

        bb = Player(80, 'bb')
        bb.position = Constants.Position.BB
        self.assertFalse(rnd._can_player_call(bb)[0])
        rnd.player_declared_action(bb, Constants.Action.BET, 80)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        ret = rnd._can_player_call(utg)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 80)
        rnd.player_declared_action(utg, Constants.Action.RAISE, 180)

        self.assertTrue(rnd._can_player_call(sb)[0])
        rnd.player_declared_action(sb, Constants.Action.FOLD, 0)
        self.assertFalse(rnd._can_player_call(sb)[0])

        self.assertFalse(rnd._can_player_call(bb)[0])
        self.assertFalse(rnd._can_player_call(utg)[0])

    def test_can_player_call_case2(self):
        rnd = Round(Constants.Street.PREFLOP, 50, Mock(), Mock())
        sb = Player(80, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BET, 80)

        bb = Player(200, 'bb')
        bb.position = Constants.Position.BB
        ret = rnd._can_player_call(bb)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 100)
        rnd.player_declared_action(bb, Constants.Action.CALL, 100)

        utg = Player(70, 'utg')
        utg.position = Constants.Position.UTG
        ret = rnd._can_player_call(utg)
        self.assertTrue(ret[0])
        self.assertEqual(ret[1], 70)

    def test_can_player_check(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(100, 'sb')
        sb.position = Constants.Position.SB
        self.assertTrue(rnd._can_player_check(sb))
        rnd.player_declared_action(sb, Constants.Action.CHECK, 0)

        bb = Player(180, 'bb')
        bb.position = Constants.Position.BB
        rnd.player_declared_action(bb, Constants.Action.BET, 100)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        self.assertFalse(rnd._can_player_check(utg))

    def test_options_for_player_case1(self):
        rnd = Round(Constants.Street.FLOP, 50, Mock(), Mock())
        sb = Player(300, 'sb')
        sb.position = Constants.Position.SB
        options = rnd.options_for_player(sb)
        self.assertEqual(len(options), 3)  # fold, bet, check
        self.assertEqual(options[0].option, Constants.Action.FOLD)
        self.assertEqual(options[1].option, Constants.Action.BET)
        self.assertEqual(options[1].amount, 100)
        self.assertEqual(options[2].option, Constants.Action.CHECK)
        rnd.player_declared_action(sb, Constants.Action.CHECK, 0)

        bb = Player(280, 'bb')
        bb.position = Constants.Position.BB
        options = rnd.options_for_player(bb)
        self.assertEqual(len(options), 3)  # fold, bet, check
        rnd.player_declared_action(bb, Constants.Action.BET, 200)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        options = rnd.options_for_player(utg)
        self.assertEqual(len(options), 2)  # fold, call
        self.assertEqual(options[0].option, Constants.Action.FOLD)
        self.assertEqual(options[1].option, Constants.Action.CALL)
        self.assertEqual(options[1].amount, 200)
        rnd.player_declared_action(utg, Constants.Action.CALL, 200)

        btn = Player(400, 'btn')
        btn.position = Constants.Position.BTN
        options = rnd.options_for_player(btn)
        self.assertEqual(len(options), 3)  # fold, call, raise
        self.assertEqual(options[0].option, Constants.Action.FOLD)
        self.assertEqual(options[1].option, Constants.Action.CALL)
        self.assertEqual(options[1].amount, 200)
        self.assertEqual(options[2].option, Constants.Action.RAISE)
        self.assertEqual(options[2].amount, 400)
        rnd.player_declared_action(btn, Constants.Action.RAISE, 400)

        options = rnd.options_for_player(sb)
        self.assertEqual(options[0].option, Constants.Action.FOLD)
        self.assertEqual(options[1].option, Constants.Action.CALL)
        self.assertEqual(options[1].amount, 300)
        self.assertEqual(len(options), 2)  # fold, call

        options = rnd.options_for_player(bb)
        self.assertEqual(options[0].option, Constants.Action.FOLD)
        self.assertEqual(options[1].option, Constants.Action.CALL)
        self.assertEqual(options[1].amount, 80)
        self.assertEqual(len(options), 2)  # fold, call

        options = rnd.options_for_player(utg)
        self.assertEqual(len(options), 0)  # all-in

        options = rnd.options_for_player(btn)
        self.assertEqual(len(options), 0)

    def test_options_for_player_case2(self):
        rnd = Round(Constants.Street.PREFLOP, 50, Mock(), Mock())
        sb = Player(300, 'sb')
        sb.position = Constants.Position.SB
        rnd.player_declared_action(sb, Constants.Action.BLIND, 50)

        bb = Player(280, 'bb')
        bb.position = Constants.Position.BB
        options = rnd.options_for_player(bb)
        rnd.player_declared_action(bb, Constants.Action.BLIND, 100)

        utg = Player(200, 'utg')
        utg.position = Constants.Position.UTG
        rnd.player_declared_action(utg, Constants.Action.CALL, 100)

        btn = Player(400, 'btn')
        btn.position = Constants.Position.BTN
        rnd.player_declared_action(btn, Constants.Action.CALL, 100)

        rnd.player_declared_action(sb, Constants.Action.FOLD, 0)

        options = rnd.options_for_player(bb)
        self.assertEqual(len(options), 1)  # check
        self.assertEqual(options[0].option, Constants.Action.CHECK)
