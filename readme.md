# neholdem

**Texas Hold'em Poker Simulation Framework - Nash Equilibrium Edition**

neholdem is a comprehensive Python framework for Texas Hold'em poker simulation, bot development, and hand analysis.

## Features

- **Complete Game Engine**: Full implementation of Texas Hold'em rules including preflop, flop, turn, and river betting rounds
- **Bot Development Framework**: Easy-to-use abstract base class for implementing custom poker bots
- **Event-Driven Architecture**: Message-based pub/sub system for game events
- **Hand Analysis Tools**: Monte Carlo simulation, equity calculation, and hand strength evaluation
- **Preflop Ranges**: Configurable preflop action ranges based on position
- **Fast Hand Evaluation**: Efficient 32-bit card representation using Cactus Kev's algorithm
- **Multiple Client Types**: Console, TUI, and programmatic bot interfaces
- **Extensible Design**: Clean separation between API, core engine, and utilities

## Installation

### Prerequisites

- Python 3.8 or higher
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Install with uv (Recommended)

```bash
# Install the package in development mode
uv pip install -e .

# Or install with dev dependencies
uv pip install -e ".[dev]"
```

### Install with pip

```bash
pip install -e .
```

### Windows Users

For console/TUI clients on Windows, install curses support:

```bash
pip install windows-curses
```

## Quick Start

### Run a Demo Game

```bash
# Using Python module
python -m neholdem

# Or using the CLI command (after installation)
neholdem

# Or run the main script directly
python main.py
```

### Implement Your First Bot

Create a simple bot that always calls:

```python
from neholdem import Client

class MyBot(Client):
    def ask_action(self, context, hero, options):
        # Always call (or check if available)
        for option in options:
            if option['name'] in ['CALL', 'CHECK']:
                return option
        # If can't call/check, fold
        return {'name': 'FOLD', 'amount': 0}

# Run the game
from neholdem import start
from neholdem.examples.call_station import CallStation

my_bot = MyBot('my_bot')
opponent = CallStation('opponent')
start([my_bot, opponent])
```

## Documentation

### Bot Implementation

To create a poker bot, inherit from `neholdem.Client` and implement the following methods:

#### Required Methods

```python
from neholdem import Client

class MyBot(Client):
    def ask_action(self, context, hero, options):
        """
        Called when it's your turn to act.

        Args:
            context: Context object with game state info
            hero: Dict with your player info (stack, position, hole_card, etc.)
            options: List of available actions with amounts

        Returns:
            Dict with 'name' (FOLD/CALL/CHECK/RAISE) and 'amount'
        """
        # Your decision logic here
        return {'name': 'CALL', 'amount': 20}
```

#### Optional Callback Methods

```python
    def game_start(self, blind, player_data):
        """Called when the game starts."""

    def game_close(self, hands_played, players):
        """Called when the game ends."""

    def hand_start(self, table, hand, players):
        """Called at the start of each hand."""

    def hand_finish(self, hand, winners):
        """Called when a hand finishes."""

    def round_start(self, street, community):
        """Called at the start of each betting round."""

    def player_taken_action(self, name, action):
        """Called when another player takes an action."""

    def show_down(self, player, hole, board, hand):
        """Called at showdown."""

    def player_registered(self, table, player):
        """Called when you join a table."""

    def hole_cards_dealed(self, player, cards):
        """Called when you receive hole cards."""

    def player_out(self, table, player):
        """Called when a player is eliminated."""
```

### Context API

The `Context` object provides methods to query game state:

```python
# Game state
context.is_headsup()              # Check if 2 players remain
context.get_current_street()      # Get current street (PREFLOP, FLOP, TURN, RIVER)
context.get_community_cards()     # Get community cards
context.get_total_pot()          # Get current pot size

# Player info (by uuid)
context.get_player_stack(uuid)   # Get player's stack
context.get_player_pots(uuid)    # Get player's bet amount
context.get_player_position(uuid) # Get player position (BTN, SB, BB, UTG, etc.)
```

