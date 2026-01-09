#coding: utf8
import curses
from curses import ascii as asc
from functools import reduce
from neholdem.api.client import Client
from neholdem.api.constants import Constants


class TUI():
    def __init__(self, stdscr, blind):
        stdscr.clear()
        self.screen = stdscr
        self.title_window = None
        self.board_window = None
        self.log_window = None
        self.input_window = None
        self.blind = blind

        curses.init_pair(1, curses.COLOR_BLUE, curses.COLOR_MAGENTA)
        curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_CYAN)
        curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_MAGENTA)

        self.layout_windows()

    def layout_windows(self):
        height, width = self.screen.getmaxyx()

        # Title
        self.title_window = self.screen.derwin(1, width, 0, 0)
        self.title_window.bkgd(" ", curses.color_pair(4))
        title = "No-Limit Texas Hold'Em {}/{}".format(self.blind, 2*self.blind)
        pos_x = (width // 2) - (len(title) // 2)
        self.title_window.addstr(
            0, pos_x, title, curses.color_pair(1) | curses.A_BOLD)

        self.screen.hline(1, 0, curses.ACS_HLINE, width)

        # Board section
        self.board_window = self.screen.derwin(height - 9, width, 2, 0)
        self.screen.hline(height - 7, 0, curses.ACS_HLINE, width)

        # Log section
        self.log_window = self.screen.derwin(4, width, height - 6, 0)
        self.screen.hline(height - 2, 0, curses.ACS_HLINE, width)

        # Input section
        self.screen.addch(height - 1, 0, '>')
        self.input_window = self.screen.derwin(1, width - 2, height - 1, 2)
        # self.input_window.timeout(-1)  # blocking read

        self.title_window.refresh()
        self.screen.refresh()

    def display_board(self, players=None, pot=0, community=None, hole=None):
        self.board_window.erase()

        pos_y = pos_x = 0
        if players:
            for string in players:
                self.board_window.addstr(
                    pos_y, pos_x, string, curses.color_pair(2))
                pos_x += len(string) + 1
            pos_y += 1

        pos_x = 0
        self.board_window.addstr(
            pos_y, pos_x, "Pot: {}".format(pot), curses.color_pair(2))
        pos_y += 1

        if community:
            self.board_window.addstr(
                pos_y, pos_x, "Community Cards: {}".format(community), curses.color_pair(2))
            pos_y += 1

        if hole:
            self.board_window.addstr(
                pos_y, pos_x, "Hero Hole Cards: {}".format(hole), curses.color_pair(2))

        self.board_window.refresh()

    def display_log(self, log):
        four_lines = []
        for i, line in enumerate(log):
            four_lines.append(line)
            if (i + 1) % 4 == 0:
                self._update_some_lines(four_lines)
                four_lines.clear()

        if four_lines:
            self._update_some_lines(four_lines)

    def _update_some_lines(self, lines):
        self.log_window.erase()

        pos_y = pos_x = 0
        for i, line in enumerate(lines):
            self.log_window.addstr(
                pos_y + i, pos_x, line, curses.color_pair(3))

        curses.napms(1000)
        self.log_window.refresh()

    def display_prompt(self, prompt, delay=0):
        self.input_window.erase()

        if prompt:
            pos_y = pos_x = 0
            self.input_window.addstr(pos_y, pos_x, prompt, curses.color_pair(3))
            self.input_window.move(pos_y, pos_x+len(prompt)+1)

        self.input_window.refresh()

        if delay > 0:
            curses.napms(delay * 1000)

    def get_input(self):
        decision = ""
        while True:
            ch = self.input_window.getch()
            if asc.isprint(ch):
                self.input_window.addch(ch)
                decision += chr(ch)
                self.input_window.refresh()
            elif ch in (asc.LF, asc.NL):
                break

        return decision


class ConsoleClientTui(Client):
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

    def __init__(self, name, stdscr, blind):
        super(ConsoleClientTui, self).__init__(name)
        self.position = None
        self.tui = TUI(stdscr, blind)
        self.players_info = []
        self.community_info = ""
        self.pot = 0
        self.hole_info = ""

    def game_start(self, blind, player_data):
        info = []
        info.append(
            f"**** Game Start Hold'em No-Limit: BLIND ({blind}/{2*blind}) ****")
        for p_data in player_data:
            info.append(
                f"Seat {p_data['seat_num']}: {p_data['name']} (${p_data['stack']})")

        # print("\n".join(info))
        self.tui.display_log(info)

    def game_close(self, hands_played, players):
        info = []
        info.append(
            f"**** Game Finish: Hands Played ({hands_played}) ****")
        for p_data in players:
            info.append(
                f"Seat {p_data['seat_num']}: {p_data['name']} Stack(${p_data['stack']}) Balance(${p_data['balance']})")

        # print("\n".join(info))
        self.tui.display_log(info)

    def hand_start(self, table, hand, players):
        self.players_info.clear()
        self.pot = 0
        self.community_info = ""
        self.hole_info = ""

        info = []
        info.append(f"Texas Hold'em Hand # {hand} start ...")
        info.append(
            f"Table #{table['table_id']} {table['max_seats']}-max Seat #{table['button']} is button")
        for p_data in players:
            info.append(
                f"Seat {p_data['seat_num']} [{p_data['position']}]: {p_data['name']} (${p_data['stack']})")
            self.players_info.append(
                f"{p_data['name']}[{p_data['position']}] ${p_data['stack']}")

        # print("\n".join(info))
        self.tui.display_board(players=self.players_info,
                               community=self.community_info, hole=self.hole_info)
        self.tui.display_log(info)

    def hand_finish(self, hand, winners):
        info = []
        info.append(f"Texas Hold'em Hand # {hand} finished")
        for w in winners:
            info.append(f"{w['name']} collected {w['prize']}")

        # print("\n".join(info))
        self.tui.display_log(info)

    def round_start(self, street, community):
        log = []
        if community:
            comm = []
            for cstr in community:
                comm.append(cstr[0] + self.suit_symbol[cstr[1]])
            log.append(f"*** {street} *** [{', '.join(comm)}]")
            self.community_info = f"{', '.join(comm)}"
        else:
            log.append(f"*** {street} ***")

        self.tui.display_board(players=self.players_info,
                               community=self.community_info, hole=self.hole_info)
        self.tui.display_log(log)

    def player_taken_action(self, name, action):
        log = []
        if action['amount'] > 0:
            log.append(f"{name}: {action['name'].lower()}s {action['amount']}")
        else:
            log.append(f"{name}: {action['name'].lower()}s")

        self.tui.display_log(log)

    def show_down(self, player, hole, board, hand):
        log = [f"{player}: shows [{', '.join(hole)}] ({', '.join(hand)})"]
        self.tui.display_log(log)

    def player_registered(self, table, player):
        log = [f"Player {player['name']}: join with stack ${player['stack']}"]
        self.tui.display_log(log)

    def hole_cards_dealed(self, player, cards):
        log = []
        log.append("*** HOLE CARDS ***")
        hole = []
        for cstr in cards:
            hole.append(cstr[0] + self.suit_symbol[cstr[1]])
        self.hole_info = f"{', '.join(hole)}"
        log.append(f"Dealt to {player}: [{', '.join(hole)}]")

        self.tui.display_board(players=self.players_info,
                               community=self.community_info, hole=self.hole_info)
        self.tui.display_log(log)

    def player_out(self, table, player):
        log = [
            f"Player {player['name']} (#{player['uuid']}): leave table #{table}"]
        self.tui.display_log(log)

    def ask_action(self, context, hero, options):
        self.pot = context.pot
        self.tui.display_board(players=self.players_info, pot=self.pot,
                               community=self.community_info, hole=self.hole_info)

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

        self.tui.display_prompt("")

        return {"action": decision[0][1], "amount": amount}

    def _wait_action(self, allowed_actions):
        abbrevs_n_names = reduce(
            lambda x, y: x + [f"{y[0]}<{y[1]}>"], allowed_actions, [])
        action_prompt = "enter action [" + ', '.join(abbrevs_n_names) + "]:"

        self.tui.display_prompt(action_prompt)
        decision = self.tui.get_input()

        if decision not in [x[0] for x in allowed_actions]:
            self.tui.display_prompt(
                'invalid action name, try again ...', delay=1)
            return self._wait_action(allowed_actions)

        return list(filter(lambda x: x[0] == decision, allowed_actions))

    def _wait_amount(self, max_amount, min_amount):
        amount_prompt = f"amount [{min_amount}, {max_amount}]:"
        self.tui.display_prompt(amount_prompt)
        post = self.tui.get_input()

        try:
            amount = int(post)
        except ValueError:
            self.tui.display_prompt(
                "a number is expected, try again ...", delay=1)
            return self._wait_amount(max_amount, min_amount)

        if amount < min_amount or amount > max_amount:
            self.tui.display_prompt('invalid amount, try again ...', delay=1)
            return self._wait_amount(max_amount, min_amount)

        return amount
