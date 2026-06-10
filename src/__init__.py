"""Explainable AI quality inspection package."""

import sys


def configure_console_output():
    """Use UTF-8 output while retaining a fallback for unsupported characters."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


configure_console_output()
