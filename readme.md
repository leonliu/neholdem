# pyholdem: an framework for Texas Holdem game simulation.

## implement your first simple bot

1. 实现自己的机器人

继承pyholdem.api.client下的Client类，以下方法必需实现：

    ```python
    # 该方法是要求动作声明的回调，在这个方法内实现所有下注动作
    def ask_action(self, context, options):
    ```

以下方法可选实现：

    ```python
    # 游戏开始的回调
    def game_start(self, blind, player_data):
    
    # 游戏结束的回调
    def game_close(self, hands_played, players):
    
    # 每局牌开始的回调，建议记录hand number
    def hand_start(self, table, hand, players):
    
    # 每轮下注开始的回调，建议记录当前是那条街，公牌是多少
    def round_start(self, street, community):
    
    # 其他用户有下注动作时的回调
    def player_taken_action(self, name, action):
    
    # 最后亮牌时的回调
    def show_down(self, player, hole, board, hand):
    
    # 当前用户加入牌桌的回调，强烈建议记录牌桌ID和用户ID
    def player_registered(self, table, uuid, info):
     
    # 当前用户发手牌的回调，建议记录手牌信息
    def hole_cards_dealed(self, uuid, cards):
    
    # 用户因筹码量不足被踢出牌桌的回调
    def player_out(self, table, uuid, info):
    ```
2. 配置机器人

实现了自己的bot后，通过pyholdem.api.game的TableConfig配置一个牌桌，比如配置一个10/20盲注，100BB买入，
玩100手的牌桌。创建一个python文件，例如main.py


    ```python
    form pyholdem.api.game import *

    # 创建一个牌局配置，100手，10/20大小盲，100个BB买入（即2000筹码）
    config = TableConfig(100, 2000, 10)
    
    # 注册机器人，加入自定义实现的机器人为SharkBot，另外有两个FishBot和ConsolePlayer
    config.register_player('shark', SharkBot())
    config.register_player('fish', FishBot())
    config.register_player('console', ConsolePlayer())

    # 开始游戏
    start(config)
    ```

3. 运行机器人

完成配置后，打开terminal，运行'python3 your_file.py'

## advanced usage

1. 获取用户和牌桌信息

通过Client基类的table成员来获取用户和桌面信息，目前提供的方法有：

    ```python
    # 判断是否是二人对战
    def is_headsup(self):

    # 获取某个用户的筹码量
    def get_player_stack(self, uuid):
        
    # 获取某个用户在当前这手牌的下注量
    def get_player_pots(self, uuid):

    # 获取某个用户的位置信息
    def get_player_position(self, uuid):

    # 获取某个用户在当前这手牌的动作历史信息
    def get_player_history(self, uuid):
    
    # 获取底池信息
    def get_total_pot(self):
    
    # 获取当前下注轮信息
    def get_current_street(self):
    
    # 获取公牌信息
    def get_community_cards(self):
    ```
2. 配置翻前动作范围

编辑data目录下的“preflop.xlsx”文件，去掉不在考虑范围内的手牌，配置好范围内手牌的动作频率，程序框架将会自动读取范围信息，
根据频率配置随机给出动作建议。使用pyholdem.api.range下的Range，方法如下：

    ```python
    # 根据翻前动作范围配置，给出动作建议
    def action_for_hand(self, pocket_notation):
    ```

3. 手牌分析

在pyholdem.api.hand下，提供了一组工具方法帮助分析手牌。

    ```python
    # 计算手牌的翻前equity，采用查表的方法
    @classmethod
    def get_preflop_equity(cls, hand):

    # 计算手牌的强度，即当前手牌和公牌能成的最强的牌，1-7462，数值越大，强度越低
    @classmethod
    def calc_hand_rank(cls, hole, community):

    # 计算手牌胜率，采用Monte Carlo算法模拟对手手牌和公牌可能性，可指定对手数量和迭代次数
    @classmethod
    def calc_prwin(cls, hole, community, opp_amount=2, max_iter=10000):
    
    # 计算二人对战当前手牌胜率，采用遍历对手手牌的方法
    @classmethod
    def calc_versus_prwin(cls, hole, community):

    # 评估手牌潜力，即再发一张公牌的情况下，手牌发展更强或变弱的可能性 
    @classmethod
    def calc_hand_potential(cls, hole, community):
    
    # 根据手牌强度值，返回手牌类型，即三条、同花顺等
    @classmethod
    def get_rank_class(cls, rank):

    # 判断手牌是否是两高张，即两张手牌都比公牌大 
    @classmethod
    def has_overcards(cls, hole, community):
    
    # 判断手牌是否击中暗三条
    @classmethod
    def has_hidden_set(cls, hole, community):
    
    # 判断手牌是否是卡顺，即outs为4
    @classmethod
    def is_inside_straight_draw(cls, hole, community):
    
    # 判断手牌是否是抽两头顺，即outs为8
    @classmethod
    def is_open_straight_draw(cls, hole, community):
    
    # 判断手牌是否是抽花，即outs为9
    @classmethod
    def is_flush_draw(cls, hole, community):
    ```
## environment setup

The console client use curses library, for Windows, you have to install a support library:

    pip install windows-curses

Database:

User/Password: root/poker2019