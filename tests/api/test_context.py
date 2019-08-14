import unittest
from unittest.mock import Mock
import pyholdem.api.context as ctx
from pyholdem.api.constants import Constants
from pyholdem.api.context import Context

class TestContext(unittest.TestCase):
    def test_max_rank(self):
        ret = ctx.max_rank(['8s', 'Kd', '5c', 'Th'])
        self.assertEqual(ret, Constants.CardRank.KING)

        ret = ctx.max_rank(['Qc', '9h', 'Qh', '4c'])
        self.assertEqual(ret, Constants.CardRank.QUEEN)
        
    def test_eval_community_rank(self):
        context = Mock()
        context.community = ['8s', '8d', '8c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.TRIPLE)

        context.community = ['8s', '8d', '8c', '8h', 'Ks']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.FOUR)

        context.community = ['8s', '8d', 'Jc', 'Jh']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.OUTSIDE_STRAIGHT_N_PAIR)

        context.community = ['8s', '8d', '2c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.PAIR)

        context.community = ['8s', '8d', 'Tc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.OUTSIDE_STRAIGHT_N_PAIR)

        context.community = ['8s', '8d', '9c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.OUTSIDE_STRAIGHT_N_PAIR)

        context.community = ['4s', '4d', '8c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.INSIDE_STRAIGHT_N_PAIR)

        context.community = ['As', '2d', 'Qc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['6s', '7d', 'Jc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.OUTSIDE_STRAIGHT_DRAW)

        context.community = ['As', '2d', '3c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.STRAIGHT)

        context.community = ['2s', '4d', '5c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.STRAIGHT)

        context.community = ['2s', '4d', '6c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.STRAIGHT)

        context.community = ['9s', 'Td', 'Kc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.STRAIGHT)

        context.community = ['2s', '3d', '7c', 'Qh', 'Kd']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.HIGH_CARD)

        context.community = ['2s', '3d', '4c', '5h', '6d']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.STRAIGHT)

    def test_eval_community_suits(self):
        context = Mock()
        context.community = ['8s', '8d', '8c']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.RAINBOW)

        context.community = ['8s', '8d', '8c', '8h', 'Ks']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.RAINBOW)

        context.community = ['2s', '3s', '8c', '8h', 'Ks']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.TRIPLE_SUITED)

        context.community = ['8s', '2s', 'As', 'Ks', '5d']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.FOUR_SUITED)

        context.community = ['8s', '2s', 'As', 'Ks', '5s']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.FIVE_SUITED)

        context.community = ['8s', '2s', '9d']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.DRAW_FLUSH)

        context.community = ['8s', '2s', '9d', 'Kh']
        ret = ctx.evaluate_community_suits(context)
        self.assertEqual(ret, Constants.CommunitySuitPattern.DRAW_FLUSH)

    def test_evaluate_flush_draw(self):
        context = Mock()
        context.community = ['As', '9h', '8c']
        hero = {'hole_card': ['3s', 'Js']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.BACKDOOR_FLUSH_DRAW)

        context.community = ['As', '9s', '8c']
        hero = {'hole_card': ['3s', 'Jd']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['As', '9s', '8c']
        hero = {'hole_card': ['3c', 'Jc']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.BACKDOOR_FLUSH_DRAW)

        context.community = ['Ac', '9c', '8c']
        hero = {'hole_card': ['3d', 'Jh']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['As', '9s', '8c']
        hero = {'hole_card': ['3s', 'Js']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.FLUSH_DRAW)

        context.community = ['As', '9s', '8s']
        hero = {'hole_card': ['3d', 'Js']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['As', '9s', '8s', '2s']
        hero = {'hole_card': ['3c', 'Jd']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['As', '9s', '8s', '2h']
        hero = {'hole_card': ['3c', 'Js']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['As', '9s', '8s', '2s', 'Ts']
        hero = {'hole_card': ['3c', 'Jd']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

    def test_evaluate_straight_draw(self):
        context = Mock()
        context.community = ['As', '3h', '4c']
        hero = {'hole_card': ['2s', 'Js']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['As', 'Kh', '4c']
        hero = {'hole_card': ['Qd', 'Js']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '8h', '4c']
        hero = {'hole_card': ['7d', '6s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '9h', '4c']
        hero = {'hole_card': ['7d', '6s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '9h', '4c']
        hero = {'hole_card': ['8d', '6s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '9h', '7c']
        hero = {'hole_card': ['4d', '6s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '9h', '8c']
        hero = {'hole_card': ['2d', '4s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['Ts', '9h', '8c', 'Qd']
        hero = {'hole_card': ['2d', '4s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['Ts', '9h', '8c']
        hero = {'hole_card': ['Jh', '4s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.OUTSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '9h', '4c']
        hero = {'hole_card': ['Jh', '8s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.OUTSIDE_STRAIGHT_DRAW)

        context.community = ['Ts', '9h', '8c', 'Jd']
        hero = {'hole_card': ['Qh', '4s']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['Js', '9h', '3c', 'Ac']
        hero = {'hole_card': ['Qh', 'Td']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.INSIDE_STRAIGHT_DRAW)

        context.community = ['Js', '9h', 'Qc', 'Kc', 'Ts']
        hero = {'hole_card': ['Qh', 'Td']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['Th', 'Jc', 'Ks']
        hero = {'hole_card': ['8h', 'Qs']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.OUTSIDE_STRAIGHT_DRAW)


    def test_evaluate_completed_hand(self):
        context = Mock()
        context.community = ['2c', '2h', '4c']
        hero = {'hole_card': ['2s', '2d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.FOUR_OF_KIND)

        context.community = ['2c', '2h', '2s', '2d']
        hero = {'hole_card': ['As', '9c']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MISS)

        context.community = ['5c', '5h', 'Tc']
        hero = {'hole_card': ['2s', '5d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.TRIPLE)

        context.community = ['5c', '9h', 'Tc']
        hero = {'hole_card': ['5s', '5d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.SET)

        context.community = ['5c', '5h', 'Tc', '5d']
        hero = {'hole_card': ['As', 'Qs']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MISS)

        context.community = ['Ac', 'Ah', 'Qc', 'Qd', '2s']
        hero = {'hole_card': ['5s', '5d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MISS)

        context.community = ['Ac', 'Ah', 'Qc', '7s', '2s']
        hero = {'hole_card': ['Qs', '5d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MID_PAIR)

        context.community = ['5c', '5h', 'Qc', '7s', '2s']
        hero = {'hole_card': ['Qs', '4d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.HIGH_PAIR)

        context.community = ['Qs', '5d', 'Qc', '7s', '2s']
        hero = {'hole_card': ['Ac', 'Ah']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.SUPER_PAIR)

        context.community = ['Ac', 'Ah', '5c', '5d', '2s']
        hero = {'hole_card': ['Ts', 'Td']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MID_PAIR)

        context.community = ['Ac', 'Ah', '9c', '5d', '2s']
        hero = {'hole_card': ['Ts', '2d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.LOW_PAIR)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['Ts', 'Td']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.SUPER_PAIR)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['7s', '7d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MID_PAIR)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['3s', '3d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.LOW_PAIR)

        context.community = ['Tc', '8h', '5c']
        hero = {'hole_card': ['Ts', '4d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.HIGH_PAIR)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['Ts', '8d']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MID_PAIR)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['Ks', '5s']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.LOW_PAIR)

        context.community = ['9c', '9h', '5c']
        hero = {'hole_card': ['Ks', '4s']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MISS)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['Ks', 'Ts']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.TWO_HIGH)

        context.community = ['9c', '8h', '5c']
        hero = {'hole_card': ['Ks', '3s']}
        ret = ctx.evaluate_completed_hand(context, hero)
        self.assertEqual(ret, Constants.HandPattern.MISS)

    def test_get_cur_facing_bet(self):
        data = {
            'blind': 5,
            'street': 'PREFLOP',
            'whos_turn': 'BTN',
            'raise_amount': 0,
            'pot': 50,
            'players': [
                {'position': 'BTN', 'paid_amount': 0, 'stack': 200},
                {'position': 'SB', 'paid_amount': 20, 'stack': 180},
                {'position': 'BB', 'paid_amount': 20, 'stack': 180},
                {'position': 'UTG', 'paid_amount': 20, 'stack': 180}
            ],
            'community_cards': [],
            'action_history': {
                'PREFLOP': [
                    {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                    {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                    {'allin': False, 'player': 'UTG', 'name': 'CALL', 'amount': 20}
                ]
            }
        }
        context = Context(data)
        hero = {'position': 'BTN'}
        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_LIMP)

        context.action_history = {
            'PREFLOP': [
                {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 40}
            ]
        }

        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_OPEN)

        context.action_history = {
            'PREFLOP': [
                {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 40},
                {'allin': False, 'player': 'BTN', 'name': 'CALL', 'amount': 40}
            ]
        }
        context.whos_turn = 'SB'
        hero = {'position': 'SB'}
        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_OPEN)

        context.action_history = {
            'PREFLOP': [
                {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 40},
                {'allin': False, 'player': 'BTN', 'name': 'CALL', 'amount': 40},
                {'allin': False, 'player': 'SB', 'name': 'RAISE', 'amount': 60}
            ]
        }
        context.whos_turn = 'BB'
        hero = {'position': 'BB'}
        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_3_BET)

        context.action_history = {
            'PREFLOP': [
                {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 40},
                {'allin': False, 'player': 'BTN', 'name': 'CALL', 'amount': 40},
                {'allin': False, 'player': 'SB', 'name': 'RAISE', 'amount': 60},
                {'allin': False, 'player': 'BB', 'name': 'RAISE', 'amount': 80}
            ]
        }
        context.whos_turn = 'UTG'
        hero = {'position': 'UTG'}
        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_4_BET)

        context.action_history = {
            'PREFLOP': [
                {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 40},
                {'allin': False, 'player': 'BTN', 'name': 'CALL', 'amount': 40},
                {'allin': False, 'player': 'SB', 'name': 'RAISE', 'amount': 60},
                {'allin': False, 'player': 'BB', 'name': 'RAISE', 'amount': 80},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 100}
            ]
        }
        context.whos_turn = 'BTN'
        hero = {'position': 'BTN'}
        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_5_BET)

        context.action_history = {
            'PREFLOP': [
                {'allin': False, 'player': 'SB', 'name': 'BLIND', 'amount': 10},
                {'allin': False, 'player': 'BB', 'name': 'BLIND', 'amount': 20},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 40},
                {'allin': False, 'player': 'BTN', 'name': 'CALL', 'amount': 40},
                {'allin': False, 'player': 'SB', 'name': 'RAISE', 'amount': 60},
                {'allin': False, 'player': 'BB', 'name': 'RAISE', 'amount': 80},
                {'allin': False, 'player': 'UTG', 'name': 'RAISE', 'amount': 100},
                {'allin': False, 'player': 'BTN', 'name': 'FOLD', 'amount': 0}
            ]
        }
        context.whos_turn = 'SB'
        hero = {'position': 'SB'}
        ret = context.get_cur_facing_bet(hero)
        self.assertEqual(ret, Constants.FACING_5_BET)
