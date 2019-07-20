from pyholdem.core.table import Table as CoreTable


class Table(object):

    def __init__(self, core_impl):
        self._internal = core_impl

    def is_headsup(self):
        """Gives if the table is a heads-up play.

        Returns:
            bool -- True if heads-up, otherwise False
        """
        return self._internal.get_active_players() == 2

    def get_player_stack(self, uuid):
        """Gets the player's stack, the chips posted in ongoing betting round
        is not counted.

        Arguments:
            uuid {str} -- player's id

        Returns:
            int -- player's stack
        """
        player = self._internal.get_player(uuid)
        return player.stack

    def get_player_pots(self, uuid):
        """Gets the player's pots in this hand, including the paid amount in
        ongoing play-of-hand and betting round.

        Arguments:
            uuid {str} -- player's id

        Returns:
            tuple -- (paid-amount-of-this-hand, paid-amount-of-latest-round)
        """
        player = self._internal.get_player(uuid)
        return (player.paid_amount_of_hand, player.paid_amount_of_round)

    def get_player_position(self, uuid):
        """Gets player's position

        Arguments:
            uuid {str} -- player's id

        Returns:
            Constants.Position -- player's position
        """
        player = self._internal.get_player(uuid)
        return player.position

    def get_player_history(self, uuid):
        """Get player's action hisotry for current hand. Returns a dictionary
        contains list of actions for each street.
          {
              'preflop': [
                  ['bet', 200],
                  ['raise', 500]
              ],
              'flop': [
                  ['call', 100],
                  ['fold']
              ]
          }

        Arguments:
            uuid {str} -- player's id
        """
        return self._internal.recorder.get_player_action_history(uuid)

    def get_total_pot(self):
        """Gets the total amount of pot of ongoing hand up to now.
        
        Returns:
            int -- amount of pot
        """
        return self._internal.pot_amount()

    def get_current_street(self):
        """Gets the current street.
        
        Returns:
            Constants.Street -- steet
        """
        return self._internal.current_street()

    def get_community_cards(self):
        """Gets the community cards of ongoing hand of play.
        
        Returns:
            list -- list of card string
        """
        ret = []
        for card in self._internal.community_cards:
            ret.append(str(card))
        return ret
