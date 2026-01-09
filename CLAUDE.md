# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PyHoldem is a Texas Hold'em poker simulation framework. It provides a complete game engine for running poker simulations, implementing bot players, and analyzing hand strengths through various algorithms including Monte Carlo simulation.

## Running Tests

Tests use Python's unittest framework. Run tests from the project root:

```bash
# Run all tests
python3 -m unittest discover -s tests

# Run specific test file
python3 -m unittest tests.core.test_table
python3 -m unittest tests.utils.test_evaluator

# Run with verbose output
python3 -m unittest discover -s tests -v
```

## Running a Game

The main entry point is `main.py`:

```bash
python3 main.py
```

For Windows, install curses support first:
```bash
pip install windows-curses
```

## High-Level Architecture

### Core Components

**Game Flow:**
- `pyholdem.api.game.start()` - Entry point that creates a Game instance and starts simulation
- `pyholdem.core.game.Game` - Manages tables and player registration
- `pyholdem.core.table.Table` - Represents a poker table with seats, players, community cards
- `pyholdem.core.dealer.Dealer` - Controls game progression (dealing cards, managing rounds, evaluating hands)
- `pyholdem.core.round.Round` - Manages betting logic for a single street (preflop, flop, turn, river)

**Player/Bot Implementation:**
- `pyholdem.api.client.Client` - Abstract base class for implementing bot players
- `pyholdem.examples.call_station.CallStation` - Example bot that always calls/checks
- `pyholdem.examples.console_client.ConsoleClient` - Interactive human player

**Messaging System:**
- `pyholdem.utils.message.Dispatcher` - Pub/sub message dispatcher for game events
- `pyholdem.utils.message.Message` - Event messages (GAME_START, HAND_START, ASK_ACTION, etc.)
- Players receive messages via `received_message()` which routes to callback methods

**Card Representation:**
- `pyholdem.core.card.Card` - Cards represented as 32-bit integers using Cactus Kev's algorithm
  - Format: `xxxbbbbb bbbbbbbb cdhsrrrr xxpppppp`
  - Supports efficient equity calculations and hand evaluation

**Hand Evaluation:**
- `pyholdem.utils.evaluator.Evaluator` - Evaluates hand strength using lookup tables
- `pyholdem.utils.lookup.LookupTable` - Pre-computed lookup tables for fast hand ranking
- Returns rank 1-7462 (lower is better)

**Analysis Tools:**
- `pyholdem.utils.analysor.Analysor` - Static methods for hand analysis:
  - `get_preflop_equity()` - Preflop equity from lookup table
  - `calc_prwin()` - Monte Carlo win probability
  - `calc_versus_prwin()` - Heads-up win probability by enumeration
  - `calc_hand_potential()` - Hand potential analysis
- `pyholdem.utils.monte_carlo.Simulation` - Monte Carlo simulation engine

**Configuration:**
- `pyholdem.utils.config.Config` - Loads settings from `data/config.json`
- Controls: blind size, stack size, number of hands, fixed card dealing for testing

### Message-Based Event Flow

The game uses an event-driven architecture:

1. Game starts → `GAME_START` broadcast to all players
2. Hand starts → `HAND_START` broadcast
3. Hole cards dealt → `DEAL_HOLECARD` sent to each player privately
4. Round starts → `ROUND_START` broadcast (preflop, flop, turn, river)
5. Player action requested → `ASK_ACTION` sent to specific player (synchronous, expects response)
6. Player takes action → `NOTIFY_ACTION` broadcast to all
7. Showdown → `SHOW_DOWN` broadcast
8. Hand ends → `HAND_FINISH` broadcast
9. Player eliminated → `PLAYER_OUT` broadcast
10. Game ends → `GAME_CLOSE` broadcast

### Implementing a Bot

To create a bot, inherit from `pyholdem.api.client.Client` and implement:

```python
class MyBot(Client):
    def ask_action(self, context, hero, options):
        # Required: Return action decision when asked
        # context: Context object with game state
        # hero: dict with player info (hole_card, stack, position, paid_amount, last_action)
        # options: list of available actions with amounts
        return {"action": "CALL", "amount": 20}

    # Optional callbacks:
    def game_start(self, blind, player_data): pass
    def game_close(self, hands_played, players): pass
    def hand_start(self, table, hand, players): pass
    def hand_finish(self, hand, winners): pass
    def round_start(self, street, community): pass
    def player_taken_action(self, name, action): pass
    def show_down(self, player, hole, board, hand): pass
    def player_registered(self, table, player): pass
    def hole_cards_dealed(self, player, cards): pass
    def player_out(self, table, player): pass
```

The `Context` object provides methods to query game state:
- `is_headsup()` - Check if 2 players remaining
- `get_player_stack(uuid)` - Get player's stack
- `get_player_pots(uuid)` - Get player's bet amount
- `get_player_position(uuid)` - Get player position
- `get_total_pot()` - Get current pot size
- `get_current_street()` - Get current street
- `get_community_cards()` - Get community cards

### Betting Round Logic

The `Round` class enforces poker betting rules:
- Tracks `max_bet_amount` and `max_raised_amount` for the round
- Handles "full bet" rule for incomplete all-in raises
- Pseudo-raises (insufficient all-ins) are tracked and can combine to re-open betting
- Big blind special handling on preflop (can check if no raises)

### Position Mapping

`Table.POSITION_MAP` defines position labels for 2-9 players:
- 2 players: BTN, BB
- 3 players: BTN, SB, BB
- 4+ players: BTN, SB, BB, UTG, (+UTG_1, +UTG_2), HJ, CO

### Data Files

- `data/config.json` - Game configuration
- `data/preflop_equity.json` - Pre-computed preflop equities
- `data/preflop.xlsx` - Preflop action ranges by position

### Windows Compatibility

For Windows TUI/console clients, install:
```bash
pip install windows-curses
```