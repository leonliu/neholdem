from pyholdem.api.client import Client
from pyholdem.api.constants import Constants


class CallStation(Client):

    def ask_action(self, uuid, options):
        for option in options:
            if option['name'] == Constants.Action.CHECK.name.lower():
                return {"action": option['name'], "amount": option['amount']}
            if option['name'] == Constants.Action.CALL.name.lower():
                return {"action": option['name'], "amount": option['amount']}
            if option['name'] == Constants.Action.BET.name.lower():
                return {"action": option['name'], "amount": option['amount']}
            return {"action": 'fold', "amount": 0}
