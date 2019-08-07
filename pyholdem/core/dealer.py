from pyholdem.core.round import Round
from pyholdem.api.constants import Constants
from pyholdem.core.deck import Deck
from pyholdem.utils.message import Message


class Dealer(object):

    def __init__(self, table, blind):
        self._table = table
        self._round = None
        self._blind = blind
        self._deck = Deck()

    @property
    def round(self):
        return self._round

    def register_player(self, player, impl):
        self._table.dispatcher.subscribe(player.uuid, impl)

        # notify player registered
        self._send_player_in(player)

    def start_game(self, max_hands):
        self._table.shift_button(move=False)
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

    def start_new_hand(self, hand_num):
        self._deck.shuffle()
        self._table.shift_button()

        players = self._table.get_active_players()
        self._send_hand_start(hand_num, players)
        self._round = Round(Constants.Street.PREFLOP, self._blind)
        self._force_blind_bet(self._round)
        self._deal_hole_card(players)

        (move_on, show_card) = self.start_new_round(self._round)
        while move_on:
            self._table.round_reset()
            next_street = Constants.Street(self._round.street.value + 1)
            self._round = Round(next_street, self._blind)
            (move_on, show_card) = self.start_new_round(self._round)

        self._end_hand(hand_num, show_card)

    def start_new_round(self, bet_round):
        if bet_round.street == Constants.Street.SHOWDOWN:
            # this is showdown
            return (False, True)

        cards = self._deal_community_card(bet_round.street)
        self._send_round_start(bet_round.street, cards)

        player = self._table.first_player(bet_round.street)
        if not player:
            moveon = len(self._table.get_active_players()) >= 2
            return (moveon, moveon)

        options = bet_round.options_for_player(player)

        while player and options:
            resp = self._send_action_request(self._table, bet_round.street, player, options)
            if not resp:
                continue

            action = self._apply_action_declare(bet_round, player, resp, options)
            if not action:
                continue

            # successfully apply the action, notify other players
            self._send_notify_action(player, action)

            if self._table.is_all_folded_but_one():
                return (False, False)

            if self._table.is_everyone_allin():
                break

            # ask next player
            player = self._table.next_player(player, bet_round.max_bet_amount)
            options = bet_round.options_for_player(player)

        # move on to next round of betting
        return (True, False)

    def _apply_action_declare(self, bet_round, player, declare, allowed_options):
        option = Constants.Action[declare['action'].upper()]
        amount = declare['amount']
        total = amount + player.paid_amount_of_round
        if option in [Constants.Action.CHECK, Constants.Action.FOLD]:
            total = 0

        action = None
        if self._verify_player_action(player, option, amount, allowed_options):
            action = bet_round.player_declared_action(player, option, total)
            self._table.recorder.add_action_record(action, bet_round.street)
        return action

    def _deal_hole_card(self, players):
        for p in players:
            cards = []
            if self._table.config.deal_big_cards:
                cards = self._deck.draw_big_hole()
            else:
                cards = self._deck.draw(2)
            p.add_hole_card(cards)
            self._send_hole_card_dealed(p, cards)

    def _deal_community_card(self, street):
        num_of_cards = 0
        if street == Constants.Street.FLOP:
            num_of_cards = 3
        elif street in (Constants.Street.TURN, Constants.Street.RIVER):
            num_of_cards = 1

        if num_of_cards > 0:
            cards = self._deck.draw(num_of_cards)
            self._table.add_community_card(cards)

        return self._table.community_cards

    def _end_hand(self, hand_num, show_card=False):
        pot = self._table.create_pot()
        prize_map = pot.distribute_pots(self._table.community_cards)
        winners = []
        for p, prize in prize_map.items():
            p.award(prize[0])
            winners.append({
                'name': p.name,
                'prize': prize[0]
            })
            if show_card:
                self._send_showdown(p, prize[1])

        self._table.hand_reset()
        self._deck.restore()

        self._send_hand_finish(hand_num, winners)
        self._table.recorder.serialize()

    def _force_blind_bet(self, preflop):
        player = self._table.small_blind()
        action = preflop.player_declared_action(
            player, Constants.Action.BLIND, self._blind)

        self._send_notify_action(player, action)
        self._table.recorder.add_action_record(action, preflop.street)

        player = self._table.big_blind()
        amount = min(self._blind * 2, player.stack)
        action = preflop.player_declared_action(
            player, Constants.Action.BLIND, amount)

        self._send_notify_action(player, action)
        self._table.recorder.add_action_record(action, preflop.street)

    def _tapout_busted_players(self):
        busted = self._table.get_busted_players()
        for p in busted:
            self._table.player_leave(p)
            self._send_player_out(p)

    def _verify_player_action(self, player, option, amount, allowed_options):
        standard = [x for x in allowed_options if x.option == option]
        if not standard:
            return False

        if player.stack < amount:
            return False

        if option in [Constants.Action.CHECK, Constants.Action.FOLD]:
            return amount == 0

        # do not need to check stack here, when we gived the options suggestion, the
        # stack is already considered.
        if standard[0].amount > amount:
            return False

        return True

    def _send_player_in(self, player):
        msg = Message.create_message(
            Constants.MsgType.PLAYER_IN, self._table.table_id, player)
        self._table.dispatcher.dispatch(msg, player.uuid)

    def _send_game_start(self, players):
        msg = Message.create_message(
            Constants.MsgType.GAME_START, self._blind, players)
        self._table.dispatcher.dispatch(msg)

    def _send_hand_start(self, hand_num, players):
        msg = Message.create_message(
            Constants.MsgType.HAND_START, self._table, hand_num, players)
        self._table.dispatcher.dispatch(msg)

    def _send_hole_card_dealed(self, player, cards):
        msg = Message.create_message(
            Constants.MsgType.DEAL_HOLECARD, player.name, cards)
        self._table.dispatcher.dispatch(msg, player.uuid)

    def _send_round_start(self, street, community_cards):
        msg = Message.create_message(
            Constants.MsgType.ROUND_START, street.name, community_cards)
        self._table.dispatcher.dispatch(msg)

    def _send_action_request(self, table, street, player, options):
        msg = Message.create_message(
            Constants.MsgType.ASK_ACTION, table, street, player, options)
        return self._table.dispatcher.dispatch(msg, player.uuid, sync=True)

    def _send_notify_action(self, player, action):
        msg = Message.create_message(
            Constants.MsgType.NOTIFY_ACTION, player.name, action)
        return self._table.dispatcher.dispatch(msg)

    def _send_showdown(self, player, hand):
        cards = player.hole_card + self._table.community_cards
        hand_cards = [c for c in cards if c in hand]
        c_list = [player.hole_card, self._table.community_cards, hand_cards]

        msg = Message.create_message(
            Constants.MsgType.SHOW_DOWN, player.name, c_list)
        return self._table.dispatcher.dispatch(msg)

    def _send_hand_finish(self, hand_num, winners):
        msg = Message.create_message(
            Constants.MsgType.HAND_FINISH, hand_num, winners)
        return self._table.dispatcher.dispatch(msg)

    def _send_player_out(self, player):
        msg = Message.create_message(
            Constants.MsgType.PLAYER_OUT, self._table.table_id, player
        )
        self._table.dispatcher.dispatch(msg, player.uuid)

    def _send_error_notification(self, player, code, info):
        msg = Message.create_message(
            Constants.MsgType.ERROR, player.uuid, code, info)
        self._table.dispatcher.dispatch(msg, player.uuid)

    def _send_game_end(self, hands_played, players):
        msg = Message.create_message(
            Constants.MsgType.GAME_CLOSE, hands_played, players
        )
        self._table.dispatcher.dispatch(msg)
