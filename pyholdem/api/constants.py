from enum import IntEnum


class Constants():
    class CardRank(IntEnum):
        TWO = 0
        THREE = 1
        FOUR = 2
        FIVE = 3
        SIX = 4
        SEVEN = 5
        EIGHT = 6
        NINE = 7
        TEN = 8
        JACK = 9
        QUEEN = 10
        KING = 11
        ACE = 12

    class Action(IntEnum):
        BLIND = 1
        CHECK = 2
        CALL = 3
        BET = 4
        RAISE = 5
        FOLD = 6

        def __str__(self):
            return '{0}'.format(self.name).lower()

    BLIND = Action.BLIND.name
    CHECK = Action.CHECK.name
    CALL = Action.CALL.name
    RAISE = Action.RAISE.name
    BET = Action.BET.name
    FOLD = Action.FOLD.name

    class Position(IntEnum):
        UNKNOWN = 99
        BTN = 0
        SB = 1
        BB = 2
        UTG = 3
        UTG_1 = 4
        UTG_2 = 5
        UTG_3 = 6
        HJ = 7
        CO = 8

        def __str__(self):
            return '{0}'.format(self.name).lower()

    BTN = Position.BTN.name
    SB = Position.SB.name
    BB = Position.BB.name
    UTG = Position.UTG.name
    UTG_1 = Position.UTG_1.name
    UTG_2 = Position.UTG_2.name
    UTG_3 = Position.UTG_3.name
    HJ = Position.HJ.name
    CO = Position.CO.name

    class Street(IntEnum):
        UNKNOWN = 99
        PREFLOP = 0
        FLOP = 1
        TURN = 2
        RIVER = 3
        SHOWDOWN = 4

        def __str__(self):
            return '{0}'.format(self.name).lower()

    PREFLOP = Street.PREFLOP.name
    FLOP = Street.FLOP.name
    TURN = Street.TURN.name
    RIVER = Street.RIVER.name

    # Facing action pattern
    FACING_NOTHING = 'NOTHING'
    FACING_LIMP = 'LIMP'
    FACING_OPEN = 'OPEN'
    FACING_3_BET = '3BET'
    FACING_4_BET = '4BET'
    FACING_5_BET = '5BET'

    class RankOfHand(IntEnum):
        STRAIGHT_FLUSH = 1
        FOUR_OF_A_KIND = 2
        FULL_HOUSE = 3
        FLUSH = 4
        STRAIGHT = 5
        THREE_OF_A_KIND = 6
        TWO_PAIR = 7
        ONE_PAIR = 8
        HIGH_CARD = 9

        def __str__(self):
            return '{0}'.format(self.name).replace('_', ' ')

    class HandPattern(IntEnum):
        MISS = 1
        TWO_HIGH = 2
        LOW_PAIR = 3
        MID_PAIR = 4
        HIGH_PAIR = 5
        SUPER_PAIR = 6
        TWO_PAIR = 7
        TRIPLE = 8
        SET = 9
        STRAIGHT = 10
        FLUSH = 11
        FULL_HOUSE = 12
        FOUR_OF_KIND = 13
        STRAIGHT_FLUSH = 14

    class HoleCardPattern(IntEnum):
        SUITED = 1
        CONNECTED = 2
        SUITED_N_CONNECTED = 3
        PAIR = 4

    class CommunityRankPattern(IntEnum):
        HIGH_CARD = 1
        PAIR = 2
        TWO_PAIR = 3
        TRIPLE = 4
        FOUR = 5
        STRAIGHT = 6
        INSIDE_STRAIGHT_DRAW = 7
        OUTSIDE_STRAIGHT_DRAW = 8
        INSIDE_STRAIGHT_N_PAIR = 9
        OUTSIDE_STRAIGHT_N_PAIR = 10

    class CommunitySuitPattern(IntEnum):
        RAINBOW = 1
        DRAW_FLUSH = 2
        TRIPLE_SUITED = 3
        FOUR_SUITED = 4
        FIVE_SUITED = 5

    class HandDrawPattern(IntEnum):
        NO_DRAW = 1
        OUTSIDE_STRAIGHT_DRAW = 2
        INSIDE_STRAIGHT_DRAW = 3
        FLUSH_DRAW = 4
        BACKDOOR_FLUSH_DRAW = 5

    class MsgType(IntEnum):
        GAME_START = 101  # the game starts
        GAME_CLOSE = 102  # the game ends
        HAND_START = 103  # a hand of game starts
        HAND_FINISH = 104  # a hand of game finishes
        ROUND_START = 105  # a betting round starts
        NOTIFY_ACTION = 106  # action taken by someone, blind included
        SHOW_DOWN = 107  # showdown hole cards

        PLAYER_IN = 201  # player is seated
        DEAL_HOLECARD = 202  # hole cards dealed
        ERROR = 203  # an error happened
        PLAYER_OUT = 204  # player is tapped out

        ASK_ACTION = 301  # dealer asks player for action

        DECLARE_ACTION = 401  # an action declared by player

        def __str__(self):
            return '{0}'.format(self.name).replace('_', ' ')
