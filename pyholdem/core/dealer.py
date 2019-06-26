from pyholdem.core.round import Round
from pyholdem.core.recorder import Recorder
from pyholdem.core.action import Action
from pyholdem.core.constants import Constants
from pyholdem.core.pot import Pot
from pyholdem.core.deck import Deck
from pyholdem.utils.message import Message, MessageRouter


class Dealer(object):

    def __init__(self, table, blind):
        self._table = table
        self._round = None
        self._blind = blind
        self._recorder = Recorder()
        self._router = MessageRouter()
        self._pot = Pot(self._table)
        self._deck = Deck()

    def register_player(self, player, impl):
        self._router.subscribe(player.uuid, impl)

        # notify player registered
        self._send_player_in(player)

    def start_game(self, max_hands):
        players = self._table.get_active_players()
        self._send_game_start(players)

        hands_played = 0
        for _ in range(max_hands):
            # exclude empty players before every hand starts
            self._tapout_busted_players()

            # no fun, do not have opponents to win
            if len(self._table.get_players_with_stack()) <= 1:
                break

            # start a new hand
            self.start_new_hand(hands_played + 1)
            hands_played += 1

        self._send_game_end(hands_played, players)

    def start_new_hand(self, hand):
        self._table.reset()
        self._table.shift_button()
        self._deck.restore()
        self._deck.shuffle()

        players = self._table.get_active_players()
        self._send_hand_start(players)

        self._deal_hole_card(players)
        self._force_blind_bet()

        self.start_new_round(hand, Constants.Street.PREFLOP)

    def start_new_round(self, hand_count, street):
        if street == Constants.Street.SHOWDOWN:
            self._end_hand(hand_count, show_card=True)
            return

        self._round = Round(street, self._blind, self._table, self._recorder)
        self._deal_community_card(street)

        player = self._table.first_player()
        options = self._round.options_for_player(player)

        while player and options:
            resp = self._send_action_request(player, options)
            if not resp:
                continue

            action = self._apply_action_declare(player, resp, options)
            if not action:
                continue

            # successfully apply the action, notify other players
            self._send_notify_action(player, action)

            if self._round.is_all_folded_but_one():
                self._end_hand(hand_count, show_card=False)
                break
            elif self._round.is_everyone_allin():
                break

            # ask next player
            player = self._table.next_player(player)
            options = self._round.options_for_player(player)

        # start next round of betting
        self._round.close()
        self.start_new_round(hand_count, Constants.Street(street.value + 1))

    def _apply_action_declare(self, player, declare, allowed_options):
        option = Constants.Action[declare['action']['option'].upper()]
        amount = declare['action']['amount']
        total = amount + player.cur_paid_amount

        if self._verify_player_action(player, option, amount, allowed_options):
            return self._round.player_declared_action(player, option, amount=total)

    def _deal_hole_card(self, players):
        for p in players:
            cards = self._deck.draw(2)
            p.add_hole_card(cards)
            self._send_hole_card_dealed(p, cards)

    def _deal_community_card(self, street):
        num_of_cards = 0
        if street == Constants.Street.FLOP:
            num_of_cards = 3
        elif street in (Constants.Street.TURN, street == Constants.Street.RIVER):
            num_of_cards = 1

        if num_of_cards > 0:
            cards = self._deck.draw(num_of_cards)
            self._table.add_community_card(cards)
            self._send_round_start(street, cards)

    def _end_hand(self, hand_count, show_card=False):
        prize_map = self._pot.distribute_pots()
        winners = []
        for p, prize in prize_map.items():
            p.award(prize[0])
            winners.append({
                'name': p.name,
                'prize': prize[0]
            })
            if show_card:
                self._send_showdown(p, prize[1])

        self._send_hand_finish(winners)
        self._recorder.serialize(hand_count)
        self._recorder.clear_history()

    def _force_blind_bet(self):
        player = self._table.small_blind()
        self._round.player_declared_action(
            player, Constants.Action.BLIND, amount=self._blind)

        player = self._table.big_blind()
        amount = min(self._blind * 2, player.stack)
        self._round.player_declared_action(
            player, Constants.Action.BLIND, amount=amount)

    def _tapout_busted_players(self):
        busted = self._table.get_busted_players()
        for p in busted:
            self._table.player_leave(p)
            self._send_player_out(p)

    def _verify_player_action(self, player, option, amount, allowed_options):
        allin = (player.stack == amount)
        find = None
        for action in allowed_options:
            if action.option == option:
                find = action
                break
        if not find:
            return False

        if player.stack < amount:
            return False

        if option in [Constants.Action.CHECK, Constants.Action.FOLD]:
            if amount != 0:
                return False

        if option == Constants.Action.OPEN:
            if find.amount > amount and not allin:
                return False
        if option == Constants.Action.CALL:
            if find.amount != amount and not allin:
                return False
        if option == Constants.Action.RAISE:
            if (find.amount - find.plus) > amount:
                return False
            elif find.amount > amount and not allin:
                return False
        return True

    def _send_player_in(self, player):
        msg = Message.create_message(Constants.MsgType.PLAYER_IN, player)
        self._router.send_message(msg, player.uuid)

    def _send_game_start(self, players):
        msg = Message.create_message(
            Constants.MsgType.GAME_START, self._blind, players)
        self._router.send_message(msg)

    def _send_hand_start(self, players):
        msg = Message.create_message(Constants.MsgType.HAND_START, players)
        self._router.send_message(msg)

    def _send_hole_card_dealed(self, player, cards):
        msg = Message.create_message(
            Constants.MsgType.DEAL_HOLECARD, player.uuid, cards)
        self._router.send_message(msg, player.uuid)

    def _send_round_start(self, street, community_cards):
        msg = Message.create_message(
            Constants.MsgType.ROUND_START, street.name, community_cards)
        self._router.send_message(msg)

    def _send_action_request(self, player, options):
        msg = Message.create_message(
            Constants.MsgType.ASK_ACTION, player.uuid, options)
        return self._router.send_message(msg, player.uuid)

    def _send_notify_action(self, player, action):
        msg = Message.create_message(
            Constants.MsgType.NOTIFY_ACTION, player.name, action)
        return self._router.send_message(msg)

    def _send_showdown(self, player, hand):
        cards = player.hole_card + self._table.community_cards
        hand_cards = [c for c in cards if c.value in hand]
        c_list = [player.hole_card, self._table.community_cards, hand_cards]

        msg = Message.create_message(
            Constants.MsgType.SHOW_DOWN, player.name, c_list)
        return self._router.send_message(msg)

    def _send_hand_finish(self, winners):
        msg = Message.create_message(Constants.MsgType.HAND_FINISH, winners)
        return self._router.send_message(msg)

    def _send_player_out(self, player):
        msg = Message.create_message(
            Constants.MsgType.PLAYER_OUT, player.uuid, player
        )
        self._router.send_message(msg, player.uuid)

    def _send_error_notification(self, player, code, info):
        msg = Message.create_message(
            Constants.MsgType.ERROR, player.uuid, code, info)
        self._router.send_message(msg, player.uuid)

    def _send_game_end(self, hands_played, players):
        msg = Message.create_message(
            Constants.MsgType.GAME_CLOSE, hands_played, players
        )
        self._router.send_message(msg)
