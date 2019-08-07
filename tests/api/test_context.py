import unittest
from unittest.mock import Mock
import pyholdem.api.context as ctx
from pyholdem.api.constants import Constants

class TestContext(unittest.TestCase):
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
        self.assertEqual(ret, Constants.CommunityRankPattern.DRAW_STRAIGHT_N_PAIR)

        context.community = ['8s', '8d', '2c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.PAIR)

        context.community = ['8s', '8d', 'Tc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.DRAW_STRAIGHT_N_PAIR)

        context.community = ['8s', '8d', '9c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.DRAW_STRAIGHT_N_PAIR)

        context.community = ['4s', '4d', '7c']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.DRAW_STRAIGHT_N_PAIR)

        context.community = ['6s', '8d', 'Jc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.DRAW_STRAIGHT)

        context.community = ['6s', '7d', 'Jc']
        ret = ctx.evaluate_community_ranks(context)
        self.assertEqual(ret, Constants.CommunityRankPattern.DRAW_STRAIGHT)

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
        self.assertEqual(ret, Constants.CommunityRankPattern.NOT_STRAIGHT)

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
        self.assertEqual(ret, Constants.HandDrawPattern.FLUSH_DRAW)

        context.community = ['As', '9s', '8s', '2s']
        hero = {'hole_card': ['3c', 'Jd']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)

        context.community = ['As', '9s', '8s', '2h']
        hero = {'hole_card': ['3c', 'Js']}
        ret = ctx.evaluate_flush_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.FLUSH_DRAW)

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
        self.assertEqual(ret, Constants.HandDrawPattern.OUTSIDE_STRAIGHT_DRAW)

        context.community = ['Js', '9h', 'Qc', 'Kc', 'Ts']
        hero = {'hole_card': ['Qh', 'Td']}
        ret = ctx.evaluate_straight_draw(context, hero)
        self.assertEqual(ret, Constants.HandDrawPattern.NO_DRAW)
