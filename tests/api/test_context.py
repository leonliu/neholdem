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
