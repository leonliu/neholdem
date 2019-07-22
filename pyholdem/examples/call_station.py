from pyholdem.api.client import Client
from pyholdem.api.constants import Constants


class CallStation(Client):

    def ask_action(self, uuid, max_amount, options):
        action = None
        for option in options:
            if option['name'] == Constants.Action.CHECK.name.lower():
                action = {"action": option['name'], "amount": option['amount']}
                break
            if option['name'] == Constants.Action.CALL.name.lower():
                action = {"action": option['name'], "amount": option['amount']}
                break
            if option['name'] == Constants.Action.BET.name.lower():
                action = {"action": option['name'], "amount": option['amount']}
                break

        if not action:
            action = {"action": 'fold', "amount": 0}
        return action
