#coding: utf8
import os
from functools import reduce
from pyholdem.api.client import Client
from pyholdem.api.constants import Constants


class ConsoleClient(Client):
    abbrevation_map = {
        Constants.CHECK: 'k',
        Constants.CALL: 'c',
        Constants.BET: 'b',
        Constants.RAISE: 'r',
        Constants.FOLD: 'f'
    }

    suit_symbol = {
        's': '♠',
        'd': '♦',
        'c': '♣',
        'h': '♥'
    }

    def __init__(self, name, cheat=False):
        super(ConsoleClient, self).__init__(name)
        self.position = None
        self._cheat = cheat

    def game_start(self, blind, player_data):
        os.system('cls' if os.name == 'nt' else 'clear')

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
        os.system('cls' if os.name == 'nt' else 'clear')

        info = []
        info.append(f"\nTexas Hold'em Hand # {hand} start ...")
        info.append(
            f"Table #{table['table_id']} {table['max_seats']}-max Seat #{table['button']} is button")
        for p_data in players:
            info.append(
                f"Seat {p_data['seat_num']} [{p_data['position']}]: {p_data['name']} (${p_data['stack']})")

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
        print(f"*** {street} ***\n")
        if community:
            comm = []
            for cstr in community:
                comm.append(cstr[0] + self.suit_symbol[cstr[1]])
            print(f"{', '.join(comm)}\n")
        # self._wait_input()

    def player_taken_action(self, name, action):
        if action['amount'] > 0:
            print(f"{name}: {action['name'].lower()}s {action['amount']}\n")
        else:
            print(f"{name}: {action['name'].lower()}s\n")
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
        hole = []
        for cstr in cards:
            hole.append(cstr[0] + self.suit_symbol[cstr[1]])
        print(f"Dealt to {player}: [{', '.join(hole)}]\n")
        # self._wait_input()

    def player_out(self, table, player):
        print(
            f"Player {player['name']} (#{player['uuid']}): leave table #{table}")
        # self._wait_input()

    def ask_action(self, context, hero, options):
        info = ['='*40]
        comm = []
        for cstr in context.community:
            comm.append(cstr[0] + self.suit_symbol[cstr[1]])
        info.append(f"Pot: {context.pot} Community: [{', '.join(comm)}]")
        info.append('-'*40)

        # player info
        format_info = "player {:6s} {:<6d} {:6s} "
        for player in context.players:
            hole_info = " "
            if self._cheat or hero['position'] == player['position']:
                hole = []
                for cstr in player['hole_card']:
                    hole.append(cstr[0] + self.suit_symbol[cstr[1]])
                hole_info = ', '.join(hole)
            player_info = format_info.format(
                player['position'],
                player['stack'],
                hole_info
            )
            if hero['position'] == player['position']:
                player_info += '(HERO)'
            info.append(player_info)

        info.append('-'*40)

        # action history
        format_info = "player {:6s} {:6s} {:>6d} "
        action_history = context.get_current_history()
        for action in action_history:
            action_info = format_info.format(
                action['player'],
                action['name'],
                action['amount']
            )
            if action['allin']:
                action_info += '(ALLIN'
            info.append(action_info)

        info.append('-'*40)
        print("\n".join(info))

        allowed_actions = []
        for option in options:
            abbrevation = self.abbrevation_map[option['name']]
            allowed_actions.append(
                (abbrevation, option['name'].lower(), option['amount']))
        decision = self._wait_action(allowed_actions)
        amount = decision[0][2]
        if decision[0][1] == Constants.BET.lower() or \
                decision[0][1] == Constants.RAISE.lower():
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
            print('invalid action name, try again ...')
            return self._wait_action(allowed_actions)

        return list(filter(lambda x: x[0] == decision, allowed_actions))

    def _wait_amount(self, max_amount, min_amount):
        post = input(f"amount [{min_amount}, {max_amount}]: ")
        try:
            amount = int(post)
        except ValueError:
            print("a number is expected, try again ...")
            return self._wait_amount(max_amount, min_amount)

        if amount < min_amount or amount > max_amount:
            print('invalid amount, try again ...')
            return self._wait_amount(max_amount, min_amount)

        return amount
