from pyholdem.core.round import Round
from pyholdem.core.recorder import Recorder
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

    @property
    def round(self):
        return self._round

    @property
    def router(self):
        return self._router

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

    def start_new_hand(self, hand_num):
        self._deck.shuffle()
        self._table.shift_button()

        players = self._table.get_active_players()
        self._send_hand_start(players)
        self._round = Round(Constants.Street.PREFLOP,
                            self._blind, self._table, self._recorder)
        self._force_blind_bet(self._round)
        self._deal_hole_card(players)

        (move_on, show_card) = self.start_new_round(self._round)
        while move_on:
            self._round.close()
            next_street = Constants.Street(self._round.street.value + 1)
            self._round = Round(next_street, self._blind, self._table, self._recorder)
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
            return (False, False)

        options = bet_round.options_for_player(player)

        while player and options:
            resp = self._send_action_request(player, options)
            if not resp:
                continue

            action = self._apply_action_declare(
                bet_round, player, resp, options)
            if not action:
                continue

            # successfully apply the action, notify other players
            self._send_notify_action(player, action)

            if bet_round.is_all_folded_but_one():
                return (False, False)

            if bet_round.is_everyone_allin():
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

        if self._verify_player_action(player, option, amount, allowed_options):
            return bet_round.player_declared_action(player, option, total)

    def _deal_hole_card(self, players):
        for p in players:
            cards = self._deck.draw(2)
            p.add_hole_card(cards)
            self._send_hole_card_dealed(p, cards)

    def _deal_community_card(self, street):
        num_of_cards = 0
        if street == Constants.Street.FLOP:
            num_of_cards = 3
        elif street in (Constants.Street.TURN, Constants.Street.RIVER):
            num_of_cards = 1

        cards = []
        if num_of_cards > 0:
            cards = self._deck.draw(num_of_cards)
            self._table.add_community_card(cards)

        return cards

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

        self._table.hand_reset()
        self._deck.restore()

        self._send_hand_finish(winners)
        self._recorder.serialize(hand_count)

    def _force_blind_bet(self, preflop):
        player = self._table.small_blind()
        preflop.player_declared_action(
            player, Constants.Action.BLIND, self._blind)

        player = self._table.big_blind()
        amount = min(self._blind * 2, player.stack)
        preflop.player_declared_action(player, Constants.Action.BLIND, amount)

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
            if amount != 0:
                return False

        # do not need to check stack here, when we gived the options suggestion, the
        # stack is already considered.
        if standard[0].amount > amount:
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
        hand_cards = [c for c in cards if c in hand]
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
