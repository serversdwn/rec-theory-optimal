"""
Loader module for HRC JSON solver exports.

This module handles:
- Loading raw JSON node files from HRC exports
- Normalizing them into a unified internal format
- Storing compiled data for API consumption
"""

from .parse import load_raw_nodes
from .normalize import normalize_nodes

__all__ = ['load_raw_nodes', 'normalize_nodes']
