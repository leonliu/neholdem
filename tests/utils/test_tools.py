import unittest
import neholdem.utils.tools as tool

class TestTools(unittest.TestCase):

    def test_create_preflop(self):
        tool.create_preflop_equity_table()