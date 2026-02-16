"""Utility functions."""

import os


def ensure_dirs(dirs):
    """Create multiple directories if they don't exist."""
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def get_safe_filename(text):
    """Convert text to safe filename format."""
    return text.replace(" ", "_").lower()
