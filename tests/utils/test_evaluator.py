import unittest
from pyholdem.utils.evaluator import Evaluator
from pyholdem.core.card import Card
from pyholdem.api.constants import Constants


class TestEvaluator(unittest.TestCase):

    def test_high_card(self):
        board = [Card('3c'), Card('7c'), Card('Tc'), Card('5d'), Card('6d')]
        hole = [Card('9c'), Card('2d')]
        (rank, _) = Evaluator.evaluate(hole, board)
        hole = [Card('9s'), Card('2d')]
        (rank2, _) = Evaluator.evaluate(hole, board)
        self.assertEqual(rank, rank2)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.HIGH_CARD)
        hole = [Card('Qd'), Card('9d')]
        (rank3, _) = Evaluator.evaluate(hole, board)
        self.assertLess(rank3, rank)

    def test_one_pair(self):
        board = [Card('3c'), Card('7c'), Card('Tc'), Card('5d'), Card('6d')]
        hole = [Card('9c'), Card('3d')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.ONE_PAIR)
        hole = [Card('8d'), Card('3s')]
        (rank1, _) = Evaluator.evaluate(hole, board)
        self.assertLess(rank, rank1)

    def test_two_pairs(self):
        board = [Card('7c'), Card('9c'), Card('2d'), Card('3d'), Card('5d')]
        hole = [Card('9s'), Card('3s')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.TWO_PAIR)

    def test_three_of_kind(self):
        board = [Card('7c'), Card('9c'), Card('Td'), Card('Ts'), Card('5d')]
        hole = [Card('4s'), Card('Tc')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.THREE_OF_A_KIND)
        hole = [Card('Qs'), Card('Th')]
        (rank1, _) = Evaluator.evaluate(hole, board)
        self.assertLess(rank1, rank)

    def test_straight(self):
        board = [Card('7c'), Card('3c'), Card('2s'), Card('5d'), Card('6h')]
        hole = [Card('4s'), Card('5h')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.STRAIGHT)

    def test_flush(self):
        board = [Card('7c'), Card('3c'), Card('Kh'), Card('Tc'), Card('6h')]
        hole = [Card('Qc'), Card('8c')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.FLUSH)

    def test_full_house(self):
        board = [Card('Jc'), Card('3c'), Card('Jh'), Card('8c'), Card('6h')]
        hole = [Card('Js'), Card('8d')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.FULL_HOUSE)

    def test_four_of_kind(self):
        board = [Card('4c'), Card('3c'), Card('4h'), Card('5c'), Card('4d')]
        hole = [Card('Td'), Card('4s')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.FOUR_OF_A_KIND)

    def test_straight_flush(self):
        board = [Card('4c'), Card('3c'), Card('8h'), Card('5c'), Card('2c')]
        hole = [Card('Qd'), Card('Ac')]
        (rank, _) = Evaluator.evaluate(hole, board)
        rank_class = Evaluator.get_hand_rank_class(rank)
        self.assertEqual(rank_class, Constants.RankOfHand.STRAIGHT_FLUSH)
        hole = [Card('6c'), Card('8s')]
        (rank1, _) = Evaluator.evaluate(hole, board)
        self.assertLess(rank1, rank)
