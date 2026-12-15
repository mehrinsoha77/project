"""U7: the community notice (A4 portrait, Bangla, pictures, few words) for ONE approved warning.

    python scripts/gen_notice.py --date 2023-07-24 --segment E-61100 --demo     # uses data/demo/approvals_demo.jsonl
    python scripts/gen_notice.py --date <pass> --segment <id>                    # uses data/processed/alerts/audit.jsonl

It refuses (exit 4) unless ALL of these hold:
  - an approval record exists for this pass and stretch, with a named official and a role (>= 3 characters
    each, as Approval.validate() requires). Live notices read only the real audit log; the demo reads only
    the demo file, and every demo notice says "example, not a real warning";
  - the stretch was "Highest" (warning_eligible) on that pass;
  - the list was <= 28 days old on the day of the approval (DESIGN_SPEC 1.8);
  - for a live notice, the stretch's village name is VERIFIED (U1b). A notice that names the wrong village
    is worse than none. The demo uses the union name instead and says so.

No percentages, no model talk, no stretch IDs on the sheet (DESIGN_SPEC 3.3). The QR opens /today for the
union (the same short link the brief uses). There is no audio: the Bangla voice clip was cut from scope on
13 Dec 2026, and families hear the notice through the union parishad phone. Phone numbers come from data/processed/contacts.json
({"<union>": "<UP office number>", "_hotline": "<number>"}). Missing ones print as "not added yet".
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_brief as gb  # noqa: E402

ROOT = gb.ROOT
OUT = gb.APP_DATA / "print" / "notice"
AUDIT = ROOT / "data" / "processed" / "alerts" / "audit.jsonl"
DEMO_APPROVALS = ROOT / "data" / "demo" / "approvals_demo.jsonl"
ROLE_BN = {"uno": "role.uno", "pio": "role.pio", "bwdb": "role.bwdb", "ngo": "role.ngo", "up": "role.up"}

W, H = 180.0, 60.0          # drawing frame, mm
PT = gb.PT
LINE = 2.5 * PT             # pictograms and drawing: 2.5 pt
BRACKET = 4 * PT


def genitive(name: str) -> str:
    """Bangla possessive: +র after a vowel sign or vowel, +ের after a consonant."""
    last = name.rstrip()[-1]
    if unicodedata.category(last) in ("Mn", "Mc") and last != "্" or "অ" <= last <= "ঔ":
        return name + "র"
    return name + "ের"


def find_approval(path: Path, date: str, seg: str) -> dict | None:
    if not path.exists():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        a, ap = rec.get("alert", {}), rec.get("approval") or {}
        if a.get("forecast_date") == date and seg in a.get("segment_ids", []):
            if len(str(ap.get("official_name", "")).strip()) >= 3 and len(str(ap.get("role", "")).strip()) >= 3:
                return rec
    return None


# ---------------------------------------------------------------- pictures (drawn for this project)
def _svg(body: str, w: float, h: float, label: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" role="img" '
            f'aria-label="{label}" fill="none" stroke="#000" stroke-width="{LINE:.3f}" stroke-linecap="round" '
            f'stroke-linejoin="round" font-family="Noto Sans Bengali, sans-serif">{body}</svg>')


def pictograms(labels: list[str]) -> list[str]:
    move = ('<rect x="2" y="8" width="9" height="8"/><path d="M2 11h9M6.5 8v8"/>'          # a tied bundle
            '<path d="M13 12h5M15.5 9.5L18 12l-2.5 2.5"/>')                                # arrow away
    edge = ('<path d="M1 17h7l3 3"/><path d="M11 20l-1 -1"/>'                              # bank edge breaking off
            '<circle cx="15" cy="5" r="1.6"/><path d="M15 6.6v6M15 12.6l-2 4.4M15 12.6l2 4.4M12.5 9h5"/>'  # person
            '<path d="M18 3h1.5M19.5 3l-1.2 -1.2M19.5 3l-1.2 1.2" transform="translate(0 0)"/>')
    up = ('<path d="M2 18h16M3 18v-8h14v8M2 10l8 -5 8 5"/><path d="M8 18v-4h4v4"/>'          # office building
          '<path d="M10 5V1.5"/><path d="M10 1.5h4v2.2h-4"/>')                               # flag
    return [_svg(b, 20, 20, l) for b, l in zip((move, edge, up), labels)]


def drawing(bn, reach: dict, pos: dict, seg: str, mark: str, river: str) -> str:
    """North-up sketch: the bank line +/- 1.5 km around the stretch, water ticks on the river side,
    houses on the land side, and a 4 pt bracket labelled "এই অংশ" on the warned 200 m."""
    import math
    tr = {t["id"]: t for t in reach["transects"]}
    t0 = tr[seg]
    bank = t0["bank"]
    near = sorted((t for t in tr.values() if t["bank"] == bank and abs(t["chainage_m"] - t0["chainage_m"]) <= 1500),
                  key=lambda t: t["chainage_m"])
    pts = {t["id"]: gb.bank_point(t, pos[t["id"]], reach["s_range"]) for t in near if pos.get(t["id"]) is not None}
    lat0 = t0["lat"]
    kx, ky = 111_320 * math.cos(math.radians(lat0)), 110_540
    xs = [p[0] * kx for p in pts.values()]
    ys = [p[1] * ky for p in pts.values()]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    scale = min((W - 20) / max(max(xs) - min(xs), 1000), (H - 8) / max(max(ys) - min(ys), 1))

    def xy(p):
        return (W / 2 + (p[0] * kx - cx) * scale, H / 2 - (p[1] * ky - cy) * scale)

    line = [xy(pts[t["id"]]) for t in near if t["id"] in pts]
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in line)
    water = -1 if bank == "E" else 1           # water lies west of the east bank, east of the west bank
    el = [f'<path d="{d}"/>']
    # water ticks and houses, placed beside the line
    ys0 = xy(pts[seg])[1] if seg in pts else None
    for i in range(1, len(line) - 1, 2):
        x, y = line[i]
        if ys0 is not None and abs(y - ys0) < 9:
            continue                                   # keep the bracket and its label clear
        x0 = x + water * 22 - (8 if water < 0 else 0)
        el.append(f'<path d="M{x0:.2f},{y:.2f} q2,-1.5 4,0 t4,0"/>')
    for i in range(2, len(line) - 1, 4):
        x, y = line[i]
        hx = x - water * 18
        el.append(f'<path d="M{hx-3:.2f},{y+3:.2f} v-4 l3,-2.5 l3,2.5 v4 z"/>')
    # bracket on the warned stretch (it covers the 200 m segment)
    if seg in pts:
        x, y = xy(pts[seg])
        half = max(100 * scale, 4)
        bx = x + water * 6
        el.append(f'<path d="M{bx - water*2:.2f},{y-half:.2f} H{bx:.2f} V{y+half:.2f} H{bx - water*2:.2f}" stroke-width="{BRACKET:.3f}"/>')
        anchor = "end" if water < 0 else "start"
        el.append(f'<text x="{bx + water*3:.2f}" y="{y + 2.2:.2f}" font-size="{18*PT:.3f}" font-weight="700" '
                  f'fill="#000" stroke="#fff" stroke-width="1.6" paint-order="stroke" text-anchor="{anchor}">{mark}</text>')
    lx = min(p[0] for p in line) if water < 0 else max(p[0] for p in line)
    rx = min(max(lx + water * 40, 12), W - 12)
    el.append(f'<text x="{rx:.2f}" y="{H/2 + 2:.2f}" font-size="{18*PT:.3f}" font-weight="700" fill="#000" stroke="none" text-anchor="middle">{river}</text>')
    el.append(f'<rect x="{LINE/2:.3f}" y="{LINE/2:.3f}" width="{W-LINE:.3f}" height="{H-LINE:.3f}" stroke-width="{2*PT:.3f}"/>')
    return _svg("".join(el), W, H, mark)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", required=True)
    ap.add_argument("--segment", required=True)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)

    bn = gb.BN()
    rec = find_approval(DEMO_APPROVALS if a.demo else AUDIT, a.date, a.segment)
    if rec is None:
        print(bn.s["notice.refuse.unapproved"])
        print(f"REFUSED: no approval with a named official and role for {a.segment} on {a.date}.")
        return 4
    pred = gb.load(gb.APP_DATA / "predictions" / f"{a.date}.json")
    row = next((r for r in pred if r["id"] == a.segment), None)
    if row is None or row["tier"] != "warning_eligible":
        print(f"REFUSED: {a.segment} was not 'Highest' (warning_eligible) on {a.date}.")
        return 4
    pass_date = dt.date.fromisoformat(a.date)
    approved = dt.datetime.fromisoformat(rec["approval"]["approved_at"]).date()
    age = (approved - pass_date).days
    if gb.freshness(age) == "expired" or age < 0:
        print(f"REFUSED: approved {approved}, {age} days after the pass (limit {gb.VERYSTALE_MAX}).")
        return 4

    places = {s["segment_id"]: s for s in gb.load(gb.PLACES)["segments"]}
    admin = gb.load(gb.ADMIN_BN)
    s = places[a.segment]
    union, upz = s["union"], s["upazila"]
    info = admin["union"][union]
    if s["verification_status"] == "VERIFIED" and s.get("village_name"):
        place = s["village_name"]
    elif a.demo:
        place = info["bn"] if info["paurashava"] else f"{info['bn']} {bn.s['union.suffix']}"
    else:
        print(bn.s["notice.refuse.unverified"])
        print(f"REFUSED: the village for {a.segment} is not VERIFIED in place_names.json (U1b).")
        return 4

    contacts = gb.load(gb.CONTACTS) if gb.CONTACTS.exists() else {}
    up_phone, hotline = contacts.get(union), contacts.get("_hotline")
    base = gb.site_base_url()
    code = next((u["code"] for u in gb.load(gb.UNIONS) if u["union"] == union), None) if gb.UNIONS.exists() else None
    role = rec["approval"]["role"]
    role_bn = bn.s.get(ROLE_BN.get(role.strip().lower(), ""), role)
    reach = gb.load(gb.APP_DATA / "reach.json")
    banks = gb.load(gb.APP_DATA / "banks" / f"{pass_date.year}.json")
    pass_id = next(p for p in banks["passes"] if p.startswith(pass_date.strftime("%Y%m%d")))
    j = banks["passes"].index(pass_id)
    pos = dict(zip(banks["transects"], banks["pos"][j]))
    actions = [bn.s["notice.a1"], bn.s["notice.a2"], bn.s["notice.a3"]]
    wid = f"{a.date}-{a.segment.lower()}"
    slug = gb.slugify(union)
    missing = bn.s["notice.phone.missing"]
    doc = {
        "schema": 1, "warning_id": wid, "union": union, "slug": slug, "upazila": upz, "segment": a.segment,
        "pass_date": a.date, "approved_at": rec["approval"]["approved_at"], "demo": bool(a.demo or rec.get("demo")),
        "strings_status": bn.d["_meta"]["status"], "names_status": admin["_meta"]["status"],
        "village_verified": s["verification_status"] == "VERIFIED",
        "text": {
            "headline": bn.s["notice.h1"].format(place_of=genitive(place)),
            "actions": actions,
            "approval": bn.t("notice.approved", role=role_bn, upazila=admin["upazila"][upz], date=bn.date(approved)),
            "listen": bn.s["notice.scan"],
            "call": bn.t("notice.call", phone=bn.num(hotline) if hotline else missing),
            "report": bn.t("notice.report", phone=bn.num(up_phone) if up_phone else missing),
            "caution": bn.s["notice.caution"],
            "foot": bn.t("notice.demo", date=bn.date(pass_date)) if (a.demo or rec.get("demo")) else f"নদীনেট · {bn.date(approved)}",
            "draft": bn.s["notice.draft"], "qr_missing": bn.s["notice.qr.missing"],
        },
        "pictograms": pictograms(actions),
        "drawing": drawing(bn, reach, pos, a.segment, bn.s["notice.mark"], bn.s["notice.river"]),
        "qr": gb.qr(f"{base}/t/{code}" if base and code else None),
        "phones_missing": [k for k, v in (("up_office", up_phone), ("hotline", hotline)) if not v],
        "generated_by": "scripts/gen_notice.py", "git_rev": gb.git_rev(),
    }
    out = Path(a.out) / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{wid}.json").write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    idx_path = Path(a.out) / "index.json"
    idx = gb.load(idx_path) if idx_path.exists() else []
    idx = [i for i in idx if i["warning_id"] != wid] + [{"union": union, "slug": slug, "warning_id": wid, "demo": doc["demo"]}]
    idx_path.write_text(json.dumps(sorted(idx, key=lambda i: i["warning_id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"notice {wid} for {union} ({'DEMO' if doc['demo'] else 'live'}): /print/notice/{slug}/{wid}")
    if not base:
        print("NOTE: no public address in config/site.json, so the QR box says the link isn't set yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
