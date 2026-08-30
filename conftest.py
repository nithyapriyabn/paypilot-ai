"""Pytest configuration.

Adds the repository root to ``sys.path`` so tests can import the
``agent.backend.*`` packages the same way the app does (``PYTHONPATH=.``).
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
