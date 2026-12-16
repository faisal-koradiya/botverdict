"""Promptfoo loads this file by path, so it only adds the project to the path and passes the call on."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from redteam.checks import get_assert  # noqa: F401
