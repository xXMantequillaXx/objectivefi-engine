"""Mainstream news source aggregators"""

from .reuters import ReutersAggregator
from .bloomberg import BloombergAggregator
from .cnbc import CNBCAggregator
from .marketwatch import MarketWatchAggregator
from .wsj import WSJAggregator
from .bbc import BBCAggregator
from .guardian import GuardianAggregator
from .cnn import CNNAggregator
from .fox import FoxAggregator

__all__ = [
    "ReutersAggregator",
    "BloombergAggregator",
    "CNBCAggregator",
    "MarketWatchAggregator",
    "WSJAggregator",
    "BBCAggregator",
    "GuardianAggregator",
    "CNNAggregator",
    "FoxAggregator",
]