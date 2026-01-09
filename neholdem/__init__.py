"""neholdem: Texas Hold'em poker simulation framework - Nash Equilibrium edition

This package provides a complete game engine for running poker simulations,
implementing bot players, and analyzing hand strengths.
"""

__version__ = "0.1.0"

# Public API - game entry point
from neholdem.api.game import start
from neholdem.api.client import Client
from neholdem.api.context import Context
from neholdem.api.constants import *

__all__ = ["start", "Client", "Context", "__version__"]
