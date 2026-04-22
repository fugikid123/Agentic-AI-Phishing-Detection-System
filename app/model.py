"""
Legacy Model Module - Backward Compatibility

This module provides backward compatibility with the old model interface.
The actual AI logic is now in email_analyzer.py for better organization.
"""

from .email_analyzer import (
    analyzer, load_weights, feature_vector, score, explain, update_weights,
    MODEL, FEATURES, DEFAULT_MODEL, LEARNING_RATE
)

# All functions are now imported from email_analyzer.py
# This file maintains backward compatibility