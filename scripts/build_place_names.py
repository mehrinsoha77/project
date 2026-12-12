"""U1: union and upazila for each of the 871 bank stretches (U1b village ranges start empty).

For each transect, the point 300 m landward of its typical bank position is located in the
geoBoundaries ADM4 (union) and ADM3 (upazila) polygons. The typical bank position is the median of
``bank_pos_m`` over the 2023-2025 passes (falling back to all years), so a char union in the river
isn't picked for a mainland bank.

    python scripts/build_place_names.py --adm4 <ADM4.geojson> --adm3 <ADM3.geojson>

Boundaries: geoBoundaries gbOpen BGD ADM3/ADM4 (source: Bangladesh Bureau of Statistics, OCHA ROAP),
licence CC BY 3.0 IGO. Download the *_simplified.geojson files from
https://github.com/wmgeolab/geoBoundaries (releaseData/gbOpen/BGD/).

Output: data/processed/place_names.json. Every village field starts as null and every record as
UNVERIFIED; U1b fills village ranges from the native speaker's sheet (scripts/import_village_ranges.py).
Re-running keeps any VERIFIED village data already in the file.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data" / "processed" / "place_names.json"
LANDWARD_OFFSET_M = 300.0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--adm4", required=True)
    ap.add_argument("--adm3", required=True)
    a = ap.parse_args()

    import geopandas as gpd
    import numpy as np
    from shapely.geometry import Point

    from src.banks.bank_position import load_positions
    from src.geo import to_lonlat

    tr = gpd.read_file(ROOT / "data" / "processed" / "transects" / "transects.geojson")
    pos = load_positions()[["transect_id", "date", "bank_pos_m"]]
    recent = pos[pos["date"].dt.year >= 2023].groupby("transect_id")["bank_pos_m"].median()
    allyrs = pos.groupby("transect_id")["bank_pos_m"].median()
    b = tr["transect_id"].map(recent).fillna(tr["transect_id"].map(allyrs)).fillna(0.0).to_numpy()
    x = tr["x0"].to_numpy() + (b + LANDWARD_OFFSET_M) * tr["nx"].to_numpy()
    y = tr["y0"].to_numpy() + (b + LANDWARD_OFFSET_M) * tr["ny"].to_numpy()
    lon, lat = to_lonlat(x, y)
    pts = gpd.GeoDataFrame(tr[["transect_id", "bank", "chainage_m"]].copy(),
                           geometry=[Point(xy) for xy in zip(lon, lat)], crs="EPSG:4326")

    adm4 = gpd.read_file(a.adm4)[["shapeName", "geometry"]].rename(columns={"shapeName": "union"})
    adm3 = gpd.read_file(a.adm3)[["shapeName", "geometry"]].rename(columns={"shapeName": "upazila"})
    j = gpd.sjoin(pts, adm4, how="left", predicate="within").drop(columns="index_right")
    j = gpd.sjoin(j, adm3, how="left", predicate="within").drop(columns="index_right")
    j = j[~j.index.duplicated(keep="first")]

    old = {}
    if OUT.exists():
        old = {r["segment_id"]: r for r in json.loads(OUT.read_text())["segments"]}
    segs = []
    for r in j.sort_values(["bank", "chainage_m"]).itertuples():
        prev = old.get(r.transect_id, {})
        keep = prev.get("verification_status") == "VERIFIED"
        segs.append({
            "segment_id": r.transect_id,
            "bank": r.bank,
            "km": round(float(r.chainage_m) / 1000.0, 1),
            "union": None if not isinstance(r.union, str) else r.union,
            "upazila": None if not isinstance(r.upazila, str) else r.upazila,
            "lon": round(float(r.geometry.x), 5),
            "lat": round(float(r.geometry.y), 5),
            "village_range_start_km": prev.get("village_range_start_km") if keep else None,
            "village_range_end_km": prev.get("village_range_end_km") if keep else None,
            "village_name": prev.get("village_name") if keep else None,
            "verification_status": "VERIFIED" if keep else "UNVERIFIED",
        })
    out = {
        "source": "geoBoundaries gbOpen BGD ADM3/ADM4 (BBS, OCHA ROAP), CC BY 3.0 IGO",
        "method": f"point {LANDWARD_OFFSET_M:.0f} m landward of the median 2023-2025 bank position",
        "union_check": "U1 gate: a native speaker checks 30 random segments; >= 28 must be right",
        "segments": segs,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    n_u = sum(s["union"] is not None for s in segs)
    print(f"{len(segs)} segments; union found for {n_u}; unions: {len({s['union'] for s in segs if s['union']})}")


if __name__ == "__main__":
    main()
