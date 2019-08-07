import unittest
from pyholdem.utils.monte_carlo import Simulation


class TestSimulation(unittest.TestCase):
    def test_run_simulation(self):
        my_cards = ['3h', '3s']
        cards_on_table = ['8s', '4s', 'Qh', '8c', '4h']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.402, delta=0.01)

        my_cards = ['8h', '8d']
        cards_on_table = ['Qh', '7h', '9h', 'Jh', 'Th']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.956, delta=0.01)

        my_cards = ['As', 'Ks']
        cards_on_table = []
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, num_opponents=2, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.518, delta=0.01)

        my_cards = ['As', 'Ks']
        cards_on_table = []
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.677, delta=0.01)

        my_cards = ['8s', 'Ts']
        cards_on_table = ['8h', 'Ks', '9s', 'Th', 'Kh']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.774, delta=0.01)

        my_cards = ['8s', 'Ts']
        cards_on_table = ['2s', '3s', '4s', 'Ks', 'As']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.870, delta=0.01)

        my_cards = ['8s', '2s']
        cards_on_table = ['5s', '3s', '4s', 'Ks', 'As']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 1.000, delta=0.01)

        my_cards = ['8s', 'Ts']
        cards_on_table = []
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, num_opponents=4, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.255, delta=0.01)

        my_cards = ['2c', 'Qs']
        cards_on_table = []
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.496, delta=0.01)

        my_cards = ['7h', '7s']
        cards_on_table = ['7c', '8c', '8s', 'Ac', 'Ah']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.830, delta=0.01)

        my_cards = ['3s', 'Qh']
        cards_on_table = ['2c', '5h', '7c']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.331, delta=0.01)

        my_cards = ['5c', 'Js']
        cards_on_table = []
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, num_opponents=3, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.230, delta=0.01)

        my_cards = ['Tc', 'Th']
        cards_on_table = ['4d', 'Qd', 'Kc']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.678, delta=0.01)

        my_cards = ['Jh', 'Qs']
        cards_on_table = ['5c', 'Jd', 'As', 'Ks', 'Qd']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.770, delta=0.01)

        my_cards = ['2h', '8s']
        cards_on_table = ['Ac', 'Ad', 'As', 'Ks', 'Kd']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.950, delta=0.01)

        my_cards = ['Kd', 'Ks']
        cards_on_table = ['4d', '6s', '9c', '9s', 'Tc']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.880, delta=0.01)

        my_cards = ['5h', 'Kd']
        cards_on_table = ['Kh', 'Js', '2c', 'Qs']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.792, delta=0.01)

        my_cards = ['Jd', 'Js']
        cards_on_table = ['8c', 'Tc', 'Jc', '5h', 'Qc']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, num_opponents=2, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.261, delta=0.01)

        my_cards = ['Td', '7d']
        cards_on_table = ['8d', 'Qd', '7c', '5d', '6d']
        ret = Simulation.run_simulation(
            my_cards, cards_on_table, iterations=15000)
        self.assertAlmostEqual(ret[0], 0.870, delta=0.01)
