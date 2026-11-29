"""Test package tree for the repository."""

import sys
from pathlib import Path

# Add the ground-station server sources so ``from main import ...``,
# ``from recorder import ...`` etc. work when running tests from the repo root.
_SERVER = Path(__file__).resolve().parents[1] / "src" / "ground_station" / "server"
if str(_SERVER) not in sys.path:
    sys.path.insert(0, str(_SERVER))