### Hand Analysis

Use the `Analysor` class for hand analysis:

```python
from neholdem.utils.analysor import Analysor
from neholdem.core.card import Card

# Create cards from notation
hole_cards = [Card.from_str('As'), Card.from_str('Kh')]
community = [Card.from_str('Ah'), Card.from_str('Kd'), Card.from_str('7s')]

# Calculate preflop equity (lookup table)
equity = Analysor.get_preflop_equity(hole_cards)

# Calculate hand strength (1-7462, lower is better)
rank = Analysor.calc_hand_rank(hole_cards, community)

# Calculate win probability via Monte Carlo
win_rate = Analysor.calc_prwin(hole_cards, community, opp_amount=2, max_iter=10000)

# Heads-up win probability by enumeration
vs_win_rate = Analysor.calc_versus_prwin(hole_cards, community)

# Hand potential analysis
potential = Analysor.calc_hand_potential(hole_cards, community)

# Hand type classification
hand_class = Analysor.get_rank_class(rank)  # Returns: THREE_OF_A_KIND, STRAIGHT, etc.

# Drawing hand detection
Analysor.is_flush_draw(hole_cards, community)
Analysor.is_open_straight_draw(hole_cards, community)
Analysor.is_inside_straight_draw(hole_cards, community)
Analysor.has_overcards(hole_cards, community)
Analysor.has_hidden_set(hole_cards, community)
```

### Preflop Ranges

Configure preflop action ranges by editing `data/preflop.xlsx`:

```python
from neholdem.api.range import Range

# Get action suggestion based on preflop range
action = Range.action_for_hand('AKs')  # Returns: RAISE, CALL, or FOLD
```

### Card Representation

Cards are represented as 32-bit integers for efficient operations:

```python
from neholdem.core.card import Card

# Parse card notation
card = Card.from_str('As')  # Ace of spades

# Get card properties
card.to_char()     # Returns: 'As'
card.to_int()      # Returns integer representation
```

## Examples

The `neholdem.examples` module includes example implementations:

- **CallStation**: Always calls/checks (passive player)
- **ConsoleClient**: Interactive human player with console output
- **ConsoleClientTui**: Interactive human player with TUI interface

```python
from neholdem import start
from neholdem.examples.call_station import CallStation
from neholdem.examples.console_client import ConsoleClient

hero = ConsoleClient('hero', cheat=True)
bot1 = CallStation('bot1')
bot2 = CallStation('bot2')
start([hero, bot1, bot2])
```

## Testing

Run the test suite:

```bash
# Run all tests
uv run python -m unittest discover -s tests

# Run specific test file
uv run python -m unittest tests.core.test_table

# Run with verbose output
uv run python -m unittest discover -s tests -v
```

## Project Structure

```
neholdem/
├── neholdem/              # Main package
│   ├── api/              # Public API (Client, Context, Game)
│   ├── core/             # Core game engine (Table, Dealer, Round)
│   ├── utils/            # Utilities (Evaluator, Analysor, Monte Carlo)
│   ├── examples/         # Example implementations
│   └── data/             # Configuration and lookup tables
├── tests/                # Test suite
├── main.py              # Entry point
├── pyproject.toml       # Project configuration
└── README.md            # This file
```

## Configuration

Edit `data/config.json` to configure game settings:

```json
{
  "blind": 5,
  "stack": 2000,
  "number_of_hands": 100,
  "fixed_cards": false
}
```

## License

This project is licensed under the MIT License:

```
MIT License

Copyright (c) 2025 neholdem contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- Original framework: pyholdem
- Hand evaluation algorithm: [Cactus Kev's Poker Hand Evaluator](http://www.suffecool.net/poker/evaluator.html)
- Card representation and lookup tables inspired by various poker evaluation libraries

## Version History

- **0.1.0** - Initial release as neholdem (Nash Equilibrium edition)
- Forked from pyholdem with structural improvements and modern packaging

## Support

For issues, questions, or suggestions, please open an issue on the GitHub repository.
