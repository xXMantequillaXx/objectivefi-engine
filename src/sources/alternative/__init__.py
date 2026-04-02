"""Alternative/underground source aggregators"""

from .zerohedge import ZeroHedgeAggregator
from .hackernews import HackerNewsAggregator

__all__ = [
    "ZeroHedgeAggregator",
    "HackerNewsAggregator",
]