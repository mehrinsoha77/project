"""Control stretches for F1 and F5, fixed before any bank position at these transects was opened.

Chosen from geometry only (transect coordinates in data/processed/transects/transects.geojson and the
bridge axis in src/banks/belt.py), never from bank positions or labels. See docs/VALIDATION.md, F1.

* Sirajganj town protection (west bank). Sirajganj town is at about 24.460 N, 89.705 E (Wikipedia,
  "Sirajganj"). The control is every west-bank transect whose baseline point lies between 24.4400 N and
  24.4800 N, i.e. the town's riverfront +-2.2 km: W-43300 ... W-47700 (23 transects, chainage 43.3-47.7 km).
  The exact extent of the hard point and town embankment wasn't found in a public source. This range may
  be NARROWED (never widened) from a BWDB drawing before the F1 run; any change is a commit before the run.
* Bangabandhu Bridge guide bunds. Every transect flagged ``near_bridge`` (within 1.5 km of the bridge
  axis, src/banks/transects.py): W-52300 ... W-53900 (9) and E-54700 ... E-57300 (14).
"""
from __future__ import annotations


def _range(bank: str, start: int, end: int, step: int = 200) -> list[str]:
    return [f"{bank}-{c:05d}" for c in range(start, end + 1, step)]


SIRAJGANJ_TOWN = _range("W", 43300, 47700)
BRIDGE_GUIDE_BUNDS = _range("W", 52300, 53900) + _range("E", 54700, 57300)
CONTROL_STRETCHES = {
    "sirajganj_town_protection": SIRAJGANJ_TOWN,
    "bangabandhu_bridge_guide_bunds": BRIDGE_GUIDE_BUNDS,
}
CONTROL_IDS = frozenset(SIRAJGANJ_TOWN + BRIDGE_GUIDE_BUNDS)
