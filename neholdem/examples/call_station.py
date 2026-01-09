from neholdem.api.client import Client
from neholdem.api.constants import Constants
import neholdem.api.context as ctx


class CallStation(Client):

    def ask_action(self, context, hero, options):
        # print(options)
        # stack = context['stack']
        # position = context['position']
        # paid_amount = context['paid_amount']
        # last_action = context['last_action']['name']
        # last_action_amount = context['last_action']['amount']

        action = None
        for option in options:
            if option['name'] in [Constants.CHECK, Constants.CALL, Constants.BET]:
                action = ctx.prepare_action(option['name'], option['amount'])
                break

        if not action:
            action = ctx.prepare_action(Constants.FOLD)
        return action
