"""U2: build the printed official brief (one per union) for one satellite pass.

    python scripts/gen_brief.py --date 2023-07-12 --demo            # demo: past data, "as of" pass + 2 days
    python scripts/gen_brief.py --date 2026-12-10                    # live: age measured from today (Asia/Dhaka)
    python scripts/gen_brief.py --date 2023-07-12 --demo --asof 2023-08-01   # check the stale and boxed states

Run it after every pass, once the export has written app/public/data/predictions/<date>.json. It writes
one JSON file per union to app/public/data/print/brief/<slug>.json plus index.json and unions.json.
The Next.js page app/src/app/print/brief/[union]/page.tsx renders them to A4 at build time; there is no
logic in the page beyond layout. Every Bangla word comes from app/i18n/bn.json and
data/processed/admin_names_bn.json, and every number from the data files.

Freshness (DESIGN_SPEC 1.8): age 0-14 days fresh; 15-24 a stale line; 25-28 a boxed warning;
> 28 the generator REFUSES (exit code 3) and writes nothing. The page repeats the same check in the
browser on the day it is printed, so an old page can't be printed as if it were current.

QR codes need the public web address: config/site.json (base_url), or NADINET_BASE_URL to override it.
Without it the brief prints a box saying the address isn't set, rather than a code that goes nowhere.
The union parishad phone number comes from data/processed/contacts.json ({"<union>": "<number>"});
it is missing until the team collects it, and the brief says so.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def site_base_url() -> str | None:
    """Public address for QR codes: NADINET_BASE_URL, else config/site.json (committed), else None."""
    env = os.environ.get("NADINET_BASE_URL", "").strip()
    if env:
        return env.rstrip("/")
    f = ROOT / "config" / "site.json"
    if f.exists():
        return (json.loads(f.read_text(encoding="utf-8")).get("base_url") or "").rstrip("/") or None
    return None
APP_DATA = ROOT / "app" / "public" / "data"
OUT = APP_DATA / "print" / "brief"
UNIONS = APP_DATA / "print" / "unions.json"
I18N = ROOT / "app" / "i18n"
PLACES = ROOT / "data" / "processed" / "place_names.json"
ADMIN_BN = ROOT / "data" / "processed" / "admin_names_bn.json"
CONTACTS = ROOT / "data" / "processed" / "contacts.json"

FRESH_MAX, STALE_MAX, VERYSTALE_MAX = 14, 24, 28      # days (DESIGN_SPEC 1.8)
NEXT_PASS_DAYS = 12                                    # the usual Sentinel-1 revisit on track 150
LISTED_TIERS = ("watch", "warning_eligible")           # the top 20; warning_eligible = "Highest"
# Rows are packed onto A4 sheets by estimated height (mm), measured in Chromium at 14 pt with line-height 1.5:
# a row is max(25.3, 8.6 + 7.4 x text lines). Text lines come from a greedy word-wrap with per-character
# widths fitted to Chromium's own wrapping of all 1,707 distinct place and reason strings in the 77 mm column
# (it never under-counts a line on that set). Budgets assume the worst case on paper: the demo/draft line AND
# the boxed very-stale warning (the live check can add it on the day it's printed).
# scripts/check_print.mjs is the gate that nothing is cut off.
ROW_MIN_MM, ROW_BASE_MM, LINE_MM = 25.3, 8.6, 7.4
WRAP_UNITS = 23.0
GLYPH_W = {"L": 1.0, "M": 0.35, "V": -0.6, "S": 0.3, "D": 0.8, "P": 0.7}   # letter, vowel sign, virama, space, digit, other
PAGE1_ROWS_MM, PAGEN_ROWS_MM = 100.0, 180.0
QR_MAX_BYTES = 42                                      # fits QR version 3 at ECC M (DESIGN_SPEC 3.1)

MAP_W, MAP_H = 56.0, 108.0                             # mm
PT = 0.3528                                            # mm per point
LINE = 2 * PT                                          # every printed line is >= 2 pt (U2)
DISC_D = 7.0                                           # mm
PAD_M = 1000.0                                         # extent padding around the listed places


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


class BN:
    """Bangla strings, digits and dates from app/i18n/bn.json."""

    def __init__(self) -> None:
        self.d = load(I18N / "bn.json")
        self.s = self.d["strings"]
        self.digits = self.d["digits"]
        self.months = self.d["months"]
        self.reasons = [(k, re.compile(v["pattern"]), v["text"]) for k, v in self.d["reasons"].items()]

    def num(self, x) -> str:
        return "".join(self.digits[int(c)] if c.isdigit() else c for c in str(x))

    def date(self, d: dt.date) -> str:
        return f"{self.num(d.day)} {self.months[d.month - 1]} {self.num(d.year)}"

    def t(self, key: str, **kw) -> str:
        return self.s[key].format(**{k: (self.num(v) if isinstance(v, (int, float)) else v) for k, v in kw.items()})

    def reason(self, text: str) -> str:
        """Translate one reason string; parts joined by '; ' are translated one by one."""
        out = []
        for part in text.split("; "):
            for _, pat, tmpl in self.reasons:
                m = pat.match(part)
                if m:
                    out.append(tmpl.format(**{k: self.num(v) for k, v in m.groupdict().items()}))
                    break
            else:
                raise ValueError(f"no Bangla template for reason part: {part!r} (add one to app/i18n/bn.json)")
        return "; ".join(out)


def _glyph(c: str) -> str:
    import unicodedata
    if c == "\u09cd":
        return "V"
    k = unicodedata.category(c)
    return "M" if k in ("Mn", "Mc") else "S" if k == "Zs" else "D" if k == "Nd" else "L" if k.startswith("L") else "P"


def text_lines(text: str) -> int:
    n, cur = 1, 0.0
    for w in text.split(" "):
        ww = sum(GLYPH_W[_glyph(c)] for c in w)
        if cur == 0:
            cur = ww
        elif cur + GLYPH_W["S"] + ww <= WRAP_UNITS:
            cur += GLYPH_W["S"] + ww
        else:
            n, cur = n + 1, ww
    return n


def row_mm(it: dict) -> float:
    lines = text_lines(it["place_bn"]) + text_lines(f"{it['tier_bn']} · {it['reason_bn']}")
    return max(ROW_MIN_MM, ROW_BASE_MM + LINE_MM * lines)


def paginate(items: list[dict]) -> list[list[dict]]:
    pages: list[list[dict]] = [[]]
    used, budget = 0.0, PAGE1_ROWS_MM
    for it in items:
        h = row_mm(it)
        if pages[-1] and used + h > budget:
            pages.append([])
            used, budget = 0.0, PAGEN_ROWS_MM
        pages[-1].append(it)
        used += h
    return pages


def freshness(age: int) -> str:
    if age <= FRESH_MAX:
        return "fresh"
    if age <= STALE_MAX:
        return "stale"
    if age <= VERYSTALE_MAX:
        return "verystale"
    return "expired"


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def union_codes(places: list[dict], path: Path = UNIONS) -> list[dict]:
    """Stable two-digit codes for short QR paths (/f/17, /t/17). Existing codes are never changed."""
    old = {u["union"]: u for u in load(path)} if path.exists() else {}
    first: dict[str, tuple] = {}
    for s in places:
        if s["union"]:
            key = (s["bank"] == "E", s["km"])
            first[s["union"]] = min(first.get(s["union"], key), key)
    used = {u["code"] for u in old.values()}
    out = list(old.values())
    nxt = 1
    for u in sorted(first, key=first.get):
        if u in old:
            continue
        while f"{nxt:02d}" in used:
            nxt += 1
        used.add(f"{nxt:02d}")
        out.append({"union": u, "code": f"{nxt:02d}", "slug": slugify(u)})
    return sorted(out, key=lambda u: u["code"])


# ---------------------------------------------------------------- map
def bank_point(t: dict, pos: float, s_range) -> tuple[float, float]:
    f = (pos - s_range[0]) / (s_range[1] - s_range[0])
    return (t["start"][0] + f * (t["end"][0] - t["start"][0]), t["start"][1] + f * (t["end"][1] - t["start"][1]))


def build_map(bn: BN, reach: dict, pos: dict, union_segs: list[dict], listed: list[dict]) -> str:
    """Inline SVG in mm: both bank lines at this pass, numbered discs, north mark, 1 km bar. Black only."""
    tr = {t["id"]: t for t in reach["transects"]}
    pts = {}
    for i, t in tr.items():
        if pos.get(i) is not None:
            pts[i] = bank_point(t, pos[i], reach["s_range"])
    seg_ll = {s["segment_id"]: (s["lon"], s["lat"]) for s in union_segs}

    def where(i):
        return pts.get(i) or seg_ll.get(i) or (tr[i]["lon"], tr[i]["lat"])

    focus = [where(p["id"]) for p in listed] if len(listed) >= 2 else [where(s["segment_id"]) for s in union_segs]
    lat0 = sum(p[1] for p in focus) / len(focus)
    kx = 111_320.0 * math.cos(math.radians(lat0))
    ky = 110_540.0
    xs = [p[0] * kx for p in focus]
    ys = [p[1] * ky for p in focus]
    x0, x1 = min(xs) - PAD_M, max(xs) + PAD_M
    y0, y1 = min(ys) - PAD_M, max(ys) + PAD_M
    inner_w, inner_h = MAP_W - 4, MAP_H - 24                       # room for labels top and bottom
    scale = min(inner_w / (x1 - x0), inner_h / (y1 - y0))          # mm per metre
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def xy(ll):
        return (MAP_W / 2 + (ll[0] * kx - cx) * scale, 12 + inner_h / 2 - (ll[1] * ky - cy) * scale)

    def inside(p, m=3):
        return -m <= p[0] <= MAP_W + m and -m <= p[1] <= MAP_H + m

    paths = []
    shown: dict[str, list[tuple[float, float]]] = {"W": [], "E": []}
    for bank in ("W", "E"):
        ids = sorted((t for t in tr.values() if t["bank"] == bank), key=lambda t: t["chainage_m"])
        run: list[str] = []
        for t in ids:
            p = pts.get(t["id"])
            q = xy(p) if p else None
            if q and inside(q, 20):
                run.append(f"{q[0]:.2f},{q[1]:.2f}")
                if inside(q, 0):
                    shown[bank].append(q)
            elif run:
                if len(run) > 1:
                    paths.append("M" + " L".join(run))
                run = []
        if len(run) > 1:
            paths.append("M" + " L".join(run))

    fs = 14 * PT
    el = [f'<clipPath id="c"><rect x="0" y="0" width="{MAP_W}" height="{MAP_H}"/></clipPath>',
          f'<rect x="{LINE/2:.3f}" y="{LINE/2:.3f}" width="{MAP_W-LINE:.3f}" height="{MAP_H-LINE:.3f}" fill="none" stroke="#000" stroke-width="{LINE:.3f}"/>',
          '<g clip-path="url(#c)">']
    for d in paths:
        el.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="{LINE:.3f}" stroke-linejoin="round"/>')
    br = [xy(p) for p in reach.get("bridge", [])]
    if br:
        bx, by = br[len(br) // 2]
        if 8 <= bx <= MAP_W - 8 and 20 <= by <= MAP_H - 20:      # only when it's clearly inside the frame
            d = "M" + " L".join(f"{p[0]:.2f},{p[1]:.2f}" for p in br)
            el.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="{2*LINE:.3f}" stroke-dasharray="2 1"/>')
            el.append(_label(bx, by + 6, bn.s["map.bridge"], fs))
    # discs (later ones nudged landward if they would overlap)
    placed: list[tuple[float, float]] = []
    for p in listed:
        x, y = xy(where(p["id"]))
        ax, ay = x, y
        side = -1 if p["id"].startswith("W") else 1
        while any(math.hypot(x - u, y - v) < DISC_D + 0.5 for u, v in placed):
            x += side * (DISC_D + 1)
        if (x, y) != (ax, ay):
            el.append(f'<line x1="{ax:.2f}" y1="{ay:.2f}" x2="{x:.2f}" y2="{y:.2f}" stroke="#000" stroke-width="{LINE:.3f}"/>')
        placed.append((x, y))
        r = DISC_D / 2
        if p["tier"] == "warning_eligible":
            el.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="#000"/>')
            col = "#fff"
        else:
            el.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r - LINE/2:.3f}" fill="#fff" stroke="#000" stroke-width="{LINE:.3f}"/>')
            col = "#000"
        el.append(f'<text x="{x:.2f}" y="{y + 14*PT*0.36:.2f}" font-size="{14*PT:.3f}" font-weight="700" '
                  f'text-anchor="middle" fill="{col}">{bn.num(p["n"])}</text>')
    el.append("</g>")
    # north mark and 1 km bar (top), bank labels (bottom), on white so the river line never runs through them
    el.append(f'<rect x="{LINE:.3f}" y="{LINE:.3f}" width="{max(1000 * scale, 13) + 5:.2f}" height="11.5" fill="#fff"/>')
    el.append(f'<rect x="{MAP_W - 17:.2f}" y="{LINE:.3f}" width="{17 - LINE:.2f}" height="11.5" fill="#fff"/>')
    el.append(f'<path d="M{MAP_W-6:.2f},10 L{MAP_W-6:.2f},3.5 M{MAP_W-8:.2f},5.8 L{MAP_W-6:.2f},3.5 L{MAP_W-4:.2f},5.8" '
              f'fill="none" stroke="#000" stroke-width="{LINE:.3f}"/>')
    el.append(f'<text x="{MAP_W-10:.2f}" y="8.5" font-size="{fs:.3f}" font-weight="700" text-anchor="end">{bn.s["map.north"]}</text>')
    km = 1000 * scale
    el.append(f'<path d="M3,9 L{3+km:.2f},9 M3,7 L3,11 M{3+km:.2f},7 L{3+km:.2f},11" fill="none" stroke="#000" stroke-width="{LINE:.3f}"/>')
    el.append(f'<text x="3" y="5.6" font-size="{fs:.3f}">{bn.s["map.km"]}</text>')
    # label only the banks drawn in this frame, and say which side is the river
    if shown["W"]:
        el.append(_label(3, MAP_H - 3, bn.s["bank.W"], fs, "start"))
    if shown["E"]:
        el.append(_label(MAP_W - 3, MAP_H - 3, bn.s["bank.E"], fs, "end"))
    ymid = 12 + inner_h / 2
    def x_at(bank):
        q = [p for p in shown[bank] if abs(p[1] - ymid) < 25]
        return min(q, key=lambda p: abs(p[1] - ymid))[0] if q else None
    xw, xe = x_at("W"), x_at("E")
    if xw is not None and xe is not None:
        rx = (xw + xe) / 2
    elif xe is not None:
        rx = xe - 10                      # water lies west of the east bank
    elif xw is not None:
        rx = xw + 10
    else:
        rx = None
    if rx is not None and 6 <= rx <= MAP_W - 6:
        el.append(_label(rx, ymid + 20, bn.s["map.river"], fs))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MAP_W} {MAP_H}" width="{MAP_W}mm" height="{MAP_H}mm" '
            f'font-family="Noto Sans Bengali, Noto Sans, sans-serif" role="img" aria-label="{bn.s["map.caption"]}">'
            + "".join(el) + "</svg>")


def _label(x, y, text, fs, anchor="middle"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{fs:.3f}" text-anchor="{anchor}" '
            f'paint-order="stroke" stroke="#fff" stroke-width="1.6">{text}</text>')


# ---------------------------------------------------------------- QR
def qr(url: str | None) -> dict | None:
    if not url:
        return None
    import segno
    code = segno.make(url, error="m", boost_error=False)
    return {"url": url, "bytes": len(url.encode()), "version": code.version,
            "ok_size": len(url.encode()) <= QR_MAX_BYTES,
            "svg": code.svg_inline(border=4, omitsize=True, dark="#000", light="#fff")}


def git_rev() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", required=True, help="pass date YYYY-MM-DD (a file in app/public/data/predictions)")
    ap.add_argument("--demo", action="store_true", help="mark as an example from past data; age measured from --asof")
    ap.add_argument("--asof", help="the day the brief is for (default: today in Asia/Dhaka; demo: pass + 2 days)")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)

    bn = BN()
    pass_date = dt.date.fromisoformat(a.date)
    if a.asof:
        asof = dt.date.fromisoformat(a.asof)
    elif a.demo:
        asof = pass_date + dt.timedelta(days=2)
    else:
        asof = dt.datetime.now(ZoneInfo("Asia/Dhaka")).date()
    age = (asof - pass_date).days
    state = freshness(age)
    valid_to = pass_date + dt.timedelta(days=VERYSTALE_MAX)
    if state == "expired":
        print(bn.t("brief.refuse", date=bn.date(valid_to)))
        print(f"REFUSED: the list from {pass_date} is {age} days old on {asof} (limit {VERYSTALE_MAX}). No brief written.")
        return 3
    if age < 0:
        print(f"REFUSED: --asof {asof} is before the pass {pass_date}.")
        return 2

    pred = load(APP_DATA / "predictions" / f"{a.date}.json")
    reach = load(APP_DATA / "reach.json")
    banks = load(APP_DATA / "banks" / f"{pass_date.year}.json")
    pass_id = next((p for p in banks["passes"] if p.startswith(pass_date.strftime("%Y%m%d"))), None)
    if pass_id is None:
        raise SystemExit(f"no pass {a.date} in banks/{pass_date.year}.json")
    j = banks["passes"].index(pass_id)
    pos = {t: v for t, v in zip(banks["transects"], banks["pos"][j])}

    pn = load(PLACES)
    places = pn["segments"]
    by_id = {s["segment_id"]: s for s in places}
    admin = load(ADMIN_BN)
    contacts = load(CONTACTS) if CONTACTS.exists() else {}
    base = site_base_url()
    out = Path(a.out)
    unions_path = out.parent / "unions.json"
    codes = union_codes(places, unions_path)
    code_of = {u["union"]: u for u in codes}

    listed = sorted((r for r in pred if r["tier"] in LISTED_TIERS), key=lambda r: r["rank"])
    out.mkdir(parents=True, exist_ok=True)
    nxt = pass_date + dt.timedelta(days=NEXT_PASS_DAYS)
    printed = dt.datetime.now(ZoneInfo("Asia/Dhaka")).date()
    strings_status = bn.d["_meta"]["status"]
    names_status = admin["_meta"]["status"]
    index = []

    for u in codes:
        name = u["union"]
        segs = [s for s in places if s["union"] == name]
        upz = segs[0]["upazila"]
        info = admin["union"][name]
        union_bn = info["bn"]
        upz_bn = admin["upazila"][upz]
        rows = [r for r in listed if by_id.get(r["id"], {}).get("union") == name]
        items = []
        for k, r in enumerate(rows, 1):
            s = by_id[r["id"]]
            bank = bn.s[f"bank.{s['bank']}"]
            if s["verification_status"] == "VERIFIED" and s.get("village_name"):
                place = bn.t("place.village", village=s["village_name"], bank=bank)
            else:
                place = bn.s["place.km"].format(union=union_bn, km=bn.num(f"{s['km']:.1f}"), bank=bank)
            tier_bn = bn.s["tier.high"] if r["tier"] == "warning_eligible" else bn.s["tier.watch"]
            items.append({"n": k, "id": r["id"], "rank": r["rank"], "tier": r["tier"], "tier_bn": tier_bn,
                          "place_bn": place, "verified": s["verification_status"] == "VERIFIED",
                          "reason_bn": bn.reason(r["reasons"][0]) if r.get("reasons") else "",
                          "reason_en": r["reasons"][0] if r.get("reasons") else ""})
        pages = paginate(items)
        title_union = union_bn if info["paurashava"] else f"{union_bn} {bn.s['union.suffix']}"
        phone = contacts.get(name)
        doc = {
            "schema": 1,
            "union": name, "slug": u["slug"], "code": u["code"], "upazila": upz,
            "pass_date": a.date, "pass_id": pass_id, "asof": asof.isoformat(), "age_days": age,
            "freshness": state, "valid_to": valid_to.isoformat(), "demo": bool(a.demo),
            "strings_status": strings_status, "names_status": names_status,
            "limits": {"fresh": FRESH_MAX, "stale": STALE_MAX, "verystale": VERYSTALE_MAX},
            "text": {
                "title": f"নদীনেট — {title_union}, {upz_bn}",
                "passline": bn.t("brief.passline", date=bn.date(pass_date), next=bn.date(nxt)),
                "instruction": bn.s["brief.instruction"],
                "col_n": bn.s["brief.col.n"], "col_place": bn.s["brief.col.place"], "col_result": bn.s["brief.col.result"],
                "boxes": [bn.s["field.eroding"], bn.s["field.stable"], bn.s["field.notreached"]],
                "report": bn.t("brief.report", date=bn.date(nxt)),
                "report2": bn.t("brief.report2", phone=bn.num(phone) if phone else bn.s["brief.phone.missing"]),
                "qr_field": bn.s["brief.qr1"], "qr_today": bn.s["brief.qr2"], "qr_missing": bn.s["brief.qr.missing"],
                "notes": [bn.s["footer.notsafe"], bn.s["brief.approval"], bn.s["footer.skill"]],
                "empty": bn.s["brief.empty"], "more": bn.s["brief.more"],
                "old": bn.s["brief.old"], "verystale": bn.s["brief.verystale"],
                "refuse": bn.t("brief.refuse", date=bn.date(valid_to)),
                "demo": bn.t("brief.demo", date=bn.date(pass_date)),
                "draft": bn.s["brief.draftnote"],
                "unverified": bn.s["place.unverified.short"],
                "km_key": bn.s["place.km.key"],
                "map_caption": bn.s["map.caption"],
                "digits": bn.digits,
            },
            "places": items,
            "pages": [[it["n"] for it in pg] for pg in pages],
            "map_svg": build_map(bn, reach, pos, segs, items),
            "qr": {"field": qr(f"{base}/f/{u['code']}" if base else None),
                   "today": qr(f"{base}/t/{u['code']}" if base else None)},
            "phone_missing": phone is None,
            "printed": printed.isoformat(),
            "generated_by": "scripts/gen_brief.py", "git_rev": git_rev(),
        }
        (out / f"{u['slug']}.json").write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index.append({"union": name, "slug": u["slug"], "code": u["code"], "upazila": upz, "n": len(items)})

    unions_path.write_text(json.dumps(codes, ensure_ascii=False, indent=1), encoding="utf-8")
    # segment -> union lookup for the dashboard's warning panel (U5: approval chain per union)
    seg_path = out.parent / "segments.json"
    seg_path.write_text(json.dumps({s["segment_id"]: [s["union"], s["upazila"], code_of[s["union"]]["slug"], s["km"]]
                                    for s in places if s["union"]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "index.json").write_text(json.dumps(
        {"pass_date": a.date, "pass_id": pass_id, "asof": asof.isoformat(), "freshness": state, "demo": bool(a.demo),
         "n_listed": len(listed), "unions": index, "base_url_set": base is not None}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    with_places = [i for i in index if i["n"]]
    print(f"brief {a.date} ({state}, age {age} d): {len(index)} unions, {len(with_places)} with listed places, "
          f"{sum(i['n'] for i in index)}/{len(listed)} places placed")
    if base is None:
        print("NOTE: no public address (config/site.json or NADINET_BASE_URL), so the QR boxes say it isn't set yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
