"""European news sources"""

from .ecb import ECBAggregator
from .handelsblatt import HandelsblattAggregator
from .lesechos import LesEchosAggregator
from .telegraph import TelegraphAggregator
from .independent import IndependentAggregator

__all__ = [
    "ECBAggregator",
    "HandelsblattAggregator",
    "LesEchosAggregator",
    "TelegraphAggregator",
    "IndependentAggregator",
]