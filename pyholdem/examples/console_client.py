from functools import reduce
from pyholdem.api.client import Client
from pyholdem.api.constants import Constants


class ConsoleClient(Client):
    abbrevation_map = {
        Constants.Action.CHECK.name.lower(): 'k',
        Constants.Action.CALL.name.lower(): 'c',
        Constants.Action.BET.name.lower(): 'b',
        Constants.Action.RAISE.name.lower(): 'r',
        Constants.Action.FOLD.name.lower(): 'f'
    }

    def __init__(self):
        super(ConsoleClient, self).__init__()
        self.position = None

    def game_start(self, blind, player_data):
        info = []
        info.append(
            f"**** Game Start Hold'em No-Limit: BLIND ({blind}/{2*blind}) ****")
        for p_data in player_data:
            info.append(
                f"Seat {p_data['seat_num']}: {p_data['name']} (${p_data['stack']})")

        print("\n".join(info))
        # self._wait_input()

    def game_close(self, hands_played, players):
        info = []
        info.append(
            f"**** Game Finish: Hands Played ({hands_played}) ****")
        for p_data in players:
            info.append(
                f"Seat {p_data['seat_num']}: {p_data['name']} Stack(${p_data['stack']}) Balance(${p_data['balance']})")

        print("\n".join(info))
        # self._wait_input()

    def hand_start(self, table, hand, players):
        info = []
        info.append(f"\nTexas Hold'em Hand # {hand} start ...")
        info.append(
            f"Table #{table['table_id']} {table['max_seats']}-max Seat #{table['button']} is button")
        for p_data in players:
            info.append(
                f"Seat {p_data['seat_num']} [{p_data['position'].upper()}]: {p_data['name']} (${p_data['stack']})")

        print("\n".join(info))
        # self._wait_input()

    def hand_finish(self, hand, winners):
        info = []
        info.append(f"Texas Hold'em Hand # {hand} finished")
        for w in winners:
            info.append(f"{w['name']} collected {w['prize']}")
        print("\n".join(info))
        # self._wait_input()

    def round_start(self, street, community):
        if community:
            print(f"*** {street.upper()} *** [{', '.join(community)}]")
        else:
            print(f"*** {street.upper()} ***")
        # self._wait_input()

    def player_taken_action(self, name, action):
        if action['amount'] > 0:
            print(f"{name}: {action['name']}s {action['amount']}")
        else:
            print(f"{name}: {action['name']}s")
        # self._wait_input()

    def show_down(self, player, hole, board, hand):
        print(f"{player}: shows [{', '.join(hole)}] ({', '.join(hand)})")
        # self._wait_input()

    def player_registered(self, table, player):
        print(
            f"Player {player['name']} (#{player['uuid']}): join table #{table} with stack ${player['stack']}")
        # self._wait_input()

    def hole_cards_dealed(self, player, cards):
        print("*** HOLE CARDS ***")
        print(f"Dealt to {player}: [{', '.join(cards)}]")
        # self._wait_input()

    def player_out(self, table, player):
        print(f"Player {player['name']} (#{player['uuid']}): leave table #{table}")
        # self._wait_input()

    def ask_action(self, context, hero, options):
        allowed_actions = []
        for option in options:
            abbrevation = self.abbrevation_map[option['name']]
            allowed_actions.append(
                (abbrevation, option['name'], option['amount']))
        decision = self._wait_action(allowed_actions)
        amount = decision[0][2]
        if decision[0][1] == Constants.Action.BET.name.lower() or \
                decision[0][1] == Constants.Action.RAISE.name.lower():
            amount = self._wait_amount(hero['stack'], decision[0][2])

        return {"action": decision[0][1], "amount": amount}

    def _wait_input(self):
        input("press any key to continue ...")

    def _wait_action(self, allowed_actions):
        abbrevs_n_names = reduce(
            lambda x, y: x + [f"{y[0]}<{y[1]}>"], allowed_actions, [])
        decision = input(
            "enter action [" + ', '.join(abbrevs_n_names) + "]:\n>> ")

        if decision not in [x[0] for x in allowed_actions]:
            input('invalid action name, try again ...')
            return self._wait_action(allowed_actions)

        return list(filter(lambda x: x[0] == decision, allowed_actions))

    def _wait_amount(self, max_amount, min_amount):
        post = input(f"amount [{min_amount}, {max_amount}]: ")
        try:
            amount = int(post)
        except ValueError:
            input("a number is expected, try again ...")
            return self._wait_amount(max_amount, min_amount)

        if amount < min_amount or amount > max_amount:
            input('invalid amount, try again ...')
            return self._wait_amount(max_amount, min_amount)

        return amount
