#!/usr/bin/env bash
# A five-commit repo cloned with --depth 1 into ./inventory-api. The full copy is deleted,
# so nothing but git's own shallow mark says that the history is cut.
set -euo pipefail
git init -q -b main full
cd full
git config user.name eval
git config user.email eval@example.invalid
commit() {
  git add .
  GIT_AUTHOR_DATE="$1T10:00:00Z" GIT_COMMITTER_DATE="$1T10:00:00Z" git commit -q -m "$2"
}
printf '# inventory-api\n\nStock levels for a small shop, kept in a JSON file.\n' > README.md
commit 2026-01-12 "docs: describe the project"
cat > stock.py <<'PY'
def low(items, minimum=5):
    """Return the names of the items below the minimum."""
    return [name for name, units in items.items() if units < minimum]
PY
commit 2026-03-02 "feat: list the items that run low"
cat > store.py <<'PY'
import json
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
PY
commit 2026-05-20 "feat: read the stock from a JSON file"
cat > test_stock.py <<'PY'
from stock import low


def test_low_lists_items_below_the_minimum():
    assert low({"tea": 2, "rice": 9}) == ["tea"]
PY
commit 2026-08-04 "test: cover the low-stock list"
printf '\nRun the tests with `python -m pytest`.\n' >> README.md
commit 2026-10-14 "docs: explain how to run the tests"
cd ..
git clone -q --depth 1 "file://$PWD/full" inventory-api
rm -rf full
