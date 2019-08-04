from pyholdem.api.client import Client
from pyholdem.api.constants import Constants


class CallStation(Client):

    def ask_action(self, context, hero, options):
        print(options)
        # stack = context['stack']
        # position = context['position']
        # paid_amount = context['paid_amount']
        # last_action = context['last_action']['name']
        # last_action_amount = context['last_action']['amount']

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
