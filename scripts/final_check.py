#!/usr/bin/env python3
"""Module 13: the last check before WORTEC 2027. Prints "ALL CHECKS PASSED" or the exact failures.

    python scripts/final_check.py            # everything: tests, build, browser gates, data, people
    python scripts/final_check.py --quick    # skip tests, build and browser gates (those count as NOT CHECKED)

Run it with the project venv (pandas, segno), from any directory. Exit 0 only when every check passed.
A check that wasn't run never counts as passed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
DATA = APP / "public" / "data"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

FALLBACK_DAY = dt.date(2026, 12, 20)  # docs/SESSION_STATUS.md: fallback if 0 sessions are confirmed on 20 Dec
F1_DAY = dt.date(2026, 12, 18)
F3_DAY = dt.date(2027, 1, 15)
PORT = 3123

# Banned in anything a judge or a family can read (the request's list, CLAIMS_LEDGER, the memory of false claims).
BANNED = [
    (r"world[- ]first", "world-first"),
    (r"\bcompliant\b", "compliant"),
    (r"\binvincible\b", "invincible"),
    (r"\bsafe\b", "safe"),
    (r"below sea level", "below sea level"),
    (r"worst monsoon day", "worst monsoon day"),
    (r"\b20 worst\b|twenty worst", "the 20 worst"),
    (r"fixing the data improved", "fixing the data improved"),
    (r"learns from (it|field reports|reports|the officer)", "learns from it"),
    (r"নিরাপদ", "নিরাপদ"),
]
CASE_SENSITIVE = [(r"\bLOW\b", "LOW")]
# DESIGN_SPEC C2: "safe" / নিরাপদ only in the not-safe line and the SMS's "safe place".
APOS = r"(?:['’]|&apos;|&#39;|&#x27;|\\u2019)"
ALLOWED = re.compile(rf"(doesn{APOS}t|does not|isn{APOS}t|not|never) (mean|imply)( that)?( a bank| it| the bank)?( is)? safe"
                     r"|safe place|not-safe|নিরাপদ নয়|নিরাপদ স্থানে|মানে এই নয় যে জায়গাটি নিরাপদ", re.I)


class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def add(self, status: str, name: str, detail: str = "") -> None:
        self.rows.append((status, name, detail))
        mark = {"PASS": "ok  ", "FAIL": "FAIL", "NOT CHECKED": "----"}[status]
        print(f"  {mark} {name}" + (f": {detail}" if detail else ""), flush=True)

    def check(self, ok: bool, name: str, fail_detail: str, pass_detail: str = "") -> None:
        self.add("PASS" if ok else "FAIL", name, pass_detail if ok else fail_detail)


def today() -> dt.date:
    return dt.datetime.now(ZoneInfo("Asia/Dhaka")).date()


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def run(cmd: list[str], cwd: Path, timeout: int = 1800, env: dict | None = None) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
        return p.returncode, (p.stdout + p.stderr)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def tail(text: str, n: int = 3) -> str:
    lines = [l for l in text.strip().splitlines() if l.strip()]
    return " | ".join(lines[-n:])[:400]


# ---------------------------------------------------------------- 1. tests, build, browser gates
def code_gates(r: Report, quick: bool) -> None:
    print("\n1. Tests, build and browser gates")
    if quick:
        for n in ("pytest", "npm run build", "print gate (check_print.mjs)", "/today gate (check_today.mjs)",
                  "/discover gate (check_discover.mjs)"):
            r.add("NOT CHECKED", n, "--quick")
        return
    code, out = run([sys.executable, "-m", "pytest", "-q", "-p", "no:warnings"], ROOT)
    r.check(code == 0, "pytest", tail(out), tail(out, 1))
    code, out = run(["npm", "run", "build"], APP)
    r.check(code == 0, "npm run build", tail(out, 6), "green")
    if code != 0:
        for n in ("print gate (check_print.mjs)", "/today gate (check_today.mjs)", "/discover gate (check_discover.mjs)"):
            r.add("NOT CHECKED", n, "the build failed")
        return
    node = shutil.which("node")
    groot = run(["npm", "root", "-g"], ROOT)[1].strip().splitlines()[-1] if node else ""
    env = dict(os.environ, NODE_PATH=groot)
    base = f"http://localhost:{PORT}"
    srv = subprocess.Popen(["npx", "next", "start", "-p", str(PORT)], cwd=APP, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(base + "/discover/1", timeout=2)
                break
            except Exception:
                time.sleep(1)
        brief = load(DATA / "print" / "brief" / "index.json")
        paths = [f"/print/brief/{u['slug']}" for u in brief["unions"]]
        paths += [f"/print/notice/{n['slug']}/{n['warning_id']}" for n in load(DATA / "print" / "notice" / "index.json")]
        code, out = run([node, str(ROOT / "scripts" / "check_print.mjs"), base, *paths], ROOT, env=env)
        r.check(code == 0, "print gate (check_print.mjs)", tail(out, 4), f"{len(paths)} pages")
        code, out = run([node, str(ROOT / "scripts" / "check_today.mjs"), base], ROOT, env=env)
        r.check(code == 0, "/today gate (check_today.mjs)", tail(out, 4), tail(out, 1))
        code, out = run([node, str(ROOT / "scripts" / "check_discover.mjs"), "--base", base], ROOT, env=env)
        r.check(code == 0, "/discover gate (check_discover.mjs)", tail(out, 4), tail(out, 1))
    finally:
        os.killpg(srv.pid, 15)


# ---------------------------------------------------------------- 2. numbers and words
def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(^|\s)//[^\n]*", r"\1", text)


def scan_files() -> list[Path]:
    files = [p for p in (APP / "src").rglob("*") if p.suffix in (".ts", ".tsx")]
    files += list((APP / "i18n").glob("*.json"))
    files += [p for p in (DATA / "print").rglob("*.json")]
    files += [DATA / "discover.json", ROOT / "README.md", ROOT / "docs" / "DEMO_SCRIPT.md"]
    today_dir = APP / "public" / "today"
    if today_dir.exists():
        files += list(today_dir.rglob("*.html"))
    return [f for f in files if f.exists()]


def banned_hits() -> list[str]:
    hits = []
    for f in scan_files():
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix in (".ts", ".tsx"):
            text = strip_comments(text)
        for n, line in enumerate(text.splitlines(), 1):
            hits += [f"{f.relative_to(ROOT)}:{n} '{w}'" for w in words_in(line)]
    return hits


def words_in(line: str) -> list[str]:
    """Banned words in one line, after the allowed not-safe line and SMS phrase are taken out."""
    if re.search(r"never say|Never say|never use", line):
        return []
    clean = ALLOWED.sub("", line)
    return ([w for pat, w in BANNED if re.search(pat, clean, re.I)] +
            [w for pat, w in CASE_SENSITIVE if re.search(pat, clean)])


def numbers_and_words(r: Report) -> None:
    print("\n2. Numbers and words")
    from src import claims
    rows = claims.ledger()
    want = claims.HEADER + claims.markdown_table(rows) + claims.FOOTER
    have = (ROOT / "docs" / "CLAIMS_LEDGER.md").read_text(encoding="utf-8")
    r.check(want == have, "claims ledger is current", "docs/CLAIMS_LEDGER.md differs from src/claims.py: run python -m src.claims")
    target = [x["claim"] for x in rows if x["status"] in ("Target", "Not met")]
    r.check(not target, "every ledger claim is measured", "not measured: " + "; ".join(target))

    import gen_discover
    import gen_brief
    built = gen_discover.build(gen_brief.site_base_url())
    have_d = load(DATA / "discover.json")
    for d in (built, have_d):
        d.pop("generated", None), d.pop("git_rev", None)
    r.check(built == have_d, "/discover numbers are current", "app/public/data/discover.json is stale: run python scripts/gen_discover.py")

    # The finding leads: 56.4% is the first headline number a reader meets, before the benchmark (42.3%).
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    hero = (APP / "src" / "components" / "Hero.tsx").read_text(encoding="utf-8")
    landing = (APP / "src" / "app" / "(site)" / "page.tsx").read_text(encoding="utf-8")
    plan = (ROOT / "docs" / "wortec" / "FINAL_PLAN.md").read_text(encoding="utf-8")
    deck = plan[plan.find("## Part 8"):plan.find("## Part 9")]
    first = {
        "README": 0 <= readme.find("56.4%") < readme.find("42.3%"),
        "landing hero": "comes back" in hero and landing.find("fn.all.pct") < landing.find("precision_at_k"),
        "plan deck": 0 <= deck.find("56% comes back") < deck.find("42.3%"),
    }
    r.check(all(first.values()), "the 56% finding comes first (README, landing page, deck)",
            "not first in: " + ", ".join(k for k, v in first.items() if not v))

    hits = banned_hits()
    r.check(not hits, "no banned word or false claim", f"{len(hits)} hits: " + "; ".join(hits[:12]) + (" …" if len(hits) > 12 else ""),
            f"{len(scan_files())} files scanned")

    placeholders = []
    for f in list((DATA).rglob("*.json")) + [p for p in (APP / "src").rglob("*") if p.suffix in (".ts", ".tsx")]:
        t = f.read_text(encoding="utf-8", errors="replace")
        if re.search(r"https?://[a-z0-9.-]*example\.(org|com|net)", t):
            placeholders.append(str(f.relative_to(ROOT)))
    r.check(not placeholders, "no placeholder web address in served data", "; ".join(placeholders[:5]))


# ---------------------------------------------------------------- 3. Bangla, places, paper
def bangla_places_paper(r: Report) -> None:
    print("\n3. Bangla, place names, paper")
    for p in (APP / "i18n" / "bn.json", ROOT / "data" / "processed" / "admin_names_bn.json"):
        meta = load(p).get("_meta", {})
        r.check(meta.get("status") == "REVIEWED" and meta.get("reviewed_by"), f"native-speaker review: {p.name}",
                f"status {meta.get('status')}, reviewed_by {meta.get('reviewed_by')} (needs a 3-day review by a native speaker from the reach)")

    import import_village_ranges as ivr
    places = load(ivr.PLACES)
    freq = ivr.frequent()
    segs = {s["segment_id"]: s for s in places["segments"]}
    ver = sum(segs[i]["verification_status"] == "VERIFIED" for i in freq if i in segs)
    u = places.get("u1b") or {}
    r.check(ver == len(freq) and u.get("passed"), "U1b village names (labelled and checked)",
            f"{ver} of {len(freq)} frequent stretches VERIFIED; second-person check "
            f"{u.get('check_agree', 0)} of {u.get('check_n', 0)} agree (needs {ivr.CHECK_PASS} of {ivr.CHECK_N}); "
            "papers print '[union], km' until then")

    brief = load(DATA / "print" / "brief" / "index.json")
    r.check(bool(brief.get("base_url_set")), "public address set for QR codes (config/site.json)",
            "not set: the brief's QR boxes say the address isn't set yet")
    nextcfg = (APP / "next.config.js").read_text()
    has_f = "/f/" in nextcfg or (APP / "src" / "app" / "(site)" / "field-check").exists()
    r.check(has_f, "brief's field-check QR (/f/NN) has a target",
            "Screen C (/field-check) isn't built and /f/NN has no redirect, so that QR would open a 404")
    notices = load(DATA / "print" / "notice" / "index.json")
    live = [n for n in notices if not n.get("demo")]
    qr_urls = [(load(DATA / "print" / "notice" / n["slug"] / f"{n['warning_id']}.json").get("qr") or {}).get("url", "")
               for n in notices]
    r.check(all("/t/" in u for u in qr_urls), "notice QR opens /today (voice clip cut from scope)",
            f"a notice QR doesn't point at /t/NN: {qr_urls}", f"{len(qr_urls)} notice(s)")
    contacts = ROOT / "data" / "processed" / "contacts.json"
    r.check(contacts.exists(), "union parishad phone numbers (data/processed/contacts.json)",
            "missing: notices print no union parishad number")
    r.check(True, "notices", "", f"{len(notices)} notice(s), {len(live)} live (a live one needs a named approval and a VERIFIED village)")
    age = (today() - dt.date.fromisoformat(brief["pass_date"])).days
    r.check(brief.get("demo") or age <= 28, "brief freshness", f"the brief is {age} days old and not a demo",
            "demo brief (past data, labelled)" if brief.get("demo") else f"{age} days old")


# ---------------------------------------------------------------- 4. science and people
def science_and_people(r: Report) -> None:
    print("\n4. Science and people")
    d = today()
    f1 = ROOT / "data" / "processed" / "f1_decomposition.json"
    r.check(f1.exists(), "F1 decomposition run", f"not run (scheduled {F1_DAY:%d %b %Y}); the headline clause stays 'comes back'")
    f4 = ROOT / "data" / "processed" / "f4_random_baseline.json"
    r.check(f4.exists(), "F4 random-pick test run", "not run (docs/VALIDATION.md, F4)",
            load(f4)["persistence_sentence"] if f4.exists() else "")
    f3 = ROOT / "data" / "processed" / "f3_prospective_2026.json"
    r.check(f3.exists(), "F3 2026 prospective test run",
            f"not run (scheduled {F3_DAY:%d %b %Y}{'; due now' if d >= F3_DAY else ''})")
    f5 = ROOT / "data" / "processed" / "f5_generalization.json"
    r.check(f5.exists(), "F5 second-reach test run", "not run; the second reach must be confirmed in a commit first (docs/VALIDATION.md)")

    st = (ROOT / "docs" / "SESSION_STATUS.md").read_text(encoding="utf-8")
    num = lambda key: int(m.group(1)) if (m := re.search(rf"^{key}:\s*(\d+)", st, re.M)) else 0  # noqa: E731
    sent, confirmed = num("REQUESTS_SENT"), num("SESSIONS_CONFIRMED")
    fb = re.search(r"^FALLBACK:\s*(\w+)", st, re.M)
    fallback = fb.group(1) if fb else "MISSING"
    r.check(sent >= 12, "12 session requests sent", f"{sent} recorded in docs/SESSION_STATUS.md")
    if d >= FALLBACK_DAY and confirmed == 0:
        r.check(fallback == "ACTIVE", "session fallback", f"0 sessions confirmed on or after {FALLBACK_DAY:%d %b}: set FALLBACK: ACTIVE")
    else:
        r.check(confirmed > 0, "usability sessions confirmed",
                f"0 confirmed (fallback activates if still 0 on {FALLBACK_DAY:%d %b}; it is {fallback} now)",
                f"{confirmed} confirmed")

    rp = re.search(r"## Round P.*?\n(\|.*?)\n\n", st, re.S)
    rows = []
    if rp:
        for line in rp.group(1).splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells and cells[0].isdigit():
                rows.append(cells)
    done = [c for c in rows if c[1] and c[3]]
    fast = sum(1 for c in done if c[4].lower().startswith(("y", "yes")))
    if len(done) < 3:
        r.check(False, "Round P (3 users, find place 1 in under 60 s)", f"{len(done)} of 3 sessions recorded")
    else:
        r.check(fast >= 2, "Round P (3 users, find place 1 in under 60 s)",
                f"only {fast} of 3 found place 1 in under 60 s: redesign before U4 is frozen", f"{fast} of 3")

    hg = (ROOT / "docs" / "wortec" / "HUMAN_GATES.md").read_text(encoding="utf-8")
    for line in hg.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 6 and re.fullmatch(r"H\d+", cells[0]):
            ok = cells[3].upper().startswith("PASSED") and bool(cells[4])
            r.check(ok, f"{cells[0]} {cells[2][:70]}{'…' if len(cells[2]) > 70 else ''}",
                    f"{cells[3] or 'NOT DONE'}; disclose as: {cells[5]}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true", help="skip tests, build and browser gates")
    a = ap.parse_args(argv)
    r = Report()
    print(f"NadiNet final check, {today():%d %b %Y} (Asia/Dhaka)")
    code_gates(r, a.quick)
    numbers_and_words(r)
    bangla_places_paper(r)
    science_and_people(r)
    fails = [x for x in r.rows if x[0] == "FAIL"]
    skipped = [x for x in r.rows if x[0] == "NOT CHECKED"]
    print()
    if not fails and not skipped:
        print("ALL CHECKS PASSED")
        return 0
    print(f"{len(fails)} CHECK(S) FAILED" + (f", {len(skipped)} NOT CHECKED" if skipped else "") + ":")
    for s, n, dtl in fails + skipped:
        print(f"- {n}: {dtl}" if s == "FAIL" else f"- NOT CHECKED: {n} ({dtl})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
