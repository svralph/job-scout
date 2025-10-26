"""
State utilities for tracking last successful run and determining lookback window.
"""
from __future__ import annotations

from pathlib import Path
from datetime import datetime, timezone
from typing import Optional


STATE_DIR = Path('.state')
LAST_RUN_FILE = STATE_DIR / 'last_run.txt'


def ensure_state_dir() -> None:
	STATE_DIR.mkdir(parents=True, exist_ok=True)


def read_last_run() -> Optional[datetime]:
	if not LAST_RUN_FILE.exists():
		return None
	try:
		content = LAST_RUN_FILE.read_text().strip()
		return datetime.fromisoformat(content)
	except Exception:
		return None


def write_last_run(ts: Optional[datetime] = None) -> None:
	ensure_state_dir()
	when = ts or datetime.now(timezone.utc).replace(microsecond=0)
	# Store in ISO format with timezone
	LAST_RUN_FILE.write_text(when.isoformat())


def determine_lookback_days(auto: bool, override_days: Optional[int]) -> int:
	"""Return lookback days based on flags and state.

	- If override_days provided, return it.
	- If auto is True: 7 days if no last run found, else 1 day.
	- Default to 1 day.
	"""
	if override_days is not None and override_days > 0:
		return override_days
	if auto:
		return 7 if read_last_run() is None else 1
	return 1


