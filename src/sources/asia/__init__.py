"""Asia Pacific news sources"""

from .nikkei import NikkeiAggregator
from .japantimes import JapanTimesAggregator
from .scmp import SCMPAggregator
from .economic_times import EconomicTimesAggregator
from .cna import CNAAggregator
from .afr import AFRAggregator

__all__ = [
    "NikkeiAggregator",
    "JapanTimesAggregator", 
    "SCMPAggregator",
    "EconomicTimesAggregator",
    "CNAAggregator",
    "AFRAggregator",
]