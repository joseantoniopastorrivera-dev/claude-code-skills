import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/music-library-organizer/scripts"
sys.path.insert(0, str(SCRIPTS))


@pytest.fixture
def run():
    """Runs a script as Claude does: another process, its output read through a pipe."""
    def _run(script, *args, ok=True):
        env = {k: v for k, v in os.environ.items() if k != "MLO_LANG"}
        result = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                                capture_output=True, text=True, encoding="utf-8", env=env)
        assert not ok or result.returncode == 0, result.stderr
        return result
    return _run


@pytest.fixture
def report(run):
    """Runs both phases on a library and returns the rows of the CSV files, by name."""
    def _report(root, lang="en"):
        texts = [run(script, root, "--lang", lang).stdout for script in ("inventory.py", "duplicates.py")]
        rows = {}
        for path in (root / "_mlo" / "output").glob("*.csv"):
            with open(path, encoding="utf-8-sig", newline="") as f:
                rows[path.stem] = list(csv.DictReader(f, delimiter=";"))
        return "".join(texts), rows
    return _report
